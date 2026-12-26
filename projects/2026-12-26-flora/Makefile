NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= l
CHAPTER ?=
FLORA_DIR ?= $(lastword $(sort $(filter-out %.zip,$(wildcard $(HOME)/Downloads/flora_incognita_*))))
OUTPUT := $(NAME)-q$(QUALITY)$(if $(CHAPTER),-kapitel$(CHAPTER))
PYTHON := $(ROOT)/.venv/bin/python
STAMP := $(ROOT)/.venv/.$(NAME)

.PHONY: data render final short thumbnail

$(STAMP): requirements.txt
	test -x $(PYTHON) || /usr/bin/python -m venv --system-site-packages $(ROOT)/.venv
	$(PYTHON) -m pip install -q -r requirements.txt
	touch $(STAMP)

data: $(STAMP)
	$(PYTHON) fetch_data.py
	FLORA_DIR=$(FLORA_DIR) $(PYTHON) prepare.py

render: data
	CHAPTER=$(CHAPTER) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(OUTPUT) film.py Film
	mkdir -p $(ROOT)/videos
	$(PYTHON) add_music.py "$$(find $(ROOT)/build/$(NAME)/videos -name $(OUTPUT).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(OUTPUT).mp4

final:
	$(MAKE) render QUALITY=k

# vertical, under a minute; "make short SHORT_QUALITY=--resolution=1080,1920\ --frame_rate=60" for upload
SHORT_QUALITY ?= --resolution=540,960 --frame_rate=15

short: data
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim $(SHORT_QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME)/short -o $(NAME)-short short.py Short
	mkdir -p $(ROOT)/videos
	$(PYTHON) add_music.py "$$(find $(ROOT)/build/$(NAME)/short/videos -name $(NAME)-short.mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-short.mp4

thumbnail: data
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -s --resolution=1280,720 --media_dir $(ROOT)/build/$(NAME)/thumbnail -o $(NAME)-thumbnail thumbnail.py Thumbnail
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/thumbnail -name '$(NAME)-thumbnail*.png' -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-thumbnail.png
