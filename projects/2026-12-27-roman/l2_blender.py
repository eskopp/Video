"""Blender shot: the telescope at L2. Run as: blender -b -P l2_blender.py -- model frames"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from blender_common import FPS, ball, camera, light, material, render, starfield
from blender_common import telescope

MODEL, FRAMES = sys.argv[-2:]
SECONDS = 8
SUN = Vector((-0.35, 0.55, 0.75)).normalized()

bpy.ops.wm.read_factory_settings(use_empty=True)
telescope(MODEL, 4)


def view(azimuth, height):
    a = math.radians(azimuth)
    return Vector((math.sin(a), -math.cos(a), height)).normalized()


# Sun, Earth and Moon lie behind the telescope as seen from the last camera position
last = view(25, -0.45)
forward = -last
right = forward.cross(Vector((0, 0, 1))).normalized()
up = right.cross(forward)


def in_picture(x, y, distance=60):
    """A point seen at x, y in the last frame; 1 is the right or upper edge."""
    return last * 9 + (forward + right * x * 0.36 + up * y * 0.2025) * distance


ball(in_picture(-0.66, 0.6), 1.1, material("sun", (1.0, 0.85, 0.5), emission=12))
ball(
    in_picture(-0.4, 0.55),
    0.85,
    material("earth", (0.02, 0.12, 0.45), emission=0.5, noise=(0.5, 0.6, 0.55)),
)
ball(
    in_picture(-0.24, 0.74),
    0.3,
    material("moon", (0.25, 0.25, 0.25), emission=0.4, noise=(0.5, 0.5, 0.5)),
)
light(SUN, 5.0, (1.0, 0.95, 0.85))
light(view(-20, 0.1), 2.8, (0.8, 0.85, 1.0))
bpy.context.scene.world = starfield()

lens = camera()
count = FPS * SECONDS
for frame in range(1, count + 1):
    t = (frame - 1) / (count - 1)
    t = t * t * (3 - 2 * t)
    lens.location = view(20 + 5 * t, -0.45) * (8.2 + 0.8 * t)
    lens.rotation_euler = (-lens.location).to_track_quat("-Z", "Y").to_euler()
    lens.keyframe_insert("location", frame=frame)
    lens.keyframe_insert("rotation_euler", frame=frame)

render(FRAMES, count)
