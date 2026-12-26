"""Drops hidden faces, bakes light into textures and exports a GLB."""
import time

from bpy_extras.mesh_utils import mesh_linked_uv_islands

from common import *  # noqa: F403


def bake_scene(OBJECTS, OUT, SIZES, SAMPLES, stops, view, file, QUICK=False, fixed=None, extra=None, precision=14):
    """
    stops: every place the visitor's camera passes through.
    fixed: objects that already have a texture layout, mapped to a lighter mesh to ship.
    extra: images that only need the film look applied.
    precision: bits per position; wide scenes need more or nearby ground breaks into steps.
    """
    fixed = fixed or {}
    os.makedirs(OUT, exist_ok=True)
    clock = time.time()


    def log(*a):
        print("BAKE", round(time.time() - clock), *a, flush=True)


    # Every place the visitor's camera passes through while the cockpit is in view.
    stops = [TO_BLENDER @ V(p) for p in stops]

    verts, polys = [], []
    for name in SIZES:
        mesh = OBJECTS[name].data
        base = len(verts)
        verts += [v.co.copy() for v in mesh.vertices]
        polys += [[base + i for i in p.vertices] for p in mesh.polygons]
    tree = BVHTree.FromPolygons(verts, polys)
    log("tree", len(polys))


    def visible(point, normal):
        for eye in stops:
            ray = point - eye
            if ray.dot(normal) >= 0:
                continue
            distance = ray.length
            hit = tree.ray_cast(eye, ray / distance, distance)
            if hit[0] is None or hit[3] > distance - 0.004:
                return True
        return False


    for name in SIZES:
        ob = OBJECTS[name]
        if name in fixed:
            OBJECTS[name + "_visible"] = ob
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        keep = set()
        for f in bm.faces:
            c = f.calc_center_median()
            if visible(c, f.normal) or (f.calc_area() > 0.0004 and any(visible(c.lerp(v.co, 0.85), f.normal) for v in f.verts)):
                keep.add(f.index)
        # One extra ring avoids pinholes at the edge of what is visible.
        grown = {g.index for f in bm.faces if f.index in keep for v in f.verts for g in v.link_faces}
        total = len(bm.faces)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in grown], context="FACES")
        clone = ob.copy()
        clone.data = bpy.data.meshes.new(name + "_visible")
        bm.to_mesh(clone.data)
        for m in ob.data.materials:
            clone.data.materials.append(m)
        log(name, "faces", total, "->", len(bm.faces))
        bm.free()
        scene.collection.objects.link(clone)
        # The full mesh still blocks and bounces light; it must not hide the copy.
        OBJECTS[name + "_visible"] = clone

    for name in SIZES:
        if name in fixed:
            continue
        ob = OBJECTS[name + "_visible"]
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        ob.data.uv_layers.new(name="UVMap")
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, scale_to_bounds=False)
        bpy.ops.object.mode_set(mode="OBJECT")
        # Give surfaces close to the camera more of the texture.
        mesh = ob.data
        uv = mesh.uv_layers.active.data
        islands = mesh_linked_uv_islands(mesh)
        for island in islands:
            center = sum((mesh.polygons[i].center for i in island), V()) / len(island)
            scale = 1 / max(0.9, min((center - s).length for s in stops))
            for i in island:
                for li in mesh.polygons[i].loop_indices:
                    uv[li].uv = uv[li].uv * scale
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, margin_method="FRACTION", margin=1.5 / SIZES[name], shape_method="AABB")
        bpy.ops.object.mode_set(mode="OBJECT")
        log(name, "uv islands", len(islands))

    camera(view)
    bake = scene.render.bake
    bake.view_from = "ACTIVE_CAMERA"
    bake.margin = 6
    bake.margin_type = "EXTEND"
    images = {}
    for name, size in SIZES.items():
        ob = OBJECTS[name + "_visible"]
        # Swap the full mesh for the visible one only as a target: hide the original
        # from camera rays so both surfaces do not fight, while it keeps shadowing.
        full = OBJECTS[name]
        full.hide_render = name not in fixed
        if QUICK:
            size //= 4
        image = bpy.data.images.new(name, size, size, float_buffer=True)
        for m in ob.data.materials:
            node = m.node_tree.nodes.new("ShaderNodeTexImage")
            node.image = image
            m.node_tree.nodes.active = node
        scene.cycles.samples = 8 if QUICK else SAMPLES[name]
        bpy.ops.object.select_all(action="DESELECT")
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.bake(type="COMBINED")
        ob.hide_render = name not in fixed
        full.hide_render = False
        images[name] = image
        log(name, "baked")

    images.update(extra or {})
    # Denoise and apply the film look, then save.
    scene.use_nodes = True
    tree = scene.node_tree
    for name, image in images.items():
        tree.nodes.clear()
        source = tree.nodes.new("CompositorNodeImage")
        source.image = image
        denoise = tree.nodes.new("CompositorNodeDenoise")
        out = tree.nodes.new("CompositorNodeComposite")
        tree.links.new(source.outputs[0], denoise.inputs[0])
        tree.links.new(denoise.outputs[0], out.inputs[0])
        scene.render.resolution_x, scene.render.resolution_y = image.size
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = os.path.join(OUT, name + ".png")
        bpy.ops.render.render(write_still=True)
        log(name, "saved")

    bpy.ops.object.select_all(action="DESELECT")
    for name, ob in OBJECTS.items():
        if name in SIZES:
            continue
        ob.hide_render = False
        ob.data.materials.clear()
        ob.name = name.replace("_visible", "")
        ob.select_set(True)
    for name in SIZES:
        if name in fixed:  # ship the light version that shares the same layout
            OBJECTS[name].select_set(False)
            OBJECTS[name].name = name + "_full"
            fixed[name].name = name
            fixed[name].select_set(True)
            continue
        OBJECTS[name].name = name + "_full"
        OBJECTS[name + "_visible"].name = name
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(OUT, f"{file}.glb"), export_format="GLB", use_selection=True, export_normals=False,
        export_materials="NONE", export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7,
        export_draco_position_quantization=precision, export_draco_texcoord_quantization=14,
    )
    log("done")
