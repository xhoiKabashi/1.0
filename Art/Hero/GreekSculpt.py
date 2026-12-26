"""The Greek hoplite, stage 1: build his body, armour, weapons and commander.

blender -b -P Art/Hero/GreekSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Greek-sheet.jpg
Writes  Library/Hero/GreekParts.blend (the hoplite) and GreekChiefParts.blend (his commander)

He has a sword, a spear and a round shield; ArmsMan.cs shows those that he fights with.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

# -------------------------------------------------------------------------- body
g = Grid((-300, -120, -4), (300, 120, 776), 2.)
row, ax = FLOOR - g.y, np.abs(g.x)
front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
turn = np.arctan2(g.x, g.z)
LINEN_F = [(234, 470, 554), (242, 448, 576), (250, 420, 604), (260, 410, 614), (300, 410, 614), (340, 415, 609), (380, 417, 605), (440, 418, 605), (470, 414, 608), (492, 410, 612)]
LINEN_S = [(234, 482, 562), (242, 474, 574), (250, 464, 584), (260, 456, 591), (280, 448, 597), (300, 443, 599), (340, 440, 597), (380, 439, 590), (420, 441, 581), (460, 440, 577),
           (492, 438, 582)]
linen = hull(g, LINEN_F, side(LINEN_S), 2.35)
# Muscles under the linen, the borders and the flaps over the shoulders
relief = 2.2 * front * (box(ax, 6, 78, 10) * box(row, 300, 362, 10) + box(ax, 3, 34, 4) * (box(row, 402, 424, 4) + box(row, 428, 446, 4)))
relief = relief + 2 * (box(row, 373, 401, 1) + box(row, 450, 482, 1)) + 1.6 * (box(row, 480, 492, 1) + box(row, 374, 378, .8) + box(row, 396, 400, .8))
inner = np.where(g.z > 0, np.interp(row, [250, 300, 332], [50, 40, 36]), np.interp(row, [240, 327], [50, 34]))
outer = np.where(g.z > 0, np.interp(row, [250, 334], [100, 84]), np.interp(row, [250, 327], [101, 82]))
low = np.where(g.z > 0, np.interp(ax, [36, 60, 84], [306, 312, 336]), 328)
flap = box(ax, inner, outer, 1.2) * (row < low)
relief = np.maximum(relief, 6.5 * flap + 1.8 * flap * np.maximum(np.maximum(1 - ease(4, 5.5, ax - inner), 1 - ease(4, 5.5, outer - ax)), 1 - ease(4, 5.5, low - row)))
relief = np.maximum(relief, 6 * front * np.maximum(1 - ease(8, 10, np.hypot(ax - 49, row - 324)), box(ax, 45, 53, 1) * box(row, 324, 360, 2)))
baldric = np.where(g.z > 0, np.interp(row, [240, 490], [-55, 96]), np.interp(row, [240, 490], [-60, 108]))
relief = np.maximum(relief, 9 * box(g.x - baldric, -9.5, 9.5, 1.2) * (row < 492))
relief = np.maximum(relief, 4.5 * box(g.z, -10, 4, 1.2) * (box(row, 382, 392, 1) + box(row, 422, 432, 1) + box(row, 460, 470, 1)) * (g.x > 60))       # it closes on his left
linen = clip(linen - relief, g, 238, 493, 2.5)
linen = smax(linen, -clip(linen + 6, g, 476, None, 4), 2)
throat = np.sqrt((g.x / 48) ** 2 + ((g.z - 6) / 50) ** 2) - 1
linen = smax(linen, -smax(throat * 48, row - 274 + 22 * back, 2), 3)
shirt = clip(hull(g, [(244, 464, 560), (290, 440, 584)], side([(244, 480, 566), (290, 452, 588)]), 2.2), g, 252 - 10 * back + .012 * ax ** 2 * -1, 300, 3)
body = np.minimum(np.minimum(linen, shirt), rod(g, (0, Y(250), -6), (0, Y(196), 0), 40, 36))
print('linen', clock())

STRAP_F = [(486, 412, 612), (520, 408, 616), (560, 402, 622), (600, 396, 628), (630, 392, 632)]
STRAP_S = [(486, 438, 580), (520, 436, 588), (560, 432, 596), (600, 428, 600), (630, 426, 602)]
UNDER_F = [(486, 418, 606), (560, 406, 618), (620, 399, 625), (675, 394, 630)]
UNDER_S = [(486, 444, 574), (560, 440, 589), (620, 436, 596), (675, 432, 606)]
strips = hull(g, STRAP_F, side(STRAP_S), 2.3)
around = np.arctan2(g.x / 114, (g.z - 6) / 84)
lane = (around / (2 * pi / 20) + .5) % 1 - .5
strips = strips - 1.8 * (1 - (lane / .42) ** 2) - 1.8 * box(row, 598, 626, 1) * box(lane, -.36, .36, .04)
strips = smax(strips, -(strips + 5), 1)
strips = smax(strips, (np.abs(lane) - .415) * 34, 1.2)
strips = smax(clip(strips, g, 484, None, 2), row - 628 - 4 * np.cos(around), 1.5)
collar_ = clip(hull(g, STRAP_F, side(STRAP_S), 2.3), g, 484, 502, 2)
under = pleated(g, UNDER_F, UNDER_S, 664 + 6 * np.cos(turn * 6), 2.4, 486)
seat = clip(hull(g, [(500, 422, 602), (640, 418, 606)], side([(500, 450, 574), (640, 458, 576)]), 2.3), g, 498, 640, 14)
body = np.minimum(np.minimum(body, np.minimum(strips, collar_)), np.minimum(under, seat))
print('skirts', clock())

LEG_F = [(580, 410, 500), (640, 412, 496), (680, 413, 491), (700, 415, 487), (720, 415, 483), (740, 411, 477), (760, 409, 470), (780, 405, 470), (800, 402, 470), (820, 401, 468), (840, 404, 462),
         (860, 407, 456), (880, 409, 451), (900, 409, 450), (920, 408, 450), (962, 406, 446)]
LEG_S = [(580, 458, 576), (640, 466, 564), (680, 472, 559), (700, 479, 556), (720, 481, 555), (740, 483, 558), (760, 486, 564), (780, 495, 570), (800, 501, 573), (820, 504, 573), (840, 507, 572),
         (860, 511, 567), (880, 512, 564), (900, 512, 564), (920, 508, 565), (962, 500, 566)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    leg = clip(hull(g, flip(LEG_F), side(LEG_S), 2.1), g, 610, 966, 3)
    # The greave: bronze from the knee to the ankle, open along the calf
    mid = np.interp(row, [700, 780, 860, 920], [63, 74, 81, 82])
    u, d = g.x * s - mid, g.z + np.interp(row, [700, 780, 900], [-6, 10, 14])
    edge = np.interp(d, [-30, -12, 14, 30], [786, 772, 726, 712])
    shell = box(row, edge, 926 - 6 * ease(0, 30, -d), 1.5) * np.maximum(ease(-3, 0, np.abs(u) - 15), d > 0)
    raised = 2.6 * shell + 1.8 * shell * np.maximum(1 - ease(4, 5.5, row - edge), 1 - ease(4, 5.5, 925 - row))
    raised = raised + shell * (d > 0) * (4 * (1 - ease(12, 20, np.hypot(u, (row - 746) * .8))) + 1.8 * (1 - ease(2, 9, np.abs(u))) * (row > 770))
    raised = np.maximum(raised, 2.5 * (d < 0) * (np.abs(u) < 17) * (box(row, 794, 803, 1) + box(row, 815, 824, 1) + box(row, 902, 911, 1)))
    leg = leg - raised
    shoe, sole = sandal(g, s, 84, -12, 15, .97)
    legs = np.minimum(np.minimum(smin(leg, shoe, 5), sole), 99 if legs is None else legs)
body = np.minimum(body, legs)
print('legs', clock())

limb = Limb('Greek')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
round_ = np.sqrt(across ** 2 + ahead ** 2)
way = np.arctan2(across, ahead)
bend, END = limb.s[ELBOW], limb.s[-2]
arm = round_ - bare(s, bend, END, 32, 18)
arm = smax(smax(arm, s - limb.s[-1] - 4, 3), 60 - s, 4)
sleeve = round_ - np.interp(s, [-20, 0, 60, 98], [41, 42, 39, 42]) - 1.8 * np.sin(way * 5 + s * .03) * ease(40, 90, s)
sleeve = smax(smax(sleeve, s - 96, 1.5), -30 - s, 6)
sleeve = smax(sleeve, -smax(round_ - 36, 82 - s, 2), 1.5)
# Leather strips over the shoulder, each with a square of brass at its end
lane = ((way - pi / 2) / .52 + .5) % 1 - .5
strip = round_ - np.interp(s, [-22, 0, 20, 84], [40, 45, 47, 46.5]) - 1.6 * box(s, 56, 76, 1)
strip = smax(smax(strip, (np.abs(lane) - .40) * 24, 1.2), np.maximum(s - 80, -18 - s), 1.5)
strip = smax(smax(strip, -(round_ - 41), 1), 4 - across, 2)
body = np.minimum(np.minimum(smin(body, sleeve, 5), arm), strip)
body_ob = g.mesh(body, 'Body', 1, 13000)

# -------------------------------------------------------------------------- head
h = Grid((-60, -100, 726), (60, 122, 964), .9)
hr, hx = FLOOR - h.y, np.abs(h.x)
w = Warp(h, (172, 208, 240), -3.)
face = skull(w, True)
face = smin(face, rod(h, (0, Y(250), -6), (0, Y(196), 0), 38, 35), 5)
HELM_F = [(103, 498, 527), (106, 489, 536), (112, 480, 545), (118, 474, 551), (130, 467, 557), (142, 464, 560), (154, 462, 562), (214, 462, 562), (242, 470, 554)]
HELM_S = [(103, 492, 522), (106, 482, 533), (112, 471, 544), (118, 464, 551), (130, 456, 559), (142, 453, 562), (154, 450, 563), (170, 449, 563), (200, 451, 563), (216, 456, 570), (242, 464, 576)]
helm = hull(h, HELM_F, side(HELM_S), 2.1)
bowl = helm + 0
brow = 150 - 20 * np.maximum(0, 1 - hx / 46) ** 1.2                              # the arch over the brow
helm = helm - 2.6 * (1 - ease(2, 4, np.abs(hr - brow))) * (h.z > 0) - 2 * (1 - ease(2, 3.5, np.abs(hr - 158))) * (h.z <= 0)
rim = np.interp(h.z, [-46, -14, -8, 6, 14, 34, 50, 62], [217, 213, 206, 206, 212, 232, 243, 243])
eyes = np.interp(hr, [161, 166, 176, 186, 190], [28, 35, 36, 26, 14])
mouth = np.interp(hr, [186, 194, 214, 246], [14, 16, 15, 21])
hole = np.where(hr < 188, eyes, mouth)
hole = np.maximum(hx - hole, 161 - hr)
hole = np.maximum(hole, np.where(hr < 197, 5.5 - 2.5 * ease(176, 160, hr) - hx, -9))
hole = np.maximum(hole, 26 - h.z)
helm = helm - 1.5 * (1 - ease(2, 4.5, np.abs(hole))) * (h.z > 30)
helm = smax(clip(helm, h, 102, None, 2), hr - rim, 1.2)
helm = smax(helm, -hole, 1)
ear = np.sqrt(((h.z - 1) / 10) ** 2 + ((hr - 183) / 15) ** 2) - 1
helm = helm - 1.6 * (1 - ease(.12, .3, np.abs(ear - .15))) * (hx > 38)
helm = smax(helm, -(ear * 10), 1)
helm = smax(helm, -smax(bowl + 4, 126 - hr, 4), 1)
face = np.minimum(face, helm)
# The crest runs from the brow over the bowl and falls down his back.
dz, dy = h.z - 15, h.y - Y(151)
far, way = np.hypot(dz, dy), np.arctan2(dz, dy)                                 # way > 0: towards the front
mid = (way + .455) / 1.21                                                       # from -1 at the nape to 1 at the brow
arc = smax(smax(np.abs(far - 61) - 9.5, hx - 8.5, 1.5), (np.abs(mid) - 1) * 70, 1.5)
arc = arc - 1.2 * np.abs(np.sin(way * 22)) * box(far, 56, 66, 1)
strand = 1.5 * np.sin(way * 60 + 2 * np.sin(far * .1)) + 1.1 * np.sin(way * 33 + 1)
hair = smax(smax(np.abs(far - 92) - np.interp(way, [-1.6, -1, .8], [18, 24, 24]) - strand, hx - np.interp(far, [68, 82, 108, 118], [8, 11, 17, 13]) - .6 * strand, 3), (np.abs(mid) - 1) * 90, 3)
tail = chain(h, [((0, Y(146), -78), 15), ((0, Y(186), -78), 13), ((0, Y(222), -73), 9), ((0, Y(250), -64), 3)], 3, (.8, 1, 1)) - .7 * np.sin(h.x * 1.1 + h.z * .7)
crest = np.minimum(arc, smin(hair, tail, 5))
head_ob = h.mesh(smax(np.minimum(face, crest), np.where(h.z < -36, -50, hr - 256), 2), 'Head', 1, 9600, (2.5, 7))
print('head', clock())

# -------------------------------------------------------------------------- gear
e = Grid((56, -92, 268), (170, 124, 600), 1.5)


def sheath(a, b, wide, thin):
    a, b = np.array([a[0], Y(a[1]), a[2]], float), np.array([b[0], Y(b[1]), b[2]], float)
    long = np.linalg.norm(b - a)
    d = (b - a) / long
    n = np.cross(d, (1., 0, 0))
    n /= np.linalg.norm(n)
    m = np.cross(d, n)
    r = [e.x - a[0], e.y - a[1], e.z - a[2]]
    t, q, p = (sum(r[i] * k[i] for i in range(3)) for k in (d, n, m))
    taper = np.interp(t, [0, long * .8, long * .94, long], [1, .84, .6, .35])
    mount = 1.8 * (box(t, 0, 10, 1) + box(t, 24, 44, 1) + box(t, long * .80, long, 1))
    f = ((np.abs(p / (thin * taper + mount)) ** 3 + np.abs(q / (wide * taper + mount)) ** 3) ** (1 / 3) - 1) * thin * .8
    return smax(f, np.abs(t - long / 2) - long / 2, 1.5), a, d


f, at, d = sheath((101, 482, 34), (150, 706, -72), 15, 8)
gear_ob = e.mesh(f, 'Gear', 1, 1300, (3, 8))
p = lambda k: tuple(at - d * k)
n = np.cross(d, (1., 0, 0))
n /= np.linalg.norm(n)
q = lambda k, o: tuple(at - d * k + n * o)
hilt = np.minimum(np.minimum(chain(e, [(p(4), 6), (p(56), 8)], 1), ball(e, p(68), (12, 12, 12))), chain(e, [(q(5, -24), 5), (q(3, 0), 7), (q(5, 24), 5)], 1))
hilt_ob = e.mesh(hilt, 'Hilt', 1, 460, (3, 8))


# ----------------------------------------------------------------------- his weapons
MM = .54


def xiphos():
    bar((0, 0, -56), (0, 0, 54), 13, WOOD, 14, 10)
    bar((0, 0, -84), (0, 0, -56), 17, BRIGHT, 22, 12)
    bar((0, 0, -96), (0, 0, -84), 8, BRIGHT, 17, 10)
    plate([(54, -58), (54, 58), (64, 60), (76, 34), (92, 26), (92, -26), (76, -34), (64, -60)], 14, BRIGHT, 3, 2)
    out = [(84, 21), (180, 18), (330, 26), (440, 29), (520, 22), (620, 0)]
    pts, polys = [], []
    for z, y in out:
        pts += [(0, max(y, .1), z), (5, 0, z), (0, -max(y, .1), z), (-5, 0, z)]
    for i in range(len(out) - 1):
        a = i * 4
        polys += [(a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k) for k in range(4)]
    solid(pts, polys + [(0, 1, 2, 3)], STEEL)
    return machine('Rifle', np.array([0, 0, 0.]), MM)


def dory():
    bar((0, 0, -820), (0, 0, 1080), 14, WOOD, 12, 8)
    bar((0, 0, -960), (0, 0, -820), 4, BRIGHT, 17, 8)
    bar((0, 0, -70), (0, 0, 70), 17, BLACK, None, 8)
    bar((0, 0, 1050), (0, 0, 1150), 17, BRIGHT, 9, 8)
    solid([(6, 0, 1140), (-6, 0, 1140), (0, 32, 1215), (0, -32, 1215), (7, 0, 1220), (-7, 0, 1220), (0, 0, 1400)],
          [(0, 2, 4), (0, 4, 3), (1, 5, 2), (1, 3, 5), (2, 6, 4), (4, 6, 3), (2, 5, 6), (5, 3, 6), (0, 1, 2), (0, 3, 1)], STEEL)
    return machine('Spear', np.array([0, 0, 0.]), MM)


def aspis():
    """The round shield of bronze, 84 cm wide; z points away from the arm."""
    n = 32
    rings = [(.5, 62), (90, 58), (190, 46), (280, 24), (345, -14), (356, -18), (418, -20), (420, -30), (350, -30), (280, 6), (150, 34), (.5, 44)]
    kind = [STEEL, STEEL, STEEL, STEEL, BRIGHT, BRIGHT, BRIGHT, WOOD, WOOD, WOOD, WOOD]
    ring = lambda r, z: [(r * cos(2 * pi * i / n), r * sin(2 * pi * i / n), z) for i in range(n)]
    for k, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
        solid(ring(r0, z0) + ring(r1, z1), [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], kind[k])
    facing(0, (STEEL, BRIGHT))
    return machine('Shield', np.array([0, 0, -34.]), MM)


fist, hold = grip('Fist', 8, False), grip('Hold', 8, False)
keep('Greek', dict(Body=body_ob, Head=head_ob, Gear=gear_ob, Hilt=hilt_ob, Fist=fist, Hold=hold, Rifle=xiphos(), Spear=dory(), Shield=aspis()))
keep('GreekChief', dict(Body=body_ob, Head=head_ob, Gear=gear_ob, Fist=fist, Hold=hold, Rifle=xiphos(), Cape=cape('Greek')))
print('done', clock())
