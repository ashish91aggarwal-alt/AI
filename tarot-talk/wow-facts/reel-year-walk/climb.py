"""Two walks through the years. One arch = one year. Hard years are a steep climb pushing a stone, good years a level garden. usage: walk.py W H SPP outdir name,name.. | FPS a:b"""
import bpy, sys, math, os, time, random, numpy as np
sys.path.insert(0, '/tmp/yr'); from hworld import arch, panel, frame, join, box, column, lathe, dome
from mathutils import Matrix, Vector, Euler
pi = math.pi; W, H, SPP, OUT, WHAT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], sys.argv[5]; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; C = bpy.context.collection
BAY = 3.6; SEP = 17.0
PATH = [dict(x=0.0, n=19, a=19 * 41 / 120 * 0 + 6.80833, b=9.975), dict(x=SEP, n=20, a=12.83333, b=16.0)]   # the exchanged stretch, in years, from the dasha table
SUN = Vector((-.42, .30, -.86)).normalized()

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
            surf = s('MixShader', i0=f, i1=surf, i2=s('Emission', Color=s.lerp(weight(s, 'sunny'), (.40, .355, .30), (.62, .60, .52)), Strength=1.0))
        o = s.t.nodes.new('ShaderNodeOutputMaterial'); s.t.links.new(surf, o.inputs[0]); return s.m
WT = {}
def weight(n, key): v = n.t.nodes.new('ShaderNodeValue'); WT.setdefault(key, []).append(v.outputs[0]); return v.outputs[0]
def bloom(n, soft=.9):
    """1 where the garden is alive, 0 where the storm is, with a ragged edge"""
    p = n.pos(); s = n('SeparateXYZ', 0, i0=p).node; y = n.math('ADD', s.outputs[1], n.math('MULTIPLY', n.math('SUBTRACT', n.noise(p, .9), .5), 2.2)); r = n.ramp(s.outputs[0], SEP / 2 - .4, SEP / 2 + .4)
    def band(q): return n.math('MULTIPLY', n.ramp(y, q['a'] * BAY - soft, q['a'] * BAY + soft), n.ramp(y, q['b'] * BAY - soft, q['b'] * BAY + soft, 1.0, 0.0))
    return n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', 1.0, r), band(PATH[0])), n.math('MULTIPLY', r, n.math('SUBTRACT', 1.0, band(PATH[1]))))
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
def m_stone():
    n = N('stone'); p = n.pos(); b = bloom(n); big = n.noise(p, 1.1, 8.0); fine = n.noise(p, 22.0, 6.0, .7); z = n('SeparateXYZ', 2, i0=p)
    clean = n.lerp(big, (.70, .50, .36), (.86, .70, .54)); stain = n.math('MULTIPLY', n.ramp(n.noise(n.mul(p, (3.0, 3.0, .35)), 1.0, 7.0), .42, .62), 1.0); old = n.lerp(stain, (.33, .285, .235), (.17, .145, .12)); moss = n.math('MULTIPLY', n.ramp(z, -90.0, -80.0, 1.0, 0.0), 0.0); old = n.lerp(moss, old, (.045, .065, .030))
    c = n.scale(n.lerp(b, old, clean), n.ramp(fine, .25, .75, .72, 1.12)); bp = n('Bump', Strength=.5, Distance=.02, Height=n.math('ADD', fine, n.math('MULTIPLY', big, 1.5)))
    return n.done(n('BsdfPrincipled', Base_Color=c, Roughness=.85, Normal=bp))
def m_ground():
    n = N('ground'); p = n.pos(); b = bloom(n); big = n.noise(p, .55, 8.0); fine = n.noise(p, 9.0, 8.0, .7)
    vo = n.t.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.7; n.t.links.new(n.add(p, n.scale(n('TexNoise', 1, Vector=p, Scale=2.0, Detail=3.0), .35)), vo.inputs['Vector']); cr = n.ramp(vo.outputs['Distance'], 0.0, .045)
    pud = n.ramp(big, .9, .95); mud = n.lerp(n.math('ADD', n.math('MULTIPLY', fine, .6), n.math('MULTIPLY', big, .4)), (.14, .112, .085), (.42, .35, .275)); mud = n.scale(mud, n.ramp(cr, 0.0, 1.0, .45, 1.0)); mud = n.lerp(pud, mud, (.018, .017, .016))
    grass = n.lerp(n.ramp(n.noise(p, .35, 9.0, .68), .35, .65), (.030, .072, .012), (.080, .135, .026)); c = n.lerp(b, mud, grass)
    ro = n.lerp(b, n.lerp(pud, (.9,) * 3, (.9,) * 3), (.9,) * 3); h = n.math('MULTIPLY', n.math('ADD', n.math('MULTIPLY', cr, .5), fine), n.ramp(pud, 0.0, .6, 1.0, 0.0)); bp = n('Bump', Strength=.9, Distance=.05, Height=h)
    return n.done(n('BsdfPrincipled', Base_Color=c, Roughness=ro, Normal=bp))
def m_simple(name, a, b_, rough=.6, sc_=8.0, trans=0.0, em=0.0):
    n = N(name); r = n('ObjectInfo', 5); f = n.math('ADD', n.math('MULTIPLY', n.noise(n.pos(), sc_, 3.0), .8), n.math('MULTIPLY', n.math('SUBTRACT', r, .5), .5)); c = n.lerp(n.ramp(f, .2, .75), a, b_)
    s = n('BsdfPrincipled', Base_Color=c, Roughness=rough)
    if trans: s = n('MixShader', i0=trans, i1=s, i2=n('BsdfTranslucent', Color=c))
    if em: s = n('AddShader', i0=s, i1=n('Emission', Color=c, Strength=em))
    return n.done(s)
STONE, GROUND = m_stone(), m_ground()
BARK, DEAD = m_simple('bark', (.10, .065, .04), (.20, .14, .09), .8), m_simple('dead', (.075, .058, .044), (.19, .155, .12), .8)
PINK, LEAF, GRASS, STRAW = m_simple('pink', (.95, .42, .55), (1.0, .84, .86), .6, 3.0, .4, .04), m_simple('leaf', (.05, .13, .02), (.16, .28, .05), .5, 3.0, .35), m_simple('grass', (.06, .17, .02), (.20, .36, .06), .5, 2.0, .35), m_simple('straw', (.24, .19, .11), (.46, .38, .25), .8)
MARI, ROSE, WHITE = m_simple('marigold', (.95, .30, .01), (1.0, .58, .03), .6, 6.0, .25, .05), m_simple('rose', (.62, .012, .03), (.92, .06, .10), .5, 6.0, .25, .03), m_simple('white', (.80, .76, .68), (.97, .95, .90), .6, 6.0, .3, .03)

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
def gate(ruin, seed=0):
    r = random.Random(seed); M = []; X = Vector((1, 0, 0)); w = 4.3; hc = 2.75; H1 = 2.15
    for s in (-1, 1): M += column(s * 1.98, 0, 0, .82, hc, 40)
    a = arch(3.45, 1.45, 9, .09); M.append(panel([(-w / 2 - .12, 0), (-w / 2 - .12, H1), (w / 2 + .12, H1), (w / 2 + .12, 0)] + a[::-1], (), .42, .025, frame((0, 0, hc), X)))
    a2 = arch(3.72, 1.60, 9, .09)
    for f in (-1, 1): M.append(panel(a + a2[::-1], (), .07, .012, frame((0, f * .235, hc), X)))
    M.append(box(-w / 2 - .30, w / 2 + .30, -.36, .36, hc + H1, hc + H1 + .13, .03)); M.append(box(-w / 2 - .2, w / 2 + .2, -.28, .28, hc + H1 + .13, hc + H1 + .22, .02))
    for f in (-1, 1): M.append(panel([(-.42, 0), (.42, 0), (.42, .40), (.0, .52), (-.42, .40)], (), .06, .012, frame((0, f * .24, hc + 1.58), X)))
    n = 11
    for i in range(n):
        if ruin and r.random() < .55: continue
        x = -w / 2 + w * i / (n - 1); q = arch(.36, .40, 5, .02, 5); M.append(panel([(-.18, 0)] + [(p[0], .10 + p[1]) for p in q] + [(.18, 0)], (), .14, .012, frame((x, 0, hc + H1 + .2), X)))
    if ruin:
        for i in range(16): s = r.uniform(.08, .26); b = box(-s, s, -s * .7, s * .7, -s * .5, s * .5, .03); b.transform(Matrix.Translation((r.choice((-1, 1)) * r.uniform(1.75, 3.2), r.uniform(-.8, .8), s * .35)) @ Euler((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 6))).to_matrix().to_4x4()); M.append(b)
    o = join('gate', M); C.objects.unlink(o); o.data.materials.append(STONE); return o.data
G_OK, G_BAD = gate(False), [gate(True, 1), gate(True, 2)]
n = N('num'); NUM = {}
def m_word(name, hot, deep, em):
    n = N(name); return n.done(n('AddShader', i0=n('BsdfPrincipled', Base_Color=deep, Metallic=1.0, Roughness=.28), i1=n('Emission', Color=hot, Strength=em)))
GOLDM = m_word('goldm', (1.0, .62, .20), (.95, .62, .22), .55); FONT = bpy.data.fonts.load('/tmp/hv/fonts/cinzel.ttf')
def label(s, size, mat, m, ext=.12):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.font = FONT; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = size * ext; cu.bevel_depth = size * .012; cu.materials.append(mat); o = bpy.data.objects.new('t', cu); C.objects.link(o); o.matrix_world = m; return o
for q in PATH:
    for i in range(q['n'] + 1):
        y = i * BAY; ok = alive(q['x'], y + .01); obj('gate', G_OK if ok else G_BAD[i % 2], Matrix.Translation((q['x'], y, hp(PATH.index(q), y) - (.12 if 0 < y else 0))))
        if i < q['n']: label(str(i + 1), .36, GOLDM, Matrix.Translation((q['x'], -.285 + y, 2.75 + 1.80 + hp(PATH.index(q), y) - (.12 if 0 < y else 0))) @ Matrix.Rotation(pi / 2, 4, 'X'))

# ---- land, planting
gx = np.concatenate([np.arange(-90, -18, 6), np.arange(-18, SEP + 18, .3), np.arange(SEP + 18, 112, 6)]); gy = np.concatenate([np.arange(-60, -9, 6), np.arange(-9, 82, .3), np.arange(82, 170, 6)]); nx = len(gx)
obj('ground', mesh('ground', [(x, y, hg(x, y)) for y in gy for x in gx], [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(gy) - 1) for i in range(nx - 1)], GROUND, True))
def rock(seed):
    bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=1)
    for v in bm.verts: p = v.co.copy(); v.co = p * (1 + .42 * mn.noise(p * .9 + Vector((seed * 7, 0, 0))) + .20 * mn.noise(p * 2.4 + Vector((0, seed * 5, 0))) + .06 * mn.noise(p * 7)); v.co.z *= .72
    me = bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); me.materials.append(GROUND); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); return group(f'rk{seed}', [me])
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
RUST = m_word('rust', (.42, .17, .07), (.20, .085, .045), .10)
for tx, k, yb, dx, dz, sz in (('KAB TAK?', 0, 1.5, 0, 3.05, .50), ('AUR KITNA?', 0, 3.5, 0, 3.05, .46), ('THAK GAYE', 0, 5.5, 0, 3.05, .46), ('KAB TAK?', 1, 13.5, 0, 3.05, .50), ('AUR KITNA?', 1, 15.5, 0, 3.05, .46)):
    y = yb * BAY; label(tx, sz * 1.1, RUST, Matrix.Translation((PATH[k]['x'] + dx, y, hp(k, y) + dz)) @ Matrix.Rotation(math.radians(97), 4, 'X') @ Matrix.Rotation(.05 * (-1) ** int(yb), 4, 'Y'), .05)
for q, a, mat, y in ((PATH[0], 'SUKH', GOLDM, PATH[0]['b'] * BAY + 7.4), (PATH[1], 'MUSHKIL', STEEL, (PATH[1]['a'] + PATH[1]['b']) / 2 * BAY + 2.2)):
    tl = Matrix.Rotation(math.radians(35), 4, 'X'); g_ = hp(PATH.index(q), y); z = 6.5 + g_; cx = q['x'] + (-1.2 if q['x'] == 0 else 1.0)
    for dy, tx, sz in ((0, a, 3.3), (-3.9, '3 SAAL 2 MAHINE', 1.72)): LONG.append(label(tx, sz, mat, Matrix.Translation((cx, y + dy - 6.5 * (y + dy + 34) / (58 - g_), z)) @ tl))
# ---- the carpet, one long runner; in the storm it is wet, muddy and torn
def carpet(k):
    q = PATH[k]; n = N(f'carpet{k}'); uv = n('UVMap', props={'uv_map': 'u'}); v = n('SeparateXYZ', 1, i0=uv)
    a = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}.png')}, Vector=uv); pl = n('TexImage', props={'image': bpy.data.images.load(f'/tmp/hv/carpet{k}plain.png')}, Vector=uv); c = n.lerp(n.math('GREATER_THAN', v, 1.0), a, pl)
    p = n.pos(); b = bloom(n, .5); mudm = n.math('MULTIPLY', n.ramp(n.noise(p, 1.6, 8.0, .65), .46, .60), n.ramp(v, .46, .60, .35, 1.0)); torn = n.scale(n.lerp(n.math('MULTIPLY', mudm, .55), c, (.30, .25, .20)), .80); col = n.lerp(b, torn, n.scale(c, 1.15))
    e = n.math('ABSOLUTE', n.math('SUBTRACT', n('SeparateXYZ', 0, i0=uv), .5)); h = n.math('ADD', n.noise(p, 1.1, 9.0, .72), n.math('MULTIPLY', n.ramp(e, .30, .5), .15)); far = n.ramp(v, .50, .62); hole = n.math('MULTIPLY', n.math('MULTIPLY', n.ramp(h, .640, .646), far), n.ramp(b, 0.0, .5, 1.0, 0.0))
    wr = n('Bump', Strength=.8, Distance=.06, Height=n.math('MULTIPLY', n.noise(n.mul(p, (1.0, 2.6, 1.0)), 1.6, 4.0), n.ramp(b, 0.0, 1.0, 1.0, .12)))
    s = n('BsdfPrincipled', Base_Color=col, Roughness=n.lerp(b, (.95,) * 3, (.95,) * 3), Normal=wr); m = n.done(n('MixShader', i0=hole, i1=s, i2=n('BsdfTransparent')))
    w = 1.30; y0 = -5.6; a_, b_, L = q['a'] * BAY, q['b'] * BAY, q['n'] * BAY; k_ = 16.2 * 2 * w / 3.5
    for u0, u1 in (((y0, .25), (a_ + .25, b_ - .3)) if k == 0 else ((y0, a_ - .2), (b_ + .3, L + 1))):
        z0, z1 = hp(k, u0) + .015, hp(k, u1) + .015; me = mesh('carpet', [(q['x'] - w, u0, z0), (q['x'] + w, u0, z0), (q['x'] + w, u1, z1), (q['x'] - w, u1, z1)], [(0, 1, 2, 3)], m); l = me.uv_layers.new(name='u')
        for i, t in enumerate(((0, u0), (1, u0), (1, u1), (0, u1))): l.data[i].uv = (t[0], (t[1] - y0) / k_)
        obj('carpet', me)
carpet(0); carpet(1)

def m_pave():
    n = N('pave'); p = n.pos(); vo = n.t.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 2.1; vo.inputs['Randomness'].default_value = .75; pp = n.mul(p, (1.0, 1.25, 0.0)); n.t.links.new(n.add(pp, n.scale(n('TexNoise', 1, Vector=p, Scale=3.0, Detail=3.0), .12)), vo.inputs['Vector'])
    vc = n.t.nodes.new('ShaderNodeTexVoronoi'); vc.inputs['Scale'].default_value = 2.1; vc.inputs['Randomness'].default_value = .75; n.t.links.new(n.add(pp, n.scale(n('TexNoise', 1, Vector=p, Scale=3.0, Detail=3.0), .12)), vc.inputs['Vector'])
    e = n.ramp(vo.outputs['Distance'], .0, .06); f = n.noise(p, 11.0, 8.0, .7); t = n('SeparateXYZ', 0, i0=vc.outputs['Color']); c = n.scale(n.lerp(f, (.20, .17, .14), (.50, .43, .35)), n.math('MULTIPLY', n.ramp(e, 0.0, 1.0, .32, 1.0), n.ramp(t, 0.0, 1.0, .72, 1.12)))
    return n.done(n('BsdfPrincipled', Base_Color=c, Roughness=.9, Normal=n('Bump', Strength=1.0, Distance=.07, Height=n.math('ADD', e, n.math('MULTIPLY', f, .7)))))
PAVE = m_pave()
for k, u0, u1 in ((0, 0, PATH[0]['a'] * BAY + .3), (0, PATH[0]['b'] * BAY - .3, 19 * BAY), (1, PATH[1]['a'] * BAY - .2, PATH[1]['b'] * BAY + .3)):
    X = PATH[k]['x']; ys = np.linspace(u0, u1, 60); V = [(X + s, y, hp(k, y) + dz) for y in ys for s, dz in ((-1.75, -1.0), (-1.62, .01), (1.62, .01), (1.75, -1.0))]; obj('pave', mesh('pave', V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(59) for j in range(3)], PAVE))
BR = .98
def m_ball():
    n = N('ball'); p = n('TexCoord', 3); f = n.noise(p, 3.0, 10.0, .68); g = n.noise(p, 15.0, 6.0, .7); vo = n.t.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 1.15; n.t.links.new(n.add(p, n.scale(n('TexNoise', 1, Vector=p, Scale=2.2, Detail=6.0), .55)), vo.inputs['Vector']); cr = n.ramp(vo.outputs['Distance'], 0.0, .022)
    c = n.scale(n.lerp(f, (.11, .105, .10), (.40, .37, .335)), n.ramp(cr, 0.0, 1.0, .22, 1.0)); return n.done(n('BsdfPrincipled', Base_Color=c, Roughness=.8, Normal=n('Bump', Strength=1.0, Distance=.06, Height=n.math('ADD', n.math('MULTIPLY', cr, .8), n.math('ADD', f, n.math('MULTIPLY', g, .4))))))
bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=6, radius=BR)
for v in bm.verts: p = v.co.normalized(); v.co = p * BR * (1 + .035 * mn.noise(p * 2.1) + .016 * mn.noise(p * 6) - .05 * max(0, mn.noise(p * 1.7 + Vector((5, 1, 2))) - .28))
me = bpy.data.meshes.new('stone'); bm.to_mesh(me); bm.free(); me.materials.append(m_ball()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); BALL = obj('stoneball', me)
rr2 = np.random.default_rng(5); FB = []   # the same load when life is easy: a ball of marigolds
V, F = [], []; V2, F2 = [], []
for i in range(720):
    a = i * 2.39996; zq = 1 - 2 * (i + .5) / 720; c_ = np.array((math.sqrt(1 - zq * zq) * math.cos(a), math.sqrt(1 - zq * zq) * math.sin(a), zq)); tgt = (V, F) if rr2.random() < .72 else (V2, F2)
    for j, (sz, n_) in enumerate(((.128, 11), (.092, 9), (.055, 6))):
        u = np.cross(c_, (.31, .52, .79)); u /= np.linalg.norm(u); v = np.cross(c_, u)
        for k in range(n_):
            t = 2 * pi * k / n_ + j * .4; e = math.cos(t) * u + math.sin(t) * v; w_ = -math.sin(t) * u + math.cos(t) * v; o_ = c_ * (.93 + .016 * j); b = len(tgt[0]); up_ = .10 + .35 * j
            tgt[0].extend([o_, o_ + sz * (.6 * e + .42 * w_ + up_ * c_), o_ + sz * (e + up_ * c_ * .8), o_ + sz * (.6 * e - .42 * w_ + up_ * c_)]); tgt[1].append((b, b + 1, b + 2, b + 3))
FLOW = [obj('fb1', mesh('fb1', V, F, MARI)), obj('fb2', mesh('fb2', V2, F2, m_simple('mari2', (1.0, .62, .04), (1.0, .80, .16), .6, 6.0, .25, .05)))]
core = bpy.data.meshes.new('core'); bm = __import__('bmesh').new(); __import__('bmesh').ops.create_icosphere(bm, subdivisions=4, radius=.93); bm.to_mesh(core); bm.free(); core.materials.append(LEAF); FLOW.append(obj('core', core))
def ball(k, y, roll=0.0):
    z = hp(k, y) + BR * (1.06 if hp(k, y + .1) - hp(k, y - .1) > .01 and True else 1.0); fl = alive(PATH[k]['x'], y) if True else 0; M = Matrix.Translation((PATH[k]['x'], y, z)) @ Matrix.Rotation(-(y / BR) + roll, 4, 'X') @ Matrix.Rotation(.6, 4, 'Z')
    BALL.matrix_world = M; BALL.hide_render = bool(fl)
    for o in FLOW: o.matrix_world = M; o.hide_render = not fl

# ---- garden wall between the two paths

# ---- sky, sun, and the clouds that decide where the sun reaches the ground
w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; w.node_tree.nodes.clear(); n = N.__new__(N); n.t = w.node_tree
d = n('TexCoord', 0); z = n('SeparateXYZ', 2, i0=d); zz = n.math('MAXIMUM', z, .06); s_ = n('SeparateXYZ', 0, i0=d).node; pl = n('CombineXYZ', 0, i0=n.math('DIVIDE', s_.outputs[0], zz), i1=n.math('DIVIDE', s_.outputs[1], zz), i2=weight(n, 'wind'))
cl = n('TexNoise', 0, Vector=pl, Scale=.55, Detail=10.0, Roughness=.58, Distortion=.35); c2 = n('TexNoise', 0, Vector=pl, Scale=1.5, Detail=8.0, Roughness=.6)
dark = n.lerp(n.ramp(n.math('ADD', n.math('MULTIPLY', cl, .75), n.math('MULTIPLY', c2, .25)), .36, .64), (.27, .245, .215), (.50, .455, .40)); dark = n.lerp(n.ramp(z, .0, .22), (.40, .355, .30), dark)
blue = n.lerp(n.ramp(z, 0.0, .7), (.66, .68, .62), (.16, .34, .62)); blue = n.lerp(n.ramp(cl, .50, .68), blue, (1.05, .95, .82)); cam_c = n.lerp(weight(n, 'sunny'), dark, blue); amb = n.lerp(n.ramp(z, -.1, .8), (.36, .33, .30), (.60, .60, .62))
o = n.t.nodes.new('ShaderNodeOutputWorld'); n.t.links.new(n('Background', Color=n.lerp(n.math('MAXIMUM', n('LightPath', 0), n('LightPath', 3)), amb, cam_c), Strength=1.0), o.inputs[0])
l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.2; l.angle = math.radians(1.6); l.color = (1.0, .80, .56); so = bpy.data.objects.new('sun', l); so.rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler(); C.objects.link(so)
Zc = 45.0; off = -SUN * (Zc / -SUN.z); a0, b0, a1, b1 = [q[k] * BAY for q in PATH for k in 'ab']; big = 260; mid = SEP / 2
def slab(x0, x1, y0, y1): return [(x + off.x, y + off.y, Zc) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
V, F = [], []
for r_ in ((-big, mid, -big, a0), (-big, mid, b0, big), (-big, -16, a0, b0), (mid, big, a1, b1)): F.append(tuple(range(len(V), len(V) + 4))); V += slab(*r_)
n = N('cloud'); co = obj('cloud', mesh('cloud', V, F, n.done(n('BsdfDiffuse', Color=(0, 0, 0)), False)))
for k in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter'): setattr(co, f'visible_{k}', False)

# ---- rain and drifting petals, only where they belong; positions repeat smoothly with time
n = N('rain'); RAIN = n.done(n('MixShader', i0=.42, i1=n('BsdfTransparent'), i2=n('Emission', Color=(.80, .70, .56), Strength=.75)), False)
rr = np.random.default_rng(3); RP = rr.uniform((-7, -1, 0), (7, 17, 7), (5200, 3)); PP = rr.uniform((-5, 0, 0), (5, 14, 5), (420, 3)); live = []
def weather(t, cam):
    for o in live: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    live.clear(); V, F = [], []; fall = Vector((.10, .04, -1)).normalized()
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
STILL = {'1': (E_(0, -7.6, 2.35), (0, 3.2, 3.3), 70, 0, .012, (0, 1.7)), '2': (E_(0, 11.6, 1.25, -7.0), E_(0, 12.9, 2.1, 0), 62, .05, .012, (0, 12.5)), '3': (E_(0, a0y + 1.2, 1.9, .2), E_(0, a0y + 8, 1.35), 68, .85, .008, (0, a0y + 5.0)), '4': (E_(1, a1y - 9.4, 1.9, .15), E_(1, a1y + 1, 2.7), 70, .7, .008, (1, a1y - 4.6)), '5': ((SEP / 2 + 1, -34, 58), (SEP / 2, 36, 9), 50, .3, .0008, (0, 16)), '7': (E_(0, 8.4, 1.9, .3), E_(0, 13.0, 2.9), 72, .1, .012, (0, 12.0)), '6': (E_(1, a1y + 1.8, 1.7, -.3), E_(1, a1y + 7, 1.9), 70, .3, .012, (1, a1y + 5.4))}
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.use_persistent_data = True
c = sc.cycles; c.device = 'CPU'; c.samples = SPP; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.sample_clamp_indirect = 4; c.pixel_filter_type = 'BLACKMAN_HARRIS'
for m in bpy.data.materials: m.cycles.emission_sampling = 'NONE'
sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
print('built', round(time.process_time()), flush=True)
for k in WHAT.split(','):
    p, q, f, sun, fog, bl = STILL[k]; p, q = Vector(p), Vector(q); cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cd.angle = math.radians(f)
    for key, v in (('sunny', sun), ('fog', fog), ('wind', 2.0)):
        for s in WT[key]: s.default_value = v
    for o in LONG: o.hide_render = k != '5'
    ball(*bl); weather(3.0 + int(k), p); t0 = time.time(); r.filepath = f'{OUT}/s{k}.exr'; bpy.ops.render.render(write_still=True); print('done', k, round(time.time() - t0, 1), flush=True)
