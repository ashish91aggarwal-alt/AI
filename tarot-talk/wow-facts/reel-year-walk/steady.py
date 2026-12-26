"""Two walks through the years. One arch = one year. Hard years are a steep climb pushing a stone, good years a level garden. usage: walk.py W H SPP outdir name,name.. | FPS a:b"""
import bpy, sys, math, os, time, random, numpy as np
sys.path.insert(0, '/tmp/yr'); import ornate; from hworld import arch, panel, frame, join, box, column, lathe, dome
from mathutils import Matrix, Vector, Euler
pi = math.pi; W, H, SPP, OUT, WHAT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context.collection
BAY = 3.6; SEP = 17.0
PATH = [dict(x=0.0, n=19, a=19 * 41 / 120 * 0 + 6.80833, b=9.975), dict(x=SEP, n=20, a=12.83333, b=16.0)]   # the exchanged stretch, in years, from the dasha table
SUN = Vector((-.80, -.42, -.50)).normalized(); SUN0 = Vector((-.70, -.72, -.36)).normalized()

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
            surf = s('MixShader', i0=f, i1=surf, i2=s('Emission', Color=s.lerp(weight(s, 'sunny'), (.030, .026, .026), (.34, .25, .16)), Strength=1.0))
        o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(surf, o.inputs[0]); return s.m
WT = {}
def weight(n, key): v = n.t.nodes.new('ShaderNodeValue'); WT.setdefault(key, []).append(v.outputs[0]); return v.outputs[0]
def alive(x, y):
    q = PATH[int(x > SEP / 2)]; k = q['a'] * BAY < y < q['b'] * BAY; return k if x <= SEP / 2 else not k
RISE = 2.0   # metres of climb in one hard year
def hp(k, y):
    q = PATH[k]; a, b, L = q['a'] * BAY, q['b'] * BAY, q['n'] * BAY; y = min(max(y, 0), L); inside = min(max(y - a, 0), b - a); return (y - inside if k == 0 else inside) * RISE / BAY
def sstep(a, b, x): x = min(max((x - a) / (b - a), 0), 1); return x * x * (3 - 2 * x)
from mathutils import noise as mn
def hg(x, y):
    m = sstep(SEP / 2 - 1.6, SEP / 2 + 1.6, x); z = hp(0, y) * (1 - m) + hp(1, y) * m; dx = min(abs(x), abs(x - SEP)); k = int(x > SEP / 2); hard = 0 if alive(x, y) else 1
    amp = sstep(1.7, 5.5, dx) * (1.5 if hard else .25) * (sstep(-1, 5, y)); return z + amp * mn.noise((x * .33, y * .33, 1.7)) + (.35 * sstep(1.9, 3.2, dx) * abs(mn.noise((x * 1.3, y * 1.3, 4))) if hard and y > -1 else 0) - .03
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
def ruffled(O, E, W, A, S, rise, droop, g):
    '''many petals at once: narrow foot, wide wavy lip that curls back; O foot, E outward, W sideways, A up'''
    m = len(O); L_ = np.array((.05, .50, .86, 1.0)); B_ = np.array((.08, .30, .37, .20)); P = []
    for l_, b_ in zip(L_, B_):
        for s_ in (-1, 0, 1):
            wav = g.normal(0, .07, m) * l_; h_ = rise * l_ - droop * l_ * l_ + wav + .10 * abs(s_) * l_; P.append(O + (S * l_ * (1 - .07 * (s_ == 0) * (l_ == 1)))[:, None] * E + (S * b_ * s_)[:, None] * W + (S * h_)[:, None] * A)
    P = np.stack(P, 1).reshape(-1, 3); q = np.array([(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(3) for j in (0, 1)]); return P, (q[None] + 12 * np.arange(m)[:, None, None]).reshape(-1, 4)
def heads(C_, A, size, layers, seed):
    g = np.random.default_rng(seed); C_, A = np.array(C_, float), np.array(A, float); A = A / np.linalg.norm(A, axis=1)[:, None]; U = np.cross(A, (.31, .52, .79)); U /= np.linalg.norm(U, axis=1)[:, None]; W = np.cross(A, U); size = np.broadcast_to(size, len(C_)) * g.uniform(.86, 1.12, len(C_)); Vs, Fs, o = [], [], 0
    for j, (n_, k_, h_, rise, droop) in enumerate(layers):
        t = (2 * pi * np.arange(n_) / n_ + j * .4)[None] + g.uniform(-.13, .13, (len(C_), n_)) + g.uniform(0, 6, (len(C_), 1)); E = np.cos(t)[..., None] * U[:, None] + np.sin(t)[..., None] * W[:, None]; X = -np.sin(t)[..., None] * U[:, None] + np.cos(t)[..., None] * W[:, None]; AA = np.broadcast_to(A[:, None], E.shape); S = (size[:, None] * k_ * g.uniform(.85, 1.1, t.shape)); O = np.broadcast_to((C_ + A * (size * h_)[:, None])[:, None], E.shape)
        P, F_ = ruffled(O.reshape(-1, 3), E.reshape(-1, 3), X.reshape(-1, 3), AA.reshape(-1, 3), S.ravel(), rise, droop, g); Vs.append(P); Fs.append(F_ + o); o += len(P)
    return np.concatenate(Vs), np.concatenate(Fs)
MARIG = [(13, 1.0, .0, .30, .32), (13, .90, .14, .55, .42), (12, .74, .28, .85, .50), (9, .54, .40, 1.2, .55), (6, .34, .50, 1.7, .5)]
petals_ = petals
def petals(points, n, size, seed, up=0.0, open_=.9):
    if n < 7: return petals_(points, n, size, seed, up, open_)
    g = np.random.default_rng(seed); A = g.normal(0, 1, (len(points), 3)); A[:, 2] += up; V, F = heads(points, A, size, MARIG if n == 9 and open_ > .85 else MARIG[2:], seed); return V.tolist(), F.tolist()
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
MARI2 = m_simple('mari2', (1.0, .52, .03), (1.0, .70, .08), .55, 6.0, .35, .0)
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
GOLDM = m_word('goldm', (1.0, .62, .20), (.95, .62, .22), .55); FONT = bpy.data.fonts.load('/tmp/hv/fonts/cinzel.ttf')
def label(s, size, mat, m, ext=.12):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size * ext; cu.bevel_depth = size * .012; cu.materials.append(mat); o = bpy.data.objects.new('t', cu); C.objects.link(o); o.matrix_world = m; return o
for q in PATH:
    for i in range(q['n'] + 1):
        y = i * BAY; ok = alive(q['x'], y + .01); zb = hp(PATH.index(q), y) - (.12 if 0 < y else 0); g_ = bpy.data.objects.new('g', None); g_.instance_type = 'COLLECTION'; g_.instance_collection = (G_OK if ok else G_BAD)[i % 2]; g_.location = (q['x'], y, zb); C.objects.link(g_)
        for s in (-1, 1):
            e = bpy.data.objects.new('l', None); e.instance_type = 'COLLECTION'; e.instance_collection = LAMP if ok else DIYA; e.location = (q['x'] + s * (1.42 if ok else 1.98), y - (.34 if ok else .30), (hp(PATH.index(q), y - .34) if ok else zb + .29)); C.objects.link(e); lampl(e.location.x, y - (.34 if ok else .40) - .02, e.location.z + (1.24 if ok else .16), 16 if ok else 7)
        if i < q['n']: label(str(i + 1), .30, GOLDM, Matrix.Translation((q['x'], -.27 + y, 2.75 + 1.65 + hp(PATH.index(q), y) - (.12 if 0 < y else 0))) @ Matrix.Rotation(pi / 2, 4, 'X'), .02)

# ---- land, planting
gx = np.concatenate([np.arange(-90, -18, 6), np.arange(-18, SEP + 18, .3), np.arange(SEP + 18, 112, 6)]); gy = np.concatenate([np.arange(-60, -9, 6), np.arange(-9, 82, .3), np.arange(82, 170, 6)]); nx = len(gx)
gm = mesh('ground', [(x, y, hg(x, y)) for y in gy for x in gx], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(gy) - 1) for i in range(nx - 1)], GROUND, True); obj('ground', gm)
at = gm.attributes.new('alive', 'FLOAT', 'POINT'); at.data.foreach_set('value', [np.mean([alive(x, y + e + .9 * mn.noise((x * .9, y * .9, 2))) for e in (-.5, -.2, .2, .5)]) for y in gy for x in gx])
def rock(seed):
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: p = v.co.copy(); v.co = p * (1 + .42 * mn.noise(p * .9 + Vector((seed * 7, 0, 0))) + .20 * mn.noise(p * 2.4 + Vector((0, seed * 5, 0))) + .06 * mn.noise(p * 7)); v.co.z *= .72
    me = bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.materials.append(ROCKM); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return group(f'rk{seed}', [me])
ROCK = [rock(k) for k in range(4)]
for q in PATH:
    for _ in range(620):
        y = rnd.uniform(1, q['n'] * BAY + 6); x = q['x'] + rnd.choice((-1, 1)) * rnd.uniform(1.95, 12); s_ = rnd.random() ** 3 * 1.25 + .10
        if alive(x, y) or alive(x, y - s_) or alive(x, y + s_) or abs(x - q['x']) < 1.75 + s_ or (x > SEP / 2) != (q['x'] > 0): continue
        inst(rnd.choice(ROCK), x, y, s_ * .12, s_, rnd.uniform(0, 6), (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4)))
for q in PATH:
    L = q['n'] * BAY
    for y in np.arange(-6, L + 8, 1.2):
        for x in np.arange(-13.8, 13.9, 1.2):
            if abs(x) < 1.5 or (x > SEP / 2 - .5 if q['x'] == 0 else x < -SEP / 2 + .5): continue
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
    for i in range(-2, q['n'] + 3):
        for s in (-1, 1):
            for x0, k in ((4.3, 1.0), (7.6, 1.1), (11.2, 1.2)):
                if x0 > 5 and s == (1 if q['x'] == 0 else -1): continue
               
                y = (i + .5) * BAY + rnd.uniform(-.7, .7) + (1.6 if x0 > 5 else 0); x = q['x'] + s * (x0 + rnd.uniform(-.4, .5))
                ed = min(abs(y - q['a'] * BAY), abs(y - q['b'] * BAY)); 
                if ed < .9 or (q['x'] == 0 and s < 0 and 8 < y < 17): continue
                g = rnd.choice(BLOSSOM) if alive(x, y) else rnd.choice(BARE); inst(g, x, y, 0, k * rnd.uniform(.85, 1.12) * (.86 if alive(x, y) else 1), rnd.uniform(0, 6), (0, 0) if alive(x, y) else (rnd.gauss(0, .07), rnd.gauss(0, .07)))

STEEL = m_word('steelm', (.50, .74, 1.0), (.55, .70, .95), .55); LONG = []
RUST = m_word('rust', (.85, .40, .15), (.45, .20, .09), .34)
for tx, k, yb, dx, dz, sz in (('KAB TAK?', 0, 1.5, 0, 3.05, .50), ('THAK GAYE', 0, 3.52, 0, 3.15, .46), ('AUR KITNA?', 0, 4.78, 0, 4.02, .40), ('KAB TAK?', 1, 13.5, 0, 3.05, .50), ('AUR KITNA?', 1, 15.5, 0, 3.05, .46)):
    y = yb * BAY; label(tx, sz * 1.1, RUST, Matrix.Translation((PATH[k]['x'] + dx, y, hp(k, y) + dz)) @ Matrix.Rotation(math.radians(97), 4, 'X') @ Matrix.Rotation(.05 * (-1) ** int(yb), 4, 'Y'), .05) if tx != 'THAK GAYE' else label(tx, sz * 1.1, RUST, Matrix.Translation((PATH[k]['x'], y, hp(k, y) + dz)) @ Matrix.Rotation(-pi / 2 + .1, 4, 'Z') @ Matrix.Rotation(math.radians(97), 4, 'X'), .05)
for q, a, mat, y in ((PATH[0], 'SUKH', GOLDM, PATH[0]['b'] * BAY + 7.4), (PATH[1], 'MUSHKIL', STEEL, (PATH[1]['a'] + PATH[1]['b']) / 2 * BAY + 2.2)):
    tl = Matrix.Rotation(math.radians(35), 4, 'X'); g_ = hp(PATH.index(q), y); z = 6.5 + g_; cx = q['x'] + (2.5 if q['x'] == 0 else -.6)
    for dy, tx, sz in ((0, a, 3.9), (-4.3, '3 SAAL 2 MAHINE', 1.85)): LONG.append(label(tx, sz, mat, Matrix.Translation((cx, y + dy - 6.5 * (y + dy + 34) / (58 - g_), z)) @ tl))
for q, a, b, x_ in ((PATH[0], 'SHANI', '19 SAAL', 1.2), (PATH[1], 'SHUKRA', '20 SAAL', -.3)):   # headings over each road, for the view from above
    for tx, sz, y in ((a, 4.6, 80), (b, 3.0, 73.2)): m_ = .8 if a == 'SHANI' else 1; LONG.append(label(tx, sz * m_, GOLDM, Matrix.Translation((SEP / 2 + (q['x'] + x_ - SEP / 2) * m_, -2 + (y - 20) * m_, 64 - 38 * m_)) @ Matrix.Rotation(math.radians(35), 4, 'X')))
# ---- the carpet, one long runner; in the storm it is wet, muddy and torn
def carpet(k):
    q = PATH[k]; n = N(f'carpet{k}'); uv = n('UVMap', props={'uv_map': 'u'}); v = n('SeparateXYZ', 1, i0=uv)
    a = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}.png')}, Vector=uv); pl = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}plain.png')}, Vector=uv); c = n.lerp(n.math('GREATER_THAN', v, 1.0), a, pl)
    d_ = n('RGBToBW', Color=n('TexImage', props={'image': pic('metal_c', True)}, Vector=n('Mapping', Vector=n('NewGeometry', 0), Scale=(.7,) * 3))); c = n.scale(c, n.ramp(d_, .15, .8, .72, 1.12))
    m = n.done(seen(n, n('BsdfPrincipled', Base_Color=c, Roughness=.95, Sheen_Weight=.25), (.22, .06, .05) if k else (.05, .07, .16)))
    w = 1.30; y0 = -5.6; a_, b_, L = q['a'] * BAY, q['b'] * BAY, q['n'] * BAY; k_ = 16.2 * 2 * w / 3.5
    for u0, u1 in (((y0, .25), (a_ + .25, b_ - .3)) if k == 0 else ((y0, a_ - .2), (b_ + .3, L + 1))):
        z0, z1 = hp(k, u0) + .015, hp(k, u1) + .015; me = mesh('carpet', [(q['x'] - w, u0, z0), (q['x'] + w, u0, z0), (q['x'] + w, u1, z1), (q['x'] - w, u1, z1)], [(0, 1, 2, 3)], m); l = me.uv_layers.new(name='u')
        for i, t in enumerate(((0, u0), (1, u0), (1, u1), (0, u1))): l.data[i].uv = (t[0], (t[1] - y0) / k_)
        obj('carpet', me)
carpet(0); carpet(1)

PAVE = m_tex('pave', 'flag', .27, (.50, .45, .41), .24, .11, (.13, .12, .105), vec='world')
for k, u0, u1 in ((0, 0, PATH[0]['a'] * BAY + .3), (0, PATH[0]['b'] * BAY - .3, 19 * BAY), (1, PATH[1]['a'] * BAY - .2, PATH[1]['b'] * BAY + .3)):
    X = PATH[k]['x']; ys = np.linspace(u0, u1, 60); V = [(X + s, y, hp(k, y) + dz) for y in ys for s, dz in ((-1.75, -1.0), (-1.62, .01), (1.62, .01), (1.75, -1.0))]; obj('pave', mesh('pave', V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(59) for j in range(3)], PAVE))
BR = .98
bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=7, radius=BR)
for v in bm.verts: p = v.co.normalized(); v.co = p * BR * (1 + .035 * mn.noise(p * 2.1) + .016 * mn.noise(p * 6) - .05 * max(0, mn.noise(p * 1.7 + Vector((5, 1, 2))) - .28))
me = bpy.data.meshes.new('stone'); bm.to_mesh(me); bm.free(); me.materials.append(BALLM); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); BALL = obj('stoneball', me)
rr2 = np.random.default_rng(5); FB = []   # the same load when life is easy: a ball of marigolds
V, F = [], []; V2, F2 = [], []
i = np.arange(520); zq = 1 - 2 * (i + .5) / 520; a = i * 2.39996; q_ = np.stack((np.sqrt(1 - zq * zq) * np.cos(a), np.sqrt(1 - zq * zq) * np.sin(a), zq), 1); pick = rr2.random(520) < .72; q2 = q_ + rr2.normal(0, .10, q_.shape)
(V, F), (V2, F2) = [tuple(x.tolist() for x in heads(q_[m_] * .90, q2[m_], .125, MARIG, sd_)) for m_, sd_ in ((pick, 1), (~pick, 2))]
FLOW = [obj('fb1', mesh('fb1', V, F, MARI)), obj('fb2', mesh('fb2', V2, F2, MARI2))]
core = bpy.data.meshes.new('core'); bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=.93); bm.to_mesh(core); bm.free(); core.materials.append(LEAF); FLOW.append(obj('core', core)); bd = ornate.M()   # iron bands and rivets: the weight
for ax in (0, 1):
    for off in ((-.34, .34) if ax == 0 else (0,)):
        R_ = math.sqrt((BR * 1.012) ** 2 - off * off); pr = [(R_ - .03, -.075), (R_ + .018, -.070), (R_ + .024, -.058), (R_ + .024, .058), (R_ + .018, .070), (R_ - .03, .075)]; V, F = ornate.lathe([(a, b + off) for a, b in pr], 96); V = np.array(V); V = V if ax == 0 else V[:, [2, 0, 1]]; bd.add(V, F); bv, bf = ornate.ball(10, 6)
        for i in range(22): a = 2 * pi * i / 22; p_ = np.array((math.cos(a) * (R_ + .026), math.sin(a) * (R_ + .026), off)); bd.add(bv, bf, ornate.mat(p_ if ax == 0 else p_[[2, 0, 1]], .027))
BAND = obj('band', me_('band', bd.out(), IRON))
def ball(k, y, g=0.0):
    """g: 0 = stone, 1 = marigolds; the flowers open out through the stone"""
    z = max(hp(k, y + e_ * BR) + BR * math.sqrt(1 - e_ * e_) for e_ in np.linspace(-.9, .9, 73)) - .012; M = Matrix.Translation((PATH[k]['x'], y, z)) @ Matrix.Rotation(-(y / BR), 4, 'X') @ Matrix.Rotation(.6, 4, 'Z')
    BALL.matrix_world = M; BAND.matrix_world = M @ Matrix.Scale(1 - .06 * g, 4); BALL.hide_render = BAND.hide_render = g > .97
    for o in FLOW: o.matrix_world = M @ Matrix.Scale(.90 + .12 * g, 4); o.hide_render = g < .02
GW = [label('3 SAAL 2 MAHINE', .56, GOLDM, Matrix()), label('SUKH', .95, GOLDM, Matrix())]

# ---- sky, sun, and the clouds that decide where the sun reaches the ground
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N.__new__(N); n.t = w.node_tree
d = n('TexCoord', 0); z = n('SeparateXYZ', 2, i0=d); zz = n.math('MAXIMUM', z, .06); s_ = n('SeparateXYZ', 0, i0=d).node; pl = n('CombineXYZ', 0, i0=n.math('DIVIDE', s_.outputs[0], zz), i1=n.math('DIVIDE', s_.outputs[1], zz), i2=weight(n, 'wind'))
cl = n('TexNoise', 0, Vector=pl, Scale=.55, Detail=10.0, Roughness=.58, Distortion=.35); c2 = n('TexNoise', 0, Vector=pl, Scale=1.5, Detail=8.0, Roughness=.6)
dark = n.lerp(n.ramp(n.math('ADD', n.math('MULTIPLY', cl, .75), n.math('MULTIPLY', c2, .25)), .36, .64), (.040, .040, .047), (.27, .245, .235)); dark = n.lerp(n.ramp(z, .0, .22), (.30, .215, .155), dark)
DAYW = weight(n, 'day'); sd = n('CombineXYZ', 0, i0=weight(n, 'sx'), i1=weight(n, 'sy'), i2=weight(n, 'sz')); gl = n('VectorMath', 1, props={'operation': 'DOT_PRODUCT'}, i0=n('VectorMath', props={'operation': 'NORMALIZE'}, i0=d), i1=sd); near = n.ramp(gl, .80, 1.0); hot = n.ramp(gl, .985, .9995)
eve = n.lerp(n.ramp(z, .02, .65), (.105, .066, .046), (.018, .027, .042)); eve = n.lerp(n.ramp(cl, .42, .66), n.scale(eve, .55), eve); eve = n.lerp(near, eve, (.34, .155, .055)); eve = n.lerp(hot, eve, (3.0, 1.6, .6))
morn = n.lerp(n.ramp(z, .0, .60), (.90, .66, .44), (.16, .31, .52)); morn = n.lerp(n.ramp(cl, .44, .68), morn, (.95, .80, .66)); morn = n.lerp(near, morn, (1.7, 1.22, .74)); morn = n.lerp(hot, morn, (9.0, 6.6, 4.0))
cam_c = n.lerp(DAYW, eve, morn); amb = n.lerp(DAYW, n.lerp(n.ramp(z, -.1, .8), (.070, .044, .028), (.060, .064, .080)), n.lerp(n.ramp(z, -.1, .8), (.25, .185, .125), (.22, .28, .37)))
o = n.t.nodes.new('ShaderNodeOutputWorld'); n.t.links.new(n('Background', Color=n.lerp(n.math('MAXIMUM', n('LightPath', 0), n('LightPath', 3)), amb, cam_c), Strength=1.0), o.inputs[0])
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 12.5; l.angle = math.radians(.9); l.color = (1.0, .76, .48); so = bpy.data.objects.new('sun', l); so.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); C.objects.link(so)
Zc = 45.0; off = -SUN * (Zc / -SUN.z); a0, b0, a1, b1 = [q[k] * BAY for q in PATH for k in 'ab']; big = 260; mid = SEP / 2
def slab(x0, x1, y0, y1): return [(x + off.x, y + off.y, Zc) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
V, F = [], []
for r_ in ((-big, mid, -big, a0), (-big, mid, b0, big), (-big, -16, a0, b0), (mid, big, a1, b1)): F.append(tuple(range(len(V), len(V) + 4))); V += slab(*r_)
n = N('cloud'); co = obj('cloud', mesh('cloud', V, F, n.done(n('BsdfDiffuse', Color=(0, 0, 0)), False)))
for k in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter'): setattr(co, f'visible_{k}', False)

co.hide_render = True
# ---- rain and drifting petals, only where they belong; positions repeat smoothly with time
n = N('rain'); RAIN = n.done(n('MixShader', i0=.42, i1=n('BsdfTransparent'), i2=n('Emission', Color=(.55, .45, .34), Strength=.55)), False)
rr = np.random.default_rng(3); RP = rr.uniform((-7, -1, 0), (7, 17, 7), (5200, 3)); PP = rr.uniform((-5, 0, 0), (5, 14, 5), (420, 3)); live = []
def weather(t, cam, on=True):
    for o in live: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    live.clear()
    if not on: return
    V, F = [], []; fall = Vector((.10, .04, -1)).normalized()
    LV, LF = [], []
    for i, (x, y, h) in enumerate(RP[:2600]):
        X = cam.x + (x - 1.9 * t - cam.x + 7) % 14 - 7; Y = cam.y - 1 + (y - 3.4 * t - cam.y) % 18; Z = hg(X, Y) + .05 + h * h / 7 * .75 + .15 * math.sin(3 * t + x * 5)
        if alive(X, Y) or Y < -3: continue
        q = Vector((X, Y, Z)); L_ = (q - cam).length
        if L_ < 1.3: continue
        if i < 230: a, b_ = petals([q], 1, .055, i); o = len(LV); LV += a; LF += [tuple(v + o for v in f) for f in b_]; continue
        fl = Vector((-1.9, -3.4, .1)).normalized(); u = (q - cam).cross(fl).normalized() * .0016 * max(1, L_ / 3); e = q - fl * .16; b = len(V); V += [q - u, q + u, e + u, e - u]; F.append((b, b + 1, b + 2, b + 3))
    if V and cam.z < 45: live.append(obj('dust', mesh('dust', V, F, RAIN))); live[-1].visible_shadow = False; live[-1].visible_diffuse = False
    if LV and cam.z < 45: live.append(obj('leaves', mesh('leaves', LV, LF, STRAW)))
    pts = [Vector((cam.x + (x - cam.x + 5) % 10 - 5 + .25 * math.sin(t + x * 9), cam.y + (y - cam.y) % 14, hg(cam.x, cam.y) + (h - .45 * t) % 5)) for x, y, h in PP]; pts = [p for p in pts if alive(p.x, p.y) and (p - cam).length > 1.8]
    if pts and cam.z < 45: V, F = petals(pts, 1, .034, int(5)); live.append(obj('drift', mesh('drift', V, F, PINK)))

cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); C.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.clip_start = .05; cd.clip_end = 2000
SH = PATH[0]; SU = PATH[1]   # still: eye, target, lens, sunny, fog
def E_(k, y, h, dx=0): return (PATH[k]['x'] + dx, y, hp(k, y) + h)
a0y, b0y, a1y = SH['a'] * BAY, SH['b'] * BAY, SU['a'] * BAY   # still: eye, target, lens, sunny, fog, load on path k at y
STILL = {'g': (E_(0, -3.4, 2.6, .9), E_(0, 0, 3.6, .1), 62, 0, .012, (0, 1.7)), 'h': (E_(0, 28.6, 2.5, -.8), E_(0, 32.4, 3.7), 62, .85, .008, (0, 40)), '1': (E_(0, -7.6, 2.35), (0, 3.2, 3.3), 70, 0, .012, (0, 1.7)), '2': (E_(0, 11.6, 1.25, -7.0), E_(0, 12.9, 2.1, 0), 62, .05, .012, (0, 12.5)), '3': (E_(0, a0y + 1.2, 1.9, .2), E_(0, a0y + 8, 1.35), 68, .85, .008, (0, a0y + 5.0)), '4': (E_(1, a1y - 9.4, 1.9, .15), E_(1, a1y + 1, 2.7), 70, .7, .008, (1, a1y - 4.6)), '5': ((SEP / 2 + 1, -34, 58), (SEP / 2, 36, 9), 50, .3, .0008, (0, 16)), '7': (E_(0, 8.4, 1.9, .3), E_(0, 13.0, 2.9), 72, .1, .012, (0, 12.0)), '6': (E_(1, a1y + 1.8, 1.7, -.3), E_(1, a1y + 7, 1.9), 70, .3, .012, (1, a1y + 5.4))}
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
def push(t, v, per=1.3, a=1.22): w_ = 2 * pi / per; return v * (t - a * math.sin(w_ * t) / w_)   # shove, stall, slip back a little
CUT = [0, 5.5, 8.15, 10.95, 16.2, 19.45, 22.85, 27.75]; END = 34.6
def film(t):
    """eye, target, lens, sunny, fog, ball path, ball y, flowers, roll"""
    n = max(i for i, c_ in enumerate(CUT) if t >= c_ - 1e-6); u = t - CUT[n]; roll = 0
    if n == 0:
        by = 1.75 + (push(u - 1.6, .16) if u > 1.6 else 0); e = E_(0, mono([(0, -8.3), (5.5, -6.3)], u), mono([(0, 2.7), (5.5, 2.25)], u)); q = (0, 3.2, mono([(0, 2.6), (2.2, 3.0), (5.5, 4.1)], u)); return e, q, 70, 0, .012, 0, by, 0, roll
    if n == 1:
        by = 11.9 + push(u, .36); return E_(0, 11.3 + .20 * u, 1.35, -7.0 + .12 * u), E_(0, 12.6 + .22 * u, 2.0, 0), 62, .05, .012, 0, by, 0, .4 * math.sin(u * 4.8)
    if n == 2:
        by = 15.6 + push(u, .50); cy = 15.6 + .50 * u + .35 * (push(u, .5) - .5 * u) - 3.75 + .1 * u; return E_(0, cy, 1.95 + .035 * math.sin(u * 4.8), .28 + .03 * math.sin(u * 2.4)), E_(0, cy + 4.6, 2.75 + .03 * math.sin(u * 4.8 + 1)), 72, .1, .012, 0, by, 0, .7 * math.sin(u * 4.8 + .6)
    if n == 3:
        a = sstep(.9, 2.6, u); by = mono([(0, 22.7), (.7, 23.2), (1.4, 24.3), (2.2, 26.0), (3.4, 28.7), (5.3, 32.6)], u); cy = mono([(0, 18.7), (1.4, 20.2), (2.4, 21.9), (3.6, 24.6), (5.3, 28.0)], u)
        zc = mono([(0, hp(0, 18.7) + 1.95), (1.4, hp(0, 20.2) + 1.95), (2.4, hp(0, 21.9) + 1.95), (3.6, hp(0, 24.6) + 2.05), (5.3, hp(0, 28) + 1.95)], u); return (.15, cy, zc), (0, cy + 5.2, hp(0, min(cy + 5.2, 26)) + mono([(0, 2.4), (2, 2.1), (5.3, 1.9)], u)), 72 - 3 * a, .12 + .78 * sstep(.6, 3.0, u), .012 - .004 * a, 0, by, sstep(1.15, 2.5, u), .7 * math.sin(u * 4.8) * (1 - a)
    if n == 4:
        by = mono([(0, -.4), (3.4, 9.2)], u + .0001) if False else -.6 + 2.75 * u; cy = -8.1 + 2.15 * u; return E_(1, cy, mono([(0, 2.7), (3.25, 1.95)], u), .1), (SEP, cy + mono([(0, 7.6), (3.25, 6.5)], u), mono([(0, .9), (3.25, 2.0)], u)), 70, .9, .008, 1, by, 1, 0
    if n == 5:
        by = mono([(0, 43.2), (.9, 45.3), (1.5, 46.1)], u) + (push(u - 1.5, .42) if u > 1.5 else 0); cy = mono([(0, 38.9), (1.2, 41.2), (3.4, 43.2)], u); a = sstep(1.0, 2.0, u); zc = 1.95 + .03 * math.sin(u * 4.8) * a; return E_(1, cy, zc, .15), (SEP, cy + 5.2, hp(1, 46.2) + mono([(0, 1.9), (1.4, 2.3), (3.4, 3.2)], u)), 70 + 2 * a, .88 - .55 * sstep(.5, 2.4, u), .008 + .004 * a, 1, by, 1 - sstep(.95, 1.9, u), .7 * a * math.sin(u * 4.8)
    if n == 7:   # out of the dark climb, over the crest, into the garden
        cy = mono([(0, 11.6), (1.6, 13.0), (3.4, 16.6), (5.2, 20.6), (6.85, 22.6)], u); zc = mono([(0, 1.35), (2, 1.6), (4, 2.2), (6.85, 2.5)], u); a = sstep(1.6, 5.4, u)
        return E_(0, cy, zc, 0), (0, cy + 6, mono([(0, hp(0, 17.6) + 3.0), (1.6, hp(0, 19) + 3.0), (3.4, hp(0, 22.6) + 2.7), (5.2, hp(0, 26) + 2.7), (6.85, hp(0, 26) + 2.7)], u)), 74 - 4 * a, .12 + .78 * a, .012 - .004 * a, 0, 60, 1, 0
    e = (SEP / 2, -2 + .7 * u, 64.5 - .6 * u); return e, (SEP / 2, 42.5, 6), 50, .3, .0008, 0, 16.0, 0, 0
    k = sstep(0, 4.2, u); m = sstep(4.6, 12.6, u); e = Vector((SEP / 2 - .5, -30, 50)).lerp(Vector((SEP / 2 + 1, -34, 58)), k).lerp(Vector((7.0, -25, 51)), m); q = Vector((SEP / 2 - .5, 33, 8)).lerp(Vector((SEP / 2, 36, 9)), k).lerp(Vector((6.6, 35, 11.0)), m); return e, q, 50, .3, .0008, 0, 16.0, 0, 0
INS = [(o, o.matrix_world.translation.copy()) if o.instance_type != 'COLLECTION' or o.location.length == 0 else (o, o.location.copy()) for o in bpy.data.objects if o.name in C.objects and (o.instance_type == 'COLLECTION' or (o.type == 'LIGHT' and o.data.type == 'POINT') or (o.type == 'FONT' and o not in LONG and o not in GW))]
RANGE = [(0, -9, 48), (0, 0, 34), (0, 9, 60), (0, 16, 74), (1, -9, 80), (1, 36, 80), None, (0, 9, 60)]; shot = [None]
def cull(n):   # only what the camera can meet in this shot
    if shot[0] == n: return
    shot[0] = n
    for o, p in INS: o.hide_render = False if RANGE[n] is None else not ((p.x > SEP / 2) == bool(RANGE[n][0]) and RANGE[n][1] < p.y < RANGE[n][2])

cd.dof.use_dof = True; cd.sensor_height = 36; VOL = N('air'); vm = VOL.m; vo = vm.node_tree.nodes.new('ShaderNodeOutputMaterial'); vm.node_tree.links.new(VOL('VolumeScatter', Color=(1.0, .80, .60), Density=float(os.environ.get('AIR', '.0005')), Anisotropy=.62), vo.inputs['Volume'])
bx = obj('air', mesh('air', [(x, y, z) for z in (-3, 60) for y in (-40, 150) for x in (-60, 80)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], vm)); c.volume_bounces = 0; c.volume_step_rate = 1; c.max_bounces = 5; c.diffuse_bounces = 3; c.adaptive_threshold = .015; c.sample_clamp_indirect = 3
SUN1 = SUN.copy()
def light(d, slab_=False):
    TOP = Vector((-.62, .26, -.74)).normalized(); dr = SUN0.lerp(SUN1, d).normalized() if not slab_ and WHAT[0] not in 'CEG' else (TOP if slab_ else SUN1); o2 = -TOP * (Zc / -TOP.z); co.location = (o2.x - off.x, o2.y - off.y, 0); so.rotation_euler = dr.to_track_quat('-Z', 'Y').to_euler(); l.energy = 17.0 + (12.5 - 17.0) * d; l.color = [a + (b - a) * d for a, b in zip((1.0, .56, .24), (1.0, .76, .48))]; co.hide_render = not slab_; l.angle = math.radians(3.5 if slab_ else .9)
    for k_, v in (('day', d), ('sx', -dr.x), ('sy', -dr.y), ('sz', -dr.z), ('sunny', d)):
        for q_ in WT[k_]: q_.default_value = v
    for nd in vm.node_tree.nodes:
        if nd.type == 'VOLUME_SCATTER': nd.inputs['Density'].default_value = .0014 + (.0005 - .0014) * d
for o in list(GW): o.hide_render = True
RIM = []
for d_, e_, z_, c_, day_ in (((1.9, 2.6, 1.9), 520, 1.0, (1.0, .58, .27), 0), ((-2.5, -.7, 1.3), 120, .9, (1.0, .58, .27), 0), ((-2.6, -2.4, 2.2), 160, 2.2, (1.0, .86, .70), 1)):
    al = bpy.data.lights.new('rim', 'AREA'); al.size = z_; al.color = c_; ao = bpy.data.objects.new('rim', al); bpy.context.scene.collection.objects.link(ao); ao.visible_camera = False; RIM.append((ao, Vector(d_), e_, day_))
for o in bpy.data.objects:
    if o.type == 'FONT' and o.data.body in ('THAK GAYE', 'KAB TAK?', 'AUR KITNA?'): o.hide_render = True
    if o.type == 'LIGHT' and o.data.type == 'POINT': o.data.energy = 9
def still(p, q, f, foc, k, by, mv, roll_, u):   # a held frame with a slow glide and a rolling ball
    by1 = by + roll_ * (u - .5); p = Vector(p) + Vector(mv) * (u - .5); return p, Vector(q), f, k, by1, foc + (by1 - by) - mv[1] * (u - .5)
N_ = dict(A=36, B=24, C=87, D=50, E=67, F=161, G=197)   # frames in each shot
def shot_(nm, i):
    """eye, target, lens, path, ball y, focus, flowers, day, roll"""
    u = i / (N_[nm] - 1); t = i / 24
    if nm == 'A': return *still((1.1, -7.6, 1.45), (-.1, 0, 2.35), 54, 9.2, 0, 2.2, (-.35, .7, .06), .25, u), 0, 0, 0
    if nm == 'B': b = 13.4 + push(t + .3, .45); p, q, f, k, by, foc = still((-1.25, 7.9, hp(0, 7.9) + 1.05), (.35, 14.4, hp(0, 14.4) + 1.75), 48, 5.6, 0, 13.5, (.25, .35, .04), 0, u); return p, q, f, 0, b, 5.6 + b - 13.5, 0, 0, .35 * math.sin(t * 4.8)
    if nm == 'C':   # calm: the stone rests before the garden gate, evening turns to morning, flowers open where they are
        d = sstep(.75, 2.5, t); g = sstep(1.0, 2.5, t); cy = 26.55 + .6 * u; z0 = hp(0, 31.4); return Vector((-.45 + .18 * u, cy, z0 + 1.45)), Vector((0, 32.2, z0 + 2.0)), 58, 0, 31.4 + .10 * u, 31.4 - cy - .7, g, d, 0
    if nm == 'E':   # and back: the flowers close, evening falls
        d = 1 - sstep(.5, 2.1, t); g = 1 - sstep(.45, 1.9, t); cy = 40.55 + .6 * u; return Vector((SEP + .45 - .18 * u, cy, hp(1, cy) + 1.45)), Vector((SEP, 46.2, hp(1, 46.2) + 1.95)), 58, 1, 45.4 + .10 * u, 45.4 - cy - .7, g, d, 0
    if nm == 'D': return *still((SEP + 1.25, -8.6, 1.35), (SEP - .25, .0, 2.35), 52, 9.6, 1, 1.5, (-.40, 1.4, .10), .9, u), 1, 1, 0
    if nm == 'G': p, q, f, _s, _f, k, by, g, ro = film(27.79 + t * 6.79 / 8.17); p, q = Vector(p), Vector(q); d = sstep(1.7, 4.6, t); return p, q, 58, 0, 60, 7.0, 1, d, 0
    p, q, f, *_ = film(22.875 + t * .27); return Vector(p), Vector(q), f + 5, 0, 16.0, 60, 0, .7, 0
MODE = sys.argv[6]; BALL.pass_index = 7
for o in FLOW: o.pass_index = 7
BAND.pass_index = 7
if MODE == 'pos':
    vl = sc.view_layers[0]; vl.use_pass_position = True; vl.use_pass_object_index = True; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0; c.diffuse_bounces = c.glossy_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'
    for o in bpy.data.objects:
        if o.type == 'LIGHT': o.hide_render = True
nm, q_ = WHAT.split('@'); FR = range(*map(int, q_.split(':'))) if ':' in q_ else [int(x) for x in q_.split(',')]
for i in FR:
    fn = f'{OUT}/{nm}{i:03d}.exr'
    if os.path.exists(fn): continue
    t0 = time.time(); p, q, f, k, by, foc, g, d, ro = shot_(nm, i); top = nm == 'F'; light(d, top); bx.hide_render = top or MODE == 'pos'; cd.dof.use_dof = False
    cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cd.angle = 2 * math.atan(math.tan(math.radians(f) / 2) * (1 if MODE == 'cam' else 1.07))
    for key, v in (('fog', .0012 if top else .010), ('wind', 2.0)):
        for s_ in WT[key]: s_.default_value = v
    for o in LONG: o.hide_render = not top
    if nm == 'B': by = 13.55 + .22 * i / 24
    ball(k, by, g); X = PATH[k]['x']; B_ = Vector((X, by, hp(k, by) + 1.1))
    if MODE == 'key':
        for ao, d_, e_, day_ in RIM: ao.data.energy = e_ * (d if day_ else 1 - d) + .001; ao.location = B_ + d_; ao.rotation_euler = (-d_).to_track_quat('-Z', 'Y').to_euler(); ao.hide_render = top or nm == 'G'
    np.savez(fn[:-4] + '.npz', cam=np.array(cam.matrix_world), ball=np.array(BALL.matrix_world), fov=cd.angle, foc=foc, day=d)
    if MODE == 'cam': continue
    r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); print('done', MODE, nm, i, round(time.time() - t0, 1), flush=True)
