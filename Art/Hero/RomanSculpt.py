"""The Roman legionary, stage 1: build his body, armour, weapons and centurion.

blender -b -P Art/Hero/RomanSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Roman-sheet.jpg
Writes  Library/Hero/RomanParts.blend (the legionary) and RomanChiefParts.blend (his centurion)

He has a gladius, a pilum and a tall shield; ArmsMan.cs shows those that he fights with.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

# -------------------------------------------------------------------------- body
g = Grid((-300, -118, -4), (300, 118, 796), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
turn = np.arctan2(g.x, g.z)
ARMOUR_F = [(222, 466, 558), (230, 446, 578), (238, 424, 600), (248, 409, 615), (262, 404, 620), (300, 409, 615), (340, 414, 609), (360, 416, 608), (400, 418, 606), (466, 418, 606),
            (490, 414, 610), (508, 407, 617)]
ARMOUR_S = [(222, 478, 562), (230, 470, 574), (240, 460, 584), (260, 448, 594), (280, 442, 599), (300, 438, 601), (340, 434, 599), (380, 433, 593), (420, 434, 589), (466, 434, 584),
            (490, 430, 586), (508, 427, 591)]
steel = hull(g, ARMOUR_F, side(ARMOUR_S), 2.35)
# Hoops around the waist, each over the edge of the next
relief = 3.2 * (1 - ((row - 349) / 23.2) % 1) * box(row, 349, 465, 1)
# The breastplate and the plates over the shoulders, in front and behind
relief = relief + 2.4 * box(row, 236, 347, 1.5) * (ax < 60)
inner, outer = np.interp(row, [240, 328], [50, 44]), np.interp(row, [240, 328], [97, 88])
relief = np.maximum(relief, 6.5 * box(ax, inner, outer, 1.2) * (row < 330))
relief = relief + 1.6 * np.maximum(box(ax, inner, inner + 5, 1), box(ax, outer - 5, outer, 1)) * (row < 330)
relief = relief + 4 * np.maximum(1 - ease(9, 11, np.hypot(ax - 82, row - 255)), 1 - ease(6, 8, np.hypot(ax - 74, row - 285)))
relief = np.maximum(relief, 8 * box(ax, 44, 57, 1) * box(row, 322, 362, 1.5))
# The clasps with their knots down the middle
for r in (291, 361, 386, 411, 435, 460):
    relief = np.maximum(relief, 5.5 * box(row, r - 5, r + 5, 1.2) * box(ax, -29, 29, 1.5))
relief = np.maximum(relief, 7.5 * box(ax, -8, 8, 2) * box(row, 366, 466, 3) * (.7 + .3 * np.cos((row - 361) * 2 * pi / 24.6)))
relief = np.maximum(relief, 7 * box(row, 461, 489, 1.2) + 2.5 * (1 - ease(7, 9, np.hypot(((turn / .27 + .5) % 1 - .5) * 27, row - 475))) * box(row, 461, 489, 1))
baldric = np.interp(row, [232, 505], [60, -104])
relief = np.maximum(relief, 7.5 * box(g.x - baldric, -9.5, 9.5, 1.2) * (row < 462))
steel = clip(steel - relief, g, 224, 507, 2.5)
steel = smax(steel, -clip(steel + 6, g, 488, None, 4), 2)
# The red scarf at his neck
scarf = hull(g, [(206, 474, 550), (218, 466, 558), (232, 456, 568), (250, 462, 562), (268, 482, 542)], side([(206, 484, 560), (218, 474, 568), (232, 464, 578), (250, 455, 580), (268, 446, 560)]), 2.2)
scarf = scarf - 1.6 * np.sin(row * .42 + 1.3 * np.sin(turn * 2) + turn)
scarf = clip(scarf, g, 212 - 5 * back, 270, 3)
scarf = smax(scarf, np.where(g.z > 0, row - 266 + ax * .55, row - 240), 3)
body = np.minimum(np.minimum(steel, scarf), rod(g, (0, Y(232), -4), (0, Y(190), 2), 34, 33))
print('armour', clock())

TUNIC_F = [(486, 416, 608), (512, 408, 616), (560, 400, 624), (620, 392, 631), (690, 384, 638), (710, 382, 640)]
TUNIC_S = [(486, 434, 586), (512, 437, 591), (560, 436, 598), (620, 432, 604), (690, 428, 609), (710, 427, 611)]
tunic = pleated(g, TUNIC_F, TUNIC_S, 696 + 5 * np.cos(turn * 5) - 8 * ease(70, 130, ax), 2.2, 486)
seat = clip(hull(g, [(500, 420, 604), (650, 414, 610)], side([(500, 446, 578), (650, 452, 584)]), 2.3), g, 498, 650, 14)
body = np.minimum(body, np.minimum(tunic, seat))
# The apron: five studded straps
for x in (-40, -20.5, 0, 19.5, 39):
    z = 90 - .0026 * x * x + np.interp(row, [480, 520, 660], [6, 4, 9])
    stud = 2 * (1 - ease(3, 4.6, np.hypot(g.x - x, (row - 503) % 16.8 - 8.4))) * (row < 640)
    strap = smax(np.abs(g.x - x) - 8.2, np.abs(g.z - z - 3) - 2.6 - stud, 1.2)
    tip = np.maximum(row - 672 + .9 * np.abs(g.x - x), 480 - row)
    body = np.minimum(body, smax(strap, tip, 1.5))
print('skirts', clock())

BREECH_F = [(600, 406, 498), (680, 406, 492), (720, 407, 487), (745, 405, 482), (770, 402, 479), (786, 401, 479), (800, 402, 478)]
BREECH_S = [(600, 452, 580), (680, 464, 572), (700, 468, 565), (720, 474, 562), (740, 479, 565), (760, 486, 569), (780, 492, 572), (800, 498, 574)]
SHIN_F = [(770, 410, 473), (800, 406, 471), (820, 405, 471), (840, 408, 466), (860, 410, 460), (880, 413, 457), (900, 415, 455), (930, 416, 452), (962, 414, 454)]
SHIN_S = [(770, 500, 572), (800, 502, 572), (820, 505, 573), (840, 508, 570), (860, 511, 565), (880, 513, 563), (900, 513, 561), (930, 505, 562), (962, 500, 564)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    cloth = hull(g, flip(BREECH_F), side(BREECH_S), 2.15)
    cloth = cloth - 2.2 * np.sin(row * .17 + g.x * s * .06 + 1.6 * np.sin(g.z * .05)) * box(row, 700, 780, 12)
    cloth = clip(cloth, g, 610, 792, 2)
    cloth = smax(cloth, -clip(cloth + 4.5, g, 776, None, 2), 1)
    shin = clip(hull(g, flip(SHIN_F), side(SHIN_S), 2.1), g, 765, 966, 3)
    shin = shin - 2 * np.abs(np.sin((row - 884) * pi / 14 + .5 * np.sin(np.arctan2(g.x * s - 78, g.z + 14)))) * box(row, 885, 934, 1.5)
    shoe, sole = sandal(g, s, 80, -12, 14, .97)
    legs = np.minimum(np.minimum(np.minimum(cloth, smin(shin, shoe, 6)), sole), 99 if legs is None else legs)
body = np.minimum(body, legs)
print('legs', clock())

limb = Limb('Roman')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
round_ = np.sqrt(across ** 2 + ahead ** 2)
way = np.arctan2(across, ahead)
bend, END = limb.s[ELBOW], limb.s[-2]
arm = round_ - bare(s, bend, END, 31, 18)
arm = smax(smax(arm, s - limb.s[-1] - 4, 3), 60 - s, 4)
sleeve = round_ - np.interp(s, [-20, 0, 60, 106], [42, 43, 40, 42]) - 1.6 * np.sin(way * 5 + s * .03) * ease(40, 100, s)
sleeve = smax(smax(sleeve, s - 104, 1.5), -30 - s, 6)
sleeve = smax(sleeve, -smax(round_ - 36, 90 - s, 2), 1.5)
# The lames over his shoulder: five hoops, each under the one before
lame = (s + 16) / 17.5
hoops = round_ - np.interp(s, [-20, 70], [47, 47.5]) - 3.6 * (lame % 1)
hoops = smax(smax(hoops, np.abs(s - 27.5) - 43, 1.2), 14 - across - 10 * ease(-10, 40, s), 2)
hoops = smax(hoops, -(round_ - 41), 1)
body = np.minimum(np.minimum(smin(body, sleeve, 5), arm), hoops)
body_ob = g.mesh(body, 'Body', 1, 12500)

# -------------------------------------------------------------------------- head
h = Grid((-116, -76, 746), (116, 92, 986), .95)
hr, hx = FLOOR - h.y, np.abs(h.x)
w = Warp(h, (160, 200, 224), 1.)
face = skull(w, False)
plain = face + 0
face = smin(face, rod(h, (0, Y(236), -2), (0, Y(190), 0), 32, 32), 5)

HELM_F = [(84, 500, 524), (88, 489, 535), (94, 481, 543), (106, 469, 555), (118, 464, 560), (130, 461, 563), (142, 459, 565), (156, 458, 566), (200, 460, 564)]
HELM_S = [(84, 490, 518), (88, 478, 528), (94, 467, 537), (106, 456, 549), (118, 449, 556), (130, 446, 560), (142, 444, 562), (156, 445, 563), (200, 452, 570)]
helm = hull(h, HELM_F, side(HELM_S), 2.05)
bowl = helm + 0
rim = np.interp(h.z, [-40, -14, -9, -5, 20, 25, 60], [204, 200, 178, 150, 146, 151, 151])
helm = helm - 3 * box(hr, 138, 152, 1) * (h.z > 20) - 1.6 * back.max() * box(np.abs((hr - 160) % 12 - 6), -1, 3, .8) * (h.z < -14) * (hr > 156)
helm = helm - 1.4 * np.abs(np.sin((hr - 92 + .012 * h.x ** 2) * .22)) * box(hr, 92, 118, 3) * (h.z > 20)       # brows of the bowl
helm = smax(clip(helm, h, 83, None, 2), hr - rim, 1.2)
helm = smax(helm, -smax(bowl + 3.6, 110 - hr, 4), 1)
q = np.sqrt((h.x / 54) ** 2 + ((h.z - 22) / 61) ** 2)
helm = np.minimum(helm, smax(smax((q - 1) * 54, np.abs(hr - 122 - .002 * h.x ** 2) - 3, 1.2), 24 - h.z, 2))                 # the ledge above the brow
q = np.sqrt((h.x / 74) ** 2 + ((h.z + 8) / 63) ** 2)
guard = smax(smax((q - 1) * 63, np.abs(hr - 203 + .16 * (h.z + 40)) - 2.2, 1.2), h.z + 6, 2)
helm = np.minimum(helm, smax(guard, -(np.hypot(h.x, h.z) - 40), 1))
for s in (1, -1):                                                               # brass around the ears
    ear = np.sqrt(((h.z - 8) / 17) ** 2 + ((hr - 166) / 23) ** 2) - 1
    helm = np.minimum(helm, smax(smax(np.abs(ear * 18) - 2.6, np.abs(h.x * s - 53.5) - 4.5, 1), np.maximum(hr - 180, 0), 1))
# Cheek guards that follow the face
opening = np.interp(hr, [148, 160, 170, 182, 200, 214, 228], [38, 34, 25, 31, 24, 17, 11])
cheek = smax(np.abs(plain - 4.5) - 2.1, opening - hx, 1.5)
cheek = smax(smax(cheek, np.interp(hr, [150, 200, 215, 230], [22, 19, 28, 44]) - h.z, 1.5), np.maximum(hr - 228, 146 - hr), 1.5)
for a, b in ((44, 158), (39, 186), (32, 210)):
    cheek = np.minimum(cheek, smax(np.hypot(h.y - Y(b), hx - a) - 4.4, np.abs(plain - 7) - 2, 1))
face = np.minimum(np.minimum(face, helm), cheek)
# The crest stands across: a brass box and the hair in it
dx, dy = h.x, h.y - Y(120)
far, way = np.hypot(dx, dy), np.arctan2(dx, dy)
arc = smax(smax(np.abs(far - 57) - 10.5, np.abs(h.z - 14) - 5, 1.5), np.abs(way) * 57 - 84, 1.5)
arc = arc - 1 * box(np.abs(far - 57), 6, 11, 1)
strand = 1.6 * np.sin(way * 58 + 2 * np.sin(far * .1)) + 1.2 * np.sin(way * 31 + 1)
hair = smax(smax(np.abs(far - 88) - 22 - 1.2 * strand, np.abs(h.z - 14) - np.interp(far, [66, 80, 104, 112], [6, 9, 12, 7]) - .5 * strand, 3), np.abs(way) * 88 - 134, 3)
crest = np.minimum(np.minimum(arc, hair), chain(h, [((0, Y(88), 14), 5.5), ((0, Y(74), 14), 6)], 1))
head_ob = h.mesh(smax(np.minimum(face, crest), hr - 240, 2), 'Head', 1, 9200, (2.5, 7))
print('head', clock())

# -------------------------------------------------------------------------- gear
e = Grid((-164, -48, 250), (160, 60, 600), 1.5)
er = FLOOR - e.y


def sheath(a, b, wide, thin):
    """A scabbard from its mouth a to its point b with three brass mounts; it lies flat on the hip."""
    a, b = np.array([a[0], Y(a[1]), a[2]], float), np.array([b[0], Y(b[1]), b[2]], float)
    d = (b - a) / np.linalg.norm(b - a)
    t = (e.x - a[0]) * d[0] + (e.y - a[1]) * d[1] + (e.z - a[2]) * d[2]
    long = np.linalg.norm(b - a)
    n = np.cross(d, (0, 0, 1.))
    n /= np.linalg.norm(n)
    m = np.cross(d, n)
    p, q = ((e.x - a[0]) * n[0] + (e.y - a[1]) * n[1] + (e.z - a[2]) * n[2]), ((e.x - a[0]) * m[0] + (e.y - a[1]) * m[1] + (e.z - a[2]) * m[2])
    taper = np.interp(t, [0, long * .8, long * .93, long - 6, long], [1, .86, .55, .3, .5])
    mount = 1.8 * (box(t, 0, 7, 1) + box(t, 15, 40, 1) + box(t, 60, 72, 1) + box(t, long * .76, long, 1))
    f = ((np.abs(p / (thin * taper + mount)) ** 3 + np.abs(q / (wide * taper + mount)) ** 3) ** (1 / 3) - 1) * thin * .8
    return smax(f, np.abs(t - long / 2) - long / 2, 1.5), a, d


SWORD, DAGGER = ((-107, 484, 6), (-145, 722, -10)), ((104, 484, 22), (138, 676, -22))
f1, *_ = sheath(*SWORD, 15, 8)
f2, at, d = sheath(*DAGGER, 14, 8)
gear = np.minimum(f1, f2)
p = lambda k: tuple(at - d * k)
gear = np.minimum(gear, np.minimum(chain(e, [(p(2), 8), (p(46), 7)], 1), np.minimum(ball(e, p(24), (9, 8, 11)), ball(e, p(54), (9, 8, 13)))))
gear_ob = e.mesh(gear, 'Gear', 1, 2400, (3, 8))
# The hilt in the scabbard, for a man who fights with the pilum
f1, at, d = sheath(*SWORD, 15, 8)
hilt = np.minimum(chain(e, [(p(8), 9), (p(52), 8)], 1), np.minimum(ball(e, p(6), (13, 9, 17)), ball(e, p(66), (13, 12, 13))))
hilt_ob = e.mesh(hilt, 'Hilt', 1, 420, (3, 8))


# ----------------------------------------------------------------------- his weapons
MM = .54


def gladius():
    bar((0, 0, -60), (0, 0, 52), 14, WOOD, 13, 10)
    for z in (-34, -10, 14):
        bar((0, 0, z - 5), (0, 0, z + 5), 16, WOOD, None, 10)
    bar((0, 0, -98), (0, 0, -60), 20, BRIGHT, 25, 12)
    bar((0, 0, -112), (0, 0, -98), 7, BRIGHT, 14, 8)
    plate([(52, -38), (52, 38), (66, 42), (80, 36), (80, -36), (66, -42)], 19, BRIGHT, 4, 2)
    out = [(80, 27), (230, 25), (400, 28), (500, 25), (600, 0)]
    pts, polys = [], []
    for z, y in out:
        pts += [(0, max(y, .1), z), (5, 0, z), (0, -max(y, .1), z), (-5, 0, z)]
    for i in range(len(out) - 1):
        a = i * 4
        polys += [(a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k) for k in range(4)]
    solid(pts, polys + [(0, 1, 2, 3)], STEEL)
    return machine('Rifle', np.array([0, 0, 0.]), MM)


def pilum():
    bar((0, 0, -820), (0, 0, 480), 14, WOOD, 15, 8)
    bar((0, 0, -900), (0, 0, -820), 4, STEEL, 16, 8)
    plate([(400, -26), (400, 26), (540, 20), (540, -20)], 20, WOOD, 4)
    bar((0, 0, 540), (0, 0, 575), 20, BRIGHT, 10, 8)
    bar((0, 0, 560), (0, 0, 1130), 8, STEEL, 6, 8)
    bar((0, 0, 1120), (0, 0, 1215), 15, STEEL, 1, 4)
    return machine('Spear', np.array([0, 0, 0.]), MM)


def scutum():
    """The tall shield, bent around him; z points away from the arm."""
    n, m, R = 12, 6, 430.
    W, H = 320., 500.
    back_ = lambda x: -R + np.sqrt(R * R - x * x)
    xs = np.linspace(-W, W, n + 1)
    ys = np.linspace(-H, H, m + 1)
    for k, thick, kind in ((0, 6, BLACK), (1, -6, WOOD)):
        pts = [(x, y, back_(x) + thick) for y in ys for x in xs]
        solid(pts, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)], kind)
    facing(0, (BLACK,))
    edge = [(x, -H) for x in xs] + [(W, y) for y in ys[1:]] + [(x, H) for x in xs[::-1][1:]] + [(-W, y) for y in ys[::-1][1:]]
    for (x0, y0), (x1, y1) in zip(edge, edge[1:]):
        bar((x0, y0, back_(x0)), (x1, y1, back_(x1)), 13, BRIGHT, None, 6)
    first = len(faces)
    rings = [(92, 4), (88, 12), (62, 14), (56, 40), (34, 62), (.5, 70)]
    for (r0, z0), (r1, z1) in zip(rings, rings[1:]):
        ring = lambda r, z: [(r * cos(2 * pi * i / 16), r * sin(2 * pi * i / 16), z) for i in range(16)]
        solid(ring(r0, z0) + ring(r1, z1), [(i, (i + 1) % 16, (i + 1) % 16 + 16, i + 16) for i in range(16)], STEEL if r0 < 90 else BRIGHT)
    facing(first, (STEEL, BRIGHT))
    return machine('Shield', np.array([0, 0, -46.]), MM)


fist, hold = grip('Fist', 8, False), grip('Hold', 8, False)
keep('Roman', dict(Body=body_ob, Head=head_ob, Gear=gear_ob, Hilt=hilt_ob, Fist=fist, Hold=hold, Rifle=gladius(), Spear=pilum(), Shield=scutum()))
keep('RomanChief', dict(Body=body_ob, Head=head_ob, Gear=gear_ob, Fist=fist, Hold=hold, Rifle=gladius(), Cape=cape('Roman')))
print('done', clock())
