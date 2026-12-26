"""Two walks through the years. One arch = one year. Hard years are a steep climb pushing a stone, good years a level garden. usage: walk.py W H SPP outdir name,name.. | FPS a:b"""
import bpy, sys, math, os, time, random, numpy as np
sys.path.insert(0, '/tmp/yr'); import ornate; from hworld import arch, panel, frame, join, box, column, lathe, dome
from mathutils import Matrix, Vector, Euler
pi = math.pi; W, H, SPP, OUT, WHAT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context.collection
BAY = 3.6; SEP = 17.0
DASHA = [('SHANI', 19, 0), ('BUDH', 17, 1), ('KETU', 7, 0), ('SHUKRA', 20, 1), ('SURYA', 6, 0), ('CHANDRA', 10, 1), ('MANGAL', 7, 0), ('RAHU', 18, 0), ('GURU', 16, 1)]   # name, years, gentle
ST = []; q_ = 0
for nm, yr, ok in DASHA: ST.append((nm, q_, q_ + yr, ok)); q_ += yr
PATH = [dict(x=0.0, n=120, a=0, b=0)]; SEP = 1e4; BLOOM = [(a * BAY, b * BAY) for _, a, b, ok in ST if ok]
SUN = Vector((-.74, .22, -.60)).normalized()

class N:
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
    def noise(s, p, sc_, d=5.0, r=.6, o=0): return s('TexNoise', o, Vector=p, Scale=sc_, Detail=d, Roughness=r)
    def pos(s): return s('NewGeometry', 0)
    def done(s, surf, haze=True):
        if haze:
            d = s('CameraData', 1); f = s.math('SUBTRACT', 1.0, s.math('EXPONENT', s.math('MULTIPLY', s.math('MAXIMUM', s.math('SUBTRACT', d, 5.0), 0.0), s.math('MULTIPLY', weight(s, 'fog'), -1.0)))); f = s.math('MULTIPLY', f, s('LightPath', 0))
            surf = s('MixShader', i0=f, i1=surf, i2=s('Emission', Color=s.lerp(weight(s, 'sunny'), (.10, .070, .050), (.46, .30, .17)), Strength=1.0))
        o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(surf, o.inputs[0]); return s.m
WT = {}
def weight(n, key): v = n.t.nodes.new('ShaderNodeValue'); WT.setdefault(key, []).append(v.outputs[0]); return v.outputs[0]
def alive(x, y):
    if abs(x) > 5: y += min(1, (abs(x) - 5) / 12) * (7 * mn.noise((x * .045, 3.1, 0)) + 2.5 * mn.noise((x * .16, 8.2, 0)))
    return any(a < y < b for a, b in BLOOM)
def hp(k, y):   # hard stretches climb and come down again
    for _, a, b, ok in ST:
        if not ok and a * BAY < y < b * BAY: return min(5.0, (b - a) * .3) * math.sin(pi * (y / BAY - a) / (b - a)) ** 2
    return 0.0
def sstep(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
from mathutils import noise as mn
def hg(x, y):
    dx = abs(x); hard = not alive(x, y); amp = sstep(1.7, 5.5, dx) * (1.5 if hard else .25)
    return hp(0, y) + amp * mn.noise((x * .33, y * .33, 1.7)) + (.35 * sstep(1.9, 3.2, dx) * abs(mn.noise((x * 1.3, y * 1.3, 4))) if hard else 0) - .03
def obj(name, me, m=None, mat=None):
    if mat: me.materials.clear(); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.matrix_world = m or Matrix(); return o
def mesh(name, V, F, mat, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return me

# ---- materials
IM = {}
def pic(name, raw=False):
    if name not in IM: IM[name] = bpy.data.images.load(f'/tmp/yr/tx/{name}.png'); IM[name].colorspace_settings.name = 'Non-Color' if raw else 'sRGB'
    return IM[name]
def tex(n, name, sc_, raw=False, vec=None, box_=True):
    p = n('Mapping', Vector=vec if vec is not None else n('TexCoord', 3), Scale=(sc_,) * 3); return n('TexImage', props={'image': pic(name, raw), **({'projection': 'BOX', 'projection_blend': .25} if box_ else {})}, Vector=p)
def seen(n, full, flat): return n('MixShader', i0=n.math('MAXIMUM', n('LightPath', 0), n('LightPath', 3)), i1=n('BsdfDiffuse', Color=flat), i2=full)
def m_tex(name, t, sc_, tint=(1, 1, 1), rough=.8, dist=.03, flat=(.1, .1, .1), extra=None, vec=None, strength=1.0, spec=.5):
    n = N(name); v = n('NewGeometry', 0) if vec == 'world' else None; c = n.mul(tex(n, t + '_c', sc_, vec=v), tint)
    if extra: c = extra(n, c)
    b = n('Bump', Strength=strength, Distance=dist, Height=n('RGBToBW', Color=tex(n, t + '_h', sc_, True, vec=v)))
    return n.done(seen(n, n('BsdfPrincipled', Base_Color=c, Roughness=rough, Normal=b, Specular_IOR_Level=spec), flat))
BLACK = m_tex('black', 'block', .42, (1.2, 1.1, 1.0), .30, .035, (.08, .078, .075)); MARBLE = m_tex('marble', 'marble', .42, (.98, .93, .85), .34, .012, (.55, .40, .27))
ROCKM = m_tex('rockm', 'rock', .30, (1.15, 1.02, .90), .85, .12, (.12, .11, .10), vec='world'); BALLM = m_tex('ballm', 'rock', .34, (1.9, 1.8, 1.7), .55, .10, (.10, .098, .095))
def m_gold(name, col, dirt, r0, r1, sc_=1.6):
    n = N(name); t = n('SeparateXYZ', 0, i0=tex(n, 'metal_c', sc_, True)).node; pt = n('NewGeometry', 7); cr = n.ramp(pt, .44, .515); g = n.math('MULTIPLY', cr, n.ramp(t.outputs[1], .15, .95, 1.0, .55))
    b = n('Bump', Strength=.35, Distance=.012, Height=n('RGBToBW', Color=tex(n, 'metal_h', sc_, True)))
    return n.done(seen(n, n('BsdfPrincipled', Base_Color=n.lerp(g, dirt, col), Metallic=n.ramp(g, 0.0, .5, .35, 1.0), Roughness=n.ramp(t.outputs[0], .2, .9, r0, r1), Normal=b), tuple(.6 * x for x in col)))
GOLD, OLD = m_gold('gold', (1.0, .68, .30), (.09, .038, .012), .18, .44), m_gold('oldgold', (.56, .36, .165), (.030, .020, .012), .30, .62)
IRON = m_gold('iron', (.17, .155, .15), (.05, .022, .012), .32, .7, 1.2)
def m_ground():
    n = N('ground'); p = n('NewGeometry', 0); b = n('Attribute', 2, props={'attribute_name': 'alive'}); flat = n('Mapping', Vector=p, Scale=(1, 1, 0))
    def t2(name, sc_, raw=False): return n('TexImage', props={'image': pic(name, raw)}, Vector=n('Mapping', Vector=p, Scale=(sc_,) * 3))
    big = n('RGBToBW', Color=t2('metal_c', .031, True)); c = n.lerp(b, n.scale(t2('earth_c', .20), n.ramp(big, .2, .8, .62, 1.25)), n.scale(t2('turf_c', .33), n.ramp(big, .2, .8, .8, 1.35))); h = n('RGBToBW', Color=t2('earth_h', .20, True))
    return n.done(seen(n, n('BsdfPrincipled', Base_Color=c, Roughness=.9, Normal=n('Bump', Strength=1.0, Distance=.10, Height=h)), (.10, .10, .06)))
GROUND = m_ground()
def m_simple(name, a, b_, rough=.6, sc_=8.0, trans=0.0, em=0.0):
    n = N(name); r = n('ObjectInfo', 5); f = n.math('ADD', n.math('MULTIPLY', n.noise(n.pos(), sc_, 1.0), .8), n.math('MULTIPLY', n.math('SUBTRACT', r, .5), .5)); c = n.lerp(n.ramp(f, .2, .75), a, b_)
    s = n('BsdfPrincipled', Base_Color=c, Roughness=rough)
    if trans: s = n('MixShader', i0=trans, i1=s, i2=n('BsdfTranslucent', Color=c))
    if em: s = n('AddShader', i0=s, i1=n('Emission', Color=c, Strength=em))
    return n.done(seen(n, s, tuple((x + y) / 2 for x, y in zip(a, b_))) if not trans else s)
BARK, DEAD = m_simple('bark', (.10, .065, .04), (.20, .14, .09), .8), m_simple('dead', (.075, .058, .044), (.19, .155, .12), .8)
PINK, LEAF, GRASS, STRAW = m_simple('pink', (.95, .42, .55), (1.0, .80, .82), .6, 3.0, .5, .0), m_simple('leaf', (.05, .13, .02), (.16, .28, .05), .5, 3.0, .35), m_simple('grass', (.06, .17, .02), (.20, .36, .06), .5, 2.0, .35), m_simple('straw', (.24, .19, .11), (.46, .38, .25), .8)
MARI, ROSE, WHITE = m_simple('marigold', (.95, .30, .01), (1.0, .47, .02), .55, 6.0, .35, .0), m_simple('rose', (.62, .012, .03), (.92, .06, .10), .5, 6.0, .25, .03), m_simple('white', (.80, .76, .68), (.97, .95, .90), .6, 6.0, .3, .03)

# ---- plants
def tube(paths, seg=6):
    V, F = [], []
    for pts in paths:
        b = len(V); up = Vector((.13, .31, .94))
        for i, (q, r) in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0]).normalized(); u = d.cross(up); u = u.normalized() if u.length > 1e-4 else Vector((1, 0, 0)); v = d.cross(u)
            V += [q + r * (u * math.cos(2 * pi * k / seg) + v * math.sin(2 * pi * k / seg)) for k in range(seg)]
        F += [(b + i * seg + k, b + i * seg + (k + 1) % seg, b + (i + 1) * seg + (k + 1) % seg, b + (i + 1) * seg + k) for i in range(len(pts) - 1) for k in range(seg)]
    return V, F
def tree(seed, h, dead):
    r = random.Random(seed); paths, tips = [], []
    def grow(p, d, l, rad, lev):
        pts = [(p.copy(), rad)]; n = 6 if lev < 2 else 4
        for i in range(n):
            d = (d + Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, .7))) * (.20 if dead else .13) + Vector((0, 0, .06 if lev else 0))).normalized(); p = p + d * l / n; pts.append((p.copy(), rad * (1 - .42 * (i + 1) / n)))
            if lev >= 3: tips.append((p.copy(), d))
        paths.append(pts)
        if lev < (5 if dead else 4):
            for k in range(3 if lev < 3 else 2):
                a = r.uniform(.35, .85); ax = d.cross(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)))).normalized(); nd = (Matrix.Rotation(a, 3, ax) @ d); grow(p if k < 2 else pts[-2][0], nd, l * r.uniform(.62, .82), rad * .56, lev + 1)
    grow(Vector((0, 0, -.1)), Vector((r.gauss(0, .1), r.gauss(0, .1), 1)).normalized(), h * .30, h * .028, 0); V, F = tube(paths); return V, F, tips
def petals(points, n, size, seed, up=0.0, open_=.9):
    """small five-petal flowers as folded quads"""
    r = np.random.default_rng(seed); V, F = [], []
    for q in points:
        ax = r.normal(0, 1, 3); ax[2] += up; ax /= np.linalg.norm(ax); u = np.cross(ax, (.3, .5, .81)); u /= np.linalg.norm(u); v = np.cross(ax, u); s = size * r.uniform(.7, 1.2); a0 = r.uniform(0, 6)
        for k in range(n):
            a = a0 + 2 * pi * k / n; e = math.cos(a) * u + math.sin(a) * v; w = -math.sin(a) * u + math.cos(a) * v; b = len(V); q_ = np.array(q); V += [q_, q_ + s * (.6 * e + .38 * w + .25 * ax), q_ + s * (e * open_ + .42 * ax), q_ + s * (.6 * e - .38 * w + .25 * ax)]; F.append((b, b + 1, b + 2, b + 3))
    return V, F
def group(name, parts):
    g = bpy.data.collections.new(name)
    for me in parts: g.objects.link(bpy.data.objects.new(name, me))
    return g
def inst(g, x, y, z=0, s=1.0, rot=0, tilt=(0, 0)):
    e = bpy.data.objects.new('i', None); e.instance_type = 'COLLECTION'; e.instance_collection = g; e.matrix_world = Matrix.Translation((x, y, z + hg(x, y))) @ Euler((tilt[0], tilt[1], rot)).to_matrix().to_4x4() @ Matrix.Scale(s, 4); C.objects.link(e); return e
def scatter(tips, n, r, spread): return [t[0] + Vector((r.gauss(0, spread), r.gauss(0, spread), r.gauss(0, spread))) for t in (r.choice(tips) for _ in range(n))]
rnd = random.Random(7); BLOSSOM, BARE = [], []
for k in range(3):
    V, F, tips = tree(20 + k, 5.0, False); r = random.Random(k); a, b = petals(scatter(tips, 7500, r, .13), 5, .078, k); c, d = petals(scatter(tips, 1400, r, .15), 3, .06, k + 9)
    BLOSSOM.append(group(f'bl{k}', [mesh('wood', V, F, BARK, True), mesh('pet', a, b, PINK), mesh('lf', c, d, LEAF)]))
    V, F, _ = tree(40 + k, 5.4, True); BARE.append(group(f'dd{k}', [mesh('dead', V, F, DEAD, True)]))
def blades(n, size, hgt, seed, mat, lean=.35):
    r = np.random.default_rng(seed); V, F = [], []
    for i in range(n):
        x, y = r.uniform(-size / 2, size / 2, 2); a = r.uniform(0, 2 * pi); h = hgt * r.uniform(.5, 1.25); w = .007 * r.uniform(.8, 1.4); u = np.array((math.cos(a), math.sin(a), 0)); d = np.array((-u[1], u[0], 0)) * lean * h * r.uniform(.2, 1.4); q = np.array((x, y, 0)); b = len(V)
        V += [q - u * w, q + u * w, q + u * w * .7 + d * .35 + (0, 0, h * .6), q - u * w * .7 + d * .35 + (0, 0, h * .6), q + d + (0, 0, h)]; F += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
    return mesh('blades', V, F, mat)
TURF = [group(f'tf{k}', [blades(5200, 1.25, .11, k, GRASS)]) for k in range(3)]; DRY = [group(f'dr{k}', [blades(260, 1.2, .30, 10 + k, STRAW, .8)]) for k in range(3)]
def bush(seed, mat, size=.055, n=70):
    r = random.Random(seed); st = [[(Vector((0, 0, 0)), .008), (Vector((r.gauss(0, .10), r.gauss(0, .10), .20)), .006), (Vector((r.gauss(0, .24), r.gauss(0, .24), r.uniform(.30, .52))), .003)] for _ in range(26)]; V, F = tube(st, 4); tp = [(s[-1][0], None) for s in st] + [(s[1][0], None) for s in st]
    a, b = petals(scatter(tp, 260, r, .08), 4, .085, seed); c, d = [], []
    for j in range(3): x, y = petals([s[-1][0] + Vector((0, 0, .02 + .012 * j)) for s in st] + scatter(tp[:26], n - 26, random.Random(seed), .07), 9, size * (1 - .25 * j), seed + j, 1.5, .9 - .25 * j); o = len(c); c += x; d += [tuple(i + o for i in f) for f in y]
    return group(f'bs{seed}', [mesh('st', V, F, LEAF), mesh('lf', a, b, LEAF), mesh('fl', c, d, mat)])
BUSH = [bush(1, MARI, .062), bush(2, ROSE, .058), bush(3, WHITE, .055), bush(4, MARI, .058)]
def thorn(seed):
    r = random.Random(seed); st = []
    for _ in range(30):
        q = Vector((0, 0, 0)); d = Vector((r.gauss(0, .8), r.gauss(0, .8), 1)).normalized(); p = [(q.copy(), .010)]
        for i in range(4): d = (d + Vector((r.gauss(0, .5), r.gauss(0, .5), r.gauss(-.05, .3)))).normalized(); q = q + d * .15; p.append((q.copy(), .009 - .002 * i))
        st.append(p)
    return group(f'th{seed}', [mesh('thorn', *tube(st, 4), DEAD)])
THORN = [thorn(k) for k in range(3)]

# ---- one gate per year
def me_(name, VF, mat, smooth=True): return mesh(name, VF[0], VF[1], mat, smooth)
def gate(good, seed=0):
    r = random.Random(seed); L = []; X = Vector((1, 0, 0)); hc = ornate.HC; Mt = MARBLE if good else BLACK; prof = ornate.pillar_stone(); prof = [(a[0], 2.75 * (1 if a[1] >= 2.75 else a[1] / 2.75) if False else a[1], *a[2:]) for a in prof]
    P = ornate.M()
    for s in (-1, 1): P.add(*ornate.lathe(prof[1:], 96, .10, 16), ornate.mat((s * 1.98, 0, 0)))
    L.append(me_('pil', P.out(), Mt)); m = []
    a = arch(3.45, 1.45, 9, .09); o = arch(4.20, 1.84, 9, 0); m.append(panel([(p[0], p[1]) for p in o] + a[::-1], (), .40, .022, frame((0, 0, hc), X)))
    for s in (-1, 1): m += [box(s * 1.98 - .40, s * 1.98 + .40, -.40, .40, -.25, .16, .025), box(s * 1.98 - .35, s * 1.98 + .35, -.35, .35, .16, .29, .02)]
    if not good:
        for i in range(14): q = r.uniform(.08, .24); b = box(-q, q, -q * .7, q * .7, -q * .5, q * .5, .03); b.transform(Matrix.Translation((r.choice((-1, 1)) * r.uniform(1.75, 3.0), r.uniform(-.9, .9), q * .35)) @ Euler((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6))).to_matrix().to_4x4()); m.append(b)
    ob = join('gate', m); C.objects.unlink(ob); ob.data.materials.append(Mt); L.append(ob.data); L.append(me_('orn', ornate.gate_gold(0 if good else .16, seed), GOLD if good else OLD))
    disc = ornate.lathe([(0, .02), (.265, .02), (.265, 0)], 40); 
    for f in (-1, 1): V = np.array(disc[0]); V = np.stack([V[:, 0], f * V[:, 2] + f * .235, V[:, 1] + hc + 1.65], 1); L.append(me_('disc', (V, disc[1]), BLACK, False))
    if good:
        pts = ornate.garland(seed); half = [p for i, p in enumerate(pts) if i % 5]; V, F = petals(half, 9, .062, seed, 0, 1.0); V2, F2 = petals(half, 7, .045, seed + 1, 0, 1.0); L += [mesh('gl', V, F, MARI), mesh('gl2', V2, F2, MARI2)]; V, F = petals([p for i, p in enumerate(pts) if not i % 5], 8, .060, seed + 2); L.append(mesh('gl3', V, F, WHITE))
    return group('gate', L)
MARI2 = m_simple('mari2', (1.0, .62, .04), (1.0, .80, .16), .6, 6.0, .25, .05)
G_OK, G_BAD = [gate(True, 1), gate(True, 2)], [gate(False, 3), gate(False, 4)]
# brass lamp stand with five wicks
FLM = {}
def m_flame():
    n = N('flame'); z = n('SeparateXYZ', 2, i0=n('TexCoord', 0)); return n.done(n('Emission', Color=n.lerp(n.ramp(z, .1, .8), (1.0, .74, .34), (1.0, .36, .06)), Strength=9.0), False)
FM = m_flame(); st = ornate.M(); st.add(*ornate.lathe([(0, 0), (.20, 0), (.20, .03), (.15, .06), (.05, .10), (.035, .16), (.055, .20), (.035, .24), (.028, .50), (.05, .54), (.028, .58), (.026, .92), (.05, .96), (.03, 1.0), (.06, 1.03), (.17, 1.06), (.20, 1.10), (.19, 1.105), (.15, 1.075), (0, 1.07)], 40)); ornate.beads(st, .195, 1.10, 36, .010); ornate.lotus(st, .06, .16, 10, .07, -1, .6); st.add(*ornate.lathe([(.022, 1.07), (.030, 1.14), (.015, 1.2), (.035, 1.24), (.0, 1.32)], 20))
fl = ornate.M()
for i in range(5): a = 2 * pi * i / 5 - pi / 2; fl.add(*ornate.lathe([(0, 0), (.013, .014), (.0165, .034), (.010, .062), (0, .098)], 10), ornate.mat((.165 * math.cos(a), .165 * math.sin(a), 1.10)))
LAMP = group('lamp', [me_('stand', st.out(), GOLD), me_('fl', fl.out(), FM)])
bw = ornate.M(); bw.add(*ornate.lathe([(0, 0), (.05, 0), (.10, .03), (.13, .065), (.12, .067), (.09, .04), (0, .03)], 28)); f1 = ornate.M(); f1.add(*ornate.lathe([(0, 0), (.012, .014), (.0155, .032), (.010, .058), (0, .092)], 10), ornate.mat((0, -.10, .055))); DIYA = group('diya', [me_('bowl', bw.out(), OLD), me_('fl', f1.out(), FM)])
def lampl(x, y, z, e, r_=.05): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = (1.0, .52, .18); l.shadow_soft_size = r_; o = bpy.data.objects.new('p', l); C.objects.link(o); o.location = (x, y, z); return o
n = N('num'); NUM = {}

def m_word(name, hot, deep, em):
    n = N(name); return n.done(n('AddShader', i0=n('BsdfPrincipled', Base_Color=deep, Metallic=1.0, Roughness=.28), i1=n('Emission', Color=hot, Strength=em)))
RUST2 = m_word('rust2', (1.0, .42, .16), (.70, .30, .12), .42); GOLDM = m_word('goldm', (1.0, .62, .20), (.95, .62, .22), .55); FONT = bpy.data.fonts.load('/tmp/hv/fonts/cinzel.ttf')
def label(s, size, mat, m, ext=.12):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size * ext; cu.bevel_depth = size * .012; cu.materials.append(mat); o = bpy.data.objects.new('t', cu); C.objects.link(o); o.matrix_world = m; return o
for q in PATH:
    for i in range(q['n'] + 1):
        y = i * BAY; ok = alive(q['x'], y + .01); zb = hp(PATH.index(q), y) - (.12 if 0 < y else 0); g_ = bpy.data.objects.new('g', None); g_.instance_type = 'COLLECTION'; g_.instance_collection = (G_OK if ok else G_BAD)[i % 2]; g_.location = (q['x'], y, zb); C.objects.link(g_)
        for s in (-1, 1):
            e = bpy.data.objects.new('l', None); e.instance_type = 'COLLECTION'; e.instance_collection = LAMP if ok else DIYA; e.location = (q['x'] + s * (1.42 if ok else 1.98), y - (.34 if ok else .30), (hp(PATH.index(q), y - .34) if ok else zb + .29)); C.objects.link(e); lampl(e.location.x, y - (.34 if ok else .40) - .02, e.location.z + (1.24 if ok else .16), 16 if ok else 7)
        if i < q['n']: label(str(i + 1), .30, GOLDM, Matrix.Translation((q['x'], -.27 + y, 2.75 + 1.65 + hp(PATH.index(q), y) - (.12 if 0 < y else 0))) @ Matrix.Rotation(pi / 2, 4, 'X'), .02)

# ---- land, planting
gx = np.concatenate([np.arange(-700, -30, 20), np.concatenate([np.arange(-30, -14, 1.0), np.arange(-14, 14, .45), np.arange(14, 30, 1.0)]), np.arange(30, 700, 20)]); gy = np.concatenate([np.arange(-60, -9, 6), np.arange(-9, 445, .45), np.arange(445, 700, 8)]); nx = len(gx)
gm = mesh('ground', [(x, y, hg(x, y)) for y in gy for x in gx], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(gy) - 1) for i in range(nx - 1)], GROUND, True); obj('ground', gm)
at = gm.attributes.new('alive', 'FLOAT', 'POINT'); at.data.foreach_set('value', [np.mean([alive(x, y + e + .9 * mn.noise((x * .9, y * .9, 2))) for e in (-.5, -.2, .2, .5)]) for y in gy for x in gx])
def rock(seed):
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: p = v.co.copy(); v.co = p * (1 + .42 * mn.noise(p * .9 + Vector((seed * 7, 0, 0))) + .20 * mn.noise(p * 2.4 + Vector((0, seed * 5, 0))) + .06 * mn.noise(p * 7)); v.co.z *= .72
    me = bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.materials.append(ROCKM); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return group(f'rk{seed}', [me])
ROCK = [rock(k) for k in range(4)]
for q in PATH:
    for _ in range(3000):
        y = rnd.uniform(1, q['n'] * BAY + 6); x = q['x'] + rnd.choice((-1, 1)) * rnd.uniform(1.95, 12); s_ = rnd.random() ** 3 * 1.25 + .10
        if alive(x, y) or alive(x, y - s_) or alive(x, y + s_) or abs(x - q['x']) < 1.75 + s_ or (x > SEP / 2) != (q['x'] > 0): continue
        inst(rnd.choice(ROCK), x, y, s_ * .12, s_, rnd.uniform(0, 6), (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4)))
for q in PATH:
    L = q['n'] * BAY
    for y in np.arange(-6, L + 8, 1.2):
        for x in np.arange(-13.8, 13.9, 1.2):
            if abs(x) < 1.5 or False: continue
            X = q['x'] + x; e = rnd.uniform(-.5, .5)
            if alive(X, y + e): inst(rnd.choice(TURF), X, y, 0, 1, rnd.choice((0, 1, 2, 3)) * pi / 2)
            elif rnd.random() < .30: inst(rnd.choice(DRY), X, y, 0, 1, rnd.uniform(0, 6))
    for y in np.arange(-5, L + 7, .46):
        for s in (-1, 1):
            if min(abs(y - BAY * round(y / BAY)), 9) < .42: continue
            for x0 in (1.72, 2.25):
                x = q['x'] + s * (x0 + rnd.uniform(-.1, .1))
                if alive(x, y): inst(BUSH[int(y / BAY + 40) % 4 if x0 < 2 else (int(y / BAY + 41) % 4)], x, y, 0, rnd.uniform(.75, 1.1), rnd.uniform(0, 6))
                elif rnd.random() < .16: inst(rnd.choice(THORN), x + s * .3, y, 0, rnd.uniform(.7, 1.3), rnd.uniform(0, 6))
    for i in range(0, q['n']):
        for s in (-1, 1):
            for x0, k in ((4.3, 1.0), (7.6, 1.1), (11.2, 1.2), (15.5, 1.3), (20, 1.4), (25.5, 1.5), (32, 1.6), (40, 1.7), (50, 1.8)):
                if rnd.random() < (x0 - 14) / 120: continue
                
               
                y = (i + .5) * BAY + rnd.uniform(-.7, .7) + (1.6 if x0 > 5 else 0) + (rnd.uniform(-1.5, 1.5) if x0 > 12 else 0); x = q['x'] + s * (x0 + rnd.uniform(-.4, .5) * max(1, x0 / 6))
                ed = min(abs(y - a_ * BAY) for _, a_, b_, _o in ST); 
                if ed < .9 or False: continue
                g = rnd.choice(BLOSSOM) if alive(x, y) else rnd.choice(BARE); inst(g, x, y, 0, k * rnd.uniform(.85, 1.12) * (.86 if alive(x, y) else 1), rnd.uniform(0, 6), (0, 0) if alive(x, y) else (rnd.gauss(0, .07), rnd.gauss(0, .07)))

for nm, a, b, ok in ST:
    pass
# ---- the carpet, one long runner; in the storm it is wet, muddy and torn
def carpet(k):
    q = PATH[0]; n = N(f'carpet{k}'); uv = n('UVMap', props={'uv_map': 'u'}); v = n('SeparateXYZ', 1, i0=uv)
    a = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}.png')}, Vector=uv); pl = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}plain.png')}, Vector=uv); c = n.lerp(n.math('GREATER_THAN', v, 1.0), a, pl)
    d_ = n('RGBToBW', Color=n('TexImage', props={'image': pic('metal_c', True)}, Vector=n('Mapping', Vector=n('NewGeometry', 0), Scale=(.7,) * 3))); c = n.scale(c, n.ramp(d_, .15, .8, .72, 1.12))
    m = n.done(seen(n, n('BsdfPrincipled', Base_Color=c, Roughness=.95, Sheen_Weight=.25), (.22, .06, .05) if k else (.05, .07, .16)))
    w = 1.30; k_ = 16.2 * 2 * w / 3.5
    for u0, u1 in BLOOM:
        ys = np.arange(u0, u1 + .01, 1.2); me = mesh('carpet', [(sx * w, y, hp(0, y) + .015) for y in ys for sx in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], m); l = me.uv_layers.new(name='u')
        for f in me.polygons:
            for li, (dx, dy) in zip(f.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): l.data[li].uv = (dx, 1.001 + (ys[f.index + dy] - u0) / k_)
        obj('carpet', me)
carpet(1)
PAVE = m_tex('pave', 'flag', .27, (.50, .45, .41), .24, .11, (.13, .12, .105), vec='world')
for _, a, b, ok in ST:
    if ok: continue
    ys = np.linspace(a * BAY - (40 if a == 0 else .2), b * BAY + .2, int((b - a) * 6)); V = [(sx, y, hp(0, y) + dz) for y in ys for sx, dz in ((-1.75, -1.0), (-1.62, .01), (1.62, .01), (1.75, -1.0))]; obj('pave', mesh('pave', V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(len(ys) - 1) for j in range(3)], PAVE))
# ---- sky, sun, and the clouds that decide where the sun reaches the ground
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N.__new__(N); n.t = w.node_tree
d = n('TexCoord', 0); z = n('SeparateXYZ', 2, i0=d); zz = n.math('MAXIMUM', z, .06); s_ = n('SeparateXYZ', 0, i0=d).node; pl = n('CombineXYZ', 0, i0=n.math('DIVIDE', s_.outputs[0], zz), i1=n.math('DIVIDE', s_.outputs[1], zz), i2=weight(n, 'wind'))
cl = n('TexNoise', 0, Vector=pl, Scale=.55, Detail=10.0, Roughness=.58, Distortion=.35); c2 = n('TexNoise', 0, Vector=pl, Scale=1.5, Detail=8.0, Roughness=.6)
dark = n.lerp(n.ramp(n.math('ADD', n.math('MULTIPLY', cl, .75), n.math('MULTIPLY', c2, .25)), .36, .64), (.040, .040, .047), (.27, .245, .235)); dark = n.lerp(n.ramp(z, .0, .22), (.30, .215, .155), dark)
blue = n.lerp(n.ramp(z, 0.0, .7), (.95, .70, .42), (.17, .27, .46)); blue = n.lerp(n.ramp(cl, .50, .68), blue, (1.25, .86, .52)); cam_c = n.lerp(weight(n, 'sunny'), dark, blue); cam_c = n.lerp(n.ramp(z, -.02, .40), (.62, .34, .17), (.075, .085, .125)); cam_c = n.lerp(n.math('MULTIPLY', n.ramp(cl, .42, .68), n.ramp(z, .07, .24)), cam_c, n.scale(cam_c, 1.7)); amb = n.lerp(n.ramp(z, -.1, .8), (.17, .12, .085), (.17, .20, .26))
o = n.t.nodes.new('ShaderNodeOutputWorld'); n.t.links.new(n('Background', Color=n.lerp(n.math('MAXIMUM', n('LightPath', 0), n('LightPath', 3)), amb, cam_c), Strength=1.0), o.inputs[0])
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 12.0; l.angle = math.radians(3.0); l.color = (1.0, .68, .38); so = bpy.data.objects.new('sun', l); so.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); C.objects.link(so)
Zc = 45.0; off = -SUN * (Zc / -SUN.z); big = 700
def slab(x0, x1, y0, y1): return [(x + off.x, y + off.y, Zc) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
V, F = [], []
for r_ in [(-big, big, -big, 0)] + [(-big, big, a * BAY, b * BAY) for _, a, b, ok in ST if not ok] + [(-big, big, 432, big)]: F.append(tuple(range(len(V), len(V) + 4))); V += slab(*r_)
n = N('cloud'); co = obj('cloud', mesh('cloud', V, F, n.done(n('BsdfDiffuse', Color=(0, 0, 0)), False)))
for k in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter'): setattr(co, f'visible_{k}', False)

# ---- bend the straight road into a river-like curve
def cx(y): y = max(y, 0); return 15 * math.sin(y / 34) * sstep(0, 70, y) * (1 + y / 900)
def ang(y): return -math.atan((cx(y + .5) - cx(y - .5)))
for o in C.objects:
    if o.type == 'MESH' and o.name.split('.')[0] in ('ground', 'carpet', 'pave'):
        n_ = len(o.data.vertices); co_ = np.empty(n_ * 3, 'f'); o.data.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); co_[:, 0] += [cx(y) for y in co_[:, 1]]; o.data.vertices.foreach_set('co', co_.ravel())
    elif o.type in ('EMPTY', 'LIGHT', 'FONT') and o.name != 'sun':
        p = o.matrix_world.translation.copy() if o.matrix_world.translation.length else o.location.copy(); y0 = p.y; bay = round(y0 / BAY) * BAY; q = Vector((cx(bay), bay, 0)) + Matrix.Rotation(ang(bay), 3, 'Z') @ Vector((p.x, y0 - bay, 0)) if abs(p.x) < 3.4 else Vector((p.x + cx(y0), y0, 0)); q.z = p.z
        m_ = o.matrix_world.to_3x3() if o.matrix_world.translation.length else o.rotation_euler.to_matrix(); o.matrix_world = Matrix.Translation(q) @ (Matrix.Rotation(ang(bay), 3, 'Z') @ m_).to_4x4()
BIG = []
SIDE = dict(SHANI=(0, .55), BUDH=(0, .5), KETU=(-24, .5), SHUKRA=(0, .5), SURYA=(-34, .5), CHANDRA=(26, .5), MANGAL=(-36, .5), RAHU=(44, .5), GURU=(0, .5))   # names step aside so none hides another
for nm, a, b, ok in ST:
    y = (a + (b - a) * SIDE[nm][1]) * BAY; sz = 3.0 * (1 + y / 170)
    BIG.append(label(f'{nm} {b - a}', sz, GOLDM if ok else RUST2, Matrix.Translation((cx(y) + SIDE[nm][0], y, hp(0, y) + 7.0 + sz * .5)) @ Matrix.Rotation(pi / 2 - .35, 4, 'X')))
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); C.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.clip_start = .05; cd.clip_end = 2000
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True
c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.sample_clamp_indirect = 4; c.pixel_filter_type = 'BLACKMAN_HARRIS'
w.cycles.sampling_method = 'NONE'; c.use_light_tree = True
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
print('built', round(time.process_time()), flush=True)

def mono(keys, t):
    T = [k[0] for k in keys]; Y = [k[1] for k in keys]; t = min(max(t, T[0]), T[-1]); m = len(T); d = [(Y[i + 1] - Y[i]) / (T[i + 1] - T[i]) for i in range(m - 1)]
    g = [0] + [0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i]) for i in range(1, m - 1)] + [0]
    i = max(j for j in range(m - 1) if T[j] <= t); h = T[i + 1] - T[i]; u = (t - T[i]) / h
    return (2 * u**3 - 3 * u * u + 1) * Y[i] + (u**3 - 2 * u * u + u) * h * g[i] + (-2 * u**3 + 3 * u * u) * Y[i + 1] + (u**3 - u * u) * h * g[i + 1]
END = 5.4
def film(t):
    k = sstep(-.6, 6.0, t); y = -17 + 24 * k; z = 4.0 + 27 * k ** 1.2; e = Vector((1.5 * (1 - k) - 5 * k, y, z)); ty = 17 + 78 * k; return e, Vector((3 * k, ty, 7.0 - 3.5 * k))
for o in BIG: o.hide_render = True   # floating names looked like a game
HERO = [label('120 SAAL', 1.0, GOLDM, Matrix())]
POS = 'pos' in sys.argv
if POS:
    sc.view_layers[0].use_pass_position = True; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; c.pixel_filter_type = 'BOX'; c.filter_width = .01
if ':' in WHAT: a_, b_, st_ = map(int, WHAT.split(':')); FPS = float(sys.argv[6]); jobs = [(i, i / FPS) for i in range(a_, b_, st_)]
else: jobs = [(None, float(x)) for x in WHAT.split(',')]
for key, v in (('sunny', .75), ('fog', .0060), ('wind', 2.0)):
    for s_ in WT[key]: s_.default_value = v
HERO[0].hide_render = True; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, .74, .88; bpy.data.objects['ground'].hide_render = False
for i, t in jobs:
    fn = f'{OUT}/{i:05d}.exr' if i is not None else f'{OUT}/s{t:05.2f}.exr'
    if i is not None and os.path.exists(fn): continue
    t0 = time.time(); p, q = film(t); cd.angle = math.radians(66); cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    M = cam.matrix_world; HERO[0].matrix_world = M @ Matrix.Translation((0, 9.6, -24)) @ Matrix.Rotation(-.0, 4, 'X') @ Matrix.Scale(2.6, 4)
    r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); np.save(fn[:-4] + '_cam.npy', np.array(M)); print('done', i if i is not None else t, round(time.time() - t0, 1), flush=True)
