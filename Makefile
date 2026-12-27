PROJECTS := $(notdir $(wildcard projects/*))
PROJECT ?= $(lastword $(sort $(PROJECTS)))

.PHONY: help preview clean

help:
	@echo "make preview   Probe in niedriger Aufloesung nach videos/"
	@echo "make clean     build/ und Caches loeschen (videos/ bleibt)"
	@echo "Projekt waehlen: PROJECT=<ordner> (Standard: $(PROJECT))"

preview:
	$(MAKE) -C projects/$(PROJECT) preview

clean:
	rm -rf build
	find shared projects -name __pycache__ -type d -prune -exec rm -r {} +
