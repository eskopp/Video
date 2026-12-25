PROJECTS := $(notdir $(wildcard projects/*))
PROJECT ?= $(lastword $(sort $(PROJECTS)))
QUALITY ?= l

.PHONY: help preview showcase final clean

help:
	@echo "make preview   Probe in niedriger Aufloesung nach videos/"
	@echo "make final     1080p60 nach videos/"
	@echo "make showcase  kurze Vorschau der Orbitalkoerper (720p)"
	@echo "make clean     build/ und Caches loeschen (videos/ bleibt)"
	@echo "Projekt waehlen: PROJECT=<ordner> (Standard: $(PROJECT))"

preview:
	$(MAKE) -C projects/$(PROJECT) render QUALITY=$(QUALITY)

final:
	$(MAKE) -C projects/$(PROJECT) render QUALITY=h

clean:
	rm -rf build
	find shared projects -name __pycache__ -type d -prune -exec rm -r {} +

showcase:
	$(MAKE) -C projects/$(PROJECT) showcase
