"""steadyroad.py from road3.py: same three modes as steady.py for the opening crane shot. usage: W H SPP outdir R@frames key|pos|cam"""
s = open('road3.py').read(); i = s.index("HERO = [label("); s = s[:i] + """MODE = sys.argv[6]
if MODE == 'pos':
    vl = sc.view_layers[0]; vl.use_pass_position = True; vl.use_pass_object_index = True; c.samples = 1; c.use_denoising = False; c.use_adaptive_sampling = False; c.max_bounces = 0; c.pixel_filter_type = 'BOX'; c.filter_width = .01
    r.image_settings.media_type = 'MULTI_LAYER_IMAGE'; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '32'
for key, v in (('sunny', .75), ('fog', .0060), ('wind', 2.0)):
    for s_ in WT[key]: s_.default_value = v
nm, q_ = WHAT.split('@'); FR = range(*map(int, q_.split(':'))) if ':' in q_ else [int(x) for x in q_.split(',')]
for i in FR:
    fn = f'{OUT}/{nm}{i:03d}.exr'
    if os.path.exists(fn): continue
    t0 = time.time(); p, q = film(i / 24); cd.angle = 2 * math.atan(math.tan(math.radians(66) / 2) * (1 if MODE == 'cam' else 1.07)); cam.matrix_world = Matrix.Translation(p) @ (q - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4()
    np.savez(fn[:-4] + '.npz', cam=np.array(cam.matrix_world), ball=np.eye(4) + 0, fov=cd.angle, foc=1e4, day=1.0)
    if MODE == 'cam': continue
    r.filepath = fn + '.tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.exr', fn); print('done', MODE, nm, i, round(time.time() - t0, 1), flush=True)
"""
open('steadyroad.py', 'w').write(s)
