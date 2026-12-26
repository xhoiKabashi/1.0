"""The people on the castle: three archers with the heroes' kind of body, light enough to stand there fifty at a time.

blender -b -P Art/Hero/Defenders.py                   (from the project root; or name the ones to make after --)

Reads   Assets/StreamingAssets/Hero/Serb.bytes and its three textures: the body, face and skeleton
        Art/Flag/al.svg: the eagle on their chests
Writes  Assets/StreamingAssets/Hero/{Archer,Highlander,Veteran}.bytes and their textures

The body is thinned out, unwrapped anew and dyed. Headgear, quiver, bow, arrow and musket are made
here. The string and the arrow have bones of their own, which ArmsMan.cs draws back.
"""
import bpy, struct, sys, numpy as np
from math import cos, pi, sin
from pathlib import Path
sys.dont_write_bytecode = True
sys.path += [str(Path.cwd() / 'Art/Hero'), str(Path.cwd() / 'Art')]
import Sheet
from Sheet import STEEL, WOOD, BLACK, BRIGHT, bar, crisp, ease, machine, noise, plate, root, save, solid
from Flag import eagle

Sheet.SIZE = SIZE = 1024
FELT, RED, HIDE, LINEN = 4, 5, 6, 7
K = .00234                                      # sheet pixels to rig units, as in SerbRig.py
Y = lambda row: 988. - row
folder = root / 'Assets/StreamingAssets/Hero'
band = lambda v, a, b, s=1.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))


# --------------------------------------------------------------------- the body
class Source:
    """What HeroModel.cs reads, in the coordinates of the sheet: x to his left, y up, z forward."""
    def __init__(self, id):
        d = (folder / f'{id}.bytes').read_bytes()
        at = 0

        def raw(kind, n):
            nonlocal at
            a = np.frombuffer(d, kind, n, at)
            at += a.nbytes
            return a

        count, self.moving = raw('<i4', 2)
        self.names, self.records = [], []
        for _ in range(count):
            start = at
            n = d[at]
            self.names.append(d[at + 1:at + 1 + n].decode())
            at += 1 + n + 4 + 12 + 12 + 16
            self.records.append(d[start:at])
        nv, ni = raw('<i4', 2)
        p = raw('<f4', nv * 3).reshape(-1, 3) / K * (-1, 1, 1)
        at += nv * 28
        self.uv = raw('<f4', nv * 2).reshape(-1, 2)
        w, b = raw('<f4', nv * 4).reshape(-1, 4), raw('u1', nv * 4).reshape(-1, 4)
        tri = raw('<i4', ni).reshape(-1, 3)[:, ::-1]
        self.clips = d[at:]
        # Seams split the vertices of the file: weld them, so that nothing tears when it is thinned out.
        _, first, weld = np.unique(np.round(p, 2), axis=0, return_index=True, return_inverse=True)
        self.p, self.tri, self.corner = p[first], weld.reshape(-1)[tri], tri
        self.W = np.zeros((len(first), count))
        np.put_along_axis(self.W, b[first].astype(int), w[first], 1)
        good = (self.tri[:, 0] != self.tri[:, 1]) & (self.tri[:, 1] != self.tri[:, 2]) & (self.tri[:, 0] != self.tri[:, 2])
        self.tri, self.corner = self.tri[good], self.corner[good]

    def piece(self, name, keep, share):
        """The triangles in keep as an object with bone weights, reduced to a share of them."""
        tri, corner = self.tri[keep], self.corner[keep]
        used, new = np.unique(tri, return_inverse=True)
        p = self.p[used]
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).tolist(), [], new.reshape(-1, 3).tolist())
        me.uv_layers.new(name='Old').data.foreach_set('uv', self.uv[corner.reshape(-1)].astype(np.float32).ravel())
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        for i, bone in enumerate(self.names):
            w = self.W[used, i]
            if w.any():
                g = ob.vertex_groups.new(name=bone)
                for j in np.nonzero(w)[0]:
                    g.add([int(j)], float(w[j]), 'REPLACE')
        alone(ob)
        m = ob.modifiers.new('Reduce', 'DECIMATE')
        m.ratio, m.use_collapse_triangulate = share, True
        bpy.ops.object.modifier_apply(modifier=m.name)
        dress(ob, 0)
        return ob


def alone(ob):
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def dress(ob, part):
    """The attributes that every piece needs before they are joined."""
    me = ob.data
    n = len(me.vertices)
    for name, v in (('part', part), ('stuff', 0), ('ao', 1)):
        if name not in me.attributes:
            me.attributes.new(name, 'FLOAT', 'POINT').data.foreach_set('value', np.full(n, v, np.float32))
    if 'Old' not in me.uv_layers:
        me.uv_layers.new(name='Old')


# ---------------------------------------------------------------------- the gear
def lathe(profile, kind, wide=1., deep=1.09, z=17., n=20, wave=0.):
    """Rings round the head: (row, radius); deep and z fit them to a skull."""
    pts = []
    for row, r in profile:
        for i in range(n):
            a = 2 * pi * i / n
            q = r * (1 + wave * sin(a * 3 + row * .1))
            pts.append((q * wide * sin(a), Y(row), z + q * deep * cos(a)))
    m = len(profile)
    solid(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)], kind)


def worn(name, bone):
    ob = machine(name, np.zeros(3), 1.)
    dress(ob, 1)
    ob.vertex_groups.new(name=bone).add(list(range(len(ob.data.vertices))), 1., 'REPLACE')
    return ob


def kettle():
    """A steel war hat with a broad brim."""
    lathe([(66, 2), (68, 16), (76, 32), (90, 46), (108, 56), (124, 62), (136, 64)], STEEL)
    lathe([(134, 64), (136, 69), (142, 82), (147, 91), (150, 92), (150, 89), (147, 76), (146, 60)], STEEL)
    lathe([(125, 62), (125, 66), (135, 67.5), (136, 64)], BRIGHT)
    for s in (0, 1):                             # two ribs over the crown
        prof = [(126, 63), (108, 56), (84, 41), (68, 14), (68, -14), (84, -41), (108, -56), (126, -63)]
        for (r0, a), (r1, b) in zip(prof, prof[1:]):
            p = lambda r, q: (q, Y(r) + 1, 17) if s else (0, Y(r) + 1, 17 + q * 1.09)
            bar(p(r0, a), p(r1, b), 4, STEEL, None, 5)
    return worn('Hat', 'Head')


def felt():
    """The white felt cap of the highlands, with a dark band and the hair below it."""
    lathe([(66, 2), (67, 17), (72, 33), (83, 48), (98, 58), (116, 63), (134, 65), (147, 65), (149, 62), (147, 56)], FELT)
    return worn('Hat', 'Head')


def plume():
    """Red horsehair that falls from the point of the helmet."""
    rng = np.random.default_rng(3)
    for k in range(16):
        a, w = rng.uniform(-1, 1), rng.uniform(.8, 1.15)
        pts = [(0, Y(40), 10), (a * 9, Y(22 - 5 * w), -4), (a * 20, Y(34), -38 * w), (a * 28, Y(74 * w), -66 * w), (a * 30, Y(128 * w), -80 * w)]
        for (p, q), r in zip(zip(pts, pts[1:]), (5, 8, 8, 6)):
            bar(p, q, r, RED, {5: 8, 8: 7, 6: 1.5}[r], 5)
    return worn('Hat', 'Head')


def quiver():
    """On his back, the feathers over the right shoulder."""
    a, b = np.array([34., 500, -112]), np.array([-66., 742, -104])
    d = (b - a) / np.linalg.norm(b - a)
    bar(a, b, 22, HIDE, 29, 10)
    for t in (0, .5, .93):
        q = a + (b - a) * t
        bar(q, q + d * 12, 24.5 + 6.5 * t, BRIGHT if t else HIDE, None, 10)
    for k in range(7):
        t = k * 2.4
        q = b + np.array([cos(t) * 15, 0, sin(t) * 15]) * (k > 0)
        top = q + d * (54 + 9 * (k % 3)) + np.array([cos(t) * 7, 0, sin(t) * 7])
        bar(q, top, 2.6, WOOD, None, 4)
        way = (top - q) / np.linalg.norm(top - q)
        for flat in ((9, 0, 0), (0, 0, 9)):
            f = np.array(flat, float)
            pts = [top - way * 40, top - way * 32 + f, top + f * .7, top, top - f * .7, top - way * 32 - f]
            thin = np.cross(way, f)
            thin *= 1.1 / np.linalg.norm(thin)
            n = len(pts)
            solid([tuple(p + thin * s) for s in (-1, 1) for p in pts], [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], LINEN if k % 3 else RED)
    return worn('Quiver', 'Spine2')


# In the hand: z along the bow, y back to the string. BRACE is where the string rests.
BRACE, TIP = 70., 306.


def bow():
    curve = lambda t: 66 * abs(t) ** 1.9 - 20 * max(0, abs(t) - .82) / .18
    ts = np.linspace(-1, 1, 17)
    for a, b in zip(ts, ts[1:]):
        r = lambda t: 11 - 5.5 * abs(t)
        bar((0, curve(a), a * TIP), (0, curve(b), b * TIP), r(a), WOOD, r(b), 7, .8)
    bar((0, 1, -34), (0, 1, 34), 13, HIDE, None, 8)
    for s in (-1, 1):
        bar((0, 2, s * 38), (0, 2, s * 46), 13, BRIGHT, None, 8)
        bar((0, curve(1), s * (TIP - 6)), (0, curve(1) - 5, s * (TIP + 12)), 6.5, LINEN, 4, 6)
    wood = worn('Bow', 'Weapon')
    for s in (-1, 1):
        bar((0, curve(1) + 4, s * (TIP - 6)), (0, BRACE, 0), 2.4, LINEN, None, 4)
    line = worn('Line', 'Weapon')
    middle = [v.index for v in line.data.vertices if abs(v.co.y) < 60]
    assert middle
    line.vertex_groups['Weapon'].remove(middle)
    line.vertex_groups.new(name='String').add(middle, 1., 'REPLACE')
    bar((0, BRACE, 0), (0, BRACE - 318, 0), 3.2, WOOD, None, 5)
    bar((0, BRACE - 318, 0), (0, BRACE - 350, 0), 7, STEEL, .6, 5)
    for flat in ((9, 0), (0, 9)):
        solid([(flat[0] * a + .8 * s * (flat[0] == 0), BRACE - q, flat[1] * a + .8 * s * (flat[1] == 0)) for s in (-1, 1) for a, q in ((-1, 12), (1, 12), (1, 46), (-1, 46))],
              [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], LINEN)
    return [wood, line, worn('Shaft', 'Arrow')]


def musket():
    """z runs from the trigger to the muzzle, y up."""
    plate([(-150, -62), (-150, -8), (-60, 2), (20, 8), (330, 8), (330, -8), (40, -14), (-30, -26)], 9, WOOD, 3)
    bar((0, 16, 0), (0, 16, 418), 8, STEEL, 6, 8)
    for z in (90, 200, 318):
        bar((0, 9, z), (0, 9, z + 12), 14, BRIGHT, None, 8)
    plate([(-14, 4), (34, 4), (34, 18), (10, 34), (-6, 30)], 3, STEEL, 0, x=11)
    bar((0, -16, 22), (0, -34, 2), 3, BRIGHT, None, 5)
    return worn('Musket', 'Musket')


# --------------------------------------------------------------------- unwrapping
def unwrap(ob, density):
    alone(ob)
    me = ob.data
    if 'UV' not in me.uv_layers:
        me.uv_layers.new(name='UV')
    me.uv_layers.active = me.uv_layers['UV']
    me.uv_layers['UV'].active_render = True
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0, area_weight=.4)
    bpy.ops.object.mode_set(mode='OBJECT')
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers['UV'].data.foreach_get('uv', uv)
    t = uv.reshape(-1, 3, 2)
    a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
    flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
    me.uv_layers['UV'].data.foreach_set('uv', uv * density * np.sqrt(sum(p.area for p in me.polygons) / flat) / 2000)


def joined(pieces):
    for ob, density in pieces:
        unwrap(ob, density)
    bpy.ops.object.select_all(action='DESELECT')
    for ob, _ in pieces:
        ob.select_set(True)
    body = bpy.context.view_layer.objects.active = pieces[0][0]
    bpy.ops.object.join()
    me = body.data
    me.uv_layers.active = me.uv_layers['UV']
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.002, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    me.shade_smooth()
    crisp(me, 1)
    return body


# ---------------------------------------------------------------------- painting
def loops(me, attr, k):
    a = np.empty(len(me.loops) * k, np.float32)
    me.loops.foreach_get(attr, a)
    return a.reshape(-1, k)


def frames(me, layer):
    """Normal, tangent and sign at every corner for one UV layer."""
    me.calc_tangents(uvmap=layer)
    return np.concatenate([loops(me, 'normal', 3), loops(me, 'tangent', 3), loops(me, 'bitangent_sign', 1)], 1)


def coordinates(me, layer):
    a = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[layer].data.foreach_get('uv', a)
    return a.reshape(-1, 2)


def raster(uv, data):
    """The data of the corners, spread over the texels of their triangles."""
    uv = uv * SIZE - .5
    surf, hit = np.zeros((SIZE, SIZE, data.shape[1]), np.float32), np.zeros((SIZE, SIZE), bool)
    for t in np.arange(len(uv)).reshape(-1, 3):
        p = uv[t]
        lo = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
        hi = np.minimum(np.ceil(p.max(0)).astype(int) + 2, SIZE)
        (x0, y0), (x1, y1), (x2, y2) = p
        det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(det) < 1e-9:
            continue
        X, Y_ = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y_ - y2)) / det
        c = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y_ - y2)) / det
        k = (a > -.02) & (c > -.02) & (1 - a - c > -.02)
        surf[Y_[k], X[k]] = np.stack([a[k], c[k], (1 - a - c)[k]], 1).astype(np.float32) @ data[t]
        hit[Y_[k], X[k]] = True
    return surf[hit], hit


def picture(id, kind):
    img = bpy.data.images.load(str(folder / f'{id}{kind}.png'))
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]


def lookup(img, uv):
    h, w = img.shape[:2]
    x, y = np.clip(uv[:, 0] * w - .5, 0, w - 1.001), np.clip(uv[:, 1] * h - .5, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    u, v = (x - i)[:, None], (y - j)[:, None]
    return (img[j, i] * (1 - u) + img[j, i + 1] * u) * (1 - v) + (img[j + 1, i] * (1 - u) + img[j + 1, i + 1] * u) * v


def bird(u, v):
    """Is the point inside the eagle of the flag, in a circle of radius 1?"""
    def inside(loop):
        odd = np.zeros(len(u), bool)
        for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
            if y0 != y1:
                odd ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
        return odd
    out = np.zeros(len(u), bool)
    for outline, holes in eagle(root):
        k = inside(outline)
        for hole in holes:
            k &= ~inside(hole)
        out |= k
    return out


def paint(name, me, old):
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', vi)
    co = np.empty(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get('co', co)

    def point(n):
        a = np.empty(len(me.vertices), np.float32)
        me.attributes[n].data.foreach_get('value', a)
        return a[vi][:, None]

    q, hit = raster(coordinates(me, 'UV'), np.concatenate([co.reshape(-1, 3)[vi], frames(me, 'UV'), frames(me, 'Old'), coordinates(me, 'Old'), point('part'), point('stuff'), point('ao')], 1))
    unit = lambda v: v / np.maximum(1e-6, np.linalg.norm(v, axis=1, keepdims=True))
    P, N, T, BS = q[:, :3], unit(q[:, 3:6]), unit(q[:, 6:9]), np.sign(q[:, 9:10])
    N0, T0, S0, uv = unit(q[:, 10:13]), unit(q[:, 13:16]), np.sign(q[:, 16:17]), q[:, 17:19]
    gear, stuff, ao = q[:, 19] > .5, np.round(q[:, 20]), q[:, 21]
    x, y, z = P[:, 0], P[:, 2], -P[:, 1]
    ax, row = np.abs(x), Y(P[:, 2])
    nz = -N[:, 1]
    col, bump, mask = (lookup(a, uv) for a in old)
    mask = mask.copy()
    blot = .5 * noise(P, .11) + .3 * noise(P, .27) + .2 * noise(P, .6)
    tone = lambda r, g, b, rough=.3: np.array([r, g, b], np.float32) * (1 - rough / 2 + rough * blot)[:, None]
    lum = col @ np.array([.3, .59, .11])
    shade = lambda c, dark=.35, gain=2.6: np.array(c, np.float32) * np.clip(dark + gain * lum, .35, 1.12)[:, None]
    put = lambda k, c: np.where(k[:, None], c, col)

    # Where the clothes lie on him (see SerbPaint.py)
    arm = ~gear & (row < 372) & (ax > np.interp(row, [235, 330, 372], [107, 109, 111]))
    head = ~gear & ((row < 240) & (ax < 46) & (np.hypot(x, z) < 66) | (row < 208))
    trunk = ~gear & ~arm & ~head & (row < 692)
    leg = ~gear & ~arm & (row >= 692) & (row < 803)
    red = np.clip((col[:, 0] - col[:, 1] - .05) / .08, 0, 1) * trunk * (row < 660)
    hem = np.where(z > 0, 302 - 62 * (np.minimum(ax, 92) / 92) ** 2.2, 277 - 40 * (np.minimum(ax, 92) / 92) ** 2.2)
    collar = trunk & (row < hem + 1) & (ax < 95)
    rim = np.interp(z, [-44, 10, 50, 80], [164, 156, 149, 144.5]) + 3 * (1 - ease(0, 9, ax)) * (z > 40)
    helmet = head & (row < rim + .5)
    opened = np.maximum(ax - np.interp(row, [140, 200, 222, 236], [36.5, 37, 31, 12]), 40 - z)
    mail = head & ~helmet & (opened > 1.5) | collar | arm & (ax < 201)

    dye = {'Archer': (.74, .10, .105), 'Highlander': (.66, .085, .10), 'Veteran': (.80, .115, .10)}[name]
    col = col * (1 - red)[:, None] + shade(dye) * red[:, None]
    gilt = np.zeros(len(x), bool)
    cloth = red > .4
    if name == 'Highlander':                     # a shirt of linen, a crimson scarf and white woollen trousers
        wool = (head & ~helmet & (opened > 1.5)) | collar
        col = put(wool, shade((.52, .07, .09), .45, 1.5) * (.86 + .28 * noise(P * np.array([.3, .3, 1]), .5))[:, None])
        col = put(arm & (ax < 256), shade((.90, .86, .76), .62, .9))
        col = put(leg, shade((.88, .84, .75), .55, 2.4))
        col = put(leg & (np.abs(z - 2) < 7) & (np.abs(N[:, 0]) > .3), tone(.09, .08, .09))
        cloth |= wool | leg | arm & (ax < 256)
        mail &= ~cloth
        col = put(head & (row < rim + 9) & (row > rim - 26) & (z < 52), tone(.13, .10, .08, .6))        # his hair
        helmet[:] = False
    if name == 'Veteran':
        ribs = np.maximum(band(ax, -9, 9), band(np.abs(z - 10), -9, 9)) > .5
        gilt |= helmet & ((rim - row < 16) | ribs | (row < 72)) | trunk & (np.abs(row - hem + 5) < 5) & (ax < 95)
    gilt |= cloth & trunk & (row > 621 if name != 'Highlander' else row > 632) & (row < 647)
    gold = np.array([.86, .63, .28]) * np.clip(.5 + 1.2 * lum, .5, 1.1)[:, None]
    col = put(gilt, gold)
    # The eagle on the breast
    u, v = x / 66., (366. - row) / 60.
    k = trunk & (nz > .15) & (row < 440) & (row > 296) & (ax < 70)
    k[k] = bird(u[k], v[k])
    col = put(k, tone(.055, .045, .055, .4))

    grain = noise(P * np.array([1, 1, .07]), .5) * .6 + .4 * noise(P * np.array([1, .07, 1]), .5)
    felt_ = tone(.93, .91, .85, .14)
    for kind, c in {STEEL: tone(.66, .69, .72, .3), WOOD: np.array([.46, .27, .14]) * (.6 + .7 * grain)[:, None], BLACK: tone(.09, .08, .09), BRIGHT: tone(.84, .62, .29), FELT: felt_,
                    RED: tone(.74, .09, .09) * (.65 + .6 * noise(P * np.array([1, 1, .15]), .9))[:, None], HIDE: tone(.34, .19, .11, .5), LINEN: tone(.92, .89, .80, .15)}.items():
        col = put(gear & (stuff == kind), c)
    ao = np.where(gear, ao, mask[:, 2])
    col = col * (.72 + .28 * ao)[:, None]
    metal = np.where(gear, np.select([stuff == STEEL, stuff == BRIGHT], [.62, .6], 0.), mask[:, 0])
    gloss = np.where(gear, np.select([stuff == STEEL, stuff == BRIGHT, stuff == WOOD, stuff == HIDE], [.62, .62, .34, .38], .10), mask[:, 1])
    metal = np.where(gilt, .6, np.where(cloth | k, 0, metal))
    gloss = np.where(gilt, .62, np.where(cloth | k, .13, gloss))

    # The old relief, turned from its own tangents to the new ones
    b = bump * 2 - 1
    H = b[:, :1] * T0 + b[:, 1:2] * np.cross(N0, T0) * S0 + b[:, 2:] * N0
    flat = gear | (name == 'Highlander') & (head & (row < rim + 9) | arm & (ax < 201))
    H = unit(np.where(flat[:, None], N, H + (N - N0)))
    B = np.cross(N, T) * BS
    tangent = unit(np.stack([(H * T).sum(1), (H * B).sum(1), np.maximum(.1, (H * N).sum(1))], 1))
    save(name + 'Albedo', hit, np.clip(col, 0, 1), (.3, .25, .22))
    save(name + 'Normal', hit, tangent * .5 + .5, (.5, .5, 1))
    save(name + 'Mask', hit, np.stack([metal, gloss, ao], 1), (0, .2, 1))
    for kind in ('Normal', 'Mask'):              # they stand far away
        img = bpy.data.images[name + kind]
        img.scale(512, 512)
        img.filepath_raw = str(folder / f'{name}{kind}.png')
        img.save()


# ------------------------------------------------------------------------- export
def export(name, ob, src):
    me = ob.data
    extra = [('String', 'Weapon', (0, BRACE, 0)), ('Arrow', 'Weapon', (0, BRACE, 0)), ('Musket', None, (0, 0, 0))]
    bones = src.names + [e[0] for e in extra]
    W = np.zeros((len(me.vertices), len(bones)))
    group = {g.index: bones.index(g.name) for g in ob.vertex_groups}
    for v in me.vertices:
        for g in v.groups:
            W[v.index, group[g.group]] = g.weight
    top = np.argsort(-W, 1)[:, :4]
    tw = np.take_along_axis(W, top, 1)
    assert tw.sum(1).min() > .5, 'a loose vertex'
    tw /= tw.sum(1, keepdims=True)
    co = np.empty(len(me.vertices) * 3)
    me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    for b, _, at in extra:                       # their pieces were made in the space of the hand, at the origin
        assert (W[:, bones.index(b)] > 0).any(), b
    vi = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', vi)
    f = frames(me, 'UV')
    table = np.concatenate([vi[:, None], np.round(f[:, :3], 3), np.round(f[:, 3:6], 2), f[:, 6:], np.round(coordinates(me, 'UV'), 5)], 1)
    table, tri = np.unique(table, axis=0, return_inverse=True)
    tri = tri.reshape(-1, 3)[:, ::-1]
    v = table[:, 0].astype(int)
    turn = lambda p: np.stack([-p[..., 0], p[..., 2], -p[..., 1]], -1)
    with (folder / f'{name}.bytes').open('wb') as out:
        raw = lambda a, t: out.write(np.ascontiguousarray(a, t).tobytes())
        out.write(struct.pack('<ii', len(bones), src.moving))
        for r in src.records:
            out.write(r)
        for b, up, at in extra:
            out.write(struct.pack('<B', len(b)) + b.encode() + struct.pack('<i', bones.index(up) if up else -1))
            raw(np.array(at) * K, '<f4')
            raw(np.array(at) * K, '<f4')
            raw([0, 0, 0, 1], '<f4')
        out.write(struct.pack('<ii', len(table), tri.size))
        raw(turn(co[v]) * K, '<f4')
        raw(turn(table[:, 1:4]), '<f4')
        raw(np.concatenate([turn(table[:, 4:7]), -table[:, 7:8]], 1), '<f4')
        raw(table[:, 8:10], '<f4')
        raw(tw[v], '<f4')
        raw(top[v], 'u1')
        raw(tri, '<i4')
        out.write(src.clips)
    print(name, len(bones), 'bones', len(table), 'vertices', len(tri), 'triangles')


def make(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    old = [picture('Serb', kind) for kind in ('Albedo', 'Normal', 'Mask')]
    of = lambda *b: sum(src.W[:, src.names.index(i)] for i in b)[src.tri].mean(1)
    row, mid = Y(src.p[src.tri, 1].mean(1)), src.p[src.tri].mean(1)
    weapon, hands = of('Weapon') > .5, of('LeftHand', 'RightHand') > .5
    # The head is a piece of its own: hood, face and helmet.
    face = ~weapon & ~hands & (np.hypot(mid[:, 0], mid[:, 2]) < 70) & (row < 214)
    # Under a hat nobody sees the point of the helmet.
    bare = face & (row < {'Archer': 128, 'Highlander': 118}.get(name, 0))
    rest = ~weapon & ~hands & ~face
    pieces = [(src.piece('Body', rest, .30), 1.), (src.piece('Face', face & ~bare, .55), 2.), (src.piece('Hands', hands, .45), 1.2)]
    hat = {'Archer': kettle, 'Highlander': felt, 'Veteran': plume}[name]()
    pieces += [(hat, 1.3), (quiver(), .8), *((ob, .7) for ob in bow()), (musket(), .6)]
    ob = joined(pieces)
    paint(name, ob.data, old)
    export(name, ob, src)


src = Source('Serb')
everyone = ('Archer', 'Highlander', 'Veteran')
for one in [a for a in sys.argv if a in everyone] or everyone:
    make(one)
