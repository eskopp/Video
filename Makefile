PROJECT ?=
PROJECTS := $(notdir $(wildcard projects/*))

.PHONY: help list check preview render clean require-project

help:
	@echo "make list                    Videoprojekte anzeigen"
	@echo "make check                   Struktur und Abhängigkeiten prüfen"
	@echo "make preview PROJECT=<name>  Vorschau nach build/ rendern"
	@echo "make render PROJECT=<name>   finales Video nach videos/ rendern"
	@echo "make clean PROJECT=<name>    temporäre Renderdateien entfernen"
	@echo "ENGINE=blender|manim         Render-Engine, Standard: blender"

list:
	@printf '%s\n' $(PROJECTS)

check:
	@python3 scripts/check.py

require-project:
	@test -n "$(filter $(PROJECT),$(PROJECTS))" || \
		{ echo "PROJECT fehlt oder ist unbekannt. Vorhanden: $(PROJECTS)"; exit 1; }

preview render clean: require-project
	@$(MAKE) --no-print-directory -C projects/$(PROJECT) $@
