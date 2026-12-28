"""Render the two thumbnails from the Carina mosaic."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from camera import frame, pyramid

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build" / HERE.name
FONT = "/usr/share/fonts/noto/NotoSans-{}.ttf"
YELLOW, WHITE, GREY = (255, 210, 30), (255, 255, 255), (215, 215, 215)

# (text, weight, size, colour, height of the line centre as a part of the image)
WIDE = [
    ("ROMAN", "Bold", 470, WHITE, 0.37),
    ("Die ersten Bilder", "Bold", 225, YELLOW, 0.60),
    ("Das Universum in 4K", "Regular", 120, WHITE, 0.74),
    ("Carinanebel · NASA, STScI, Caltech/IPAC", "Regular", 52, GREY, 0.955),
]
UPRIGHT = [
    ("ROMAN", "Bold", 540, WHITE, 0.17),
    ("Die ersten Bilder", "Bold", 215, YELLOW, 0.30),
    ("Das Universum in 4K", "Regular", 130, WHITE, 0.37),
    ("Carinanebel · NASA, STScI, Caltech/IPAC", "Regular", 66, GREY, 0.955),
]


def thumbnail(screen, view, lines):
    levels = pyramid(HERE / "local" / "bilder" / "carina.jpg", BUILD / "levels/carina")
    rows, columns = levels[0].shape[:2]
    u, v, width = view
    image = frame(levels, u * columns, v * rows, width * columns, screen)
    upright = screen[1] > screen[0]
    text = Image.new("RGBA", screen)
    draw = ImageDraw.Draw(text)
    for words, weight, size, colour, at in lines:
        font = ImageFont.truetype(FONT.format(weight), size)
        centred = upright or at > 0.9
        anchor = ("m" if centred else "l") + "m"
        x = screen[0] / 2 if centred else screen[0] * 0.05
        if not upright and at > 0.9:
            x, anchor = screen[0] * 0.985, "rm"
        draw.text((x, screen[1] * at), words, font=font, fill=colour, anchor=anchor)
    shade = text.getchannel("A").filter(ImageFilter.GaussianBlur(75))
    halo = Image.new("RGBA", screen)
    halo.putalpha(shade.point(lambda a: min(a * 2, 170)))
    image.paste(halo, (0, 0), halo)
    image.paste(text, (0, 0), text)
    return image


def main():
    name = ROOT / "videos" / HERE.name
    for suffix, screen, view, lines in (
        ("", (3840, 2160), (0.52, 0.60, 0.55), WIDE),
        ("-short", (2160, 3840), (0.55, 0.64, 0.24), UPRIGHT),
    ):
        image = thumbnail(screen, view, lines)
        image.save(f"{name}{suffix}-thumbnail.png")
        image.save(f"{name}{suffix}-thumbnail.jpg", quality=82)


if __name__ == "__main__":
    main()
