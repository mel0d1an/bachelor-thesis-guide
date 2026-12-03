%% mtuci-vkr.cls
%% Класс LaTeX для выпускной квалификационной работы бакалавра МТУСИ
%% (направления 09.03.01 и 09.03.04).
%%
%% Параметры оформления взяты из «Методических рекомендаций по подготовке
%% и защите ВКР бакалавра» (МТУСИ, 2021), раздел 7; там, где рекомендации
%% молчат, применён ГОСТ 7.32. Соответствие «требование — место в классе»
%% приведено в guide/13-formatting.md.
%%
%% Компиляция: XeLaTeX.
\NeedsTeXFormat{LaTeX2e}[2020/10/01]
\ProvidesClass{mtuci-vkr}[2026/12/03 v1.0 MTUCI bachelor thesis (VKR)]

\RequirePackage{iftex}
\ifPDFTeX
  \ClassError{mtuci-vkr}{%
    This class requires XeLaTeX}{%
    Select the XeLaTeX compiler (Overleaf: Menu > Compiler > XeLaTeX;\MessageBreak
    command line: latexmk -xelatex main.tex).}
\fi

%% ---------------------------------------------------------------------------
%% Параметры класса
%% ---------------------------------------------------------------------------
\newif\ifvkr@nohyphens
\DeclareOption{nohyphens}{\vkr@nohyphenstrue}  % без переносов (текстовая версия)
\DeclareOption*{\PassOptionsToClass{\CurrentOption}{report}}
\ProcessOptions\relax
\LoadClass[a4paper,12pt,oneside]{report}

%% ---------------------------------------------------------------------------
%% Кегль и интервал (Рекомендации, п. 7.3)
%% Times New Roman 14 пт, полуторный интервал. Размеры заданы в пунктах
%% PostScript (bp), как в Microsoft Word: 14 пт Word = 14bp. Интервал 1,5 для
%% Times New Roman 14 пт равен 24,15bp; на странице помещается 29 строк.
%% ---------------------------------------------------------------------------
\renewcommand\normalsize{%
  \@setfontsize\normalsize{14bp}{24.15bp}%
  \abovedisplayskip 8bp \@plus 2bp \@minus 4bp
  \abovedisplayshortskip \z@ \@plus 3bp
  \belowdisplayshortskip 6bp \@plus 3bp \@minus 3bp
  \belowdisplayskip \abovedisplayskip
  \let\@listi\@listI}
\renewcommand\small{%
  \@setfontsize\small{12bp}{16bp}%
  \abovedisplayskip 6bp \@plus 2bp \@minus 3bp
  \abovedisplayshortskip \z@ \@plus 2bp
  \belowdisplayshortskip 4bp \@plus 2bp \@minus 2bp
  \belowdisplayskip \abovedisplayskip}
\renewcommand\footnotesize{%
  \@setfontsize\footnotesize{10bp}{12bp}%
  \abovedisplayskip 5bp \@plus 2bp \@minus 3bp
  \abovedisplayshortskip \z@ \@plus 1bp
  \belowdisplayshortskip 3bp \@plus 1bp \@minus 2bp
  \belowdisplayskip \abovedisplayskip}
\renewcommand\scriptsize{\@setfontsize\scriptsize{8bp}{9.5bp}}
\renewcommand\tiny{\@setfontsize\tiny{6bp}{7bp}}
\renewcommand\large{\@setfontsize\large{16bp}{24.15bp}}
\renewcommand\Large{\@setfontsize\Large{18bp}{26bp}}
\renewcommand\LARGE{\@setfontsize\LARGE{20bp}{28bp}}
\renewcommand\huge{\@setfontsize\huge{24bp}{32bp}}
\renewcommand\Huge{\@setfontsize\Huge{28bp}{36bp}}
\normalsize
\setlength\topskip{14bp}

%% ---------------------------------------------------------------------------
%% Поля (Рекомендации, п. 7.3): левое 30, правое 10, верхнее 20, нижнее 25 мм.
%% Номер страницы: в центре нижнего поля (п. 7.5).
%% ---------------------------------------------------------------------------
\RequirePackage{geometry}
\geometry{a4paper, left=30mm, right=10mm, top=20mm, bottom=25mm,
          nohead, footskip=12mm}
\pagestyle{plain}

%% ---------------------------------------------------------------------------
%% Шрифты
%% Основной шрифт: Times New Roman; при его отсутствии: метрически совместимый
%% Liberation Serif, затем XITS или CMU Serif из TeX Live. Шрифты TeX Live
%% подключаются по именам файлов: так они находятся и там, где не видны
%% системе как установленные.
%% ---------------------------------------------------------------------------
\RequirePackage{amsmath}
\RequirePackage{unicode-math}

%% Для кириллицы семейства задаются явно (\cyrillicfont...): polyglossia
%% не у всех шрифтов распознаёт кириллицу автоматически.
%% Свойство Ligatures=TeX (тире из --- и --) задаётся основному шрифту и шрифту
%% без засечек; моноширинному оно не задаётся, чтобы в листингах дефисы
%% и кавычки печатались как набраны.
\newcommand\vkr@setfamily[4]{#1{#3}[#4]\newfontfamily#2{#3}[#4]}

\IfFontExistsTF{Times New Roman}{%
  \vkr@setfamily\setmainfont\cyrillicfont{Times New Roman}{Ligatures=TeX}%
}{\IfFontExistsTF{Liberation Serif}{%
  \vkr@setfamily\setmainfont\cyrillicfont{Liberation Serif}{Ligatures=TeX}%
}{\IfFontExistsTF{XITS-Regular.otf}{%
  \ClassWarningNoLine{mtuci-vkr}{Шрифт Times New Roman не найден, использован XITS}%
  \vkr@setfamily\setmainfont\cyrillicfont{XITS}{Ligatures=TeX, Extension=.otf,
    UprightFont=*-Regular, BoldFont=*-Bold,
    ItalicFont=*-Italic, BoldItalicFont=*-BoldItalic}%
}{%
  \ClassWarningNoLine{mtuci-vkr}{Шрифт Times New Roman не найден, использован CMU Serif}%
  \IfFontExistsTF{cmunrm.otf}{%
    \vkr@setfamily\setmainfont\cyrillicfont{cmunrm.otf}{Ligatures=TeX, BoldFont=cmunbx.otf,
      ItalicFont=cmunti.otf, BoldItalicFont=cmunbi.otf}%
  }{%
    \vkr@setfamily\setmainfont\cyrillicfont{CMU Serif}{Ligatures=TeX}%
  }%
}}}

\IfFontExistsTF{Arial}{%
  \vkr@setfamily\setsansfont\cyrillicfontsf{Arial}{Ligatures=TeX}%
}{\IfFontExistsTF{Liberation Sans}{%
  \vkr@setfamily\setsansfont\cyrillicfontsf{Liberation Sans}{Ligatures=TeX}%
}{\IfFontExistsTF{cmunss.otf}{%
  \vkr@setfamily\setsansfont\cyrillicfontsf{cmunss.otf}{Ligatures=TeX, BoldFont=cmunsx.otf,
    ItalicFont=cmunsi.otf, BoldItalicFont=cmunso.otf}%
}{%
  \vkr@setfamily\setsansfont\cyrillicfontsf{CMU Sans Serif}{Ligatures=TeX}%
}}}

\IfFontExistsTF{Courier New}{%
  \vkr@setfamily\setmonofont\cyrillicfonttt{Courier New}{}%
}{\IfFontExistsTF{Liberation Mono}{%
  \vkr@setfamily\setmonofont\cyrillicfonttt{Liberation Mono}{}%
}{\IfFontExistsTF{cmuntt.otf}{%
  \vkr@setfamily\setmonofont\cyrillicfonttt{cmuntt.otf}{BoldFont=cmuntb.otf,
    ItalicFont=cmunit.otf, BoldItalicFont=cmuntx.otf}%
}{%
  \vkr@setfamily\setmonofont\cyrillicfonttt{CMU Typewriter Text}{}%
}}}

%% Математический шрифт в начертании Times; иначе остаётся Latin Modern Math.
\IfFontExistsTF{STIX Two Math}{%
  \setmathfont{STIX Two Math}%
}{\IfFontExistsTF{STIXTwoMath-Regular.otf}{%
  \setmathfont{STIXTwoMath-Regular.otf}%
}{\IfFontExistsTF{XITSMath-Regular.otf}{%
  \setmathfont{XITSMath-Regular.otf}%
}{}}}

%% ---------------------------------------------------------------------------
%% Язык
%% ---------------------------------------------------------------------------
\RequirePackage{polyglossia}
%% forceheadingpunctuation=false: номер заголовка без точки («1.1 Название»).
\setdefaultlanguage[forceheadingpunctuation=false]{russian}
\setotherlanguage{english}

%% ---------------------------------------------------------------------------
%% Абзац (Рекомендации, п. 7.3): отступ 1,25 см, выравнивание по ширине.
%% ---------------------------------------------------------------------------
\newlength\vkr@parindent
\setlength\vkr@parindent{1.25cm}
\setlength\parindent{\vkr@parindent}
\setlength\parskip{\z@}
\RequirePackage{indentfirst}
\tolerance=2000
\emergencystretch=2em
\clubpenalty=10000
\widowpenalty=10000
\raggedbottom
\AtBeginDocument{\frenchspacing}
\ifvkr@nohyphens
  \AtBeginDocument{\hyphenpenalty=10000 \exhyphenpenalty=10000 \sloppy}
\fi

%% ---------------------------------------------------------------------------
%% Графика, таблицы, вставка PDF
%% ---------------------------------------------------------------------------
\RequirePackage{graphicx}
\RequirePackage{xcolor}
\RequirePackage{array}
\RequirePackage{tabularx}
\RequirePackage{longtable}
\RequirePackage{multirow}
\RequirePackage{pdfpages}
\RequirePackage{keyval}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\newcolumntype{C}{>{\centering\arraybackslash}X}

%% Плавающие объекты: меньше пустых мест на странице.
\renewcommand\topfraction{0.9}
\renewcommand\bottomfraction{0.8}
\renewcommand\textfraction{0.1}
\renewcommand\floatpagefraction{0.75}
\setcounter{topnumber}{3}
\setcounter{bottomnumber}{2}
\setcounter{totalnumber}{4}
\renewcommand\fps@figure{htbp}
\renewcommand\fps@table{htbp}
\setlength\intextsep{12bp \@plus 2bp \@minus 2bp}
\setlength\textfloatsep{14bp \@plus 2bp \@minus 2bp}
\setlength\floatsep{12bp \@plus 2bp \@minus 2bp}

%% ---------------------------------------------------------------------------
%% Сведения о работе: \vkrsetup{ключ = значение, ...}
%% ---------------------------------------------------------------------------
\newcommand\vkrprogramcode{}
\newcommand\vkrprogramname{}
\newcommand\vkrdepartment{}
\newcommand\vkrdepartmentshort{}
\newcommand\vkrfaculty{Информационные технологии}
\newcommand\vkrtitle{Тема выпускной квалификационной работы}
\newcommand\vkrauthor{Фамилия Имя Отчество}
\newcommand\vkrauthorgenitive{Фамилии Имени Отчества}
\newcommand\vkrauthorshort{И.\,О.~Фамилия}
\newcommand\vkrgroup{группа}
\newcommand\vkrsupervisor{И.\,О.~Фамилия}
\newcommand\vkrsupervisordegree{}
\newcommand\vkrcity{Москва}
\newcommand\vkryear{\the\year}
\newcommand\vkr@contentspage{5}

\newcommand\vkr@setprogram[1]{%
  \def\vkr@tempa{#1}\def\vkr@tempb{09.03.01}\def\vkr@tempc{09.03.04}%
  \ifx\vkr@tempa\vkr@tempb
    \renewcommand\vkrprogramcode{09.03.01}%
    \renewcommand\vkrprogramname{Информатика и вычислительная техника}%
    \renewcommand\vkrdepartment{Математическая кибернетика и информационные технологии}%
    \renewcommand\vkrdepartmentshort{МКиИТ}%
  \else\ifx\vkr@tempa\vkr@tempc
    \renewcommand\vkrprogramcode{09.03.04}%
    \renewcommand\vkrprogramname{Программная инженерия}%
    \renewcommand\vkrdepartment{Программная инженерия}%
    \renewcommand\vkrdepartmentshort{ПИ}%
  \else
    \ClassError{mtuci-vkr}{Неизвестное направление `#1'}{%
      Ключ program принимает значения 09.03.01 и 09.03.04.}%
  \fi\fi}

\define@key{vkr}{program}{\vkr@setprogram{#1}}
\define@key{vkr}{department}{\renewcommand\vkrdepartment{#1}}
\define@key{vkr}{department-short}{\renewcommand\vkrdepartmentshort{#1}}
\define@key{vkr}{faculty}{\renewcommand\vkrfaculty{#1}}
\define@key{vkr}{title}{\renewcommand\vkrtitle{#1}}
\define@key{vkr}{author}{\renewcommand\vkrauthor{#1}}
\define@key{vkr}{author-genitive}{\renewcommand\vkrauthorgenitive{#1}}
\define@key{vkr}{author-short}{\renewcommand\vkrauthorshort{#1}}
\define@key{vkr}{group}{\renewcommand\vkrgroup{#1}}
\define@key{vkr}{supervisor}{\renewcommand\vkrsupervisor{#1}}
\define@key{vkr}{supervisor-degree}{\renewcommand\vkrsupervisordegree{#1}}
\define@key{vkr}{city}{\renewcommand\vkrcity{#1}}
\define@key{vkr}{year}{\renewcommand\vkryear{#1}}
\define@key{vkr}{contents-page}{\renewcommand\vkr@contentspage{#1}}
\newcommand\vkrsetup[1]{\setkeys{vkr}{#1}}
\vkr@setprogram{09.03.01}

%% Шапка с наименованием учредителя и университета (титульные листы).
\newcommand\vkrministry{%
  Министерство цифрового развития, связи и массовых коммуникаций Российской Федерации\\
  Ордена Трудового Красного Знамени\\
  федеральное государственное бюджетное образовательное учреждение\\
  высшего образования\\
  «Московский технический университет связи и информатики»\\
  (МТУСИ)}

%% Линия для подписи заданной длины.
\newcommand\vkrline[1]{\underline{\hspace{#1}}}

%% Вставка скана подписанного листа, если файл существует:
%% \vkrscan{scans/title.pdf}{что делать, если файла нет}
\newcommand\vkrscan[2]{%
  \IfFileExists{#1}{\includepdf[pages=-]{#1}}{#2}}

%% ---------------------------------------------------------------------------
%% Заголовки (Рекомендации, п. 7.3, 7.4; ГОСТ 7.32)
%% Разделы и подразделы: 14 пт, полужирный, с абзацного отступа, без точки
%% в конце, без переносов. Расстояние между заголовком и текстом, между
%% заголовками раздела и подраздела: три интервала (одна пустая строка при
%% полуторном интервале). Каждый раздел начинается с новой страницы.
%% ---------------------------------------------------------------------------
\setcounter{secnumdepth}{3}
\setcounter{tocdepth}{2}
\newcommand\vkr@headfont{\normalfont\normalsize\bfseries}
\newcommand\vkr@headstyle{%
  \vkr@headfont\raggedright\hyphenpenalty\@M\exhyphenpenalty\@M}
\newcommand\vkr@nohang{\def\@hangfrom##1{\noindent##1}}
\newif\ifvkr@appendix
\newcommand\vkr@appendixname{Приложение}

\renewcommand\chapter{%
  \clearpage\thispagestyle{plain}\global\@topnum\z@
  \@afterindenttrue\secdef\@chapter\@schapter}

\def\@chapter[#1]#2{%
  \refstepcounter{chapter}%
  \typeout{\ifvkr@appendix\vkr@appendixname\else Раздел\fi\space\thechapter}%
  \ifvkr@appendix
    \stepcounter{vkrtotappendices}%
    \addcontentsline{toc}{chapter}{\vkr@appendixname~\thechapter\ #1}%
  \else
    \addcontentsline{toc}{chapter}{\protect\numberline{\thechapter}#1}%
  \fi
  \@makechapterhead{#2}\@afterheading}

\def\@makechapterhead#1{%
  \ifvkr@appendix
    {\centering\vkr@headfont\hyphenpenalty\@M
     \vkr@appendixname~\thechapter\par\nobreak
     #1\par}%
  \else
    {\vkr@headstyle
     \noindent\hspace*{\vkr@parindent}\thechapter\hspace{0.5em}#1\par}%
  \fi
  \nobreak\vskip\baselineskip}

%% \chapter*{...}: заголовок структурного элемента без записи в содержание.
\def\@schapter#1{\@makeschapterhead{#1}\@afterheading}
\def\@makeschapterhead#1{%
  {\centering\vkr@headfont\hyphenpenalty\@M\MakeUppercase{#1}\par}%
  \nobreak\vskip\baselineskip}

%% Структурные элементы (ВВЕДЕНИЕ, ЗАКЛЮЧЕНИЕ и т. п.): по центру, прописными,
%% без номера, с новой страницы. \structural{...} добавляет запись
%% в содержание, \structural*{...} не добавляет.
\newcommand\structural{\@ifstar\vkr@structuralstar\vkr@structural}
\newcommand\vkr@structuralstar[1]{\chapter*{#1}}
\newcommand\vkr@structural[1]{%
  \clearpage\thispagestyle{plain}\global\@topnum\z@
  \csname phantomsection\endcsname
  \addcontentsline{toc}{chapter}{#1}%
  \@makeschapterhead{#1}\@afterindenttrue\@afterheading}

\renewcommand\@seccntformat[1]{\csname the#1\endcsname\hspace{0.5em}}
\renewcommand\section{\@startsection{section}{1}{\vkr@parindent}%
  {\baselineskip}{\baselineskip}{\vkr@headstyle\vkr@nohang}}
\renewcommand\subsection{\@startsection{subsection}{2}{\vkr@parindent}%
  {\baselineskip}{\baselineskip}{\vkr@headstyle\vkr@nohang}}
\renewcommand\subsubsection{\@startsection{subsubsection}{3}{\vkr@parindent}%
  {\baselineskip}{\baselineskip}{\vkr@headstyle\vkr@nohang}}

%% ---------------------------------------------------------------------------
%% Содержание. Номера страниц печатаются начиная со страницы содержания
%% (Рекомендации, п. 7.5); её номер задаётся ключом contents-page.
%% ---------------------------------------------------------------------------
\renewcommand\@dotsep{2}
\renewcommand\@pnumwidth{1.6em}
\renewcommand\@tocrmarg{2.4em}
\renewcommand*\l@chapter{\@dottedtocline{0}{0em}{1.2em}}
\renewcommand*\l@section{\@dottedtocline{1}{1.2em}{2.0em}}
\renewcommand*\l@subsection{\@dottedtocline{2}{3.2em}{2.8em}}
\renewcommand\tableofcontents{%
  \clearpage\setcounter{page}{\vkr@contentspage}%
  \structural*{Содержание}%
  \@starttoc{toc}}

%% ---------------------------------------------------------------------------
%% Приложения (Рекомендации, п. 7.12): обозначаются прописными русскими
%% буквами, кроме Ё, З, Й, О, Ч (и Ъ, Ы, Ь по ГОСТ 7.32); слово «Приложение»
%% и обозначение — вверху по центру, заголовок — на следующей строке.
%% Рисунки, таблицы и формулы нумеруются в пределах приложения: А.1, А.2.
%% ---------------------------------------------------------------------------
\newcommand\vkr@Asbuk[1]{\expandafter\vkr@@Asbuk\csname c@#1\endcsname}
\newcommand\vkr@@Asbuk[1]{%
  \ifcase#1\or А\or Б\or В\or Г\or Д\or Е\or Ж\or И\or К\or Л\or М\or Н\or
  П\or Р\or С\or Т\or У\or Ф\or Х\or Ц\or Ш\or Щ\or Э\or Ю\or Я\else\@ctrerr\fi}
\newcommand\vkr@asbuk[1]{\expandafter\vkr@@asbuk\csname c@#1\endcsname}
\newcommand\vkr@@asbuk[1]{%
  \ifcase#1\or а\or б\or в\or г\or д\or е\or ж\or и\or к\or л\or м\or н\or
  п\or р\or с\or т\or у\or ф\or х\or ц\or ш\or щ\or э\or ю\or я\else\@ctrerr\fi}

\newcounter{vkrtotappendices}
\renewcommand\appendix{%
  \clearpage
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@mainpages{\the\numexpr\value{page}-1\relax}}%
  \vkr@appendixtrue
  \setcounter{chapter}{0}\setcounter{section}{0}%
  \gdef\thechapter{\vkr@Asbuk{chapter}}}

%% ---------------------------------------------------------------------------
%% Подписи (Рекомендации, п. 7.8, 7.9)
%% Таблица: «Таблица 2.1 – Название», над таблицей, слева.
%% Рисунок: «Рисунок 2.1 – Название», под рисунком, по центру.
%% Разделитель можно заменить: \renewcommand\vkrcaptionsep{ - }.
%% ---------------------------------------------------------------------------
\RequirePackage{caption}
\newcommand\vkrcaptionsep{\ \textendash\ }
\DeclareCaptionLabelSeparator{vkrsep}{\vkrcaptionsep}
\captionsetup{font=normalsize, labelsep=vkrsep}
\captionsetup[figure]{name=Рисунок, justification=centering,
                      position=bottom, skip=6bp}
\captionsetup[table]{name=Таблица, justification=raggedright,
                     singlelinecheck=false, position=top, skip=4bp}
\captionsetup[lstlisting]{justification=raggedright,
                          singlelinecheck=false, position=top, skip=4bp}
\setlength\LTleft{\z@}
\setlength\LTright{\z@}
\setlength\LTpre{12bp}
\setlength\LTpost{12bp}

%% ---------------------------------------------------------------------------
%% Перечисления: каждый элемент с абзацного отступа; маркер — тире;
%% нумерованные — «1)», вложенные — «а)».
%% ---------------------------------------------------------------------------
\RequirePackage{enumitem}
\AddEnumerateCounter{\vkr@asbuk}{\vkr@@asbuk}{щ}
\setlist{nosep}
\setlist[itemize,1]{label=\textendash, wide=\vkr@parindent, labelsep=0.5em}
\setlist[itemize,2]{label=\textendash, wide=2\vkr@parindent, labelsep=0.5em}
\setlist[enumerate,1]{label=\arabic*), wide=\vkr@parindent, labelsep=0.5em}
\setlist[enumerate,2]{label=\vkr@asbuk*), wide=2\vkr@parindent, labelsep=0.5em}

%% Расшифровка обозначений под формулой (Рекомендации, п. 7.10):
%% \begin{where} $T$ --- время, с;\\ $N$ --- число заявок. \end{where}
\newlength\vkr@wherewidth
\newenvironment{where}{%
  \settowidth\vkr@wherewidth{где\ }%
  \begin{list}{}{%
    \setlength\labelwidth{\vkr@wherewidth}\setlength\labelsep{\z@}%
    \setlength\leftmargin{\vkr@wherewidth}\setlength\itemindent{\z@}%
    \setlength\topsep{\z@}\setlength\partopsep{\z@}%
    \setlength\parsep{\z@}\setlength\itemsep{\z@}}%
  \item[где\hfill]}{\end{list}}

%% ---------------------------------------------------------------------------
%% Листинги: моноширинный шрифт 10 пт (в строке помещается 80 знаков),
%% одинарный интервал; подпись
%% «Листинг А.1 – Название» над листингом, слева.
%% ---------------------------------------------------------------------------
\RequirePackage{upquote}
\RequirePackage{listings}
\renewcommand\lstlistingname{Листинг}
\lstset{
  basicstyle=\ttfamily\fontsize{10bp}{12bp}\selectfont,
  columns=fixed,
  basewidth=0.6em,
  keepspaces=true,
  breaklines=true,
  breakatwhitespace=false,
  showstringspaces=false,
  tabsize=4,
  captionpos=t,
  upquote=true,
  literate={-}{{-}}1,
  aboveskip=10bp,
  belowskip=10bp,
  xleftmargin=0pt,
}

%% ---------------------------------------------------------------------------
%% Список использованных источников (Рекомендации, п. 7.11)
%% Источники описываются в преамбуле командами \vkrsource{ключ}{описание};
%% список печатается командой \vkrprintsources в порядке первого упоминания
%% источника в тексте. Ссылка в тексте: \cite{ключ} -> [4],
%% \cite[с.~132]{ключ} -> [6, с. 132]. BibTeX и biber не используются.
%% ---------------------------------------------------------------------------
\newcount\vkr@srcnum
\newcommand\vkr@srclist{}        % все описанные источники: {k1}{k2}...
\newcommand\vkr@citelist{}       % упомянутые в тексте, по порядку: {k1}{k2}...
\newcommand\vkr@citelist@new{}   % то же по итогам текущего прогона
\newif\ifvkr@auxreread

\newcommand\vkrsource[2]{%
  \@ifundefined{vkr@src@\detokenize{#1}}{%
    \@namedef{vkr@src@\detokenize{#1}}{#2}%
    \g@addto@macro\vkr@srclist{{#1}}%
  }{%
    \ClassError{mtuci-vkr}{Источник с ключом `#1' описан дважды}{%
      Ключ каждого источника в sources.tex должен быть уникальным.}}}
\@onlypreamble\vkrsource

%% Запись \citation{ключ} из .aux: при чтении в начале документа источникам
%% присваиваются номера, при повторном чтении в конце — проверяется порядок.
\def\citation#1{%
  \@for\vkr@key:=#1\do{%
    \ifvkr@auxreread
      \expandafter\vkr@addcite@new\expandafter{\vkr@key}%
    \else
      \expandafter\vkr@addcite\expandafter{\vkr@key}%
    \fi}}

\newcommand\vkr@addcite[1]{%
  \@ifundefined{vkr@cited@\detokenize{#1}}{%
    \global\@namedef{vkr@cited@\detokenize{#1}}{}%
    \@ifundefined{vkr@src@\detokenize{#1}}{}{%
      \global\advance\vkr@srcnum\@ne
      \expandafter\xdef\csname b@#1\endcsname{\the\vkr@srcnum}%
      \xdef\vkr@citelist{\vkr@citelist{#1}}}%
  }{}}

\newcommand\vkr@addcite@new[1]{%
  \@ifundefined{vkr@cited@new@\detokenize{#1}}{%
    \global\@namedef{vkr@cited@new@\detokenize{#1}}{}%
    \@ifundefined{vkr@src@\detokenize{#1}}{}{%
      \xdef\vkr@citelist@new{\vkr@citelist@new{#1}}}%
  }{}}

\AtEndDocument{\global\vkr@auxrereadtrue}
\AddToHook{enddocument/afteraux}{%
  \ifx\vkr@citelist\vkr@citelist@new\else
    \ClassWarningNoLine{mtuci-vkr}{%
      Состав или порядок ссылок на источники изменился.\MessageBreak
      Запустите сборку ещё раз}%
  \fi}

\newcommand\vkr@sourceanchor[1]{%
  \@ifundefined{hyper@anchorstart}{}{%
    \Hy@raisedlink{\hyper@anchorstart{cite.#1}\hyper@anchorend}}}

\newcommand\vkrsourcesname{Список использованных источников}
\newcommand\vkrprintsources{%
  \structural{\vkrsourcesname}%
  \ifnum\vkr@srcnum>\z@
    \begin{enumerate}[label=\arabic*., wide=\vkr@parindent, labelsep=0.5em]
      \expandafter\@tfor\expandafter\vkr@key\expandafter:\expandafter=%
        \vkr@citelist\do{%
          \item\vkr@sourceanchor{\vkr@key}%
          \csname vkr@src@\vkr@key\endcsname}%
    \end{enumerate}%
  \else
    \ClassWarningNoLine{mtuci-vkr}{%
      Список источников пуст: в тексте нет ссылок \string\cite\space
      либо требуется повторная сборка}%
  \fi
  \expandafter\@tfor\expandafter\vkr@key\expandafter:\expandafter=%
    \vkr@srclist\do{%
      \@ifundefined{vkr@cited@\vkr@key}{%
        \ClassWarningNoLine{mtuci-vkr}{%
          Источник `\vkr@key' не упомянут в тексте и в список не включён}%
      }{}}}

%% ---------------------------------------------------------------------------
%% Итоговые числа для аннотации: страниц, рисунков, таблиц, источников,
%% приложений. Значения берутся из предыдущего прогона (через .aux).
%% ---------------------------------------------------------------------------
\newcounter{vkrtotfigures}
\newcounter{vkrtottables}
\AddToHook{env/figure/begin}{\stepcounter{vkrtotfigures}}
\AddToHook{env/table/begin}{\stepcounter{vkrtottables}}
\AddToHook{env/longtable/begin}{\stepcounter{vkrtottables}}
\AtEndDocument{%
  \clearpage
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@pages{\the\numexpr\value{page}-1\relax}}%
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@figures{\arabic{vkrtotfigures}}}%
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@tables{\arabic{vkrtottables}}}%
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@appendices{\arabic{vkrtotappendices}}}%
  \immediate\write\@auxout{%
    \string\gdef\string\vkr@aux@sources{\the\vkr@srcnum}}}
\newcommand\vkr@auxvalue[1]{\@ifundefined{vkr@aux@#1}{??}{\@nameuse{vkr@aux@#1}}}
\newcommand\vkrtotalpages{\vkr@auxvalue{pages}}
\newcommand\vkrmainpages{\vkr@auxvalue{mainpages}}
\newcommand\vkrtotalfigures{\vkr@auxvalue{figures}}
\newcommand\vkrtotaltables{\vkr@auxvalue{tables}}
\newcommand\vkrtotalappendices{\vkr@auxvalue{appendices}}
\newcommand\vkrtotalsources{\the\vkr@srcnum}

%% ---------------------------------------------------------------------------
%% Гиперссылки и сведения PDF (подключаются последними)
%% ---------------------------------------------------------------------------
\RequirePackage[hidelinks, unicode, bookmarksnumbered]{hyperref}
\urlstyle{same}
\AtBeginDocument{%
  \hypersetup{pdftitle={\vkrtitle}, pdfauthor={\vkrauthor}}}

\endinput
