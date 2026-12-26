NAME := $(notdir $(CURDIR))
ROOT := $(abspath ../..)
QUALITY ?= m
PYTHON := $(ROOT)/.venv/bin/python

.PHONY: render check final

$(PYTHON):
	/usr/bin/python -m venv --system-site-packages $(ROOT)/.venv

check: | $(PYTHON)
	$(PYTHON) check_math.py

# the full film does not exist yet, so this renders the sample
render: check
	PYTHONPATH=$(ROOT)/shared/manim:$(CURDIR) $(PYTHON) -m manim -q$(QUALITY) --disable_caching --media_dir $(ROOT)/build/$(NAME) -o $(NAME)-probe-q$(QUALITY) probe.py Probe
	mkdir -p $(ROOT)/videos
	cp "$$(find $(ROOT)/build/$(NAME)/videos -name $(NAME)-probe-q$(QUALITY).mp4 -printf "%T@ %p\n" | sort -n | tail -1 | cut -d" " -f2-)" $(ROOT)/videos/

final:
	@echo "Erst nach Freigabe der Probe." && false
