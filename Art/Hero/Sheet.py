"""Tools shared by the heroes that are built from a drawn model sheet (Isa, Adem).

Units are sheet pixels. x runs to the right of the front view (his left), y is the
height above the ground and z points forward. Blender sees (x, -z, y), so a figure
faces -Y. frame() tells the shapes where those axes lie on the sheet.
"""
import bpy, bmesh, openvdb, shutil, struct, sys, time, numpy as np
from math import cos, pi, sin
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path

root = Path.cwd()
work = root / 'Library/Hero'
work.mkdir(parents=True, exist_ok=True)
SIZE = 2048
CX = FLOOR = CZ = 0.
t0 = time.time()


def frame(cx, floor, cz):
    """Column of the middle in the front view, row of the ground, column of z = 0 in the side view."""
    global CX, FLOOR, CZ
    CX, FLOOR, CZ = cx, floor, cz
    return cx, floor, cz


def clock():
    return round(time.time() - t0, 1)


class Grid:
    def __init__(self, lo, hi, h):
        self.lo, self.h = np.array(lo, float), h
        axes = [np.arange(a, b, h, dtype=np.float32) for a, b in zip(lo, hi)]
        self.shape = tuple(map(len, axes))
        self.x, b, self.y = np.meshgrid(*axes, indexing='ij', sparse=True)
        self.z = -b

    def mesh(self, f, name, smooth=2, faces=None, reach=(5, 13)):
        g = openvdb.FloatGrid(float(3 * self.h))
        g.copyFromArray(np.clip(np.broadcast_to(f, self.shape), -3 * self.h, 3 * self.h).astype(np.float32))
        pts, tris, quads = g.convertToPolygons(isovalue=0., adaptivity=0.)
        me = bpy.data.meshes.new(name)
        me.from_pydata((pts * self.h + self.lo).tolist(), [], quads.tolist() + tris.tolist())
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
        bpy.context.view_layer.objects.active = ob
        if smooth:
            m = ob.modifiers.new('Relax', 'SMOOTH')
            m.factor, m.iterations = .5, smooth
        if faces:
            m = ob.modifiers.new('Reduce', 'DECIMATE')
            m.ratio = min(1, faces / (2 * len(quads) + len(tris)))
            m.use_collapse_triangulate = True
        for m in list(ob.modifiers):
            bpy.ops.object.modifier_apply(modifier=m.name)
        ob.data.shade_smooth()
        self.shade(ob.data, f < 0, reach)
        print(name, len(ob.data.vertices), 'verts', len(ob.data.polygons), 'faces', clock())
        return ob

    def shade(self, me, solid, reach):
        """Ambient occlusion: how full the space just outside the surface is."""
        co, no = (np.empty(len(me.vertices) * 3, np.float32) for _ in range(2))
        me.vertices.foreach_get('co', co)
        me.vertices.foreach_get('normal', no)
        co, no = co.reshape(-1, 3), no.reshape(-1, 3)
        dark = np.zeros(len(co))
        for r in reach:
            n = max(1, int(r / self.h))
            a = np.broadcast_to(solid, self.shape).astype(np.float32)
            for ax in range(3):
                pad = [(0, 0)] * 3
                pad[ax] = (n + 1, n)
                c = np.cumsum(np.pad(a, pad), ax, dtype=np.float64)
                m = a.shape[ax]
                a = ((np.take(c, range(2 * n + 1, 2 * n + 1 + m), ax) - np.take(c, range(m), ax)) / (2 * n + 1)).astype(np.float32)
            i = np.round((co + no * r * .9 - self.lo) / self.h).astype(int)
            i = np.clip(i, 0, np.array(self.shape) - 1)
            dark += a[i[:, 0], i[:, 1], i[:, 2]] / len(reach)
        at = me.attributes.new('ao', 'FLOAT', 'POINT')
        at.data.foreach_set('value', np.clip(1.12 - 1.5 * dark, .25, 1).astype(np.float32))


# ------------------------------------------------------------------ solid shapes
def smin(a, b, k):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def ease(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ball(g, c, r):
    r = np.array(r, float) * np.ones(3)
    q = np.sqrt(((g.x - c[0]) / r[0]) ** 2 + ((g.y - c[1]) / r[1]) ** 2 + ((g.z - c[2]) / r[2]) ** 2)
    return (q - 1) * r.min()


def rod(g, a, b, ra, rb=None, flat=(1, 1, 1)):
    """Capsule with two radii. flat stretches it along x, y, z."""
    rb = ra if rb is None else rb
    s = np.array(flat, float)
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / s
    p = [(g.x - a[0]) / s[0], (g.y - a[1]) / s[1], (g.z - a[2]) / s[2]]
    t = np.clip(sum(p[i] * d[i] for i in range(3)) / d.dot(d), 0, 1)
    q = np.sqrt(sum((p[i] - t * d[i]) ** 2 for i in range(3)))
    return (q - (ra + (rb - ra) * t)) * s.min()


def chain(g, pts, k=4, flat=(1, 1, 1)):
    f = None
    for (a, ra), (b, rb) in zip(pts, pts[1:]):
        r = rod(g, a, b, ra, rb, flat)
        f = r if f is None else smin(f, r, k)
    return f


def hull(g, front, side, n):
    """Rounded cross sections between the front and the side silhouettes, by sheet row."""
    row = FLOOR - g.y
    col = lambda t, i: np.interp(row, [r[0] for r in t], [r[i] for r in t]).astype(np.float32)
    x0, x1 = col(front, 1) - CX, col(front, 2) - CX
    z1, z0 = CZ - col(side, 1), CZ - col(side, 2)
    a, b = (x1 - x0) / 2, (z1 - z0) / 2
    q = (np.abs((g.x - (x0 + x1) / 2) / a) ** n + np.abs((g.z - (z0 + z1) / 2) / b) ** n) ** (1 / n)
    return (q - 1) * np.minimum(a, b)


def clip(f, g, top=None, bottom=None, k=3):
    """Keep the rows between top and bottom."""
    row = FLOOR - g.y
    if top is not None:
        f = smax(f, top - row, k)
    if bottom is not None:
        f = smax(f, row - bottom, k)
    return f


# ---------------------------------------------------------------- machined pieces
verts, faces, stuff = [], [], []
STEEL, WOOD, BLACK, BRIGHT = 0, 1, 2, 3


def solid(pts, polys, kind, bevel=0., steps=1):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    for p in polys:
        bm.faces.new([vs[i] for i in p])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        sharp = [k for k in bm.edges if k.is_manifold and k.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=steps, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    n = len(verts)
    verts.extend(tuple(v.co) for v in bm.verts)
    faces.extend(tuple(v.index + n for v in p.verts) for p in bm.faces)
    stuff.extend([kind] * len(bm.verts))
    bm.free()


def plate(outline, half, kind, bevel=1.2, steps=1, x=0., taper=None):
    """Side profile (z, y) given a width. taper(z, y) scales the width."""
    n, t = len(outline), taper or (lambda z, y: 1)
    pts = [(x + s * half * t(z, y), y, z) for s in (-1, 1) for z, y in outline]
    solid(pts, [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], kind, bevel, steps)


def bar(a, b, r, kind, r2=None, n=16, flat=1.):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    p = np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0))
    p /= np.linalg.norm(p)
    q = np.cross(d, p)
    r2 = r if r2 is None else r2
    ring = lambda c, k: [tuple(c + k * (p * cos(2 * pi * i / n) + q * sin(2 * pi * i / n)) * (flat, 1, 1)) for i in range(n)]
    solid(ring(a, r) + ring(b, r2), [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], kind)


def machine(name, hold, mm):
    """Everything made with solid, plate and bar since the last call, as one object with its origin at hold."""
    me = bpy.data.meshes.new(name)
    p = (np.array(verts) - hold) * mm
    me.from_pydata(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).tolist(), [], faces)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    tree = BVHTree.FromBMesh(bm)
    rng = np.random.default_rng(4)
    rays = rng.normal(size=(40, 3))
    rays /= np.linalg.norm(rays, axis=1, keepdims=True)
    dark = []
    for v in bm.verts:
        way = [Vector(r) if Vector(r).dot(v.normal) > 0 else -Vector(r) for r in rays]
        dark.append(sum(tree.ray_cast(v.co + v.normal * .4, w, 26)[0] is not None for w in way) / len(way))
    bm.free()
    me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(1.1 - .95 * np.array(dark), .25, 1).astype(np.float32))
    me.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.array(stuff, np.float32))
    print(name, len(verts), 'verts', len(faces), 'faces', clock())
    for a in (verts, faces, stuff):
        a.clear()
    return ob


# --------------------------------------------------------------- hands and unwrap
def blender(p):
    return Vector((p[0], -p[2], p[1]))


def tag(ob, value):
    ob.data.attributes.new('part', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(ob.data.vertices), value, np.float32))


def unwrap(name, wrist, elbow, extra=()):
    """Put the fists on the wrists, join everything and pack one UV layout.

    extra: (object, part number, texel density) of further pieces."""
    bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}Parts.blend'))
    body, head, fist = (bpy.data.objects[n] for n in ('Body', 'Head', 'Fist'))
    hold = bpy.data.objects.get('Hold', fist)      # the left hand, if it grips something else
    hands = []
    for s in (1, -1):
        ob = (hold if s > 0 else fist).copy()
        ob.data = ob.data.copy()
        bpy.context.scene.collection.objects.link(ob)
        w = Vector((s * wrist[0], *wrist[1:]))
        d = (w - Vector((s * elbow[0], *elbow[1:]))).normalized()
        turn = Vector((s, 0, 0)).rotation_difference(d)
        up = turn @ Vector((0, 0, 1))
        side = turn @ Vector((0, 1, 0))         # back of the hand
        at = w + d * 50
        me = ob.data
        for v in me.vertices:
            x, z, y = v.co.x, -v.co.y, v.co.z   # fist space: back of the hand, barrel, up
            v.co = blender(at + side * x + up * y + d * z)
        if s > 0:
            me.flip_normals()
        tag(ob, 2)
        hands.append(ob)
    for ob in {fist, hold}:
        bpy.data.objects.remove(ob)
    tag(body, 0)
    tag(head, 1)
    others = [bpy.data.objects[n] for n, *_ in extra]
    for ob, (_, value, _) in zip(others, extra):
        tag(ob, value)
    lay_out(name, [(body, 1.), (head, 2.1), *((h, 1.25) for h in hands), *((o, e[2]) for o, e in zip(others, extra))])


def lay_out(name, pieces):
    """Unwrap the pieces, (object, texel density), join them to one and pack their patches on one page."""
    body = pieces[0][0]
    for ob, density in pieces:
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0, area_weight=.4)
        bpy.ops.object.mode_set(mode='OBJECT')
        me = ob.data
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get('uv', uv)
        t = uv.reshape(-1, 3, 2)
        a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
        real = sum(p.area for p in me.polygons)
        me.uv_layers.active.data.foreach_set('uv', uv * density * np.sqrt(real / flat) / 2000)
        me.uv_layers.active.name = 'UV'
    bpy.ops.object.select_all(action='DESELECT')
    for ob, _ in pieces:
        ob.select_set(True)
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = 'Hero'
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0016, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    body.data.shade_smooth()
    bpy.ops.wm.save_as_mainfile(filepath=str(work / f'{name}.blend'), compress=False)
    print('unwrapped', clock(), len(body.data.vertices), 'verts')


def opened(name, *a, **k):
    """The joined mesh. Packing the islands takes most of the time, so repeat it only for a new sculpt."""
    done = work / f'{name}.blend'
    if done.exists() and done.stat().st_mtime > (work / f'{name}Parts.blend').stat().st_mtime:
        bpy.ops.wm.open_mainfile(filepath=str(done))
    else:
        unwrap(name, *a, **k)
    return bpy.data.objects['Hero'].data


# --------------------------------------------------------------------- the sheet
def spread(a):
    return a | np.roll(a, 1, 0) | np.roll(a, -1, 0) | np.roll(a, 1, 1) | np.roll(a, -1, 1)


def load(name, drawn, rows):
    """The model sheet without its page and ink outline, the colours continued outwards.

    drawn(sheet) tells the figures from the empty page."""
    img = bpy.data.images.load(str(root / f'Art/Source/{name}-sheet.jpg'))
    w, h = img.size
    sheet = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(sheet)
    sheet = sheet.reshape(h, w, 4)[::-1, :, :3].copy()      # sRGB values, first row on top

    figure = drawn(sheet)
    for _ in range(2):
        figure = spread(figure)
    figure[:rows[0]], figure[rows[1]:] = False, False
    return grown_out(sheet, figure)


def grown_out(sheet, figure):
    """The colours of the figures, continued over the ink outline and the page."""
    h, w = figure.shape
    small = figure[::2, ::2]
    page = np.zeros_like(small)
    page[0], page[-1], page[:, 0], page[:, -1] = True, True, True, True
    while True:
        grown = spread(page) & ~small
        grown |= page
        if (grown == page).all():
            break
        page = grown
    page = np.repeat(np.repeat(page, 2, 0), 2, 1)[:h, :w]
    for _ in range(2):
        page = spread(page)
    # Leave out the ink outline, then continue the colours beyond it.
    keep = ~page
    for _ in range(5):
        keep = ~spread(~keep)
    flat = sheet.copy()
    known = keep.copy()
    for _ in range(44):
        acc, cnt = np.zeros_like(flat), np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            f = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(flat, (dy, dx), (0, 1)) * f[..., None]
            cnt += f
        k = ~known & (cnt > 0)
        flat[k] = acc[k] / cnt[k][:, None]
        known |= k
    print('sheet', clock())
    return flat


def views(name, floor, places, scale, retouch=None, faces=1):
    """A sheet with three views on one page: cut them out, enlarge them and lay them side by side.

    places: the middle column of the front view, of the side view and of the back view.
    faces: 1 if the side view faces right, -1 if it faces left.
    The result has the layout the shapes are measured in: 1024 columns a view, the middle in column 512
    (524 for the side view, which faces left), the ground in row 988. retouch(sheet) works on the page."""
    img = bpy.data.images.load(str(root / f'Art/Source/{name}-sheet.jpg'))
    w, h = img.size
    page = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(page)
    page = page.reshape(h, w, 4)[::-1, :, :3].copy()
    # The guide lines are thin: an opening from above to below removes them from the page only.
    empty = np.median(page[:, :30].reshape(-1, 3), 0)
    # A white page has a soft light in the middle: there the figures are what is darker than its edge.
    figure = (empty - page).max(2) > .085 if empty.min() > .85 else np.abs(page - empty).max(2) > .085
    solid = figure.copy()
    for k in range(1, 5):
        solid &= np.roll(figure, k, 0)
    core = solid.copy()
    for k in range(1, 5):
        solid |= np.roll(core, -k, 0)
    if retouch:
        retouch(page)
    row, col = np.mgrid[0:1024, 0:3072].astype(np.float32)
    y = floor + (row - 988) / scale
    x = np.select([col < 1024, col < 2048], [places[0] + (col - 512) / scale, places[1] - faces * (col - 1548) / scale], places[2] + (col - 2560) / scale)
    sheet = cubic(page, x.ravel(), y.ravel()).reshape(1024, 3072, 3).astype(np.float32)
    figure = cubic(solid[..., None].astype(np.float32), x.ravel(), y.ravel()).reshape(1024, 3072) > .5
    # Only the figure that is joined to the middle of each view, without its neighbours and the insets.
    mine = np.zeros_like(figure)
    for c in (512, 1548, 2560):
        mine[300:600, c - 8:c + 8] = figure[300:600, c - 8:c + 8]
    size = 0
    while mine.sum() > size:
        size = mine.sum()
        for _ in range(8):
            mine = spread(mine) & figure
    mine[:, 1020:1028] = mine[:, 2044:2052] = False
    print('views', clock())
    return grown_out(sheet, mine), mine


def cubic(a, col, row):
    """Catmull-Rom lookup, clamped to the neighbouring values so that ink lines do not ring."""
    x0, y0 = np.floor(col).astype(int), np.floor(row).astype(int)
    fx, fy = (col - x0).astype(np.float32), (row - y0).astype(np.float32)
    h, w = a.shape[:2]
    k = lambda t: ((-.5 * t + t * t - .5 * t ** 3), (1 - 2.5 * t * t + 1.5 * t ** 3),
                   (.5 * t + 2 * t * t - 1.5 * t ** 3), (-.5 * t * t + .5 * t ** 3))
    wx, wy = k(fx), k(fy)
    out = 0
    for j in range(4):
        r = np.clip(y0 + j - 1, 0, h - 1)
        out = out + wy[j][:, None] * sum(wx[i][:, None] * a[r, np.clip(x0 + i - 1, 0, w - 1)] for i in range(4))
    return np.clip(out, 0, 1)


def crisp(me, part, angle=.6):
    """Keep the corners of one machined part sharp."""
    mark = np.empty(len(me.vertices), np.float32)
    me.attributes['part'].data.foreach_get('value', mark)
    bm = bmesh.new()
    bm.from_mesh(me)
    for e in bm.edges:
        if round(mark[e.verts[0].index]) == part and e.calc_face_angle(9) > angle:
            e.smooth = False
    bm.to_mesh(me)
    bm.free()


def raster(me, *more):
    """One row for every covered texel: place, normal, tangent, sign, ao, part and further attributes."""
    me.calc_tangents()
    nl = len(me.loops)

    def loops(attr, n):
        a = np.empty(nl * n, np.float32)
        me.loops.foreach_get(attr, a)
        return a.reshape(-1, n)

    vi = np.empty(nl, np.int32)
    me.loops.foreach_get('vertex_index', vi)

    def point(name):
        a = np.empty(len(me.vertices), np.float32)
        me.attributes[name].data.foreach_get('value', a)
        return a[vi][:, None]

    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)
    uv = np.empty(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2) * SIZE - .5
    data = np.concatenate([co.reshape(-1, 3)[vi], loops('normal', 3), loops('tangent', 3), loops('bitangent_sign', 1), point('ao'), point('part'), *(point(n) for n in more)], 1)
    surf = np.zeros((SIZE, SIZE, data.shape[1]), np.float32)
    hit = np.zeros((SIZE, SIZE), bool)
    for t in np.arange(nl).reshape(-1, 3):
        p = uv[t]
        lo = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(p.max(0)).astype(int) + 2, SIZE)
        (x0, y0), (x1, y1), (x2, y2) = p
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(det) < 1e-9:
            continue
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / det
        c = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / det
        g = 1 - a - c
        k = (a > -.02) & (c > -.02) & (g > -.02)
        if k.any():
            surf[Y[k], X[k]] = np.stack([a[k], c[k], g[k]], 1).astype(np.float32) @ data[t]
            hit[Y[k], X[k]] = True
    return surf[hit], hit


def noise(p, f):
    v = p * f + 71.3
    i = np.floor(v).astype(np.int64)
    u = v - i
    u = u * u * (3 - 2 * u)
    r = np.zeros(len(p), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                n = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791)
                n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
                e = (n ^ (n >> 16)) % 65521 / 65521.
                r += (e * (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])).astype(np.float32)
    return r


def eagle_over(u, v):
    """True inside the eagle of the flag, which fits a circle of radius 1 with v upwards."""
    sys.path.append(str(root / 'Art'))
    from Flag import eagle
    inside = np.zeros(len(u), bool)
    near = np.hypot(u, v) < 1.05
    p, q = u[near], v[near]
    whole = np.zeros(len(p), bool)
    for outline, holes in eagle(root):
        half = np.zeros(len(p), bool)
        for loop in (outline, *holes):
            for (x0, y0), (x1, y1) in zip(loop, [*loop[1:], loop[0]]):
                if y0 != y1:
                    half ^= ((y0 > q) != (y1 > q)) & (p < (x1 - x0) * (q - y0) / (y1 - y0) + x0)
        whole |= half
    inside[near] = whole
    return inside


def save(name, hit, values, blank):
    a = np.tile(np.array(blank, np.float32), (SIZE, SIZE, 1))
    a[hit] = values
    f = hit.copy()
    for _ in range(10):
        acc, cnt = np.zeros_like(a), np.zeros(f.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            r = np.roll(f, (dy, dx), (0, 1))
            acc += np.roll(a, (dy, dx), (0, 1)) * r[..., None]
            cnt += r
        k = ~f & (cnt > 0)
        a[k] = acc[k] / cnt[k][:, None]
        f |= k
    out = bpy.data.images.new(name, SIZE, SIZE, alpha=False, is_data=True)
    out.pixels.foreach_set(np.concatenate([np.clip(a, 0, 1), np.ones((SIZE, SIZE, 1), np.float32)], 2).astype(np.float32).ravel())
    out.filepath_raw = str(work / (name + '.png'))
    out.file_format = 'PNG'
    out.save()
    shutil.copy(out.filepath_raw, root / 'Assets/StreamingAssets/Hero')


# ------------------------------------------------------------- movement and export
def motions():
    """The names of Kastrioti's moving bones, his hip height and his clips."""
    d = (root / 'Assets/StreamingAssets/Hero/Kastrioti.bytes').read_bytes()
    at = 0

    def get(fmt):
        nonlocal at
        v = struct.unpack_from('<' + fmt, d, at)
        at += struct.calcsize('<' + fmt)
        return v

    def text():
        nonlocal at
        n = get('B')[0]
        at += n
        return d[at - n:at].decode()

    count, moving = get('ii')
    theirs = []
    for _ in range(count):
        theirs.append(text())
        get('i')
        hip = get('3f')[1] if theirs[-1] == 'Hips' else (get('3f'), hip)[1]
        get('7f')
    nv, ni = get('ii')
    at += nv * (12 + 12 + 16 + 8 + 16 + 4) + ni * 4
    clips = {}
    for _ in range(get('i')[0]):
        name = text()
        n, speed = get('if')
        H = np.frombuffer(d, '<f4', n * 3, at).reshape(n, 3)
        at += n * 12
        Q = np.frombuffer(d, '<f4', n * moving * 4, at).reshape(n, moving, 4)
        at += n * moving * 16
        clips[name] = n, speed, H, Q
    return theirs[:moving], hip, clips


def export(name, me, bones, parent, joint, rest, lean, W, K, rigid=None, wanted=('Idle', 'Walk', 'Run')):
    """Soften the weights and write the file read by HeroModel.cs. rigid: vertices to leave alone. wanted: clips."""
    nv = len(me.vertices)
    index = {b: i for i, b in enumerate(bones)}
    co = np.empty(nv * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    first = W
    edge = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get('vertices', edge)
    a, b = edge.reshape(-1, 2).T
    n = np.maximum(1, np.bincount(np.concatenate([a, b]), minlength=nv))[:, None]
    for _ in range(4):
        acc = np.zeros_like(W)
        np.add.at(acc, a, W[b])
        np.add.at(acc, b, W[a])
        W = .5 * W + .5 * acc / n
    if rigid is not None:
        W = np.where(rigid[:, None], first, W)
    top = np.argsort(-W, 1)[:, :4]
    tw = np.take_along_axis(W, top, 1)
    tw /= tw.sum(1, keepdims=True)

    # ---------------------------------------------------------------------- mesh
    me.calc_tangents()
    nl = len(me.loops)

    def loops(attr, k):
        a = np.empty(nl * k, np.float32)
        me.loops.foreach_get(attr, a)
        return a.reshape(-1, k)

    vi = np.empty(nl, np.int32)
    me.loops.foreach_get('vertex_index', vi)
    uv = np.empty(nl * 2, np.float32)
    me.uv_layers.active.data.foreach_get('uv', uv)
    table = np.concatenate([vi[:, None], np.round(loops('normal', 3), 3), np.round(loops('tangent', 3), 2),
                            loops('bitangent_sign', 1), np.round(uv.reshape(-1, 2), 5)], 1)
    table, tri = np.unique(table, axis=0, return_inverse=True)
    tri = tri.reshape(-1, 3)[:, ::-1]
    v = table[:, 0].astype(int)
    turn = lambda p: np.stack([-p[..., 0], p[..., 2], -p[..., 1]], -1)      # Blender to Unity
    place = lambda p: np.array([-p[0], p[1], p[2]]) * K                     # sheet to Unity

    theirs, hip, clips = motions()
    ratio = rest['Hips'][1] * K / hip if 'Hips' in rest else 1.
    with (root / f'Assets/StreamingAssets/Hero/{name}.bytes').open('wb') as f:
        def put(fmt, *a): f.write(struct.pack('<' + fmt, *a))
        def word(s): put('B', len(s)); f.write(s.encode())
        def raw(a, t): f.write(np.ascontiguousarray(a, t).tobytes())
        moving = [b for b in bones if b in theirs]     # the others follow the code
        assert bones[:len(moving)] == moving
        put('ii', len(bones), len(moving))
        for b in bones:
            word(b)
            put('i', index[parent[b]] if parent[b] else -1)
            raw(place(rest[b]), '<f4')
            raw(place(joint[b]), '<f4')
            q = lean[b]                 # mirrored in x: the axis keeps x and flips y and z
            put('4f', q.x, -q.y, -q.z, q.w)
        put('ii', len(table), tri.size)
        raw(turn(co[v]) * K, '<f4')
        raw(turn(table[:, 1:4]), '<f4')
        raw(np.concatenate([turn(table[:, 4:7]), -table[:, 7:8]], 1), '<f4')
        raw(table[:, 8:10], '<f4')
        raw(tw[v], '<f4')
        raw(top[v], 'u1')
        raw(tri, '<i4')
        pick = [theirs.index(b) for b in moving]
        put('i', len(wanted))
        for clip in wanted:
            n, speed, H, Q = clips[clip]
            word(clip)
            put('if', n, speed * ratio)
            raw(H * ratio, '<f4')
            raw(Q[:, pick], '<f4')
    print(name, len(bones), 'bones', len(table), 'vertices', len(tri), 'triangles', 'hip ratio %.3f' % ratio)
