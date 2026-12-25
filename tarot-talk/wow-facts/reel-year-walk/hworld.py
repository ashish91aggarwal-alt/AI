"""The haveli, built from rules in metres (Z up). Hall runs along Y from -18 (back) to 0 (front arch); steps go down to water at z=-0.9."""
import bpy, bmesh, math, random
from mathutils import Matrix, Vector
pi = math.pi
BAY, NB, XN, XA, CAP, CEIL = 3.6, 5, 2.4, 5.2, 3.05, 5.75
GAP = 34.0          # water between the two front walls
WATER = -0.9
HERO = (0.0, -7.2, 2.18)  # the guest lantern

def arch(w, rise, cusps=9, depth=.10, n=8):
    """Cusped pointed arch from (-w/2,0) over the top to (w/2,0)."""
    pts, N = [], cusps * n
    for i in range(N + 1):
        s = i / N * 2 - 1
        a = abs(s)
        x = w / 2 * math.sin(a * pi / 2) ** .92 if a else 0
        z = rise * (math.cos(a * pi / 2) ** .82 * .86 + .14 * (1 - a) ** 1.6)
        ln = math.hypot(x / (w / 2) ** 2, z / rise ** 2) or 1
        nx, nz = x / (w / 2) ** 2 / ln, z / rise ** 2 / ln
        k = depth * (1 - abs(math.sin(pi * i / n)) ** .75) if 0 < i < N else 0
        pts.append((math.copysign(x - nx * k, s), max(z - nz * k, 0)))
    return pts

def panel(outer, holes=(), depth=.3, bevel=.02, m=Matrix()):
    """Flat stone slab drawn in (u,v), thickness along the third axis."""
    cu = bpy.data.curves.new('p', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'
    cu.extrude = depth / 2 - bevel; cu.bevel_depth = bevel; cu.bevel_resolution = 1; cu.offset = -bevel
    for poly in [outer, *holes]:
        sp = cu.splines.new('POLY'); sp.points.add(len(poly) - 1); sp.use_cyclic_u = True
        for p, q in zip(sp.points, poly): p.co = (q[0], q[1], 0, 1)
    o = bpy.data.objects.new('p', cu); bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(o); me.transform(m); return me

def frame(origin, u, v=(0, 0, 1)):
    u, v = Vector(u), Vector(v); w = u.cross(v)
    return Matrix.Translation(origin) @ Matrix((u, v, w)).transposed().to_4x4()

def lathe(prof, seg=24, at=(0, 0, 0), flute=0, nf=12, rot=0, sweep=1.0):
    me = bpy.data.meshes.new('l'); vs, fs = [], []; n = seg + (sweep < 1)
    for r, z, *f in prof:
        for i in range(n):
            a = 2 * pi * i / seg * sweep + rot
            k = 1 - (f[0] if f else 0) * flute * (.5 + .5 * math.cos(a * nf))
            vs.append((at[0] + r * k * math.cos(a), at[1] + r * k * math.sin(a), at[2] + z))
    for j in range(len(prof) - 1):
        for i in range(seg):
            b = (i + 1) % n; fs.append((j * n + i, j * n + b, (j + 1) * n + b, (j + 1) * n + i))
    me.from_pydata(vs, [], fs); return me

def box(x0, x1, y0, y1, z0, z1, bev=.02):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = ((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0))
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect='EDGES', profile=.6)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); return me

def join(name, meshes, smooth=35):
    bm = bmesh.new()
    for me in meshes: bm.from_mesh(me); bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(smooth)); return o

COL = [(.31, 0), (.31, .16), (.27, .18), (.29, .24), (.285, .30), (.23, .36), (.25, .42), (.24, .47), (.185, .56), (.19, .60), (.185, .64, 1),
       (.18, 1.2, 1), (.172, 1.9, 1), (.165, 2.42, 1), (.165, 2.46), (.20, 2.50), (.20, 2.55), (.17, 2.58), (.18, 2.64), (.24, 2.76), (.29, 2.84), (.29, 2.88)]
def column(x, y, z=0, s=1.0, h=CAP, seg=40):
    k = h / 3.05
    c = lathe([(r * s, zz * k, *f) for r, zz, *f in COL], seg, (x, y, z), .13, 10); b = .31 * s
    return [c, box(x - b, x + b, y - b, y + b, z + 2.88 * k, z + h, .015), box(x - b * 1.12, x + b * 1.12, y - b * 1.12, y + b * 1.12, z, z + .09, .01)]

def dome(x, y, z, r, seg=32):
    p = [(1.12, 0), (1.12, .05), (1.0, .07), (1.0, .14), (1.05, .30), (1.04, .48), (.95, .68), (.78, .88), (.55, 1.05), (.30, 1.18), (.14, 1.27), (.09, 1.33), (.16, 1.38), (.17, 1.43), (.06, 1.48), (.05, 1.56), (.10, 1.62), (.10, 1.66), (.03, 1.72), (.012, 1.95), (0, 1.97)]
    return lathe([(a * r, b * r, 1 if .14 <= b <= 1.2 else 0) for a, b in p], seg * 2, (x, y, z), .035, 16)

def chhatri(x, y, z, r, h, n=8):
    out = [lathe([(0, 0), (r * 1.18, 0), (r * 1.18, .12), (r * 1.08, .15), (r * 1.08, .2)], n, (x, y, z), rot=pi / n)]
    z += .2; ps = [(x + r * math.cos(2 * pi * (i + .5) / n), y + r * math.sin(2 * pi * (i + .5) / n)) for i in range(n)]
    side = 2 * r * math.sin(pi / n); hc = h * .62
    for i, (px, py) in enumerate(ps):
        out += column(px, py, z, .30 * r / .8, hc, 12)
        qx, qy = ps[(i + 1) % n]; u = Vector((qx - px, qy - py, 0)).normalized(); w = side
        a = [(p[0] + w / 2, p[1]) for p in arch(w * .80, (h - hc) * .62, 5, .03, 5)]
        out.append(panel([(0, 0), (0, h - hc), (w, h - hc), (w, 0)] + a[::-1], (), .10, .008, frame((px, py, z + hc), u)))
        out.append(panel([(0, 0), (w, 0), (w, .04), (0, .04)], (), .05, .006, frame((px, py, z + .42), u)))  # rail
    z += h
    out.append(lathe([(0, 0), (r * 1.05, 0), (r * 1.55, -.10), (r * 1.55, -.05), (r * 1.08, .13), (0, .13)], n * 2, (x, y, z), rot=pi / n))
    out.append(dome(x, y, z + .12, r * .92, 24)); return out

def jali(w, h, m, cell=.17, bar=.035, archtop=True):
    """Pierced stone screen: hexagon holes inside an arched frame."""
    holes, r = [], cell / 2 * 1.1547 - bar / 2; dy = cell * .866; j = 0; v = cell * .8
    top = arch(w - .16, w * .55, 7, .03)
    def inside(u, v):
        if abs(u) > w / 2 - .10 - r: return False
        hs = h - w * .60
        return v < hs or any(abs(u) + r < abs(p[0]) and v + r < hs + p[1] for p in top)
    while v < h:
        i = -40
        while i < 41:
            u = (i + (j & 1) * .5) * cell; i += 1
            if inside(u, v): holes.append([(u + r * math.cos(pi / 6 + k * pi / 3), v + r * math.sin(pi / 6 + k * pi / 3)) for k in range(6)])
        v += dy; j += 1
    return panel([(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], holes, .07, .006, m)

def door(w, h, rise, cusps=9, depth=.10, cx=0, z=0):
    return [(cx - w / 2, z)] + [(cx + p[0], z + h - rise + p[1]) for p in arch(w, rise, cusps, depth)] + [(cx + w / 2, z)]

def interior():
    M = []; ys = [-BAY * i for i in range(NB + 1)]; L = BAY * NB
    X, Y = Vector((1, 0, 0)), Vector((0, 1, 0)); H = CEIL - CAP
    for i, y in enumerate(ys):
        if i == 0: continue
        for s in (-1, 1):
            if i < NB: M += column(s * XN, y)
            # aisle cross arches
            w = XA - XN; a = arch(w - .42, 1.35, 7, .06); u0 = s * (XN + XA) / 2
            M.append(panel([(-w / 2, 0), (-w / 2, H), (w / 2, H), (w / 2, 0)] + a[::-1], (), .26, .02, frame((u0, y, CAP), X)))
            M.append(box(*sorted((s * XA, s * (XA - .16))), y - .2, y + .2, 0, CAP, .02))
        a = arch(2 * XN - .46, 2.05, 11, .11)
        M.append(panel([(-XN, 0), (-XN, H), (XN, H), (XN, 0)] + a[::-1], (), .34, .025, frame((0, y, CAP), X)))
        a2 = arch(2 * XN - .16, 2.24, 11, .11)   # raised outer band on both faces
        for f in (-1, 1): M.append(panel(a + a2[::-1], (), .06, .012, frame((0, y + f * .19, CAP), X)))
        for s in (-1, 1):
            for f in (-1, 1):  # rosettes
                M.append(lathe([(0, .07), (.05, .06), (.07, .03), (.12, .055, 1), (.19, .05, 1), (.21, .0), (0, 0)], 48, flute=.22, nf=8)); M[-1].transform(Matrix.Translation((s * 1.72, y + f * .165, CAP + 2.06)) @ Matrix.Rotation(-f * pi / 2, 4, 'X'))
    for i in range(NB):
        y = -BAY * (i + .5)
        for s in (-1, 1):
            a = arch(BAY - .46, 1.75, 9, .09)
            M.append(panel([(-BAY / 2, 0), (-BAY / 2, H), (BAY / 2, H), (BAY / 2, 0)] + a[::-1], (), .30, .025, frame((s * XN, y, CAP), Y)))
            # outer wall with a window of pierced stone
            hole = [(-.75, .9)] + [(p[0], 2.75 + p[1]) for p in arch(1.5, .75, 7, .05)] + [(.75, .9)]
            M.append(panel([(-BAY / 2, 0), (BAY / 2, 0), (BAY / 2, CEIL), (-BAY / 2, CEIL)], [hole], .34, .02, frame((s * (XA + .17), y, 0), Y)))
            M.append(jali(1.62, 2.75, frame((s * (XA + .20), y, .85), Y)))
            M.append(box(*sorted((s * (XA - .12), s * (XA + .05))), y - .95, y + .95, .78, .90, .015))
        # ceiling: sunk squares
        for cx in (-3.8, 0, 3.8):
            wx = 2 * XN if cx == 0 else XA - XN
            for k in range(3 if cx == 0 else 2):
                n = 3 if cx == 0 else 2; u = cx - wx / 2 + wx * (k + .5) / n; q = wx / n / 2 - .13
                for m in range(2):
                    v = y - BAY / 2 + BAY * (m + .5) / 2; r = BAY / 4 - .13; e = .07
                    M.append(panel([(-q, -r), (q, -r), (q, r), (-q, r)], [[(-q + e, -r + e), (q - e, -r + e), (q - e, r - e), (-q + e, r - e)]], .10, .012, Matrix.Translation((u, v, CEIL - .02))))
                    M.append(lathe([(0, -.10), (.05, -.09), (.09, -.05), (.15, -.06, 1), (.27, -.03, 1), (.29, 0), (0, 0)], 48, (u, v, CEIL), .2, 10))
    M.append(box(-XA - .3, XA + .3, -L - .3, 0, CEIL, CEIL + .3, 0))
    # cornice along the nave and the aisles
    for s in (-1, 1):
        for x in (s * (XN - .19), s * (XA - .05)): M.append(box(x - .07, x + .07, -L, -.3, CEIL - .22, CEIL, .03))
    # back wall with a deep niche and a closed door
    M.append(panel([(-XA - .3, 0), (-XA - .3, CEIL), (XA + .3, CEIL), (XA + .3, 0)] + door(2.6, 4.1, 1.35)[::-1], (), .5, .02, frame((0, -L - .25, 0), X)))
    for s in (-1, 1):
        for j in range(4):
            for k in range(2): M.append(box(s * (.36 + .56 * k) - .22, s * (.36 + .56 * k) + .22, -L - .42, -L - .36, .15 + j * .95, .95 + j * .95, .03))
    M.append(box(-1.5, 1.5, -L - .6, -L - .41, 0, 4.4, 0))
    return join('interior', M)

def exterior():
    M = []; X = Vector((1, 0, 0)); W, H1, H2 = 11.5, 6.4, 10.6
    holes = []
    for s in (-1, 1):
        for x in (7.0, 9.7): holes.append([(s * x - .7, 1.1)] + [(s * x + p[0], 3.4 + p[1]) for p in arch(1.4, .9, 7, .05)] + [(s * x + .7, 1.1)])
        for x in (2.55, 4.6, 6.65, 8.7, 10.5): holes.append([(s * x - .55, 7.4)] + [(s * x + p[0], 9.0 + p[1]) for p in arch(1.1, .75, 7, .04)] + [(s * x + .55, 7.4)])
    holes.append([(-1.1, 7.2)] + [(p[0], 8.9 + p[1]) for p in arch(2.2, 1.15, 9, .07)] + [(1.1, 7.2)])
    d0, d1, d2 = door(4.5, 5.35, 2.15, 11, .12), door(2.1, 4.2, 1.2, 7, .07, -3.95), door(2.1, 4.2, 1.2, 7, .07, 3.95)
    out = [(-W, 0), (-W, H2), (W, H2), (W, 0)] + d2[::-1] + d0[::-1] + d1[::-1]
    M.append(panel(out, holes, .6, .03, frame((0, .0, 0), X)))
    band = door(4.95, 5.62, 2.36, 11, .12); M.append(panel(band + d0[::-1], (), .12, .02, frame((0, .34, 0), X)))
    fr = [(-3.0, 0), (-3.0, 5.95), (3.0, 5.95), (3.0, 0), (2.8, 0), (2.8, 5.75), (-2.8, 5.75), (-2.8, 0)]; M.append(panel(fr, (), .16, .02, frame((0, .35, 0), X)))
    for s in (-1, 1): M.append(lathe([(0, .10), (.08, .09), (.11, .04), (.19, .08, 1), (.30, .07, 1), (.33, 0), (0, 0)], 64, flute=.22, nf=10)); M[-1].transform(Matrix.Translation((s * 2.2, .3, 5.0)) @ Matrix.Rotation(-pi / 2, 4, 'X'))
    for s in (-1, 1):
        for x in (7.0, 9.7): M.append(jali(1.5, 3.3, frame((s * x, -.05, 1.05), X), .2, .04))
        for x in (2.55, 4.6, 6.65, 8.7, 10.5): M.append(jali(1.2, 2.45, frame((s * x, -.05, 7.35), X), .18, .035))
        for x in (3.0 - .1, 5.65, 8.35, 11.3): M.append(box(s * x - .16, s * x + .16, .28, .44, 0, H1 - .1, .03))
        for x in (1.6, 3.58, 5.62, 7.68, 9.6, 11.3): M.append(box(s * x - .10, s * x + .10, .28, .40, H1 + .35, H2 - .1, .02))
    M.append(jali(2.3, 3.0, frame((0, -.05, 7.15), X), .22, .04))
    for s in (-1, 1):   # blocks where the arches begin
        for a, b, z in ((2.17, 2.62, 3.2), (2.78, 2.99, 3.0), (4.91, 5.12, 3.0)): M.append(box(*sorted((s * a, s * b)), -.36, .37, z - .13, z + .10, .025))
    # sloping eaves with brackets, and mouldings
    for z, d in ((H1, 1.05), (H2, .95)):
        me = panel([(0, .16), (d, -.22), (d, -.15), (0, .30)], (), 2 * W + .8, .01, frame((0, .28, z), (0, 1, 0))); M.append(me)
        n = 31
        for i in range(n):
            x = -W + .2 + (2 * W - .4) * i / (n - 1); M.append(panel([(0, .14), (0, -.55), (.10, -.50), (.20, -.30), (.45, -.12), (d * .75, -.08)], (), .11, .01, frame((x, .28, z), (0, 1, 0))))
        M.append(box(-W, W, .25, .42, z + .26, z + .40, .02))
    M.append(box(-W - .05, W + .05, -.3, .52, 0, .5, .03)) if False else None
    for s in (-1, 1): M.append(box(*sorted((s * 5.2, s * (W + .08))), .28, .50, 0, .55, .03))
    # parapet of petal merlons
    n = 38; mw = 2 * W / n
    for i in range(n):
        x = -W + mw * (i + .5); a = arch(mw * .86, .62, 5, .03, 5)
        M.append(panel([(-mw * .43, 0)] + [(p[0], .22 + p[1]) for p in a] + [(mw * .43, 0)], (), .16, .015, frame((x, .25, H2 + .35), X)))
    M.append(box(-W, W, -8, .3, H2, H2 + .3, 0)); M.append(box(-W, -W + .4, -19, 0, 0, H2, 0)); M.append(box(W - .4, W, -19, 0, 0, H2, 0))
    # rooftop pavilions and the middle dome
    for x in (-10.2, 10.2): M += chhatri(x, -.95, H2 + .3, 1.05, 2.3)
    for x in (-5.2, 5.2): M += chhatri(x, -1.1, H2 + .3, .8, 1.8)
    M += chhatri(0, -2.6, H2 + .3, 2.1, 3.2)
    # hanging balconies
    for x in (-6.65, 6.65):
        M += chhatri(x, .55, H1 + .45, .82, 2.1); M.append(lathe([(0, -1.35), (.07, -1.3), (.05, -1.2), (.16, -1.05), (.22, -.95), (.45, -.65), (.72, -.32), (.95, -.08), (.97, 0)], 32, (x, .55, H1 + .46)))
    # terrace, steps into the water, corner bastions
    M.append(box(-14, 14, .3, 3.0, -2, 0, .03))
    for i in range(6): M.append(box(-14, 14, 2.9 + .42 * i, 3.4 + .42 * i, -2, -.20 * (i + 1), .025))
    for s in (-1, 1):
        M.append(lathe([(1.9, -2), (1.75, .1), (1.95, .16), (1.95, .30), (1.75, .36), (0, .36)], 8, (s * 13.2, 4.0, 0), rot=pi / 8)); M += chhatri(s * 13.2, 4.0, .36, 1.25, 2.7)
    M.append(box(-24, -11.4, -19, .1, -2, 5.2, .05)); M.append(box(11.4, 24, -19, .1, -2, 5.2, .05))  # lower garden walls
    return join('exterior', M)

def floor():
    return join('floor', [box(-XA - .3, XA + .3, -BAY * NB - .4, .32, -.3, 0, 0)])

def lantern():
    """Eight-sided glass lantern; origin at the middle of the glass. Returns metal, glass, flame meshes."""
    R = .20; seg = 8
    met = [lathe([(0, -.47), (.015, -.46), (.03, -.43), (.012, -.40), (.05, -.37), (.06, -.34), (.03, -.31), (.10, -.27), (.165, -.235), (.17, -.215), (.15, -.205), (0, -.205)], 32),
           lathe([(0, .205), (.175, .205), (.20, .215), (.20, .235), (.17, .25), (.175, .29), (.15, .35), (.10, .41), (.05, .45), (.03, .48), (.05, .50), (.05, .52), (.02, .54), (.015, .58), (0, .585)], 32)]
    prof = [(.150, -.20), (.185, -.12), (.20, -.02), (.195, .08), (.172, .20)]
    for i in range(seg):
        a = 2 * pi * i / seg; c, s = math.cos(a), math.sin(a)
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            p, q = Vector((r0 * c, r0 * s, z0)), Vector((r1 * c, r1 * s, z1)); d = q - p
            b = lathe([(.0065, 0), (.0065, d.length)], 6); b.transform(Matrix.Translation(p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); met.append(b)
    for z, r in ((-.02, .203), (.08, .198)): met.append(lathe([(r, z - .004), (r + .004, z), (r, z + .004)], 8))
    glass = lathe([(r * .985, z) for r, z in prof], seg)
    fl = lathe([(0, -.10), (.012, -.095), (.020, -.075), (.021, -.055), (.015, -.02), (.007, .015), (0, .04)], 16)
    can = lathe([(0, -.20), (.045, -.20), (.045, -.12), (.035, -.115), (.006, -.112), (.005, -.09), (0, -.09)], 24); met.append(can)
    return met, glass, fl
LANTERNS = [(s * XN, -BAY * (i + .5), CAP + .42) for i in range(NB) for s in (-1, 1)]
FRONT = [(s * 5.35, .98, 3.35) for s in (-1, 1)]   # lamps on the front wall, hung from the eaves
