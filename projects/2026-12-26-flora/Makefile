NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= l
CHAPTER ?=
FLORA_DIR ?= $(lastword $(sort $(filter-out %.zip,$(wildcard $(HOME)/Downloads/flora_incognita_*))))
OUTPUT := $(NAME)-q$(QUALITY)$(if $(CHAPTER),-kapitel$(CHAPTER))
PYTHON := $(ROOT)/.venv/bin/python
STAMP := $(ROOT)/.venv/.$(NAME)

.PHONY: data render final

$(STAMP): requirements.txt
	test -x $(PYTHON) || /usr/bin/python -m venv --system-site-packages $(ROOT)/.venv
	$(PYTHON) -m pip install -q -r requirements.txt
	touch $(STAMP)

data: $(STAMP)
	$(PYTHON) fetch_maps.py
	FLORA_DIR=$(FLORA_DIR) $(PYTHON) prepare.py

render: data
	CHAPTER=$(CHAPTER) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(OUTPUT) film.py Film
	mkdir -p $(ROOT)/videos
	$(PYTHON) add_music.py "$$(find $(ROOT)/build/$(NAME)/videos -name $(OUTPUT).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(OUTPUT).mp4

final:
	$(MAKE) render QUALITY=k
