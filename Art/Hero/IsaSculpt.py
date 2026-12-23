"""Isa Boletini, stage 1: build the body from the model sheet.

blender -b -P Art/Hero/IsaSculpt.py      (from the project root)

Reads   nothing; every measurement below was taken from Art/Source/Isa-sheet.jpg
Writes  Library/Hero/IsaParts.blend

Units are sheet pixels. x runs to the right of the front view (his left), y is the
height above the ground (row 1046) and z points forward (column 1015 of the side view).
Blender sees (x, -z, y), so he faces -Y like the other sculpts.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

root = Path.cwd()
work = root / 'Library/Hero'
work.mkdir(parents=True, exist_ok=True)
CX, FLOOR, CZ = frame(393.5, 1046., 1015.)


# -------------------------------------------------------------------------- body
g = Grid((-300, -132, -4), (300, 118, 790), 2.)
row, col = FLOOR - g.y, g.x + CX
mirror = lambda x: (x, 2 * CX - x)

TORSO_F = [(276, 352, 435), (283, 338, 449), (290, 320, 467), (298, 294, 493), (310, 289, 498), (400, 287, 500), (440, 288, 499),
           (497, 288, 495), (503, 291, 494), (508, 301, 488), (514, 297, 491), (560, 298, 491), (578, 296, 493),
           (586, 294, 497), (600, 292, 498), (620, 288, 499), (650, 285, 502), (690, 283, 504)]
TORSO_S = [(276, 1000, 1052), (283, 994, 1060), (290, 985, 1066), (300, 978, 1076), (320, 965, 1087), (340, 951, 1094), (360, 941, 1098),
           (380, 934, 1100), (410, 932, 1097), (440, 935, 1093), (470, 937, 1089), (497, 937, 1084), (503, 938, 1078),
           (508, 939, 1069), (520, 934, 1071), (556, 932, 1074), (572, 937, 1074), (586, 940, 1082), (600, 940, 1086),
           (620, 941, 1087), (650, 950, 1078), (690, 956, 1068)]
torso = hull(g, TORSO_F, TORSO_S, 2.35)

# Layers: how far each piece of clothing stands proud of the hull, seen from the front.
near = lambda pts, r, soft=2.5: 1 - ease(r - soft, r + soft, np.min([
    np.hypot(col - (a[0] + (b[0] - a[0]) * t), row - (a[1] + (b[1] - a[1]) * t))
    for a, b in zip(pts, pts[1:]) for d in [np.subtract(b, a)]
    for t in [np.clip(((col - a[0]) * d[0] + (row - a[1]) * d[1]) / d.dot(d), 0, 1)]], 0))
left = np.interp(row, [290, 318, 330, 390, 440, 480, 505], [352, 364, 352, 350, 344, 337, 328])
right = np.interp(row, [290, 318, 330, 390, 440, 480, 505], [437, 424, 426, 435, 442, 443, 453])
opening = ease(left - 2, left + 2, col) * (1 - ease(right - 2, right + 2, col)) * (1 - ease(498, 503, row)) * ease(284, 292, row)
belly = opening * ease(400, 480, row) * 3
strap = near([(328, 288), (346, 330), (372, 372), (420, 420), (460, 452), (497, 474)], 14.5)
pistol = near([(347, 500), (372, 494), (396, 508), (424, 528)], 8.5) * (row < 536)
belt = near([(280, 530), (330, 539), (400, 549), (460, 540), (510, 527)], 17)
front = ease(-6, 14, g.z)
relief = np.maximum.reduce([-5. * opening + belly, strap * 5, pistol * 9, belt * 3.5]) * front \
    + near([(280, 529), (510, 529)], 14) * 3 * (1 - front) + np.minimum(0, -5. * opening + belly) * front * (strap < .1) * 0
# Wrapped sash
relief = relief + (row > 502) * (row < 582) * (1 - belt) * 1.3 * np.sin(row * .52 + g.x * .02)
# The seat shrinks away between the thighs.
torso = clip(torso - relief + 16 * ease(612, 676, row) ** 1.5, g, 276, 684, 8)
print('torso', clock())

LEG_F = [(590, 293, 391), (650, 285, 390), (680, 283, 387), (710, 282, 384), (740, 283, 376), (770, 286, 370), (800, 283, 362),
         (826, 284, 354), (829, 282, 356), (845, 282, 356), (848, 281, 355), (870, 279, 355), (890, 279, 352), (920, 283, 343),
         (950, 284, 340), (975, 283, 339), (992, 280, 341), (1000, 281, 340)]
LEG_S = [(590, 945, 1080), (650, 951, 1077), (680, 954, 1068), (710, 959, 1069), (740, 965, 1068), (770, 973, 1066), (800, 979, 1068),
         (826, 991, 1072), (829, 990, 1074), (845, 992, 1078), (848, 996, 1078), (870, 1000, 1081), (890, 1002, 1080), (920, 1006, 1076),
         (950, 1005, 1072), (975, 1003, 1073), (992, 999, 1076), (1000, 1000, 1075)]
legs = None
for s in (1, -1):
    f = [(r, a, b) if s > 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in LEG_F]
    leg = clip(hull(g, f, LEG_S, 2.15), g, 600, 999, 5)
    # Soft folds above the knee band and behind the knee
    leg = leg - .9 * np.sin(row * .30 + g.x * .11 * s + g.z * .05) * ease(735, 790, row) * (1 - ease(818, 826, row))
    # Leather opinga: rounded sections along a line that turns outwards
    ax, az = s * -.255, .967
    u = (g.x - s * -80) * ax + (g.z + 42) * az
    v = (g.x - s * -80) * az - (g.z + 42) * ax
    wide = np.interp(u, [-22, -14, 0, 35, 78, 104, 122, 130], [6, 17, 22, 22, 28, 24, 13, 5])
    tall = np.interp(u, [-22, -14, 0, 25, 55, 85, 110, 124, 130], [16, 44, 56, 56, 46, 31, 23, 21, 14])
    lift = np.interp(u, [90, 118, 130], [0, 3, 12])
    shoe = ((np.abs(v / wide) ** 2.3 + np.abs((g.y - lift) / tall) ** 2.3) ** (1 / 2.3) - 1) * np.minimum(wide, tall)
    shoe = smax(smax(shoe, np.abs(u - 54) - 75, 6), lift - g.y, 3)
    leg = np.minimum(leg, shoe)
    legs = leg if legs is None else smin(legs, leg, 5)
body = smin(torso, legs, 13)
print('legs', clock())

ARM = [((-101, 704, -29), 41), ((-140, 660, -29), 39), ((-184, 606, -25), 37), ((-228, 547, -14), 33), ((-256, 517, -7), 33)]
CUFF = [((-240, 535, -10), 27), ((-267, 502, -4), 25)]
for s in (1, -1):
    flip = lambda c: (s * c[0], c[1], c[2])
    arm = chain(g, [(flip(c), r) for c, r in ARM], 6)
    along = (g.x * s * -.63 + (FLOOR - 342 - g.y) * .776 - 65)
    fold = np.sin(along * .115 + g.z * .055 + 1.7 * np.sin(g.x * .031)) + .6 * np.sin(along * .21 - g.z * .08 + g.y * .03)
    arm = arm - .75 * fold * ease(30, 110, along) * (1 - ease(180, 225, along))
    # The jacket sleeve ends in a flared cuff, with the shirt showing below it.
    arm = smax(arm, along - 262, 3)
    arm = np.minimum(arm, smax(chain(g, [(flip(c), r) for c, r in CUFF]), along - 278, 3))
    body = smin(body, arm, 5)
# The scabbard of his knife, pushed through the sash
body = np.minimum(body, chain(g, [((58, 488, 66), 8), ((98, 460, 60), 7.5), ((131, 440, 48), 4.5)], 2))
# Stand collar of the shirt, open at the throat
tilt = row - (300 - (CZ - g.z - 975) * .40)
tube = np.hypot(g.x / 39, (g.z - 3) / 36) - 1
collar = np.abs(tube * 37) - 2.6
throat = np.abs(g.x) - np.interp(row, [280, 300, 336], [24, 17, 1])
collar = smax(smax(collar, -tilt, 2), row - 322, 2)
collar = smax(collar, np.where(g.z > 0, -throat, -99), 2)
body = np.minimum(body, collar)
body_ob = g.mesh(body, 'Body', 2, 36000)

# -------------------------------------------------------------------------- head
h = Grid((-54, -82, 728), (54, 70, 912), .8)
Y = lambda r: FLOOR - r
Z = lambda c: CZ - c
skull = ball(h, (0, Y(205), Z(1003)), (41.5, 56, 49))
jaw = ball(h, (0, Y(244), Z(985)), (37.5, 37, 30))
chin = ball(h, (0, Y(270), Z(966)), (17, 11, 13))
cheeks = [ball(h, (s * 24, Y(230), Z(972)), (12, 12, 13)) for s in (-1, 1)]
face = smin(smin(skull, jaw, 14), chin, 12)
for c in cheeks:
    face = smin(face, c, 8)
# Flatten the sides of the face and the temples
face = smax(face, np.abs(h.x) - np.interp(FLOOR - h.y, [190, 215, 245, 262, 275, 284], [41, 40.5, 38, 32, 23, 14]), 7)
neck = rod(h, (0, Y(320), Z(1013)), (0, Y(245), Z(1012)), 35, 32, (1, 1, .92))
face = smin(face, neck, 5)
brow = chain(h, [((0, Y(207), Z(957)), 4.5), ((15, Y(206), Z(957)), 5), ((29, Y(209), Z(967)), 4)], 2)
brow2 = chain(h, [((0, Y(207), Z(957)), 4.5), ((-15, Y(206), Z(957)), 5), ((-29, Y(209), Z(967)), 4)], 2)
face = smin(face, np.minimum(brow, brow2), 5)
for s in (-1, 1):
    face = smax(face, -ball(h, (s * 18, Y(217), Z(949)), (10.5, 6.5, 9)), 5)
    face = np.minimum(face, ball(h, (s * 18, Y(216.5), Z(966.5)), (9, 8, 9)))
    lid = chain(h, [((s * 9, Y(217), Z(959)), 1.4), ((s * 17, Y(211.5), Z(956.5)), 1.9), ((s * 27, Y(216), Z(962)), 1.4)], 1)
    bag = chain(h, [((s * 10, Y(219), Z(959.5)), 1.2), ((s * 18, Y(222.5), Z(957.5)), 1.7), ((s * 26, Y(219), Z(962)), 1.2)], 1)
    face = smin(face, np.minimum(lid, bag), 2)
nose = chain(h, [((0, Y(211), Z(957)), 4.2), ((0, Y(224), Z(952.5)), 4.4), ((0, Y(235.5), Z(949)), 6.2)], 3)
for s in (-1, 1):
    nose = smin(nose, ball(h, (s * 7.2, Y(237), Z(954.5)), (5, 4.6, 7)), 3)
face = smin(face, nose, 4)
lip = ball(h, (0, Y(258.5), Z(958.5)), (11, 3.4, 5.5))
face = smin(face, lip, 2)
face = smin(face, ball(h, (0, Y(273), Z(958)), (10, 6.5, 5)), 5)
for s in (-1, 1):
    ear = ball(h, (s * 43.5, Y(228), Z(1014)), (5, 17, 11))
    ear = smax(ear, -ball(h, (s * 48.5, Y(226), Z(1012)), (4, 10.5, 6)), 2)
    face = smin(face, ear, 2.5)
whisk = None
for s in (-1, 1):
    w = chain(h, [((s * 1, Y(246), Z(950)), 5.6), ((s * 11, Y(248), Z(951)), 6.6), ((s * 20, Y(253), Z(957)), 5),
                  ((s * 27, Y(255.5), Z(965)), 2.9), ((s * 31, Y(252), Z(969)), 1.4)], 3)
    whisk = w if whisk is None else smin(whisk, w, 1.5)
whisk = whisk - .35 * np.sin(np.abs(h.x) * .5 + h.y * 1.7)
face = np.minimum(face, whisk)
hair = smax(ball(h, (0, Y(212), Z(1006)), (43.5, 58, 51.5)), np.maximum(FLOOR - h.y - 252, h.z - Z(1000)), 3)
face = np.minimum(face, hair)
# The plis follows its own silhouettes and sits lower at the back.
HAT_F = [(136, 388, 398), (138, 379, 407), (141, 371, 415), (147, 363, 423), (155, 356, 429), (165, 351, 434), (180, 348, 438), (200, 345.5, 440.5), (224, 344, 442)]
HAT_S = [(136, 1005, 1022), (138, 997, 1027), (141, 989, 1033), (147, 981, 1041), (155, 974, 1048), (165, 966, 1053), (180, 957, 1057), (200, 950, 1057), (224, 948, 1054)]
hat = clip(hull(h, HAT_F, HAT_S, 2.05), h, 136.5, None, 4)
brim = (FLOOR - h.y) - (186 + (Z(954) - h.z) * .352 + (np.abs(h.x) / 45) ** 2 * 1.5)
hat = smax(hat, brim, 2.4)
face = np.minimum(face, hat)
head_ob = h.mesh(smax(face, FLOOR - h.y - 316, 2), 'Head', 1, 26000, (2.5, 7))

# ------------------------------------------------------------------- gun hands
# Built around the grip: x to the back of the right hand, y up, z along the barrel.
f = Grid((-34, -40, -46), (34, 66, 40), 1.)
fist = ball(f, (9, -5, -14), (14, 21, 24))
fist = smax(fist, -rod(f, (0, -44, -12), (0, 34, 4), 7), 2)
for i, y in enumerate((13, -1, -14.5, -27)):
    r = 7.6 - .35 * i
    dz = y * .13
    if i == 0:      # the first finger lies along the trigger guard
        pts = [((17, y, -4 + dz), r), ((16, y + 1, 13 + dz), r), ((9, y + 1, 25 + dz), r - .8), ((-3, y, 29 + dz), r - 1.6)]
    else:
        pts = [((17, y, -6 + dz), r), ((17, y, 11 + dz), r), ((3, y - 1, 20 + dz), r - .3), ((-12, y - 1, 13 + dz), r - .7), ((-14, y - 1, 1 + dz), r - 1.4)]
    fist = smin(fist, chain(f, pts, 1.5), 1.6)
thumb = chain(f, [((8, 2, -26), 9.5), ((-6, 15, -19), 8.6), ((-14, 20, -3), 7.4), ((-14, 20, 9), 5.8)], 3)
fist = smin(fist, thumb, 2.5)
fist = smin(fist, chain(f, [((6, -4, -22), 18), ((2, -2, -44), 17), ((0, 0, -62), 18)], 4, (.86, 1.1, 1)), 8)
fist_ob = f.mesh(fist, 'Fist', 1, 5200, (3, 7))

bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.name not in ('Body', 'Head', 'Fist'):
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'IsaParts.blend'), compress=False)
print('done', clock())
