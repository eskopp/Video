ROOT := $(abspath ../..)
RENDER := PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(ROOT)/.venv/bin/python render.py

.PHONY: preview short final

preview:
	$(RENDER)

short:
	$(RENDER) --short

final:
	$(RENDER) --4k
	$(RENDER) --4k --short
