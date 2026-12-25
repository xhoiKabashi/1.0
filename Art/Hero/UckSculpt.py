"""The five men of Skuadra e Lirisë, stage 1: build their bodies, vests, headgear and rifle.

blender -b -P Art/Hero/UckSculpt.py               (from the project root; or name the ones to make after --)

Reads   nothing; the shapes follow Art/Source/Uck-sheet.jpg
Writes  Library/Hero/Uck{Leader,Rifleman,Veteran,Scout,Recon}Parts.blend

They have the German's build and share one body. Each has his own face, headgear and vest. The
sheet shows no weapon; all carry an AK-47.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

EVERYONE = ('Leader', 'Rifleman', 'Veteran', 'Scout', 'Recon')
wanted = [n for n in EVERYONE if n in sys.argv] or EVERYONE

COAT_F = [(170, 470, 554), (182, 456, 568), (194, 432, 592), (202, 412, 612), (212, 402, 622), (240, 402, 622), (300, 406, 618), (340, 409, 615), (372, 409, 615),
          (396, 408, 616), (424, 407, 617), (450, 405, 619), (490, 401, 623), (540, 398, 626), (556, 397, 627)]
COAT_S = [(170, 482, 560), (182, 480, 572), (194, 476, 581), (206, 472, 588), (219, 464, 592), (246, 452, 598), (272, 444, 600), (300, 439, 600), (325, 436, 598),
          (352, 434, 593), (380, 433, 587), (396, 432, 583), (424, 430, 582), (450, 428, 583), (490, 426, 581), (540, 421, 577), (556, 420, 576)]
SEAT_F = [(500, 412, 612), (560, 404, 620), (640, 402, 622)]
SEAT_S = [(500, 440, 574), (560, 446, 585), (640, 458, 578)]
# Trousers cut wide, gathered above laced boots
LEG_F = [(560, 403, 509), (606, 401, 507), (640, 400, 505), (680, 400, 502), (714, 401, 499), (738, 401, 497), (770, 401, 494), (800, 399, 493), (825, 397, 494),
         (842, 398, 492), (854, 404, 486), (864, 410, 478)]
LEG_S = [(560, 449, 586), (606, 453, 580), (640, 457, 574), (680, 462, 575), (714, 466, 578), (738, 470, 582), (770, 474, 585), (800, 478, 589), (825, 481, 592),
         (842, 483, 590), (854, 489, 584), (864, 494, 580)]
BOOT_F = [(844, 411, 476), (870, 413, 475), (894, 414, 471), (918, 416, 470), (962, 418, 468)]
BOOT_S = [(844, 498, 582), (870, 500, 581), (894, 500, 579), (918, 497, 577), (962, 496, 577)]
flip = lambda t, s: [(r, a, b) if s < 0 else (r, 2 * CX - b, 2 * CX - a) for r, a, b in t]


# -------------------------------------------------------------------------- body
def body(fighter):
    """Jacket, trousers and boots; knee pads and the straps of a holster for a fighter in a vest."""
    g = Grid((-304, -118, -4), (304, 118, 836), 2.)
    row, ax = FLOOR - g.y, np.abs(g.x)
    front, back = ease(-6, 14, g.z), 1 - ease(-14, 6, g.z)
    turn = np.arctan2(g.x, g.z)
    coat = hull(g, COAT_F, side(COAT_S), 2.35)
    relief = 1.6 * np.sin(turn * 9 + 1.4 * np.sin(row * .03)) * (box(row, 340, 392, 14) + box(row, 424, 480, 14))
    relief = relief + 1.2 * np.sin(turn * 5 + row * .04) * box(row, 230, 350, 20)
    u = ax - 55                                 # breast pockets, and slanted ones on the skirts
    relief = relief + front * box(u, -24, 24, 1.5) * np.maximum(1.6 * box(row, 262, 330, 1.5), 3 * box(row, 261, 282 - np.abs(u) * .16, 1.5))
    u = ax - 68 - (row - 480) * .10
    relief = relief + front * box(u, -31, 31, 2) * np.maximum(2.6 * box(row, 440, 526, 2), 4.2 * box(row, 439, 462 - u * .16, 1.5))
    relief = relief + 1.8 * front * box(g.x, -7, 9, 1.5) * (row > 205)
    relief = np.maximum(relief, 4.5 * box(row, 395, 423, 1.2))
    relief = relief + 2.5 * box(g.x, -20, 20, 1) * box(row, 392, 425, 1) * front
    hem = 549 - 5 * ease(20, 110, ax) + 1.5 * np.sin(turn * 7)
    coat = smax(coat - relief, row - hem, 1.6)
    coat = smax(coat, -clip(coat + 6, g, 500, None, 5), 2)
    coat = clip(coat, g, 186, None, 5)
    COLLAR_F = [(158, 475, 549), (170, 467, 557), (184, 454, 570), (206, 440, 584), (228, 430, 594)]
    COLLAR_S = [(158, 494, 558), (170, 486, 562), (184, 477, 568), (206, 463, 582), (228, 456, 594)]
    collar = hull(g, COLLAR_F, side(COLLAR_S), 2.2)
    inner = collar + 6
    top = np.interp(g.z, [-40, 0, 46], [163, 169, 184])
    low = np.interp(g.z, [-52, -10, 6], [192, 200, 206]) * (1 - front) + front * np.interp(ax, [18, 62], [236, 196])
    collar = smax(smax(collar, top - row, 1.5), row - low, 1.5)
    collar = smax(collar, -smax(inner, row - 200, 2), 1.5)
    collar = smax(collar, -np.maximum(np.interp(row, [164, 206, 236], [36, 14, 3]) - ax, -g.z), 1.5)
    neck = rod(g, (0, Y(214), -4), (0, Y(150), 2), 38, 34)
    f = np.minimum(np.minimum(coat, collar), neck)

    seat = clip(hull(g, SEAT_F, side(SEAT_S), 2.3) + 26 * ease(570, 608, row) ** 1.4, g, 500, 612, 8)
    legs = None
    for s in (1, -1):
        leg = hull(g, flip(LEG_F, s), side(LEG_S), 2.15)
        swell = 2.8 * np.sin(row * .15 + g.x * s * .05 + 1.6 * np.sin(g.z * .05)) * (box(row, 700, 840, 12) if not fighter else box(row, 785, 845, 10))
        swell = swell + 1.5 * np.sin(row * .10 + turn * 3) * box(row, 590, 700, 14)
        out = ease(80, 92, g.x * s)             # cargo pocket on the outside of the thigh
        swell = swell + out * box(g.z, -33, 27, 2) * np.maximum(6 * box(row, 634, 706, 2.5), 8 * box(row, 631, 654, 1.5))
        if fighter:
            q = 1 - ((g.x * s - 63) / 41) ** 2 - ((row - 738) / 48) ** 2
            swell = np.maximum(swell, front * 11 * np.sqrt(np.clip(q, 0, 1)) ** .8)
            swell = np.maximum(swell, 3 * np.maximum(box(row, 710, 722, 1.5), box(row, 756, 768, 1.5)))
            if s < 0:
                swell = np.maximum(swell, 3.2 * np.maximum(box(row - .22 * g.x, 634, 650, 1.5), box(row - .22 * g.x, 682, 698, 1.5)))
        leg = clip(leg - swell, g, 575, 866, 5)
        shaft = hull(g, flip(BOOT_F, s), side(BOOT_S), 2.15)
        laces = front * box(g.x * s - 66, -13, 13, 2)
        shaft = shaft - 1.4 * np.sin(row * .55) * laces * box(row, 866, 925, 3) - 1.3 * np.sin(row * .21 + g.x * s * .06) * box(row, 890, 925, 8) * (1 - laces)
        shaft = clip(shaft, g, 846, 966, 2)
        shoe, welt = foot(g, s, 73, -16, 11, 1.04)
        legs = np.minimum(np.minimum(np.minimum(leg, smin(shaft, shoe, 6)), welt), 99 if legs is None else legs)
    f = np.minimum(f, smin(seat, legs, 6))

    limb = Limb('Uck')
    s, across, ahead, rad, *_ = limb.at(ax, g.y, g.z)
    arm = np.sqrt(across ** 2 + ahead ** 2) - rad
    crease = np.sin(s * .10 + ahead * .055 + 1.7 * np.sin(across * .06)) + .6 * np.sin(s * .19 - ahead * .08)
    arm = arm - 1.4 * crease * box(s, 30, 215, 18)
    cuff = limb.s[-2]
    arm = arm - 1.8 * box(s, cuff - 26, cuff + 9, 1.2)
    arm = arm - 1.8 * box(s, 46, 92, 1.5) * box(ahead, -20, 20, 1.5) * (across > 0)       # the badge
    arm = smax(smax(arm, s - cuff, 2), -30 - s, 6)
    arm = smax(arm, -smax(np.sqrt(across ** 2 + ahead ** 2) - rad + 5, cuff - 12 - s, 2), 1.5)
    return g.mesh(smin(f, arm, 7), 'Body', 1, 10000)


# -------------------------------------------------------------------------- head
def head(who):
    h = Grid((-78, -106, 772), (78, 92, 956), .85)
    hr, hx = FLOOR - h.y, np.abs(h.x)
    w = Warp(h, (114, 152, 179), 2.)
    f = skull(w, False)
    f = smin(f, rod(h, (0, Y(214), -2), (0, Y(150), 0), 33, 33), 5)
    f = smin(f, ball(h, (0, Y(120), -6), (42, 36, 40)), 4)
    lips = (hx < 14) & (np.abs(hr - 153) < 4.5)
    if who == 'Leader':                         # a full beard
        line = np.interp(h.z, [-6, 10, 36, 52, 66], [196, 118, 142, 143, 142])
        f = f - 4.2 * ease(-2, 5, hr - line) * (1 - ease(184, 196, hr)) * ease(-8, 8, h.z) * ~lips * (.9 + .25 * np.sin(h.x * .9 + hr * .35))
    if who in ('Leader', 'Veteran'):
        for s in (1, -1):
            f = smin(f, chain(h, [((0, Y(145), 71), 3.6), ((s * 10, Y(147), 68), 4.2), ((s * 19, Y(153), 58), 2.6)], 2), 2)
    hair = smax(clip(hull(h, [(84, 467, 557), (112, 467, 557), (140, 471, 553), (160, 477, 547)], side([(84, 470, 568), (112, 474, 570), (140, 486, 566), (160, 500, 558)]), 2.2),
                     h, 78, 148, 4), h.z - np.interp(hr, [90, 118, 132, 150], [44, 36, 4, -14]), 3) - .5 * np.sin(h.z * .9 + hr * .5)
    oval = lambda a, b, c=0: ((hx / a) ** 2.1 + (np.abs(h.z - c) / b) ** 2.1) ** (1 / 2.1)
    tilt = hr + .16 * h.z
    if who in ('Leader', 'Veteran'):            # a beret, pulled down over his right ear
        band_ = smax((oval(46.5, 58, 2) - 1) * 46, np.abs(tilt - 95) - 8, 2)
        lean = np.radians(20)
        px, py = (h.x + 11) * np.cos(lean) + (hr - 77) * np.sin(lean), (hr - 77) * np.cos(lean) - (h.x + 11) * np.sin(lean)
        q = np.sqrt((px / 64) ** 2 + ((h.z - 0) / 68) ** 2 + (py / 18) ** 2)
        crown = (q - 1) * 18 - .9 * np.sin(h.x * .16 + h.z * .1)
        dome = smax((oval(46, 57, 2) - 1) * 46, np.abs(tilt - 84) - 12, 6)
        hat = smin(smin(crown, dome, 8), band_, 1.5)
        hat = np.minimum(hat, smax(np.sqrt(((h.x - 19) / 9.5) ** 2 + ((hr - 77) / 11) ** 2) * 9 - 9, np.abs(h.z - 53) - 9, 1))
    elif who == 'Rifleman':                     # a field cap with a soft peak
        side_ = smax((oval(47.5, 58.5, 1) - 1) * 47, np.abs(tilt - 82) - 20, 4)
        side_ = side_ - 1.2 * box(tilt, 88, 104, 1) - .8 * np.sin(np.arctan2(h.x, h.z) * 11) * box(tilt, 66, 86, 5)
        q = np.sqrt((h.x / 45) ** 2 + ((h.z - 32) / 63) ** 2)
        peak = smax(smax((q - 1) * 45, np.abs(hr - 91.5 - .20 * (h.z - 55) - .006 * h.x ** 2) - 2.2, 1.5), 34 - h.z, 2)
        hat = smin(side_, peak, 1.5)
    elif who == 'Scout':                        # a knitted cap with its edge turned up
        ball_ = smax((np.sqrt((h.x / 49) ** 2 + ((h.z - 0) / 60) ** 2 + ((hr - 92) / 52) ** 2) - 1) * 49, tilt - 100, 3)
        hat = np.minimum(ball_ - .5 * np.sin(np.arctan2(h.x, h.z) * 44), smax((oval(50.5, 62, 0) - 1) * 50, np.abs(tilt - 91) - 11, 4) - .5 * np.sin(np.arctan2(h.x, h.z) * 44))
    else:                                       # a cloth tied behind his head
        hat = smax((np.sqrt((h.x / 47) ** 2 + ((h.z - 1) / 58.5) ** 2 + ((hr - 92) / 46) ** 2) - 1) * 47, tilt - 103, 1.5)
        hat = hat - 1.1 * np.sin(tilt * .22 + hx * .05) * ease(20, -30, h.z)
        hat = np.minimum(hat, ball(h, (0, Y(108), -62), (11, 9, 8)))
        for s in (1, -1):
            hat = np.minimum(hat, chain(h, [((0, Y(108), -62), 5), ((s * 11, Y(132), -74), 9), ((s * 19, Y(166), -78), 7), ((s * 22, Y(178), -78), 3)], 3, (1, 1, .42)))
    f = np.minimum(np.minimum(f, hair), hat)
    return h.mesh(smax(f, hr - 212, 2), 'Head', 1, 6500, (2.5, 7))


# -------------------------------------------------------------------------- gear
def many(shapes):
    out = None
    for s in shapes:
        out = s if out is None else np.minimum(out, s)
    return out


def kind(ob, k):
    """Which material of UckPaint.py a piece is made of."""
    ob.data.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.full(len(ob.data.vertices), k, np.float32))
    return ob


def skin(x, row):
    """Where the jacket's front lies."""
    return 11 + (np.interp(row, [r for r, *_ in COAT_S], [513 - a for _, a, _ in COAT_S])) * (1 - min(1, abs(x) / 106) ** 2.35) ** (1 / 2.35)




def pouch(e, x, row, yaw, u_, v_, d_, out=6., flap=.36):
    s = 1 if x >= 0 else -1
    u, v, d = turned(e, (x, Y(row), skin(x, row) + out), s * yaw)
    return many([slab([(u, u_), (v, v_), (d, d_)], 4), slab([(u, u_ + 1.4), (v - v_ * (1 - flap), v_ * flap + 1), (d - .5, d_ + 1.6)], 3),
                 slab([(u, 3.6), (v - v_ * .15, v_ * .55), (d - 1.5, d_ + 1.4)], 1)])


def vest(who):
    e = Grid((-128, -112, 566), (128, 128, 806), 1.6)
    row, ax = FLOOR - e.y, np.abs(e.x)
    front, back = ease(-4, 10, e.z), 1 - ease(-10, 4, e.z)
    base = hull(e, COAT_F, side(COAT_S), 2.35)
    shell = lambda off, area: smax(smax(base - off, area, 2), -(base + 3), 1)       # hollow, so that it costs no hidden faces inside
    strap = np.maximum(np.abs(ax - 56) - 17, np.maximum(186 - row, row - 262))
    if who in ('Leader', 'Veteran', 'Scout'):
        arms_ = np.interp(row, [240, 262, 292, 312], [74, 76, 90, 130])
        plate_ = np.maximum(ax - arms_, np.maximum((238 - 12 * back) - row, row - 388))
        r = 1.4 * np.maximum.reduce([box(row, a, a + 9, 1) for a in range(250, 384, 17)]) * back * (ax < 78)
        r = r + 1.6 * box(row, 300, 384, 2) * (ax > 84)
        r = r + front * (1.3 * box(row, 246, 252, 1) + (2.2 * box(e.x, -4, 4, 1) if who == 'Veteran' else 0))
        r = r + 1.8 * box(row, 198, 226, 1.5) * (ax > 36) * front
        parts = [shell(9 + r, plate_), shell(10.5, strap)]
        parts.append(pouch(e, -46, 272, 13, 25, 15, 4, 9, .3))                   # a flat pocket and the radio
        parts += [pouch(e, 38, 266, 10, 10, 24, 7, 11), pouch(e, 62, 266, 20, 10, 24, 7, 11)]
        if who == 'Veteran':
            parts.append(chain(e, [((64, Y(244), skin(62, 266) + 11), 5), ((68, Y(196), skin(62, 230) + 8), 3.2), ((69, Y(182), skin(62, 230) + 7), 2)], 2))
    elif who == 'Recon':                        # an open harness over the camouflage
        plate_ = np.maximum(np.maximum(np.where(e.z > 0, 26 - ax, -9), 312 - row), row - 388)
        h_ = np.maximum(np.abs(row - 268) - 10, ax - 60)
        parts = [shell(8, plate_), shell(9, np.maximum(np.abs(ax - 56) - 12, np.maximum(186 - row, row - 320))), shell(8, np.maximum(h_, e.z))]
        parts += [pouch(e, s * 54, 272, 16, 17, 14, 4, 8, .3) for s in (1, -1)]
    else:                                       # the rifleman's chest rig on narrow straps, crossed behind
        plate_ = np.maximum(np.maximum(312 - row, row - 384), -9 * front)
        plate_ = np.where(e.z > 0, plate_, np.abs(row - 372) - 9)
        parts = [shell(6, plate_), shell(6.5, np.where(e.z > 0, np.maximum(np.abs(ax - 58) - 8, np.maximum(186 - row, row - 320)),
                                                       np.maximum(np.abs(ax - np.abs(np.interp(row, [186, 372], [56, -46]))) - 8, np.maximum(186 - row, row - 372))))]
    places = ((0, 0), (43, 12), (82, 34)) if who == 'Rifleman' else ((40, 11), (78, 31))
    for x, yaw in places:
        for s in ((1, -1) if x else (1,)):
            parts.append(pouch(e, s * x, 348, yaw, 18.5, 40, 12, 9 if who != 'Rifleman' else 7))
    return kind(e.mesh(many(parts), 'Vest', 1, 7000, (3, 8)), 1 if who == 'Rifleman' else 0)


def belt(who):
    e = Grid((-160, -60, 416), (160, 124, 612), 1.6)
    hung = lambda x, row, z, yaw, u_, v_, d_: [slab([(u, u_), (v, v_), (d, d_)], 5) if k == 0 else slab([(u, u_ + 1.4), (v - v_ * .6, v_ * .42), (d - .5, d_ + 1.5)], 3)
                                              for u, v, d in [turned(e, (x, Y(row), z), yaw)] for k in (0, 1)]
    wide = 30 if who == 'Rifleman' else 25
    parts = hung(122, 436, -10, 90, wide, 34, 14) + hung(-122, 436, -10, -90, wide, 34, 14)
    if who == 'Recon':
        parts += hung(0, 432, -88, 180, 44, 30, 16) + hung(-62, 434, -76, 205, 16, 26, 13)
    if who in ('Scout', 'Veteran'):
        parts += hung(-58, 436, -80, 203, 26, 32, 16)
    if who == 'Veteran':                        # a long knife, its grip up
        parts += [slab([(e.x - 133, 5), (FLOOR - e.y - 512, 46), (e.z - 26, 10)], 3), slab([(e.x - 133, 6), (FLOOR - e.y - 464, 3), (e.z - 26, 15)], 2),
                  slab([(e.x - 133, 6), (FLOOR - e.y - 440, 22), (e.z - 26, 8)], 4)]
    return kind(e.mesh(many(parts), 'Gear', 1, 2600, (3, 8)), 1 if who == 'Rifleman' else 0)


def holster():
    e = Grid((-150, -40, 270), (-98, 40, 400), 1.4)
    row = FLOOR - e.y
    f = many([slab([(e.x + 121, 8), (row - 660 + .0 * e.z, 45), (e.z + 2, 17 - .08 * np.maximum(0, row - 660))], 4),
              slab([(e.x + 124, 9), (row - 606, 17), (e.z + 10 + .3 * (row - 606), 8)], 4)])
    return kind(e.mesh(f, 'Holster', 1, 700, (3, 8)), 0)


def kalashnikov():
    """AK-47, in millimetres: z runs to the muzzle, y up; the bore lies on y = 0. A lighter copy of Adem's."""
    plate([(-45, -40), (222, -40), (222, 8), (-45, 8)], 16, STEEL, 1.5)
    plate([(-38, 6), (178, 6), (178, 24), (168, 30), (-22, 30), (-38, 20)], 15, STEEL, 5, 2)
    plate([(-335, -96), (-335, 6), (-300, 7), (-180, 1), (-110, 0), (-45, 4), (-45, -38), (-80, -40), (-180, -58)], 17, WOOD, 7, 2,
          taper=lambda z, y: np.interp(z, [-335, -200, -100, -50], [1.12, 1.05, .85, .8]))
    plate([(-341, -97), (-341, 7), (-335, 7), (-335, -97)], 18.5, STEEL, 1)
    plate([(178, -8), (226, -8), (226, 26), (214, 38), (186, 38), (178, 28)], 15, STEEL, 1.5)
    plate([(192, 38), (204, 38), (204, 49), (192, 49)], 9, STEEL, .8)
    plate([(222, -40), (222, 5), (240, 9), (345, 7), (356, 2), (356, -26), (345, -33), (290, -40)], 21, WOOD, 8, 2)
    bar((0, 24, 226), (0, 24, 352), 17, WOOD, 15, 12)
    plate([(352, -30), (364, -28), (364, 36), (352, 40)], 17, STEEL, 2)
    bar((0, 24, 360), (0, 24, 418), 9.5, STEEL, None, 10)
    plate([(412, -14), (452, -14), (446, 12), (430, 36), (408, 36), (408, 12)], 11, STEEL, 2)
    bar((0, 0, 222), (0, 0, 585), 8.2, STEEL, 7.6, 10)
    bar((0, -17, 350), (0, -17, 570), 3, BRIGHT, None, 6)
    plate([(520, -21), (556, -21), (552, 18), (543, 54), (533, 54), (524, 18)], 6, STEEL, 1.5)
    bar((0, 0, 574), (0, 0, 606), 11.5, STEEL, 11, 10)
    arc = lambda t: np.array([84 + 14 * t + 74 * t * t, -36 - 208 * t + 14 * t * t])
    rails = [(arc(t) - (d := np.array([1, .06 + .62 * t]) / np.hypot(1, .06 + .62 * t)) * 32, arc(t) + d * 32) for t in np.linspace(0, 1, 7)]
    plate([tuple(a) for a, _ in rails] + [tuple(b) for _, b in rails[::-1]], 12.5, STEEL, 2.5)
    for w in (-.3, .15):
        mid, edge = ([(a + b) / 2 + (b - a) * k for a, b in rails[1:-1]] for k in (w, w + .15))
        plate([tuple(p) for p in mid] + [tuple(p) for p in edge[::-1]], 14, STEEL, 1)
    plate([(-26, -38), (12, -38), (8, -62), (-6, -132), (-14, -138), (-44, -130), (-46, -122), (-28, -64)], 14.5, WOOD, 5, 2)
    for a, b in (((18, -40), (18, -66)), ((18, -66), (30, -74)), ((30, -74), (62, -72)), ((62, -72), (70, -40)), ((38, -38), (46, -62))):
        bar((0, a[1], a[0]), (0, b[1], b[0]), 3, STEEL, None, 6)
    plate([(-22, -4), (-6, 2), (112, 0), (118, -7), (112, -11), (0, -14), (-18, -14)], 1.6, STEEL, .6, x=-17.5)
    bar((-14, 14, 142), (-39, 16, 142), 5, STEEL, 4.2, 8)
    return machine('Rifle', np.array([0, -82., -14.]), .56)


fist, hold, gun, side_arm = grip('Fist', 9, True), grip('Hold', 11, False), kalashnikov(), holster()
bodies = {}
for who in wanted:
    fighter = who != 'Rifleman'
    if fighter not in bodies:
        bodies[fighter] = body(fighter)
    pieces = dict(Body=bodies[fighter], Head=head(who), Vest=vest(who), Gear=belt(who), Fist=fist, Hold=hold, Rifle=gun)
    if fighter:
        pieces['Holster'] = side_arm
    keep('Uck' + who, pieces)
    print(who, clock())
