"""Still images for the video platforms, rendered with `make thumbnail`."""

from common import *

RADII = (0.85, 1.7, 2.55, 3.4)
ORIGIN = np.array([-3.3, 0.0, 0.0])
PHI0 = 37 * DEGREES


def polar(rho, phi):
    return ORIGIN + rho * np.array([np.cos(phi), np.sin(phi), 0])


def glow(line):
    width = line.get_stroke_width()
    halo = [
        line.copy().set_stroke(width=width * k, opacity=opacity)
        for k, opacity in ((4, 0.08), (2.6, 0.1), (1.7, 0.14))
    ]
    return VGroup(*halo, line)


def symbol(name, centre, size):
    mark = eq(name, size=size).move_to(centre)
    return mark.set_stroke(BACKGROUND, 16, background=True)


def figure():
    group = VGroup()
    rays = [path([ORIGIN, polar(3.6, k * TAU / 12)], PHI, 5, 0.55) for k in range(12)]
    circles = [
        glow(Circle(r, color=RHO).move_to(ORIGIN).set_stroke(width=6)) for r in RADII
    ]
    arc = Arc(radius=1.28, angle=PHI0, arc_center=ORIGIN, color=PHI)
    tip = polar(RADII[-1], PHI0)
    radius = path([ORIGIN, tip], TEXT, 15).set_cap_style(CapStyleType.ROUND)
    zero = path([ORIGIN, polar(4.0, 0)], TEXT, 8)
    group.add(*rays, *circles, zero)
    group.add(glow(arc.set_stroke(width=16)), glow(radius))
    halo = [Dot(tip, radius=r, color=TEXT).set_opacity(0.1) for r in (0.55, 0.4, 0.28)]
    group.add(*halo, Dot(tip, radius=0.18, color=TEXT), Dot(ORIGIN, 0.12))
    normal = np.array([-np.sin(PHI0), np.cos(PHI0), 0])
    group.add(
        symbol(r"\rho", polar(2.35, PHI0) + 0.7 * normal, 150).set_color(RHO),
        symbol(r"\varphi", polar(2.25, 15 * DEGREES), 110),
        symbol("P", tip + np.array([0.6, 0.35, 0]), 150),
    )
    return group


def heading(width):
    return words(r"\textbf{Polarkoordinaten}", 100).scale_to_fit_width(width)


def formulas(size):
    return VGroup(
        eq("x", "=", r"\rho", r"\cos", r"\varphi", size=size),
        eq("y", "=", r"\rho", r"\sin", r"\varphi", size=size),
    ).arrange(DOWN, buff=0.6, aligned_edge=LEFT)


class Thumbnail(Scene):
    def construct(self):
        self.add(figure())
        self.add(heading(5.9).move_to([3.85, 2.0, 0]))
        self.add(formulas(80).move_to([3.85, -0.8, 0]))
