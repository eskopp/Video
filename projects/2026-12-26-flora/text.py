import unicodedata

from manim import Tex

from style import TEXT


def latin(text):
    text = unicodedata.normalize("NFC", text)
    text = text.translate(str.maketrans("\u02bb\u02bc\u2018\u2019", "''''"))
    return "".join(
        c if ord(c) < 256 else unicodedata.normalize("NFKD", c)[0] for c in text
    )


def tex(text, size=36, color=TEXT):
    text = latin(text)
    escaped = text.replace("&", r"\&").replace("_", r"\_").replace("%", r"\%")
    return Tex(escaped, font_size=size, color=color)
