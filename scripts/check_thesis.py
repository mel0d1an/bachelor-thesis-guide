#!/usr/bin/env python3
"""Проверка ВКР, собранной из LaTeX-шаблона, перед сдачей.

Сценарий читает исходные файлы работы и результаты последней сборки
(main.aux, main.toc, main.log) и проверяет:

  * ссылки на несуществующие метки и источники;
  * рисунки, таблицы и листинги без метки или без ссылки в тексте;
  * источники, на которые нет ссылок, и число источников;
  * объём работы без приложений и страницу начала списка источников;
  * незавершённую сборку, отсутствующие символы шрифта, переносы;
  * данные образца, оставшиеся в thesis-info.tex.

Запуск из корня репозитория (после сборки main.pdf):

    python scripts/check_thesis.py
    python scripts/check_thesis.py template --min-sources 30
    python scripts/check_thesis.py --draft

Ключ --draft переводит требования к объёму и числу источников
в предупреждения: он нужен, пока работа не дописана.
Код возврата 1 означает, что найдены ошибки.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_FILES = {"main-text.tex", "handout-title.tex"}
SOURCES_TITLE = "Список использованных источников"
REF_RE = re.compile(r"\\(?:ref|eqref|pageref|autoref|nameref|cref|Cref)\*?\{([^}]*)\}")
CITE_RE = re.compile(r"\\cite(?:\[[^\]]*\])?\{([^}]*)\}")
LABEL_RE = re.compile(r"\\label\{([^}]*)\}")
LISTING_RE = re.compile(r"\\(?:begin\{lstlisting\}|lstinputlisting)\[([^\]]*)\]")
FLOATS = {
    "figure": "рисунок",
    "table": "таблица",
    "longtable": "таблица",
}
SAMPLE_VALUES = ("Иванов Иван Иванович", "Иванова Ивана Ивановича", "Петров")


class Report:
    def __init__(self):
        self.errors = []
        self.warnings = []

    def error(self, text):
        self.errors.append(text)

    def warning(self, text):
        self.warnings.append(text)

    def requirement(self, text, draft):
        (self.warnings if draft else self.errors).append(text)


def plural(number, one, few, many):
    tail = number % 100
    if 11 <= tail <= 14:
        return many
    tail = number % 10
    if tail == 1:
        return one
    if 2 <= tail <= 4:
        return few
    return many


def strip_comments(text):
    """Удаляет комментарии LaTeX, сохраняя число строк."""
    return re.sub(r"(?<!\\)%.*", "", text)


def blank_verbatim(text):
    """Заменяет содержимое листингов и \\verb пробелами, сохраняя строки."""

    def blank(match):
        return "".join("\n" if ch == "\n" else " " for ch in match.group(0))

    def keep_begin(match):
        body = "".join("\n" if ch == "\n" else " " for ch in match.group(2))
        return match.group(1) + body + match.group(3)

    text = re.sub(
        r"(?s)(\\begin\{lstlisting\}(?:\[[^\]]*\])?)(.*?)(\\end\{lstlisting\})",
        keep_begin, text,
    )
    text = re.sub(r"(?s)(\\begin\{verbatim\})(.*?)(\\end\{verbatim\})", keep_begin, text)
    return re.sub(r"\\verb(\W).*?\1", blank, text)


def read_sources(root):
    """Возвращает {относительный путь: текст без комментариев и листингов}."""
    files = {}
    for path in sorted(root.rglob("*.tex")):
        if path.name in SKIP_FILES:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        files[path.relative_to(root).as_posix()] = blank_verbatim(strip_comments(text))
    return files


def line_of(text, position):
    return text.count("\n", 0, position) + 1


def split_keys(raw):
    return [key.strip() for key in raw.split(",") if key.strip()]


def find_floats(files):
    """Находит рисунки, таблицы и листинги: (вид, метка или None, файл, строка)."""
    found = []
    for name, text in files.items():
        for env, kind in FLOATS.items():
            pattern = re.compile(r"(?s)\\begin\{%s\}(.*?)\\end\{%s\}" % (env, env))
            for match in pattern.finditer(text):
                label = LABEL_RE.search(match.group(1))
                found.append((kind, label.group(1) if label else None, name,
                              line_of(text, match.start())))
        for match in LISTING_RE.finditer(text):
            options = match.group(1)
            if "caption" not in options:
                continue  # листинг без названия не нумеруется
            label = re.search(r"label\s*=\s*\{?([^,}\]]+)\}?", options)
            found.append(("листинг", label.group(1).strip() if label else None, name,
                          line_of(text, match.start())))
    return found


def aux_value(aux, name):
    match = re.search(r"\\gdef\\vkr@aux@%s\{(\d+)\}" % name, aux)
    return int(match.group(1)) if match else None


def class_warnings(log):
    """Собирает предупреждения класса mtuci-vkr из журнала сборки."""
    messages = []
    lines = log.splitlines()
    for index, line in enumerate(lines):
        if not line.startswith("Class mtuci-vkr Warning:"):
            continue
        parts = [line.split(":", 1)[1].strip()]
        for extra in lines[index + 1:index + 12]:
            if not extra.strip():
                break
            parts.append(re.sub(r"^\(mtuci-vkr\)\s*", "", extra).strip())
        messages.append(" ".join(parts).rstrip("."))
    return messages


def check(root, main, min_pages, min_sources, draft):
    report = Report()
    summary = []

    main_tex = root / f"{main}.tex"
    if not main_tex.is_file():
        report.error(f"не найден файл {main_tex}")
        return report, summary

    files = read_sources(root)
    all_text = "\n".join(files.values())

    # ---- исходные файлы: метки, ссылки, источники ------------------------
    labels = {}
    for name, text in files.items():
        for match in LABEL_RE.finditer(text):
            labels.setdefault(match.group(1), []).append((name, line_of(text, match.start())))
    for name, text in files.items():
        # метки листингов задаются в параметрах: label=lst:name
        for block in LISTING_RE.finditer(text):
            match = re.search(r"label\s*=\s*\{?([^,}\]\s]+)\}?", block.group(1))
            if match:
                labels.setdefault(match.group(1), []).append((name, line_of(text, block.start())))
    for label, places in sorted(labels.items()):
        if len(places) > 1:
            where = ", ".join(f"{n}:{l}" for n, l in places)
            report.error(f"метка «{label}» определена несколько раз: {where}")

    referenced = set()
    for name, text in files.items():
        for match in REF_RE.finditer(text):
            for key in split_keys(match.group(1)):
                referenced.add(key)
                if key not in labels:
                    report.error(f"{name}:{line_of(text, match.start())}: "
                                 f"ссылка на несуществующую метку «{key}»")

    source_keys = re.findall(r"\\vkrsource\{([^}]*)\}", all_text)
    cited = set()
    for name, text in files.items():
        for match in CITE_RE.finditer(text):
            for key in split_keys(match.group(1)):
                cited.add(key)
                if key not in source_keys:
                    report.error(f"{name}:{line_of(text, match.start())}: "
                                 f"ссылка на источник «{key}», которого нет в sources.tex")
    for key in sorted({k for k in source_keys if source_keys.count(k) > 1}):
        report.error(f"источник «{key}» описан в sources.tex несколько раз")
    uncited = [key for key in source_keys if key not in cited]
    if uncited:
        report.warning("источники без ссылок в тексте (в список не попадут): "
                       + ", ".join(uncited))

    for kind, label, name, line in find_floats(files):
        if label is None:
            report.warning(f"{name}:{line}: {kind} без метки \\label: ссылка из текста невозможна")
        elif label not in referenced:
            report.error(f"{name}:{line}: {kind} «{label}» не упоминается в тексте (нет \\ref)")

    info = files.get("thesis-info.tex", "")
    if any(value in info for value in SAMPLE_VALUES):
        report.warning("в thesis-info.tex остались данные образца (Иванов, Петров)")

    # ---- результаты сборки ----------------------------------------------
    aux_path, log_path, toc_path = (root / f"{main}.{ext}" for ext in ("aux", "log", "toc"))
    if not aux_path.is_file() or not log_path.is_file():
        report.error(f"нет файлов {main}.aux и {main}.log: сначала соберите работу "
                     f"(latexmk -xelatex {main}.tex)")
        return report, summary
    newest_source = max((root / name).stat().st_mtime for name in files)
    if newest_source > aux_path.stat().st_mtime:
        report.warning("исходные файлы изменены после последней сборки: "
                       "числовые показатели могут быть устаревшими")

    aux = aux_path.read_text(encoding="utf-8", errors="replace")
    log = log_path.read_text(encoding="utf-8", errors="replace")
    toc = toc_path.read_text(encoding="utf-8", errors="replace") if toc_path.is_file() else ""

    if re.search(r"Rerun to get|Label\(s\) may have changed|There were undefined references", log):
        report.error("сборка не завершена: в журнале есть требование повторного запуска "
                     "или неразрешённые ссылки")
    for message in class_warnings(log):
        if "источник" in message and "без ссыл" in message:
            continue  # уже учтено по исходным файлам
        if "Запустите сборку ещё раз" in message:
            report.error("сборка не завершена: порядок ссылок на источники изменился, "
                         "нужен ещё один запуск")
        else:
            report.warning(f"предупреждение класса: {message}")
    missing = len(re.findall(r"^Missing character:", log, flags=re.M))
    if missing:
        report.error(f"в шрифте нет {missing} "
                     f"{plural(missing, 'символа', 'символов', 'символов')}, использованных "
                     f"в тексте (строки «Missing character» в {main}.log)")
    if "No hyphenation patterns were loaded for `russian'" in log:
        report.warning("не установлены правила переноса для русского языка: "
                       "слова не переносятся (tlmgr install hyphen-russian; если пакет уже "
                       "установлен, пересобрать форматы: fmtutil-sys --all)")
    # сообщения «detected at line» относятся к служебным блокам (названия
    # многостраничных таблиц) и на вид страницы не влияют
    overfull = [float(v) for v in re.findall(
        r"Overfull \\hbox \(([\d.]+)pt too wide\) in (?:paragraph|alignment)", log)]
    wide = [v for v in overfull if v > 5]
    if wide:
        report.warning(f"строк, выходящих за правое поле более чем на 5 пт: {len(wide)} "
                       f"(наибольший выход {max(wide):.0f} пт; строки «Overfull \\hbox» "
                       f"в {main}.log)")

    pages = aux_value(aux, "pages")
    main_pages = aux_value(aux, "mainpages")
    sources = aux_value(aux, "sources")
    figures = aux_value(aux, "figures")
    tables = aux_value(aux, "tables")
    appendices = aux_value(aux, "appendices")
    sources_page = None
    match = re.search(r"\\contentsline \{chapter\}\{%s\}\{(\d+)\}" % re.escape(SOURCES_TITLE), toc)
    if match:
        sources_page = int(match.group(1))

    def shown(value):
        return "нет данных" if value is None else str(value)

    summary.extend([
        f"страниц всего: {shown(pages)}",
        f"страниц без приложений: {shown(main_pages)}",
        f"список источников начинается на странице: {shown(sources_page)}",
        f"источников: {shown(sources)}",
        f"рисунков: {shown(figures)}, таблиц: {shown(tables)}, приложений: {shown(appendices)}",
    ])

    if main_pages is None:
        if pages is not None and not appendices:
            main_pages = pages
        else:
            report.warning("объём без приложений определить не удалось")
    if main_pages is not None and main_pages < min_pages:
        report.requirement(f"объём без приложений {main_pages} с., требуется не менее "
                           f"{min_pages} (рекомендуется 60–70)", draft)
    if sources_page is None:
        report.warning("список использованных источников не найден в содержании")
    elif sources_page < min_pages:
        report.requirement(f"список источников начинается на странице {sources_page}, "
                           f"должен начинаться не ранее {min_pages}-й", draft)
    if sources is not None and sources < min_sources:
        report.requirement(f"источников {sources}, требуется не менее {min_sources} "
                           "(порог задаётся ключом --min-sources; значение уточняется "
                           "у руководителя)", draft)
    return report, summary


def main(argv=None):
    default_root = Path(__file__).resolve().parent.parent / "template"
    parser = argparse.ArgumentParser(description="Проверка ВКР перед сдачей.")
    parser.add_argument("root", nargs="?", type=Path, default=default_root,
                        help="каталог с работой (по умолчанию template)")
    parser.add_argument("--main", default="main", help="имя корневого файла без расширения")
    parser.add_argument("--min-pages", type=int, default=40,
                        help="наименьший объём без приложений (по умолчанию 40)")
    parser.add_argument("--min-sources", type=int, default=50,
                        help="наименьшее число источников (по умолчанию 50)")
    parser.add_argument("--draft", action="store_true",
                        help="считать нехватку объёма и источников предупреждением")
    args = parser.parse_args(argv)

    report, summary = check(args.root.resolve(), args.main, args.min_pages,
                            args.min_sources, args.draft)
    if summary:
        print("Сводка:")
        for line in summary:
            print(f"  {line}")
    for text in report.errors:
        print(f"ОШИБКА: {text}")
    for text in report.warnings:
        print(f"ПРЕДУПРЕЖДЕНИЕ: {text}")
    errors, warnings = len(report.errors), len(report.warnings)
    print(f"Итого: {errors} {plural(errors, 'ошибка', 'ошибки', 'ошибок')}, "
          f"{warnings} {plural(warnings, 'предупреждение', 'предупреждения', 'предупреждений')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
