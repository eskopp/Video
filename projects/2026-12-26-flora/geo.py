import geopandas as gpd
import numpy as np
from manim import Circle, VGroup, VMobject, config
from pyproj import Proj

from paths import MAPS
from style import BACKGROUND, BORDER, BORDER_FINE, LAND, PLANT, PLANT_NEW, TEXT
from text import tex

CIRCLE = Circle(radius=1).points.copy()


def rings(layer, tolerance, countries=None):
    frame = gpd.read_file(MAPS / layer)
    if countries is not None:
        frame = frame[frame.admin.isin(countries)]
    shapes = frame.geometry.simplify(tolerance).explode(index_parts=False)
    coords = [np.asarray(s.exterior.coords)[:, :2] for s in shapes if not s.is_empty]
    bounds = np.array([[*c.min(axis=0), *c.max(axis=0)] for c in coords])
    return coords, bounds


def distance_km(lon1, lat1, lon2, lat2):
    a, b, c, d = map(np.radians, (lon1, lat1, lon2, lat2))
    h = np.sin((d - b) / 2) ** 2 + np.cos(b) * np.cos(d) * np.sin((c - a) / 2) ** 2
    return 12742 * np.arcsin(np.sqrt(h))


class View:
    """Lambert azimuthal equal-area projection centred on the current view."""

    def __init__(self, lon, lat, width_km, shift_x=0.0, shift_y=0.0):
        self.lon, self.lat, self.width = lon, lat, width_km
        self.shift_x, self.shift_y = shift_x, shift_y
        self.proj = Proj(proj="laea", lon_0=lon, lat_0=lat, R=6_371_000)
        self.scale = config.frame_width / (width_km * 1000)

    def __call__(self, lon, lat):
        x, y = self.proj(np.asarray(lon), np.asarray(lat))
        return np.column_stack(
            [
                x * self.scale + self.shift_x,
                y * self.scale + self.shift_y,
                np.zeros(len(x)),
            ]
        )

    def between(self, other, alpha):
        hop = distance_km(self.lon, self.lat, other.lon, other.lat) * 1.3
        bulge = max(0, hop - max(self.width, other.width))
        width = np.exp((1 - alpha) * np.log(self.width) + alpha * np.log(other.width))
        return View(
            (1 - alpha) * self.lon + alpha * other.lon,
            (1 - alpha) * self.lat + alpha * other.lat,
            width + np.sin(np.pi * alpha) * bulge,
            (1 - alpha) * self.shift_x + alpha * other.shift_x,
            (1 - alpha) * self.shift_y + alpha * other.shift_y,
        )


def segments(points):
    a, b = points[:-1], points[1:]
    return np.stack([a, (2 * a + b) / 3, (a + 2 * b) / 3, b], axis=1).reshape(-1, 3)


def outline(layer, view):
    coords, bounds = layer
    reach_lat = view.width / 111 * 0.8 + 4
    reach_lon = reach_lat / np.cos(np.radians(view.lat)) * 1.3
    near = (
        (bounds[:, 0] < view.lon + reach_lon)
        & (bounds[:, 2] > view.lon - reach_lon)
        & (bounds[:, 1] < view.lat + reach_lat)
        & (bounds[:, 3] > view.lat - reach_lat)
    )
    chosen = [coords[i] for i in np.flatnonzero(near)]
    if not chosen:
        return np.zeros((0, 3))
    flat = np.concatenate(chosen)
    projected = view(flat[:, 0], flat[:, 1])
    drawn = []
    for ring in np.split(projected, np.cumsum([len(c) for c in chosen])[:-1]):
        cell = np.round(ring[:, :2] / 0.012)
        keep = np.r_[True, np.any(np.diff(cell, axis=0), axis=1)]
        keep[-1] = True
        if keep.sum() >= 4:
            drawn.append(segments(ring[keep]))
    return np.concatenate(drawn) if drawn else np.zeros((0, 3))


def circles(centres, radius):
    radius = np.broadcast_to(radius, len(centres))
    return (CIRCLE[None] * radius[:, None, None] + centres[:, None]).reshape(-1, 3)


class Map(VGroup):
    """Land, borders, the route between stations and the falling observations."""

    def __init__(self, points, stations, visited):
        super().__init__()
        self.coarse = rings("ne_50m_admin_0_countries.zip", 0.04)
        self.fine = rings("ne_10m_admin_0_countries.zip", 0.01)
        self.states = rings("ne_10m_admin_1_states_provinces.zip", 0.01, visited)
        self.lon, self.lat = points.lon.to_numpy(), points.lat.to_numpy()
        self.stops = np.array([(s.lon, s.lat) for s in stations])
        self.fallen = np.zeros(len(self.lon))
        self.legs = 0.0
        self.land = VMobject(
            fill_color=LAND, fill_opacity=1, stroke_color=BORDER, stroke_width=2.4
        )
        self.borders = VMobject(stroke_color=BORDER_FINE, stroke_width=1.5)
        self.route = VMobject(stroke_color=PLANT, stroke_width=3.5, stroke_opacity=0.7)
        self.dots = VMobject(fill_color=PLANT, fill_opacity=0.95, stroke_width=0)
        self.halo = VMobject(fill_color=PLANT_NEW, fill_opacity=0.2, stroke_width=0)
        self.falling = VMobject(fill_color=PLANT_NEW, fill_opacity=1, stroke_width=0)
        self.add(
            self.land, self.borders, self.route, self.dots, self.halo, self.falling
        )
        self.view = None

    def show(self, view):
        if view is not self.view:
            self.view = view
            layer = self.coarse if view.width > 2800 else self.fine
            self.land.points = outline(layer, view)
            self.borders.points = (
                outline(self.states, view) if view.width < 2500 else np.zeros((0, 3))
            )
        self.draw_points()

    def draw_points(self):
        landed = self.fallen >= 1
        self.dots.points = circles(self.view(self.lon[landed], self.lat[landed]), 0.05)
        air = (self.fallen > 0) & ~landed
        height = (1 - self.fallen[air]) ** 2
        centres = self.view(self.lon[air], self.lat[air])
        centres[:, 1] += 2.2 * height
        self.falling.points = circles(centres, 0.06)
        self.halo.points = circles(centres, 0.14)
        stops = self.view(self.stops[:, 0], self.stops[:, 1])
        arcs = []
        for leg, (a, b) in enumerate(zip(stops[:-1], stops[1:])):
            reach = min(1, self.legs - leg)
            if reach <= 0:
                break
            # close up, older legs only clutter the picture
            if self.view.width < 3500 and self.legs - leg > 1.5:
                continue
            full = np.linalg.norm(b - a) * 1.1
            t = np.linspace(0, reach, max(3, int(full * reach / 0.07)))[:, None]
            bend = np.array([a[1] - b[1], b[0] - a[0], 0]) * 0.18
            curve = segments(a + (b - a) * t + bend * 4 * t * (1 - t))
            # dashed, because these links are not recorded travel routes
            dashes = curve.reshape(-1, 4, 3)
            arcs.append(dashes[np.arange(len(dashes)) % 3 < 2].reshape(-1, 3))
        self.route.points = np.concatenate(arcs) if arcs else np.zeros((0, 3))


def overlap(a, b, margin=0.1):
    return (
        a.get_left()[0] < b.get_right()[0] + margin
        and a.get_right()[0] > b.get_left()[0] - margin
        and a.get_bottom()[1] < b.get_top()[1] + margin
        and a.get_top()[1] > b.get_bottom()[1] - margin
    )


def place_names(view, right=6.0, limit=6, avoid=None):
    places = gpd.read_file(
        MAPS / "ne_10m_populated_places.zip",
        columns=["NAME_DE", "SCALERANK", "POP_MAX", "geometry"],
    ).sort_values(["SCALERANK", "POP_MAX"], ascending=[True, False])
    at = view(places.geometry.x.to_numpy(), places.geometry.y.to_numpy())
    chosen = []
    labels = VGroup()
    for name, point in zip(places.NAME_DE, at):
        inside = -6 < point[0] < right and -1.85 < point[1] < 2.6
        if (
            not inside
            or not name
            or any(np.linalg.norm(point - p) < 1.6 for p in chosen)
        ):
            continue
        mark = Circle(radius=0.045, color=TEXT, fill_opacity=1, stroke_width=0)
        text = tex(name, 34, TEXT).set_stroke(BACKGROUND, 6, background=True)
        label = VGroup(mark.move_to(point), text.next_to(mark, buff=0.08))
        taken = [*labels, avoid] if avoid is not None else labels
        if any(overlap(label, other) for other in taken):
            continue
        chosen.append(point)
        labels.add(label)
        if len(chosen) == limit:
            break
    return labels
