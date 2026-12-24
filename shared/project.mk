ROOT := ../..
NAME := $(notdir $(CURDIR))
BUILD := $(ROOT)/build/$(NAME)
BLENDER ?= blender
ENGINE ?= blender
RENDER = $(BLENDER) --background --factory-startup --python-exit-code 1 \
	--python $(ROOT)/shared/blender/render.py -- --project $(NAME)

MANIM = PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$(ROOT)/shared/manim manim render \
	--media_dir $(BUILD)/manim --output_file film scenes/film_manim.py Film

.PHONY: assets preview render clean

assets:
	@python3 $(ROOT)/scripts/fetch_assets.py assets/downloads.json

ifeq ($(ENGINE),manim)
preview: assets
	$(MANIM) --resolution 640,360 --frame_rate 8
	cp $(BUILD)/manim/videos/film_manim/360p8/film.mp4 $(BUILD)/preview-manim.mp4

render: assets
	$(MANIM) --resolution 1920,1080 --frame_rate 24
	cp $(BUILD)/manim/videos/film_manim/1080p24/film.mp4 $(ROOT)/videos/$(NAME)-manim.mp4
else ifeq ($(ENGINE),blender)
preview: assets
	$(RENDER) --mode preview

render: assets
	$(RENDER) --mode final
else
$(error ENGINE muss blender oder manim sein)
endif

clean:
	rm -rf $(BUILD)
