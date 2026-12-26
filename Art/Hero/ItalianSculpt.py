"""The Italian bersagliere, stage 1: build his body, gear, rifle and officer.

blender -b -P Art/Hero/ItalianSculpt.py      (from the project root)

Reads   nothing; the measurements were taken from Art/Source/Italian-sheet.jpg
Writes  Library/Hero/ItalianParts.blend (the soldier) and ItalianChiefParts.blend (the officer)

He carries a Carcano rifle, the officer a sabre and the wide hat with the feathers.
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
COAT_F = [(170, 474, 550), (182, 462, 562), (194, 438, 586), (202, 418, 606), (212, 404, 618), (240, 404, 619), (300, 408, 616), (340, 410, 614), (380, 412, 612), (406, 412, 612),
          (430, 410, 614), (460, 405, 618), (500, 401, 622), (540, 397, 627), (564, 396, 628)]
COAT_S = [(170, 488, 562), (182, 486, 570), (194, 484, 577), (206, 478, 585), (219, 470, 591), (246, 458, 598), (272, 449, 601), (300, 444, 602), (340, 441, 600), (380, 440, 595), (406, 440, 589),
          (430, 439, 589), (460, 436, 592), (500, 433, 598), (540, 429, 605), (564, 428, 606)]
coat = hull(g, COAT_F, side(COAT_S), 2.35)
relief = 1.5 * np.sin(turn * 9 + 1.4 * np.sin(row * .03)) * (box(row, 345, 398, 14) + box(row, 438, 480, 14))
relief = relief + 1.1 * np.sin(turn * 5 + row * .04) * box(row, 250, 350, 20)
line = lambda pts: np.interp(row, [p[0] for p in pts], [p[1] for p in pts])
# Pockets with their pointed flaps
u = ax - 66
relief = relief + front * box(u, -31, 31, 1.5) * np.maximum(1.6 * box(row, 284, 356, 1.5), 3.2 * box(row, 280, 300 + 6 * np.maximum(0, 1 - np.abs(np.abs(u) - 15) / 12), 1.5))
u = ax - 81 - .04 * (row - 455)
relief = relief + front * box(u, -30, 30, 2) * np.maximum(2.6 * box(row, 456, 542, 2), 4.2 * box(row, 454, 474 + 7 * np.maximum(0, 1 - np.abs(np.abs(u) - 14) / 12), 1.5))
relief = relief + 1.6 * front * box(g.x, -14, 200, 1.5) * (row > 285) * box(g.x, -14, -4, 2)
for r in (296, 341, 384, 452):
    relief = relief + 2.8 * (1 - ease(4.5, 6, np.hypot(g.x, row - r))) * front
# The lapels lie open over a shirt and a tie.
vee = np.interp(row, [196, 285], [30, 0])
wing = np.interp(row, [206, 240, 246, 284], [58, 64, 56, 6])
relief = relief + front * (row < 286) * (3.4 * box(ax, vee, np.maximum(wing, vee), 1.2) - 3 * (1 - ease(vee - 1, vee + 1, ax)))
relief = relief + front * (row < 284) * 3.4 * box(ax, -9, np.interp(row, [204, 214, 222, 284], [11, 9, 5, 9]), 1.2)
# Belt and buckle, braces and slings
relief = np.maximum(relief, 4.5 * box(row, 404, 432, 1.2))
relief = relief + 2.4 * box(g.x, -13, 13, 1) * box(row, 401, 435, 1) * front - 1.6 * box(g.x, -7, 7, 1) * box(row, 408, 428, 1) * front
relief = relief + 2.8 * box(ax - line([(192, 78), (260, 74), (392, 75)]), -9.5, 9.5, 1.2) * (row < 404) * front
relief = relief + 2.4 * box(g.x - line([(240, -47), (392, 62)]), -7, 7, 1.2) * (row < 396) * (row > 246) * front
for s in (1, -1):
    relief = np.maximum(relief, 3.2 * box(g.x * s - line([(196, 66), (290, 0), (396, -56)]), -8, 8, 1.2) * (row < 404) * back)
relief = relief + 3 * box(g.z, -27, 1, 2) * (ax > 64) * (ax < 128) * (row < 230)
hem = 558 + 3 * ease(60, 0, ax) - 6 * back + 1.2 * np.sin(turn * 7)
coat = smax(coat - relief, row - hem, 1.6)
coat = smax(coat, -clip(coat + 6, g, 508, None, 5), 2)
coat = clip(coat, g, 190, None, 5)
COLLAR_F = [(160, 475, 549), (172, 467, 557), (186, 454, 570), (206, 440, 584), (228, 430, 594)]
COLLAR_S = [(160, 500, 562), (172, 492, 566), (186, 484, 571), (206, 470, 584), (228, 462, 594)]
collar = hull(g, COLLAR_F, side(COLLAR_S), 2.2)
inner = collar + 6
top = np.interp(g.z, [-40, 0, 46], [163, 170, 190])
low = np.interp(g.z, [-52, -10, 6], [196, 203, 210]) * (1 - front) + front * np.interp(ax, [18, 62], [236, 200])
collar = smax(smax(collar, top - row, 1.5), row - low, 1.5)
collar = smax(collar, -smax(inner, row - 204, 2), 1.5)
collar = smax(collar, -np.maximum(np.interp(row, [168, 206, 236], [38, 27, 20]) - ax, -g.z), 1.5)
neck = rod(g, (0, Y(214), -8), (0, Y(156), -4), 38, 34)
shirt = smax(clip(hull(g, [(180, 476, 548), (206, 462, 562)], side([(180, 490, 562), (206, 478, 580)]), 2.2), g, 186, 226, 2), -np.maximum(np.interp(row, [184, 206], [8, 0]) - ax, -g.z), 1.5)
body = np.minimum(np.minimum(coat, collar), np.minimum(neck, shirt))

SEAT_F = [(500, 412, 612), (560, 403, 621), (640, 402, 622)]
SEAT_S = [(500, 446, 584), (560, 450, 592), (640, 462, 586)]
seat = clip(hull(g, SEAT_F, side(SEAT_S), 2.3) + 26 * ease(575, 612, row) ** 1.4, g, 505, 616, 8)
LEG_F = [(560, 401, 510), (600, 395, 509), (640, 393, 504), (680, 397, 498), (700, 397, 496), (720, 394, 494), (740, 397, 489), (760, 391, 488), (772, 394, 487), (782, 402, 478)]
LEG_S = [(560, 453, 594), (600, 458, 588), (640, 465, 584), (680, 473, 583), (700, 476, 583), (720, 479, 586), (740, 485, 589), (760, 491, 594), (772, 495, 593), (782, 503, 588)]
WRAP_F = [(770, 404, 476), (800, 402, 475), (820, 404, 474), (840, 407, 468), (860, 409, 465), (880, 411, 463), (900, 412, 462), (930, 411, 462), (962, 408, 462)]
WRAP_S = [(770, 506, 589), (800, 511, 591), (820, 514, 589), (840, 517, 586), (860, 520, 583), (880, 521, 581), (900, 519, 581), (930, 509, 582), (962, 500, 584)]
legs = None
for s in (1, -1):
    flip = lambda t: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]
    leg = hull(g, flip(LEG_F), side(LEG_S), 2.15)
    leg = leg - 2.6 * np.sin(row * .16 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * box(row, 695, 772, 12)
    # The pocket on the thigh
    d = np.abs(g.z - np.interp(row, [580, 685], [0, -8]))
    leg = leg - (g.x * s > 80) * (box(d, -40, 37, 2) * np.maximum(3.4 * box(row, 586, 682, 2), 5 * box(row, 582, 604, 1.5)))
    leg = clip(leg, g, 580, 784, 3)
    wrap = hull(g, flip(WRAP_F), side(WRAP_S), 2.1)
    spiral = ((row - 780 + 5 * np.arctan2(g.x * s - 74, g.z + 26)) / 17.5) % 1
    wrap = wrap - 2.6 * (1 - spiral) * box(row, 782, 910, 1)
    wrap = clip(wrap, g, 772, 966, 2)
    shoe, welt = foot(g, s, 76, -26, 14, 1.0)
    legs = np.minimum(np.minimum(np.minimum(leg, smin(wrap, shoe, 4)), welt), 99 if legs is None else legs)
body = np.minimum(body, smin(seat, legs, 6))
print('legs', clock())

limb = Limb('Italian')
s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
round_ = np.sqrt(across ** 2 + ahead ** 2)
crease = np.sin(s * .10 + ahead * .055 + 1.7 * np.sin(across * .06)) + .6 * np.sin(s * .19 - ahead * .08)
cuff = limb.s[-2]
arm = round_ - rad - 1.2 * crease * box(s, 30, 200, 18) - 1.8 * box(s, cuff - 42, cuff + 9, 1.2)
arm = smax(smax(arm, s - cuff, 2), -30 - s, 6)
arm = smax(arm, -smax(round_ - rad + 5, cuff - 12 - s, 2), 1.5)
body = smin(body, arm, 7)
body_ob = g.mesh(body, 'Body', 1, 11000)

# -------------------------------------------------------------------------- head
h = Grid((-134, -100, 768), (76, 112, 976), .9)
hr, hx = FLOOR - h.y, np.abs(h.x)
w = Warp(h, (119, 164, 189), -6.)
face = skull(w, False)
face = smin(face, rod(h, (0, Y(214), -6), (0, Y(156), -4), 33, 33), 5)
face = smin(face, ball(h, (0, Y(126), -14), (42, 38, 38)), 4)
for s in (-1, 1):
    face = smin(face, chain(h, [((s * 2, Y(154), 66), 3), ((s * 10, Y(154), 64.5), 3.8), ((s * 19, Y(157), 58), 2.2)], 2), 1.5)
bare_ = face + 0
strap = np.abs(h.z - np.interp(hr, [126, 172, 190], [2, 26, 46])) - 3
face = np.where((strap < 0) & (hr > 122) & (hr < 190), face - 1.8, face)
HELM_F = [(37, 506, 518), (38.5, 496, 528), (42, 486, 538), (46, 479, 545), (52, 472, 552), (58, 467, 557), (70, 461, 563), (82, 457, 567), (94, 454, 570), (106, 451, 573), (118, 447, 577), (138, 443, 581)]
HELM_S = [(37, 504, 514), (38.5, 493, 527), (42, 483, 540), (46, 475, 548), (52, 468, 556), (58, 463, 563), (70, 456, 572), (82, 452, 576), (94, 446, 579), (106, 438, 581), (118, 437, 584), (138, 437, 589)]
rim = np.interp(h.z, [-60, -8, 22, 52, 86], [135, 130, 120, 108.5, 105.5])
helm = hull(h, HELM_F, side(HELM_S), 2.05)
bowl = helm + 0
helm = helm - 1.2 * box(rim - hr, -2, 2.2, .8)
helm = smax(clip(helm, h, 36, None, 2), hr - rim, 1.2)
helm = smax(helm, -smax(bowl + 3.4, 64 - hr, 4), 1)
helm = np.minimum(helm, ball(h, (0, Y(75), 66.5), (13, 13, 5)))                       # the cockade


def feathers(base, tips, bow, thick=1.):
    """Cock feathers from one place, each in a bend of its own."""
    f = None
    a = np.array([base[0], Y(base[1]), base[2]], float)
    for i, (x, r, z) in enumerate(tips):
        b = np.array([x, Y(r), z], float)
        m = (a + b) / 2 + np.array(bow) * (1 + .25 * sin(i * 2.4))
        path = [tuple(a * (1 - k) ** 2 + 2 * k * (1 - k) * m + b * k * k) for k in (0, .25, .5, .75, 1)]
        q = chain(h, list(zip(path, (thick * np.array([4, 7.5, 8, 6, 2])).tolist())), 1, (.62, 1, 1))
        f = q if f is None else np.minimum(f, q)
    return f


TIPS = [(-62, 22, -52), (-76, 30, -72), (-92, 36, -56), (-103, 52, -78), (-113, 70, -58), (-117, 90, -74), (-113, 110, -52), (-104, 130, -62), (-90, 150, -42), (-80, 128, -78), (-98, 84, -88)]
plume = feathers((-51, 88, 8), TIPS, (-22, 26, -6))
knob = ball(h, (-54, Y(88), 9), (6, 11, 11))
soldier = h.mesh(smax(np.minimum(np.minimum(face, helm), np.minimum(plume, knob)), hr - 214, 2), 'Head', 1, 9000, (2.5, 7))

# The officer's hat: a low round crown, a wide brim that dips over his right ear and more feathers
tilt = hr + .16 * (h.z - 5) + .13 * h.x
oval = lambda a, b: ((hx / a) ** 2.1 + (np.abs(h.z + 2) / b) ** 2.1) ** (1 / 2.1)
crown = smax((oval(np.interp(tilt, [38, 60, 100], [40, 47, 49]), np.interp(tilt, [38, 60, 100], [48, 57, 60])) - 1) * 48, np.abs(tilt - 71) - 32, 9)
crown = crown - 2 * box(tilt, 86, 99, 1)
brim = smax((oval(82, 90) - 1) * 82, np.abs(tilt - 102 + .0011 * (hx ** 2 + h.z ** 2) * .6) - 2.4, 1.5)
hair = smax(clip(hull(h, [(84, 467, 557), (112, 467, 557), (140, 471, 553), (160, 477, 547)], side([(84, 478, 576), (112, 482, 578), (140, 494, 574), (160, 508, 566)]), 2.2),
                 h, 84, 152, 4), h.z - np.interp(hr, [90, 118, 134, 152], [38, 30, -2, -20]), 3)
hair = hair - .4 * np.sin(h.z * .9 + hr * .5)
hat = np.minimum(np.minimum(smin(crown, brim, 3), hair), np.minimum(feathers((-50, 84, 14), [(x * 1.06 - 6, r + 10, z - 4) for x, r, z in TIPS] + [(-120, 60, -30), (-110, 150, -80)], (-20, 38, 0), 1.1),
                                                              ball(h, (-51, Y(86), 16), (6, 12, 12))))
officer = h.mesh(smax(np.minimum(bare_, hat), hr - 214, 2), 'Head', 1, 9400, (2.5, 7))
print('heads', clock())

# -------------------------------------------------------------------------- gear
e = Grid((-150, -112, 352), (160, 142, 612), 1.5)
skin = lambda x: -1 + 85 * (1 - min(1, abs(x) / 102) ** 2.35) ** (1 / 2.35)
gear = None
add = lambda f: f if gear is None else np.minimum(gear, f)
for s in (1, -1):
    for x, yaw, half in ((55, 13, 18), (91, 44, 17)):
        u, v, d = turned(e, (s * x, Y(420), skin(x) + 8), s * yaw)
        gear = add(slab([(u, half), (v, 27), (d, 13)], 3.5))
        gear = add(slab([(u, half + 1.6), (v - 16, 11.5), (d - .5, 14.5)], 2.5))
        gear = add(slab([(u, 3), (v + 2, 15), (d - 2, 14)], 1))
pouches = gear
# On the back: the water bottle in its cover, the bread bag, the trowel; the bayonet on his left
gear = add(ball(e, (53, Y(462), -98), (42, 48, 25)))
gear = add(rod(e, (51, Y(416), -94), (49, Y(396), -92), 9.5))
u, v, d = turned(e, (53, Y(462), -98), 180)
gear = add(smax(smax(ball(e, (53, Y(462), -98), (43.6, 49.6, 26.6)), np.minimum(np.abs(u + .2 * v) - 4, np.abs(v - 8) - 4), 1), -v - 44, 1))
u, v, d = turned(e, (112, Y(472), -48), 128)
f = slab([(u, 38), (v, 55), (d, 15 - .06 * v)], 10)
gear = add(f)
gear = add(smax(f - 2, -v - 6 + .004 * u * u, 1.5))
u, v, d = turned(e, (110, Y(486), -6), 90, 4)
gear = add(slab([(u, 11), (v, 26), (d, 6)], 3))
gear = add(chain(e, [((112, Y(506), -6), 8.5), ((127, Y(602), -12), 7), ((130, Y(622), -13), 5)], 2))
gear = add(chain(e, [((-78, Y(400), -76), 6), ((-80, Y(446), -80), 7)], 1))
u, v, d = turned(e, (-86, Y(496), -76), 180 - 24)
gear = add(slab([(u, np.interp(v, [-72, -40, 40], [4, 12, 15])), (v, 72), (d, 6)], 3))
gear = add(slab([(u, 18), (v - 34, 18), (d, 7.5)], 2))
full = e.mesh(gear, 'Gear', 1, 5200, (3, 8))
light = e.mesh(pouches, 'Gear', 1, 1800, (3, 8))


# ----------------------------------------------------------------------- his weapons
def carcano():
    """Carcano 1891, in millimetres: z runs to the muzzle, y up; the bore lies on y = 0."""
    plate([(-400, -100), (-400, 2), (-340, 2), (-190, -6), (-115, -10), (-60, -8), (-60, -38), (-110, -48), (-160, -62), (-260, -80)], 20, WOOD, 8, 2,
          taper=lambda z, y: np.interp(z, [-400, -200, -60], [1, .92, .82]))
    plate([(-406, -101), (-406, 3), (-400, 3), (-400, -101)], 20.5, STEEL, 1)
    plate([(-62, -38), (-62, -6), (200, -4), (200, -32), (60, -42)], 19, WOOD, 7, 2)
    plate([(200, -33), (200, -3), (640, -4), (640, -22), (420, -27)], 16, WOOD, 7, 2)
    bar((0, 8, 190), (0, 6, 420), 14, WOOD, 12, 12)
    plate([(-8, -40), (74, -40), (70, -92), (54, -98), (10, -88)], 11, STEEL, 3, 2)     # the magazine in front of the trigger
    bar((0, 0, -58), (0, 0, 140), 15, STEEL, None, 12)
    bar((0, 0, 130), (0, 0, 790), 9.5, STEEL, 8, 12)
    bar((0, 0, -112), (0, 0, -56), 11, BRIGHT, 12, 10)
    bar((-8, 0, -30), (-42, -14, -30), 5, BRIGHT, 4, 8)
    bar((-42, -14, -30), (-50, -18, -30), 9, BRIGHT, 8, 8)
    for z in (410, 625):
        plate([(z, -29), (z, 15), (z + 14, 15), (z + 14, -28)], 17.5, STEEL, 3)
    plate([(170, 12), (215, 12), (215, 24), (180, 28), (170, 26)], 7, STEEL, 1)
    plate([(758, 6), (780, 6), (774, 24), (764, 24)], 3, STEEL, 0)
    plate([(738, -22), (738, -10), (800, -10), (800, -22)], 6, STEEL, 1)               # the bayonet
    plate([(800, -26), (800, -6), (1000, -10), (1040, -16), (1000, -22)], 2.5, BRIGHT, 0)
    guard = [(-52, -44), (-50, -68), (-28, -78), (-4, -72), (8, -50)]
    for (z0, y0), (z1, y1) in zip(guard, guard[1:]):
        bar((0, y0, z0), (0, y1, z1), 3.4, STEEL, None, 6)
    bar((0, -42, -24), (0, -64, -32), 3, BRIGHT, None, 6)
    for z0, z1, y0, y1 in ((-260, 40, -86, -60), (40, 412, -60, -40)):
        plate([(z0, y0), (z0, y0 - 5), (z1, y1 - 5), (z1, y1)], 8, WOOD, 0)
    return machine('Rifle', np.array([0, -38., -92.]), .56)


def sabre():
    """An officer's sabre with its knuckle guard; z runs from the hand to the tip, the edge looks down."""
    bar((0, 0, -62), (0, 0, 62), 13, BLACK, 14, 10)
    bar((0, 0, -74), (0, 0, -60), 15, BRIGHT, 16, 10)
    plate([(62, -26), (62, 26), (69, 26), (69, -26)], 30, BRIGHT, 2)
    bow = [(66, -26), (52, -52), (10, -62), (-36, -52), (-68, -14)]
    for off in (0, 14):
        for (z0, y0), (z1, y1) in zip(bow, bow[1:]):
            bar((-off, y0 + off * .3, z0), (-off * .8, y1 + off * .3, z1), 4.5, BRIGHT, None, 6)
    n = 9
    curve = lambda t: 46 * t * t
    spine = [(68 + 800 * t, 13 + curve(t)) for t in np.linspace(0, 1, n)]
    edge = [(68 + 800 * t - 14 * t, -14 + curve(t) + 27 * max(0, t - .88) / .12) for t in np.linspace(0, 1, n)]
    pts = [p for (z0, y0), (z1, y1) in zip(spine, edge) for p in ((4, y0, z0), (-4, y0, z0), (3, y0 * .5 + y1 * .5, z0 * .5 + z1 * .5), (-3, y0 * .5 + y1 * .5, z0 * .5 + z1 * .5), (0, y1, z1))]
    polys = []
    for i in range(n - 1):
        a, b = i * 5, i * 5 + 5
        polys += [(a, a + 1, b + 1, b), (a, a + 2, b + 2, b), (a + 1, a + 3, b + 3, b + 1), (a + 2, a + 4, b + 4, b + 2), (a + 3, a + 4, b + 4, b + 3)]
    solid(pts, polys + [(0, 1, 3, 4, 2), tuple(5 * n - 5 + k for k in (0, 1, 3, 4, 2))], STEEL)
    return machine('Rifle', np.array([0, 0, 0.]), .56)


fist, hold = grip('Fist', 9, True), grip('Hold', 11, False)
keep('Italian', dict(Body=body_ob, Head=soldier, Gear=full, Fist=fist, Hold=hold, Rifle=carcano()))
fist, hold = grip('Fist', 8, False), grip('Hold', 8, False)
keep('ItalianChief', dict(Body=body_ob, Head=officer, Gear=light, Fist=fist, Hold=hold, Rifle=sabre(), Cape=cape('Italian')))
print('done', clock())
