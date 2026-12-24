ROOT := ../..
NAME := $(notdir $(CURDIR))
BUILD := $(ROOT)/build/$(NAME)
BLENDER ?= blender
RENDER = $(BLENDER) --background --factory-startup --python-exit-code 1 \
	--python $(ROOT)/shared/blender/render.py -- --project $(NAME)

.PHONY: assets preview render clean

assets:
	@python3 $(ROOT)/scripts/fetch_assets.py assets/downloads.json

preview: assets
	$(RENDER) --mode preview

render: assets
	$(RENDER) --mode final

clean:
	rm -rf $(BUILD)
