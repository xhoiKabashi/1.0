"""The war horse of the Kalorësia, stage 1: horse, mane, tail, bridle, saddle, blanket, stirrups and reins.

blender -b -P Art/Hero/HorseSculpt.py              (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Mounted-sheet.jpg
Writes  Library/Hero/WarhorseParts.blend

One unit is a third of a pixel of the side view. It is measured from the left edge and the upper edge of
that view (column 350 and row 110 of the page): p(550, 815) is the place of the withers. The horse looks
to +z, y is up, x runs to its left, as everywhere in Art/Hero.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *
from UckSculpt import kind, many
from RiderSculpt import sheet_of

GROUND, MIDDLE = 1764., 720.
p = lambda c, r, x=0.: (x, GROUND - r, MIDDLE - c)
box = lambda v, a, b, s=2.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))

# Column, then the rows of the back and the belly, and half the width
TRUNK = [(338, 1050, 1150, 30), (355, 1000, 1190, 78), (400, 915, 1238, 122), (470, 850, 1275, 150), (555, 822, 1290, 166), (650, 846, 1292, 176), (780, 858, 1280, 184),
         (900, 852, 1246, 182), (1000, 848, 1216, 177), (1080, 860, 1215, 170), (1150, 892, 1190, 146), (1195, 950, 1150, 104), (1216, 1030, 1100, 44)]
# Row, the columns of the front and the back edge, the middle in x and half the width
FORE = [(1130, 432, 606, 92, 50), (1190, 440, 600, 95, 52), (1240, 448, 592, 95, 50), (1300, 455, 575, 95, 45), (1350, 462, 560, 95, 41), (1420, 478, 552, 95, 33), (1480, 488, 564, 95, 32), (1520, 500, 560, 95, 27),
        (1570, 506, 555, 95, 23), (1620, 508, 558, 95, 24), (1660, 503, 572, 95, 29), (1692, 492, 556, 95, 26), (1711, 480, 551, 95, 31), (1764, 461, 552, 95, 39)]
HIND = [(1020, 960, 1216, 88, 70), (1100, 955, 1214, 100, 74), (1180, 980, 1200, 107, 67), (1250, 1028, 1190, 108, 56), (1330, 1085, 1196, 106, 44), (1390, 1115, 1214, 104, 36), (1430, 1134, 1220, 103, 34), (1480, 1158, 1216, 102, 27),
        (1560, 1164, 1212, 101, 24), (1620, 1160, 1214, 101, 25), (1656, 1152, 1222, 101, 30), (1690, 1142, 1206, 101, 27), (1708, 1131, 1204, 101, 31), (1764, 1113, 1205, 101, 39)]
# Neck and head: the middle, the radius in the side view and how flat it is
NECK = [((436, 960), 158, .72), ((384, 868), 142, .60), ((326, 790), 122, .55), ((268, 738), 98, .60)]
FACE = [((232, 716), 74, .74), ((196, 766), 86, .74), ((158, 806), 68, .80), ((118, 858), 50, .88), ((88, 906), 46, .94), ((76, 924), 41, .98)]


class Place:
    """Columns and rows of the side view for points x, y, z."""
    def __init__(self, g):
        self.x, self.ax, self.col, self.row = g.x, np.abs(g.x), MIDDLE - g.z, GROUND - g.y


class Flat:
    """Single places, given by column, row and x."""
    def __init__(self, col, row, x):
        self.col, self.row, self.x, self.ax = col, row, x, np.abs(x)


def barrel(q):
    t = np.array(TRUNK, float)
    top, low, half = (np.interp(q.col, t[:, 0], t[:, i]).astype(np.float32) for i in (1, 2, 3))
    v = (q.row - (top + low) / 2) / ((low - top) / 2)
    n = 2.15
    f = ((np.abs(q.x / half) ** n + np.abs(v) ** n) ** (1 / n) - 1) * np.minimum(half, (low - top) / 2)
    return smax(f, np.maximum(338 - q.col, q.col - 1216), 14)


def column(q, table, n=2.25):
    t = np.array(table, float)
    a, b, mid, half = (np.interp(q.row, t[:, 0], t[:, i]).astype(np.float32) for i in (1, 2, 3, 4))
    f = ((np.abs((q.col - (a + b) / 2) / ((b - a) / 2)) ** n + np.abs((q.ax - mid) / half) ** n) ** (1 / n) - 1) * np.minimum(half, (b - a) / 2)
    return smax(f, np.maximum(t[0, 0] - q.row, q.row - GROUND), 3)


def spindle(q, parts, k):
    """Rounded pieces along the middle, flat in x."""
    out = None
    for ((c0, r0), a, fa), ((c1, r1), b, fb) in zip(parts, parts[1:]):
        dc, dr = c1 - c0, r1 - r0
        t = np.clip(((q.col - c0) * dc + (q.row - r0) * dr) / (dc * dc + dr * dr), 0, 1)
        flat = fa + (fb - fa) * t
        d = np.sqrt((q.col - c0 - t * dc) ** 2 + (q.row - r0 - t * dr) ** 2 + (q.x / flat) ** 2) - (a + (b - a) * t)
        d = d * np.maximum(flat, .6)
        out = d if out is None else smin(out, d, k)
    return out


def lump(q, c, r, x, rc, rr, rx):
    return (np.sqrt(((q.col - c) / rc) ** 2 + ((q.row - r) / rr) ** 2 + ((q.ax - x) / rx) ** 2) - 1) * min(rc, rr, rx)


def between(q, a, b):
    """Distance from a line in the side view, and the place along it from 0 to 1."""
    d = np.array(b, float) - a
    n2 = d @ d
    t = ((q.col - a[0]) * d[0] + (q.row - a[1]) * d[1]) / n2
    s = np.clip(t, 0, 1)
    return np.hypot(q.col - a[0] - s * d[0], q.row - a[1] - s * d[1]), t


def straps(q):
    """The bridle, the breast band and the crupper: how deep a place lies inside a strap (negative inside)."""
    bridle = many([np.maximum(between(q, (74, 832), (158, 890))[0] - 8, q.col - 163),       # round the nose
                   between(q, (232, 700), (150, 888))[0] - 7,                               # down the cheek
                   np.maximum(between(q, (110, 688), (232, 706))[0] - 7, q.col - 232),      # over the brow
                   between(q, (232, 706), (262, 838))[0] - 6,                               # under the throat
                   between(q, (238, 650), (232, 706))[0] - 8])
    bridle = np.maximum(bridle, q.col - 275)
    line = np.interp(q.col, [335, 380, 545, 590], [1122, 1096, 988, 960])
    breast = np.maximum(np.abs(q.row - line) - 17, q.col - 575)
    under_ = np.maximum(np.maximum(q.ax - 15, q.col - 470), 1110 - q.row)
    girth = np.maximum(np.abs(q.col - 668) - 17, 1040 - q.row)
    crupper = np.maximum(np.abs(q.row - np.interp(q.col, [1120, 1215], [1012, 1042])) - 15, 1115 - q.col)
    return bridle, np.minimum(breast, under_), np.minimum(girth, crupper)


EYE, NOSTRIL = (166, 750, 62), (66, 912, 30)


def horse():
    g = Grid((-200, -704, -4), (200, 516, 1200), 4.)
    q = Place(g)
    f = barrel(q)
    f = smin(f, spindle(q, NECK, 40), 46)
    # Shoulder, forearm, haunch and breast
    f = smin(f, lump(q, 470, 1090, 104, 74, 130, 52), 40)
    f = smin(f, lump(q, 385, 1130, 58, 52, 62, 50), 26)
    f = smin(f, lump(q, 1075, 1010, 92, 120, 130, 80), 40)
    fore, hind = column(q, FORE), column(q, HIND)
    f = smin(smin(f, smax(fore, 1150 - q.row, 40), 30), smax(hind, 1040 - q.row, 40), 34)
    f = smax(f, -lump(q, 975, 1262, 0, 60, 40, 60), 24)
    skull_ = spindle(q, FACE, 16)
    skull_ = smin(skull_, lump(q, 205, 800, 34, 52, 56, 24), 16)               # cheeks
    skull_ = smax(skull_, -lump(q, 128, 812, 66, 60, 18, 16), 14)
    for c, r, x, a, b, w in ((166, 738, 50, 30, 17, 20), (72, 906, 28, 24, 24, 18), (100, 946, 0, 32, 20, 32)):
        skull_ = smin(skull_, lump(q, c, r, x, a, b, w), 9)
    skull_ = smax(skull_, -lump(q, 62, 912, 44, 9, 14, 14), 5)
    skull_ = smax(skull_, -(np.maximum(np.abs(q.row - 946 - .20 * (q.col - 70)) - 1.5, q.col - 118)), 4)      # the mouth
    skull_ = smax(skull_, -(lump(q, EYE[0], EYE[1], EYE[2] + 6, 15, 9, 14)), 4)
    skull_ = np.minimum(skull_, lump(q, EYE[0], EYE[1] + 1, EYE[2] - 11, 15, 14, 18))
    f = smin(f, skull_, 16)
    # Ears: a leaf that is hollow in front
    for s in (1, -1):
        u = Place(g)
        t = np.clip((672 - q.row) / 96, 0, 1)
        mid_c, mid_x = 206 - 26 * t, s * (34 + 14 * t)
        wide = np.interp(t, [0, .3, .65, 1], [19, 22, 15, 2])
        e = (np.sqrt(((q.col - mid_c) / wide) ** 2 + ((q.x - mid_x) / (wide * .72)) ** 2) - 1) * wide * .7
        hollow = (np.sqrt(((q.col - mid_c + 9) / (wide * .74)) ** 2 + ((q.x - mid_x - s * 3) / (wide * .5)) ** 2) - 1) * wide * .5
        e = smax(e, -np.maximum(hollow, q.row - 662), 2)
        f = smin(f, smax(e, np.maximum(574 - q.row, q.row - 700), 3), 5)
    b, br, cr = straps(q)
    raise_ = 5.5 * (1 - ease(-1.5, 1.5, b)) + 6 * (1 - ease(-1.5, 1.5, br)) + 6 * (1 - ease(-1.5, 1.5, cr))
    f = f - raise_ * (q.row < 1330)
    # Hoofs: an edge at the coronet
    f = f - 2.5 * box(q.row, 1712, 1766, 2) + 1.5 * box(q.row, 1704, 1711, 1.5)
    return kind(g.mesh(f, 'Horse', 1, 21000, (8, 20)), 0)


# ------------------------------------------------------------------------- hair
def neck_wide(c, r):
    """Half the width of the neck at a place of the side view."""
    lo, hi = 0., 200.
    for _ in range(18):
        m = (lo + hi) / 2
        q = Flat(np.float64(c), np.float64(r), np.float64(m))
        if min(spindle(q, NECK, 40), barrel(q)) < 0:
            lo = m
        else:
            hi = m
    return lo


def mane():
    """Locks that fall to its left, and the forelock between the ears."""
    g = Grid((-60, -652, 740), (180, -120, 1164), 4.)
    crest = [(214, 632), (262, 632), (330, 656), (400, 694), (462, 742), (520, 796), (560, 822)]
    c_, r_ = np.array(crest, float).T
    rng = np.random.default_rng(3)
    f = None
    n = 17
    for i in range(n):
        u = i / (n - 1)
        c, r = np.interp(u, np.linspace(0, 1, len(crest)), c_), np.interp(u, np.linspace(0, 1, len(crest)), r_)
        long = np.interp(u, [0, .2, .6, 1], [100, 138, 150, 88]) * rng.uniform(.86, 1.12)
        way = np.array([.50 + .1 * rng.uniform(-1, 1), .86])
        pts = [((-14., GROUND - r + 4, MIDDLE - c), 14), (p(c + 4, r - 7, 12), 17)]
        for t, k in ((.3, 17), (.62, 13), (.86, 8), (1., 3)):
            cc, rr = c + way[0] * long * t, r + way[1] * long * t
            pts.append((p(cc, rr, neck_wide(cc, rr) + 5 + 5 * (i % 2)), k))
        lock = chain(g, pts, 5, (.62, 1, 1))
        f = lock if f is None else smin(f, lock, 5)
    for k, (dc, dx, e) in enumerate(((0, -16, 0), (4, 8, 12), (-2, 22, -14), (6, -4, -4))):
        lock = chain(g, [(p(212, 634, dx * .4), 15), (p(168, 652, dx * .8), 13), (p(126, 692, dx), 10), (p(104 + dc, 734 + e, dx * 1.2), 3)], 5, (1, 1, .7))
        f = smin(f, lock, 4)
    strand = np.sin((g.z * .82 - g.y * .5) * .30 + 1.4 * np.sin(g.y * .03) + g.x * .10)
    f = f - 1.8 * strand
    return kind(g.mesh(f, 'Mane', 1, 3600, (6, 14)), 0)


TAIL = [((1150, 893), 17), ((1186, 905), 25), ((1226, 958), 35), ((1254, 1060), 45), ((1262, 1200), 52), ((1264, 1330), 46), ((1268, 1430), 28), ((1288, 1525), 5)]


def tail():
    g = Grid((-68, 396, 220), (68, 632, 908), 4.)
    f = chain(g, [(p(c, r), k) for (c, r), k in TAIL], 14, (.72, 1, 1))
    for c, r, x, c1, r1 in ((1230, 1330, 14, 1236, 1470), (1290, 1300, -12, 1318, 1440), (1262, 1360, -20, 1262, 1496), (1246, 1340, 22, 1284, 1480)):
        f = smin(f, chain(g, [(p(c, r - 90, x), 24), (p(c, r, x), 20), (p((c + c1) / 2, (r + r1) / 2, x), 13), (p(c1, r1, x * .8), 2)], 6), 8)
    turn = np.arctan2(g.x, g.z + 540)
    f = f - 2.6 * np.sin(turn * 9 + 1.5 * np.sin(g.y * .012) + g.y * .006) - 1.2 * np.sin(turn * 21 + g.y * .01)
    return kind(g.mesh(f, 'Tail', 1, 2200, (6, 14)), 0)


# ---------------------------------------------------------------- saddle and cloth
HEM = [540, 600, 800, 900, 1000, 1138], [1126, 1132, 1138, 1158, 1178, 1196]     # the lower edge of the blanket


def coat_below(q):
    """The horse as far as the blanket lies on it."""
    f = smin(smin(barrel(q), spindle(q, NECK, 40), 46), lump(q, 470, 1090, 104, 74, 130, 52), 40)
    return smin(f, lump(q, 1075, 1010, 92, 120, 130, 80), 40)


def blanket():
    """The cloth with the eagle. It lies on the back and hangs from the widest place of the barrel."""
    cols, nv = np.linspace(540, 1138, 34), 16
    angle = np.linspace(0, pi / 2, 40)
    pts = []
    for c in cols:
        lo, hi = np.zeros(len(angle)), np.full(len(angle), 340.)
        for _ in range(20):                     # out from the middle of the barrel to the skin
            m = (lo + hi) / 2
            q = Flat(np.full(len(angle), c), 1065 - m * np.cos(angle), m * np.sin(angle))
            inside = coat_below(q) < 0
            lo, hi = np.where(inside, m, lo), np.where(inside, hi, m)
        x, r = np.maximum.accumulate(lo * np.sin(angle)), 1065 - lo * np.cos(angle)
        end = np.interp(c, *HEM)
        x, r = np.append(x, x[-1] + 3), np.append(r, end)
        s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(r)))])
        for j in range(-nv, nv + 1):
            u = abs(j) / nv
            wave = 4.5 * sin(c * .035 + (1 if j > 0 else 2)) * max(0, u - .5) * 2
            pts.append(p(c, np.interp(u * s[-1], s, r) - 11 * (1 - u), np.sign(j) * (np.interp(u * s[-1], s, x) + 11 * min(1, u * 3) + 4 * u + wave)))
    w = 2 * nv + 1
    faces_ = [f for i in range(len(cols) - 1) for j in range(2 * nv) for k in [i * w + j] for f in ((k, k + 1, k + w + 1), (k, k + w + 1, k + w))]
    return sheet_of('Blanket', pts, faces_, np.ones(len(pts)))


def saddle():
    g = Grid((-224, -172, 630), (224, 204, 1016), 3.6)
    q = Place(g)
    b = barrel(q)
    edge = lambda c, r, hc, hr, k=26: smax(np.abs(q.col - c) - hc, np.abs(q.row - r) - hr, k)
    pad = smax(b - 19, edge(752, 860, 150, 116), 4)
    skirt = smax(b - 25, edge(738, 860, 112, 90, 40), 4)
    flap = smax(b - 27, edge(692, 1010, 84, 100, 46), 4)
    seat = chain(g, [(p(620, 838), 24), (p(660, 854), 25), (p(720, 862), 26), (p(790, 854), 26), (p(846, 830), 22)], 10, (3.3, 1, 1))
    f = smin(skirt, seat, 14)
    f = smin(f, lump(q, 866, 830, 0, 17, 46, 98), 10)
    f = smin(f, lump(q, 608, 828, 0, 18, 36, 62), 10)
    f = smin(f, chain(g, [(p(604, 806), 14), (p(596, 778), 12.5), (p(578, 768), 13)], 4), 7)
    f = np.minimum(np.minimum(f, pad), flap)
    f = smax(f, -(b - 6), 2)
    # The leathers of the stirrups lie on the flaps
    f = np.minimum(f, smax(b - 34, edge(690, 1010, 13, 96, 6), 2))
    return kind(g.mesh(f, 'Saddle', 1, 4200, (6, 14)), 0)


STIRRUP = (690, 1096, 212)                      # where its strap leaves the flap; the tread lies 190 lower
TREAD = 1290


def stirrups():
    out = []
    for s in (1, -1):
        c, r, x = STIRRUP
        solid([(s * (x + dx), GROUND - rr, MIDDLE - c + dz) for rr in (r - 6, 1204) for dx in (-3, 3) for dz in (-11, 11)],
              [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], WOOD)
        arch = [(x - 36, TREAD), (x - 33, 1254), (x - 17, 1215), (x, 1203), (x + 17, 1215), (x + 33, 1254), (x + 36, TREAD)]
        for (a, ra), (b, rb) in zip(arch, arch[1:]):
            bar(p(c, ra, s * a), p(c, rb, s * b), 5.2, STEEL, None, 6)
        solid([(s * (x + dx), GROUND - rr, MIDDLE - c + dz) for rr in (TREAD - 4, TREAD + 4) for dx in (-38, 38) for dz in (-15, 15)],
              [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)], STEEL)
        out.append(machine('Stirrup' + ('L' if s > 0 else 'R'), np.zeros(3), 1.))
    return out


def studs():
    """Discs of gold on the straps and the rings of the bit."""
    n = 12
    disc = []

    def put_(c, r, x, way, big):
        way = np.array(way, float) / np.linalg.norm(way)
        a = np.cross(way, (0, 1, 0)) if abs(way[1]) < .9 else np.array([1., 0, 0])
        a /= np.linalg.norm(a)
        b_ = np.cross(way, a)
        at = np.array(p(c, r, x))
        ring = lambda q_, d: [tuple(at + way * d + a * q_ * cos(2 * pi * i / n) + b_ * q_ * sin(2 * pi * i / n)) for i in range(n)]
        pts = ring(big, -5) + ring(big, 3) + ring(big * .6, 8)
        solid(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [tuple(range(2 * n, 3 * n))], BRIGHT)

    def surface(c, r):
        lo, hi = 0., 260.
        for _ in range(18):
            m = (lo + hi) / 2
            o = Flat(np.float64(c), np.float64(r), np.float64(m))
            f = min(coat_below(o), spindle(o, FACE, 16))
            lo, hi = (m, hi) if f < 0 else (lo, m)
        return lo

    for s in (1, -1):
        put_(232, 706, s * (surface(232, 706) + 6), (s, 0, 0), 14)
        for c in (400, 450, 505):
            r = np.interp(c, [335, 380, 545, 590], [1122, 1096, 988, 960])
            put_(c, r, s * (surface(c, r) + 9), (s, 0, .25), 9)
        for c in (1160, 1190):
            r = np.interp(c, [1120, 1215], [1012, 1042])
            put_(c, r, s * (surface(c, r) + 7), (s, 0, -.4), 8)
        for i in range(10):                      # the ring of the bit
            a, b_ = (2 * pi * k / 10 for k in (i, i + 1))
            x = s * (surface(146, 900) + 5)
            bar(p(146 + 15 * cos(a), 903 + 15 * sin(a), x), p(146 + 15 * cos(b_), 903 + 15 * sin(b_), x), 3.4, BRIGHT, None, 5)
    put_(331, 1118, 0, (0, -.1, 1), 27)
    return machine('Studs', np.zeros(3), 1.)


REIN = (528, 735)                               # his left hand, before the horn of the saddle


def reins():
    """Two reins from the bit to his hand; the rig stretches them between both."""
    n = 14
    for s in (1, -1):
        way = []
        for i in range(n + 1):
            u = i / n
            c, r = 148 + (REIN[0] - 148) * u, 914 + (REIN[1] - 914) * u + 74 * sin(pi * min(1, u * 1.15)) * (1 - u * .35)
            x = np.interp(u, [0, .25, .55, .8, .93, 1], [46, 74, 116, 104, 44, 9])
            way.append(p(c, r, s * x))
        for a, b in zip(way, way[1:]):
            bar(a, b, 5.2, WOOD, None, 5)
    return machine('Reins', np.zeros(3), 1.)


if __name__ == '__main__':
    left, right = stirrups()
    dict(Horse=horse(), Mane=mane(), Tail=tail(), Blanket=blanket(), Saddle=saddle(), StirrupL=left, StirrupR=right, Studs=studs(), Reins=reins())
    bpy.ops.wm.save_as_mainfile(filepath=str(work / 'WarhorseParts.blend'), compress=False)
    print('done', clock())
