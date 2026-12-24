"""The Ottoman soldier of the fifteenth century, stage 1: build his body, gear, weapons and commander.

blender -b -P Art/Hero/OttomanSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Ottoman-sheet.jpg
Writes  Library/Hero/OttomanParts.blend (the soldier) and OttomanChiefParts.blend (his commander)

The soldier has a sabre, a spear and a round shield; ArmsMan.cs shows those that he fights with.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

# -------------------------------------------------------------------------- body
g = Grid((-300, -124, -4), (300, 128, 812), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
turn = np.arctan2(g.x, g.z)
VEST_F = [(192, 470, 554), (200, 446, 578), (208, 420, 604), (218, 402, 622), (240, 400, 624), (300, 404, 620), (345, 407, 617), (411, 409, 615), (481, 409, 615), (500, 402, 622)]
VEST_S = [(192, 476, 568), (200, 472, 580), (215, 468, 590), (240, 458, 599), (270, 446, 604), (300, 439, 604), (330, 435, 601), (352, 433, 595), (390, 432, 585),
          (411, 431, 583), (481, 430, 584), (500, 428, 590)]
vest = hull(g, VEST_F, side(VEST_S), 2.35)
# The armour lies over the coat, cut out around the arms; at the back it is a plate.
edge = np.interp(row, [225, 246, 270, 300, 325, 345, 360], [58, 70, 76, 79, 84, 96, 130])
neckline = np.where(g.z > 0, 246 - 12 * ease(20, 62, ax), 232 - 5 * ease(20, 62, ax))
armour = ease(neckline - 1.5, neckline + 1.5, row) * (1 - ease(edge - 1.5, edge + 1.5, ax)) * (row < 412)
relief = 3.4 * armour
rim = armour * np.maximum(1 - ease(3.5, 5, np.abs(edge - ax)), 1 - ease(3.5, 5, np.abs(row - neckline)))
relief = relief + 1.8 * rim * (row < 345)
low = 342 - 12 * (1 - (np.minimum(ax, 70) / 70) ** 2)
relief = relief + 2.6 * back * armour * (1 - ease(low - 1.5, low + 1.5, row))
# Leather over the shoulders, clasps in the middle
shoulder = np.interp(row, [196, 226, 256], [52, 58, 66])
relief = np.maximum(relief, 6 * box(ax - np.where(g.z > 0, shoulder, np.interp(row, [196, 256], [66, 52])), -10, 10, 1.2) * (row < 257))
for r, w in ((237, 26), (269, 29), (396, 29)):
    relief = relief + 3.4 * front * box(row, r - 5, r + 5, 1.2) * box(g.x, -w, w, 2)
# The sash is wound around him three times.
wound = np.sin((row - 411) * .27 + .5 * np.sin(turn * 2 + .6) + 1.4 * np.sin(turn)) * .8 + 1.2 * np.abs(np.sin((row - 411) * pi / 24))
relief = np.where((row > 409) & (row < 483), 4.5 + 1.8 * wound, relief)
vest = clip(vest - relief, g, 198, 486, 3)
# Stand-up collar, open in front
collar = hull(g, [(186, 473, 551), (200, 470, 554), (226, 462, 562)], side([(186, 482, 562), (200, 474, 566), (226, 462, 578)]), 2.15)
collar = smax(collar, -(collar + 5), 1)
collar = clip(collar, g, 188 + 0 * row, 226, 1.5)
collar = smax(collar, -np.maximum(np.interp(row, [188, 214, 230], [17, 5, 1]) - ax, -g.z), 1.5)
body = np.minimum(np.minimum(vest, collar), rod(g, (0, Y(222), -4), (0, Y(170), 2), 35, 33))
print('chest', clock())


def skirt(front_t, side_t, hem, gather, top):
    f = hull(g, front_t, side(side_t), 2.3)
    fold = np.sin(turn * 13 + 1.2 * np.sin(row * .012)) + .5 * np.sin(turn * 23 + 2)
    f = f - gather * fold * ease(top, top + 40, row) * (.45 + .55 * ease(top + 60, 760, row))
    f = smax(f, -(f + 4.5), 1)
    f = clip(f, g, top, None, 2)
    return smax(f, row - hem, 1.5)


# The brocade coat below the sash: open in front, a slit in the back and one at each side
COAT_F = [(476, 412, 612), (490, 404, 620), (512, 398, 626), (560, 389, 635), (610, 379, 645), (672, 367, 657), (704, 362, 662)]
COAT_S = [(476, 432, 582), (490, 428, 588), (512, 425, 595), (560, 424, 604), (610, 422, 612), (672, 414, 621), (704, 411, 624)]
coat = skirt(COAT_F, COAT_S, np.where(g.z > 0, np.interp(ax, [40, 146], [699, 676]), 684 - 6 * ease(30, 130, ax)), 1.3, 476)
gap = np.where(g.z > 0, np.interp(row, [478, 520, 704], [15, 16, 38]) - ax, np.interp(row, [566, 690], [-3, 17]) - ax)
coat = smax(coat, gap, 1.5)
coat = smax(coat, np.interp(row, [566, 690], [-3, 10]) - np.abs(g.z + 4) - 99 * (ax < 80), 1.5)
UNDER_F = [(476, 416, 608), (512, 405, 619), (560, 397, 627), (672, 380, 644), (745, 370, 654), (775, 366, 658)]
UNDER_S = [(476, 436, 578), (512, 432, 588), (560, 431, 597), (672, 424, 612), (745, 423, 618), (775, 421, 620)]
under = skirt(UNDER_F, UNDER_S, np.where(g.z > 0, np.interp(ax, [24, 140], [774, 748]), 766 - 12 * ease(40, 130, ax)), 1.6, 476)
under = smax(under, np.where(g.z > 0, np.interp(row, [490, 560, 775], [-3, 5, 25]) - ax, -9), 1.5)
seat = clip(hull(g, [(478, 418, 606), (640, 414, 610)], side([(478, 440, 574), (640, 448, 586)]), 2.3), g, 478, 650, 14)
body = np.minimum(np.minimum(body, coat), np.minimum(under, seat))
# Ends of the sash that hang down over the coat
face_z = lambda r, x: 100 - .0022 * x * x + np.interp(r, [476, 500, 640], [-4, 4, 6])
for s, half, r1, r2 in ((-1, 16, 582, 602), (1, 16, 596, 578)):
    mid = s * 63.
    end = r1 + (r2 - r1) * np.clip((g.x - mid) / (2 * half) + .5, 0, 1)
    q = np.abs(g.x - mid) - half * np.interp(row, [470, 520, 600], [.8, .85, 1])
    d = np.abs(g.z - face_z(row, mid) - 5 - 1.6 * np.sin((g.x - mid) * .42)) - 3
    body = np.minimum(body, smax(smax(smax(d, q, 1.5), row - end, 1.5), 466 - row, 1.5))
print('skirts', clock())

LEG_F = [(600, 404, 500), (700, 402, 498), (750, 397, 494), (766, 396, 493), (778, 393, 489), (788, 394, 487), (798, 400, 483), (806, 402, 478)]
LEG_S = [(600, 455, 580), (700, 470, 578), (750, 480, 580), (766, 484, 583), (780, 485, 586), (790, 489, 586), (806, 494, 580)]
BOOT_F = [(790, 400, 483), (806, 401, 479), (822, 401, 474), (846, 403, 470), (870, 405, 465), (894, 405, 461), (930, 406, 460), (962, 408, 462)]
BOOT_S = [(790, 492, 584), (810, 496, 581), (834, 501, 581), (858, 505, 580), (882, 507, 575), (906, 506, 574), (930, 501, 574), (962, 498, 576)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    leg = hull(g, flip(LEG_F), side(LEG_S), 2.15)
    leg = leg - 2.4 * np.sin(row * .2 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 755, 800, 8)
    leg = clip(leg, g, 610, 806, 4)
    shaft = hull(g, flip(BOOT_F), side(BOOT_S), 2.15)
    shaft = shaft - 2 * np.sin(row * .20 + g.x * s * .06 + 1.3 * np.sin(g.z * .07)) * box(row, 868, 925, 8)
    top = 798 - 6 * front * (1 - ease(4, 34, np.abs(g.x * s - 74)))
    shaft = smax(clip(shaft, g, None, 966, 2), top - row, 2)
    shaft = smax(shaft, -clip(shaft + 5, g, None, 811, 2), 1)
    shoe, welt = foot(g, s, 82, -17, 13, 1.05, .09)
    legs = np.minimum(np.minimum(np.minimum(leg, smin(shaft, shoe, 6)), welt), 99 if legs is None else legs)
body = np.minimum(body, legs)
print('legs', clock())

limb = Limb('Ottoman')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
round_ = np.sqrt(across ** 2 + ahead ** 2)
# Brocade sleeve to the elbow, mail below it, then the bracer with its steel plate
arm = round_ - np.minimum(rad, np.interp(s, [90, 130, 175, 200], [44, 34, 31.5, 29]))
arm = arm - .8 * np.sin(s * .28 + 1.2 * np.sin(across * .1)) * box(s, 125, 165, 5)
sleeve = round_ - np.interp(s, [-20, 0, 60, 128], [42, 43, 42, 43]) - 1.4 * np.sin(np.arctan2(across, ahead) * 5 + s * .03) * ease(40, 110, s) - 1.6 * box(s, 108, 126, 1)
sleeve = smax(smax(sleeve, s - 126, 1.5), -30 - s, 6)
sleeve = smax(sleeve, -smax(round_ - 37, 112 - s, 2), 1.5)
way = np.arctan2(across, ahead)
END = limb.s[-2]
plate_ = box(s, 163, END - 2, 1.2) * box(way, -.35, 2.2, .06)
flare = np.maximum(ease(END - 34, END + 6, s) * 3, 0)
arm = arm - (3.2 + flare) * plate_ - 2 * np.maximum(box(s, 176, 187, 1.2), box(s, END - 24, END - 14, 1.2)) * (1 - plate_)
arm = smax(smax(arm, s - END - 6 * box(way, .1, 1.9, .3), 2), 90 - s, 4)
arm = smax(arm, -smax(round_ - rad + 4, END - 10 - s, 2), 1.5)
body = np.minimum(smin(body, sleeve, 6), arm)
seam = np.abs(ax - np.interp(row, [205, 230, 330], [112, 113, 106]))
body = body - 2.2 * (1 - ease(2.6, 4, seam)) * box(row, 206, 326, 4) * (np.abs(g.z) < 90)
body_ob = g.mesh(body, 'Body', 1, 11500)

# -------------------------------------------------------------------------- head
h = Grid((-86, -102, 752), (86, 122, 976), .9)
hr, hx = FLOOR - h.y, np.abs(h.x)
w = Warp(h, (128, 170, 196), -3.)
face = skull(w, True)
face = smin(face, rod(h, (0, Y(222), -4), (0, Y(170), 0), 33, 33), 5)
face = smax(face, -29 - h.z, 6)                                  # nothing of him comes through the mail
HOOD_F = [(104, 460, 564), (150, 457, 567), (172, 454, 570), (184, 448, 576), (198, 438, 586), (212, 430, 594), (230, 424, 600)]
HOOD_S = [(104, 456, 560), (150, 460, 561), (172, 462, 566), (184, 463, 574), (198, 464, 585), (212, 464, 592), (230, 462, 598)]
hood = hull(h, HOOD_F, side(HOOD_S), 2.25)
way = np.arctan2(h.x, h.z - 19)
hood = hood - 1.3 * np.sin(hr * .10 + 1.7 * np.sin(way * 3)) * ease(150, 185, hr) - .35 * np.sin(hr * 1.15 + .5 * np.sin(way * 6))
hood = smax(clip(hood, h, 110, None, 2), hr - np.interp(h.z, [-60, -20, 40], [219, 226, 229]) - 1.5 * np.sin(way * 14), 1.5)
hood = smax(hood, -(hood + 6), 1.5)
opening = np.maximum(hx - np.interp(hr, [110, 176, 200, 230], [38, 38, 42, 53]), 26 - h.z)
hood = smax(hood, -opening, 2)
face = np.minimum(face, hood)
for s in (1, -1):
    # Ear guards of steel with a round boss
    u, v, d = h.z - 20, h.y - Y(148), h.x * s - 52
    shield = np.sqrt((u / np.interp(v, [-28, -8, 26], [14, 23, 24])) ** 2 + (v / 27) ** 4) - 1
    guard = smax(shield * 18, np.abs(d + .006 * u * u) - 2.4, 1.2)
    guard = guard - 1.1 * box(shield, -.17, 0, .03)
    guard = np.minimum(guard, ball(h, (s * 53.5, Y(144), 20), (3.6, 8, 8)))
    face = np.minimum(face, guard)

HELM_F = [(27, 507.5, 516.5), (34, 504, 520), (41, 500, 524), (48, 496, 528), (54, 489, 535), (60, 481, 543), (68, 472, 552), (76, 466, 558), (85, 462, 562), (94, 459.5, 564.5),
          (104, 458, 566), (121, 457, 567)]
HELM_S = [(27, 503, 513), (34, 500, 516), (41, 496, 520), (48, 491, 526), (54, 483, 533), (60, 475, 541), (68, 465, 549), (76, 457, 554), (85, 452, 558), (94, 449, 561),
          (104, 446, 563), (121, 444, 563)]
helm = hull(h, HELM_F, side(HELM_S), 2.05)
bowl = helm + 0
turnh = np.arctan2(h.x, h.z - 20)
flute = np.abs(np.sin(turnh * 11))
helm = helm - 1.8 * flute * box(hr, 52, 94, 6)
helm = helm - 2.6 * box(hr, 95, 118, 1) - 1.4 * np.maximum(box(hr, 94, 98, .8), box(hr, 115, 120, .8))
helm = clip(helm, h, 26, 121, 1.5)
helm = smax(helm, -smax(bowl + 5, 80 - hr, 2), 1)
for k in range(10):
    a = k * pi / 5 + pi / 10
    r = ((abs(np.sin(a)) / 55) ** 2.05 + (abs(np.cos(a)) / 59.5) ** 2.05) ** (-1 / 2.05)
    helm = np.minimum(helm, ball(h, (np.sin(a) * (r + 2), Y(107), 20.5 + np.cos(a) * (r + 2)), 3.4))
helm = smin(helm, chain(h, [((0, Y(34), 16), 5.5), ((0, Y(27), 16), 3.4), ((0, Y(22), 16), 5.6), ((0, Y(15), 16), 1.6)], 1.5), 2)
q = np.sqrt((h.x / 50) ** 2 + ((h.z - 30) / 68) ** 2)
helm = np.minimum(helm, smax(smax((q - 1) * 50, np.abs(hr - 115 - .10 * (h.z - 60) - .004 * h.x ** 2) - 2, 1.2), 34 - h.z, 2))
nasal = chain(h, [((0, Y(66), 74), 3.4), ((0, Y(100), 86), 4.4), ((0, Y(138), 92), 4.4), ((0, Y(150), 94), 5)], 1, (1.35, 1, .7))
nasal = np.minimum(nasal, chain(h, [((0, Y(42), 63), 1.6), ((0, Y(53), 69), 8), ((0, Y(68), 75), 3.4)], 2, (1.3, 1, .55)))
nasal = np.minimum(nasal, chain(h, [((-9, Y(103), 86), 3.6), ((9, Y(103), 86), 3.6)], 1))
helm = np.minimum(helm, nasal)
face = np.minimum(face, helm)
soldier = h.mesh(smax(face, hr - 231, 2), 'Head', 1, 8200, (2.5, 7))
plume = None
for s in (-1, 1):
    f = chain(h, [((s * 6, Y(96), 82), 3), ((s * 13, Y(62), 76), 6.5), ((s * 22, Y(38), 62), 9), ((s * 33, Y(21), 40), 7), ((s * 42, Y(18), 22), 3)], 4, (1.25, 1.1, .5))
    plume = f if plume is None else np.minimum(plume, f)
chief = h.mesh(smax(np.minimum(face, plume), hr - 231, 2), 'Head', 1, 8600, (2.5, 7))
print('heads', clock())

# -------------------------------------------------------------------------- gear
e = Grid((-150, -190, 356), (236, 126, 716), 1.6)
er = FLOOR - e.y
disc = np.sqrt(e.x ** 2 + (e.y - Y(331)) ** 2)
gear = smax(np.abs(e.z - 103 + 13 * (disc / 47) ** 2) - 2.4 - 1 * box(disc, 42, 47, .8), disc - 46.5, 1.2)
for k in range(8):
    a = k * pi / 4
    gear = np.minimum(gear, ball(e, (39 * np.sin(a), Y(331) + 39 * np.cos(a), 95), 3.2))
u, v, d = turned(e, (-118, Y(510), 12), -80, 2)                 # purse on his right hip
f = slab([(u, 33), (v, 39), (d, 15 - .06 * v)], 11)
gear = np.minimum(gear, f)
gear = np.minimum(gear, smax(f - 2, -v - 4 - .004 * u * u, 1.5))
gear = np.minimum(gear, slab([(u, 5), (v - 2, 40), (d - 2, 17)], 1.5))
# The empty scabbard on his left, held by two straps
WAY = [((88, Y(500), 84), 9), ((112, Y(535), 40), 10), ((130, Y(566), -14), 10), ((158, Y(598), -76), 9.5), ((190, Y(626), -126), 9), ((214, Y(643), -160), 9)]
gear = np.minimum(gear, chain(e, WAY, 3))
for (p, r), (q, _) in ((WAY[0], WAY[1]), (WAY[1], WAY[2]), (WAY[4], WAY[5])):
    p, q = np.array(p), np.array(q)
    mid = p + (q - p) * .3
    way = (q - p) / np.linalg.norm(q - p) * (5 if r != 9 or p[0] < 100 else 30)
    gear = np.minimum(gear, rod(e, mid - way, mid + way, r + 1.8))
for a, b in (((112, 466, 12), (118, 540, 28)), ((104, 470, -34), (136, 572, -26))):
    gear = np.minimum(gear, rod(e, (a[0], Y(a[1]), a[2]), (b[0], Y(b[1]), b[2]), 3.6))
gear_ob = e.mesh(gear, 'Gear', 1, 3800, (3, 8))


# ----------------------------------------------------------------------- his weapons
def sabre():
    """A kilij: z runs from the hand to the tip, the edge looks down (-y)."""
    bar((0, 0, -66), (0, 0, 66), 14, WOOD, 13, 10)
    bar((0, 2, -62), (0, 16, -84), 16, BRIGHT, 17, 10)
    bar((0, -84, 76), (0, 84, 76), 8, BRIGHT, None, 8)
    for s in (-1, 1):
        bar((0, s * 84, 76), (0, s * 94, 76), 12, BRIGHT, 9, 8)
    plate([(48, 0), (76, 15), (112, 0), (76, -15)], 12, BRIGHT, 2)
    n = 9
    curve = lambda t: 118 * t ** 2.1
    spine = [(90 + 720 * t, 17 + curve(t)) for t in np.linspace(0, 1, n)]
    edge = [(90 + 720 * t - 26 * t, -19 - 5 * sin(pi * min(1, t * 1.15)) + curve(t) + 34 * max(0, t - .86) / .14) for t in np.linspace(0, 1, n)]
    pts = [p for (z0, y0), (z1, y1) in zip(spine, edge) for p in ((4, y0, z0), (-4, y0, z0), (3, y0 * .5 + y1 * .5, z0 * .5 + z1 * .5), (-3, y0 * .5 + y1 * .5, z0 * .5 + z1 * .5), (0, y1, z1))]
    polys = []
    for i in range(n - 1):
        a, b = i * 5, i * 5 + 5
        polys += [(a, a + 1, b + 1, b), (a, a + 2, b + 2, b), (a + 1, a + 3, b + 3, b + 1), (a + 2, a + 4, b + 4, b + 2), (a + 3, a + 4, b + 4, b + 3)]
    solid(pts, polys + [(0, 1, 3, 4, 2), tuple(5 * n - 5 + k for k in (0, 1, 3, 4, 2))], STEEL)
    return machine('Rifle', np.array([0, 0, 0.]), .56)


def spear():
    bar((0, 0, -900), (0, 0, 1010), 15, WOOD, 13, 8)
    bar((0, 0, -960), (0, 0, -900), 5, BRIGHT, 17, 8)
    bar((0, 0, 990), (0, 0, 1090), 18, BRIGHT, 12, 8)
    solid([(9, 0, 1080), (-9, 0, 1080), (0, 34, 1150), (0, -34, 1150), (7, 0, 1160), (-7, 0, 1160), (0, 0, 1370)],
          [(0, 2, 4), (0, 4, 3), (1, 5, 2), (1, 3, 5), (2, 6, 4), (4, 6, 3), (2, 5, 6), (5, 3, 6), (0, 1, 2), (0, 3, 1)], STEEL)
    for k in range(5):                                              # a tassel below the blade
        a = k * 2 * pi / 5
        bar((14 * cos(a), 14 * sin(a), 1010), (30 * cos(a), 30 * sin(a), 900), 9, BLACK, 4, 6)
    return machine('Spear', np.array([0, 0, 0.]), .56)


def shield():
    """A round kalkan, 60 cm wide; z points away from the arm."""
    rings, n = [(0, 58), (50, 56), (62, 40), (170, 26), (268, 2), (292, -2), (292, -10), (262, -8), (120, 14), (0, 20)], 24
    kind = [BRIGHT, BRIGHT, BLACK, BLACK, BRIGHT, BRIGHT, WOOD, WOOD, WOOD]
    ring = lambda r, z: [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)]
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
        a, b = ring(max(r0, .5), z0), ring(max(r1, .5), z1)
        solid(a + b, [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], kind[k])
    for i in range(8):
        a = i * pi / 4
        bar((215 * cos(a), 215 * sin(a), 14), (215 * cos(a), 215 * sin(a), 26), 14, BRIGHT, 8, 8)
    return machine('Shield', np.array([0, 0, -42.]), .56)


fist, hold = grip('Fist', 8, False), grip('Hold', 8, False)
keep('Ottoman', dict(Body=body_ob, Head=soldier, Gear=gear_ob, Fist=fist, Hold=hold, Rifle=sabre(), Spear=spear(), Shield=shield()))
keep('OttomanChief', dict(Body=body_ob, Head=chief, Gear=gear_ob, Fist=fist, Hold=hold, Rifle=sabre(), Cape=cape('Ottoman')))
print('done', clock())
