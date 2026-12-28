"""Typeset the captions with Manim on a transparent background."""

import numpy as np
from PIL import Image, ImageFilter

from manim import DOWN, LEFT, ORIGIN, Camera, Tex, VGroup, tempconfig

from style import TEXT


def caption(first, second, screen):
    """A screen sized RGBA layer: the text and a soft shadow to keep it legible."""
    width, height = screen
    upright = height > width
    frame = (4.5, 8.0) if upright else (8.0 * width / height, 8.0)
    settings = {
        "pixel_width": width,
        "pixel_height": height,
        "frame_width": frame[0],
        "frame_height": frame[1],
        "background_opacity": 0,
    }
    with tempconfig(settings):
        sizes = (30, 23) if upright else (42, 31)
        lines = [
            Tex(rf"\textsf{{{text}}}", color=TEXT, font_size=size)
            for text, size in zip((first, second), sizes)
            if text
        ]
        group = VGroup(*lines).arrange(
            DOWN, buff=0.14, aligned_edge=ORIGIN if upright else LEFT
        )
        if upright:
            # above the Shorts title area and clear of the buttons on the right
            group.move_to((-0.15, -1.7, 0))
        else:
            group.to_corner(DOWN + LEFT, buff=0.55)
        camera = Camera()
        camera.capture_mobjects([group])
        text = Image.fromarray(np.asarray(camera.pixel_array).copy(), "RGBA")
    blur = min(width, height) / 90
    shade = text.getchannel("A").filter(ImageFilter.GaussianBlur(blur))
    shadow = Image.new("RGBA", screen)
    shadow.putalpha(shade.point(lambda a: min(int(a * 2.2), 215)))
    shadow.alpha_composite(text)
    return shadow
