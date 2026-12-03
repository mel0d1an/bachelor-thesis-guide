# Сборка шаблона ВКР. Требуются latexmk и XeLaTeX (TeX Live, MacTeX, MiKTeX).
MAIN = main

.PHONY: all pdf handout plot check docx clean distclean

all: pdf

pdf:            ## пояснительная записка: main.pdf
	latexmk -xelatex -interaction=nonstopmode -file-line-error $(MAIN).tex

handout:        ## титульный лист раздаточного материала: handout-title.pdf
	latexmk -xelatex -interaction=nonstopmode -file-line-error handout-title.tex

plot:           ## пример графика (нужен matplotlib)
	python3 figures/make_example_plot.py

check: pdf      ## проверка перед сдачей
	python3 ../scripts/check_thesis.py .

docx:           ## текстовая версия для проверки на заимствования: main-text.docx
	latexmk -xelatex -interaction=nonstopmode -file-line-error $(MAIN)-text.tex
	python3 ../scripts/pdf_to_docx.py $(MAIN)-text.pdf -o $(MAIN)-text.docx

clean:          ## удалить вспомогательные файлы
	latexmk -c $(MAIN).tex $(MAIN)-text.tex handout-title.tex

distclean:      ## удалить вспомогательные файлы, PDF и DOCX
	latexmk -C $(MAIN).tex $(MAIN)-text.tex handout-title.tex
	rm -f $(MAIN)-text.docx
