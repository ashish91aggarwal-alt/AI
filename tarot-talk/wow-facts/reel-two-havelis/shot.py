"""Renders frames of the two-haveli shot. usage: shot.py W H SPP FPS outdir t0,t1,... | a:b (frame range)   env S=seconds scale"""
import bpy, sys, math, os, time
sys.path.insert(0, '/tmp/hv'); from world import *
W, H, SPP, FPS, OUT, WHAT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/tmp/hv/haveli.blend'); sc = bpy.context.scene; C = bpy.context.collection
GOLD, BLUE = (1.0, .44, .11), (.075, .25, 1.0)
MOON = (.34, .50, 1.0)

class N:
    """Small helper to write shader graphs as expressions."""
    def __init__(s, name): s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear()
    def __call__(s, kind, out=0, props=None, **ins):
        n = s.t.nodes.new('ShaderNode' + kind)
        for k, v in (props or {}).items(): setattr(n, k, v)
        for k, v in ins.items():
            i = n.inputs[int(k[1:])] if k[0] == 'i' and k[1:].isdigit() else n.inputs[k.replace('_', ' ')]
            if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, i)
            else: i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == 'RGBA' else v
        return n.outputs[out]
    def math(s, op, a, b=0.0, c=0.0): return s('Math', props={'operation': op}, i0=a, i1=b, i2=c)
    def mul(s, a, b): return s('VectorMath', props={'operation': 'MULTIPLY'}, i0=a, i1=b)
    def add(s, a, b): return s('VectorMath', props={'operation': 'ADD'}, i0=a, i1=b)
    def scale(s, a, k): return s('VectorMath', props={'operation': 'SCALE'}, i0=a, Scale=k)
    def ramp(s, f, a, b, lo=0.0, hi=1.0): return s('MapRange', props={'interpolation_type': 'SMOOTHSTEP'}, i0=f, i1=a, i2=b, i3=lo, i4=hi)
    def lerp(s, f, a, b): n = s.t.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; [s.t.links.new(v, n.inputs[i]) if isinstance(v, bpy.types.NodeSocket) else setattr(n.inputs[i], 'default_value', (*v, 1) if i else v) for i, v in ((0, f), (6, a), (7, b))]; return n.outputs[2]
    def done(s, surf): o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(surf, o.inputs[0]); return s.m
WT = {}
def weight(n, key):
    v = n.t.nodes.new('ShaderNodeValue'); WT.setdefault(key, []).append(v.outputs[0]); return v.outputs[0]
HAZE = (.0075, .0105, .021)
def haze(n, shader, k=.0095):
    d = n('CameraData', 1); f = n.math('SUBTRACT', 1.0, n.math('EXPONENT', n.math('MULTIPLY', n.math('MAXIMUM', n.math('SUBTRACT', d, 6.0), 0.0), -k)))
    return n('MixShader', i0=f, i1=shader, i2=n('Emission', Color=HAZE, Strength=1.0))

def stone(part):
    n = N(part); idx = n('ObjectInfo', 3)   # object index: 0 = Shani's haveli, 1 = Shukra's
    def tex(g):
        im = bpy.data.images.load(f'/tmp/hv/baked/{part}_{g}.exr'); im.colorspace_settings.name = 'Non-Color'; return n('TexImage', props={'image': im})
    ot = tex('own'); own = n.mul(n.scale(ot, n.math('POWER', n.math('ADD', n('RGBToBW', Color=ot), .02), .22)), n.lerp(idx, BLUE, GOLD)); gt = tex('guest'); guest = n.mul(n.scale(gt, n.ramp(n.math('POWER', n('RGBToBW', Color=gt), .5), .40, 2.3, .07, 1.0)), n.lerp(idx, GOLD, BLUE)); moon = n.mul(tex('moon'), MOON)
    w = lambda k: n.math('ADD', n.math('MULTIPLY', weight(n, k + '0'), n.math('SUBTRACT', 1.0, idx)), n.math('MULTIPLY', weight(n, k + '1'), idx))
    L = n.add(n.add(n.scale(own, w('own')), n.scale(guest, w('guest'))), n.scale(moon, w('moon')))
    p = n('NewGeometry', 0) if False else n('TexCoord', 3)
    big = n('TexNoise', 0, Vector=p, Scale=.9, Detail=8.0, Roughness=.62); fine = n('TexNoise', 0, Vector=p, Scale=26.0, Detail=6.0, Roughness=.7)
    vein = n('TexNoise', 0, Vector=n.add(p, n.scale(n('TexNoise', 1, Vector=p, Scale=1.3, Detail=4.0), 1.2)), Scale=.8, Detail=9.0, Roughness=.55)
    vv = n.math('ABSOLUTE', n.math('SUBTRACT', vein, .5)); v = n.ramp(vv, 0.0, .05, .90 if part != 'floor' else .82, 1.0)
    a = n.lerp(big, (.60, .55, .49), (.76, .715, .655)); a = n.scale(a, n.math('MULTIPLY', v, n.ramp(fine, .25, .75, .74, 1.10)))
    if part == 'floor':
        s = n('SeparateXYZ', 0, i0=p).node; q = .9
        def cell(o): return n.math('FLOOR', n.math('DIVIDE', o, q))
        ch = n.math('FLOORED_MODULO', n.math('ADD', cell(n.math('ADD', s.outputs[0], .45)), cell(s.outputs[1])), 2.0)
        a = n.mul(a, n.lerp(ch, (.94, .92, .90), (.30, .29, .31)))
        def line(o): return n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('DIVIDE', o, q)), .5))
        j = n.math('MAXIMUM', line(n.math('ADD', s.outputs[0], .45)), line(s.outputs[1])); a = n.scale(a, n.ramp(j, .490, .496, 1.0, .35))
        em = n('Emission', Color=n.mul(a, L), Strength=1.0)
        gl = n('BsdfAnisotropic', Color=(1, 1, 1), Roughness=n.ramp(big, .3, .7, .08, .20)); fr = n('Fresnel', IOR=1.5)
        return n.done(n('MixShader', i0=n.math('MINIMUM', n.math('MULTIPLY', fr, 1.15), 1.0), i1=em, i2=gl))
    z = n('SeparateXYZ', 2, i0=n('TexCoord', 3)); damp = n.ramp(n.math('ADD', z, n.math('MULTIPLY', big, 1.2)), -.8, 1.0, .55, 1.0)
    a = n.scale(a, damp); return n.done(haze(n, n('Emission', Color=n.mul(a, L), Strength=1.0)))

def metal():
    n = N('metal'); p = n('TexCoord', 3); w = n('TexNoise', 0, Vector=p, Scale=7.0, Detail=7.0, Roughness=.65); r = n.ramp(w, .35, .7, .24, .55)
    c = n.lerp(n.ramp(w, .38, .62), (.27, .175, .080), (.52, .345, .155)); g = n('BsdfAnisotropic', Color=c, Roughness=r)
    return n.done(n('AddShader', i0=g, i1=n('Emission', Color=(.004, .003, .002), Strength=1.0)))
def glass(name, c, key):
    n = N(name); lw = n('LayerWeight', 1, Blend=.5); z = n('SeparateXYZ', 2, i0=n('TexCoord', 3)); r = n.math('ADD', n.math('MULTIPLY', z, 1.0), .03)
    core = n.math('EXPONENT', n.math('MULTIPLY', n.math('MULTIPLY', r, r), -38.0)); s = n.math('MULTIPLY', core, n.ramp(lw, 0.0, .75, 1.0, .22)); w = n('TexNoise', 0, Vector=n('TexCoord', 3), Scale=9.0, Detail=3.0)
    s = n.math('MULTIPLY', n.math('MULTIPLY', s, n.ramp(w, .2, .8, .75, 1.15)), n.math('MULTIPLY', weight(n, key), 3.0))
    hot = tuple(.75 * x + .25 for x in c); em = n('Emission', Color=n.lerp(core, c, hot), Strength=s)
    tr = n('BsdfTransparent', Color=tuple(.35 + .65 * x for x in c)); gl = n('BsdfAnisotropic', Color=(1, 1, 1), Roughness=.05)
    return n.done(n('AddShader', i0=n('MixShader', i0=.45, i1=tr, i2=em), i1=n('MixShader', i0=n.math('MULTIPLY', n('Fresnel', IOR=1.45), .5), i1=n('Emission', Color=(0, 0, 0), Strength=0.0), i2=gl)))
def flame(key):
    n = N('flame'); return n.done(n('Emission', Color=(1.0, .80, .52), Strength=n.math('MULTIPLY', weight(n, key), 26.0)))

# ---- two copies of one building
M4 = Matrix.Translation((0, GAP, 0)) @ Matrix.Rotation(pi, 4, 'Z'); ROOT = [Matrix(), M4]
for part in ('interior', 'exterior', 'floor'):
    o = bpy.data.objects[part]; o.data.materials.clear(); o.data.materials.append(stone(part)); o.pass_index = 0
    b = o.copy(); C.objects.link(b); b.matrix_world = M4; b.pass_index = 1
met, gls, fl = lantern(); met = join('metal', met); mm = metal(); met.data.materials.append(mm)
gls = bpy.data.objects.new('glass', gls); fl = bpy.data.objects.new('flame', fl); C.objects.link(gls); C.objects.link(fl)
for p in fl.data.polygons: p.use_smooth = True
chain = join('chain', [lathe([(.006, 0), (.006, 1)], 6)]); chain.data.materials.append(mm)
for o in (met, gls, fl, chain): o.hide_render = True
def variant(o, mat): d = o.data.copy(); d.materials.clear(); d.materials.append(mat); return d
mats = {'g': (variant(gls, glass('glassG', GOLD, 'lg')), variant(fl, flame('lg'))), 'b': (variant(gls, glass('glassB', BLUE, 'lb')), variant(fl, flame('lb')))}
mats['hg'] = (variant(gls, glass('glassHG', GOLD, 'hg')), variant(fl, flame('hg'))); mats['hb'] = mats['b']
HANG = []
def hang(root, p, col, s, top):
    e = bpy.data.objects.new('hang', None); C.objects.link(e); e.empty_display_size = .1
    for d in (met.data, *mats[col]): o = bpy.data.objects.new('ln', d); C.objects.link(o); o.parent = e; o.scale = (s,) * 3; o.location = (0, 0, p[2] - top)
    c = bpy.data.objects.new('ch', chain.data); C.objects.link(c); c.parent = e; ln = top - p[2] - .57 * s; c.scale = (s, s, ln); c.location = (0, 0, -ln)
    HANG.append((e, root @ Matrix.Translation((p[0], p[1], top)), len(HANG)))
for k, root in enumerate(ROOT):
    own, guest = ('b', 'g') if k == 0 else ('g', 'b')
    for p in LANTERNS: hang(root, p, own, .85, CAP + 1.62)
    for p in FRONT: hang(root, p, own, .95, 6.25)
    hang(root, HERO, 'h' + guest, 1.25, CAP + 1.94)

# ---- glow behind the front windows, and lamps at the wall foot
def pane(root, col, key, x, z, w, h, y=-.45):
    n = N('pane'); g = n('TexNoise', 0, Vector=n('TexCoord', 3), Scale=.8); m = n.done(haze(n, n('Emission', Color=col, Strength=n.math('MULTIPLY', weight(n, key), n.ramp(g, .3, .7, .35, 1.0)))))
    me = bpy.data.meshes.new('pane'); me.from_pydata([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h), (x - w / 2, y, z + h)], [], [(0, 1, 2, 3)]); me.materials.append(m)
    o = bpy.data.objects.new('pane', me); o.matrix_world = root; C.objects.link(o)
for k, root in enumerate(ROOT):
    col, key = (BLUE, 'pb') if k == 0 else (GOLD, 'pg')
    for s in (-1, 1): pane(root, col, key, s * 8.35, .9, 5.0, 3.8); pane(root, col, key, s * 6.4, 7.1, 9.6, 3.0)
    pane(root, col, key, 0, 7.0, 2.6, 3.4)

# ---- water, banks, sky
n = N('water'); T4 = weight(n, 'time'); pw = n('TexCoord', 3)
def wave(sx, sy, d, k): return n('TexNoise', 0, props={'noise_dimensions': '4D'}, Vector=n.mul(pw, (sx, sy, 1.0)), W=n.math('MULTIPLY', T4, k), Scale=1.0, Detail=d, Roughness=.55)
hgt = n.math('ADD', n.math('MULTIPLY', wave(.35, .55, 2.0, .16), 1.0), n.math('MULTIPLY', wave(1.7, 2.6, 3.0, .42), .22))
bp = n('Bump', Strength=1.0, Distance=.065, Height=hgt)
g = n('BsdfAnisotropic', Color=(.95, .97, 1), Roughness=.035, Normal=bp)
n.done(haze(n, n('MixShader', i0=n('Fresnel', IOR=1.333, Normal=bp), i1=n('Emission', Color=(.0016, .0034, .0062), Strength=1.0), i2=g), .005)); wm = n.m
me = bpy.data.meshes.new('water'); q = 900; me.from_pydata([(-q, -q, WATER), (q, -q, WATER), (q, q, WATER), (-q, q, WATER)], [], [(0, 1, 2, 3)]); me.materials.append(wm); C.objects.link(bpy.data.objects.new('water', me))
random.seed(4); n = N('bank'); n.done(n('Emission', Color=(.0042, .0058, .0115), Strength=1.0)); vs, fs = [], []
for i in range(721):
    a = i / 720 * 2 * pi; r = 330; h = 9 + 7 * math.sin(a * 5 + 1) + 5 * math.sin(a * 11 + 2) + 2.2 * math.sin(a * 37) + random.random() * 2.4
    vs += [(r * math.cos(a), GAP / 2 + r * math.sin(a), WATER), (r * math.cos(a), GAP / 2 + r * math.sin(a), max(h, 3))]
    if i: fs.append((2 * i - 2, 2 * i, 2 * i + 1, 2 * i - 1))
me = bpy.data.meshes.new('bank'); me.from_pydata(vs, [], fs); me.materials.append(n.m); C.objects.link(bpy.data.objects.new('bank', me))
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N.__new__(N); n.t = w.node_tree
d = n('TexCoord', 0); z = n('SeparateXYZ', 2, i0=d); col = n.lerp(n.ramp(z, 0.0, .55), (.0125, .0185, .040), (.0022, .0040, .0125))
mw = n('TexNoise', 0, Vector=d, Scale=3.2, Detail=9.0, Roughness=.62); band = n.math('EXPONENT', n.math('MULTIPLY', n.math('POWER', n('VectorMath', 1, props={'operation': 'DOT_PRODUCT'}, i0=d, i1=(.62, .10, -.55)), 2.0), -16.0))
col = n.add(col, n.scale((.030, .034, .055), n.math('MULTIPLY', n.math('MULTIPLY', band, n.ramp(mw, .42, .75)), n.ramp(z, .02, .3))))
for sc_, th, br in ((95.0, .080, 1.3), (210.0, .10, .5)):
    vn = n.t.nodes.new('ShaderNodeTexVoronoi'); vn.inputs['Scale'].default_value = sc_; n.t.links.new(d, vn.inputs['Vector'])
    rnd = n('SeparateXYZ', 0, i0=vn.outputs['Color']); s = n.math('MULTIPLY', n.ramp(vn.outputs['Distance'], 0.0, th * 1.6, 1.0, 0.0), n.math('MULTIPLY', n.math('POWER', rnd, 7.0), br))
    col = n.add(col, n.scale((.80, .88, 1.0), n.math('MULTIPLY', s, n.ramp(z, .02, .20))))
o = n.t.nodes.new('ShaderNodeOutputWorld'); n.t.links.new(n('Background', Color=col, Strength=1.0), o.inputs[0])

# ---- camera: one walk, one glide, one slow turn
def sm(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * x * (x * (6 * x - 15) + 10)
def mono(keys, t):   # smooth curve through keys, no overshoot
    T = [k[0] for k in keys]; Y = [k[1] for k in keys]; t = min(max(t, T[0]), T[-1]); m = len(T)
    d = [(Y[i + 1] - Y[i]) / (T[i + 1] - T[i]) for i in range(m - 1)]
    g = [0] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, m - 1)] + [0]
    i = max(j for j in range(m - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    return (2 * u**3 - 3 * u * u + 1) * Y[i] + (u**3 - 2 * u * u + u) * h * g[i] + (-2 * u**3 + 3 * u * u) * Y[i + 1] + (u**3 - u * u) * h * g[i + 1]
HB = M4 @ Vector(HERO); END = 23.4
def camera(t):
    # walk through the first hall, glide over the water, slow down on the steps, half a circle around the blue lantern
    y = mono([(-1.2, -17.2), (0, -15.9), (4.0, -10.9), (6.4, -7.3), (8.6, -2.6), (10.0, 5.0), (11.3, 17.0), (12.4, 27.4), (13.4, 33.4), (14.9, HB.y - 2.9)], t)
    x = mono([(0, .0), (3.6, .12), (6.2, .80), (8.4, .10), (9.5, 0), (15, 0)], t)
    z = mono([(0, 1.66), (6, 1.62), (8.6, 1.60), (10.5, .75), (11.6, .85), (13.2, 1.62), (15.5, 1.74), (END, 1.90)], t)
    u = min(max((t - 13.5) / 5.5, 0), 1); u = u * u * (3 - 2 * u); f = pi * u; r = 1 / math.hypot(math.sin(f) / 1.45, math.cos(f) / 2.9)
    push = .16 * sm(18.5, END + 2.5, t)
    p = Vector((x + r * math.sin(f) + .72 * u, y + 2.9 - r * math.cos(f) - push, z))
    look1 = Vector((mono([(0, 0), (4.2, .10), (6.0, .1), (8, 0)], t), y + 8, z + mono([(0, 1.05), (4.5, .85), (7, .55), (9, 1.10), (11.3, 1.35), (13, .9), (15, .75)], t)))
    look2 = Vector((HB.x + .36 * u, HB.y, HB.z - mono([(12, -.10), (16, -.05), (END, .02)], t))); q = sm(12.2, 14.6, t)
    d = (look1 - p).normalized().lerp((look2 - p).normalized(), q).normalized(); return p, d, mono([(0, 70), (6, 72), (10.5, 76), (15, 70), (18.8, 60), (END, 54)], t)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); C.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.clip_start = .05; cd.clip_end = 2000
def fl_(t, s): return 1 + .055 * math.sin(t * 7.3 + s) + .035 * math.sin(t * 12.9 + 2 * s) + .03 * math.sin(t * 3.1 + 3 * s)
def setup(t):
    p, d, f = camera(t); cam.matrix_world = Matrix.Translation(p) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cd.angle = math.radians(f)
    a, b = fl_(t, 0), fl_(t, 5)
    V = {'own0': .42 * a, 'own1': .60 * b, 'guest0': .60 * b, 'guest1': .60 * a, 'moon0': .07, 'moon1': .02, 'lg': b, 'lb': a * 1.25, 'pb': .20 * a, 'pg': .55 * b, 'time': t}
    far = sm(15.0, 17.5, t); near = .42 + .58 * sm(2.0, 8.0, t)   # out of sight, or too slow to notice: the far haveli steps back, then forward
    V['guest0'] *= 1 + 3.2 * far; V['own0'] *= 1 + .55 * far; V['pb'] *= 1 + 1.2 * far; V['hg'] = b * (1 + 5 * far); V['own1'] *= near; V['pg'] *= near
    for k, v in V.items():
        for s in WT[k]: s.default_value = v
    for e, m, i in HANG: e.matrix_world = m @ Matrix.Rotation(.012 * math.sin(t * 1.35 + i * 1.7), 4, 'X') @ Matrix.Rotation(.010 * math.sin(t * 1.12 + i * 2.3), 4, 'Y')
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True
c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 4; c.glossy_bounces = 3; c.transparent_max_bounces = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.use_light_tree = False; c.pixel_filter_type = 'BLACKMAN_HARRIS'
try: w.cycles.sampling_method = 'NONE'
except Exception as e: print(e)
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'DWAA' if False else 'ZIP'
if ':' in WHAT: a, b = map(int, WHAT.split(':')); jobs = [(i, i / FPS) for i in range(a, b)]
else: jobs = [(f'{float(x):05.2f}', float(x)) for x in WHAT.split(',')]
for i, t in jobs:
    fn = f'{OUT}/{i:05d}.exr' if isinstance(i, int) else f'{OUT}/s{i}.exr'
    if isinstance(i, int) and os.path.exists(fn): continue
    t0 = time.time(); setup(t); r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); print('done', i, round(time.time() - t0, 1), flush=True)
