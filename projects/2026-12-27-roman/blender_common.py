"""Materials, lights and the telescope model shared by the Blender shots."""

import os

import bpy
from mathutils import Vector

FPS = int(os.environ.get("FPS", 15))


def material(name, color, emission=0.0, noise=None):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Roughness"].default_value = 0.8
    shader.inputs["Emission Color"].default_value = (*color, 1)
    shader.inputs["Emission Strength"].default_value = emission
    if noise:
        texture = nodes.new("ShaderNodeTexNoise")
        texture.inputs["Scale"].default_value = 3
        texture.inputs["Detail"].default_value = 8
        ramp = nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.45
        ramp.color_ramp.elements[0].color = (*color, 1)
        ramp.color_ramp.elements[1].position = 0.62
        ramp.color_ramp.elements[1].color = (*noise, 1)
        links.new(texture.outputs["Fac"], ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"], shader.inputs["Base Color"])
        links.new(ramp.outputs["Color"], shader.inputs["Emission Color"])
    return mat


def ball(position, radius, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=64, ring_count=32, radius=radius, location=position
    )
    bpy.context.object.data.materials.append(mat)
    bpy.ops.object.shade_smooth()


def starfield():
    world = bpy.data.worlds.new("stars")
    world.use_nodes = True
    nodes, links = world.node_tree.nodes, world.node_tree.links
    coords = nodes.new("ShaderNodeTexCoord")
    cells = nodes.new("ShaderNodeTexVoronoi")
    cells.inputs["Scale"].default_value = 160
    ramp = nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.03
    ramp.color_ramp.elements[0].color = (1.5, 1.5, 1.6, 1)
    ramp.color_ramp.elements[1].position = 0.09
    ramp.color_ramp.elements[1].color = (0.003, 0.004, 0.007, 1)
    links.new(coords.outputs["Generated"], cells.inputs["Vector"])
    links.new(cells.outputs["Distance"], ramp.inputs["Fac"])
    links.new(ramp.outputs["Color"], nodes["Background"].inputs["Color"])
    return world


def light(direction, energy, color):
    lamp = bpy.data.objects.new("light", bpy.data.lights.new("light", "SUN"))
    lamp.data.energy, lamp.data.color = energy, color
    lamp.rotation_euler = direction.to_track_quat("Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(lamp)
    return lamp


def telescope(model, size):
    """Import the NASA model, centred on a new object and `size` units long."""
    bpy.ops.import_scene.gltf(filepath=model)
    mesh = next(o for o in bpy.context.scene.objects if o.type == "MESH")
    corners = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
    low = Vector(map(min, zip(*corners)))
    high = Vector(map(max, zip(*corners)))
    scale = size / max(high - low)
    for mat in bpy.data.materials:
        shader = mat.node_tree.nodes.get("Principled BSDF")
        if shader:
            shader.inputs["Metallic"].default_value = 0.6
            shader.inputs["Roughness"].default_value = 0.32
    shift = bpy.data.objects.new("shift", None)
    root = bpy.data.objects.new("root", None)
    for item in (shift, root):
        bpy.context.scene.collection.objects.link(item)
    mesh.parent = shift
    shift.parent = root
    shift.scale = (scale,) * 3
    shift.location = -(low + high) / 2 * scale
    return root, mesh


def camera(lens=50):
    scene = bpy.context.scene
    item = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    item.data.lens = lens
    item.data.clip_end = 2000
    scene.collection.objects.link(item)
    scene.camera = item
    return item


def render(frames, count):
    scene = bpy.context.scene
    scene.frame_start, scene.frame_end = 1, count
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x = int(os.environ.get("WIDTH", 854))
    scene.render.resolution_y = int(os.environ.get("HEIGHT", 480))
    scene.render.filepath = f"{frames}/"
    bpy.ops.render.render(animation=True)
