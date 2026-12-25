from manim import DOWN, Tex, config

BACKGROUND = "#0e1116"
TEXT = "#e8e6e3"
NUCLEUS = "#ff7b54"
ELECTRON = "#58c4dd"
CLASSICAL = "#aab0ba"
WRONG = "#e05a5a"
DENSITY = "#f4d35e"

LINE = 4
THIN = 2
LABEL_SIZE = 36
CAPTION_SIZE = 46
FORMULA_SIZE = 46

config.background_color = BACKGROUND


def label(text, color=TEXT, size=LABEL_SIZE):
    return Tex(text, color=color, font_size=size)


def caption(text):
    return label(text, size=CAPTION_SIZE).to_edge(DOWN, buff=0.35)


PHASE_PLUS = ELECTRON
PHASE_MINUS = "#d68cf0"

LAND = "#1e2e25"
BORDER = "#6f9280"
BORDER_FINE = "#33473c"
PLANT = "#62b375"
PLANT_NEW = "#e2f57a"
MUTED = "#9aa89f"
