NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= m
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: render check final

$(PYTHON):
	/usr/bin/python -m venv --system-site-packages $(ROOT)/.venv

check: | $(PYTHON)
	$(PYTHON) check_math.py

# CHAPTER=3 renders a single chapter; the narration is written by a full run
CHAPTER ?=
OUTPUT := $(NAME)-q$(QUALITY)$(if $(CHAPTER),-kapitel$(CHAPTER))

render: check
	CHAPTER=$(CHAPTER) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(OUTPUT) film.py Film
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(OUTPUT).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/

final:
	$(MAKE) render QUALITY=k
