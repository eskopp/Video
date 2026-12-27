ROOT := $(abspath ../..)
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: preview short

preview:
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) build.py

short:
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) build.py --short

.PHONY: final
final:
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) build.py --4k
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) build.py --4k --short
