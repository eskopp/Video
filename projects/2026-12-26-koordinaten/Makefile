NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= m
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: render check final short dummy voice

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

SIZE ?= 720,1280

# make short SIZE=2160,3840 QUALITY=k for the final version
short: check
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) -r $(SIZE) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(NAME)-short short.py Short
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(NAME)-short.mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/

# the whole film with the narration as subtitles in a strip below the picture
DUMMY := $(ROOT)/build/$(NAME)/dummy

dummy: check
	mkdir -p $(DUMMY) $(ROOT)/videos
	SUBTITLES=$(DUMMY)/text.srt PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -qm --disable_caching --media_dir $(DUMMY) -o film film.py Film
	ffmpeg -v error -y -i "$$(find $(DUMMY)/videos -name film.mp4)" -vf "scale=1110:624,pad=1280:720:84:0,fillborders=left=84:right=86:bottom=96:mode=smear,subtitles=$(DUMMY)/text.srt:force_style='FontSize=13,MarginV=5,MarginL=10,MarginR=10'" $(ROOT)/videos/$(NAME)-dummy.mp4

VOICE_DIR := $(ROOT)/build/$(NAME)/voice

# film timed to the recordings in local/, QUALITY=k for the final version
voice: check
	$(PYTHON) voice.py prepare $(VOICE_DIR)
	VOICE=$(VOICE_DIR) PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(VOICE_DIR) -o film film.py Film
	mkdir -p $(ROOT)/videos
	$(PYTHON) voice.py mix $(VOICE_DIR) "$$(find $(VOICE_DIR)/videos -name film.mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/$(NAME)-ton.mp4
