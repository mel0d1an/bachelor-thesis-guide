#!/usr/bin/env python3
"""Текстовая версия ВКР в формате DOCX для проверки на объём заимствований.

На проверку деканат принимает PDF, собранный из шаблона. Сценарий нужен,
если потребуется файл .doc или .docx: он читает PDF и строит документ Word с обычным текстом, разбитым на
абзацы: параметры страницы, шрифт и интервал соответствуют требованиям к ВКР.
Страницы без текстового слоя (сканы титульного листа, отзыва) вставляются
как изображения.

В документ не переносятся рисунки, линии таблиц и вёрстка формул: их текст
сохраняется строками. Печатной версией работы остаётся PDF.

Запуск из корня репозитория:

    python scripts/pdf_to_docx.py template/main-text.pdf -o work.docx
    python scripts/pdf_to_docx.py template/main-text.pdf -o work.docx --pages 1,3-18

Файл main-text.pdf собирается из main-text.tex (вариант без переносов слов).
Если PDF собран с переносами, указывается ключ --dehyphenate.

Зависимости: pip install -r scripts/requirements.txt
"""

from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path

try:
    import fitz  # PyMuPDF
    from docx import Document
    from docx.enum.text import (
        WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER,
    )
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Mm, Pt
except ImportError as exc:  # pragma: no cover
    sys.exit(
        f"Не найден модуль {exc.name}. Установите зависимости: "
        "pip install -r scripts/requirements.txt"
    )

MM = 72 / 25.4            # пунктов в миллиметре
LEFT = 30 * MM            # левое поле
RIGHT_MARGIN = 10 * MM    # правое поле
INDENT = 12.5 * MM        # абзацный отступ
FOOTER_ZONE = 30 * MM     # зона номера страницы от нижнего края листа
MIN_TEXT_CHARS = 20       # меньше символов на странице: страница считается сканом

BODY_FONT = "Times New Roman"
CODE_FONT = "Courier New"


def parse_pages(spec, total):
    """Преобразует запись вида «1,3-18» в список номеров страниц (с единицы)."""
    if not spec:
        return list(range(1, total + 1))
    pages = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            first, last = part.split("-", 1)
            first = int(first)
            last = int(last) if last else total
        else:
            first = last = int(part)
        if first < 1 or last > total or first > last:
            raise ValueError(f"диапазон «{part}» вне документа из {total} страниц")
        pages.extend(range(first, last + 1))
    return pages


def count_words(text):
    """Число слов: учитываются фрагменты, содержащие букву или цифру."""
    return sum(1 for token in text.split() if re.search(r"\w", token))


def page_lines(page):
    """Возвращает строки страницы: фрагменты с общей базовой линией объединяются."""
    spans = []
    for block in page.get_text("dict")["blocks"]:
        if block.get("type") != 0:
            continue
        for line in block["lines"]:
            for span in line["spans"]:
                if not span["text"].strip():
                    continue
                x0, y0, x1, y1 = span["bbox"]
                spans.append({
                    "x0": x0, "x1": x1, "y": span["origin"][1], "top": y0,
                    "text": span["text"], "size": span["size"],
                    "bold": "Bold" in span["font"],
                    "mono": "Courier" in span["font"] or "Mono" in span["font"],
                })
    spans.sort(key=lambda s: (round(s["y"]), s["x0"]))

    rows = []
    for span in spans:
        if rows and abs(rows[-1][-1]["y"] - span["y"]) < 3:
            rows[-1].append(span)
        else:
            rows.append([span])

    lines = []
    height = page.rect.height
    for row in rows:
        row.sort(key=lambda s: s["x0"])
        text = row[0]["text"]
        for prev, cur in zip(row, row[1:]):
            gap = cur["x0"] - prev["x1"]
            if text.endswith(" ") or cur["text"].startswith(" ") or gap < 0.15 * cur["size"]:
                text += cur["text"]
            elif gap > 1.5 * cur["size"]:
                text += "\t" + cur["text"]
            else:
                text += " " + cur["text"]
        text = text.strip()
        line = {
            "x0": row[0]["x0"], "x1": row[-1]["x1"], "y": row[0]["y"],
            "text": text, "size": row[0]["size"],
            "bold": all(s["bold"] for s in row),
            "mono": sum(s["mono"] for s in row) * 2 > len(row),
        }
        in_footer = line["y"] > height - FOOTER_ZONE
        if in_footer and re.fullmatch(r"\d{1,4}", text):
            continue  # номер страницы
        lines.append(line)
    return lines


class Builder:
    """Собирает абзацы из строк и записывает их в документ Word."""

    def __init__(self, dehyphenate=False):
        self.doc = Document()
        self.dehyphenate = dehyphenate
        self.paragraphs = 0
        self.words = 0
        self.current = None      # накапливаемый абзац
        self.prev_line = None
        self._setup_document()

    # ---- оформление документа -------------------------------------------
    def _setup_document(self):
        section = self.doc.sections[0]
        section.page_width, section.page_height = Mm(210), Mm(297)
        section.left_margin, section.right_margin = Mm(30), Mm(10)
        section.top_margin, section.bottom_margin = Mm(20), Mm(25)
        section.footer_distance = Mm(13)
        section.different_first_page_header_footer = True  # титульный лист без номера

        normal = self.doc.styles["Normal"]
        normal.font.name = BODY_FONT
        normal.font.size = Pt(14)
        rfonts = normal.element.get_or_add_rPr().get_or_add_rFonts()
        for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rfonts.set(qn(attr), BODY_FONT)
        fmt = normal.paragraph_format
        fmt.space_before = fmt.space_after = Pt(0)
        fmt.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE

        footer = section.footer.paragraphs[0]
        footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = footer.add_run()
        for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
            if kind:
                element = OxmlElement("w:fldChar")
                element.set(qn("w:fldCharType"), kind)
            else:
                element = OxmlElement("w:instrText")
                element.set(qn("xml:space"), "preserve")
                element.text = text
            run._r.append(element)

        # пустой абзац, созданный вместе с документом, не нужен
        body = self.doc.element.body
        for paragraph in list(body.findall(qn("w:p"))):
            body.remove(paragraph)

    # ---- запись абзацев ---------------------------------------------------
    def flush(self):
        cur, self.current = self.current, None
        if not cur or not cur["text"].strip():
            return
        paragraph = self.doc.add_paragraph()
        fmt = paragraph.paragraph_format
        fmt.page_break_before = cur["page_break"]
        if cur["kind"] == "code":
            fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
            fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE
            run = paragraph.add_run(cur["text"])
            run.font.name = CODE_FONT
            run.font.size = Pt(10)
            rfonts = run._r.get_or_add_rPr().get_or_add_rFonts()
            for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                rfonts.set(qn(attr), CODE_FONT)
        else:
            if cur["kind"] == "center":
                fmt.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif cur["kind"] == "toc":
                fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
                fmt.tab_stops.add_tab_stop(Mm(170), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)
            elif cur["bold"] or cur["lines"] == 1:
                fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                fmt.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if cur["kind"] == "indent":
                fmt.first_line_indent = Cm(1.25)
            run = paragraph.add_run(cur["text"])
            run.bold = cur["bold"]
        self.paragraphs += 1
        self.words += count_words(cur["text"])

    def add_image_page(self, page, dpi):
        self.flush()
        pixmap = page.get_pixmap(dpi=dpi)
        paragraph = self.doc.add_paragraph()
        paragraph.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
        paragraph.paragraph_format.page_break_before = self.paragraphs > 0
        # высота подобрана так, чтобы изображение и строка абзаца помещались
        # в поле набора (252 мм) и не выталкивали текст на лишнюю страницу
        paragraph.add_run().add_picture(io.BytesIO(pixmap.tobytes("png")), height=Mm(240))
        self.paragraphs += 1
        self.prev_line = None
        self.after_image = True

    after_image = False

    def add_text_page(self, page):
        right = page.rect.width - RIGHT_MARGIN
        first_on_page = True
        for line in page_lines(page):
            self._add_line(line, right, first_on_page)
            first_on_page = False

    def _add_line(self, line, right, first_on_page):
        prev = None if first_on_page else self.prev_line
        offset = line["x0"] - LEFT
        tail = right - line["x1"]
        full = tail < 12
        leader = re.search(r"(\s?\.){6,}\s*", line["text"])
        if line["mono"]:
            kind = "code"
        elif leader:
            # строка содержания: отточие заменяется табуляцией
            kind = "toc"
            line = dict(line, text=line["text"][:leader.start()].rstrip() + "\t"
                        + line["text"][leader.end():].lstrip())
        elif offset > 20 and not full and abs(offset - tail) < 8:
            kind = "center"
        elif abs(offset - INDENT) < 6:
            kind = "indent"
        else:
            kind = "plain"

        cur = self.current
        starts = (
            cur is None
            or kind in ("code", "center", "indent", "toc")
            or cur["kind"] in ("code", "center", "toc")
            or cur["bold"] != line["bold"]
            or not cur["full"]
            or (prev is not None and line["y"] - prev["y"] > 1.6 * 24.15)
            or (first_on_page and (line["bold"] or self.after_image))
        )
        if starts:
            self.flush()
            text = line["text"]
            # с новой страницы начинаются разделы и структурные элементы,
            # но не подразделы, оказавшиеся первыми на странице PDF
            heading = line["bold"] and not re.match(r"\d+\.\d", text)
            if kind == "code":
                text = " " * max(0, round(offset / (0.6 * line["size"]))) + text
            self.current = {
                "kind": kind, "bold": line["bold"], "text": text, "lines": 1,
                "full": full,
                "page_break": first_on_page and (heading or self.after_image)
                and self.paragraphs > 0,
            }
            self.after_image = False
        else:
            text = cur["text"]
            broken = re.search(r"[A-Za-zА-Яа-яЁё]-$", text) and re.match(r"[a-zа-яё]", line["text"])
            if broken and self.dehyphenate:
                cur["text"] = text[:-1] + line["text"]
            elif broken:
                cur["text"] = text + line["text"]
            else:
                cur["text"] = text + " " + line["text"]
            cur["lines"] += 1
            cur["full"] = full
        self.prev_line = line


def convert(pdf_path, out_path, pages_spec=None, image_spec=None, dpi=150, dehyphenate=False):
    pdf = fitz.open(pdf_path)
    pages = parse_pages(pages_spec, len(pdf))
    forced = set(parse_pages(image_spec, len(pdf))) if image_spec else set()
    builder = Builder(dehyphenate=dehyphenate)
    image_pages = []
    pdf_words = 0
    for number in pages:
        page = pdf[number - 1]
        text = page.get_text("text")
        if number in forced or len(text.strip()) < MIN_TEXT_CHARS:
            builder.add_image_page(page, dpi)
            image_pages.append(number)
            continue
        pdf_words += count_words(text)
        builder.add_text_page(page)
    builder.flush()
    builder.doc.save(str(out_path))
    return {
        "pages": len(pages), "image_pages": image_pages,
        "paragraphs": builder.paragraphs, "words": builder.words, "pdf_words": pdf_words,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Текстовая версия ВКР в формате DOCX для проверки на объём заимствований."
    )
    parser.add_argument("pdf", type=Path, help="исходный PDF (обычно template/main-text.pdf)")
    parser.add_argument("-o", "--output", type=Path, help="итоговый файл .docx")
    parser.add_argument("--pages", help="страницы PDF для включения, например 1,3-18")
    parser.add_argument("--image-pages", help="страницы, вставляемые изображением, например 1,2")
    parser.add_argument("--dpi", type=int, default=150, help="разрешение изображений (по умолчанию 150)")
    parser.add_argument("--dehyphenate", action="store_true",
                        help="удалять переносы слов (если PDF собран с переносами)")
    args = parser.parse_args(argv)

    if not args.pdf.is_file():
        print(f"ОШИБКА: файл не найден: {args.pdf}", file=sys.stderr)
        return 1
    output = args.output or args.pdf.with_suffix(".docx")
    try:
        stats = convert(args.pdf, output, args.pages, args.image_pages, args.dpi, args.dehyphenate)
    except ValueError as exc:
        print(f"ОШИБКА: {exc}", file=sys.stderr)
        return 1

    print(f"Файл: {output}")
    print(f"Страниц PDF обработано: {stats['pages']}")
    if stats["image_pages"]:
        listed = ", ".join(str(n) for n in stats["image_pages"])
        print(f"Страницы, вставленные изображением: {listed}")
    print(f"Абзацев: {stats['paragraphs']}")
    print(f"Слов в текстовых страницах PDF: {stats['pdf_words']} (включая номера страниц)")
    print(f"Слов в документе Word: {stats['words']}")
    print("Перед отправкой документ просматривается целиком.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
