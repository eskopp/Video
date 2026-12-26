PROJECTS := $(notdir $(wildcard projects/*))
PROJECT ?= $(lastword $(sort $(PROJECTS)))
QUALITY ?= l
CHAPTER ?=

.PHONY: help data preview showcase final clean

help:
	@echo "make preview   Probe in niedriger Aufloesung nach videos/"
	@echo "make data      Export aufbereiten (Datenvideos)"
	@echo "make final     Endfassung nach videos/ (Orbitale 1080p60, Flora 4K60)"
	@echo "make showcase  kurze Vorschau der Orbitalkoerper (720p)"
	@echo "make clean     build/ und Caches loeschen (videos/ bleibt)"
	@echo "Projekt waehlen: PROJECT=<ordner> (Standard: $(PROJECT))"

preview:
	$(MAKE) -C projects/$(PROJECT) render QUALITY=$(QUALITY) CHAPTER=$(CHAPTER)

final:
	$(MAKE) -C projects/$(PROJECT) final

data:
	$(MAKE) -C projects/$(PROJECT) data

clean:
	rm -rf build
	find shared projects -name __pycache__ -type d -prune -exec rm -r {} +

showcase:
	$(MAKE) -C projects/$(PROJECT) showcase
