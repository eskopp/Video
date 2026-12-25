NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= l
CHAPTER ?=
OUTPUT := $(NAME)-q$(QUALITY)$(if $(CHAPTER),-kapitel$(CHAPTER))
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: render check final

final:
	$(MAKE) render QUALITY=h

check:
	$(PYTHON) check_physics.py

render: check
	CHAPTER=$(CHAPTER) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(OUTPUT) film.py Film
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(OUTPUT).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/

$(PYTHON):
	/usr/bin/python -m venv --system-site-packages $(ROOT)/.venv
	$(PYTHON) -m pip install -q -r requirements.txt

check: | $(PYTHON)

showcase: check
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -qm --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(NAME)-orbitalkoerper showcase.py Showcase
	mkdir -p $(ROOT)/videos
	cp $(ROOT)/build/$(NAME)/videos/showcase/720p30/$(NAME)-orbitalkoerper.mp4 $(ROOT)/videos/

.PHONY: showcase
