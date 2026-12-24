"""Small building blocks for planetarium style Blender shots."""

import math
from pathlib import Path

import bpy
from mathutils import Vector

DOWNLOADS = Path(__file__).resolve().parents[1] / "assets" / "downloads"
WHITE = (0.85, 0.87, 0.9)
GOLD = (0.95, 0.66, 0.22)
BLUE = (0.25, 0.5, 0.9)


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def add(scene, name, data):
    item = bpy.data.objects.new(name, data)
    scene.collection.objects.link(item)
    return item


def look_at(item, target):
    direction = Vector(target) - item.location
    item.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()


def camera(scene, location, target=(0, 0, 0), lens=50):
    data = bpy.data.cameras.new("camera")
    data.lens = lens
    item = add(scene, "camera", data)
    item.location = location
    look_at(item, target)
    scene.camera = item
    return item


def sun(scene, direction, strength=3.0):
    data = bpy.data.lights.new("sun", "SUN")
    data.energy = strength
    item = add(scene, "sun", data)
    aim_sun(item, direction)
    return item


def aim_sun(item, direction):
    """Let the light come from the given direction."""
    item.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()


def image(name, data=False):
    loaded = bpy.data.images.load(str(DOWNLOADS / name), check_existing=True)
    if data:
        loaded.colorspace_settings.name = "Non-Color"
    return loaded


def stars(scene, strength=0.7):
    world = bpy.data.worlds.new("sky")
    scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    texture = nodes.new("ShaderNodeTexEnvironment")
    texture.image = image("starmap_2020_4k.exr")
    background = nodes["Background"]
    background.inputs["Strength"].default_value = strength
    links.new(texture.outputs["Color"], background.inputs["Color"])


def material(color, emission=True, alpha=1.0):
    result = bpy.data.materials.new("flat")
    nodes, links = result.node_tree.nodes, result.node_tree.links
    nodes.remove(nodes["Principled BSDF"])
    output = nodes["Material Output"]
    shader = nodes.new("ShaderNodeEmission" if emission else "ShaderNodeBsdfDiffuse")
    shader.inputs["Color"].default_value = (*color, 1)
    if alpha < 1:
        mix = nodes.new("ShaderNodeMixShader")
        clear = nodes.new("ShaderNodeBsdfTransparent")
        mix.inputs["Fac"].default_value = alpha
        links.new(clear.outputs[0], mix.inputs[1])
        links.new(shader.outputs[0], mix.inputs[2])
        shader = mix
        result.surface_render_method = "BLENDED"
    links.new(shader.outputs[0], output.inputs["Surface"])
    return result


def textured(color_map, height_map=None, tint=(1, 1, 1), glow=0.0):
    result = bpy.data.materials.new(color_map)
    nodes, links = result.node_tree.nodes, result.node_tree.links
    surface = nodes["Principled BSDF"]
    surface.inputs["Roughness"].default_value = 1
    surface.inputs["Specular IOR Level"].default_value = 0
    color = nodes.new("ShaderNodeTexImage")
    color.image = image(color_map)
    multiply = nodes.new("ShaderNodeVectorMath")
    multiply.operation = "MULTIPLY"
    multiply.inputs[1].default_value = tint
    links.new(color.outputs["Color"], multiply.inputs[0])
    links.new(multiply.outputs[0], surface.inputs["Base Color"])
    links.new(multiply.outputs[0], surface.inputs["Emission Color"])
    surface.inputs["Emission Strength"].default_value = glow
    if height_map:
        height = nodes.new("ShaderNodeTexImage")
        height.image = image(height_map, data=True)
        bump = nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.6
        bump.inputs["Distance"].default_value = 0.08
        links.new(height.outputs["Color"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], surface.inputs["Normal"])
    return result


def sphere(scene, radius, surface, location=(0, 0, 0)):
    """UV sphere with an equirectangular mapping, longitude 0 facing -Y."""
    columns, rows = 192, 96
    vertices, faces, uvs = [], [], []
    for row in range(rows + 1):
        latitude = math.pi * (row / rows - 0.5)
        for column in range(columns + 1):
            longitude = 2 * math.pi * (column / columns - 0.5)
            vertices.append(
                (
                    radius * math.cos(latitude) * math.sin(longitude),
                    -radius * math.cos(latitude) * math.cos(longitude),
                    radius * math.sin(latitude),
                )
            )
    for row in range(rows):
        for column in range(columns):
            corner = row * (columns + 1) + column
            faces.append(
                (corner, corner + 1, corner + columns + 2, corner + columns + 1)
            )
            for du, dv in ((0, 0), (1, 0), (1, 1), (0, 1)):
                uvs.append(((column + du) / columns, (row + dv) / rows))
    mesh = bpy.data.meshes.new("sphere")
    mesh.from_pydata(vertices, [], faces)
    layer = mesh.uv_layers.new()
    for loop, uv in zip(layer.uv, uvs):
        loop.vector = uv
    for polygon in mesh.polygons:
        polygon.use_smooth = True
    mesh.materials.append(surface)
    item = add(scene, "sphere", mesh)
    item.location = location
    return item


def moon(scene, radius, location=(0, 0, 0), **options):
    surface = textured("lroc_color_poles_4k.tif", "ldem_16_uint.tif", **options)
    return sphere(scene, radius, surface, location)


def polygon(scene, points, surface):
    mesh = bpy.data.meshes.new("polygon")
    mesh.from_pydata(points, [], [tuple(range(len(points)))])
    mesh.materials.append(surface)
    return add(scene, "polygon", mesh)


def line(scene, points, color, width=0.02, closed=False):
    curve = bpy.data.curves.new("line", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = width / 2
    spline = curve.splines.new("POLY")
    spline.points.add(len(points) - 1)
    for point, position in zip(spline.points, points):
        point.co = (*position, 1)
    spline.use_cyclic_u = closed
    curve.materials.append(material(color))
    return add(scene, "line", curve)


def caption(view, text, x, y, size=0.045, color=WHITE, align="CENTER"):
    """Text fixed to the screen; x and y run from -1 to 1 across the 16:9 frame."""
    curve = bpy.data.curves.new("caption", "FONT")
    curve.body = text
    curve.align_x = align
    curve.align_y = "CENTER"
    depth = 1.0
    half_width = depth * view.data.sensor_width / 2 / view.data.lens
    curve.size = size * half_width
    curve.materials.append(material(color))
    item = add(view.users_scene[0], "caption", curve)
    item.parent = view
    item.location = (x * half_width, y * half_width * 9 / 16, -depth)
    return item


def show(item, visible):
    item.hide_render = not visible
