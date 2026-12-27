"""Blender shot: from Florida to L2. Run as: blender -b -P flight_blender.py -- earth model frames

Distances are squeezed so that everything fits; the counter shows real kilometres.
"""

import math
import sys
from datetime import datetime, timezone
from pathlib import Path

import bpy
import numpy as np
from mathutils import Quaternion, Vector

sys.path.insert(0, str(Path(__file__).parent))
from blender_common import FPS, ball, camera, light, material, render, starfield
from blender_common import telescope

EARTH_MAP, MODEL, FRAMES = sys.argv[-3:]
SECONDS = 18
LIFTOFF = datetime.fromtimestamp(1788085158 + 4028, timezone.utc)
RADIUS = 3
UP = Vector((0, 0, 1))


def direction(latitude, longitude):
    lat, lon = math.radians(latitude), math.radians(longitude)
    return Vector(
        (math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))
    )


hours = LIFTOFF.hour + LIFTOFF.minute / 60
# x, y, z are fixed to the Earth, so the Sun shows the daylight of the launch
SUN = direction(9, (12 - hours) * 15)
KSC = direction(28.57, -80.65)
L2 = -SUN * 90
ALTITUDE = [0, 1000, 6000, 13000, 20200, 35786, 60000, 378000, 1500000]
UNITS = [3, 4.2, 6.5, 9, 11.5, 15, 19, 36, 90]


def earth():
    mat = bpy.data.materials.new("earth")
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 0.85
    shader.inputs["Emission Strength"].default_value = 0.4
    coords = nodes.new("ShaderNodeTexCoord")
    flip = nodes.new("ShaderNodeMapping")
    # the projection is made to be seen from inside, this puts east back on the right
    flip.inputs["Scale"].default_value = (1, -1, 1)
    image = nodes.new("ShaderNodeTexEnvironment")
    image.image = bpy.data.images.load(EARTH_MAP)
    links.new(coords.outputs["Object"], flip.inputs["Vector"])
    links.new(flip.outputs["Vector"], image.inputs["Vector"])
    links.new(image.outputs["Color"], shader.inputs["Base Color"])
    links.new(image.outputs["Color"], shader.inputs["Emission Color"])
    ball((0, 0, 0), RADIUS, mat)


start, rise = KSC * (RADIUS + 0.05), KSC * 13
side = L2.cross(UP).normalized()
bend = L2 * 0.35 + side * 8


def path(u):
    v = 1 - u
    return start * v**3 + rise * 3 * v * v * u + bend * 3 * v * u * u + L2 * u**3


def heading(u):
    return (path(min(u + 0.01, 1)) - path(max(u - 0.01, 0))).normalized()


def smooth(t):
    t = min(max(t, 0), 1)
    return t * t * (3 - 2 * t)


bpy.ops.wm.read_factory_settings(use_empty=True)
root, mesh = telescope(MODEL, 1.4)
earth()
ball(SUN * 300 + side * 45 + UP * 12, 9, material("sun", (1.0, 0.85, 0.5), emission=12))

flame = material("flame", (1.0, 0.6, 0.2), emission=15)
ball((0, 0, 0), 0.05, flame)
rocket = bpy.context.object
ball(start, 0.045, material("site", (1.0, 0.05, 0.02), emission=6))
site = bpy.context.object

ahead_of_earth = L2.normalized()
tilted = (side + UP * 0.7).normalized()


def on_orbit(radius, angle):
    a = math.radians(angle)
    return (ahead_of_earth * math.cos(a) + tilted * math.sin(a)) * radius


def circle(radius, width, mat):
    curve = bpy.data.curves.new("orbit", "CURVE")
    curve.dimensions, curve.bevel_depth = "3D", width
    spline = curve.splines.new("POLY")
    spline.points.add(240)
    for i, point in enumerate(spline.points):
        point.co = (*on_orbit(radius, i * 1.5), 1)
    curve.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new("orbit", curve))


def belt(inner, outer, mat):
    low, high = np.interp([inner, outer], ALTITUDE, UNITS)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=(low + high) / 2,
        minor_radius=(high - low) / 2,
        major_segments=96,
        minor_segments=24,
    )
    bpy.context.object.scale.z = 0.6
    bpy.context.object.data.materials.append(mat)
    return bpy.context.object


def mist(name, color):
    mat = material(name, color, emission=0.3)
    mat.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.035
    mat.surface_render_method = "BLENDED"
    return mat


orbit = material("orbit", (0.35, 0.45, 0.6), emission=1.5)
belts = [
    belt(1000, 6000, mist("inner", (0.9, 0.3, 0.6))),
    belt(13000, 45000, mist("outer", (0.5, 0.35, 1.0))),
]
for altitude in (20200, 35786, 378000):
    circle(np.interp(altitude, ALTITUDE, UNITS), 0.008 + altitude / 4e7, orbit)
moon_at = on_orbit(36, -16)
ball(
    moon_at,
    1.1,
    material("moon", (0.2, 0.2, 0.2), emission=0.3, noise=(0.55, 0.55, 0.55)),
)
ball(L2, 0.05, material("target", (1.0, 0.25, 0.15), emission=8))

trail = bpy.data.curves.new("trail", "CURVE")
trail.dimensions, trail.bevel_depth = "3D", 0.012
line = trail.splines.new("POLY")
line.points.add(400)
for i, point in enumerate(line.points):
    point.co = (*path(i / 400), 1)
trail.materials.append(material("glow", (0.3, 0.75, 1.0), emission=2.5))
bpy.context.scene.collection.objects.link(bpy.data.objects.new("trail", trail))

# without this the Earth would keep everything behind it in the dark
light(SUN, 4.0, (1.0, 0.95, 0.85)).data.use_shadow = False
light(-SUN + UP, 1.6, (0.6, 0.7, 1.0))
bpy.context.scene.world = starfield()
lens = camera(35)

# when the telescope is how far out, and where along the path that is
TIMES = [0, 2, 4, 5.5, 7, 8.5, 12, 15.5]
RADII = [3.05, 3.6, 6.5, 9, 12.5, 16, 37, 90]
samples = np.linspace(0, 1, 2000)
distances = np.maximum.accumulate([path(u).length for u in samples])
count = FPS * SECONDS
times = np.arange(count) / FPS
wanted = np.interp(times, TIMES, RADII, right=distances[-1])
along = np.interp(wanted, distances, samples)
# a moving average takes the corners out of the speed
window = FPS
padded = np.pad(along, window // 2, mode="edge")
along = np.convolve(padded, np.ones(window) / window, mode="valid")[:count]


def when(radius):
    return times[
        min(np.searchsorted(along, np.interp(radius, distances, samples)), count - 1)
    ]


# shown under the counter when the telescope gets that far out
MARKS = [
    (3500, "Strahlungsgürtel"),
    (20200, "Höhe der GPS-Satelliten: 20.200 km"),
    (35786, "Höhe der TV-Satelliten: 35.786 km"),
    (378000, "Mondbahn: 384.400 km"),
    (1500000, "Ziel L2: 1,5 Millionen km"),
]


def stamp(seconds):
    millis = round(seconds * 1000)
    return f"00:00:{millis // 1000:02d},{millis % 1000:03d}"


counter = []
for frame in range(1, count + 1):
    s = (frame - 1) / FPS
    u = float(along[frame - 1])
    ship = path(u)
    if s > 16:
        ship = L2 + (side * math.sin(s - 16) + UP * (1 - math.cos(s - 16))) * 0.8
    forward = heading(u)
    right = forward.cross(UP).normalized()
    over_florida = KSC * 8.5 - UP * 1.0
    away = smooth((s - 2.5) / 3)
    # at the end swing around the telescope and look back the way it came
    back = smooth((s - 12.5) / 3)
    turn = Quaternion(UP, math.pi * back)
    # a turn about UP keeps the height, so the climb of the heading is mirrored here
    flat = Vector((forward.x, forward.y, 0)).normalized()
    climb = forward.z * (1 - 2 * back)
    chase = ship + turn @ (right * 0.8 - flat * 4.2) + UP * (1.3 - 4.2 * climb)
    position = over_florida.lerp(chase, away)
    ahead = ship + turn @ flat * 1.5 + UP * (1.5 * climb + 0.4 * back)
    target = start.lerp(ahead, away)
    lens.location = position
    lens.rotation_euler = (target - position).to_track_quat("-Z", "Y").to_euler()

    altitude = np.interp(min(ship.length, 90), UNITS, ALTITUDE)
    step = 100 if altitude < 100000 else 1000
    shown = f"{int(round(altitude / step) * step):,}".replace(",", ".")
    mark = ""
    for distance, name in MARKS:
        at = (
            15
            if distance == MARKS[-1][0]
            else when(np.interp(distance, ALTITUDE, UNITS))
        )
        if at - 0.7 < s < at + 0.7 or distance == MARKS[-1][0] and s > at:
            mark = name
    counter.append(
        f"{frame}\n{stamp(s)} --> {stamp(s + 1 / FPS)}\n"
        f"{shown} km über der Erde\n{mark}\n"
    )
    for item in belts:
        item.hide_render = not 1.5 < s < 6.5
        item.keyframe_insert("hide_render", frame=frame)

    launching = ship.length < 5
    rocket.location = ship
    root.location = ship
    root.rotation_euler = (0, 0, s * 0.12)
    rocket.hide_render = not launching
    mesh.hide_render = launching
    site.hide_render = s > 4
    trail.bevel_factor_end = max(u - 0.004, 0)

    for item, field in (
        (lens, "location"),
        (lens, "rotation_euler"),
        (root, "location"),
        (root, "rotation_euler"),
        (rocket, "location"),
        (rocket, "hide_render"),
        (mesh, "hide_render"),
        (site, "hide_render"),
    ):
        item.keyframe_insert(field, frame=frame)
    trail.keyframe_insert("bevel_factor_end", frame=frame)

Path(FRAMES).mkdir(parents=True, exist_ok=True)
Path(FRAMES, "counter.srt").write_text("\n".join(counter))
render(FRAMES, count)
