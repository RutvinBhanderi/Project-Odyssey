"""
Renders the parts of the project panel (original): a laptop that holds
screenshots, and a portrait of each planet.

  blender -b --factory-startup --python blender/panel.py -- OUT_DIR ZONE_DIR

ZONE_DIR holds the images painted by worlds.py. The laptop's screen position is printed
as percentages, for the .laptop-screen rule in src/app/globals.css.
"""
import math
import os
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector as V

OUT, ZONE = (os.path.abspath(p) for p in sys.argv[sys.argv.index("--") + 1:][:2])
os.makedirs(OUT, exist_ok=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = True
    s.cycles.device = "GPU"
    s.cycles.samples = 160
    s.cycles.use_denoising = True
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "AgX"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.035, 0.06, 1)
    return s


def material(name, color, metal=0.0, rough=0.5, glow=None, grain=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if glow:
        b.inputs["Emission Color"].default_value = (*glow[0], 1)
        b.inputs["Emission Strength"].default_value = glow[1]
    if grain:
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = 26
        t.inputs["Detail"].default_value = 9
        r = n.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.35, 0.65
        r.inputs["To Min"].default_value, r.inputs["To Max"].default_value = rough - grain, rough + grain
        c = n.new("ShaderNodeTexCoord")
        l.new(c.outputs["Object"], t.inputs["Vector"])
        l.new(t.outputs["Fac"], r.inputs["Value"])
        l.new(r.outputs["Result"], b.inputs["Roughness"])
    return m


def link(name, data, mat, at=(0, 0, 0)):
    o = bpy.data.objects.new(name, data)
    o.location = at
    bpy.context.scene.collection.objects.link(o)
    data.materials.append(mat)
    return o


def plate(name, loops, depth, bevel, mat, z=0.0):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.fill_mode = "2D", "BOTH"
    c.extrude, c.bevel_depth, c.bevel_resolution = depth, bevel, 3
    for loop in loops:
        s = c.splines.new("POLY")
        s.points.add(len(loop) - 1)
        for p, q in zip(s.points, loop):
            p.co = (q[0], q[1], 0, 1)
        s.use_cyclic_u = True
    return link(name, c, mat, (0, 0, z))


def box(name, size, at, mat, bevel=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1, location=at)
    o = bpy.context.object
    o.name, o.scale = name, size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        m = o.modifiers.new("b", "BEVEL")
        m.width, m.segments = bevel, 3
    o.data.materials.append(mat)
    return o


def lamp(kind, at, to, color, power, size=1.0):
    d = bpy.data.lights.new("l", kind)
    d.color, d.energy = color, power
    if kind == "AREA":
        d.size = size
    else:
        d.angle = size
    o = bpy.data.objects.new("l", d)
    o.location = at
    o.rotation_euler = (V(to) - V(at)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o)


def camera(at, rotation, ortho=None, lens=50, shift=0.0):
    d = bpy.data.cameras.new("c")
    if ortho:
        d.type, d.ortho_scale = "ORTHO", ortho
    d.lens, d.shift_y = lens, shift
    o = bpy.data.objects.new("c", d)
    o.location, o.rotation_euler = at, rotation
    bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera = o
    return o


def render(name, w, h):
    s = bpy.context.scene
    s.render.resolution_x, s.render.resolution_y = w, h
    s.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, flush=True)


def laptop():
    s = reset()
    s.view_settings.exposure = 0.9
    alloy = material("alloy", (0.19, 0.205, 0.23), 1, 0.36)
    black = material("black", (0.006, 0.007, 0.009), 0, 0.25)
    keycap = material("keycap", (0.014, 0.016, 0.02), 0, 0.55)
    w, d, h = 3.1, 2.12, 1.98
    box("lid", (w, 0.045, h), (0, 0.03, h / 2 + 0.07), alloy, 0.02)
    box("bezel", (w - 0.04, 0.012, h - 0.04), (0, 0.004, h / 2 + 0.07), black, 0.005)
    sw, sh = w - 0.16, (w - 0.16) * 10 / 16
    base = 0.07 + h - 0.09 - sh
    box("screen", (sw, 0.004, sh), (0, -0.004, base + sh / 2), material("screen", (0.004, 0.007, 0.012), 0, 0.2, glow=((0.02, 0.06, 0.12), 0.5)), 0)
    box("deck", (w, d, 0.075), (0, -d / 2 - 0.02, 0.0375), alloy, 0.03)
    box("well", (w - 0.42, 0.98, 0.01), (0, -0.72, 0.073), black, 0.01)
    kw = (w - 0.5) / 14
    for row in range(6):
        y, x, col = -0.3 - row * 0.163, -(w - 0.5) / 2, 0
        while col < 14:
            wide = {(5, 4): 5, (4, 0): 2, (4, 12): 2, (3, 12): 2, (2, 13): 1}.get((row, col), 1)
            box("key", (kw * wide - 0.022, 0.138, 0.024), (x + kw * (col + wide / 2), y, 0.088), keycap, 0.008)
            col += wide
    box("pad", (1.12, 0.66, 0.004), (0, -1.62, 0.076), material("pad", (0.15, 0.165, 0.185), 1, 0.28), 0.002)
    box("notch", (0.44, 0.03, 0.03), (0, -d - 0.02, 0.07), black, 0.01)
    lamp("AREA", (-3.5, -3, 4.5), (0, -0.8, 0.4), (0.62, 0.8, 1), 330, 3)
    lamp("AREA", (4.5, -0.5, 2.2), (0.6, -1, 0.1), (1, 0.6, 0.34), 190, 1.6)
    lamp("AREA", (0, -9, 6), (0, 0, 0.8), (0.8, 0.9, 1), 160, 4)
    # Level camera with a shifted lens, so the screen stays a true rectangle
    cam = camera((0, -15, 5.2), (math.pi / 2, 0, 0), lens=134, shift=-1.145)
    s.render.resolution_x, s.render.resolution_y = 1000, 780
    bpy.context.view_layer.update()
    a, b = (world_to_camera_view(s, cam, V(p)) for p in ((-sw / 2, -0.006, base + sh), (sw / 2, -0.006, base)))
    print("SCREEN left %.2f%% top %.2f%% width %.2f%% height %.2f%%" % (a.x * 100, (1 - a.y) * 100, (b.x - a.x) * 100, (a.y - b.y) * 100))
    lo, hi = (world_to_camera_view(s, cam, V(p)) for p in ((-w / 2, -d - 0.02, 0), (w / 2, 0, h + 0.07)))
    print("EXTENT", [round(v, 3) for v in (lo.x, lo.y, hi.y)])
    render("laptop", 1000, 780)


def portrait(name, tilt, turn, rim, rings=False):
    reset()
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.1
    t = n.new("ShaderNodeTexImage")
    t.image = bpy.data.images.load(os.path.join(ZONE, name + ".png"))
    t.image.alpha_mode = "CHANNEL_PACKED"
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.1 if rings else 0.55
    bump.inputs["Distance"].default_value = 0.05
    edge = n.new("ShaderNodeLayerWeight")
    edge.inputs["Blend"].default_value = 0.22
    l.new(t.outputs["Color"], b.inputs["Base Color"])
    l.new(t.outputs["Alpha"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], b.inputs["Normal"])
    power = n.new("ShaderNodeMath")
    power.operation = "POWER"
    power.inputs[1].default_value = 3.5
    l.new(edge.outputs["Facing"], power.inputs[0])
    l.new(power.outputs[0], b.inputs["Emission Strength"])
    b.inputs["Emission Color"].default_value = (*rim, 1)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1, rotation=(tilt[0], tilt[1], turn))
    ball = bpy.context.object
    bpy.ops.object.shade_smooth()
    ball.data.materials.append(m)
    if rings:
        for i, (r0, r1, tone) in enumerate([(1.32, 1.5, 0.25), (1.52, 1.72, 0.55), (1.73, 1.93, 0.75), (1.99, 2.14, 0.5), (2.15, 2.22, 0.35)]):
            ring = [[(r * math.cos(a / 128 * math.tau), r * math.sin(a / 128 * math.tau)) for a in range(128)] for r in (r1, r0)]
            plate("ring", ring, 0.002, 0, material(f"r{i}", (0.9 * tone, 0.76 * tone, 0.6 * tone), 0, 1)).rotation_euler = (tilt[0], tilt[1], 0)
    lamp("SUN", (-6, -4, 3.4), (0, 0, 0), (1, 0.93, 0.85), 5.5, 0.01)
    camera((0, -10, 0), (math.pi / 2, 0, 0), ortho=4.5 if rings else 2.12)
    render("planet-" + name, 256, 256)


laptop()
portrait("ocean", (0.2, 0.3), 2.2, (0.1, 0.3, 0.8))
portrait("giant", (0.33, -0.3), 0.0, (0.3, 0.2, 0.1), rings=True)
portrait("desert", (0.15, -0.2), 1.2, (0.3, 0.12, 0.05))
