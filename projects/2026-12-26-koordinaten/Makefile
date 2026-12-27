NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= m
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: render check final dummy voice short thumbnail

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

# the whole film with the narration as subtitles in a strip below the picture
DUMMY := $(ROOT)/build/$(NAME)/dummy

dummy: check
	mkdir -p $(DUMMY) $(ROOT)/videos
	SUBTITLES=$(DUMMY)/text.srt PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -qm --disable_caching --media_dir $(DUMMY) -o film film.py Film
	ffmpeg -v error -y -i "$$(find $(DUMMY)/videos -name film.mp4)" -vf "scale=1110:624,pad=1280:720:84:0,fillborders=left=84:right=86:bottom=96:mode=smear,subtitles=$(DUMMY)/text.srt:force_style='FontSize=13,MarginV=5,MarginL=10,MarginR=10'" $(ROOT)/videos/$(NAME)-dummy.mp4

VOICE_DIR := $(ROOT)/build/$(NAME)/voice
SHORT_DIR := $(ROOT)/build/$(NAME)/voice-short
SIZE ?= 720,1280

# film and short timed to the recordings in local/, QUALITY=k for the final version
voice: check
	$(PYTHON) voice.py prepare local/fuer-chatty $(VOICE_DIR)
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) voice.py render $(VOICE_DIR) $(QUALITY)
	$(PYTHON) voice.py mix $(VOICE_DIR) $(VOICE_DIR)/film.mp4 $(ROOT)/videos/$(NAME)-q$(QUALITY).mp4

# make short SIZE=2160,3840 QUALITY=k for the final version
short: check
	$(PYTHON) voice.py prepare local/fuer-chatty-short $(SHORT_DIR)
	VOICE=$(SHORT_DIR) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) -r $(SIZE) --disable_caching --media_dir $(SHORT_DIR) -o short short.py Short
	$(PYTHON) voice.py mix $(SHORT_DIR) "$$(find $(SHORT_DIR)/videos -name short.mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-short$(if $(filter k,$(QUALITY)),-4k).mp4

thumbnail: | $(PYTHON)
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -s -r 3840,2160 --media_dir $(ROOT)/build/$(NAME)/thumbnail -o $(NAME)-thumbnail thumbnail.py Thumbnail
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/thumbnail -name '$(NAME)-thumbnail*.png' -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-thumbnail.png
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -s -r 2160,3840 --media_dir $(ROOT)/build/$(NAME)/thumbnail -o $(NAME)-short-thumbnail thumbnail_short.py ShortThumbnail
	cp "$$(find $(ROOT)/build/$(NAME)/thumbnail -name '$(NAME)-short-thumbnail*.png' -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-short-thumbnail.png
