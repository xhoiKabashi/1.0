"""Adem Jashari, stage 1: build the body, gear and rifle from the model sheet.

blender -b -P Art/Hero/AdemSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Adem-sheet.jpg
Writes  Library/Hero/AdemParts.blend

The rifle is an AK-47 with wooden furniture, laid out in millimetres from the real one.
Its origin is where the right hand holds the pistol grip.
"""
import bpy, sys, numpy as np
from math import pi, cos, sin
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

CX, FLOOR, CZ = frame(438.5, 1047., 1018.)
Y = lambda r: FLOOR - r
Z = lambda c: CZ - c

# -------------------------------------------------------------------------- body
g = Grid((-346, -132, -4), (346, 118, 802), 2.)
row, col = FLOOR - g.y, g.x + CX
near = lambda u, v, pts, r, soft=2.: 1 - ease(r - soft, r + soft, np.min([
    np.hypot(u - (a[0] + (b[0] - a[0]) * t), v - (a[1] + (b[1] - a[1]) * t))
    for a, b in zip(pts, pts[1:]) for d in [np.subtract(b, a)]
    for t in [np.clip(((u - a[0]) * d[0] + (v - a[1]) * d[1]) / d.dot(d), 0, 1)]], 0))
box = lambda u, v, x0, x1, y0, y1, s=2.: ease(x0 - s, x0 + s, u) * (1 - ease(x1 - s, x1 + s, u)) * ease(y0 - s, y0 + s, v) * (1 - ease(y1 - s, y1 + s, v))


def poly(u, v, pts, s=2.):
    """1 inside a convex outline given clockwise on the page."""
    m = 1.
    for a, b in zip(pts, pts[1:] + pts[:1]):
        d = np.subtract(b, a) / np.hypot(*np.subtract(b, a))
        m = m * ease(-s, s, (v - a[1]) * d[0] - (u - a[0]) * d[1])
    return m


TORSO_F = [(256, 397, 480), (268, 388, 489), (278, 374, 503), (288, 352, 525), (298, 326, 551), (306, 311, 566), (318, 306, 571),
           (340, 308, 569), (400, 316, 561), (440, 322, 555), (480, 323, 554), (500, 327, 551), (512, 331, 547), (524, 334, 544),
           (560, 330, 547), (572, 324, 553), (600, 316, 561), (620, 313, 564), (636, 312, 565), (650, 318, 559), (690, 322, 555)]
TORSO_S = [(256, 1012, 1058), (268, 1003, 1064), (280, 992, 1068), (290, 980, 1075), (300, 969, 1083), (310, 964, 1089), (320, 962, 1094),
           (340, 956, 1101), (360, 946, 1105), (380, 937, 1106), (400, 931, 1106), (420, 928, 1104), (440, 926, 1100), (460, 924, 1098),
           (480, 922, 1098), (492, 920, 1093), (504, 918, 1081), (520, 920, 1078), (536, 921, 1078), (560, 921, 1090), (580, 921, 1097),
           (600, 920, 1100), (625, 919, 1103), (636, 921, 1102), (650, 925, 1085), (690, 944, 1074)]
torso = hull(g, TORSO_F, TORSO_S, 2.35)
front, back = ease(-4, 16, g.z), 1 - ease(-16, 4, g.z)
left = np.interp(row, [270, 300, 330, 362, 390, 440, 530, 560, 580, 650], [396, 392, 394, 393, 394, 397, 397, 392, 390, 384])
right = np.interp(row, [270, 300, 330, 362, 390, 440, 530, 560, 580, 650], [484, 484, 482, 485, 486, 484, 483, 484, 487, 496])
opening = ease(left - 2, left + 2, col) * (1 - ease(right - 2, right + 2, col)) * ease(262, 272, row)
skin = poly(col, row, [(404, 286), (474, 286), (439, 362)], 1.5)
# The jacket is a shell: a shallow step at the shirt, a deep one below the belt.
relief = -opening * front * (5 + 11 * ease(556, 574, row)) - 6 * skin * front
collar = np.maximum(poly(col, row, [(388, 262), (394, 262), (394, 306), (378, 322), (342, 319)]),
                    poly(col, row, [(483, 262), (489, 262), (533, 319), (498, 322), (483, 306)]))
lapel = np.maximum(poly(col, row, [(378, 324), (393, 312), (396, 330), (394, 392), (363, 330)]),
                   poly(col, row, [(483, 312), (498, 324), (513, 331), (486, 392), (481, 330)]))
inner = np.maximum(near(col, row, [(398, 288), (410, 318), (404, 332)], 6), near(col, row, [(479, 288), (466, 318), (474, 332)], 6))
relief = relief + front * (4.5 * collar + 3 * lapel * (1 - collar) + 4 * inner)
for s in (1, -1):
    c = col if s < 0 else 2 * CX - col      # the pockets are drawn on both sides
    flap = poly(c, row, [(326, 371), (378, 371), (377, 392), (348, 401), (324, 392)], 1.2)
    relief = relief + front * (3.2 * np.maximum(flap, .55 * box(c, row, 325, 374, 385, 455)) + 2 * box(c, row, 316, 357, 572, 625))
# Shoulder straps, belt, pleats of the back
relief = relief + 3 * box(np.abs(g.x), g.z, 74, 131, -44, -18) * (row < 322)
girdle = row - np.interp(g.z, [-70, 92], [524, 549])
relief = relief + 4.2 * box(girdle, girdle, -14, 14, -14, 14, 1.5)
buckle = box(col, row, 425, 453, 533, 569, 1.) - .8 * box(col, row, 432, 446, 540, 562, 1.)
relief = relief + 4 * buckle * front
fold = np.sin(g.x * .19 + 1.5 * np.sin(row * .03)) * (ease(470, 500, row) * (1 - ease(508, 514, row)) + ease(560, 566, row) * (1 - ease(570, 612, row)))
relief = relief + 1.1 * fold * (1 - opening) + 1.2 * np.sin(row * .085 + g.x * .05 + 1.3 * np.sin(g.x * .04)) * ease(330, 360, row) * (1 - ease(470, 500, row)) * (1 - opening * front)
jacket = clip(torso - relief, g, 256, 645 + 3 * np.sin(g.x * .04), 3)
# Hollow under the hem, so that the skirt hangs free of the thighs
jacket = smax(jacket, -clip(torso + 9, g, 575, None, 6), 3)
PELVIS_F = [(520, 336, 541), (560, 332, 545), (600, 328, 549), (650, 324, 553), (680, 322, 555)]
PELVIS_S = [(520, 940, 1072), (560, 942, 1078), (600, 941, 1084), (650, 942, 1083), (680, 946, 1074)]
pelvis = clip(hull(g, PELVIS_F, PELVIS_S, 2.3) + 15 * ease(622, 672, row) ** 1.5, g, 520, 678, 8)
print('torso', clock())

LEG_F = [(600, 325, 437), (650, 322, 437), (672, 325, 436), (700, 326, 433), (720, 326, 430), (740, 326, 426), (760, 325, 422), (780, 326, 417),
         (800, 323, 416), (820, 323, 411), (840, 320, 408), (860, 317, 409), (880, 319, 406), (900, 316, 403), (912, 318, 402), (922, 325, 397), (932, 332, 391)]
LEG_S = [(600, 941, 1083), (650, 943, 1082), (660, 944, 1079), (680, 947, 1074), (700, 950, 1071), (720, 953, 1069), (740, 956, 1069), (760, 959, 1069),
         (780, 962, 1067), (800, 965, 1070), (820, 971, 1072), (840, 979, 1076), (860, 982, 1080), (880, 984, 1079), (900, 987, 1079), (912, 990, 1077),
         (922, 994, 1073), (932, 998, 1067)]
sc = CZ - g.z
legs = None
for s in (1, -1):
    f = [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in LEG_F]
    leg = hull(g, f, LEG_S, 2.15)
    # Cargo pocket with its flap, then loose folds at the knee and above the boot
    out = ease(74, 92, g.x * s)
    leg = leg - out * (5.5 * box(sc, row, 977, 1056, 676, 772, 3) + 2.6 * box(sc, row, 972, 1059, 670, 702, 1.5))
    leg = leg - 1.7 * np.sin(row * .16 + g.x * s * .05 + 1.6 * np.sin(g.z * .045)) * (ease(765, 800, row) * (1 - ease(845, 862, row))) \
        - 2.1 * np.sin(row * .21 - g.x * s * .06 + 1.5 * np.sin(g.z * .06)) * ease(850, 872, row) * (1 - ease(912, 922, row))
    leg = clip(leg, g, 606, 929, 6)
    # Boots: a shaft, a foot along a line that turns outwards, and a treaded sole
    shaft = clip(hull(g, [(910, s * 79.5 + CX - 27, s * 79.5 + CX + 27), (1000, s * 79.5 + CX - 26, s * 79.5 + CX + 26)],
                      [(910, 996, 1068), (960, 998, 1066), (985, 994, 1067), (1000, 988, 1069)], 2.2), g, 914, 1012, 2)
    shaft = shaft - 1.5 * box(row, row, 921, 929, 921, 929, 1.5)
    ax, az = s * .20, .98
    u = (g.x - s * 79) * ax + (g.z + 13) * az
    v = (g.x - s * 79) * az - (g.z + 13) * ax
    wide = np.interp(u, [-44, -38, -20, 0, 30, 62, 88, 102, 110], [7, 19, 25, 26, 27, 31, 28, 18, 6])
    tall = np.interp(u, [-44, -34, -18, 28, 40, 54, 72, 92, 104, 110], [34, 58, 84, 80, 68, 53, 43, 35, 26, 16])
    shoe = ((np.abs(v / wide) ** 2.4 + np.abs(g.y / tall) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(wide, tall)
    shoe = smax(shoe, np.abs(u - 33) - 76, 5)
    laces = near(v, u, [(0, 22), (0, 58)], 13, 3) * (g.y > 34)
    shoe = shoe - laces * (1 + 1.5 * np.sin(u * .75))
    welt = ((np.abs(v / (wide + 4)) ** 2.4) ** (1 / 2.4) - 1) * (wide + 4)
    welt = smax(smax(welt, np.abs(u - 33) - 79, 6), np.abs(g.y - 7) - 7, 1.5)
    welt = smax(welt, -smax(np.abs(u + 3) - 6, g.y - 5, 1), 1)
    boot = np.minimum(smin(shaft, shoe, 5), welt)
    leg = np.minimum(leg, boot)
    legs = leg if legs is None else smin(legs, leg, 4)
body = np.minimum(jacket, smin(pelvis, legs, 9))
print('legs', clock())

ARM = [((112, 692, -33), 47), ((152, 656, -32), 45), ((207, 608, -26), 40), ((255, 573, -17), 35.5), ((296, 547, -8), 31)]
d = np.array([296 - 207, 547 - 608]) / np.hypot(296 - 207, 547 - 608)
for s in (1, -1):
    flip = lambda c: (s * c[0], c[1], c[2])
    arm = chain(g, [(flip(c), r) for c, r in ARM], 6)
    along = (g.x * s - 112) * d[0] + (g.y - 692) * d[1]
    crease = np.sin(along * .10 + g.z * .055 + 1.7 * np.sin(g.x * .031)) + .6 * np.sin(along * .19 - g.z * .08 + g.y * .03)
    arm = arm - 1.15 * crease * ease(24, 90, along) * (1 - ease(196, 212, along))
    # Buttoned cuff, with room for the wrist
    arm = arm - 2.6 * ease(203, 206, along) * (1 - ease(240, 243, along))
    arm = smax(arm, along - 237, 2)
    arm = smax(arm, -smax(rod(g, flip((207, 608, -26)), flip((330, 521, -3)), 22), 222 - along, 2), 2)
    body = smin(body, arm, 6)
# Chest and throat below the beard
throat = clip(rod(g, (0, Y(372), Z(985)), (0, Y(268), Z(1014)), 26, 33), g, 262, 372, 3)
body = np.minimum(body, throat)
body_ob = g.mesh(body, 'Body', 2, 42000)

# -------------------------------------------------------------------------- head
h = Grid((-75, -86, 734), (75, 68, 914), .8)
hr = FLOOR - h.y
skull = ball(h, (0, Y(205), Z(1007)), (43, 57, 52))
jaw = ball(h, (0, Y(243), Z(985)), (38, 37, 30))
face = smin(skull, jaw, 14)
for s in (-1, 1):
    face = smin(face, ball(h, (s * 25, Y(229), Z(970)), (12, 11, 12)), 8)
face = smax(face, np.abs(h.x) - np.interp(hr, [185, 215, 245, 275], [41.5, 41.5, 39, 30]), 7)
face = smin(face, rod(h, (0, Y(320), Z(1019)), (0, Y(250), Z(1015)), 34, 33), 5)
for s in (-1, 1):
    face = smin(face, chain(h, [((0, Y(205), Z(953)), 4), ((s * 13, Y(205.5), Z(953)), 4.8), ((s * 29, Y(204.5), Z(962.5)), 2.6)], 2), 5)
for s in (-1, 1):
    face = smax(face, -ball(h, (s * 18, Y(212.5), Z(946)), (11.5, 7, 9.5)), 5)
    face = np.minimum(face, ball(h, (s * 18, Y(212), Z(965)), (9.5, 8, 9.5)))
    lid = chain(h, [((s * 8, Y(214), Z(957)), 1.2), ((s * 18, Y(206.6), Z(954.5)), 1.8), ((s * 28, Y(212.5), Z(961)), 1.3)], 1)
    bag = chain(h, [((s * 9, Y(215.5), Z(957.5)), 1.1), ((s * 18, Y(218.5), Z(955.5)), 1.6), ((s * 27, Y(215.5), Z(961)), 1.2)], 1)
    face = smin(face, np.minimum(lid, bag), 2)
nose = chain(h, [((0, Y(209), Z(952.5)), 4.6), ((0, Y(220), Z(948.5)), 5), ((0, Y(229), Z(946)), 6.8)], 3)
for s in (-1, 1):
    nose = smin(nose, ball(h, (s * 8, Y(231), Z(951)), (5.4, 4.8, 7)), 3)
face = smin(face, nose, 4)
for s in (-1, 1):
    ear = smax(ball(h, (s * 46, Y(227), Z(1020)), (5, 16, 11)), -ball(h, (s * 51, Y(225), Z(1018)), (4, 10, 6)), 2)
    face = smin(face, ear, 2.5)
# Beard: a full shape from ear to ear, combed into locks
beard = ball(h, (0, Y(268), Z(973)), (46, 36, 33))
for s in (-1, 1):
    beard = smin(beard, chain(h, [((s * 43, Y(232), Z(1004)), 6), ((s * 42, Y(248), Z(995)), 12), ((s * 33, Y(264), Z(982)), 18)], 6), 9)
beard = smax(beard, -smin(ball(h, (0, Y(255), Z(940)), (16, 4.5, 13)), ball(h, (0, Y(236), Z(958)), (32, 12, 22)), 3), 4)
angle = np.arctan2(h.x, h.z - Z(1000))
lock = np.sin(angle * 17 + 2.2 * np.sin(h.y * .09) + .02 * h.y) + .55 * np.sin(angle * 37 - h.y * .12)
beard = beard - (1.15 * lock + .8) * ease(244, 262, hr) - .7 * np.sin(angle * 11 + h.y * .4) * ease(285, 300, hr)
face = np.minimum(face, beard)
face = smin(face, ball(h, (0, Y(254.5), Z(952.5)), (12, 3.4, 5.5)), 1.5)
whisk = None
for s in (-1, 1):
    w = chain(h, [((s * 2, Y(242), Z(947)), 5.6), ((s * 13, Y(244.5), Z(947.5)), 7), ((s * 25, Y(251), Z(955)), 6.6), ((s * 36, Y(258), Z(965)), 5), ((s * 42, Y(262), Z(972)), 2.6)], 3)
    whisk = w if whisk is None else smin(whisk, w, 1.5)
face = np.minimum(face, whisk - .55 * np.sin(np.abs(h.x) * .45 + h.y * 1.45))
# Hair, combed back and down to the collar
HAIR_F = [(138.6, 434, 443), (140.5, 423, 454), (144, 411, 466), (150, 400, 475), (160, 394, 483), (170, 386, 490), (180, 384, 492), (190, 380, 496), (200, 375, 502),
          (207, 372, 505), (215, 373, 504), (225, 378, 498), (235, 382, 494), (245, 385, 492), (258, 393, 485)]
HAIR_S = [(138.6, 1002, 1012), (140.5, 988, 1024), (144, 976, 1036), (150, 967, 1043), (160, 961, 1055), (168, 961, 1060), (180, 967, 1064), (190, 976, 1066), (200, 985, 1069),
          (207, 994, 1072), (214, 1012, 1072), (220, 1030, 1070), (230, 1032, 1070), (240, 1033, 1072), (250, 1036, 1068), (258, 1040, 1058)]
hair = clip(hull(h, HAIR_F, HAIR_S, 2.2), h, 139, 258, 4)
sweep = h.y * .42 + h.z * .38 + np.abs(h.x) * .95
wave = 2.4 * np.sin(h.z * .05 + h.y * .03)
hair = hair - .6 * np.sin(sweep * .62 + wave) - .42 * np.sin(sweep * 1.37 + 1.7 * wave) - 1.3 * np.sin(h.y * .33 + h.x * .12) * ease(212, 236, hr)
face = np.minimum(face, hair)
head_ob = h.mesh(smax(face, hr - 312, 2), 'Head', 1, 32000, (2.5, 7))

# ------------------------------------------------------------- pouches and binoculars
e = Grid((-138, -140, 425), (138, 52, 662), 1.2)
er = FLOOR - e.y


def pack(x, top, bottom, z, size, yaw, lean=0., deep=11.):
    """A leather pouch with a flap, its back against the belt."""
    a, t = np.radians(yaw), np.radians(lean)
    cy = Y((top + bottom) / 2)
    px, pz, py = e.x - x, e.z - z, e.y - cy
    px, py = px * np.cos(t) + py * np.sin(t), py * np.cos(t) - px * np.sin(t)
    u, w = px * np.cos(a) - pz * np.sin(a), px * np.sin(a) + pz * np.cos(a)
    half = (bottom - top) / 2
    bulge = 2 * np.cos(np.clip(u / size, -1, 1) * 1.5)

    def slab(sides, r):
        q = [np.abs(k) - m + r for k, m in sides]
        return np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r

    f = slab([(u, size), (py, half), (w, deep + bulge)], 4.5)
    flap = slab([(u, size + 1.8), (py - half * .42, half * .62 - np.abs(u) * .18), (w - 1, deep + bulge + 2)], 3.5)
    stud = np.sqrt(u ** 2 + (py + half * .02) ** 2 + (w - deep - 3.5) ** 2) - 3
    return np.minimum(np.minimum(f, flap), stud)


gear = np.minimum(pack(-75, 516, 573, 88, 19, -16, 2), pack(-101, 509, 566, 57, 15, -48, 2))
gear = np.minimum(gear, np.minimum(pack(82, 515, 572, 86, 19, 18, -2), pack(108, 506, 565, 50, 14, 52, -2)))
gear = np.minimum(gear, pack(-121, 506, 608, 2, 17, -84, 3, 9))
tube = lambda a, b, ra, rb: smax(rod(e, a, b, ra, rb), np.abs((e.y - (a[1] + b[1]) / 2) - (e.z - (a[2] + b[2]) / 2) * .19) - (a[1] - b[1]) / 2, 1.5)
for s in (-1, 1):
    # Measured tilt: the barrels spread towards the lenses and lean away from the chest.
    for a, b, ra, rb in (((19, 399, 926), (20, 414, 923), 10, 10), ((20, 411, 924), (21, 417, 922), 8, 8), ((22, 413, 919), (28, 453, 912), 15.5, 17),
                         ((30, 451, 911), (33, 487, 906), 12.5, 15), ((33, 478, 906), (33.6, 488, 905), 16.3, 16.3), ((28, 448, 912), (28.5, 454, 911), 18, 18)):
        gear = np.minimum(gear, tube((s * a[0], Y(a[1]), Z(a[2])), (s * b[0], Y(b[1]), Z(b[2])), ra, rb))
    gear = smax(gear, -tube((s * 33, Y(482), Z(906)), (s * 34, Y(494), Z(904)), 13, 13), 1)
gear = np.minimum(gear, tube((0, Y(413), Z(917)), (0, Y(450), Z(912)), 7, 7))
for r0 in (422, 446):
    gear = np.minimum(gear, smax(rod(e, (-20, Y(r0), Z(916)), (20, Y(r0), Z(916)), 9), np.abs(er - r0) - 3.5, 1))
gear_ob = e.mesh(gear, 'Gear', 1, 15000, (3, 8))


# ------------------------------------------------------------------- gun hands
def grip(name, R, trigger, wrap=0.):
    """A hand closed around a bar of radius R. x is the back of the hand, y up along the bar, z away from the arm."""
    f = Grid((-40, -46, -46), (40, 70, 40), 1.)
    o = R - 7
    fist = ball(f, (9, -5, -14 - o), (14 + o * .3, 21, 24))
    for i, y in enumerate((13, -1, -14.5, -27)):
        r, dz = 7.6 - .35 * i, y * .13
        if i == 0 and trigger:
            pts = [((17, y, -4 + dz), r), ((16, y + 1, 13 + dz), r), ((9, y + 1, 25 + dz), r - .8), ((-3, y, 29 + dz), r - 1.6)]
        else:
            pts = [((17 + o, y, -6 + dz), r), ((17 + o, y, 10 + o * .5 + dz), r), ((5 + o * .3, y - 1, 20 + o + dz), r - .3),
                   ((-9 - o * .5, y - 1, 16 + o * .6 + dz), r - .7), ((-14 - o, y - 1, 3 + dz), r - 1.4)]
        fist = smin(fist, chain(f, pts, 1.5), 1.6)
    thumb = chain(f, [((8, 2, -26 - o), 9.5), ((-6 - o * .3, 15, -19 - o), 8.6), ((-14 - o, 20, -3), 7.4), ((-14 - o, 21, 9), 5.8)], 3)
    fist = smin(fist, thumb, 2.5)
    fist = smin(fist, chain(f, [((6, -4, -22 - o), 18), ((2, -2, -44), 17), ((0, 0, -62), 18)], 4, (.86, 1.1, 1)), 8)
    fist = smax(fist, -rod(f, (0, -60, 0), (0, 60, 0), R), 2)
    return f.mesh(fist, name, 1, 5200, (3, 7))


grip('Fist', 7, True)
grip('Hold', 12.5, False)

# ----------------------------------------------------------------------- the rifle
MM = .52
verts, faces, stuff = [], [], []
STEEL, WOOD, BLACK, BRIGHT = 0, 1, 2, 3


def solid(pts, polys, kind, bevel=0., steps=1):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    for p in polys:
        bm.faces.new([vs[i] for i in p])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        sharp = [k for k in bm.edges if k.is_manifold and k.calc_face_angle(0) > .5]
        bmesh.ops.bevel(bm, geom=sharp, offset=bevel, segments=steps, profile=.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.verts.index_update()
    n = len(verts)
    verts.extend(tuple(v.co) for v in bm.verts)
    faces.extend(tuple(v.index + n for v in p.verts) for p in bm.faces)
    stuff.extend([kind] * len(bm.verts))
    bm.free()


def plate(outline, half, kind, bevel=1.2, steps=1, x=0., taper=None):
    """Side profile (z, y) given a width. taper(z, y) scales the width."""
    n, t = len(outline), taper or (lambda z, y: 1)
    pts = [(x + s * half * t(z, y), y, z) for s in (-1, 1) for z, y in outline]
    solid(pts, [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], kind, bevel, steps)


def bar(a, b, r, kind, r2=None, n=16, flat=1.):
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    p = np.cross(d, (1, 0, 0) if abs(d[0]) < .9 else (0, 1, 0))
    p /= np.linalg.norm(p)
    q = np.cross(d, p)
    r2 = r if r2 is None else r2
    ring = lambda c, k: [tuple(c + k * (p * cos(2 * pi * i / n) + q * sin(2 * pi * i / n)) * (flat, 1, 1)) for i in range(n)]
    solid(ring(a, r) + ring(b, r2), [list(range(n)), list(range(n, 2 * n))] + [[i, (i + 1) % n, (i + 1) % n + n, i + n] for i in range(n)], kind)


# z runs to the muzzle and y up; the bore is the line y = 0.
plate([(-45, -40), (222, -40), (222, 8), (-45, 8)], 16, STEEL, 1.5)                                              # receiver
plate([(-38, 6), (178, 6), (178, 24), (168, 30), (-22, 30), (-38, 20)], 15, STEEL, 5, 3)                         # dust cover
for z in (10, 45, 80, 115, 150):
    plate([(z, 10), (z + 8, 10), (z + 8, 31.5), (z, 31.5)], 15.8, STEEL, 4, 2)                                   # its ribs
plate([(-45, -38), (-60, -34), (-60, 2), (-45, 6)], 14, STEEL, 1)
plate([(-335, -96), (-335, 6), (-300, 7), (-180, 1), (-110, 0), (-58, 4), (-52, -4), (-52, -34), (-80, -40), (-180, -58)], 17, WOOD, 7, 4,
      taper=lambda z, y: np.interp(z, [-335, -200, -100, -50], [1.12, 1.05, .85, .8]))                            # stock
plate([(-341, -97), (-341, 7), (-335, 7), (-335, -97)], 18.5, STEEL, 1)                                          # butt plate
plate([(178, -8), (226, -8), (226, 26), (214, 36), (186, 36), (178, 28)], 15, STEEL, 1.5)                        # rear sight block
plate([(186, 36), (238, 34), (238, 39), (186, 44)], 7, STEEL, .8)
plate([(192, 42), (204, 42), (204, 49), (192, 49)], 10, STEEL, .8)
plate([(222, -40), (222, 5), (240, 9), (345, 7), (356, 2), (356, -26), (345, -33), (290, -40)], 21, WOOD, 8, 4,
      taper=lambda z, y: np.interp(z, [222, 290, 356], [.9, 1, .82]))                                            # lower handguard
bar((0, 24, 238), (0, 24, 352), 17, WOOD, 15, 20)                                                               # upper handguard
bar((0, 24, 226), (0, 24, 239), 14, STEEL)
plate([(352, -30), (364, -28), (364, 36), (352, 40)], 17, STEEL, 2, 2)                                           # retainer
bar((0, 24, 360), (0, 24, 418), 9.5, STEEL)                                                                     # gas tube
plate([(412, -14), (452, -14), (446, 12), (430, 36), (408, 36), (408, 12)], 11, STEEL, 2, 2)                     # gas block
bar((0, 0, 222), (0, 0, 585), 8.2, STEEL, 7.6, 18)                                                              # barrel
bar((0, -17, 350), (0, -17, 570), 3, BRIGHT, None, 8)                                                           # cleaning rod
plate([(520, -21), (556, -21), (556, 10), (548, 18), (528, 18), (520, 10)], 9.5, STEEL, 2, 2)                    # front sight
for s in (-1, 1):
    plate([(530, 16), (546, 16), (543, 56), (533, 56)], 1.7, STEEL, .5, x=s * 7.5)
bar((0, 14, 538), (0, 46, 538), 2.4, STEEL, None, 8)
bar((0, 0, 574), (0, 0, 606), 11.5, STEEL, 11, 18)                                                              # muzzle nut
bar((0, 0, 606), (0, 0, 606.6), 6.2, BLACK, None, 14)
# Curved magazine: ribbed sections swept along an arc
arc = lambda t: np.array([84 + 14 * t + 74 * t * t, -36 - 208 * t + 14 * t * t])
rails = [(arc(t) - (d := np.array([1, .06 + .62 * t]) / np.hypot(1, .06 + .62 * t)) * 32, arc(t) + d * 32) for t in np.linspace(0, 1, 9)]
plate([tuple(a) for a, _ in rails] + [tuple(b) for _, b in rails[::-1]], 12.5, STEEL, 2.5, 2)
for w in (-.45, 0, .45):
    mid = [(a + b) / 2 + (b - a) * w for a, b in rails[1:-1]]
    side = [(a + b) / 2 + (b - a) * (w + .13) for a, b in rails[1:-1]]
    plate([tuple(p) for p in mid] + [tuple(p) for p in side[::-1]], 14, STEEL, 1)
plate([tuple(arc(1) + (-36, -26)), tuple(arc(1) + (30, 14)), tuple(arc(1) + (27, 20)), tuple(arc(1) + (-39, -20))], 14.5, STEEL, 1)
# Pistol grip, trigger and guard
plate([(-26, -38), (12, -38), (8, -62), (-6, -132), (-14, -138), (-44, -130), (-46, -122), (-28, -64)], 14.5, WOOD, 5, 3)
for a, b in (((18, -40), (18, -66)), ((18, -66), (30, -74)), ((30, -74), (62, -72)), ((62, -72), (70, -40))):
    bar((0, a[1], a[0]), (0, b[1], b[0]), 3, STEEL, None, 8)
for a, b in (((38, -38), (41, -52)), ((41, -52), (48, -63))):
    bar((0, a[1], a[0]), (0, b[1], b[0]), 2.6, BRIGHT, None, 8)
plate([(72, -40), (80, -40), (78, -62), (72, -60)], 6, STEEL, .8)
# Right side (his right is -x): selector, bolt, charging handle; rivets on both sides
plate([(-22, -4), (-6, 2), (112, 0), (118, -7), (112, -11), (0, -14), (-18, -14)], 1.6, STEEL, .6, x=-17.5)
plate([(70, 9), (150, 9), (150, 21), (70, 21)], 1.2, BRIGHT, .4, x=-15.2)
bar((-14, 14, 142), (-39, 16, 142), 5, STEEL, 4.2, 12)
for s in (-1, 1):
    for z, y in ((-34, -30), (-30, -8), (22, -30), (66, -32), (140, -30), (205, -32), (205, -8), (190, 14)):
        bar((s * 15.5, y, z), (s * 17.4, y, z), 3.4, STEEL, 2.6, 10)
# The hand holds the pistol grip here.
HOLD = np.array([0, -82., -14.])
me = bpy.data.meshes.new('Rifle')
p = (np.array(verts) - HOLD) * MM
me.from_pydata(np.stack([p[:, 0], -p[:, 2], p[:, 1]], 1).tolist(), [], faces)
rifle = bpy.data.objects.new('Rifle', me)
bpy.context.scene.collection.objects.link(rifle)
bm = bmesh.new()
bm.from_mesh(me)
bm.normal_update()
from mathutils.bvhtree import BVHTree
tree = BVHTree.FromBMesh(bm)
rng = np.random.default_rng(4)
rays = rng.normal(size=(40, 3))
rays /= np.linalg.norm(rays, axis=1, keepdims=True)
dark = []
for v in bm.verts:
    way = [Vector(r) if Vector(r).dot(v.normal) > 0 else -Vector(r) for r in rays]
    dark.append(sum(tree.ray_cast(v.co + v.normal * .4, w, 26)[0] is not None for w in way) / len(way))
bm.free()
me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(1.1 - .95 * np.array(dark), .25, 1).astype(np.float32))
me.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.array(stuff, np.float32))
print('Rifle', len(verts), 'verts', len(faces), 'faces', clock())

bpy.context.view_layer.update()
for o in list(bpy.data.objects):
    if o.name not in ('Body', 'Head', 'Gear', 'Fist', 'Hold', 'Rifle'):
        bpy.data.objects.remove(o)
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'AdemParts.blend'), compress=False)
print('done', clock())
