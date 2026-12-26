"""The 120-year road, made from film.py: nine dashas in their true lengths, gentle planets bloom, hard ones are bare. usage of road.py: W H SPP outdir from:to:step FPS [pos]"""
s=open('film.py').read(); i=s.index("# ---- sky, sun, and the clouds"); j=s.index("BR = .98\n")
s=s[:j]+s[i:]
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]; s=s.replace(a,b)
a=s.index("PATH = [dict"); b=s.index("SUN = Vector"); s=s[:a]+"""DASHA = [('SHANI', 19, 0), ('BUDH', 17, 1), ('KETU', 7, 0), ('SHUKRA', 20, 1), ('SURYA', 6, 0), ('CHANDRA', 10, 1), ('MANGAL', 7, 0), ('RAHU', 18, 0), ('GURU', 16, 1)]   # name, years, gentle
ST = []; q_ = 0
for nm, yr, ok in DASHA: ST.append((nm, q_, q_ + yr, ok)); q_ += yr
PATH = [dict(x=0.0, n=120, a=0, b=0)]; SEP = 1e4; BLOOM = [(a * BAY, b * BAY) for _, a, b, ok in ST if ok]
"""+s[b:]
a=s.index("def alive(x, y):"); b=s.index("def sstep("); s=s[:a]+"""def alive(x, y): return any(a < y < b for a, b in BLOOM)
def hp(k, y):   # hard stretches climb and come down again
    for _, a, b, ok in ST:
        if not ok and a * BAY < y < b * BAY: return min(5.0, (b - a) * .3) * math.sin(pi * (y / BAY - a) / (b - a)) ** 2
    return 0.0
"""+s[b:]
a=s.index("def hg(x, y):"); b=s.index("def obj(name"); s=s[:a]+"""def hg(x, y):
    dx = abs(x); hard = not alive(x, y); amp = sstep(1.7, 5.5, dx) * (1.5 if hard else .25)
    return hp(0, y) + amp * mn.noise((x * .33, y * .33, 1.7)) + (.35 * sstep(1.9, 3.2, dx) * abs(mn.noise((x * 1.3, y * 1.3, 4))) if hard else 0) - .03
"""+s[b:]
r("np.arange(-18, SEP + 18, .3), np.arange(SEP + 18, 112, 6)","np.arange(-18, 18, .45), np.arange(18, 112, 6)"); r("np.arange(-9, 82, .3), np.arange(82, 170, 6)","np.arange(-9, 445, .45), np.arange(445, 700, 8)")
r("for _ in range(620):","for _ in range(3000):"); r("(x > SEP / 2 - .5 if q['x'] == 0 else x < -SEP / 2 + .5)","False"); r("if x0 > 5 and s == (1 if q['x'] == 0 else -1): continue","")
r("ed = min(abs(y - q['a'] * BAY), abs(y - q['b'] * BAY))","ed = min(abs(y - a_ * BAY) for _, a_, b_, _o in ST)"); r("(q['x'] == 0 and s < 0 and 8 < y < 17)","False")
r("for i in range(-2, q['n'] + 3):","for i in range(0, q['n']):")
# words, carpets, paving
a=s.index("STEEL = m_word"); b=s.index("# ---- the carpet, one long"); s=s[:a]+"""for nm, a, b, ok in ST:
    pass
"""+s[b:]
a=s.index("    w = 1.30; y0 = -5.6"); b=s.index("PAVE = m_tex"); s=s[:a]+"""    w = 1.30; k_ = 16.2 * 2 * w / 3.5
    for u0, u1 in BLOOM:
        ys = np.arange(u0, u1 + .01, 1.2); me = mesh('carpet', [(sx * w, y, hp(0, y) + .015) for y in ys for sx in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(ys) - 1)], m); l = me.uv_layers.new(name='u')
        for f in me.polygons:
            for li, (dx, dy) in zip(f.loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): l.data[li].uv = (dx, 1.001 + (ys[f.index + dy] - u0) / k_)
        obj('carpet', me)
carpet(1) if False else None
"""+s[b:]
r("def carpet(k):\n    q = PATH[k];","def carpet(k):\n    q = PATH[0];")
r("carpet(1) if False else None","carpet(1)")
a=s.index("for k, u0, u1 in ((0, 0, PATH"); b=s.index("# ---- sky, sun, and"); s=s[:a]+"""for _, a, b, ok in ST:
    if ok: continue
    ys = np.linspace(a * BAY - (6 if a == 0 else .2), b * BAY + .2, int((b - a) * 6)); V = [(sx, y, hp(0, y) + dz) for y in ys for sx, dz in ((-1.75, -1.0), (-1.62, .01), (1.62, .01), (1.75, -1.0))]; obj('pave', mesh('pave', V, [(4 * i + j, 4 * i + j + 1, 4 * i + j + 5, 4 * i + j + 4) for i in range(len(ys) - 1) for j in range(3)], PAVE))
"""+s[b:]
a=s.index("a0, b0, a1, b1 = "); b=s.index("def slab("); s=s[:a]+"big = 700\n"+s[b:]
a=s.index("for r_ in ((-big, mid"); b=s.index("n = N('cloud')"); s=s[:a]+"""for r_ in [(-big, big, -big, 0)] + [(-big, big, a * BAY, b * BAY) for _, a, b, ok in ST if not ok] + [(-big, big, 432, big)]: F.append(tuple(range(len(V), len(V) + 4))); V += slab(*r_)
"""+s[b:]
a=s.index("# ---- rain and drifting"); b=s.index("cd = bpy.data.cameras.new('c')"); s=s[:a]+"""# ---- bend the straight road into a river-like curve
def cx(y): y = max(y, 0); return 15 * math.sin(y / 34) * sstep(0, 70, y) * (1 + y / 900)
def ang(y): return -math.atan((cx(y + .5) - cx(y - .5)))
for o in C.objects:
    if o.type == 'MESH' and o.name.split('.')[0] in ('ground', 'carpet', 'pave'):
        n_ = len(o.data.vertices); co_ = np.empty(n_ * 3, 'f'); o.data.vertices.foreach_get('co', co_); co_ = co_.reshape(-1, 3); co_[:, 0] += [cx(y) for y in co_[:, 1]]; o.data.vertices.foreach_set('co', co_.ravel())
    elif o.type in ('EMPTY', 'LIGHT', 'FONT') and o.name != 'sun':
        p = o.matrix_world.translation.copy() if o.matrix_world.translation.length else o.location.copy(); y0 = p.y; bay = round(y0 / BAY) * BAY; q = Vector((cx(bay), bay, 0)) + Matrix.Rotation(ang(bay), 3, 'Z') @ Vector((p.x, y0 - bay, 0)) if abs(p.x) < 3.4 else Vector((p.x + cx(y0), y0, 0)); q.z = p.z
        m_ = o.matrix_world.to_3x3() if o.matrix_world.translation.length else o.rotation_euler.to_matrix(); o.matrix_world = Matrix.Translation(q) @ (Matrix.Rotation(ang(bay), 3, 'Z') @ m_).to_4x4()
BIG = []
for nm, a, b, ok in ST:
    y = (a + b) / 2 * BAY; sz = 3.4 * (1 + y / 330)
    for tx, k_, dz in ((nm, 1, 1.05), (f'{b - a} SAAL', .55, 0)): BIG.append(label(tx, sz * k_, GOLDM, Matrix.Translation((cx(y), y, hp(0, y) + 6.3 + sz * .4 + dz * sz)) @ Matrix.Rotation(pi / 2 - .22, 4, 'X')))
"""+s[b:]
a=s.index("SH = PATH[0]; SU"); b=s.index("r = sc.render; r.engine"); s=s[:a]+s[b:]
a=s.index("def push(t, v"); s=s[:a]+"""END = 5.4
def film(t):
    k = sstep(-1.2, 6.2, t); y = mono([(0, -16), (END, 26)], t) if False else -17 + 40 * k; z = 4.0 + 30 * k; e = Vector((cx(max(y, 0)) * .5 + 1.5 * (1 - k), y, z)); ty = y + 34 + 62 * k; return e, Vector((cx(ty) * .45, ty, 6.5 + 1.0 * k))
HERO = [label('120 SAAL', 1.0, GOLDM, Matrix())]
POS = 'pos' in sys.argv
if POS:
    sc.view_layers[0].use_pass_position = True; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'; c.pixel_filter_type = 'BOX'; c.filter_width = .01
if ':' in WHAT: a_, b_, st_ = map(int, WHAT.split(':')); FPS = float(sys.argv[6]); jobs = [(i, i / FPS) for i in range(a_, b_, st_)]
else: jobs = [(None, float(x)) for x in WHAT.split(',')]
for key, v in (('sunny', .55), ('fog', .0045), ('wind', 2.0)):
    for s_ in WT[key]: s_.default_value = v
for i, t in jobs:
    fn = f'{OUT}/{i:05d}.exr' if i is not None else f'{OUT}/s{t:05.2f}.exr'
    if i is not None and os.path.exists(fn): continue
    t0 = time.time(); p, q = film(t); cd.angle = math.radians(66); cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    M = cam.matrix_world; HERO[0].matrix_world = M @ Matrix.Translation((0, 9.6, -24)) @ Matrix.Rotation(-.0, 4, 'X') @ Matrix.Scale(2.6, 4)
    r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); np.save(fn[:-4] + '_cam.npy', np.array(M)); print('done', i if i is not None else t, round(time.time() - t0, 1), flush=True)
"""
r("np.arange(-90, -18, 6)","np.arange(-700, -30, 20)"); r("np.arange(-18, 18, .45), np.arange(18, 112, 6)","np.concatenate([np.arange(-30, -14, 1.0), np.arange(-14, 14, .45), np.arange(14, 30, 1.0)]), np.arange(30, 700, 20)")
r("for x0, k in ((4.3, 1.0), (7.6, 1.1), (11.2, 1.2)):","for x0, k in ((4.3, 1.0), (7.6, 1.1), (11.2, 1.2), (15.5, 1.3), (20, 1.4), (25.5, 1.5), (32, 1.6), (40, 1.7), (50, 1.8)):\n                if rnd.random() < (x0 - 8) / 90: continue")
r("rnd.uniform(-.4, .5))\n","rnd.uniform(-.4, .5) * max(1, x0 / 6))\n"); r("(1.6 if x0 > 5 else 0)","(1.6 if x0 > 5 else 0) + (rnd.uniform(-1.5, 1.5) if x0 > 12 else 0)")
a=s.index("BIG = []"); b=s.index("cd = bpy.data.cameras.new"); s=s[:a]+"""BIG = []
for nm, a, b, ok in ST:
    y = (a + (b - a) * .55) * BAY; sz = 3.0 * (1 + y / 150)
    BIG.append(label(f'{nm} {b - a}', sz, GOLDM if ok else RUST2, Matrix.Translation((cx(y), y, hp(0, y) + 7.0 + sz * .5)) @ Matrix.Rotation(pi / 2 - .35, 4, 'X')))
"""+s[b:]
r("n = N('num'); NUM = {}","n = N('num'); NUM = {}\n")
r("GOLDM = m_word(","RUST2 = m_word('rust2', (1.0, .42, .16), (.70, .30, .12), .42); GOLDM = m_word(")
r("('sunny', .55), ('fog', .0045)","('sunny', .22), ('fog', .0022)")
r("k = sstep(-1.2, 6.2, t); y = mono([(0, -16), (END, 26)], t) if False else -17 + 40 * k; z = 4.0 + 30 * k; e = Vector((cx(max(y, 0)) * .5 + 1.5 * (1 - k), y, z)); ty = y + 34 + 62 * k; return e, Vector((cx(ty) * .45, ty, 6.5 + 1.0 * k))",
  "k = sstep(-.6, 6.0, t); y = -17 + 22 * k; z = 4.0 + 74 * k ** 1.25; e = Vector((1.5 * (1 - k) + 2 * k, y, z)); ty = 17 + 128 * k; return e, Vector((3 * k, ty, 7.0 - 5 * k))")
r("def alive(x, y): return any(a < y < b for a, b in BLOOM)","""def alive(x, y):
    if abs(x) > 5: y += min(1, (abs(x) - 5) / 12) * (7 * mn.noise((x * .045, 3.1, 0)) + 2.5 * mn.noise((x * .16, 8.2, 0)))
    return any(a < y < b for a, b in BLOOM)""")
r("(6 if a == 0 else .2)","(40 if a == 0 else .2)"); 
r("(x0 - 8) / 90","(x0 - 14) / 120")
r("for nm, a, b, ok in ST:\n    y = (a + (b - a) * .55) * BAY; sz = 3.0 * (1 + y / 150)","""SIDE = dict(SHANI=(0, .55), BUDH=(0, .5), KETU=(-24, .5), SHUKRA=(0, .5), SURYA=(-34, .5), CHANDRA=(26, .5), MANGAL=(-36, .5), RAHU=(44, .5), GURU=(0, .5))   # names step aside so none hides another
for nm, a, b, ok in ST:
    y = (a + (b - a) * SIDE[nm][1]) * BAY; sz = 3.0 * (1 + y / 170)""")
r("Matrix.Translation((cx(y), y, hp(0, y) + 7.0","Matrix.Translation((cx(y) + SIDE[nm][0], y, hp(0, y) + 7.0")
# ---- film look: low side sun, darker hard stretches, no glow of their own on the flowers
r("SUN = Vector((-.42, .30, -.86))","SUN = Vector((-.74, .22, -.60))")
r("(1.0, .84, .86), .6, 3.0, .4, .04)","(1.0, .80, .82), .6, 3.0, .5, .0)"); r("(1.0, .58, .03), .6, 6.0, .25, .05","(1.0, .47, .02), .55, 6.0, .35, .0")
r("'marble', .42, (1.0, .97, .92), .55, .015","'marble', .42, (.98, .93, .85), .34, .012"); r("(1.0, .66, .26), (.10, .040, .012), .16, .42","(1.0, .68, .30), (.09, .038, .012), .18, .44"); r("'block', .42, (1.7, 1.6, 1.5), .42","'block', .42, (1.2, 1.1, 1.0), .30"); r("'flag', .27, (1.05, .98, .92), .60","'flag', .27, (.50, .45, .41), .24")
a=s.index("amb = n.lerp("); s=s[:a]+"cam_c = n.lerp(n.ramp(z, -.02, .40), (.62, .34, .17), (.075, .085, .125)); cam_c = n.lerp(n.ramp(cl, .42, .68), cam_c, n.scale(cam_c, 1.7)); "+s[a:]
r("(.24, .215, .205), (.36, .36, .39)","(.105, .075, .052), (.105, .125, .165)"); r("(.150, .140, .140), (.60, .46, .30)","(.10, .070, .050), (.46, .30, .17)")
r("l.energy = 5.6; l.angle = math.radians(1.6); l.color = (1.0, .72, .42)","l.energy = 12.0; l.angle = math.radians(.9); l.color = (1.0, .68, .38)")
r("n.lerp(n.ramp(cl, .42, .68), cam_c,","n.lerp(n.math('MULTIPLY', n.ramp(cl, .42, .68), n.ramp(z, .07, .24)), cam_c,")
r("math.radians(.9)","math.radians(3.0)"); r("(.105, .075, .052), (.105, .125, .165)","(.17, .12, .085), (.17, .20, .26)")
i=s.index("k = sstep(-.6, 6.0, t); y = "); j=s.index("\n",i); s=s[:i]+"k = sstep(-.6, 6.0, t); y = -17 + 24 * k; z = 4.0 + 27 * k ** 1.2; e = Vector((1.5 * (1 - k) - 5 * k, y, z)); ty = 17 + 78 * k; return e, Vector((3 * k, ty, 7.0 - 3.5 * k))"+s[j:]
r("('sunny', .22), ('fog', .0022)","('sunny', .75), ('fog', .0060)")
r("HERO = [label(","for o in BIG: o.hide_render = True   # floating names looked like a game\nHERO = [label(")
open('road3.py','w').write(s)
# the same sky without the word: only the strip where the word stands
i=s.index("for i, t in jobs:"); s=s[:i]+"HERO[0].hide_render = True; r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0, 1, .74, .88; bpy.data.objects['ground'].hide_render = False\n"+s[i:]
open('road3sky.py','w').write(s)
