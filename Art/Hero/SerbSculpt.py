"""The Serbian man-at-arms, stage 1: build his body, crossbow, sword and cape from the model sheet.

blender -b -P Art/Hero/SerbSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Serb-sheet.jpg
Writes  Library/Hero/SerbParts.blend (the soldier) and SerbChiefParts.blend (his commander)

The sheet holds the owner's three pictures side by side at twice their size: front, left side
(mirrored, so that he faces left) and back. He stands in a T-pose.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

CX, FLOOR, CZ = frame(512., 988., 1548.)
Y = lambda r: FLOOR - r
Z = lambda c: CZ - 1024 - c         # column within the side view
side = lambda t: [(r, a + 1024, b + 1024) for r, a, b in t]
box = lambda v, a, b, s=2.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))

# -------------------------------------------------------------------------- body
g = Grid((-366, -112, -4), (366, 134, 800), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)

TUNIC_F = [(206, 470, 554), (213, 458, 566), (219, 442, 582), (225, 424, 600), (232, 407, 617), (240, 401, 623), (300, 403, 621), (360, 403, 621),
           (400, 409, 615), (425, 411, 613), (440, 416, 608), (446, 419, 605), (470, 418, 606), (478, 412, 612), (500, 405, 619), (540, 396, 628),
           (580, 387, 637), (620, 379, 645), (650, 376, 648)]
TUNIC_S = [(206, 482, 566), (213, 478, 573), (220, 474, 579), (232, 470, 585), (244, 468, 593), (256, 465, 599), (268, 460, 602), (292, 450, 604),
           (316, 446, 605), (340, 440, 603), (380, 434, 602), (400, 432, 600), (425, 431, 594), (440, 434, 584), (446, 436, 580), (470, 434, 581),
           (478, 432, 588), (500, 434, 596), (540, 430, 604), (580, 426, 606), (620, 423, 611), (650, 423, 611)]
tunic = hull(g, TUNIC_F, side(TUNIC_S), 2.35)
# Mail collar: it hangs over the tunic in a half circle at the front and at the back.
hem = np.where(g.z > 0, 302 - 62 * (np.minimum(ax, 92) / 92) ** 2.2, 277 - 40 * (np.minimum(ax, 92) / 92) ** 2.2)
relief = 4.5 * (1 - ease(hem - 2, hem + 2, row)) * (1 - ease(88, 93, ax))
# Loose cloth: soft folds that gather above the belt and fall open below it.
turn = np.arctan2(g.x, g.z)
relief = relief + 2.4 * np.sin(turn * 11 + 1.5 * np.sin(row * .02)) * box(row, 405, 444, 14)
relief = relief + 2.2 * np.sin(turn * 9 + .8 + 1.1 * np.sin(row * .013)) * ease(474, 520, row)
relief = relief + 1.3 * np.sin(turn * 5 + row * .035) * box(row, 312, 420, 16)
tunic = tunic - relief
# Four slits, open to the hem; at the hem the threads are worn.
frayed = 641 - 6 * front * (1 - ease(0, 70, ax)) + 2.2 * np.sin(g.x * .21 + g.z * .17) + 1.4 * np.sin(g.x * .53 - g.z * .31)
tunic = clip(tunic, g, 204, None, 3)
tunic = smax(tunic, row - frayed, 1.5)
slit = np.minimum(ax - np.interp(row, [500, 648], [-1.5, 25]), np.abs(g.z + 4) - np.interp(row, [512, 640], [-1.5, 14]) + 99 * (ax < 60))
shell = smax(tunic, -(tunic + 4.5), 1)                      # below the belt the tunic is a cloth, not a solid
shell = smax(shell, -slit, 1.5)
tunic = np.where(row < 486, tunic, np.where(row < 500, np.minimum(tunic, 99), shell))
# The quilted coat below it, with its own slit in the middle and piping along the hem.
QUILT_F = [(440, 424, 600), (480, 418, 606), (540, 404, 620), (600, 393, 631), (650, 387, 637), (690, 384, 640)]
QUILT_S = [(440, 442, 574), (480, 440, 580), (540, 438, 596), (600, 433, 602), (650, 430, 603), (690, 430, 603)]
quilt = hull(g, QUILT_F, side(QUILT_S), 2.4)
length = 686 - 7 * ease(20, 120, ax)
u, v = turn * 96, row
stitch = np.minimum(np.abs((u + v) % 26 - 13), np.abs((u - v) % 26 - 13))
quilt = quilt + 1.5 * (1 - ease(0, 5, stitch)) - 2 * box(row, 676, 700, 2)
quilt = clip(quilt, g, 470, None, 3)
quilt = smax(quilt, row - length, 2)
quilt = smax(quilt, -clip(quilt + 7, g, 560, None, 4), 2)
gap = ax - np.interp(row, [522, 690], [-1.5, 17])
quilt = smax(quilt, -gap, 2)
body = np.minimum(tunic, quilt)
# His hips fill the coat, so that nobody looks through the slits.
hips = clip(hull(g, [(490, 424, 600), (560, 412, 612), (672, 404, 620)], side([(490, 446, 570), (672, 456, 578)]), 2.4), g, 490, 672, 10)
body = np.minimum(body, hips)
# Belt, buckle and the end that hangs down
strap = hull(g, [(440, 416, 608), (476, 416, 608)], side([(440, 434, 584), (476, 434, 584)]), 2.35) - 4.5
strap = clip(strap, g, 445, 471, 2)
col = g.x + CX
buckle = np.maximum(box(col, 494, 525, 1.2) * box(row, 452, 485, 1.2) - .9 * box(col, 501, 518, 1.2) * box(row, 459, 478, 1.2), 0)
tongue = box(col, 533, 552, 1.2) * (1 - ease(569, 574, row + .5 * np.abs(col - 542.5))) * ease(466, 470, row)
face_z = Z(434) + 6
strap = np.minimum(strap, np.where(buckle > .5, np.abs(g.z - face_z) - 3, 9))
tail = np.abs(g.z - np.interp(row, [466, 500, 574], [face_z - 2, 93, 101])) - 2.4
body = np.minimum(body, np.minimum(strap, smax(tail, (.5 - tongue) * 6, 1)))
print('tunic', clock())

LEG_F = [(560, 404, 503), (640, 404, 503), (680, 404, 502), (700, 406, 498), (720, 406, 494), (740, 408, 491), (752, 405, 489), (768, 402, 487), (785, 403, 484),
         (800, 404, 479), (806, 407, 477)]
LEG_S = [(560, 462, 562), (640, 465, 564), (680, 467, 566), (700, 468, 566), (720, 471, 565), (740, 475, 568), (760, 482, 572), (780, 488, 576), (800, 494, 578), (806, 497, 576)]
BOOT_F = [(800, 404, 480), (806, 403.5, 480), (820, 405, 478), (840, 405, 475), (860, 407, 472), (880, 409, 469), (900, 412, 466), (920, 414, 464), (940, 418, 464), (960, 420, 464)]
BOOT_S = [(800, 496, 580), (806, 496, 580), (820, 498, 579), (840, 500, 578), (860, 501, 576), (880, 504, 574), (900, 502, 571), (920, 498, 570), (940, 496, 573), (960, 496, 574)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    leg = hull(g, flip(LEG_F), side(LEG_S), 2.15)
    leg = leg - 2.2 * np.sin(row * .19 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 742, 802, 10)
    leg = clip(leg, g, 575, 808, 3)
    shaft = hull(g, flip(BOOT_F), side(BOOT_S), 2.15)
    shaft = shaft - 1.8 * np.sin(row * .25 + g.x * s * .06 + 1.3 * np.sin(g.z * .07)) * box(row, 878, 918, 8)
    shaft = clip(shaft, g, 803, 966, 2)
    # The foot lies along a line that turns outwards.
    ang = np.radians(13)
    dx, dz = s * np.sin(ang), np.cos(ang)
    u = (g.x - s * 72) * dx + (g.z + 14) * dz
    w = (g.x - s * 72) * dz - (g.z + 14) * dx
    wide = np.interp(u, [-38, -32, -16, 10, 38, 68, 93, 106, 112], [8, 19, 26, 27, 29, 33, 29, 19, 7])
    tall = np.interp(u, [-38, -30, -14, 14, 32, 50, 70, 91, 104, 112], [34, 60, 84, 84, 70, 54, 44, 35, 27, 16])
    shoe = ((np.abs(w / wide) ** 2.4 + np.abs(g.y / tall) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(wide, tall)
    shoe = smax(shoe, np.abs(u - 37) - 76, 5)
    # A strap over the instep, with its buckle on the outside
    over = np.abs(g.y - np.interp(u, [-30, 20, 50], [46, 60, 40])) - 5
    shoe = shoe - 2.4 * (1 - ease(-1, 1.5, over)) * box(u, -30, 46, 4)
    knob = ball(g, (s * 103, 52, 6), (5, 7, 7))
    welt = smax((np.abs(w / (wide + 3)) - 1) * (wide + 3), np.abs(g.y - 5) - 5, 1.5)
    welt = smax(smax(welt, np.abs(u - 37) - 79, 5), -smax(np.abs(u + 2) - 6, g.y - 4, 1), 1)
    boot = np.minimum(np.minimum(smin(shaft, shoe, 6), welt), knob)
    leg = np.minimum(leg, boot)
    legs = leg if legs is None else np.minimum(legs, leg)
body = np.minimum(body, legs)
print('legs', clock())

# Arms, straight out: mail to above the elbow, a padded sleeve, a bracer.
ARM_X = [60, 92, 110, 132, 152, 172, 192, 200.5, 203, 215, 232, 252, 254, 256, 272, 292, 312, 334, 336, 352, 360]
ARM_R = [287, 288, 289, 289, 292.5, 297.5, 300, 300, 297.5, 297.5, 297.5, 295.5, 295, 295, 294, 295, 297, 300, 301, 302.5, 303]
ARM_H = [40, 49, 52, 50, 46.5, 45.5, 45.5, 45, 37, 37, 35.5, 34, 34, 36.5, 34.5, 32, 29.5, 27, 23.5, 23, 21]
mid, rad = np.interp(ax, ARM_X, ARM_R), np.interp(ax, ARM_X, ARM_H)
AZ = -19
dy, dz = g.y - Y(mid), g.z - AZ
rad = rad + 1.3 * np.sin(ax * .33 + 1.2 * np.sin(np.arctan2(dy, dz) * 2)) * box(ax, 204, 250, 4) + .9 * np.sin(ax * .23 + dy * .06) * box(ax, 112, 196, 6)
arm = np.sqrt(dy ** 2 + dz ** 2) - rad
# Steel plate on the bracer, with rivets, and two straps with buckles under it
way = np.arctan2(dy, dz)
steel = box(ax, 262, 328, 1.2) * box(way, .30, 1.45, .06)
bands = np.maximum(box(ax, 266, 278, 1.2), box(ax, 312, 322, 1.2))
arm = arm - 2.2 * steel - 1.6 * bands * (1 - steel)
arm = smax(smax(arm, ax - 357, 2), 70 - ax, 2)
for x, r0 in ((272, 326), (317, 319)):
    arm = np.minimum(arm, np.minimum(ball(g, (x, Y(r0), AZ + 14), (6, 7, 7)), ball(g, (-x, Y(r0), AZ + 14), (6, 7, 7))))
# The armhole of the tunic lies over the padded coat.
arm = np.where(ax < 109, arm + 3 * (1 - ease(98, 109, ax)), arm)
body = np.minimum(body, arm)
armpit = smax(ball(g, (100, Y(318), AZ), (18, 44, 40)), 88 - ax, 2)
body = np.minimum(body, np.minimum(armpit, smax(ball(g, (-100, Y(318), AZ), (18, 44, 40)), 88 - ax, 2)))
body_ob = g.mesh(body, 'Body', 1, 10500)

# -------------------------------------------------------------------------- head
h = Grid((-72, -100, 738), (72, 76, 952), .8)
hr, hx = FLOOR - h.y, np.abs(h.x)
skull = ball(h, (0, Y(149), Z(518)), (43, 57, 52))
jaw = ball(h, (0, Y(190), Z(492)), (38, 37, 32))
face = smin(skull, jaw, 14)
for s in (-1, 1):
    face = smin(face, ball(h, (s * 25, Y(174), Z(474)), (12, 11, 12)), 8)
face = smax(face, hx - np.interp(hr, [130, 160, 190, 220], [41.5, 41.5, 39, 30]), 7)
for s in (-1, 1):
    face = smin(face, chain(h, [((0, Y(150), Z(456)), 4), ((s * 13, Y(149.5), Z(455)), 4.8), ((s * 29, Y(149), Z(465)), 2.6)], 2), 5)
for s in (-1, 1):
    face = smax(face, -ball(h, (s * 19, Y(156.5), Z(448)), (11.5, 7, 9.5)), 5)
    face = np.minimum(face, ball(h, (s * 19, Y(156), Z(467)), (9.5, 8, 9.5)))
    lid = chain(h, [((s * 9, Y(158), Z(459)), 1.2), ((s * 19, Y(151), Z(456.5)), 1.8), ((s * 29, Y(156.5), Z(463)), 1.3)], 1)
    bag = chain(h, [((s * 10, Y(159.5), Z(459.5)), 1.1), ((s * 19, Y(162.5), Z(457.5)), 1.6), ((s * 28, Y(159.5), Z(463)), 1.2)], 1)
    face = smin(face, np.minimum(lid, bag), 2)
nose = chain(h, [((0, Y(153), Z(455)), 4.6), ((0, Y(167), Z(449.5)), 5.4), ((0, Y(179), Z(446.5)), 7)], 3)
for s in (-1, 1):
    nose = smin(nose, ball(h, (s * 8, Y(181), Z(453)), (5.6, 5, 7)), 3)
face = smin(face, nose, 4)
# A short full beard, close to the jaw, and a moustache
beard = ball(h, (0, Y(207), Z(478)), (37, 30, 31))
for s in (-1, 1):
    beard = smin(beard, chain(h, [((s * 39, Y(172), Z(500)), 5), ((s * 37, Y(190), Z(489)), 10), ((s * 24, Y(206), Z(474)), 15)], 5), 8)
beard = smax(beard, -smin(ball(h, (0, Y(199), Z(444)), (15, 5, 13)), ball(h, (0, Y(178), Z(460)), (31, 13, 22)), 3), 4)
way = np.arctan2(h.x, h.z - Z(505))
beard = beard - (.7 * np.sin(way * 19 + 2.2 * np.sin(h.y * .09)) + .4 * np.sin(way * 41 - h.y * .12)) * ease(190, 208, hr)
face = np.minimum(face, beard)
face = smin(face, ball(h, (0, Y(199), Z(454)), (12, 3.4, 5.5)), 1.5)
for s in (-1, 1):
    face = smin(face, chain(h, [((s * 2, Y(190), Z(452)), 4), ((s * 13, Y(192), Z(453.5)), 5), ((s * 24, Y(199), Z(461)), 4.4), ((s * 30, Y(208), Z(467)), 3)], 2), 1.5)
face = smin(face, rod(h, (0, Y(262), Z(515)), (0, Y(200), Z(508)), 36, 34), 5)

# Hood of mail: close round the head, open at the face, spreading over the shoulders
HOOD_F = [(120, 462, 562), (150, 458, 566), (190, 457, 567), (204, 456, 568), (212, 451, 573), (219, 442, 582), (226, 431, 593), (236, 424, 600), (250, 420, 604)]
HOOD_S = [(120, 466, 556), (150, 463, 564), (175, 463, 565), (196, 464, 565), (206, 465, 568), (214, 467, 574), (222, 468, 581), (236, 466, 588), (250, 464, 594)]
hood = hull(h, HOOD_F, side(HOOD_S), 2.25)
rings = .5 * np.sin(hr * 1.15 + .5 * np.sin(way * 6))
hood = clip(hood - 1.2 * np.sin(hr * .16 + 1.5 * np.sin(way * 3)) * ease(170, 200, hr) * (h.z < 40) - .35 * rings, h, 128, 252, 2)
opening = np.maximum(hx - np.interp(hr, [140, 200, 222, 236], [36.5, 37, 31, 12]), Z(484) - h.z)
opening = np.maximum(opening, hr - 236)
hood = smax(hood, -opening, 2.5)
face = np.minimum(face, hood)

HELM_F = [(56, 505.5, 518.5), (64, 500.5, 523.5), (72, 492, 532), (80, 482, 542), (90, 473, 551), (100, 467, 557), (112, 462, 562), (124, 459, 565), (136, 457.5, 566.5), (168, 456, 568)]
HELM_S = [(56, 507, 520), (64, 498, 525), (72, 487, 533), (80, 476, 543), (90, 466, 551), (100, 459, 556), (112, 453, 560), (124, 449, 563), (136, 446, 565), (168, 443.5, 568)]
rim = np.interp(h.z, [-44, 10, 50, 80], [164, 156, 149, 144.5]) + 3 * (1 - ease(0, 9, hx)) * (h.z > 40)
helm = hull(h, HELM_F, side(HELM_S), 2.05)
bowl = helm + 0
helm = helm - 1.7 * box(rim - hr, 2, 16, 1)                                                 # brow band
helm = helm - 1.5 * np.maximum(box(hx, -9, 9, 1), box(np.abs(h.z - Z(514)), -9, 9, 1)) * ease(60, 74, hr)      # four bands
for k in range(12):
    a = k * pi / 6 + .26
    dx, dz = np.sin(a), np.cos(a)
    r = ((abs(dx) / 55) ** 2.05 + (abs(dz) / 60) ** 2.05) ** (-1 / 2.05)
    z0 = Z(506) + dz * r
    helm = np.minimum(helm, ball(h, (dx * (r + 1), Y(np.interp(z0, [-44, 10, 50, 80], [164, 156, 149, 144.5]) - 9), z0), 2.6))
helm = smax(clip(helm, h, 54, None, 2), hr - rim, 1.2)
helm = smax(helm, -smax(bowl + 5, 128 - hr, 2), 1)
helm = smin(helm, chain(h, [((0, Y(66), Z(512)), 7), ((0, Y(54), Z(513)), 5), ((0, Y(49), Z(513)), 5.4), ((0, Y(38), Z(513)), 1.6)], 2), 3)
face = np.minimum(face, helm)
head_ob = h.mesh(smax(face, hr - 250, 2), 'Head', 1, 7000, (2.5, 7))


# ----------------------------------------------------------------------- fists
def grip(name, R, trigger):
    """A hand closed around a bar of radius R (see AdemSculpt.py)."""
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
    return f.mesh(fist, name, 1, 900, (3, 7))


# -------------------------------------------------------------------- his weapons
def crossbow():
    """In millimetres: z runs to the front, y up; the bolt lies on y = 0."""
    plate([(-330, -66), (-330, -14), (-250, -8), (-120, -6), (60, -5), (350, -5), (350, -40), (120, -46), (-60, -48), (-200, -62)], 17, WOOD, 7, 2,
          taper=lambda z, y: np.interp(z, [-330, -150, 350], [1.1, .9, .85]))
    plate([(300, -46), (356, -46), (356, 2), (300, 2)], 24, STEEL, 3)
    n = 12
    bend = [(a := (i / n * 2 - 1), a * 330, 338 - 95 * a * a) for i in range(n + 1)]
    for (a, x0, z0), (b, x1, z1) in zip(bend, bend[1:]):
        bar((x0, -20, z0), (x1, -20, z1), 17 - 8 * abs(a), STEEL, 17 - 8 * abs(b), 8)
    for s in (-1, 1):
        bar((s * 326, -20, 246), (0, 4, 62), 3.2, BRIGHT, None, 5)                  # string, drawn back to the nut
        plate([(300, -14), (322, -14), (322, 12), (300, 12)], 5, WOOD, 1, x=s * 26)
    bar((-20, 0, 58), (20, 0, 58), 13, BRIGHT, None, 10)
    ring = [(sin(t) * 42, -20, 386 - cos(t) * 32) for t in np.linspace(0, 2 * pi, 11)]
    for a, b in zip(ring, ring[1:]):
        bar(a, b, 5, STEEL, None, 6)
    bar((0, -48, 30), (0, -96, -70), 6, STEEL, 5, 6)                                # trigger
    bar((0, -2, 66), (0, -2, 380), 5.5, WOOD, None, 6)
    bar((0, -2, 380), (0, -2, 424), 10, BRIGHT, 1, 6)
    for s in (-1, 1):
        plate([(80, -1), (150, -1), (138, 14), (92, 14)], 1, BRIGHT, 0, x=s * 5)
    return machine('Rifle', np.array([0, -34., -20.]), .56)


def sword():
    """A straight broadsword; its blade runs along z from the hand."""
    bar((0, 0, -62), (0, 0, 72), 14, WOOD, 12, 10)
    bar((-9, 0, -80), (9, 0, -80), 27, BRIGHT, None, 14)
    plate([(70, -118), (86, -122), (86, 122), (70, 118)], 9, BRIGHT, 3)
    w = 30
    edge = [(86, w), (720, w * .72), (850, 0)]
    pts = [(0, 0, 0)] * 0
    for s in (1, -1):
        solid([(s * 6, 0, 86), (s * 4.5, 0, 760), (0, 0, 850), (0, w, 86), (0, w * .7, 760), (0, -w, 86), (0, -w * .7, 760)],
              [(0, 1, 4, 3), (0, 1, 6, 5), (1, 2, 4), (1, 2, 6)], STEEL)
    return machine('Rifle', np.array([0, 0, 0.]), .56)


def cape():
    """A cloth from shoulder to shoulder down to the boots; AO is baked by hand from its folds."""
    nu, nv = 34, 26
    pts, dark = [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            a = i / nu * 2 - 1
            r = np.interp(t, [0, .06, 1], [234, 252, 800])
            half = np.interp(t, [0, .15, .5, 1], [96, 112, 138, 168])
            wave = cos(a * 5 * pi + .5) * .6 + .4 * cos(a * 9 * pi + 2)
            z = np.interp(t, [0, .08, .25, .6, 1], [-76, -92, -106, -118, -144]) + 34 * abs(a) ** 2.6 * (1 - .35 * t) - 9 * wave * min(1, t * 3)
            pts.append((a * half, z, FLOOR - r - 6 * a * a))
            dark.append(.78 + .22 * -wave * min(1, t * 3))
    faces = [(k, k + 1, k + nu + 2, k + nu + 1) for j in range(nv) for i in range(nu) for k in [j * (nu + 1) + i]]
    tris = [t for a, b, c, d in faces for t in ((a, b, c), (a, c, d))]
    me = bpy.data.meshes.new('Cape')
    me.from_pydata([(x, -z, y) for x, z, y in pts], [], tris)
    ob = bpy.data.objects.new('Cape', me)
    bpy.context.scene.collection.objects.link(ob)
    me.shade_smooth()
    me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(dark, .3, 1).astype(np.float32))
    me.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.zeros(len(pts), np.float32))
    return ob


for old in list(bpy.data.objects):
    if old.name not in ('Body', 'Head'):
        bpy.data.objects.remove(old)
crossed = [grip('Fist', 11, True), grip('Hold', 11, False), crossbow()]
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'SerbParts.blend'), compress=False)
for ob in crossed:
    bpy.data.objects.remove(ob)
grip('Fist', 7.5, False)
grip('Hold', 7, False)
sword()
cape()
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'SerbChiefParts.blend'), compress=False)
print('done', clock())
