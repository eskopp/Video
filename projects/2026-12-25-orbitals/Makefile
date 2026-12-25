NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= l
CHAPTER ?=
OUTPUT := $(NAME)-q$(QUALITY)$(if $(CHAPTER),-kapitel$(CHAPTER))

.PHONY: render check

check:
	python3 check_physics.py

render: check
	CHAPTER=$(CHAPTER) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(OUTPUT) film.py Film
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(OUTPUT).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/
