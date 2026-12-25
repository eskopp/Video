from manim import DOWN, Tex, config

BACKGROUND = "#0e1116"
TEXT = "#e8e6e3"
NUCLEUS = "#ff7b54"
ELECTRON = "#58c4dd"
CLASSICAL = "#8a8f98"
WRONG = "#e05a5a"
DENSITY = "#f4d35e"

LINE = 3
THIN = 1.5
LABEL_SIZE = 30
CAPTION_SIZE = 34
FORMULA_SIZE = 40

config.background_color = BACKGROUND


def label(text, color=TEXT, size=LABEL_SIZE):
    return Tex(text, color=color, font_size=size)


def caption(text):
    return label(text, size=CAPTION_SIZE).to_edge(DOWN, buff=0.35)
