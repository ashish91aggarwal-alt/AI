"""Whole reel in the film look. Makes reel.py from day.py + film.py: one weight 'day' (0 Shani's dark evening .. 1 Shukra's bright morning) moves sun, sky, fill light and exposure together.
usage of reel.py: W H SPP outdir frames, frames = shot@a:b:step (24 fps) or shot@n,n   shots A..G below"""
import re
s = open('day.py').read(); f0 = open('film.py').read()
def r(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b)
s = re.sub(r"^SUN = .*?normalized\(\)", "SUN = Vector((-.80, -.42, -.50)).normalized(); SUN0 = Vector((-.70, -.72, -.36)).normalized()", s, count=1, flags=re.M); assert 'SUN0' in s
r("(.12, .11, .11), (.34, .25, .16)", "(.030, .026, .026), (.34, .25, .16)")
# dark stone for Shani, light marble for Shukra (day.py)
r("'block', .42, (1.7, 1.6, 1.5), .42", "'block', .42, (1.2, 1.1, 1.0), .30"); r("'flag', .27, (1.05, .98, .92), .60", "'flag', .27, (.50, .45, .41), .24")
a = s.index("sd = -SUN; gl"); b = s.index("o = n.t.nodes.new('ShaderNodeOutputWorld')")
s = s[:a] + """DAYW = weight(n, 'day'); sd = n('CombineXYZ', 0, i0=weight(n, 'sx'), i1=weight(n, 'sy'), i2=weight(n, 'sz')); gl = n('VectorMath', 1, props={'operation': 'DOT_PRODUCT'}, i0=n('VectorMath', props={'operation': 'NORMALIZE'}, i0=d), i1=sd); near = n.ramp(gl, .80, 1.0); hot = n.ramp(gl, .985, .9995)
eve = n.lerp(n.ramp(z, .02, .65), (.105, .066, .046), (.018, .027, .042)); eve = n.lerp(n.ramp(cl, .42, .66), n.scale(eve, .55), eve); eve = n.lerp(near, eve, (.34, .155, .055)); eve = n.lerp(hot, eve, (3.0, 1.6, .6))
morn = n.lerp(n.ramp(z, .0, .60), (.90, .66, .44), (.16, .31, .52)); morn = n.lerp(n.ramp(cl, .44, .68), morn, (.95, .80, .66)); morn = n.lerp(near, morn, (1.7, 1.22, .74)); morn = n.lerp(hot, morn, (9.0, 6.6, 4.0))
cam_c = n.lerp(DAYW, eve, morn); amb = n.lerp(DAYW, n.lerp(n.ramp(z, -.1, .8), (.070, .044, .028), (.060, .064, .080)), n.lerp(n.ramp(z, -.1, .8), (.25, .185, .125), (.22, .28, .37)))
""" + s[b:]
# the cloud slabs come back only for the view from above
a = f0.index("V, F = [], []\nfor r_ in ((-big, mid"); b = f0.index("# ---- rain and drifting"); r("co = None\n", f0[a:b] + "co.hide_render = True\n")
i = s.index("S = {'g1'"); s = s[:i] + """SUN1 = SUN.copy()
def light(d, slab_=False):
    TOP = Vector((-.62, .26, -.74)).normalized(); dr = SUN0.lerp(SUN1, d).normalized() if not slab_ else TOP; o2 = -TOP * (Zc / -TOP.z); co.location = (o2.x - off.x, o2.y - off.y, 0); so.rotation_euler = dr.to_track_quat('-Z', 'Y').to_euler(); l.energy = 17.0 + (12.5 - 17.0) * d; l.color = [a + (b - a) * d for a, b in zip((1.0, .56, .24), (1.0, .76, .48))]; co.hide_render = not slab_; l.angle = math.radians(3.5 if slab_ else .9)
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
    \"\"\"eye, target, lens, path, ball y, focus, flowers, day, roll\"\"\"
    u = i / (N_[nm] - 1); t = i / 24
    if nm == 'A': return *still((1.1, -7.6, 1.45), (-.1, 0, 2.35), 54, 9.2, 0, 2.2, (-.35, .7, .06), .25, u), 0, 0, 0
    if nm == 'B': b = 13.4 + push(t + .3, .45); p, q, f, k, by, foc = still((-1.25, 7.9, hp(0, 7.9) + 1.05), (.35, 14.4, hp(0, 14.4) + 1.75), 48, 5.6, 0, 13.5, (.25, .35, .04), 0, u); return p, q, f, 0, b, 5.6 + b - 13.5, 0, 0, .35 * math.sin(t * 4.8)
    if nm in 'CE': T = {'C': 11.17, 'E': 19.92}[nm] + t; p, q, f, _s, _f, k, by, g, ro = film(T); p, q = Vector(p), Vector(q); d = sstep(.7, 2.3, t) if nm == 'C' else 1 - sstep(.45, 2.0, t); p.x += .45 * (1 if k else -1); p.z -= .45; bk = sstep(1.0, 2.4, t) if nm == 'E' else 0; p.y -= 1.5 * bk; q.z -= .7 * bk; return p, q, 58, k, by, max(2.2, by - p.y - .6), g, d, ro * .5
    if nm == 'D': return *still((SEP + 1.25, -8.6, 1.35), (SEP - .25, .0, 2.35), 52, 9.6, 1, 1.5, (-.40, 1.4, .10), .9, u), 1, 1, 0
    if nm == 'G': p, q, f, _s, _f, k, by, g, ro = film(27.79 + t * 6.79 / 8.17); p, q = Vector(p), Vector(q); d = sstep(1.7, 4.6, t); return p, q, 58, 0, 60, 7.0, 1, d, 0
    p, q, f, *_ = film(22.875 + t * .27); return Vector(p), Vector(q), f + 5, 0, 16.0, 60, 0, .7, 0
nm, q_ = WHAT.split('@'); FR = range(*map(int, q_.split(':'))) if ':' in q_ else [int(x) for x in q_.split(',')]
for i in FR:
    fn = f'{OUT}/{nm}{i:03d}.exr'
    if os.path.exists(fn): continue
    t0 = time.time(); p, q, f, k, by, foc, g, d, ro = shot_(nm, i); top = nm == 'F'; light(d, top); bx.hide_render = top
    cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(math.radians(ro), 4, 'Z'); cd.angle = math.radians(f); cd.dof.use_dof = not top; cd.dof.focus_distance = foc; cd.dof.aperture_fstop = 1.4 / 1.6
    for key, v in (('fog', .0012 if top else .010), ('wind', 2.0 + .012 * i / 24)):
        for s_ in WT[key]: s_.default_value = v
    for o in LONG: o.hide_render = not top
    ball(k, by, g); X = PATH[k]['x']; B_ = Vector((X, by, hp(k, by) + 1.1))
    for ao, d_, e_, day_ in RIM: ao.data.energy = e_ * (d if day_ else 1 - d) + .001; ao.location = B_ + d_; ao.rotation_euler = (-d_).to_track_quat('-Z', 'Y').to_euler(); ao.hide_render = top or nm == 'G'
    weather(i / 24 + ord(nm), p, not top)
    for o in live:
        if o.name.startswith('dust'): o.hide_render = True   # no streaks: they looked like a game
    r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); print('done', nm, i, round(time.time() - t0, 1), flush=True)
"""
open('reel.py', 'w').write(s)
