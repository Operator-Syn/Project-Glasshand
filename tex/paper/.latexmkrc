# latexmk configuration. Kept in the tree so every build is the same build.
$pdf_mode   = 1;
$pdflatex   = 'pdflatex -shell-escape -interaction=nonstopmode -file-line-error %O %S';
$max_repeat = 5;
