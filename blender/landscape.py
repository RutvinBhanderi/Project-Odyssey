"""Terrain, painted skies, haze and rocks, shared by the outdoor scenes."""
from common import *  # noqa: F403
from fields import fbm

rad = math.radians


def direction(yaw, elevation):
    return np.array([np.sin(yaw) * np.cos(elevation), np.sin(elevation), -np.cos(yaw) * np.cos(elevation)], np.float32)


# --------------------------------------------------------------------- terrain
SPREAD, NEAR, FAR = rad(84), 0.9, 4200.0


def polar(height, columns, rows, light=False):
    """Rings that widen with distance, so detail matches what the camera sees."""
    yaw = np.linspace(-SPREAD, SPREAD, columns)
    r = NEAR * (FAR / NEAR) ** np.linspace(0, 1, rows)
    yaw, r = np.meshgrid(yaw, r)
    x, z = (np.sin(yaw) * r).ravel(), (-np.cos(yaw) * r).ravel()
    mesh = bpy.data.meshes.new("terrain")
    n = columns * rows
    mesh.vertices.add(n)
    mesh.vertices.foreach_set("co", np.stack([x, -z, height(x, z)], 1).astype(np.float32).ravel())
    i = (np.arange(rows - 1)[:, None] * columns + np.arange(columns - 1)).ravel()
    quads = np.stack([i, i + 1, i + columns + 1, i + columns], 1)
    mesh.loops.add(quads.size)
    mesh.loops.foreach_set("vertex_index", quads.ravel().astype(np.int32))
    mesh.polygons.add(len(quads))
    mesh.polygons.foreach_set("loop_start", np.arange(0, quads.size, 4, dtype=np.int32))
    mesh.polygons.foreach_set("loop_total", np.full(len(quads), 4, np.int32))
    uv = mesh.uv_layers.new(name="UVMap")
    q = quads.ravel()
    uv.data.foreach_set("uv", np.stack([(q % columns) / (columns - 1), (q // columns) / (rows - 1)], 1).astype(np.float32).ravel())
    mesh.polygons.foreach_set("use_smooth", np.ones(len(quads), bool))
    mesh.update(calc_edges=True)
    ob = bpy.data.objects.new("terrain", mesh)
    ob.hide_render = light  # the light copy must not shade the detailed one
    scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------------- sky
def paint(name, width, rows, to_direction, sky, **kw):
    from concurrent.futures import ThreadPoolExecutor

    def band(block):
        v, u = np.meshgrid((block + 0.5) / rows, (np.arange(width) + 0.5) / width, indexing="ij")
        out = np.ones((len(block), width, 4), np.float32)
        out[..., :3] = sky(to_direction(u.ravel(), v.ravel()).astype(np.float32), **kw).T.reshape(len(block), width, 3)
        return out

    with ThreadPoolExecutor(8) as pool:
        pixels = np.concatenate(list(pool.map(band, np.array_split(np.arange(rows), 32))))
    image = bpy.data.images.new(name, width, rows, float_buffer=True)
    image.colorspace_settings.name = "Linear Rec.709"
    image.pixels.foreach_set(pixels.ravel())
    image.pack()
    return image


def everywhere(u, v):  # Blender's equirectangular layout
    phi, e = (0.5 - u) * math.tau, (v - 0.5) * math.pi
    return np.stack([np.cos(phi) * np.cos(e), np.sin(e), -np.sin(phi) * np.cos(e)])


SKY_YAW, SKY_LOW, SKY_HIGH = rad(84), rad(-4), rad(62)


def window_on_sky(u, v):
    return direction((u * 2 - 1) * SKY_YAW, SKY_LOW + v * (SKY_HIGH - SKY_LOW))


def dome():
    rows, columns, radius = 24, 64, 5200
    verts = [tuple(TO_BLENDER @ V(direction((i / columns * 2 - 1) * SKY_YAW, SKY_LOW + j / rows * (SKY_HIGH - SKY_LOW)) * radius)) for j in range(rows + 1) for i in range(columns + 1)]
    faces = [(j * (columns + 1) + i + 1, j * (columns + 1) + i, (j + 1) * (columns + 1) + i, (j + 1) * (columns + 1) + i + 1) for j in range(rows) for i in range(columns)]
    mesh = bpy.data.meshes.new("sky")
    mesh.from_pydata(verts, [], faces)
    uv = mesh.uv_layers.new(name="UVMap")
    for loop in mesh.loops:
        uv.data[loop.index].uv = ((loop.vertex_index % (columns + 1)) / columns, (loop.vertex_index // (columns + 1)) / rows)
    ob = bpy.data.objects.new("sky", mesh)
    ob.hide_render = True
    scene.collection.objects.link(ob)
    return ob


# ------------------------------------------------------------------- materials
def add_haze(mat, image, distance=1150.0):
    """Air between the visitor and far terrain, tinted by the horizon behind it."""
    n, l = mat.node_tree.nodes, mat.node_tree.links
    output = next(x for x in n if x.type == "OUTPUT_MATERIAL")
    shader = output.inputs[0].links[0].from_socket
    geo = n.new("ShaderNodeNewGeometry")
    length = n.new("ShaderNodeVectorMath")
    length.operation = "LENGTH"
    l.new(geo.outputs["Position"], length.inputs[0])
    power = n.new("ShaderNodeMath")
    power.operation = "DIVIDE"
    power.inputs[1].default_value = -distance
    l.new(length.outputs["Value"], power.inputs[0])
    e = n.new("ShaderNodeMath")
    e.operation = "EXPONENT"
    l.new(power.outputs[0], e.inputs[0])
    fac = n.new("ShaderNodeMath")
    fac.operation = "SUBTRACT"
    fac.inputs[0].default_value = 1
    l.new(e.outputs[0], fac.inputs[1])
    split_ = n.new("ShaderNodeVectorMath")
    split_.operation = "MULTIPLY"
    split_.inputs[1].default_value = (1, 1, 0)
    l.new(geo.outputs["Position"], split_.inputs[0])
    unit = n.new("ShaderNodeVectorMath")
    unit.operation = "NORMALIZE"
    l.new(split_.outputs[0], unit.inputs[0])
    lift = n.new("ShaderNodeVectorMath")
    lift.operation = "ADD"
    lift.inputs[1].default_value = (0, 0, 0.03)
    l.new(unit.outputs[0], lift.inputs[0])
    air = n.new("ShaderNodeTexEnvironment")
    air.image = image
    l.new(lift.outputs[0], air.inputs[0])
    glow = n.new("ShaderNodeEmission")
    glow.inputs[1].default_value = 0.9
    l.new(air.outputs[0], glow.inputs[0])
    mix = n.new("ShaderNodeMixShader")
    l.new(fac.outputs[0], mix.inputs[0])
    l.new(shader, mix.inputs[1])
    l.new(glow.outputs[0], mix.inputs[2])
    l.new(mix.outputs[0], output.inputs[0])


def ground_material(name, dust, rock, dusty):
    mat = material(name, dust, 0.9, 0.0, bump=0.0, grime=0.5)
    n, l = mat.node_tree.nodes, mat.node_tree.links
    bsdf = n["Principled BSDF"]
    base = bsdf.inputs["Base Color"].links[0].from_socket
    geo = n.new("ShaderNodeNewGeometry")
    z = n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Normal"], z.inputs[0])
    slope = n.new("ShaderNodeMapRange")
    slope.inputs["From Min"].default_value, slope.inputs["From Max"].default_value = dusty
    l.new(z.outputs[2], slope.inputs["Value"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*rock, 1)
    l.new(slope.outputs[0], mix.inputs["Factor"])
    l.new(base, mix.inputs["B"])
    l.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
    previous = None
    for scale, strength, depth in ((1.3, 0.5, 0.25), (9, 0.65, 0.05), (46, 0.6, 0.012), (160, 0.45, 0.003)):
        t = n.new("ShaderNodeTexNoise")
        t.inputs["Scale"].default_value = scale
        t.inputs["Detail"].default_value = 6
        t.inputs["Roughness"].default_value = 0.62
        l.new(geo.outputs["Position"], t.inputs["Vector"])
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = strength, depth
        l.new(t.outputs["Fac"], b.inputs["Height"])
        if previous:
            l.new(previous, b.inputs["Normal"])
        previous = b.outputs[0]
    l.new(previous, bsdf.inputs["Normal"])
    return mat


# ----------------------------------------------------------------------- rocks
def rock_mesh(items, r, height, material):
    """items: x, z, size and level of detail (2 to 4) of each rock."""
    shapes = {}
    for level in (2, 3, 4):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=level, radius=1)
        shapes[level] = (np.array([v.co for v in bm.verts], np.float32), np.array([[v.index for v in f.verts] for f in bm.faces]))
        bm.free()
    verts, faces, base = [], [], 0
    for x, z, size, level in items:
        p, f = shapes[level]
        # Flat broken faces: cut a ball with random planes, then roughen it.
        q = p.copy()
        for _ in range(9 + level * 2):
            n = r.normal(size=3)
            n /= np.linalg.norm(n)
            over = np.clip(q @ n - r.uniform(0.42, 0.85), 0, None)
            q -= over[:, None] * n
        seed = r.uniform(10, 90, 3)
        q += p * (fbm((q * 2.1 + seed).T.astype(np.float32), 6)[:, None] - 0.5) * 0.34
        q *= r.uniform((0.8, 0.8, 0.5), (1.35, 1.2, 0.95)) * size
        a = r.uniform(0, math.tau)
        q = q @ np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        q += (x, -z, float(height([x], [z])[0]) + size * 0.12)
        verts.append(q)
        faces.append(f + base)
        base += len(q)
    mesh = bpy.data.meshes.new("rocks")
    mesh.from_pydata(np.concatenate(verts).tolist(), [], np.concatenate(faces).tolist())
    mesh.materials.append(material)
    ob = bpy.data.objects.new("rocks", mesh)
    scene.collection.objects.link(ob)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.shade_smooth_by_angle(angle=rad(32))
    return ob
