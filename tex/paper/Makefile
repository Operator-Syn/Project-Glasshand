# Paper build. The source tree stays clean: no build product is ever a source
# file, and `make clean` returns the directory to a fresh checkout.
PAPER := main

.PHONY: all build check clean

all: build check

build:
	latexmk -pdf -interaction=nonstopmode -file-line-error $(PAPER).tex

check: build
	python3 tools/check_paper.py .

clean:
	latexmk -C $(PAPER).tex
	rm -rf svg-inkscape
