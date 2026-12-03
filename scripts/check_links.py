#!/usr/bin/env python3
"""Проверка Markdown-ссылок и структуры репозитория.

Использование:
    python scripts/check_links.py                    # внутренние ссылки, якоря, структура
    python scripts/check_links.py --external         # и внешние http(s)-ссылки (предупреждения)
    python scripts/check_links.py --strict-external  # недоступные внешние ссылки считаются ошибками

Что проверяется:
  1. Внутренние ссылки [текст](путь) во всех *.md: существование файла и,
     для ссылок вида file.md#якорь, наличие якоря, вычисленного из заголовков
     по правилам GitHub.
  2. Структура: обязательные файлы; все материалы каталога guide/ перечислены
     в guide/README.md; все бланки каталога forms/ перечислены в forms/README.md;
     все исходные документы docs/originals/ перечислены в docs/README.md.
  3. Шаблон: файлы, подключаемые в template/main.tex командой \\input, существуют.
  4. В материалах не осталось пометок TODO.

Код выхода: 0, если ошибок нет; 1, если найдены ошибки.
"""

from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv"}

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.*)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
TODO_RE = re.compile(r"TODO\s*[:(]|<!--\s*TODO")  # пометка, а не упоминание слова

REQUIRED_FILES = [
    "README.md",
    "LICENSE.md",
    ".gitignore",
    ".github/workflows/check.yml",
    "docs/README.md",
    "docs/requirements.md",
    "docs/schedule.md",
    "docs/originals/methodical-recommendations-2021.pdf",
    "docs/originals/vkr-info-2026-2027.pdf",
    "guide/README.md",
    "forms/README.md",
    "template/README.md",
    "template/main.tex",
    "template/main-text.tex",
    "template/mtuci-vkr.cls",
    "template/thesis-info.tex",
    "template/sources.tex",
    "template/latexmkrc",
    "methodical-guidelines/README.md",
    "methodical-guidelines/students/README.md",
    "methodical-guidelines/supervisors/README.md",
    "methodical-guidelines/maintainers/README.md",
    "resources/README.md",
    "resources/standards/README.md",
    "resources/software/README.md",
    "resources/literature/README.md",
    "scripts/check_links.py",
    "scripts/check_thesis.py",
    "scripts/pdf_to_docx.py",
    "scripts/requirements.txt",
    "team/README.md",
    "other/README.md",
]

# каталог -> (файл-оглавление, шаблон имён, что перечисляется)
LISTED = [
    ("guide", "guide/README.md", "[0-9][0-9]-*.md", "материал методички"),
    ("forms", "forms/README.md", "*.docx", "бланк"),
    ("docs/originals", "docs/README.md", "*.pdf", "исходный документ"),
]

errors = []
warnings = []


def iter_markdown():
    for path in sorted(ROOT.rglob("*.md")):
        if any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.is_file():
            yield path


def visible_lines(text):
    """Строки документа без блоков кода; код в строке заменён пробелами."""
    fenced = False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        if not fenced:
            yield number, INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)


def github_slugs(text):
    """Якоря заголовков по правилам GitHub (с учётом повторов -1, -2 и далее)."""
    slugs = set()
    seen = {}
    fenced = False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        match = None if fenced else HEADING_RE.match(line)
        if not match:
            continue
        title = match.group(1).strip().lower()
        title = re.sub(r"[`*\[\]()]", "", title)
        title = re.sub(r"[^\w\s\-]", "", title, flags=re.UNICODE)
        slug = title.replace(" ", "-")
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        slugs.add(slug if count == 0 else f"{slug}-{count}")
    return slugs


_slug_cache = {}


def slugs_of(path):
    if path not in _slug_cache:
        try:
            _slug_cache[path] = github_slugs(path.read_text(encoding="utf-8"))
        except OSError:
            _slug_cache[path] = set()
    return _slug_cache[path]


def check_internal(source, where, target):
    path_part, _, anchor = target.partition("#")
    if path_part == "":
        dest = source
    else:
        dest = (source.parent / path_part).resolve()
        try:
            dest.relative_to(ROOT)
        except ValueError:
            errors.append(f"{where}: ссылка ведёт за пределы репозитория: {target}")
            return
        if not dest.exists():
            errors.append(f"{where}: файл не найден: {target}")
            return
    if anchor and dest.suffix.lower() == ".md" and anchor not in slugs_of(dest):
        errors.append(f"{where}: якорь не найден: {target}")


_url_cache = {}


def check_url(where, url, strict):
    if url not in _url_cache:
        code = None
        for method in ("HEAD", "GET"):
            request = urllib.request.Request(
                url, method=method, headers={"User-Agent": "link-checker/1.0"})
            try:
                with urllib.request.urlopen(request, timeout=15) as response:
                    code = response.status
            except Exception as exc:  # noqa: BLE001: сеть недетерминирована
                code = getattr(exc, "code", None) or str(exc)
            if isinstance(code, int) and code < 400:
                break
        _url_cache[url] = code
    code = _url_cache[url]
    if not (isinstance(code, int) and code < 400):
        message = f"{where}: внешняя ссылка недоступна ({code}): {url}"
        (errors if strict else warnings).append(message)


def check_links(external, strict_external):
    for path in iter_markdown():
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        for number, line in visible_lines(text):
            if TODO_RE.search(line):
                errors.append(f"{rel}:{number}: в материале осталась пометка TODO")
            for match in LINK_RE.finditer(line):
                target = match.group(1)
                where = f"{rel}:{number}"
                if target.startswith(("mailto:", "tel:")):
                    continue
                if target.startswith(("http://", "https://")):
                    if external:
                        check_url(where, target, strict_external)
                    continue
                check_internal(path, where, target)


def check_structure():
    for name in REQUIRED_FILES:
        if not (ROOT / name).is_file():
            errors.append(f"структура: обязательный файл отсутствует: {name}")

    for folder, index, pattern, kind in LISTED:
        index_path = ROOT / index
        if not index_path.is_file():
            continue
        index_text = index_path.read_text(encoding="utf-8")
        for path in sorted((ROOT / folder).glob(pattern)):
            if path.name not in index_text:
                errors.append(f"структура: {kind} {folder}/{path.name} не указан в {index}")

    main_tex = ROOT / "template" / "main.tex"
    if main_tex.is_file():
        text = re.sub(r"(?<!\\)%.*", "", main_tex.read_text(encoding="utf-8"))
        for name in re.findall(r"\\input\{([^}]+)\}", text):
            target = ROOT / "template" / (name if name.endswith(".tex") else name + ".tex")
            if not target.is_file():
                errors.append(f"шаблон: файл из \\input не найден: template/{name}")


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


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--external", action="store_true",
                        help="проверять внешние http(s)-ссылки (предупреждения)")
    parser.add_argument("--strict-external", action="store_true",
                        help="считать недоступные внешние ссылки ошибками")
    args = parser.parse_args()

    check_links(args.external or args.strict_external, args.strict_external)
    check_structure()

    for text in warnings:
        print(f"ПРЕДУПРЕЖДЕНИЕ: {text}")
    for text in errors:
        print(f"ОШИБКА: {text}")
    count_e, count_w = len(errors), len(warnings)
    print(f"Итого: {count_e} {plural(count_e, 'ошибка', 'ошибки', 'ошибок')}, "
          f"{count_w} {plural(count_w, 'предупреждение', 'предупреждения', 'предупреждений')}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
