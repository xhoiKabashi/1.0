"""Skënderbeu, stage 2: join his parts, unwrap them and lay the model sheet on them.

blender -b -P Art/Hero/SkenderbeuPaint.py

Reads   Library/Hero/KastriotiParts.blend and Art/Source/Skenderbeu-sheet.png
Writes  Library/Hero/Kastrioti.blend and Assets/StreamingAssets/Hero/Kastrioti{Albedo,Normal,Mask}.png

Each part takes its colours from the view that shows it best. Where the sheet hides something (behind an
arm, the hilt or the cape) the same piece is taken from his other side, or its material goes on.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *
from Soldier import Texels, finish, put, mix, band
from SkenderbeuSheet import *
import Soldier

frame(512., 988., 1548.)
Soldier.SOFT = 1024
FINE = 2            # texels of the enlarged sheet to one of its pixels
# name: number of the part, texel density
PARTS = {'Body': (0, 1.), 'Head': (1, 1.9), 'Hand': (2, 1.1), 'Cape': (3, .82), 'Sword': (4, 1.25), 'Arm': (5, 1.25), 'Shield': (6, 1.1), 'Trim': (7, 1.), 'Guard': (8, 1.35), 'Mantle': (9, .75)}


def fists():
    """Close the hands on his wrists: thumb to the front, the back of the hand outwards."""
    wrist = np.array([ARM[-1, 0], Y(ARM[-1, 1]), ARM[-1, 2]])
    elbow = np.array([ARM[2, 0], Y(ARM[2, 1]), ARM[2, 2]])
    d = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    up = np.array([0, 0, 1.]) - d * d[2]
    up /= np.linalg.norm(up)
    side = np.cross(d, up) * -1
    side = side if side[0] > 0 else -side       # outwards
    for name, s in (('Hold', 1), ('Fist', -1)):
        me = bpy.data.objects[name].data
        co = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get('co', co)
        x, z, y = co.reshape(-1, 3).T * np.array([1, -1, 1])[:, None]
        p = wrist + d * 47 + np.outer(x, side) + np.outer(y, up) + np.outer(z, d)
        p[:, 0] *= s
        me.vertices.foreach_set('co', np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).ravel())
        if np.linalg.det(np.stack([side * [s, 1, 1], up, d * [s, 1, 1]])) < 0:      # (x, y, z) of the fist
            me.flip_normals()
        me.update()


def shade_all(obs):
    """Darken what lies deep between the parts. The cape, the sword and the shield move, so they cast nothing."""
    pts, polys = [], []
    for ob in obs:
        for s in ((1, -1) if ob.name in ('Arm', 'Guard') else (1,)):
            n = len(pts)
            pts += [(v.co.x * s, v.co.y, v.co.z) for v in ob.data.vertices]
            polys += [tuple(i + n for i in p.vertices) for p in ob.data.polygons]
    tree = BVHTree.FromPolygons(pts, polys)
    rays = np.random.default_rng(4).normal(size=(22, 3))
    rays = [Vector(r / np.linalg.norm(r)) for r in rays]
    for ob in obs:
        me, dark = ob.data, []
        for v in me.vertices:
            o = v.co + v.normal * 1.5
            dark.append(sum(tree.ray_cast(o, r if r.dot(v.normal) > 0 else -r, 60)[0] is not None for r in rays) / len(rays))
        a = me.attributes['ao'].data
        own = np.array([k.value for k in a])
        a.foreach_set('value', (np.clip(1.12 - .95 * np.array(dark), .22, 1) * (.45 + .55 * own)).astype(np.float32))
    print('shaded', clock())


def join():
    bpy.ops.wm.open_mainfile(filepath=str(work / 'KastriotiParts.blend'))
    fists()
    ob = bpy.data.objects
    shade_all([ob[n] for n in ('Body', 'Head', 'Arm', 'Guard', 'Mantle', 'Trim')])
    ob['Fist'].data.materials.clear()
    parts = []
    for o in list(ob):
        number, density = PARTS['Hand' if o.name in ('Fist', 'Hold') else o.name]
        o.data.attributes.new('part', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(o.data.vertices), number, np.float32))
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        bpy.context.view_layer.objects.active = o
        me = o.data
        if o.name in ('Cape', 'Shield'):
            # A cloth and a flat face need no seams: two flat sheets.
            me.uv_layers.new(name='UV')
            co = np.array([v.co for v in me.vertices])
            flat = co[:, [0, 2]] if o.name == 'Cape' else co[:, [0, 1]]
            kind = np.array([k.value for k in me.attributes['stuff'].data])
            under = kind > .5 if o.name == 'Cape' else None
            for p in me.polygons:
                far = under[p.vertices[0]] if under is not None else p.normal.z < 0
                for i, v in zip(p.loop_indices, p.vertices):
                    me.uv_layers.active.data[i].uv = flat[v] * (.55 if far else 1) + [5000 * far, 0]
        else:
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.uv.smart_project(angle_limit=1.2, island_margin=0, area_weight=.4)
            bpy.ops.object.mode_set(mode='OBJECT')
        uv = np.empty(len(me.loops) * 2)
        me.uv_layers.active.data.foreach_get('uv', uv)
        t = uv.reshape(-1, 3, 2)
        a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]
        flat = np.abs(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]).sum() / 2
        real = sum(p.area for p in me.polygons)
        me.uv_layers.active.data.foreach_set('uv', uv * density * np.sqrt(real / flat) / 2000)
        me.uv_layers.active.name = 'UV'
        parts.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        o.select_set(True)
    body = ob['Body']
    bpy.context.view_layer.objects.active = body
    bpy.ops.object.join()
    body.name = 'Hero'
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0014, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    # The other arm and shoulder guard are mirrored and share the same texels.
    bm = bmesh.new()
    bm.from_mesh(body.data)
    kind = bm.verts.layers.float['part']
    twin = [f for f in bm.faces if round(f.verts[0][kind]) in (5, 8)]
    made = bmesh.ops.duplicate(bm, geom=list({v for f in twin for v in f.verts}) + twin)['geom']
    for v in made:
        if isinstance(v, bmesh.types.BMVert):
            v.co.x = -v.co.x
    bmesh.ops.reverse_faces(bm, faces=[f for f in made if isinstance(f, bmesh.types.BMFace)])
    bm.to_mesh(body.data)
    bm.free()
    body.data.shade_smooth()
    bpy.ops.wm.save_as_mainfile(filepath=str(work / 'Kastrioti.blend'), compress=False)
    print('joined', clock(), len(body.data.vertices), 'verts', len(body.data.polygons), 'faces')


done = work / 'Kastrioti.blend'
if done.exists() and done.stat().st_mtime > (work / 'KastriotiParts.blend').stat().st_mtime:
    bpy.ops.wm.open_mainfile(filepath=str(done))
else:
    join()
me = bpy.data.objects['Hero'].data
crisp(me, 4)
crisp(me, 6)


# --------------------------------------------------------------------- the sheet
def sheet():
    """The sheet enlarged and sharpened; the colours of the figures run on over their ink outline and the page."""
    kept = work / 'Skenderbeu-sheet.npy'
    if kept.exists():
        return np.load(kept)
    img = bpy.data.images.load(str(root / 'Art/Source/Skenderbeu-sheet.png'))
    w, h = img.size
    page = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(page)
    page = page.reshape(h, w, 4)[::-1, :, :3].copy()
    r, c = np.mgrid[0:h * FINE, 0:w * FINE].astype(np.float32)
    big = np.concatenate([cubic(page, ((c[i:i + 256] + .5) / FINE - .5).ravel(), ((r[i:i + 256] + .5) / FINE - .5).ravel()).reshape(-1, w * FINE, 3)
                          for i in range(0, h * FINE, 256)]).astype(np.float32)
    soft = big
    for _ in range(3):
        soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
    big = np.clip(big + .8 * (big - soft), 0, 1)
    # The page is pale and almost grey; the dashes between the figures are, too.
    pale = (big.min(2) > .62) & (big.max(2) - big.min(2) < .10)
    empty = np.zeros_like(pale)
    empty[0], empty[-1], empty[:, 0], empty[:, -1] = True, True, True, True
    while True:
        grown = empty | (spread(empty) & pale)
        for _ in range(12):
            grown = grown | (spread(grown) & pale)
        if (grown == empty).all():
            break
        empty = grown
    known = ~empty
    for _ in range(3):
        known = ~spread(~known)
    flat = big.copy()
    for _ in range(26):
        acc, cnt = np.zeros_like(flat), np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            f = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(flat, (dy, dx), (0, 1)) * f[..., None]
            cnt += f
        k = ~known & (cnt > 0)
        flat[k] = acc[k] / cnt[k][:, None]
        known |= k
    flat = flat.astype(np.float32)
    np.save(kept, flat)
    print('sheet', clock())
    return flat


flat = sheet()
with np.errstate(invalid='ignore'):
    t = Texels(me)
for k in ('N', 'nx', 'nz', 'nu'):
    setattr(t, k, np.nan_to_num(getattr(t, k)))
x, row, z, s, ax = t.x, t.row, t.z, -t.z, t.ax
nx, nz, nu = t.nx, t.nz, t.nu
out = nx * np.sign(x)
N = len(x)
is_ = {k: t.part == v[0] for k, v in PARTS.items()}
tone = lambda *c, rough=.35: t.tone(*c, rough=rough)
tri = lambda v, lo, hi: lo + (hi - lo) * (1 - np.abs(((v - lo) / (hi - lo)) % 2 - 1))        # to and fro between two places


class View:
    """Where each texel looks on the sheet, in its pixels, and how much of it counts."""
    def __init__(self):
        self.px, self.py, self.w = np.zeros((3, N)), np.zeros((3, N)), np.zeros((3, N))

    def set(self, i, mask, u, r, w):
        c, sign = ((PAGE['front'], 1), (PAGE['side'], 1), (PAGE['back'], -1))[i]
        for a, b in ((self.px, c + sign * u / ZOOM), (self.py, GROUND + (r - 988) / ZOOM), (self.w, np.broadcast_to(w, (N,)))):
            a[i][mask] = np.broadcast_to(b, (N,))[mask]


v = View()
FRONT, SIDE, BACK = range(3)
wf, wb = np.maximum(nz, 0) ** 2 + 1e-4, np.maximum(-nz, 0) ** 2 + 1e-4

# --------------------------------------------------------------------- his trunk
body = is_['Body']
skirt = body & (row > 500) & (tube(t, SKIRT, 2.35) > -8.5) & (row < 742) & ~((np.abs(ax - 86) < 46) & (row > 716) & (np.abs(z + 10) < 66))
trunk = body & (row <= 505)
leg = body & ~trunk & ~skirt
chest = trunk & (row < 440)
fx = x.copy()
# The beard hangs over the gorget: take what shows beside it.
fx = np.where(chest & (row < 300), np.sign(x) * np.maximum(ax, np.interp(row, [262, 290, 300], [32, 6, 0])), fx)
edge_ = np.interp(row, [285, 300, 330, 350, 372, 388, 400, 440], [72, 78, 86, 93, 103, 108, 101, 94])
fx = np.where(chest, np.sign(fx) * np.minimum(np.abs(fx), edge_ - 1), fx)
v.set(FRONT, chest, fx, row, wf + wb)
ws = ease(.45, .7, np.abs(nx)) * ease(-60, -50, s) * (1 - ease(-14, -6, s)) * ease(296, 306, row) * 30
v.set(SIDE, chest, np.minimum(s, -6), row, ws)
# The girdle and the skirt go on round him: the front is unrolled to his sides, there and back.
half = np.interp(row, [440, 505, 560, 610, 643, 650, 700, 742], [84, 88, 104, 116, 122, 110, 118, 122])
q = np.array([(440, 100, 92)] + [k[:3] for k in SKIRT], float)
wide, deep = np.interp(row, q[:, 0], q[:, 1]) + 3, np.interp(row, q[:, 0], q[:, 2]) + 3
front_z = deep * np.clip(1 - (half / wide) ** 2.35, .02, 1) ** (1 / 2.35)
on = np.maximum(0, front_z - z) + np.where(z < -20, np.maximum(0, half - ax), 0)
low = np.interp(row, [440, 505, 520, 552, 580, 610, 642, 650, 740], [30, 30, 70, 84, 91, 98, 104, 62, 62])
far = np.where((ax > half) | (z < 0), tri(half + on, low, half), ax)
girdle = trunk & (row >= 440)
climb = lambda a: np.interp(a, [0, 60, 100], [0, -3, -10])
v.set(FRONT, girdle, np.where(x > 0, far, -far), np.clip(row - climb(ax) + climb(far), 441, 516), 1)
# On his left the hilt and the strap hide the hoops; his right side is clear.
hem = lambda a: np.interp(a, [18, 60, 100, 125, 140], [738, 729, 717, 709, 701])
mine = 738 - 33 * ease(.15, 1.45, np.abs(np.arctan2(x, z)))
drop = np.where(row > 650, (hem(far) - mine) * ease(650, 690, row), 0)
v.set(FRONT, skirt, np.where(ax > 52, -far, x), row + drop, 1)

# ----------------------------------------------------------------------- his legs
lean = np.interp(row, [742, 810, 860, 890, 920], [86, 88, 93, 96, 100])
inner = np.interp(row, [742, 780, 810, 860, 890, 915, 940, 975], [56, 52, 51, 63, 74, 71, 76, 78])
outer = np.interp(row, [742, 780, 810, 860, 890, 915, 940, 960, 975], [120, 122, 125, 122, 120, 128, 132, 150, 155])
v.set(FRONT, leg, np.sign(x) * np.clip(ax, inner + 4, outer - 4), np.maximum(row, 735), np.maximum(nz, 0) ** 2 + ease(.4, .9, nu) * (z > -30) + 1e-3)
v.set(SIDE, leg, np.clip(s, np.interp(row, [735, 760, 800, 820, 860, 910, 930, 960], [-33, -34, -14, -4, 8, 10, -14, -62]), np.interp(row, [740, 780, 820, 860, 900, 930, 980], [52, 60, 70, 66, 58, 60, 64])),
      np.maximum(row, 735), np.where(row > 930, ease(.3, .6, np.abs(nx)), ease(.62, .88, np.abs(nx))) * 12)
v.set(BACK, leg, np.sign(x) * np.clip(ax, 74, 122), np.clip(row, 882, 985), np.maximum(-nz, 0) ** 2 * ease(868, 884, row) * 3)

# ----------------------------------------------------------------------- his head
head = is_['Head']
ahead = np.where((z > 38) & (ax < 32), np.maximum(nz, .25), nz)
v.set(FRONT, head, x, row, np.maximum(ahead, 0) ** 2 + 1e-4)
v.set(SIDE, head, np.minimum(s, np.interp(row, [60, 90, 98, 110, 120, 135, 160, 178, 190, 205, 206, 218, 232, 250, 290], [70, 14, 17, 25, 30, 36, 40, 37, 38, 46, 46, 0, -36, -44, -58])), row,
      ease(.5, .8, np.abs(nx)) * np.where((z > 38) & (row > 165) & (row < 232), ease(26, 36, ax), 1) * 20)
v.set(BACK, head, x, np.minimum(row, 210), np.maximum(-nz, 0) ** 2 + 1e-4)

# ------------------------------------------------------------------------ his arms
arm, guard = is_['Arm'], is_['Guard']
away = out * .77 + nu * .64
v.set(FRONT, arm, ax, row, wf)
v.set(SIDE, arm, s, row + np.interp(row, [300, 360, 400, 480], [5, 8, 24, 26]), ease(.35, .65, away) * 12)
v.set(BACK, arm, -ax * .967, row + np.interp(row, [300, 370, 480], [0, 5, 4]), wb)
v.set(FRONT, guard, ax, row, wf)
v.set(SIDE, guard, s, row, ease(.6, .84, out * .85 + nu * .35) * 12)
v.set(BACK, guard, -ax, row, wb)

# ----------------------------------------------------------------- fur and the cloak
fur = is_['Mantle']
v.set(FRONT, fur, np.sign(x) * tri(ax, 50, 78), tri(row, 224, 262), wf * (z > -40) + 1e-4)
lo = np.interp(row, [212, 240, 275, 305, 330, 360], [58, 84, 101, 106, 116, 112])
hi = np.interp(row, [212, 240, 270, 300, 340, 360], [80, 106, 118, 126, 128, 122])
v.set(SIDE, fur, tri(s, lo, hi), np.maximum(row, 218), (ease(.35, .65, np.abs(nx)) + ease(.4, .7, nu) * (s > 20)) * (s > 5) * 8)
v.set(BACK, fur, np.sign(x) * np.minimum(ax, 70), np.maximum(row, 228), np.maximum(-nz, 0) ** 2 * 4 * (ax < 82))
cape = is_['Cape'] & (t.stuff < .5)
lining = is_['Cape'] & ~cape
rim = np.interp(row, [296, 330, 400, 500, 600, 700, 800, 870], [90, 110, 134, 150, 168, 188, 206, 216])
v.set(BACK, cape, np.where((ax > 150) & (row > 620), -ax, x), np.where((ax > 66) & (row < 334), 334, row), 1)
# Over the shoulders the fur of the collar runs on into the cloak.
pelt = cape & (row < 350) & (ax > 56) & (np.abs(nx) > .5)
v.set(SIDE, pelt, tri(s, lo, hi), np.maximum(row, 218), ease(.5, .75, np.abs(nx)) * ease(56, 68, ax) * (1 - ease(325, 350, row)) * 20)
seam = ax / rim > .885
v.set(BACK, lining, np.where(seam, -ax, 0), np.maximum(row, 345), seam * 1.)
v.set(FRONT, lining, -tri(ax, 113, 139), tri(row, 425, 498), ~seam * 1.)

trim, sword, shield = is_['Trim'], is_['Sword'], is_['Shield']
v.set(FRONT, trim, x, row, (row < 320) * 1.)
off = np.maximum(0, 62 - s) * (row > 320)
v.set(SIDE, trim, s + off, row + off * .64, (row > 320) * 1.)
mounts = trim & (row > 320) & (s < 150) & (t.stuff == BRIGHT)
v.set(SIDE, mounts, tri(s * 1.4, 188, 212), tri(row + z * .3, 722, 737), 1)


def lookup(px, py, a=flat):
    return cubic(a, (px + .5) * FINE - .5, (py + .5) * FINE - .5)


# The sword and the shield are laid on from their own drawings.
S = BLADE['scale']
mid, along, edge = (np.array(BLADE[k]) for k in ('hand', 'along', 'edge'))
flat_ = [mid[i] + z / S * along[i] - x / S * edge[i] for i in (0, 1)]
facing = shield & (nu > 0) & (t.stuff != WOOD)
for i, a, b in ((0, flat_[0], SHIELD[0] - x / SHIELD[2] * .985), (1, flat_[1], SHIELD[1] - z / SHIELD[2] * .985)):
    axis = (v.px, v.py)[i]
    axis[0][sword], axis[0][shield] = a[sword], b[shield]
v.w[0][sword | shield] = 1
w = v.w / np.maximum(v.w.sum(0), 1e-9)
col = sum(lookup(v.px[i], v.py[i]) * w[i][:, None] for i in range(3)).astype(np.float32)
print('projected', clock())

# ----------------------------------------------------------- what the sheet does not show
steel_ = tone(.31, .32, .33)
dark = tone(.10, .095, .09)
brown = tone(.27, .19, .15)
gold = tone(.60, .45, .24)
crimson = tone(.24, .10, .11)
col = put(col, steel_, chest & ((z < -20) | (row < 262) | (np.hypot(ax - 58, row - 282) < 17)))
col = put(col, tone(.17, .165, .16) * (.7 + .6 * noise(t.P, .55))[:, None], body & (row < 246))
hidden = skirt & (nx * x + nz * (z + 10) < -5)
col = put(col, dark, hidden)
pants = body & (row > 640) & (row < 800) & ~skirt & ((nz < .3) & (s > 30) | (row < 727))
col = put(col, tone(.115, .12, .125), pants)
col = put(col, brown, leg & (nz < -.25) & (row > 800) & (row < 884) & (s > 38) & (np.abs(nx) < .8))
col = put(col, tone(.13, .10, .08), leg & (nu < -.6) & (row > 975))
neck = head & (row > 204) & (z < 8) & (np.hypot(ax, z + 6) < 43)
col = put(col, tone(.13, .115, .105) * (.7 + .6 * noise(t.P, .55))[:, None], neck)
under = head & (nu < -.55) & ((row < 176) | (z < 20))
col = put(col, col * .5, under)
col = put(col, col * .45 + dark * .3, (arm | guard) & (nu < -.55) & (away < -.2))
col = np.where((cape & (nu < -.5))[:, None], col * .8, col)
col = np.where((lining & ~seam)[:, None], np.clip(col * np.array([1.15, 1, 1]), 0, 1), col)

hand = is_['Hand']
skin = tone(.70, .47, .37, rough=.25) * (1 - (1 - ease(.45, .95, t.AO))[:, None] * np.array([.35, .48, .52]))
col = put(col, put(tone(.235, .175, .145), skin, t.raw > .5), hand)
back_ = shield & ~facing
col = put(col, put(tone(.30, .20, .13) * (.75 + .4 * np.abs(np.sin(x * .11)))[:, None], tone(.42, .32, .18), t.stuff == BRIGHT), back_)
col = np.maximum(col, 0)

# ---------------------------------------------------------------------- materials
# His face: below the rim of the helmet and before the cheek guards
brim = np.interp(z, [-42, 60], [178, 162]) + 4 * (1 - ease(0, 10, ax)) * (z > 30)
face = head & (row > brim) & ((s < np.interp(row, [166, 183, 197, 212, 234], [-20, -20, -33, -29, -37])) & (ax < 45) | (row > 236))
high, small = col.max(1), col.min(1)
sat = (high - small) / (high + .02)
yellow = (col[:, 0] - col[:, 2] > .13) & (col[:, 1] > col[:, 2] * 1.18) & (col[:, 1] > col[:, 0] * .62)
grey = sat < .24
mail = (arm & (row > 325) & (row < 445) & grey & (ax < 226)) | (body & (row < 246)) | neck
harness = (chest | (skirt & (row < 648)) | (leg & ~pants) | arm | guard | (head & ~face) | girdle)
gilt = yellow & (harness | trim | sword | facing | (skirt & (ax < 62)))
steel = grey & harness & ~mail & (high > .10)
steel |= sword & (t.stuff == STEEL)
blade = sword & (t.stuff == STEEL)
flesh = (face & (row < 232) & (sat > .28)) | (hand & (t.raw > .5))
furry = fur | (pelt & (sat < .42)) | (cape & (sat < .42) & ((ax / rim > .88) | (row > 838))) | (lining & seam)
col = np.where((sword & (t.stuff == STEEL))[:, None], np.clip(col * 1.06, 0, 1), col)
metal = np.where(gilt, .62, np.where(steel, .50, np.where(mail, .30, 0.)))
metal = np.where(blade, .72, metal)
gloss = np.where(gilt, .56, np.where(steel, .54, np.where(mail, .42, np.where(flesh, .34, .16))))
gloss = np.where(blade, .74, np.where(facing & ~gilt, .34, gloss))
# Paint on metal: a steel drawn dark reflects little in the game, so it is laid on brighter.
gain = np.where(gilt, 1.75, np.where(steel, 1.85, np.where(mail, 1.6, np.where(flesh, 1.18, 1.12))))
gain = np.where(blade, 1.35, gain)

# Relief from the light and the dark of the drawing: engraving, feathers, rings, folds and fur
soft = flat @ np.array([.3, .59, .11], np.float32)
for _ in range(3):
    soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
gy, gx = np.gradient(soft)
slope = np.stack([gx, gy], 2)
X, U, D = np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])
tilt = 0
for i, across in enumerate((X, D, -X)):
    e = lookup(v.px[i], v.py[i], slope + .5) - .5
    if i == 0:                      # mirrored pieces
        flip = np.where(body & (np.sign(v.px[0] - PAGE['front']) != np.sign(x)) & (ax > 40), -1., 1.)[:, None]
        e = e * np.concatenate([flip, np.ones_like(flip)], 1)
    tilt = tilt + (e[:, :1] * across - e[:, 1:] * U) * w[i][:, None]
arm_side = (arm | guard) & (x < 0)
tilt = np.where(arm_side[:, None], tilt * np.array([-1, 1, 1]), tilt)
tilt = tilt * np.where(hand | sword | shield | hidden, 0, np.where(mail, 5.5, np.where(gilt, 4.5, np.where(flesh, 1.6, np.where(furry, 4., 3.)))))[:, None]
finish('Kastrioti', t, col, tilt, metal, gloss, gain, np.where(sword | steel | gilt | flesh, .04, .2))
