NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= l
SCENE := OrbitalTest

.PHONY: render

render:
	PYTHONPATH=$(ROOT)/shared/manim manim -q$(QUALITY) --media_dir $(ROOT)/build/$(NAME) -o $(NAME)-q$(QUALITY) orbital_test.py $(SCENE)
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(NAME)-q$(QUALITY).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/
