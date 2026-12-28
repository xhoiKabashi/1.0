"""The sniper who comes between the waves, stage 1: build his body, gear and rifle.

blender -b -P Art/Hero/SniperSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Sniper-sheet.jpg
Writes  Library/Hero/SniperParts.blend

He wears a jacket with a hood and leaves on the shoulders, a plate carrier with a pack, goggles and
a headset. His rifle has a scope, a folded bipod and a chassis in the colours of his clothes.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
from UckSculpt import closed, flip, kind, many

# The materials of the pieces, for SniperPaint.py
CLOTH, DARK, LEAF, LENS = 0, 1, 2, 3


def half(t):
    """An outline that is the same on both sides of the middle."""
    return [(r, CX - w, CX + w) for r, w in t]


# In the side view a place z in front of the middle lies in the column CZ - z.
deep = lambda t: [(r, CZ - ahead, CZ + behind) for r, ahead, behind in t]

# -------------------------------------------------------------------------- body
g = Grid((-312, -118, -4), (312, 118, 836), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front = ease(-6, 14, g.z)
turn = np.arctan2(g.x, g.z)
COAT = half([(180, 44), (190, 62), (204, 86), (220, 98), (250, 102), (300, 101), (380, 97), (430, 98), (470, 106), (500, 109)])
COAT_Z = deep([(180, 34, 40), (190, 42, 46), (204, 48, 52), (220, 52, 56), (250, 56, 60), (300, 59, 60), (380, 58, 58), (430, 58, 60), (470, 62, 70), (500, 65, 77)])
coat = hull(g, COAT, COAT_Z, 2.35)
relief = 1.8 * np.sin(turn * 9 + 1.4 * np.sin(row * .03)) * box(row, 416, 442, 8) + 1.6 * front * box(g.x, -5, 5, 1.5)
relief = np.maximum(relief, 6 * box(row, 443, 486, 1.5))                         # the belt and its buckle
relief = relief + 3 * box(g.x, -22, 22, 1.5) * box(row, 446, 483, 1.5) * front
coat = clip(coat - relief, g, 188, 492, 4)

# The hood lies open round his neck and hangs down behind
hood = chain(g, [((0, Y(226), 44), 9), ((44, Y(206), 34), 15), ((66, Y(186), 4), 19), ((54, Y(178), -40), 22), ((0, Y(180), -64), 25)], 8)
hood = smin(hood, chain(g, [((0, Y(226), 44), 9), ((-44, Y(206), 34), 15), ((-66, Y(186), 4), 19), ((-54, Y(178), -40), 22), ((0, Y(180), -64), 25)], 8), 6)
hood = smin(hood, ball(g, (0, Y(196), -66), (62, 34, 26)), 14)
hood = hood - 1.5 * np.sin(turn * 7 + row * .11)
hood = smax(hood, -ball(g, (0, Y(158), 2), (47, 34, 46)), 5)
neck = rod(g, (0, Y(220), 2), (0, Y(150), 6), 39, 34) - .8 * np.sin(row * .5)
body = np.minimum(smin(coat, hood, 6), neck)

SEAT = half([(470, 100), (520, 106), (600, 110), (640, 110)])
SEAT_Z = deep([(470, 58, 66), (520, 65, 76), (560, 65, 70), (640, 58, 56)])
seat = clip(hull(g, SEAT, SEAT_Z, 2.3) + 24 * ease(548, 592, row) ** 1.4, g, 474, 596, 8)
leg_of = lambda t: [(r, CX - b, CX - a) for r, a, b in t]                       # from the middle to the inside and the outside
LEG = leg_of([(550, 0, 117), (600, 8, 121), (650, 22, 121), (676, 33, 116), (700, 38, 113), (740, 43, 113), (780, 43, 120), (812, 43, 125), (850, 49, 128), (866, 52, 124), (880, 62, 118)])
LEG_Z = deep([(550, 66, 72), (600, 62, 60), (650, 54, 54), (676, 47, 52), (700, 34, 44), (740, 28, 50), (780, 20, 64), (812, 17, 70), (850, 14, 73), (866, 10, 70), (880, 2, 64)])
BOOT = leg_of([(866, 65, 119), (890, 66, 118), (920, 65, 118), (962, 66, 122)])
BOOT_Z = deep([(866, 5, 62), (890, 4, 61), (920, 16, 61), (962, 20, 64)])
legs = None
for s in (1, -1):
    leg = hull(g, flip(LEG, s), LEG_Z, 2.2)
    swell = 2.6 * np.sin(row * .15 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 785, 866, 10)
    swell = swell + 1.6 * np.sin(row * .10 + turn * 3) * box(row, 560, 670, 14)
    out = ease(84, 98, g.x * s)                 # the large pocket on the thigh and the small one below the knee
    if s > 0:
        swell = swell + out * box(g.z, -40, 38, 2) * np.maximum(6 * box(row, 556, 652, 2.5), 8.5 * box(row, 553, 580, 1.5))
    swell = swell + out * box(g.z, -52, -8, 2) * np.maximum(5 * box(row, 788, 846, 2.5), 7 * box(row, 785, 802, 1.5))
    u = g.x * s - 78                            # pocket on the front of the thigh
    swell = swell + (s > 0) * front * box(u, -32, 24, 2) * np.maximum(2.5 * box(row, 580, 646, 2), 4 * box(row, 575, 600, 1.5))
    swell = np.maximum(swell, 5 * box(row - .06 * g.x * s, 657, 682, 2))         # the knee pads and what holds them
    swell = np.maximum(swell, 4 * box(row + .10 * g.z, 734, 748, 1.5))
    q = 1 - ((g.x * s - 78) / 38) ** 4 - ((row - 728) / 46) ** 4
    swell = np.maximum(swell, front * 17 * np.clip(q * 1.6, 0, 1) ** .5)
    if s < 0:                                   # two straps of the holster
        swell = np.maximum(swell, 3.6 * np.maximum(box(row - .16 * g.x, 556, 577, 1.5), box(row - .16 * g.x, 608, 627, 1.5)))
    leg = clip(leg - swell, g, 545, 880, 4)
    shaft = hull(g, flip(BOOT, s), BOOT_Z, 2.15)
    laces = front * box(g.x * s - 90, -13, 13, 2)
    shaft = clip(shaft + 1.4 * np.sin(row * .55) * laces * box(row, 884, 940, 3), g, 864, 966, 2)
    shoe, welt = foot(g, s, 91, -18, 16, 1.02)
    legs = np.minimum(np.minimum(np.minimum(leg, smin(shaft, shoe, 6)), welt), 99 if legs is None else legs)
body = np.minimum(body, smin(seat, legs, 6))
print('legs', clock())

limb = Limb('Sniper')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
bend, cuff = limb.s[ELBOW], limb.s[-2]
around = np.arctan2(ahead, across)
arm = np.sqrt(across ** 2 + ahead ** 2) - rad - 1.7 * folds(s, around, bend, cuff) - 2.6 * box(s, cuff - 30, cuff + 9, 1.2)
arm = arm - 2.5 * box(s, bend - 26, bend + 44, 3) * box(ahead, -70, 2, 6) * (g.z < -6)       # the patch on the elbow
arm = smax(smax(arm, s - cuff, 2), -22 - s, 12)
arm = smax(arm, -smax(np.sqrt(across ** 2 + ahead ** 2) - rad + 5, cuff - 12 - s, 2), 1.5)
body = smin(body, arm, 12)

# Leaves in rows over the shoulders, like tiles; the tips stand off.
rng = np.random.default_rng(5)
leaves = np.full(g.shape, 99., np.float32)
lx, ly, lz, lr = (np.array([np.interp(t, limb.s, v) for t in np.arange(-14, 92, 1.)]) for v in (*limb.p.T, limb.r))
for i, along in enumerate(np.arange(-14, 74, 11)):
    k = int(along + 14)
    count = 9
    for j in range(count):
        a = np.radians(-118 + 236 * (j + .5 * (i % 2)) / (count - 1)) + rng.uniform(-.08, .08)
        away = np.array([.70 * np.cos(a), .71 * np.cos(a), np.sin(a)])
        base = np.array([lx[k], ly[k], lz[k]]) + away * (lr[k] - 1)
        way = np.array([.74, -.66, 0.]) + away * rng.uniform(.22, .60) + np.array([0, -.25, rng.uniform(-.35, .35)])
        way /= np.linalg.norm(way)
        long = rng.uniform(28, 42)
        for side_ in (1, -1):
            place = lambda t: (base + way * long * t) * (side_, 1, 1)
            ends = np.stack([place(0), place(1)])
            lo = np.floor(((ends * (1, 1, -1))[:, [0, 2, 1]].min(0) - 14 - g.lo) / g.h).astype(int).clip(0)       # only the room round this leaf
            hi = np.ceil(((ends * (1, 1, -1))[:, [0, 2, 1]].max(0) + 14 - g.lo) / g.h).astype(int)
            here = tuple(slice(a, b) for a, b in zip(lo, hi))
            q = Grid(g.lo, g.lo, g.h)
            q.x, q.y, q.z = g.x[here[0]], g.y[:, :, here[2]], g.z[:, here[1]]
            f = chain(q, [(tuple(place(0)), 2.2), (tuple(place(.45)), 6.8), (tuple(place(1)), 1.4)], 2)
            leaves[here] = np.minimum(leaves[here], f)
print('leaves', clock())
whole = np.minimum(body, leaves)
body_ob = g.mesh(whole, 'Body', 1, 17000)
co = np.array([(v.co.x, v.co.z, -v.co.y) for v in body_ob.data.vertices])
i = np.clip(np.round((np.stack([co[:, 0], -co[:, 2], co[:, 1]], 1) - g.lo) / g.h).astype(int), 0, np.array(g.shape) - 1)
leafy = np.broadcast_to(leaves, g.shape)[i[:, 0], i[:, 1], i[:, 2]] < np.broadcast_to(body, g.shape)[i[:, 0], i[:, 1], i[:, 2]] - .5
body_ob.data.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', (leafy * LEAF).astype(np.float32))
del body, leaves, whole, legs, arm, coat, hood

# -------------------------------------------------------------------------- head
h = Grid((-82, -88, 776), (82, 66, 962), .9)
hr, hx = FLOOR - h.y, np.abs(h.x)
HEAD_F = half([(42, 8), (44, 20), (50, 31), (60, 40), (74, 45), (92, 46), (112, 45.5), (132, 43), (150, 39), (166, 31), (176, 20), (182, 8)])
HEAD_Z = deep([(42, -2, 12), (44, 12, 22), (50, 28, 34), (60, 44, 42), (74, 55, 47), (92, 61, 48), (112, 62, 46), (132, 63, 41), (150, 60, 36), (166, 54, 30), (176, 46, 20), (182, 36, 6)])
head = hull(h, HEAD_F, HEAD_Z, 2.15)
head = smin(head, chain(h, [((0, Y(112), 59), 4), ((0, Y(124), 64), 5.5), ((0, Y(132), 66), 7)], 3), 6)
head = smin(head, chain(h, [((-11, Y(150), 58), 4), ((0, Y(150), 60), 5), ((11, Y(150), 58), 4)], 3), 6)
head = smin(head, rod(h, (0, Y(212), 2), (0, Y(150), 6), 37, 33), 6)
head = head - .5 * box(hx, 24, 26, .8) * (hr < 92) - .9 * box(hr, 89, 93, .8)
# Goggles on a strap; the lens lies a little inside its frame.
oval = lambda a, b, c: ((hx / a) ** 2.3 + (np.abs(h.z - c) / b) ** 2.3) ** (1 / 2.3)
way = (oval(47, 67, 0) - 1) * 47
low = np.interp(hx, [0, 6, 14, 24, 40, 46], [113, 116, 128, 133, 131, 124])
high = np.interp(hx, [0, 30, 46], [96, 96, 101])
frame_ = smax(smax(way - 7, high - hr, 2), smax(hr - low, 8 - h.z, 2), 2)
lens = smax(smax(smax(way - 5.5, high + 6 - hr, 1.5), smax(hr - low + 6, hx - 40, 1.5), 1), 8 - h.z, 1)
frame_ = smax(frame_, -smax(way - 40, -np.minimum(np.minimum(hr - high - 5, low - 5 - hr), 41 - hx), 1), 1)
strap = smax((oval(48, 53, 4) - 1) * 48 - .5, np.abs(hr - 107) - 9, 1.5)
# The headset: a band over the head, two cups and a microphone at his mouth
band_ = smax(np.abs(np.sqrt((h.x / 1.0) ** 2 + ((hr - 92) * 1.0) ** 2) - 53.5) - 2.6, np.maximum(np.abs(h.z - 2) - 9, hr - 98), 1.5)
cups = many([slab([(h.x - s * 54, 10), (hr - 118 + .10 * (h.z - 2), 27), (h.z - 2 + .14 * (hr - 118), 19)], 8) for s in (1, -1)])
cups = np.minimum(cups, many([slab([(h.x - s * 63, 4), (hr - 124, 15), (h.z - 2, 11)], 3) for s in (1, -1)]))
mic = chain(h, [((58, Y(138), 14), 2.2), ((52, Y(152), 34), 2.0), ((38, Y(158), 54), 2.0), ((24, Y(157), 66), 2.2)], 1)
mic = np.minimum(mic, chain(h, [((24, Y(157), 67), 5.6), ((13, Y(155), 70), 5.2)], 1))
parts = [head, frame_, lens, strap, band_, cups, mic]
head_ob = h.mesh(smax(many(parts), hr - 208, 2), 'Head', 1, 11000, (2.2, 6))
co = np.array([(v.co.x, v.co.y, v.co.z) for v in head_ob.data.vertices])
i = np.clip(np.round((co - h.lo) / h.h).astype(int), 0, np.array(h.shape) - 1)
near = np.stack([np.broadcast_to(p, h.shape)[i[:, 0], i[:, 1], i[:, 2]] for p in parts], 1).argmin(1)
# 0 his hood of thin cloth, 1 the frame, 2 the lens, 3 the strap, 4 the band, 5 the cups, 6 the microphone
head_ob.data.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', near.astype(np.float32))

# ------------------------------------------------------- plate carrier, pouches, pack
e = Grid((-138, -124, 552), (138, 152, 838), 1.6)
row, ax = FLOOR - e.y, np.abs(e.x)
front, back = ease(-4, 10, e.z), 1 - ease(-10, 4, e.z)
base = hull(e, COAT, COAT_Z, 2.35)
shell = lambda off, area: smax(smax(base - off, area, 2), -(base + 3), 1)
sides = np.interp(row, [240, 262, 300, 322], [56, 66, 82, 130])
webbing = 1.5 * np.maximum.reduce([box(row, a, a + 10, 1) for a in range(256, 412, 19)])
plate_ = np.maximum(ax - sides, np.maximum((238 - 8 * back) - row, row - 414))
strap = np.maximum(np.abs(ax - np.interp(row, [190, 262], [74, 62])) - 17, np.maximum(188 - row, row - 270))


def pocket(x, row_, z, yaw, u_, v_, d_, flap=.34, r=4):
    """A pouch with its flap; z is the place of its middle."""
    u, v, d = turned(e, (x, Y(row_), z), yaw)
    return many([slab([(u, u_), (v, v_), (d, d_)], r), slab([(u, u_ + 1.5), (v - v_ * (1 - flap), v_ * flap + 1), (d - .5, d_ + 1.6)], 3)])


cloth = [shell(11 + webbing, plate_), shell(13, strap)]
dark = []
for x in (-44, 0, 43):                          # three magazines in their pouches
    u, v, d = turned(e, (x, Y(376), 88), x * .12)
    ribs = 1.2 * np.maximum.reduce([box(v, a, a + 9, 1) for a in (-28, -10, 8)])
    cloth.append(slab([(u, 20 + ribs), (v, 36), (d, 13 + ribs)], 4))
    u, v, d = turned(e, (x - 2, Y(334), 88), x * .12, 7)
    dark.append(slab([(u, 15), (v, 21), (d, 8)], 2.5))
cloth.append(pocket(-101, 374, 26, -52, 21, 37, 17))                              # a bag on his right, the radio on his left
u, v, d = turned(e, (97, Y(384), 28), 52)
cloth.append(slab([(u, 21), (v, 27), (d, 15)], 4))
dark += [slab([(u, 17), (v - 27, 22), (d, 11)], 3), chain(e, [((93, Y(340), 30), 3), ((94, Y(286), 30), 1.6)], 1), chain(e, [((104, Y(340), 24), 3.4), ((104, Y(316), 24), 3.4)], 1)]
u, v, d = turned(e, (41, Y(275), 78), 8)
dark += [slab([(u, 12.5), (v, 24), (d, 6)], 3)]
for x, r_, lean in ((66, 236, 12), (73, 206, 16)):
    u, v, d = turned(e, (x, Y(r_), 58 - (236 - r_) * .5), 14, -lean)
    dark.append(slab([(u, 13), (v, 13), (d, 6)], 2.5))
dark.append(chain(e, [((82, Y(236), 48), 2.8), ((90, Y(196), 44), 2.4), ((97, Y(161), 42), 2.2)], 1))
# The pack: a large bag, a smaller one on it, both with rows of tape
u, v, d = turned(e, (0, Y(320), -88), 180)
tape = 1.6 * np.maximum.reduce([box(v, a, a + 10, 1) for a in range(-78, 6, 18)]) * box(u, -44, 44, 2)
cloth += [slab([(u, 54), (v, 96), (d, 28)], 14), slab([(u, 47), (v + 42, 51), (d - 28, 22 + tape)], 9), slab([(u, 49), (v - 54, 34), (d - 22, 17)], 11),
          chain(e, [((-19, Y(224), -96), 4), ((-15, Y(214), -98), 4.5), ((15, Y(214), -98), 4.5), ((19, Y(224), -96), 4)], 2)]
cloth += [np.maximum(np.abs(np.abs(e.x) - 60) - 6, np.maximum(np.maximum(200 - row, row - 300), np.maximum(e.z + 40, -e.z - 72)))]
vest = e.mesh(np.minimum(many(cloth), many(dark)), 'Vest', 1, 13000, (3, 8))


def label(ob, grid, light, dark_):
    """Tell the painter which of two materials is nearer."""
    co = np.array([(v.co.x, v.co.y, v.co.z) for v in ob.data.vertices])
    i = np.clip(np.round((co - grid.lo) / grid.h).astype(int), 0, np.array(grid.shape) - 1)
    a, b = (np.broadcast_to(f, grid.shape)[i[:, 0], i[:, 1], i[:, 2]] for f in (light, dark_))
    ob.data.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', (b < a).astype(np.float32) * DARK)


label(vest, e, many(cloth), many(dark))

# -------------------------------------------------------------------- belt and thigh
e = Grid((-150, -80, 470), (150, 100, 566), 1.6)
row = FLOOR - e.y
bags = [pocket(108, 466, 32, 58, 20, 34, 15), pocket(116, 466, -12, 90, 19, 33, 13), pocket(94, 467, -58, 132, 27, 35, 16),
        pocket(-88, 464, 46, -38, 24, 24, 9), pocket(-104, 464, -40, -122, 20, 24, 10), pocket(-60, 464, -74, -158, 10, 22, 10)]
gear = kind(e.mesh(many(bags), 'Gear', 1, 3600, (3, 8)), CLOTH)
e = Grid((-156, -34, 344), (-96, 44, 490), 1.4)
row = FLOOR - e.y
shell_ = many([slab([(e.x + 132, 12), (row - 594, 40), (e.z - 2, 17 - .06 * np.maximum(0, row - 594))], 4), slab([(e.x + 113, 9), (row - 594, 42), (e.z - 2, 22)], 3)])
pistol = many([slab([(e.x + 132, 9), (row - 542, 19), (e.z - 8 - .3 * (row - 542), 9)], 3), slab([(e.x + 132, 7), (row - 560, 12), (e.z - 2, 13)], 2)])
holster = e.mesh(np.minimum(shell_, pistol), 'Holster', 1, 1100, (3, 8))
label(holster, e, shell_, pistol)


# -------------------------------------------------------------------------- his rifle
def rifle():
    """In millimetres: z runs to the muzzle, y up; the bore lies on y = 0. WOOD marks the parts in camouflage."""
    # The points are read off the drawing: columns and rows of the enlarged picture of the rifle.
    at = lambda *p: [((1290 - c) * .695, (r - 313) * .695) for c, r in p]
    z = lambda c: (1290 - c) * .695
    bar((0, 0, z(1000)), (0, 0, z(108)), 11.5, STEEL, 10.5, 16)
    bar((0, 0, z(142)), (0, 0, z(112)), 15, STEEL, None, 16)
    plate(at((112, 292), (112, 334), (30, 336), (27, 330), (27, 296), (30, 291)), 14, STEEL, 3, 2)           # the brake
    for c in (92, 64, 42):
        plate(at((c, 304), (c, 322), (c - 12, 322), (c - 12, 304)), 14.6, BLACK, .3)
    plate(at((415, 276), (415, 360), (424, 368), (912, 368), (912, 262), (838, 262), (806, 272), (424, 270)), 24, WOOD, 7, 2)
    for c in (440, 520, 680, 770):
        for r in (296, 338):
            plate(at((c, r - 7), (c, r + 7), (c + 56, r + 7), (c + 56, r - 7)), 24.7, BLACK, .3)
    plate(at((424, 366), (424, 377), (1180, 377), (1180, 366)), 11, STEEL, 1)                                 # the rail
    for c in range(436, 940, 24):
        plate(at((c, 375), (c, 382), (c + 12, 382), (c + 12, 375)), 11, STEEL, .5)
    for a, b in ((600, 680), (680, 640), (690, 765)):                                                         # tape round the fore-end
        plate(at((a, 266), (a + 34, 266), (b + 34, 371), (b, 371)), 25.6, WOOD, 1)
    plate(at((910, 300), (910, 364), (1180, 364), (1250, 340), (1250, 300)), 19, STEEL, 4, 2)                 # receiver and bolt
    plate(at((968, 318), (968, 340), (1106, 340), (1106, 318)), 19.8, BLACK, .5)
    plate(at((955, 200), (955, 268), (930, 276), (930, 306), (1290, 306), (1330, 300), (1330, 268), (1284, 256), (1268, 238), (1112, 238), (1104, 186)), 20, WOOD, 3, 2)
    bar((-16, (300 - 313) * .695, z(1200)), (-44, (272 - 313) * .695, z(1196)), 5, STEEL, 4.4, 10)
    bar((-44, (272 - 313) * .695, z(1196)), (-50, (262 - 313) * .695, z(1194)), 9, STEEL, 8, 10)
    plate(at((960, 92), (962, 200), (1096, 196), (1092, 78)), 13, STEEL, 3, 2)                                # magazine
    for c in (985, 1035):
        plate(at((c, 100), (c, 188), (c + 14, 188), (c + 14, 98)), 14, STEEL, .6)
    plate(at((1214, 190), (1232, 160), (1228, 140), (1246, 112), (1262, 66), (1345, 98), (1328, 150), (1290, 214), (1284, 250), (1230, 240)), 15, STEEL, 5, 3)
    for a, b in (((1112, 200), (1126, 180)), ((1126, 180), (1200, 180)), ((1200, 180), (1218, 206))):
        (z0, y0), (z1, y1) = at(a, b)
        bar((0, y0, z0), (0, y1, z1), 3.4, STEEL, None, 8)
    (z0, y0), (z1, y1) = at((1172, 238), (1180, 200))
    bar((0, y0, z0), (0, y1, z1), 3, BRIGHT, None, 8)
    # The stock: a tube, the rest for the cheek, the butt with its opening
    plate(at((1290, 262), (1290, 308), (1420, 312), (1440, 300), (1440, 262)), 14, WOOD, 4, 2)
    plate(at((1324, 252), (1324, 316), (1360, 316), (1360, 252)), 16, STEEL, 2)
    plate(at((1420, 262), (1420, 292), (1590, 292), (1590, 250), (1460, 250)), 13, WOOD, 3, 2)
    plate(at((1410, 340), (1412, 354), (1592, 354), (1596, 326), (1572, 262), (1480, 258), (1452, 300)), 18, WOOD, 5, 2)
    plate(at((1440, 212), (1420, 258), (1600, 258), (1600, 238), (1570, 236), (1570, 212)), 13, WOOD, 3, 2)
    plate(at((1572, 130), (1568, 160), (1540, 214), (1572, 236), (1604, 172), (1636, 172), (1636, 130)), 13, WOOD, 3, 2)
    plate(at((1606, 170), (1606, 322), (1636, 324), (1636, 170)), 13, WOOD, 2)
    plate(at((1632, 122), (1632, 324), (1676, 328), (1685, 300), (1676, 220), (1684, 126)), 17, BLACK, 5, 2)
    # The scope on its two rings
    y = (430 - 313) * .695
    for a, b, r0, r1, k in ((765, 800, 31, 31, STEEL), (800, 870, 30, 28, WOOD), (870, 940, 28, 18, WOOD), (940, 1160, 18, 18, WOOD), (1160, 1205, 24, 24, STEEL), (1205, 1270, 23, 25, WOOD), (1270, 1296, 25, 25, STEEL)):
        bar((0, y, z(a)), (0, y, z(b)), r0, k, r1, 20)
    bar((0, y, z(764.6)), (0, y, z(764)), 26, BRIGHT, None, 20)
    for c in (957, 1090):
        plate(at((c, 372), (c, 462), (c + 40, 462), (c + 40, 372)), 20, STEEL, 4, 2)
    bar((0, y, z(1041)), (0, y + 46, z(1041)), 17, STEEL, 15, 14)
    bar((0, y, z(1041)), (-36, y, z(1041)), 15, STEEL, 14, 14)
    # The bipod, folded forward
    plate(at((490, 200), (500, 262), (572, 262), (580, 246), (560, 190), (516, 188)), 15, STEEL, 3, 2)
    for s in (-1, 1):
        bar((s * 13, (222 - 313) * .695, z(520)), (s * 17, (222 - 313) * .695, z(300)), 7, STEEL, 6, 10)
        bar((s * 17, (222 - 313) * .695, z(300)), (s * 18, (222 - 313) * .695, z(244)), 10, BLACK, 13, 10)
    (hz, hy), = at((1284, 158))
    return machine('Rifle', np.array([0, hy, hz]), .55)


fist, hold = closed('Fist', 9.5, True), closed('Hold', 14, False)
for hand in (fist, hold):
    for v in hand.data.vertices:
        v.co *= .92
keep('Sniper', dict(Body=body_ob, Head=head_ob, Vest=vest, Gear=gear, Holster=holster, Fist=fist, Hold=hold, Rifle=rifle()))
print('done', clock())
