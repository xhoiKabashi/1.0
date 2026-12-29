"""The defenders on the castle, stage 1: the archer, and the rifleman he becomes when he is given a gun.

blender -b -P Art/Hero/WallSculpt.py               (from the project root; or name one after --: Archer, Rifleman)

Reads   nothing; the measurements were taken from Art/Source/Archer-sheet.jpg and Rifleman-sheet.jpg
Writes  Library/Hero/{Archer,Rifleman}Parts.blend

Both have the same build and the same skeleton, because ArmsMan.cs puts one body in the place of the
other. The archer: felt cap, white vest, crossed straps with a disc, leather on one shoulder, bracers and
a quiver. The rifleman: a cloth round the cap, red vest, two bandoliers and a pistol in his sash.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
from UckSculpt import closed, flip, kind, many, relief

BONE, CORD = 4, 5                       # two more materials beside those of Sheet.py
EVERYONE = ('Archer', 'Rifleman')

# Everything is measured on the archer. The rifleman's sash, crotch and boots lie a little lower.
SHIFT = {'Archer': ([0, 988], [0, 988]), 'Rifleman': ([0, 300, 433, 512, 597, 779, 900, 988], [0, 295, 408, 488, 585, 767, 893, 988])}
# Row, half the width, how far to the front and to the back
TRUNK = [(176, 34, 30, 34), (190, 60, 38, 44), (204, 92, 48, 52), (222, 101, 60, 58), (250, 102, 70, 62), (300, 101, 80, 62), (350, 99, 84, 60), (400, 95, 86, 57), (450, 93, 84, 56), (500, 96, 80, 60)]
SEAT = [(470, 95, 78, 58), (500, 103, 82, 64), (530, 110, 82, 70), (560, 114, 76, 69), (640, 116, 64, 58)]
LEG = [(540, 0, 114, 80, 71), (585, 0, 119, 73, 62), (620, 7, 121, 67, 57), (650, 14, 122, 61, 53), (700, 25, 119, 51, 52), (735, 34, 122, 46, 58), (752, 39, 121, 38, 60), (766, 47, 114, 24, 56), (776, 52, 108, 16, 50)]
BOOT = [(764, 47, 124, 20, 60), (800, 49, 123, 18, 62), (850, 56, 120, 12, 58), (900, 63, 118, 9, 53), (930, 64, 117, 9, 53), (964, 64, 118, 14, 55)]


def sweep(g, table, n, s=0):
    """A hull from one table; s: which leg, or 0 for a shape that is the same on both sides."""
    if s:
        f, z = flip([(r, CX - b, CX - a) for r, a, b, *_ in table], s), [(r, CZ - q, CZ + w) for r, _, _, q, w in table]
    else:
        f, z = [(r, CX - a, CX + a) for r, a, *_ in table], [(r, CZ - q, CZ + w) for r, _, q, w in table]
    return hull(g, f, z, n)


class Bent:
    """A grid seen with the rows of the archer."""
    def __init__(self, g, who):
        self.x, self.z, self.h = g.x, g.z, g.h
        self.y = FLOOR - np.interp(FLOOR - g.y, *SHIFT[who]).astype(np.float32)


def line(x, row, a, b):
    """The distance from a line between two points of the front view, and the place along it."""
    d = np.array(b, float) - a
    n = np.hypot(*d)
    d = d / n
    return np.abs((x - a[0]) * d[1] - (row - a[1]) * d[0]), (x - a[0]) * d[0] + (row - a[1]) * d[1], n


def girdle(x, z):
    """How far the sash and the belt have climbed at a place round the hips."""
    return -4 * ease(-60, 60, z)


# -------------------------------------------------------------------------- body
def body(who):
    archer = who == 'Archer'
    g = Grid((-316, -124, -4), (316, 116, 836), 2.)
    b = Bent(g, who)
    row, ax, true = FLOOR - b.y, np.abs(g.x), FLOOR - g.y
    front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
    turn = np.arctan2(g.x, g.z)
    trunk = sweep(b, TRUNK, 2.35)
    shirt = trunk - 1.4 * np.sin(turn * 7 + 1.5 * np.sin(row * .03)) * box(row, 330, 420, 20) * front
    shirt = smax(shirt, row - 492, 6)
    neck = rod(g, (0, Y(222), 0), (0, Y(150), 0), 33, 30.5)

    limb = Limb(who)
    s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
    bend, wrist = limb.s[ELBOW], limb.s[-1]
    around = np.arctan2(ahead, across)
    wide = np.sqrt(across ** 2 + ahead ** 2)
    at = lambda x: np.interp(x, limb.p[:, 0], limb.s)
    cuff = at(188 if archer else 204)
    # A naked forearm, and the sleeve rolled up above the elbow
    naked = np.interp(s, [0, cuff - 10, cuff + 14, cuff + 40, wrist - 14, wrist + 20], [26, 26, 28.5, 27, 17.5, 16])
    arm = smax(wide - naked, 30 - s, 6)
    sleeve = wide - rad - 1.9 * folds(s, around, bend, cuff) - 2 * np.sin(s * .20 + around * 2 + 1) * box(s, 40, cuff - 24, 12)
    sleeve = sleeve - 3.4 * box(s, cuff - 24, cuff + 6, 2.5) - 1.2 * np.sin(s * .75) * box(s, cuff - 22, cuff + 4, 2)
    sleeve = smax(smax(sleeve, s - cuff, 5), -24 - s, 12)
    sleeve = smax(sleeve, -smax(wide - naked - 1.5, cuff - 12 - s, 2), 1.5)
    if archer:                                  # bracers: a plate of bronze above, leather and straps below
        a, z_ = at(216), at(281)
        guard = wide - naked - 3.2 - 3.5 * ease(a + 22, a, s) - 1.8 * ease(-.1, .1, np.cos(around - .3)) - 1.8 * np.maximum(box(s, a, a + 5, 1.2), box(s, z_ - 6, z_, 1.2))
        guard = guard - 2.2 * (np.cos(around - .3) < -.1) * np.maximum(box(s, z_ - 20, z_ - 10, 1), box(s, a + 18, a + 28, 1))
        lean = 9 * np.cos(around - .3)          # it reaches further up on the outside
        guard = smax(guard, np.maximum(a - lean + 6 - s, s - z_), 1.5)
    else:
        a, z_ = at(243), at(271)
        guard = smax(wide - naked - 3.4 - 1.0 * np.sin(s * .8), np.maximum(a - s, s - z_), 1.5)
    arm = np.minimum(np.minimum(arm, guard), sleeve)
    shirt = smin(shirt, arm, 11)

    # The collar: a standing band of linen, open in front
    collar = many([chain(g, [((0, Y(181), -36), 7), ((k * 26, Y(184), -26), 7), ((k * 40, Y(191), 0), 7), ((k * 37, Y(204), 30), 6), ((k * 25, Y(228), 52), 5), ((k * 8, Y(262), 70), 4)], 4) for k in (1, -1)])
    f = np.minimum(smin(shirt, collar, 5), neck)

    # The vest is open in front; its edge is a thick braid.
    edge = np.interp(row, [180, 200, 232, 300, 400], [40, 46, 49, 47, 48])
    low = np.where(g.z > 0, 399, 393) + 2 * np.sin(turn * 5)
    cut = np.maximum(np.maximum(np.where(g.z > 0, edge - ax, -30), row - low), np.interp(ax, [0, 40, 62, 100], [189, 187, 184, 194]) - row)
    trim = 1.6 * np.maximum(box(cut, -9, 1, 1.2), box(ax, 98, 110, 2) * (row < 330))
    vest = smax(trunk - 6 - trim, cut, 2)
    f = np.minimum(f, vest)

    # Straps over the vest, crossed on his breast
    ribbons = []
    cartridges = []
    top = np.interp(ax, [40, 100], [180, 192])
    for k in (1, -1):
        d, along, n = line(g.x * k, row, (76, 196), (-108, 386))
        ribbons.append(np.maximum(np.maximum(d - (12 if archer else 15), -g.z - 8), top - row))
        cartridges.append((d, along, front))
        if not archer:
            d, along, n = line(g.x * k, row, (66, 196), (-108, 380))
            ribbons.append(np.maximum(np.maximum(d - 15, g.z - 8), top - row))
            cartridges.append((d, along, back * (along > 160)))
    if archer:                                  # what carries the quiver
        d, *_ = line(g.x, row, (108, 372), (-66, 196))
        ribbons.append(np.maximum(np.maximum(d - 11, g.z - 8), top - row))
    f = np.minimum(f, smax(trunk - 10.5, many(ribbons), 1.5))
    if not archer:
        for d, along, where in cartridges:
            u = (along % 9.4) - 4.7
            shell = np.sqrt((u * .95) ** 2 + (trunk - 11.5) ** 2) - 4.4
            f = np.minimum(f, np.maximum(np.maximum(shell, d - 12.5), np.where(where > .5, -9, 9) + 0 * d))

    # Sash and belt
    level = row + girdle(g.x, g.z)
    waves = 1.8 * np.sin(level * .36 + 1.4 * np.sin(turn * 2)) + .8 * np.sin(level * .8 + turn * 3)
    sash = smax(trunk - 8 - waves, np.maximum(408 - level, level - 489), 4)
    f = np.minimum(f, sash)
    slope = .10 * g.x * front if not archer else 0
    a, z_ = (434, 467) if archer else (441, 470)
    q = level + slope
    f = np.minimum(f, smax(trunk - 14.5 - 1.2 * np.maximum(box(q, a, a + 4, 1), box(q, z_ - 4, z_, 1)), np.maximum(a - q, q - z_), 1.5))

    # Trousers, boots
    seat = clip(sweep(b, SEAT, 2.3) + 24 * ease(558, 592, row) ** 1.4, b, 478, 594, 8)
    legs = None
    for k in (1, -1):
        leg = sweep(b, LEG, 2.2, k)
        swell = 2.4 * np.sin(row * .15 + g.x * k * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 690, 764, 16) + 1.5 * np.sin(row * .09 + turn * 3) * box(row, 570, 680, 16)
        leg = clip(leg - swell, b, 545, 772, 4)
        shaft = sweep(b, BOOT, 2.2, k)
        cuffs = 4 * box(row, 767, 794, 2) + 1.2 * np.sin(row * .7) * box(row, 768, 792, 2)
        if archer:                              # thongs wound round the shaft
            v = g.z * .55 * np.sign(g.x * k - 88)
            for c in (838, 868):
                cuffs = np.maximum(cuffs, 2 * box(np.abs(row - c - v), -1, 3.2, 1))
                cuffs = np.maximum(cuffs, 2 * box(np.abs(row - c + v), -1, 3.2, 1))
            for c in (900, 912, 926):
                cuffs = np.maximum(cuffs, 2 * box(row, c - 3, c + 3, 1))
        else:
            cuffs = np.maximum(cuffs, 3 * box(row + .10 * g.z, 926, 938, 2))
        shaft = clip(shaft - cuffs, b, 765, 966, 2)
        shoe, welt = foot(g, k, 91, -18, 15, .99)
        legs = np.minimum(np.minimum(np.minimum(leg, smin(shaft, shoe, 6)), welt), 99 if legs is None else legs)
    f = np.minimum(f, smin(seat, legs, 6))
    return g.mesh(f, 'Body', 1, 16000)


def pauldron():
    """Three plates of hard leather on his left shoulder."""
    g = Grid((56, -92, 676), (196, 60, 812), 1.4)
    b = Bent(g, 'Archer')
    row = FLOOR - g.y
    limb = Limb('Archer')
    s, across, ahead, rad, *_ = limb.at(g.x, g.y, g.z)
    under = smin(sweep(b, TRUNK, 2.35) - 6, np.sqrt(across ** 2 + ahead ** 2) - rad, 14)
    bow = .0045 * (g.z + 20) ** 2                # the lower edges are round
    out = []
    for a, z_, off in ((-60, 14, 13.5), (4, 37, 9.5), (28, 57, 6.5)):
        plate_ = under - off - 1.8 * box(s + bow, z_ - 6, z_, 1)
        area = np.maximum(np.maximum(a - s, s + bow - z_), np.maximum(np.abs(g.z + 20) - 52, np.maximum(80 - g.x, -across - 6 + .0 * s)))
        out.append(smax(smax(plate_, area, 2.5), -(under - off + 5), 1))
    for z_ in (25, -65):
        out.append(ball(g, (112, Y(212 + abs(z_ + 20) * .55), z_), 4))
    return kind(g.mesh(many(out), 'Pauldron', 1, 2600, (3, 8)), 0)


# -------------------------------------------------------------------------- head
# Rows of the eyes, the nose, the mouth and the chin on the sheet; how far the head sits back; the face (see UckSculpt.py)
FACE = {'Archer': ((123, 149.5, 163.5, 192), 0., dict(jaw=1.06, nose=.92, wide=1.02, hump=.8, brow=1.5, hollow=1.0, lips=.9, age=.6, eye=.92)),
        'Rifleman': ((128, 154, 168.5, 196), 7., dict(jaw=1.1, nose=.92, wide=1.12, hump=1.6, brow=1.9, hollow=1.5, lips=.8, age=1.1, eye=.86))}
measured = lambda row, who: np.interp(row, [0, *FACE[who][0], 292], [-9, 114, 142.5, 152.5, 183, 283])
RIM = {'Archer': ([-45, -35, 20, 58], [131, 126, 95.5, 81]), 'Rifleman': ([-45, 5, 55], [128, 104, 92])}     # the edge of the cap by z


def head(who):
    h = Grid((-82, -98, 766), (82, 84, 956), .85)
    hr, hx, z = FLOOR - h.y, np.abs(h.x), h.z + FACE[who][1]
    rows, off, k = FACE[who]
    low = measured(hr, who)
    F = relief(h.x, low, k)
    steep = np.sqrt(1 + np.gradient(F, h.h, axis=0) ** 2 + np.gradient(F, h.h, axis=2) ** 2)
    f = smax((z - F) / np.minimum(steep, 3.2), -2 - z, 4)
    f = smin(f, ball(h, (0, Y(104), 9 - off), (42, 52, 47)), 7)
    f = smin(f, rod(h, (0, Y(222), 0), (0, Y(150), 0 - off * .5), 32.5, 30), 8)
    ex, er, ez, r = 18.2, rows[0], 48.6 - off, 10.6
    for s in (1, -1):
        u = (h.x * s - ex) / 10.2
        gap = np.maximum(1 - u ** 2, 0)
        slit = np.maximum(hr - (er + .4 + 1.8 * gap * k['eye']), (er + .4 - .8 * u - 2.9 * gap ** .8 * k['eye']) - hr)
        eyeball = ball(h, (s * ex, Y(er), ez), r)
        lids = smax(ball(h, (s * ex, Y(er), ez), r + 1.7), -slit, .7)
        f = np.minimum(smin(f, lids, 2.2), eyeball)
        out = h.x * s - 41.5 - .42 * np.clip(3 - z, -8, 16)
        way = lambda a, w, d, row_, z_: (np.sqrt((out / w) ** 2 + ((hr - row_ - .25 * (z - 1)) / a) ** 2 + ((z - z_) / d) ** 2) - 1) * w
        e = er + 12
        ear = smax(way(15.5, 3.4, 10, e, 1), -(np.sqrt(((out - 3.6) / 3) ** 2 + ((hr - e + 2) / 9) ** 2 + ((z - 2) / 6) ** 2) - 1) * 3, 1.2)
        f = smin(f, ear, 2)
    strand = np.sin(h.x * 1.1 + 1.6 * np.sin(hr * .16 + z * .1)) * .5 + .5 * np.sin(z * .9 + hr * .5 + h.x * .3)
    # A thick moustache; the rifleman's stands out past his cheeks
    m = rows[2]
    pts = [((0, Y(m - 8.5), 70 - off), 4.2), ((9, Y(m - 6.5), 68.5 - off), 5.2), ((18, Y(m - 1.5), 62 - off), 4.3), ((26, Y(m + 2), 54 - off), 2.)] if who == 'Archer' else \
          [((0, Y(m - 8.5), 71 - off), 5.2), ((10, Y(m - 6.5), 70 - off), 6.6), ((21, Y(m - 1), 63 - off), 5.6), ((31, Y(m + 2), 55 - off), 3.8), ((39, Y(m), 50 - off), 2.0)]
    for s in (1, -1):
        f = smin(f, chain(h, [((s * x, y, d), r_) for (x, y, d), r_ in pts], 2) - .35 * strand, 1.8)
    # Hair at the temples and the nape
    skull = ball(h, (0, Y(112), 9 - off), (44.5, 52, 50))
    e = er + 12
    line_ = np.interp(hr, [84, 100, 114, e, e + 16, 164], [40, 36, 27, 15, 14, 14])
    hair = smax(smax(skull - .4 * strand, z - line_, 2), np.maximum(80 - hr, hr - np.interp(z, [-38, 0, 14], [154, 142, 150])), 3)
    hair = np.maximum(hair, -np.maximum(np.abs(z - 1) - 0, 0) - 99)
    f = np.minimum(f, hair)
    rim = np.interp(h.z, *RIM[who])
    dome = (np.sqrt((h.x / 47.5) ** 2 + ((z - 9) / 50.5) ** 2 + (np.minimum(hr - 96, 0) / 53.5) ** 2) - 1) * 47
    cap = smax(dome, hr - rim - .004 * h.x ** 2 * ease(-25, 15, h.z), 2)
    cap = smax(cap, -smax(dome + 4, 90 - hr, 1), 1)
    f = np.minimum(f, cap)
    if who == 'Rifleman':                       # a dark cloth round it, knotted behind
        t = hr - np.interp(h.z, [-44, 5, 55], [125, 104, 92.5]) - .0028 * h.x ** 2
        folded = 1.3 * np.sin(t * .55 + 1.2 * np.sin(np.arctan2(h.x, z) * 2)) + .5 * np.sin(t * 1.1 + h.x * .05)
        f = np.minimum(f, smax(dome - 3.2 - folded, np.abs(t) - 12.5, 3))
        f = np.minimum(f, ball(h, (26, Y(128), -42), (10, 9, 9)))
        for a in ([((26, Y(128), -44), 5), ((37, Y(152), -56), 8.5), ((46, Y(180), -64), 9), ((53, Y(202), -70), 4)],
                  [((26, Y(128), -44), 5), ((28, Y(150), -58), 7), ((33, Y(172), -68), 7), ((38, Y(188), -74), 3)]):
            f = np.minimum(f, chain(h, a, 3, (1, 1, .42)))
    return h.mesh(smax(f, hr - 214, 2), 'Head', 1, 9000, (2.2, 6))


# -------------------------------------------------------------------------- gear
def breast(x, row, off):
    """The place in front of his trunk at a row of the archer."""
    r, a, q, _ = (np.interp(row, [t[0] for t in TRUNK], [t[i] for t in TRUNK]) for i in range(4))
    return q * (1 - min(1, abs(x) / a) ** 2.35) ** (1 / 2.35) + off


def badge(who):
    if who == 'Archer':                         # a round disc of bronze with an eagle
        n, z = 28, breast(0, 303, 14)
        ring = lambda r, d: [(r * cos(2 * pi * i / n), Y(303) + r * sin(2 * pi * i / n), z + d) for i in range(n)]
        levels = [(29, -4), (29, 1), (27, 4), (24, 4), (23, 2.4), (12, 5), (.5, 6)]
        pts = sum((ring(r, d) for r, d in levels), [])
        solid(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(levels) - 1) for i in range(n)] + [tuple(range(len(pts) - n, len(pts)))], BRIGHT)
    else:                                       # a small shield
        z, out = breast(0, 303, 15), [(-23, 284), (0, 279), (23, 284), (23, 312), (15, 328), (0, 339), (-15, 328), (-23, 312)]
        levels = [(1, -4), (1, 2), (.94, 5), (.80, 5), (.76, 3), (.05, 4.5)]
        n = len(out)
        pts = [(x * k, Y(309 + (r - 309) * k), z + d) for k, d in levels for x, r in out]
        solid(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(levels) - 1) for i in range(n)] + [tuple(range(len(pts) - n, len(pts)))], BRIGHT)
    return machine('Badge', np.zeros(3), 1.)


def bag(e, at, yaw, half, flap=.42, lean=0):
    u, v, d = turned(e, at, yaw, lean)
    a, b_, c = half
    return many([slab([(u, a), (v, b_), (d, c)], 6), slab([(u, a + 1.6), (v - b_ * (1 - flap), b_ * flap + 1), (d - .5, c + 1.8)], 4),
                 slab([(u, 4), (v - b_ * (1 - 2 * flap) + 2, 9), (d - 2, c + 2)], 1)])


def belt(who):
    e = Grid((-160, -92, 372), (160, 128, 562), 1.6)
    row = FLOOR - e.y
    mid = 450 if who == 'Archer' else 476
    z = breast(0, 450, 13)
    u, v = np.abs(e.x) - 19, np.abs(row - mid) - 18.5                       # the buckle: a frame and its tongue
    ring = smax(smax(np.maximum(u, v), -np.maximum(u + 6, v + 6), 1.5), np.abs(e.z - z - 2) - 3.2, 1.5)
    parts = [np.minimum(ring, slab([(e.x + 6, 14), (row - mid, 2.2), (e.z - z - 4, 2)], 1))]
    if who == 'Archer':
        parts.append(bag(e, (-113, Y(504), 2), -92, (21, 33, 14), .40, -4))
        # The end of the sash hangs over his left hip
        u, v, d = turned(e, (100, Y(478), 48), 52)
        t = np.clip((-v + 20) / 150, 0, 1)
        half = 17 + 9 * t
        d = d + 1 * np.sin(u * .32 + 2 * t) * 1.6 - 5 * t + .0
        u = u - 6 * t
        cloth = slab([(u, half), (v + 52, 72), (d, 4.2)], 3)
        for q in range(-3, 4):                  # the fringe
            cloth = np.maximum(cloth, np.where(v < -104, 1.6 - np.abs(np.abs(u - q * 8.) - 0) * .8, -9)) if q > 3 else cloth
        parts.append(cloth)
    else:
        parts.append(bag(e, (-80, Y(502), 71), -30, (22, 25, 11), .5))
        parts.append(bag(e, (-111, Y(500), -22), -100, (28, 35, 14), .38, -3))
        parts.append(slab([(e.x - 111, 4), (row - 528, 56), (e.z + 2, 11 - .10 * np.maximum(0, row - 560))], 2))     # a strap at his left hip
    return kind(e.mesh(many(parts), 'Gear', 1, 4200, (3, 8)), 0)


def quiver():
    """On his back, the feathers over the right shoulder."""
    e = Grid((-150, 40, 500), (70, 160, 812), 1.6)
    a, b_ = np.array([24., Y(412), -88]), np.array([-70., Y(228), -112])
    d = (b_ - a) / np.linalg.norm(b_ - a)
    s = (e.x - a[0]) * d[0] + (e.y - a[1]) * d[1] + (e.z - a[2]) * d[2]
    long = np.linalg.norm(b_ - a)
    f = rod(e, a, b_, 24, 33, (1, 1, .62))
    f = smax(f, np.maximum(-10 - s, s - long), 2)
    f = f - 1.8 * np.maximum(box(s, -14, 34, 1.5), box(s, long - 34, long - 16, 1.5))
    tuft = np.sin(e.x * .55 + 2 * np.sin(e.y * .3)) * np.sin(e.y * .5 + e.z * .4 + 1)
    fur = rod(e, a + d * (long - 8), a + d * (long + 12), 37, 39, (1, 1, .66)) - 2.0 * tuft
    fur = smax(smax(fur, np.maximum(long - 14 - s, s - long - 14), 5), -smax(rod(e, b_ - d * 40, b_ + d * 60, 28, 30, (1, 1, .6)), long - 4 - s, 1), 1.5)
    tube = e.mesh(np.minimum(f, fur), 'Quiver', 1, 3400, (3, 8))
    co = np.array([(v.co.x, v.co.z, -v.co.y) for v in tube.data.vertices])
    kind(tube, 0).data.attributes['stuff'].data.foreach_set('value', ((co - a) @ d > long - 13).astype(np.float32))
    rng = np.random.default_rng(8)
    for k in range(8):                          # the arrows
        t = k * 2.4
        q = b_ + np.array([cos(t) * 19, 0, sin(t) * 10]) * (k > 0) * rng.uniform(.6, 1)
        way = d + np.array([cos(t) * .10 - .02, 0, sin(t) * .06])
        way /= np.linalg.norm(way)
        top = q + way * rng.uniform(82, 106)
        bar(q - way * 10, top, 2.3, WOOD, None, 5)
        bar(top, top + way * 3, 2.9, BLACK, None, 5)
        for j in range(3):
            w = np.cross(way, (cos(t + j * 2.09), .2, sin(t + j * 2.09)))
            w *= 10 / np.linalg.norm(w)
            thin = np.cross(way, w)
            thin *= .7 / np.linalg.norm(thin)
            pts = [top - way * 46, top - way * 38 + w * .8, top - way * 8 + w, top - way * 3]
            solid([tuple(p + thin * s_) for s_ in (-1, 1) for p in pts], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BONE)
    return tube, machine('Arrows', np.zeros(3), 1.)


# ------------------------------------------------------------------------- weapons, in pixels of the page of equipment
BOW, GUN, PISTOL = 1.68, 1.87, 1.9
BRACE = (1254 - 1206) * BOW                     # from the grip to the string


def bow():
    """In the hand: z along the bow, y back to the string."""
    ts = [0, 20, 30, 42, 56, 66, 76, 86, 96, 107, 117, 130, 145, 156, 166]
    ys = [206.5, 205, 202, 200.5, 202, 206, 212, 219, 226.5, 233.5, 240, 246.5, 250.5, 249, 243]
    rs = [5.6, 5.6, 6.6, 6.8, 6.0, 4.9, 4.5, 4.2, 4.0, 3.9, 4.3, 4.0, 3.5, 3.0, 1.0]
    for s in (1, -1):
        for i in range(len(ts) - 1):
            k = RED_ if ts[i] < 20 or ts[i] == 107 else WOOD if 56 <= ts[i] < 107 else BONE
            p = [(0, (ys[j] - 206) * BOW, s * ts[j] * BOW) for j in (i, i + 1)]
            bar(*p, rs[i] * BOW * .95, k, rs[i + 1] * BOW * .95, 8, .8)
        for t in (22, 29):
            bar((0, (np.interp(t, ts, ys) - 206) * BOW, s * t * BOW), (0, (np.interp(t + 3, ts, ys) - 206) * BOW, s * (t + 3) * BOW), 7.4 * BOW, WOOD, None, 8, .8)
        bar((0, 44 * BOW, s * 142 * BOW), (0, 45 * BOW, s * 147 * BOW), 4.6 * BOW, WOOD, None, 8, .9)
    wood = machine('Bow', np.zeros(3), 1.)
    for s in (1, -1):
        bar((0, 45.5 * BOW, s * 145 * BOW), (0, BRACE, 0), 1.9, CORD, None, 4)
    cord = machine('Cord', np.zeros(3), 1.)
    bar((0, BRACE, 0), (0, BRACE - 318, 0), 2.8, WOOD, None, 6)
    bar((0, BRACE - 316, 0), (0, BRACE - 326, 0), 3.4, STEEL, 6.5, 6)
    bar((0, BRACE - 326, 0), (0, BRACE - 352, 0), 6.5, STEEL, .5, 6)
    for j in range(3):
        a = j * 2 * pi / 3
        w, thin = np.array([cos(a), 0, sin(a)]) * 11, np.array([-sin(a), 0, cos(a)]) * .8
        pts = [np.array([0, BRACE - q, 0]) + w * m for q, m in ((10, 0), (14, 1), (44, .85), (56, 0))]
        solid([tuple(p + thin * s_) for s_ in (-1, 1) for p in pts], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], BONE)
    return wood, cord, machine('Shaft', np.zeros(3), 1.)


RED_ = 6
bore = lambda r: 1224 - (r - 80) * .0425        # the column of the barrel at a row of the page
WRIST = 322, 1231                               # where the right hand lies


def rifle():
    """z runs to the muzzle, y up."""
    at = lambda *p: [((WRIST[0] - r) * GUN, (bore(r) - c - bore(WRIST[0]) + WRIST[1]) * GUN) for r, c in p]
    y = (WRIST[1] - bore(WRIST[0])) * GUN
    z = lambda r: (WRIST[0] - r) * GUN
    plate(at((112, 1234), (200, 1234), (296, 1233), (312, 1235), (324, 1238), (347, 1247), (366, 1254), (404, 1267), (407, 1262), (409, 1231), (404, 1227), (352, 1224.5), (343, 1226),
             (332, 1221), (320, 1215.5), (306, 1212), (262, 1217), (112, 1222)), 9.5, WOOD, 4, 2, 0, lambda q, h: 1 + .25 * (q < -100))
    plate(at((403, 1267), (408, 1262), (410, 1230), (405, 1226)), 12.6, STEEL, 1.5)
    bar((0, y, z(296)), (0, y, z(150)), 9, STEEL, 7.8, 12)
    bar((0, y, z(150)), (0, y, z(77)), 7.8, STEEL, 7.2, 12)
    bar((0, y, z(80)), (0, y, z(77)), 8, STEEL, None, 12)
    bar((0, y + 6, z(86)), (0, y + 11, z(86)), 3, STEEL, 2, 6)
    bar((0, y - 13, z(118)), (0, y - 13, z(84)), 2.6, STEEL, None, 8)
    for a, b_ in ((108, 124), (178, 184), (221, 227)):
        q = (np.array([[a, 1235.5], [b_, 1235.5], [b_, bore(b_) - 5.5], [a, bore(a) - 5.5]]))
        plate(at(*q), 11, BRIGHT, 2)
    plate(at((240, 1210), (260, 1209), (260, 1213), (240, 1214)), 4, STEEL, 1)                                # the sight
    plate(at((268, 1226), (276, 1229), (318, 1229), (320, 1225), (312, 1219), (290, 1217), (276, 1222)), 2.2, STEEL, .6, 1, 10.5)      # the lock on the right
    for a, b_, r_ in (((302, 1223), (297, 1214), 4), ((297, 1214), (299, 1207), 3.6), ((299, 1207), (305, 1201), 3), ((284, 1219), (289, 1206), 2.8)):
        (z0, y0), (z1, y1) = at(a, b_)
        bar((9, y0, z0), (8, y1, z1), r_, STEEL, r_ * .75, 7)
    loop = [(299, 1233), (301, 1242), (308, 1245.5), (316, 1243.5), (321, 1237)]
    for a, b_ in zip(loop, loop[1:]):
        (z0, y0), (z1, y1) = at(a, b_)
        bar((0, y0, z0), (0, y1, z1), 2.4, STEEL, None, 6)
    strap = [(186, 1235), (194, 1238), (222, 1246), (250, 1250), (275, 1255), (300, 1263), (325, 1269), (345, 1272), (362, 1270), (370, 1262), (366, 1254)]
    for a, b_ in zip(strap, strap[1:]):
        a, b_ = ((r, c - 7 * np.sin(pi * np.clip((r - 186) / 180, 0, 1))) for r, c in (a, b_))                 # it hangs closer than drawn, clear of his hand
        (z0, y0), (z1, y1) = at(a, b_)
        bar((-9, y0, z0), (-9, y1, z1), 3.4, CORD, None, 6, 1.5)
    return machine('Rifle', np.zeros(3), 1.)


# Where the pistol sticks in the sash, and its axes: out of his body, up and to the muzzle
STUCK = np.array([44., Y(462), 107.])
_way = np.array([.66, -.66, -.30]) / np.linalg.norm([.66, -.66, -.30])
_out = np.array([.30, 0, .95]) - _way * (np.array([.30, 0, .95]) @ _way)
_out /= np.linalg.norm(_out)
AXES = np.stack([_out, np.cross(_out, _way), _way])


def pistol():
    """Stuck in the sash, its grip to his right hand."""
    first = len(verts)
    at = lambda *p: [((c - 1212) * PISTOL, (487 - r) * PISTOL) for c, r in p]
    plate(at((1284, 481), (1284, 486), (1256, 491), (1225, 494), (1202, 498), (1193, 508), (1191, 519), (1182, 523), (1174, 516), (1173, 508), (1181, 499), (1192, 487), (1204, 480), (1214, 477)), 7, WOOD, 3, 2)
    plate(at((1191, 508), (1191, 519), (1182, 523.5), (1173, 517), (1172, 508), (1180, 506)), 8, BRIGHT, 3, 2)
    a, b_ = at((1218, 478.5), (1298, 479))
    bar((0, a[1], a[0]), (0, b_[1], b_[0]), 6.5, STEEL, 5.6, 10)
    bar((0, b_[1], b_[0] - 14), (0, b_[1], b_[0]), 6.4, STEEL, 7.4, 10)
    plate(at((1200, 486), (1206, 481), (1236, 481), (1244, 486), (1238, 489), (1204, 490)), 2, STEEL, .6, 1, 8)
    for p, q, r_ in (((1219, 485), (1212, 474), 3.4), ((1212, 474), (1221, 470), 2.8), ((1213, 473), (1214, 464), 2.4), ((1230, 479), (1226, 467), 2.6)):
        (z0, y0), (z1, y1) = at(p, q)
        bar((8, y0, z0), (8, y1, z1), r_, STEEL, r_ * .8, 6)
    loop = [(1204, 498), (1207, 503), (1215, 503.5), (1221, 499), (1223, 494)]
    for p, q in zip(loop, loop[1:]):
        (z0, y0), (z1, y1) = at(p, q)
        bar((0, y0, z0), (0, y1, z1), 2, STEEL, None, 6)
    for i in range(first, len(verts)):
        verts[i] = tuple(STUCK + np.array(verts[i]) @ AXES)
    return machine('Pistol', np.zeros(3), 1.)


if __name__ == '__main__':
    fist, hold = closed('Fist', 10.5, False), closed('Hold', 11.5, False)
    for hand in (fist, hold):
        for v in hand.data.vertices:
            v.co *= .92
        m = hand.modifiers.new('Reduce', 'DECIMATE')          # up to 67 of them stand on the wall
        m.ratio = .42
        bpy.context.view_layer.objects.active = hand
        bpy.ops.object.modifier_apply(modifier=m.name)
    for who in [n for n in EVERYONE if n in sys.argv] or EVERYONE:
        pieces = dict(Body=body(who), Head=head(who), Gear=belt(who), Badge=badge(who), Fist=fist, Hold=hold)
        if who == 'Archer':
            pieces['Pauldron'] = pauldron()
            pieces['Quiver'], pieces['Arrows'] = quiver()
            pieces['Bow'], pieces['Cord'], pieces['Shaft'] = bow()
        else:
            pieces.update(Pistol=pistol(), Rifle=rifle())
        keep(who, pieces)
        print(who, clock())
