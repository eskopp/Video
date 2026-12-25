"""Shaded orbital bodies, drawn by the Cairo camera as smooth colour meshes."""

import cairo
import numpy as np
from manim import *

from isosurface import cross_section, surface
from style import *

LIGHT = np.array([-0.45, 0.55, 0.7]) / np.linalg.norm([-0.45, 0.55, 0.7])
HALF = (LIGHT + [0, 0, 1]) / np.linalg.norm(LIGHT + [0, 0, 1])


def axis_mesh(length, thickness, segments=48, sides=6):
    """Thin tubes along x, y and z, so that the body hides them correctly."""
    vertices, faces = [], []
    angle = np.linspace(0, TAU, sides, endpoint=False)
    for direction in range(3):
        first, second = (direction + 1) % 3, (direction + 2) % 3
        offset = len(vertices) * sides
        rings = []
        for t in np.linspace(-length, length, segments + 1):
            ring = np.zeros((sides, 3))
            ring[:, direction] = t
            ring[:, first] = thickness * np.cos(angle)
            ring[:, second] = thickness * np.sin(angle)
            rings.append(ring)
        start = sum(len(v) for v in vertices)
        vertices.extend(rings)
        for i in range(segments):
            for k in range(sides):
                a, b = start + i * sides + k, start + i * sides + (k + 1) % sides
                faces += [[a, b, b + sides], [a, b + sides, a + sides]]
    return np.vstack(vertices), np.array(faces)


class OrbitalBody(Mobject):
    def __init__(
        self,
        name,
        radius=3.0,
        center=ORIGIN,
        yaw=0.5,
        tilt=0.35,
        axes=True,
        probability=0.9,
        points=72,
        **kwargs,
    ):
        super().__init__(**kwargs)
        self.name_of_orbital = name
        self.radius = radius
        self.yaw = yaw
        self.tilt = tilt
        self.opacity = 1.0
        self.axes = axes
        self.center_point = np.array(center, dtype=float)
        self.set_mesh(surface(name, probability, points))

    def set_mesh(self, mesh):
        self.vertices, self.normals, self.faces, signs = mesh
        plus = color_to_rgb(PHASE_PLUS)
        minus = color_to_rgb(PHASE_MINUS)
        self.base = np.where(signs[:, None] < 0, minus, plus)
        self.extent = np.linalg.norm(self.vertices, axis=1).max()
        self.tubes = axis_mesh(self.extent * 1.12, self.extent * 0.005)
        # The camera only draws mobjects that have points.
        self.points = np.array([self.center_point])
        return self

    @property
    def scale_factor(self):
        return self.radius / self.extent

    def rotation(self):
        c, s = np.cos(self.yaw), np.sin(self.yaw)
        around_z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        c, s = np.cos(self.tilt), np.sin(self.tilt)
        around_x = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        return around_x @ around_z

    def view(self, vectors):
        """Screen right, screen up, towards the viewer."""
        turned = np.atleast_2d(vectors) @ self.rotation().T
        return np.column_stack([turned[:, 0], turned[:, 2], -turned[:, 1]])

    def project(self, xyz):
        flat = self.view(xyz) * self.scale_factor
        flat[:, 2] = 0
        return self.center_point + flat

    def triangles(self):
        """Screen corners and corner colours of all visible faces, back to front."""
        position = self.view(self.vertices)
        normal = self.view(self.normals)
        diffuse = np.clip(normal @ LIGHT, 0, 1)
        shine = 0.35 * np.clip(normal @ HALF, 0, 1) ** 30
        colors = self.base * (0.24 + 0.76 * diffuse)[:, None] + shine[:, None]

        faces = self.faces[(normal[:, 2][self.faces] > -0.15).any(axis=1)]
        corners = position[faces]
        corner_colors = colors[faces]

        if self.axes:
            vertices, tube_faces = self.tubes
            tube = self.view(vertices)[tube_faces]
            grey = np.tile(color_to_rgb(CLASSICAL) * 0.8, (len(tube), 3, 1))
            corners = np.vstack([corners, tube])
            corner_colors = np.vstack([corner_colors, grey])

        order = np.argsort(corners[:, :, 2].mean(axis=1))
        screen = corners[order, :, :2] * self.scale_factor + self.center_point[:2]
        return screen, np.clip(corner_colors[order], 0, 1)

    def interpolate_color(self, first, second, alpha):
        self.opacity = (1 - alpha) * first.opacity + alpha * second.opacity

    def set_opacity(self, opacity, family=True):
        self.opacity = opacity
        return self

    def fade(self, darkness=0.5, family=True):
        self.opacity *= 1 - darkness
        return self

    def change(self, **targets):
        start = {}

        def update(body, alpha):
            if not start:
                start.update({key: np.copy(getattr(body, key)) for key in targets})
            for key, target in targets.items():
                value = (1 - alpha) * start[key] + alpha * np.asarray(target)
                setattr(body, key, value if value.ndim else float(value))

        return UpdateFromAlphaFunc(self, update, suspend_mobject_updating=False)

    def start_turning(self, speed=0.3):
        def turn(body, dt):
            body.yaw += speed * dt

        self.add_updater(turn)

    def axis_names(self):
        def build():
            group = VGroup()
            for direction, name in zip(np.eye(3), "xyz"):
                end = self.project(direction * self.extent * 1.2)[0]
                label = MathTex(name, font_size=36, color=CLASSICAL).move_to(end)
                group.add(label.set_opacity(self.opacity))
            return group

        return always_redraw(build)


class CrossSection(VGroup):
    """The cut through the x-z plane of the same 90 % body, seen from the front."""

    def __init__(self, name, radius=3.0, center=ORIGIN, **kwargs):
        super().__init__(**kwargs)
        outlines = cross_section(name)
        self.radius = radius
        self.extent = max(
            np.linalg.norm(line, axis=1).max()
            for lines in outlines.values()
            for line in lines
        )
        scale = radius / self.extent
        for sign, color in ((1, PHASE_PLUS), (-1, PHASE_MINUS)):
            region = VMobject(fill_color=color, fill_opacity=0.8, stroke_width=0)
            for line in outlines[sign]:
                points = np.column_stack([line * scale, np.zeros(len(line))]) + center
                region.start_new_path(points[0])
                region.add_points_as_corners(points[1:])
            self.add(region)


class OrbitalCamera(Camera):
    def type_or_raise(self, mobject):
        if isinstance(mobject, OrbitalBody):
            self.display_funcs = {OrbitalBody: self.draw_bodies}
            return OrbitalBody
        return super().type_or_raise(mobject)

    def draw_bodies(self, bodies, pixel_array):
        context = self.get_cairo_context(pixel_array)
        for body in bodies:
            if body.opacity <= 0.01:
                continue
            screen, shades = body.triangles()
            pattern = cairo.MeshPattern()
            for corners, colors in zip(screen.tolist(), shades.tolist()):
                a, b, c = corners
                pattern.begin_patch()
                pattern.move_to(*a)
                pattern.line_to(*b)
                pattern.line_to(*c)
                # Manim's pixel buffer is RGBA while Cairo writes BGRA.
                for index, color in enumerate((*colors, colors[0])):
                    pattern.set_corner_color_rgb(index, *color[::-1])
                pattern.end_patch()
            self.paint_smooth(context, pattern, screen, min(body.opacity, 1))

    def paint_smooth(self, context, pattern, screen, opacity, oversampling=2):
        # Mesh patterns are not antialiased, so draw larger and scale down.
        matrix = context.get_matrix()
        low = screen.reshape(-1, 2).min(axis=0)
        high = screen.reshape(-1, 2).max(axis=0)
        first = matrix.transform_point(*low)
        second = matrix.transform_point(*high)
        left, top = np.floor(np.minimum(first, second)).astype(int) - 1
        right, bottom = np.ceil(np.maximum(first, second)).astype(int) + 1
        surface = cairo.ImageSurface(
            cairo.FORMAT_ARGB32,
            int(right - left) * oversampling,
            int(bottom - top) * oversampling,
        )
        large = cairo.Context(surface)
        large.scale(oversampling, oversampling)
        large.translate(-left, -top)
        large.transform(matrix)
        large.set_source(pattern)
        large.paint()
        context.save()
        context.identity_matrix()
        context.translate(int(left), int(top))
        context.scale(1 / oversampling, 1 / oversampling)
        context.set_source_surface(surface)
        context.get_source().set_filter(cairo.FILTER_GOOD)
        context.paint_with_alpha(opacity)
        context.restore()
