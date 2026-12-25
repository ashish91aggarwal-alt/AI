"""Film-look version of film.py: backlight, deep shade, leaf shadows, long lens, shallow focus. usage of cine.py: W H SPP outdir still,still"""
s=open('film.py').read()
def r(a,b,n=None):
    global s
    assert a in s,a[:80]; s=s.replace(a,b)
r("SUN = Vector((-.42, .30, -.86))","SUN = Vector((-.62, -.80, -.27)) if WHAT[0] == 'g' else Vector((-.70, -.72, -.36))")
r("(.150, .140, .140), (.60, .46, .30)","(.030, .026, .026), (.060, .036, .020)")
# quieter, narrower colours
r("m_simple('pink', (.95, .42, .55), (1.0, .84, .86), .6, 3.0, .4, .04)","m_simple('pink', (.62, .34, .25), (.80, .58, .42), .6, 3.0, .5, .0)")
r("m_simple('leaf', (.05, .13, .02), (.16, .28, .05)","m_simple('leaf', (.030, .045, .012), (.085, .095, .025)"); r("m_simple('grass', (.06, .17, .02), (.20, .36, .06), .5, 2.0, .35)","m_simple('grass', (.022, .034, .010), (.075, .080, .022), .45, 2.0, .4)")
r("(.95, .30, .01), (1.0, .58, .03), .6, 6.0, .25, .05","(.62, .15, .006), (.80, .30, .015), .55, 6.0, .35, .0"); r("(1.0, .62, .04), (1.0, .80, .16), .6, 6.0, .25, .05","(.70, .30, .02), (.80, .42, .05), .55, 6.0, .35, .0")
r("'marble', .42, (1.0, .97, .92), .55, .015","'marble', .42, (.42, .36, .30), .26, .012"); r("(.55, .40, .27))","(.20, .14, .09))")
r("'block', .42, (1.7, 1.6, 1.5), .42","'block', .42, (1.2, 1.1, 1.0), .30"); r("'flag', .27, (1.05, .98, .92), .60","'flag', .27, (.50, .45, .41), .24")
r("(1.0, .66, .26), (.10, .040, .012), .16, .42","(.95, .58, .22), (.045, .018, .006), .20, .46")
r("(.62, .012, .03), (.92, .06, .10)","(.20, .010, .012), (.34, .03, .03)"); r("(.80, .76, .68), (.97, .95, .90)","(.42, .34, .24), (.55, .46, .34)")
# sky at last light, almost no fill
a=s.index("blue = n.lerp(n.ramp(z, 0.0, .7)"); b=s.index("amb = n.lerp("); s=s[:a]+"""sd = -SUN; gl = n('VectorMath', 1, props={'operation': 'DOT_PRODUCT'}, i0=n('VectorMath', props={'operation': 'NORMALIZE'}, i0=d), i1=tuple(sd)); near = n.ramp(gl, .80, 1.0); hot = n.ramp(gl, .985, .9995)
dusk = n.lerp(n.ramp(z, .02, .65), (.105, .066, .046), (.018, .027, .042)); dusk = n.lerp(n.ramp(cl, .42, .66), n.scale(dusk, .55), dusk); dusk = n.lerp(near, dusk, (.34, .155, .055)); dusk = n.lerp(hot, dusk, (3.0, 1.6, .6)); cam_c = dusk; """+s[b:]
r("(.24, .215, .205), (.36, .36, .39)","(.070, .044, .028), (.060, .064, .080)")
r("l.energy = 5.6; l.angle = math.radians(1.6); l.color = (1.0, .72, .42)","l.energy = 17.0; l.angle = math.radians(.7); l.color = (1.0, .56, .24)")
a=s.index("V, F = [], []\nfor r_ in ((-big, mid"); b=s.index("# ---- rain and drifting"); s=s[:a]+"""co = None
"""+s[b:]
# stills
i=s.index("if ':' in WHAT:"); s=s[:i]+"""
cd.dof.use_dof = True; cd.sensor_height = 36; VOL = N('air'); vm = VOL.m; vo = vm.node_tree.nodes.new('ShaderNodeOutputMaterial'); vm.node_tree.links.new(VOL('VolumeScatter', Color=(1.0, .80, .60), Density=float(os.environ.get('AIR', '.0014')), Anisotropy=.62), vo.inputs['Volume'])
bx = obj('air', mesh('air', [(x, y, z) for z in (-3, 60) for y in (-40, 150) for x in (-60, 80)], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], vm)); c.volume_bounces = 0; c.volume_step_rate = 1; c.max_bounces = 5; c.diffuse_bounces = 3; c.adaptive_threshold = .015; c.sample_clamp_indirect = 3
S = {'g1': ((SEP + 1.25, -8.6, 1.35), (SEP - .25, .0, 2.35), 52, 9.6, 1.4, (1, 1.5, 1)),
     'g2': ((SEP - .75, 2.7, .95), (SEP + .25, 11.0, 2.3), 46, 5.6, 1.4, (1, 8.4, 1)),
     's1': ((-1.25, 7.9, hp(0, 7.9) + 1.05), (.35, 14.4, hp(0, 14.4) + 1.75), 48, 5.6, 1.4, (0, 13.5, 0)),
     's2': ((1.1, -7.6, 1.15), (-.1, 0, 2.7), 50, 9.6, 1.6, (0, 2.2, 0))}
RIM = []
for nm in WHAT.split(','):
    for o in RIM: o.hide_render = True
    p, q, f, foc, fst, (k, by, g) = S[nm]; p, q = Vector(p), Vector(q); cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cd.angle = math.radians(f); cd.dof.focus_distance = foc; cd.dof.aperture_fstop = fst / 1.6
    for key, v in (('sunny', 1.0 if nm[0] == 'g' else .3), ('fog', .010), ('wind', 2.0)):
        for s_ in WT[key]: s_.default_value = v
    for o in list(LONG) + list(GW): o.hide_render = True
    for o in bpy.data.objects:
        if o.type == 'FONT' and o.data.body in ('THAK GAYE', 'KAB TAK?', 'AUR KITNA?'): o.hide_render = True
        if o.type == 'LIGHT' and o.data.type == 'POINT': o.data.energy = 9
    ball(k, by, g); X = SEP if k else 0; B_ = Vector((X, by, (0 if k else hp(0, by)) + 1.1))
    for d_, e_, z_ in (((1.9, 2.6, 1.9), 520, 1.0), ((-2.5, -.7, 1.3), 120, .9)):
        al = bpy.data.lights.new('rim', 'AREA'); al.energy = e_; al.size = z_; al.color = (1.0, .58, .27); ao = bpy.data.objects.new('rim', al); c.collection.objects.link(ao) if hasattr(c, 'collection') else bpy.context.scene.collection.objects.link(ao)
        ao.location = B_ + Vector(d_); ao.rotation_euler = (-Vector(d_)).to_track_quat('-Z', 'Y').to_euler(); ao.visible_camera = False; RIM.append(ao)
    t0 = time.time(); r.filepath = f'{OUT}/{nm}.exr'; bpy.ops.render.render(write_still=True); print('done', nm, round(time.time() - t0, 1), flush=True)
"""
open('cine.py','w').write(s)
