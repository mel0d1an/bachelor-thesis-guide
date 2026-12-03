# Программные средства

Перечень средств, достаточных для работы с шаблоном и подготовки материалов ВКР. Все перечисленные средства, кроме отмеченных, распространяются свободно.

## Сборка шаблона

| Средство | Назначение | Примечание |
| --- | --- | --- |
| [TeX Live](https://tug.org/texlive/) | Дистрибутив TeX для Linux, Windows | Полная установка содержит все пакеты, используемые шаблоном |
| [MacTeX](https://tug.org/mactex/) | Дистрибутив TeX для macOS | При установке сокращённого варианта (BasicTeX) недостающие пакеты устанавливаются отдельно, см. [`template/README.md`](../../template/README.md) |
| [MiKTeX](https://miktex.org/) | Дистрибутив TeX для Windows | Недостающие пакеты загружаются при первой сборке |
| [Overleaf](https://www.overleaf.com/) | Сборка в браузере без установки | Компилятор XeLaTeX выбирается в настройках проекта; история изменений в бесплатном тарифе ограничена |
| latexmk | Автоматический выбор числа проходов | Входит в дистрибутивы; настройки в [`latexmkrc`](../../template/latexmkrc) |

## Редакторы

| Средство | Назначение |
| --- | --- |
| [TeXstudio](https://www.texstudio.org/) | Редактор LaTeX с просмотром PDF и проверкой орфографии |
| [Visual Studio Code](https://code.visualstudio.com/) с расширением LaTeX Workshop | Редактор общего назначения; сборка через `latexmk` |

## Рисунки и графики

| Средство | Назначение | Формат для шаблона |
| --- | --- | --- |
| [draw.io](https://www.drawio.com/) | Схемы архитектуры, алгоритмов, диаграммы UML | Экспорт в PDF |
| [PlantUML](https://plantuml.com/) | Диаграммы UML из текстового описания | Экспорт в PDF или SVG с преобразованием в PDF |
| [Graphviz](https://graphviz.org/) | Графы и схемы зависимостей из текстового описания | Экспорт в PDF |
| [Matplotlib](https://matplotlib.org/) | Графики по результатам измерений | Сохранение в PDF; образец в [`make_example_plot.py`](../../template/figures/make_example_plot.py) |
| TikZ (пакет LaTeX) | Схемы непосредственно в тексте | Образец в [`chapter-2-methodology.tex`](../../template/chapters/chapter-2-methodology.tex) |

Схемы и графики сохраняются в векторном формате, снимки экрана в формате PNG ([материал 13](../../guide/13-formatting.md)).

## Источники

| Средство | Назначение |
| --- | --- |
| [Zotero](https://www.zotero.org/) | Сбор и хранение сведений об источниках, заметки; описания для `sources.tex` сверяются с образцами [материала 10](../../guide/10-references.md) |

## Сценарии репозитория

| Средство | Назначение | Примечание |
| --- | --- | --- |
| [Python](https://www.python.org/) 3.9 и новее | Запуск сценариев каталога [`scripts/`](../../scripts/check_thesis.py) | Сценарии проверки не требуют дополнительных пакетов |
| PyMuPDF, python-docx | Преобразование PDF в текстовую версию .docx | Устанавливаются командой `pip install -r scripts/requirements.txt` |
| [Git](https://git-scm.com/) | Хранение истории изменений работы | Личный репозиторий с работой рекомендуется делать закрытым |

## Шрифты

| Шрифт | Назначение | Примечание |
| --- | --- | --- |
| Times New Roman, Courier New | Основной текст и листинги | Входят в Windows и macOS; не являются свободными |
| [Liberation](https://github.com/liberationfonts/liberation-fonts) | Замена при отсутствии основных шрифтов | Метрически совместимы с Times New Roman, Arial, Courier New |
| STIX Two Math, XITS Math | Математические формулы | Входят в TeX Live |
