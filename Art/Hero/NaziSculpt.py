"""The German soldier of the Second World War, stage 1: build his body, gear, rifle and officer.

blender -b -P Art/Hero/NaziSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Nazi-sheet.jpg
Writes  Library/Hero/NaziParts.blend (the soldier) and NaziChiefParts.blend (the officer)

He carries a Karabiner 98k, the officer a machine pistol 40. Neither wears a party symbol.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

# -------------------------------------------------------------------------- body
g = Grid((-304, -118, -4), (304, 118, 836), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
turn = np.arctan2(g.x, g.z)
COAT_F = [(170, 470, 554), (182, 456, 568), (194, 432, 592), (202, 412, 612), (212, 402, 622), (240, 402, 622), (300, 406, 618), (340, 409, 615), (372, 409, 615),
          (396, 408, 616), (409, 407, 617), (424, 407, 617), (450, 406, 618), (490, 402, 622), (540, 399, 625), (556, 398, 626)]
COAT_S = [(170, 482, 560), (182, 480, 572), (194, 476, 581), (206, 472, 588), (219, 464, 592), (246, 452, 598), (272, 444, 600), (300, 439, 600), (325, 436, 598),
          (352, 434, 593), (380, 433, 587), (396, 432, 583), (409, 431, 581), (424, 430, 582), (450, 428, 583), (490, 426, 581), (540, 421, 577), (556, 420, 576)]
coat = hull(g, COAT_F, side(COAT_S), 2.35)
relief = 1.5 * np.sin(turn * 9 + 1.4 * np.sin(row * .03)) * (box(row, 340, 392, 14) + box(row, 428, 470, 14))
relief = relief + 1.1 * np.sin(turn * 5 + row * .04) * box(row, 250, 350, 20)
line = lambda pts, half: np.interp(row, [p[0] for p in pts], [p[1] for p in pts])
# Pockets: a bellows and its flap with a point in the middle
u = ax - 55
relief = relief + front * box(u, -24, 24, 1.5) * np.maximum(1.6 * box(row, 272, 354, 1.5), 3 * box(row, 271, 294 - np.abs(u) * .16 + 5 * (np.abs(u) < 6), 1.5))
u = ax - 81
relief = relief + front * box(u, -34, 34, 2) * np.maximum(2.6 * box(row, 432, 534, 2), 4 * box(row, 431, 458 - np.abs(u) * .10 + 5 * (np.abs(u) < 7), 1.5))
relief = relief + 1.6 * front * box(g.x, -17, 200, 1.5) * (row > 205) * box(g.x, -17, -5, 2)      # the edge that buttons over
for r in (219, 264, 319, 369, 431):
    relief = relief + 2.5 * (1 - ease(4.5, 6, np.hypot(g.x, row - r))) * front
# Belt, its plain buckle, and the braces on the chest and back
relief = np.maximum(relief, 4.5 * box(row, 397, 421, 1.2))
relief = relief + 2.5 * box(g.x, -19, 19, 1) * box(row, 394, 423, 1) * front
brace = line([(192, 75), (240, 83), (326, 82), (373, 74)], 0)
relief = relief + 2.6 * box(ax - brace, -9.5, 9.5, 1.2) * (row < 396) * front
sling = line([(192, -59), (373, 88), (396, 106)], 0)
relief = relief + 2.6 * box(g.x - sling, -8, 8, 1.2) * (row < 396) * (row > 196) * front
yoke = line([(192, 55), (246, 4), (247, 0), (397, 0)], 0)
relief = relief + 2.6 * box(np.where(row < 246, ax, np.abs(g.x)) - yoke, -8, 8, 1.2) * (row < 396) * back
sling = line([(192, 68), (397, -23)], 0)
relief = relief + 2.4 * box(g.x - sling, -7, 7, 1.2) * (row < 396) * back
relief = relief + 3 * box(g.z, -27, 1, 2) * (ax > 64) * (ax < 128) * (row < 226)                 # shoulder straps
hem = 551 - 5 * ease(20, 110, ax) + 1.2 * np.sin(turn * 7)
coat = smax(coat - relief, row - hem, 1.6)
coat = smax(coat, -clip(coat + 6, g, 500, None, 5), 2)
coat = clip(coat, g, 186, None, 5)
# A turned-down collar around the neck, open at the throat
COLLAR_F = [(158, 475, 549), (170, 467, 557), (184, 454, 570), (206, 440, 584), (228, 430, 594)]
COLLAR_S = [(158, 494, 558), (170, 486, 562), (184, 477, 568), (206, 463, 582), (228, 456, 594)]
collar = hull(g, COLLAR_F, side(COLLAR_S), 2.2)
inner = collar + 6
top = np.interp(g.z, [-40, 0, 46], [161, 167, 180])
low = np.interp(g.z, [-52, -10, 6], [192, 200, 206]) * (1 - front) + front * np.interp(ax, [18, 62], [229, 194])
collar = smax(smax(collar, top - row, 1.5), row - low, 1.5)
collar = smax(collar, -smax(inner, row - 200, 2), 1.5)
collar = smax(collar, -np.maximum(np.interp(row, [164, 206, 226], [33, 5, 2]) - ax, -g.z), 1.5)
neck = rod(g, (0, Y(214), -4), (0, Y(150), 2), 38, 34)
body = np.minimum(np.minimum(coat, collar), neck)

SEAT_F = [(500, 412, 612), (560, 404, 620), (640, 402, 622)]
SEAT_S = [(500, 440, 574), (560, 446, 585), (640, 458, 578)]
seat = clip(hull(g, SEAT_F, side(SEAT_S), 2.3) + 26 * ease(570, 608, row) ** 1.4, g, 500, 612, 8)
LEG_F = [(560, 403, 509), (606, 401, 507), (640, 400, 505), (680, 401, 501), (700, 405, 497), (714, 405, 496), (726, 401, 495), (738, 400, 493), (750, 403, 487),
         (762, 403, 486), (774, 399, 491), (786, 398, 491), (796, 401, 487), (806, 405, 482)]
LEG_S = [(560, 449, 586), (606, 453, 580), (640, 457, 574), (680, 463, 575), (702, 466, 572), (714, 468, 578), (738, 474, 581), (750, 479, 579), (762, 483, 583),
         (786, 489, 584), (796, 491, 584), (806, 495, 580)]
BOOT_F = [(800, 407, 481), (822, 408, 480), (846, 411, 476), (870, 413, 475), (894, 414, 471), (918, 416, 470), (962, 418, 468)]
BOOT_S = [(800, 495, 584), (822, 497, 583), (846, 498, 582), (870, 500, 581), (894, 500, 579), (918, 497, 577), (962, 496, 577)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    leg = hull(g, flip(LEG_F), side(LEG_S), 2.15)
    leg = leg - 2.6 * np.sin(row * .16 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 705, 795, 12)
    leg = clip(leg, g, 575, 806, 4)
    shaft = hull(g, flip(BOOT_F), side(BOOT_S), 2.15)
    shaft = shaft - 1.8 * np.sin(row * .21 + g.x * s * .06 + 1.3 * np.sin(g.z * .07)) * box(row, 880, 925, 8)
    shaft = clip(shaft, g, 801, 966, 2)
    shaft = smax(shaft, -clip(shaft + 5, g, None, 812, 2), 1)
    shoe, welt = foot(g, s, 73, -16, 11, 1.04)
    legs = np.minimum(np.minimum(np.minimum(leg, smin(shaft, shoe, 6)), welt), 99 if legs is None else legs)
body = np.minimum(body, smin(seat, legs, 6))
print('legs', clock())

limb = Limb('Nazi')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
arm = np.sqrt(across ** 2 + ahead ** 2) - rad
crease = np.sin(s * .10 + ahead * .055 + 1.7 * np.sin(across * .06)) + .6 * np.sin(s * .19 - ahead * .08)
arm = arm - 1.2 * crease * box(s, 30, 215, 18)
cuff = limb.s[-2]
arm = arm - 1.8 * box(s, cuff - 34, cuff + 9, 1.2)
arm = smax(smax(arm, s - cuff, 2), -30 - s, 6)
arm = smax(arm, -smax(np.sqrt(across ** 2 + ahead ** 2) - rad + 5, cuff - 12 - s, 2), 1.5)
body = smin(body, arm, 7)
body_ob = g.mesh(body, 'Body', 1, 10500)

# -------------------------------------------------------------------------- head
h = Grid((-72, -106, 772), (72, 62, 956), .8)
hr, hx = FLOOR - h.y, np.abs(h.x)
w = Warp(h, (114, 152, 179), 2.)
face = skull(w, False)
face = smin(face, rod(h, (0, Y(214), -2), (0, Y(150), 0), 33, 33), 5)
nape = ball(h, (0, Y(120), -6), (42, 36, 40))
face = smin(face, nape, 4)
strap = np.abs(h.z - np.interp(hr, [126, 172, 186], [8, 40, 58])) - 3
bare = face + 0
face = np.where((strap < 0) & (hr > 122) & (hr < 186), face - 1.8, face)

HELM_F = [(35, 508, 516), (36.5, 498, 526), (38, 491, 533), (42, 485, 539), (48, 477, 547), (54, 471, 553), (66, 463, 561), (78, 459, 565), (90, 457, 567), (102, 454, 570),
          (112, 451, 573), (124, 448, 576), (138, 444, 580)]
HELM_S = [(35, 494, 502), (36.5, 485, 514), (38, 477, 523), (42, 469, 533), (48, 460, 542), (54, 454, 549), (66, 445, 558), (78, 440, 563), (88, 437, 565), (96, 431, 566),
          (104, 420, 567), (114, 419, 570), (124, 419, 573), (138, 419, 577)]
rim = np.interp(h.z, [-54, 24, 38, 52, 66, 104], [134, 129.5, 124, 113, 107.5, 104])
helm = hull(h, HELM_F, side(HELM_S), 2.05)
bowl = helm + 0
helm = helm - 1.2 * box(rim - hr, -2, 2.2, .8)
helm = smax(clip(helm, h, 33, None, 2), hr - rim, 1.2)
helm = smax(helm, -smax(bowl + 3.4, 62 - hr, 4), 1)
soldier = h.mesh(smax(np.minimum(face, helm), hr - 212, 2), 'Head', 1, 7000, (2.5, 7))

# The officer's cap: a band, a stiff peak and a wide crown that rises in front
tilt = hr + .16 * h.z
oval = lambda a, b, c=-6: ((hx / a) ** 2.1 + (np.abs(h.z - c) / b) ** 2.1) ** (1 / 2.1)
band = smax((oval(46.5, 58, 2) - 1) * 46, np.abs(tilt - 92) - 11, 1.5)
wide = np.interp(tilt, [40, 48, 58, 68, 82], [46, 63, 67, 62, 47])
crown = smax((oval(wide, wide * 1.17, 1) - 1) * wide, np.abs(tilt - 62) - 20, 5)
crown = crown - 1.4 * (1 - ease(1, 3.4, np.abs(tilt - 58.5)))
q = np.sqrt((h.x / 47) ** 2 + ((h.z - 30) / 64) ** 2)
peak = smax(smax((q - 1) * 47, np.abs(hr - 97 - .20 * (h.z - 55) - .005 * h.x ** 2) - 2, 1.2), 34 - h.z, 2)
cord = np.sqrt((((oval(46.5, 58, 2) - 1) * 46) - 1.5) ** 2 + (tilt - 99) ** 2) - 2.2
cord = smax(cord, 18 - h.z, 1)
cap = np.minimum(np.minimum(smin(band, crown, 2), peak), cord)
hair = smax(clip(hull(h, [(84, 467, 557), (112, 467, 557), (140, 471, 553), (160, 477, 547)], side([(84, 470, 568), (112, 474, 570), (140, 486, 566), (160, 500, 558)]), 2.2),
                 h, 84, 150, 4), h.z - np.interp(hr, [90, 118, 132, 150], [46, 38, 6, -12]), 3)
hair = hair - .4 * np.sin(h.z * .9 + hr * .5)
officer = h.mesh(smax(np.minimum(np.minimum(bare, hair), cap), hr - 212, 2), 'Head', 1, 7000, (2.5, 7))
print('heads', clock())

# -------------------------------------------------------------------------- gear
e = Grid((-156, -112, 306), (156, 132, 622), 1.4)
skin = lambda x: 9 + 82 * (1 - min(1, abs(x) / 106) ** 2.35) ** (1 / 2.35)      # where the coat's front lies at the belt
gear = None
add = lambda f: f if gear is None else np.minimum(gear, f)
for s in (1, -1):
    for x, yaw in ((47, 9), (74, 26), (99, 58)):
        u, v, d = turned(e, (s * x, Y(405), skin(x) + 6), s * yaw)
        gear = add(slab([(u, 13 + .5 * v / 28), (v, 27), (d, 12)], 3))
        gear = add(slab([(u, 14.6), (v - 18, 10), (d - .5, 13.5)], 2.5))
        gear = add(slab([(u, 3.4), (v + 6, 22), (d - 2, 12.6)], 1))
pouches = gear
# Water bottle on his right hip, in its felt cover
u, v, d = turned(e, (-125, Y(492), -4), -90, 3)
gear = add(ball(e, (-126, Y(494), -6), (18, 40, 27)))
gear = add(smax(rod(e, (-122, Y(462), -6), (-121, Y(430), -6), 12.5), 428 - (FLOOR - e.y), 1.5))
gear = add(slab([(u, 3.6), (v, 41), (d, 19.5)], 1.5))
# Bread bag, with its flap, and the ribbed tin of the gas mask across it
u, v, d = turned(e, (-67, Y(500), -72), 180 + 24)
f = slab([(u, 50 + .16 * (-v)), (v, 52), (d, 17 + .10 * (-v))], 14)
gear = add(f)
gear = add(smax(f - 2, -v - 34 + .004 * u * u, 1.5))
for q in (-28, 28):
    gear = add(slab([(u - q, 13), (v + 21, 4.2), (d - 20, 3.5)], 1.2))
a, b = np.array([-76., Y(372), -92]), np.array([-7., Y(484), -100])
d = (b - a) / np.linalg.norm(b - a)
t = (e.x - a[0]) * d[0] + (e.y - a[1]) * d[1] + (e.z - a[2]) * d[2]
long = np.linalg.norm(b - a)
away = np.sqrt(np.maximum((e.x - a[0]) ** 2 + (e.y - a[1]) ** 2 + (e.z - a[2]) ** 2 - t * t, 0))
p = np.cross(d, (0, 0, 1.))
p /= np.linalg.norm(p)
around = np.arctan2((e.x - a[0]) * p[0] + (e.y - a[1]) * p[1], e.z - a[2] - d[2] * t)
ribs = 1.1 * np.cos(around * 22) * box(t, 26, long - 20, 2) + 2 * np.maximum(box(t, 14, 22, 1), box(t, long - 16, long - 6, 1)) + 1.6 * (t < 12)
gear = add(smax(away - 27.5 - ribs, np.abs(t - long / 2) - long / 2, 2.5))
# Spade in its leather, blade up, on his left hip
u, v, d = turned(e, (112, Y(478), -22), 90, 3)
gear = add(slab([(u, 25 - .1 * np.maximum(0, -v - 20)), (v, 50), (d, 7)], 4))
gear = add(slab([(u, 27), (v - 14, 5), (d, 8.8)], 1.5))
gear = add(slab([(u, 27), (v + 20, 5), (d, 8.8)], 1.5))
gear = add(chain(e, [((115, Y(522), -28), 7.5), ((130, Y(655), -54), 7), ((132, Y(664), -56), 10)], 3))
full = e.mesh(gear, 'Gear', 1, 5200, (3, 8))
light = e.mesh(pouches, 'Gear', 1, 1800, (3, 8))


# ----------------------------------------------------------------------- his weapons
def carbine():
    """Karabiner 98k, in millimetres: z runs to the muzzle, y up; the bore lies on y = 0."""
    plate([(-385, -98), (-385, 8), (-330, 6), (-180, -4), (-110, -8), (-60, -6), (-60, -36), (-110, -50), (-150, -62), (-250, -78)], 21, WOOD, 8, 2,
          taper=lambda z, y: np.interp(z, [-385, -200, -60], [1, .92, .82]))
    plate([(-391, -99), (-391, 9), (-385, 9), (-385, -99)], 21.5, STEEL, 1)
    plate([(-62, -38), (-62, -6), (200, -4), (200, -30), (120, -40), (60, -52), (-10, -50)], 20, WOOD, 7, 2)
    plate([(200, -31), (200, -3), (560, -4), (560, -24), (380, -28)], 17, WOOD, 7, 2)
    bar((0, 8, 150), (0, 6, 400), 15, WOOD, 13, 12)
    bar((0, 0, -58), (0, 0, 150), 15.5, STEEL, None, 12)
    bar((0, 0, 140), (0, 0, 700), 9.5, STEEL, 8, 12)
    bar((0, 0, -118), (0, 0, -56), 11, BRIGHT, 13, 10)
    bar((-8, 0, -46), (-44, -16, -50), 5, BRIGHT, 4, 8)                             # bolt handle, on his right
    bar((-44, -16, -50), (-52, -20, -51), 9, BRIGHT, 8, 8)
    for z in (396, 545):
        plate([(z, -30), (z, 16), (z + 14, 16), (z + 14, -28)], 18.5, STEEL, 3)
    plate([(140, 12), (190, 12), (190, 24), (150, 30), (140, 26)], 8, STEEL, 1)
    plate([(668, 6), (690, 6), (684, 26), (674, 26)], 3, STEEL, 0)
    bar((0, -14, 556), (0, -14, 640), 3, BRIGHT, None, 6)
    guard = [(-14, -48), (-10, -72), (18, -82), (46, -74), (52, -50)]
    for (z0, y0), (z1, y1) in zip(guard, guard[1:]):
        bar((0, y0, z0), (0, y1, z1), 3.4, STEEL, None, 6)
    bar((0, -46, 26), (0, -68, 16), 3, BRIGHT, None, 6)
    for z0, z1, y0, y1 in ((-250, 60, -84, -58), (60, 400, -58, -40)):              # the sling
        plate([(z0, y0), (z0, y0 - 5), (z1, y1 - 5), (z1, y1)], 9, WOOD, 0)
    return machine('Rifle', np.array([0, -38., -84.]), .56)


def pistol():
    """Machine pistol 40 with its stock folded; laid out like the carbine."""
    bar((0, 0, -60), (0, 0, 200), 19, STEEL, None, 14)
    bar((0, 0, 200), (0, 0, 440), 10, STEEL, 9, 12)
    bar((0, 0, 425), (0, 0, 448), 13, STEEL, None, 12)
    plate([(-60, -40), (-60, -10), (110, -10), (110, -34), (60, -42)], 15, BLACK, 4, 2)
    plate([(110, -34), (110, -8), (178, -8), (178, -34)], 14, STEEL, 2)
    plate([(116, -34), (150, -34), (150, -250), (116, -250)], 11, STEEL, 2)
    for y in (-70, -130, -190):
        plate([(124, y), (142, y), (142, y - 36), (124, y - 36)], 12, STEEL, .5)
    plate([(-52, -38), (-20, -38), (-34, -128), (-66, -124)], 14, BLACK, 5, 2)
    guard = [(-14, -38), (-10, -66), (22, -72), (34, -40)]
    for (z0, y0), (z1, y1) in zip(guard, guard[1:]):
        bar((0, y0, z0), (0, y1, z1), 3.4, STEEL, None, 6)
    for s in (-1, 1):
        bar((s * 19, -22, -44), (s * 19, -30, 190), 4, STEEL, None, 6)
    plate([(150, -40), (190, -40), (190, -34), (150, -34)], 18, STEEL, 1)
    bar((-16, 4, 70), (-36, 4, 70), 5, BRIGHT, None, 8)
    plate([(20, 18), (52, 18), (48, 30), (24, 30)], 6, STEEL, 1)
    plate([(410, 8), (428, 8), (424, 34), (414, 34)], 3, STEEL, 0)
    plate([(200, -14), (400, -14), (400, -22), (200, -22)], 5, STEEL, 0)
    return machine('Rifle', np.array([0, -72., -40.]), .62)


fist, hold = grip('Fist', 9, True), grip('Hold', 11, False)
keep('Nazi', dict(Body=body_ob, Head=soldier, Gear=full, Fist=fist, Hold=hold, Rifle=carbine()))
keep('NaziChief', dict(Body=body_ob, Head=officer, Gear=light, Fist=fist, Hold=hold, Rifle=pistol(), Cape=cape('Nazi')))
print('done', clock())
