"""Bakes the light of the haveli once, in three groups: own lanterns, guest lantern, moon. usage: bake.py SIZE SPP"""
import bpy, sys, math, time
sys.path.insert(0, '/tmp/hv'); from world import *
SIZE, SPP = int(sys.argv[1]), int(sys.argv[2])
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
t = time.time(); obs = [interior(), exterior(), floor()]
print('build', time.time() - t, [len(o.data.polygons) for o in obs], flush=True)
stone = bpy.data.materials.new('stone'); stone.use_nodes = True
bs = stone.node_tree.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (.60, .56, .51, 1); bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = 0
img = stone.node_tree.nodes.new('ShaderNodeTexImage'); stone.node_tree.nodes.active = img
for o in obs:
    o.data.materials.clear(); o.data.materials.append(stone); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0008, area_weight=.2); bpy.ops.object.mode_set(mode='OBJECT')
print('uv', time.time() - t, flush=True); bpy.ops.wm.save_as_mainfile(filepath='/tmp/hv/haveli.blend')
G = {'own': [], 'guest': [], 'moon': []}
def point(g, p, w, r=.09):
    l = bpy.data.lights.new('l', 'POINT'); l.energy = w; l.shadow_soft_size = r; o = bpy.data.objects.new('l', l); o.location = p; bpy.context.collection.objects.link(o); G[g].append(o); return o
for p in LANTERNS: point('own', p, 42)
point('own', (0, -16.6, 3.6), 30)
for s in (-1, 1):
    for x in (7.0, 9.7): point('own', (s * x, .95, .35), 40)                 # lamps at the foot of the front wall
    for x in (2.9, 5.2, 8.35, 11.0): point('own', (s * x, 1.0, 6.95), 26)
    point('own', (s * 13.2, 4.0, 2.2), 45); point('own', (s * 10.2, -.95, 12.4), 30); point('own', (s * 5.2, -1.1, 12.2), 22); point('own', (s * 6.65, .55, 8.6), 22); point('own', (s * 3.95, -1.2, 3.2), 25)
for p in FRONT: point('own', p, 34)
point('own', (0, -2.6, 13.2), 70, .2); point('own', (0, -.9, 8.6), 35)
point('guest', (HERO[0], HERO[1], HERO[2] - .03), 130, .05)
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 6; sun.angle = .012; so = bpy.data.objects.new('s', sun); so.rotation_euler = Vector((.80, -.32, -.62)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(so); G['moon'].append(so)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']
sc.cycles.samples = SPP; sc.cycles.max_bounces = 5; sc.cycles.diffuse_bounces = 5; sc.cycles.sample_clamp_indirect = 8; sc.render.bake.margin = 6; sc.cycles.use_adaptive_sampling = False
wn = {'interior': SIZE, 'exterior': SIZE, 'floor': SIZE // 2}
for g in (sys.argv[3].split(',') if len(sys.argv) > 3 else G):
    for k, ls in G.items():
        for l in ls: l.hide_render = k != g
    bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = .55 if g == 'moon' else 0
    for o in [x for x in obs if len(sys.argv) < 5 or x.name in sys.argv[4]]:
        n = wn[o.name]; im = bpy.data.images.new(f'{o.name}_{g}', n, n, float_buffer=True, alpha=True); img.image = im
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6); im.filepath_raw = f'/tmp/hv/bake/{o.name}_{g}.exr'; im.file_format = 'OPEN_EXR'; im.save(); print(o.name, g, round(time.time() - t), flush=True)
