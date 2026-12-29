"""The Albanian horseman of the Kalorësia, stage 1: build his body, gear and weapons.

blender -b -P Art/Hero/RiderSculpt.py              (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Rider-sheet.jpg
Writes  Library/Hero/RiderParts.blend

He is built on foot, as the sheet shows him. Cavalry.cs puts him into the saddle: the hoops of his skirt
are open in front and behind, so that each half goes with its thigh. His horse is Horse.py.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
from UckSculpt import kind, many
from WallSculpt import sweep, BOOT

CLOTH = 7                               # one more material beside those of Sheet.py
# Row, half the width, how far to the front and to the back
TRUNK = [(176, 34, 28, 38), (190, 60, 38, 50), (204, 90, 52, 60), (222, 101, 66, 66), (250, 99, 80, 70), (300, 92, 88, 71), (350, 91, 87, 68), (395, 88, 83, 62), (412, 87, 80, 59), (450, 91, 82, 60), (480, 96, 84, 64)]
SKIRT = [(462, 96, 84, 66), (500, 111, 88, 72), (560, 120, 90, 76), (610, 126, 92, 79), (650, 126, 90, 79), (692, 131, 89, 80)]
SEAT = [(455, 88, 76, 58), (500, 100, 78, 64), (540, 106, 78, 68), (600, 108, 66, 60)]
LEG = [(540, 0, 112, 76, 68), (585, 0, 117, 70, 62), (620, 7, 119, 64, 58), (650, 14, 120, 58, 56), (700, 28, 118, 42, 60), (735, 34, 118, 28, 64), (768, 42, 112, 14, 62), (790, 52, 106, 4, 56)]
CUFF = [(760, 34, 124, 24, 72), (790, 36, 127, 22, 74), (826, 42, 126, 18, 71), (836, 46, 124, 14, 68)]
GAP = [462, 480, 610, 690], [6, 22, 40, 26]     # half the opening of the hoops in front, by row
# The scabbard at his left hip, from the mouth to the tip: x, row, z and radius
CASE = [((99, 492, 62), 14.5), ((108, 532, 34), 15), ((120, 578, -4), 15), ((134, 624, -46), 14.5), ((150, 672, -92), 14), ((168, 722, -140), 12.5), ((182, 758, -174), 9), ((188, 771, -186), 4)]
HILT = np.array([92., Y(470), 78.])             # the middle of the guard while the sabre is in the scabbard


def under(g):
    """Trunk and shoulders together: what the mantle lies on. Also the arm's own coordinates."""
    limb = Limb('Rider')
    s, across, ahead, rad, *_ = limb.at(np.abs(g.x), g.y, g.z)
    trunk = sweep(g, TRUNK, 2.35)
    return trunk, smin(trunk, np.sqrt(across ** 2 + ahead ** 2) - rad, 14), limb, s, across, ahead, rad


def mantle_rows(g, row, ax):
    """The upper and the lower edge of the mantle, and how far down between them a place is."""
    k = ease(-14, 14, g.z)
    low = 212 - 6 * (ax / 118) ** 2 + k * (50 - 52 * (np.minimum(ax, 118) / 118) ** 2)
    top = 172 + k * (42 - 44 * np.minimum(ax / 80, 1) ** 1.4)
    return top, low, np.clip((row - top) / np.maximum(low - top, 6), 0, 1)


def arm_hole(row):
    return np.interp(row, [225, 250, 275, 300, 325, 342, 352], [60, 70, 75, 79, 85, 96, 130])


# -------------------------------------------------------------------------- body
def body():
    g = Grid((-316, -124, -4), (316, 116, 836), 2.)
    row, ax = FLOOR - g.y, np.abs(g.x)
    front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
    turn = np.arctan2(g.x, g.z)
    trunk, over, limb, s, across, ahead, rad = under(g)
    neck = rod(g, (0, Y(222), -4), (0, Y(150), 0), 34, 31)
    mail = smax(trunk, row - 482, 6)

    # Sleeves of mail, a strap round the upper arm, and the bracers: a plate outside, leather inside
    bend, wrist = limb.s[ELBOW], limb.s[-1]
    around, wide = np.arctan2(ahead, across), np.sqrt(across ** 2 + ahead ** 2)
    sleeve = wide - np.minimum(rad, np.interp(s, [0, 60, 130, 190, 230], [44, 41, 36, 32, 26])) - 1.0 * np.sin(s * .13 + around * 2)
    sleeve = sleeve - 3 * box(s, 84, 98, 1.2)
    a, z_ = bend + 14, wrist - 3
    inner = wide - np.interp(s, [a, z_], [30, 20]) - 2.6 * np.maximum.reduce([box(s, a + (z_ - a) * k, a + (z_ - a) * k + 9, 1) for k in (.16, .46, .76)])
    outside = np.cos(around - .2)
    plate_ = wide - np.interp(s, [a - 10, a + 30, z_ - 18, z_ + 4], [37, 35, 23.5, 27]) - 1.6 * np.maximum(box(s, z_ - 8, z_ + 5, 1), box(outside, .10, .24, .03))
    plate_ = np.where(outside > .08, plate_, 9)
    lean = 10 * outside
    guard = np.minimum(smax(inner, np.maximum(a - s, s - z_), 1.5), smax(plate_, np.maximum(a - lean - s, s - z_ - 4), 1.5))
    sleeve = smax(smax(sleeve, s - a - 12, 3), -24 - s, 12)
    f = np.minimum(smin(mail, sleeve, 10), np.minimum(neck, guard))

    # Breast and back plate, cut out round the arms, with a ridge in the middle and buckles at the side
    cut = np.maximum(ax - arm_hole(row), np.maximum(206 - row, row - 414))
    ridge = 3.5 * np.exp(-(ax / 14) ** 2) * front * box(row, 262, 412, 20)
    armour = smax(trunk - 5.5 - ridge - 2.2 * box(cut, -7, 0, 1), cut, 2)
    f = np.minimum(f, armour)
    for r in (338, 362, 386):
        f = np.minimum(f, np.maximum(trunk - 9.5, np.maximum(np.abs(row - r) - 5, np.abs(g.z - 4) - 17)))
    collar = smax(smax(np.hypot(g.x / 1.05, g.z + 2) - np.interp(row, [186, 214, 232], [38, 42, 52]) - 1.5 * box(row, 186, 193, 1), np.maximum(188 + 10 * front * (ax < 16) - row, row - 232), 1.5), -99 + 0 * row, 1)
    f = np.minimum(f, collar)

    # The mantle: red cloth laid round his neck and over the plates, in deep folds
    top, low, way = mantle_rows(g, row, ax)
    fold = np.sin(way * 13 + .9 * np.sin(turn * 2 + .8) + .02 * g.x)
    mantle = smin(over, neck - 6, 24) - 11 - 3.4 * fold - 4 * np.sin(way * pi)
    mantle = smax(smax(mantle, np.maximum(top - row, row - low), 6), ax - 122, 16)
    f = np.minimum(f, mantle)

    # Sash and belts
    waves = 1.8 * np.sin(row * .36 + 1.4 * np.sin(turn * 2)) + .8 * np.sin(row * .8 + turn * 3)
    f = np.minimum(f, smax(trunk - 7 - waves, np.maximum(406 - row, row - 474), 4))
    q = row - 4 * np.sin(turn)
    f = np.minimum(f, smax(trunk - 13.5 - 1.2 * np.maximum(box(q, 425, 429, 1), box(q, 446, 450, 1)), np.maximum(424 - q, q - 451), 1.5))
    q = row - 462 - .17 * g.x * front - 10 * back * (g.x > 0)            # the sword belt, lower on his left
    f = np.minimum(f, smax(trunk - 13, np.abs(q) - 7, 1.5))

    # Hoops of steel over mail over a leather hem, open in front and behind
    skirt = sweep(g, SKIRT, 2.3)
    split = np.where(g.z > 0, np.interp(row, *GAP), np.interp(row, [462, 540, 692], [-4, 4, 14])) - ax
    under_ = skirt + 3 - 1.2 * np.sin(turn * 15 + np.sin(row * .02)) * ease(560, 690, row)
    leather = smax(smax(under_, -(under_ + 5), 1), np.maximum(split - 4, np.maximum(462 - row, row - 692)), 1.5)
    leather = np.minimum(leather, smax(smax(under_ - 2.2, -(under_ + 5), 1), np.maximum(np.abs(split - 1) - 5, np.maximum(466 - row, row - 692)) + 99 * (g.z < 0), 1))
    chain_ = smax(smax(under_ - 3, -(under_ + 3), 1), np.maximum(split + 4, np.maximum(462 - row, row - 656 - 1.5 * np.sin(turn * 24))), 1.5)
    step = (row - 470) / 27.5
    lame = np.clip(np.floor(step), 0, 4)
    hoop = skirt - 6 - 3.4 * (step - lame) - 1.4 * box(step - lame, .86, 1.0, .02)
    hoop = smax(smax(hoop, -(skirt + 1), 1), np.maximum(split + 1 + 6 * ease(2.4, 5, step), np.maximum(468 - row, row - 607)), 1.5)
    f = np.minimum(f, np.minimum(np.minimum(leather, chain_), hoop))

    seat = clip(sweep(g, SEAT, 2.3) + 24 * ease(548, 588, row) ** 1.4, g, 470, 590, 8)
    legs = None
    for k in (1, -1):
        leg = sweep(g, LEG, 2.2, k)
        swell = 2.6 * np.sin(row * .15 + g.x * k * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 690, 772, 12)
        leg = clip(leg - swell, g, 545, 800, 4)
        shaft = clip(sweep(g, BOOT, 2.2, k) - 1.6 * np.sin(row * .16 + g.x * k * .06) * box(row, 858, 925, 10), g, 800, 966, 2)
        cuff = clip(sweep(g, CUFF, 2.2, k) - 1.6 * np.maximum(box(row, 768, 773, 1), box(row, 822, 828, 1)), g, 766 + 3 * np.sin(turn * 2), 830, 2)
        cuff = smax(cuff, -clip(sweep(g, CUFF, 2.2, k) + 7, g, 700, 782, 2), 1)
        shoe, welt = foot(g, k, 91, -18, 15, .99)
        strap = smax(np.minimum(shoe, sweep(g, BOOT, 2.2, k)) - 3.2, np.abs(row - 942 + .12 * (g.z + 10)) - 5, 1)
        strap = np.maximum(strap, np.abs(g.x * k - 91) - 60)
        # The spur behind his heel: a bar with a small star
        spur = np.minimum(rod(g, (k * 82, Y(944), -50), (k * 78, Y(938), -84), 4.5, 3.2), np.maximum(np.hypot(g.y - Y(937), g.z + 92) - 8.5 - 3 * np.cos(6 * np.arctan2(g.y - Y(937), g.z + 92)), np.abs(g.x - k * 77) - 2.6))
        mine = many([leg, cuff, smin(shaft, shoe, 6), welt, strap, spur])
        legs = mine if legs is None else np.minimum(legs, mine)
    f = np.minimum(f, smin(seat, legs, 6))
    return g.mesh(f, 'Body', 1, 17000)


def pauldrons():
    """A plate with an eagle over each shoulder and three narrow ones below it."""
    out = []
    g = Grid((56, -100, 640), (204, 76, 806), 1.5)
    trunk, over, limb, s, across, ahead, rad = under(g)
    bow = .0030 * (g.z + 18) ** 2                # the lower edges are round
    shapes = []
    for a, z_, off in ((-46, 32, 15), (22, 48, 11.5), (38, 64, 9.5), (54, 80, 7.5)):
        p = over - off - 2 * box(s + bow, z_ - 6, z_, 1)
        area = np.maximum(np.maximum(a - s, s + bow - z_), np.maximum(np.abs(g.z + 18) - 56, np.maximum(74 - g.x, -across - 12)))
        shapes.append(smax(smax(p, area, 2.5), -(over - off + 5), 1))
    left = kind(g.mesh(many(shapes), 'Pauldrons', 1, 2400, (3, 8)), 0)
    me = left.data.copy()
    for v in me.vertices:
        v.co.x *= -1
    me.flip_normals()
    right = bpy.data.objects.new('PauldronRight', me)
    bpy.context.scene.collection.objects.link(right)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (left, right):
        ob.select_set(True)
    bpy.context.view_layer.objects.active = left
    bpy.ops.object.join()
    return left


# -------------------------------------------------------------------------- head
HELM = [(37, 8, 8), (41, 18, 19), (48, 29, 31), (58, 39, 43), (70, 47, 52), (84, 52, 57.5), (100, 53.5, 59.5), (114, 54, 60)]     # row, half the width, half the depth

HOOD = [(100, 50, 49, 47), (130, 53, 50, 50), (160, 58, 50, 54), (184, 66, 50, 60), (204, 78, 52, 68), (222, 90, 56, 76)]


def head():
    h = Grid((-92, -112, 752), (92, 96, 976), .9)
    hr, hx = FLOOR - h.y, np.abs(h.x)
    w = Warp(h, (122, 163, 191), -1.)
    face = skull(w, False)
    face = smin(face, rod(h, (0, Y(222), -4), (0, Y(170), 0), 33, 32), 5)
    strand = np.sin(h.x * 1.1 + 1.6 * np.sin(hr * .16 + h.z * .1)) * .5
    for s in (1, -1):                           # a moustache that turns up at its ends
        face = smin(face, chain(h, [((s * 1, Y(154), 74), 4.2), ((s * 10, Y(155.5), 73), 5.6), ((s * 20, Y(160), 66), 5), ((s * 29, Y(160.5), 58), 3.2), ((s * 35, Y(155), 53), 1.6)], 2) - .35 * strand, 1.5)
    c, m = -4., 9.                              # the middle of the helmet
    way = np.arctan2(h.x, h.z - m)
    t = np.array(HELM, float)
    a, b = (np.interp(hr, t[:, 0], t[:, i]).astype(np.float32) for i in (1, 2))
    bowl = (np.sqrt((h.x / a) ** 2 + ((h.z - m) / b) ** 2) - 1) * np.minimum(a, b)
    cross = np.maximum(box(hx, -1, 8.5, 1), box(np.abs(h.z - m), -1, 8.5, 1) * (hr < 92))
    helm = bowl - 2.4 * cross - 3 * box(hr, 89, 113, 1) - 1.4 * np.maximum(box(hr, 89, 93, .8), box(hr, 109, 113, .8))
    helm = smax(clip(helm, h, 36, 113.5, 1.5), -smax(bowl + 5, 80 - hr, 2), 1)
    helm = smin(helm, chain(h, [((0, Y(38), m), 7), ((0, Y(31), m), 3)], 1), 2)
    nasal = smax(np.abs(h.z - np.interp(hr, [92, 112, 150], [70, 72, 80])) - 2.2, np.maximum(hx - np.interp(hr, [92, 112, 124, 140, 147, 152], [11, 9, 5.5, 6.5, 7, 2]), np.maximum(92 - hr, hr - 151)), 1.2)
    helm = np.minimum(helm, nasal)
    # Mail from the band to the shoulders, open in front of his face
    hood = sweep(h, HOOD, 2.2) - 1.1 * np.sin(hr * .10 + 1.7 * np.sin(way * 3)) * ease(150, 185, hr) - .35 * np.sin(hr * 1.15 + .5 * np.sin(way * 6))
    hood = smax(clip(hood, h, 104, None, 2), hr - 222, 2)
    hood = smax(hood, -(hood + 6), 1.5)
    opening = np.maximum(hx - np.interp(hr, [104, 150, 190, 222], [38, 37, 42, 52]), 14 - h.z)
    hood = smax(hood, -opening, 2)
    face = smax(face, -30 - h.z, 6)
    f = np.minimum(np.minimum(face, hood), helm)
    return h.mesh(smax(f, hr - 226, 2), 'Head', 1, 9500, (2.5, 7))


# -------------------------------------------------------------------------- gear
def depth(x, row, off):
    """The place in front of his trunk."""
    r, a, q = (np.interp(row, [t[0] for t in TRUNK], [t[i] for t in TRUNK]) for i in range(3))
    return q * (1 - min(1, abs(x) / a) ** 2.35) ** (1 / 2.35) + off


def gear():
    e = Grid((-110, -204, 200), (212, 128, 604), 1.7)
    row = FLOOR - e.y
    u, v = np.abs(e.x - 2) - 15, np.abs(row - 438) - 13                     # the buckle
    z = depth(0, 438, 15)
    parts = [smax(smax(np.maximum(u, v), -np.maximum(u + 5, v + 5), 1.5), np.abs(e.z - z - 1) - 3, 1.5)]
    # The end of the belt hangs over the hoops
    lie = np.interp(row, [446, 480, 565], [96, 100, 109])
    parts.append(smax(smax(np.abs(e.z - lie + .06 * (e.x + 62)) - 2.6, np.abs(e.x + 62) - 8.5 - 2 * box(row, 536, 570, 1), 1.5), np.maximum(446 - row, row - 562 - 8 * (1 - np.abs(e.x + 62) / 9)), 1.5))
    for p, q in (((101, 468, 20), (108, 530, 40)), ((97, 470, -30), (126, 594, -18))):       # two straps carry the scabbard
        parts.append(rod(e, (p[0], Y(p[1]), p[2]), (q[0], Y(q[1]), q[2]), 4))
    belts = e.mesh(many(parts), 'Gear', 1, 1700, (3, 8))
    case = chain(e, [((x, Y(r), z), k) for (x, r, z), k in CASE], 3, (.62, 1, 1))
    at = lambda t: tuple(np.array([np.interp(t, range(len(CASE)), [p[i] if i != 1 else Y(p[1]) for p, _ in CASE]) for i in range(3)]))
    for t in (0, .95, 2.1):
        case = np.minimum(case, rod(e, at(t), at(t + .22), 17.6, None, (.66, 1, 1)))
    return kind(belts, 0), kind(e.mesh(case, 'Case', 1, 900, (3, 8)), 0)


def brooch():
    """Three discs of gold that hold the mantle."""
    n = 18
    for x, r, big in ((-48, 236, 17), (-60, 256, 10), (62, 252, 11)):
        z = depth(x, r, 21 if big > 12 else 12)
        tilt = -x * .0055
        ring = lambda q, d: [(x + q * cos(2 * pi * i / n) - d * tilt, Y(r) + q * sin(2 * pi * i / n), z + d + q * cos(2 * pi * i / n) * tilt) for i in range(n)]
        levels = [(big, -5), (big, 1), (big * .9, 4), (big * .74, 4), (big * .70, 2.4), (big * .36, 5), (.5, 6)]
        pts = sum((ring(q, d) for q, d in levels), [])
        solid(pts, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(levels) - 1) for i in range(n)] + [tuple(range(len(pts) - n, len(pts)))], BRIGHT)
    return machine('Brooch', np.zeros(3), 1.)


def handle(m):
    """Grip, pommel and guard of the sabre. m puts a point (across, along the edge, along the blade) in its place."""
    first = len(verts)
    bar((0, -4, -70), (0, 1, -34), 10.5, WOOD, 9.5, 10, .72)
    bar((0, 1, -34), (0, 0, 4), 9.5, WOOD, 10.5, 10, .72)
    bar((0, -4, -68), (0, -13, -92), 12, STEEL, 13, 10, .75)
    bar((0, -13, -92), (0, -19, -96), 13, STEEL, 7, 10, .75)
    for s in (1, -1):
        bar((0, 0, 9), (0, s * 40, 9), 6.5, STEEL, 4.2, 8)
        bar((0, s * 40, 9), (0, s * 48, 9), 7, STEEL, 3, 8)
    plate([(-14, 0), (9, 14), (34, 0), (9, -14)], 9.5, STEEL, 2)
    for i in range(first, len(verts)):
        verts[i] = tuple(m(np.array(verts[i], float)))


def hilt():
    """What sticks out of the scabbard as long as the sabre is in it."""
    way = np.array(CASE[1][0], float) - np.array(CASE[0][0], float)
    way[1] *= -1
    way /= np.linalg.norm(way)
    out = np.array([1., 0, 0]) - way * way[0]
    out /= np.linalg.norm(out)
    edge = np.cross(way, out)
    handle(lambda p: HILT + out * p[0] + edge * p[1] + way * p[2])
    return machine('Hilt', np.zeros(3), 1.)


def sabre():
    """In the hand: z runs to the point, the edge looks down (-y)."""
    handle(lambda p: p + (0, 0, 44))
    n = 11
    pts = []
    for t in np.linspace(0, 1, n):              # the blade curves up from the middle on
        z, bow = 56 + 372 * t, 92 * max(0, t - .22) ** 2 / .61
        half = np.interp(t, [0, .7, .88, 1], [13.5, 12.5, 9, .4])
        z -= bow * .12
        pts += [(3, bow + half, z), (-3, bow + half, z), (2.4, bow, z), (-2.4, bow, z), (0, bow - half, z)]
    polys = []
    for i in range(n - 1):
        a, b = i * 5, i * 5 + 5
        polys += [(a, a + 1, b + 1, b), (a, a + 2, b + 2, b), (a + 1, a + 3, b + 3, b + 1), (a + 2, a + 4, b + 4, b + 2), (a + 3, a + 4, b + 4, b + 3)]
    solid(pts, polys + [(0, 1, 3, 4, 2), tuple(5 * n - 5 + k for k in (0, 1, 3, 4, 2))], STEEL)
    return machine('Sabre', np.zeros(3), 1.)


# The lance: z runs from the hand to the point. Its flag flies back from below the blade.
LANCE = -420, 760, 960                          # butt, end of the shaft, point
FLAG = 640, 736, 196                            # lower and upper edge along the shaft, length


def lance():
    lo, hi, tip = LANCE
    bar((0, 0, lo + 40), (0, 0, hi), 8.4, WOOD, 7.4, 8)
    bar((0, 0, lo + 40), (0, 0, lo + 50), 12.5, STEEL, 12.5, 8)
    bar((0, 0, lo + 40), (0, 0, lo), 10.5, STEEL, 3, 8)
    bar((0, 0, hi - 4), (0, 0, hi + 8), 10.5, STEEL, None, 8)
    bar((0, 0, hi + 6), (0, 0, hi + 56), 7.8, STEEL, 8.6, 8)
    a, b = hi + 52, hi + 74
    solid([(6.5, 0, a), (-6.5, 0, a), (0, 7, a), (0, -7, a), (8, 0, b), (-8, 0, b), (0, 21, b), (0, -21, b), (0, 0, tip)],
          [(0, 2, 6, 4), (2, 1, 5, 6), (1, 3, 7, 5), (3, 0, 4, 7), (4, 6, 8), (6, 5, 8), (5, 7, 8), (7, 4, 8), (0, 3, 1, 2)], STEEL)
    return machine('Lance', np.zeros(3), 1.)


def flag():
    """The red flag with the eagle and a forked end; Cavalry.cs lets it wave with three bones."""
    lo, hi, long = FLAG
    nu, nv = 14, 8
    pts, faces_ = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv * 2 - 1
            reach = long * (1 - .40 * (1 - abs(v)))              # the fork
            wide = 1 + .10 * u
            pts.append((0., -6 - u * reach, (lo + hi) / 2 + v * (hi - lo) / 2 * wide * (1 - .16 * ease(.7, 1, np.array(u)))))
    for j in range(nv):
        for i in range(nu):
            k = j * (nu + 1) + i
            faces_ += [(k, k + 1, k + nu + 2), (k, k + nu + 2, k + nu + 1)]
    return sheet_of('Flag', pts, faces_, np.ones(len(pts)))


def sheet_of(name, pts, faces_, dark):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, -z, y) for x, y, z in pts], [], faces_)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    me.shade_smooth()
    me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(dark, .3, 1).astype(np.float32))
    return kind(ob, CLOTH)


CAPE_TOP, CAPE_HEM, CAPE_SIDE = 196, 706, 612    # rows of the cape: its upper edge, its hem in the middle and at the edges
CAPE_WIDE = [196, 300, 420, 620, 706], [104, 122, 136, 160, 168]
CAPE_DEEP = [196, 216, 260, 350, 520, 706], [-78, -92, -100, -103, -108, -122]


def cape_place(a, t):
    """Across from -1 to 1 and down from 0 to 1: row, x and z."""
    row = CAPE_TOP + (CAPE_HEM - (CAPE_HEM - CAPE_SIDE) * abs(a) ** 1.7 - CAPE_TOP) * t
    wave = cos(a * 5 * pi + .5) * .6 + .4 * cos(a * 9 * pi + 2)
    z = np.interp(row, *CAPE_DEEP) + 22 * abs(a) ** 2.6 * (1 - .4 * t) - 8 * wave * min(1, t * 3)
    return row, a * np.interp(row, *CAPE_WIDE), z, wave


def cloak():
    nu, nv = 32, 26
    pts, dark = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, t = i / nu * 2 - 1, j / nv
            row, x, z, wave = cape_place(a, t)
            pts.append((x, Y(row), z))
            dark.append(.80 - .20 * wave * min(1, t * 3))
    faces_ = [f for j in range(nv) for i in range(nu) for k in [j * (nu + 1) + i] for f in ((k, k + 1, k + nu + 2), (k, k + nu + 2, k + nu + 1))]
    return sheet_of('Cape', pts, faces_, np.array(dark))


if __name__ == '__main__':
    fist, hold = grip('Fist', 9, False), grip('Hold', 7, False)
    belts, case = gear()
    keep('Rider', dict(Body=body(), Head=head(), Pauldrons=pauldrons(), Gear=belts, Case=case, Brooch=brooch(), Hilt=hilt(),
                       Sabre=sabre(), Lance=lance(), Flag=flag(), Cape=cloak(), Fist=fist, Hold=hold))
    print('done', clock())
