"""Plain clay views of meshes, to judge shape alone. blender -b -P view.py -- out.png a.glb b.glb ..."""
import bpy, sys, math; from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; out, files = a[0], a[1:]; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
m = bpy.data.materials.new('clay'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .36, .32, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .6
for i, f in enumerate(files):
    bpy.ops.import_scene.gltf(filepath=f); src = [o for o in bpy.context.selected_objects if o.type == 'MESH'][0]
    for r, t in enumerate((0, 50)):
        o = src.copy(); sc.collection.objects.link(o); o.rotation_mode = 'XYZ'; o.rotation_euler = (math.radians(90) if False else src.rotation_euler.x, 0, 0); o.location = (i * 2.1, 0, -r * 2.15); o.data.materials.clear(); o.data.materials.append(m); o.matrix_world = __import__('mathutils').Matrix.Translation(o.location) @ __import__('mathutils').Matrix.Rotation(math.radians(t), 4, 'Z') @ src.matrix_world
        for p in o.data.polygons: p.use_smooth = True
    bpy.data.objects.remove(src)
c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); c.type = 'ORTHO'; n = len(files); c.ortho_scale = max(n * 2.1, 4.3); o.location = ((n - 1) * 1.05, -10, -1.07); o.rotation_euler = (math.pi / 2, 0, 0); sc.camera = o
for at, e, s in (((-4, -7, 6), 900, 3), ((7, -3, 2), 200, 5), ((2, 6, 5), 700, 3)):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e * max(1, n / 2); L.size = s; q = bpy.data.objects.new('l', L); q.location = Vector(at) + Vector((n, 0, 0)); q.rotation_euler = (Vector(((n - 1), 0, -1)) - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .55, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .4
sc.render.engine = 'BLENDER_EEVEE'; sc.render.resolution_x = n * 300; sc.render.resolution_y = int(n * 300 * 4.3 / (n * 2.1)) if n * 2.1 > 4.3 else n * 300; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print('VIEWED')
