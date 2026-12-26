"""steady.py from reel.py: 'key' = finished pictures, everything sharp, few of them; 'pos' = where every pixel sits in the world, for every frame. Steady camera, no shake, no drifting bits.
usage of steady.py: W H SPP outdir shot@frames key|pos|cam"""
s = open('reel.py').read()
s = s.replace("if not slab_ else TOP", "if not slab_ and WHAT[0] not in 'CEG' else (TOP if slab_ else SUN1)")   # where the light turns from evening to morning the sun keeps its place, so shadows do not slide
a = s.index("    if nm in 'CE': T = "); b = s.index("    if nm == 'D':", a); s = s[:a] + """    if nm == 'C':   # calm: the stone rests before the garden gate, evening turns to morning, flowers open where they are
        d = sstep(.75, 2.5, t); g = sstep(1.0, 2.5, t); cy = 26.55 + .6 * u; z0 = hp(0, 31.4); return Vector((-.45 + .18 * u, cy, z0 + 1.45)), Vector((0, 32.2, z0 + 2.0)), 58, 0, 31.4 + .10 * u, 31.4 - cy - .7, g, d, 0
    if nm == 'E':   # and back: the flowers close, evening falls
        d = 1 - sstep(.5, 2.1, t); g = 1 - sstep(.45, 1.9, t); cy = 40.55 + .6 * u; return Vector((SEP + .45 - .18 * u, cy, hp(1, cy) + 1.45)), Vector((SEP, 46.2, hp(1, 46.2) + 1.95)), 58, 1, 45.4 + .10 * u, 45.4 - cy - .7, g, d, 0
""" + s[b:]
i = s.index("nm, q_ = WHAT.split('@')"); s = s[:i] + """MODE = sys.argv[6]; BALL.pass_index = 7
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
"""
open('steady.py', 'w').write(s)
