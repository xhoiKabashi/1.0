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
from Kalashnikov import kalashnikov

EVERYONE = ('Leader', 'Rifleman', 'Veteran', 'Scout', 'Recon')
wanted = [n for n in EVERYONE if n in sys.argv] or EVERYONE

COAT_F = [(170, 474, 550), (182, 462, 562), (194, 443, 581), (206, 425, 599), (218, 412, 612), (232, 405, 619), (250, 403, 621), (300, 406, 618), (340, 409, 615), (372, 409, 615),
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
    neck = rod(g, (0, Y(214), -4), (0, Y(150), 0), 35, 31)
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
            swell = np.maximum(swell, front * 8 * np.clip(q * 2.2, 0, 1) ** .6)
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
    bend, cuff = limb.s[ELBOW], limb.s[-2]
    around = np.arctan2(ahead, across)
    # A sleeve is wide above the elbow and sags on the forearm; folds gather in the crook and above the cuff.
    rad = rad + 1 * box(s, bend - 34, bend + 22, 14) - 1.5 * box(s, bend + 40, bend + 62, 14) + 2 * box(s, cuff - 44, cuff - 24, 8)
    arm = np.sqrt(across ** 2 + ahead ** 2) - rad
    arm = arm - 1.5 * folds(s, around, bend, cuff)
    arm = arm - 2.2 * box(s, cuff - 24, cuff + 9, 1.2)
    arm = arm - 1.5 * box(s, 46, 92, 1.5) * box(ahead, -20, 20, 1.5) * (across > 0)       # the badge
    arm = smax(smax(arm, s - cuff, 2), -22 - s, 12)
    arm = smax(arm, -smax(np.sqrt(across ** 2 + ahead ** 2) - rad + 5, cuff - 12 - s, 2), 1.5)
    return g.mesh(smin(f, arm, 13), 'Body', 1, 13000)


# -------------------------------------------------------------------------- head
# What sets one face apart from the next: the jaw, the nose (length, width, hump), brow, cheeks, lips and age
FACES = {'Leader': dict(jaw=1.04, nose=1.10, wide=1.08, hump=1.6, brow=1.5, hollow=1.2, lips=.9, age=.7, eye=.92),
         'Rifleman': dict(jaw=.95, nose=.88, wide=.92, hump=0., brow=.6, hollow=.5, lips=1.1, age=0., eye=1.06),
         'Veteran': dict(jaw=1.0, nose=1.16, wide=1.14, hump=2.2, brow=1.6, hollow=1.8, lips=.7, age=1.5, eye=.86),
         'Scout': dict(jaw=1.06, nose=.98, wide=1.02, hump=.6, brow=1.1, hollow=.9, lips=1.0, age=.3, eye=.98),
         'Recon': dict(jaw=.92, nose=1.04, wide=.94, hump=1.0, brow=1.0, hollow=1.9, lips=.95, age=.4, eye=.95)}
# How far the edge of the headgear falls towards the nape
SLANT = {'Leader': (.16, 0), 'Rifleman': (.16, 0), 'Veteran': (.16, 0), 'Scout': (.45, 21), 'Recon': (.30, 11)}
EYE = 18.2, 114., 48.6, 10.6            # x, row, z and radius of an eyeball


def relief(x, row, k):
    """How far the face comes forward at a place: the profile, rounded off to the sides, and the features on it."""
    ax = np.abs(x)
    at = lambda px, r, w, h, a: a * np.exp(-((ax - px) / w) ** 2 - ((row - r) / h) ** 2)
    line = lambda pts: np.interp(row, [p[0] for p in pts], [p[1] for p in pts])
    profile = line([(54, 6), (62, 34), (72, 51), (84, 60), (97, 64.5), (104, 66), (111, 62.5), (125, 62.5), (138, 64), (146, 66), (158, 65), (164, 62.5), (171, 65), (176, 62.5), (181, 54), (186, 38), (190, 12)])
    wide = line([(54, 26), (70, 37), (90, 41), (108, 40.5), (122, 41), (133, 39.5), (140, 37.5 * k['jaw']), (152, 34 * k['jaw']), (164, 29 * k['jaw']), (174, 22 * k['jaw']), (182, 14), (190, 7)])
    F = profile * np.maximum(1 - (np.minimum(ax / wide, 1)) ** 2.4, 0) ** (1 / 2.4) - 60 * np.maximum(ax / wide - 1, 0) - 6 * np.maximum(56 - row, 0)
    F = F + at(17, 103.5, 13, 4.6, 1.2 + 1.1 * k['brow']) + at(0, 103, 7, 6, .8 * k['brow'])
    F = F + at(18.5, 114, 11.5, 7.5, -8) + at(7.5, 113, 4.2, 7, -3.4)
    F = F + at(29, 127, 10, 7.5, 2.6 + .5 * k['hollow']) + at(29, 146, 9, 10, -1.9 * k['hollow']) + at(20, 122.5, 9, 3.2, -.8 - .7 * k['age'])
    ridge = np.interp(row, [103, 109, 114, 121, 129, 135, 139, 142.5, 145], [0, 2.2, 4.4, 8.2, 12.2, 14.6, 12.6, 5, 0]) * k['nose']
    ridge = ridge + k['hump'] * np.exp(-((row - 119) / 5.) ** 2)
    broad = np.interp(row, [104, 114, 124, 135, 142], [6.4, 5.6, 6.4, 8.2, 7.8]) * k['wide']
    F = F + ridge * np.exp(-(ax / broad) ** 2) + at(8.6 * k['wide'], 137.6, 3.7, 4.2, 5.8)
    crease = np.abs(ax - np.interp(row, [134, 142, 150, 160], [12.5, 16.5, 21, 23]))
    F = F - (.7 + 1.1 * k['age']) * np.exp(-(crease / 2.4) ** 2) * box(row, 137, 156, 5)
    F = F + at(0, 145.2, 1.9, 3, -1.) + at(4.6, 149, 6.2, 2.2, 2.2 * k['lips']) + at(0, 156.4, 9.5, 2.7, 3. * k['lips'])
    F = F - 1.7 * np.exp(-((row - 152.5 - .001 * ax ** 2) / 1.2) ** 2) * (1 - ease(11, 15.5, ax)) + at(15.5, 153, 2.6, 2.6, -1.3)
    F = F + at(0, 172, 10, 6, 2.) - k['age'] * .5 * np.exp(-((np.sin(row * .52)) / .35) ** 2) * box(row, 84, 98, 3) * (1 - ease(20, 30, ax))
    return F


def face_of(h, who):
    hr, hx, k = FLOOR - h.y, np.abs(h.x), FACES[who]
    F = relief(h.x, lower_face(hr), k)
    steep = np.sqrt(1 + np.gradient(F, h.h, axis=0) ** 2 + np.gradient(F, h.h, axis=2) ** 2)
    f = smax((h.z - F) / np.minimum(steep, 3.2), -6 - h.z, 4)
    f = smin(f, ball(h, (0, Y(104), -5), (41, 50, 52)), 7)
    f = smin(f, rod(h, (0, Y(216), -5), (0, Y(150), -5), 32.5, 30.5), 7)
    ex, er, ez, r = EYE
    for s in (1, -1):
        u = (h.x * s - ex) / 10.2
        gap = np.maximum(1 - u ** 2, 0)
        slit = np.maximum(hr - (er + .4 + 1.8 * gap * k['eye']), (er + .4 - .8 * u - 2.9 * gap ** .8 * k['eye']) - hr)      # below and above the open eye
        eyeball = ball(h, (s * ex, Y(er), ez), r)
        lids = smax(ball(h, (s * ex, Y(er), ez), r + 1.7), -slit, .7)
        f = np.minimum(smin(f, lids, 2.2), eyeball)
        if who == 'Scout':                      # his are under the cap
            continue
        # An ear stands off the head behind: its rim, the bowl inside it and the lobe
        out = h.x * s - 41.5 - .42 * np.clip(-3 - h.z, -8, 16)
        way = lambda r, w, d, row_, z_: (np.sqrt((out / w) ** 2 + ((hr - row_ - .25 * (h.z + 7)) / r) ** 2 + ((h.z - z_) / d) ** 2) - 1) * w
        ear = smax(way(14.5, 3.2, 9.5, 126, -8), -(np.sqrt(((out - 3.6) / 3) ** 2 + ((hr - 124) / 9) ** 2 + ((h.z + 7) / 6) ** 2) - 1) * 3, 1.2)
        f = smin(f, ear, 2)
    return f


def head(who):
    h = Grid((-78, -106, 772), (78, 92, 956), .8)
    hr, hx = FLOOR - h.y, np.abs(h.x)
    f = face_of(h, who)
    low = lower_face(hr)
    lips = ease(15, 11, hx) * box(low, 148.5, 159.5, 1.5)
    strand = np.sin(h.x * 1.1 + 1.6 * np.sin(hr * .16 + h.z * .1)) * .5 + .5 * np.sin(h.z * .9 + hr * .5 + h.x * .3)
    if who == 'Leader':                         # a full, trimmed beard
        line = np.interp(h.z, [-10, 4, 20, 40, 56, 66], [190, 122, 137, 142, 142, 143])
        f = f - (3.6 + .6 * strand) * ease(-5, 9, low - line) * (1 - ease(176, 192, low)) * ease(-12, 4, h.z) * (1 - lips)
    if who in ('Leader', 'Veteran'):
        for s in (1, -1):
            f = smin(f, chain(h, [((s * 1, Y(151.5), 66.5), 3.4), ((s * 9, Y(153), 65), 4.4), ((s * 17, Y(157.5), 58.5), 3.4), ((s * 21, Y(165), 52.5), 1.8)], 2) - .3 * strand, 2.5)
    hair = smax(clip(hull(h, [(84, 469.5, 554.5), (112, 469, 555), (140, 474, 550), (160, 480, 544)], side([(84, 476, 584), (112, 480, 584), (140, 492, 577), (160, 506, 565)]), 2.1),
                     h, 78, 148, 4), h.z - np.interp(hr, [90, 104, 118, 130, 150], [33, 28, 9, -10, -18]), 3) - .35 * strand
    oval = lambda a, b, c=0: ((hx / a) ** 2.1 + (np.abs(h.z - c) / b) ** 2.1) ** (1 / 2.1)
    tilt = hr + SLANT[who][0] * h.z - SLANT[who][1]
    if who in ('Leader', 'Veteran'):            # a beret, pulled down over his right ear
        band_ = smax((oval(46.5, 58, 2) - 1) * 46, np.abs(tilt - 95) - 8, 2)
        lean = np.radians(-15)
        px, py = (h.x + 16) * np.cos(lean) + (hr - 77) * np.sin(lean), (hr - 77) * np.cos(lean) - (h.x + 16) * np.sin(lean)
        q = np.sqrt((px / 58) ** 2 + ((h.z - 0) / 68) ** 2 + (py / 18) ** 2)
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
    return h.mesh(smax(f, hr - 212, 2), 'Head', 1, 12500, (2.2, 6))


# ------------------------------------------------------------------------- hands
def closed(name, R, trigger):
    """A hand around a bar of radius R, in the space of grip() in Soldier.py: bones first, then flesh.

    Its 'stuff' tells the painter where the nails (above .5) and the joints (below 0) are."""
    f = Grid((-46, -50, -46), (44, 74, 46), .7)
    o = R - 7
    hand, nails, joints = None, [], []
    wrist = lambda y: (3 + o * .2, y * .42 - 2, -47)
    for i, (y, size, r) in enumerate(((14, 1.0, 7.0), (.5, 1.06, 7.2), (-13, 1.0, 6.8), (-25.5, .84, 6.0))):
        z = y * .13 - (2.5 if i == 3 else 0)
        k0 = (16.5 + o, y, -8 + z)              # the knuckle, then the three joints
        if i == 0 and trigger:
            way = [k0, (17, y + 1, 13 + z), (12, y + 2, 31 + z), (4, y + 2, 41 + z)]
        else:
            way = [k0, (16 + o, y, 14 + o * .5 + z), (0, y - 1, (21 + o) * size + z), (-14 - o * .8, y - 1.5, 7 + z)]
        bone = [(k0, r * 1.05)]
        for a, b, wide in zip(way, way[1:], (.90, .86, .80)):
            a, b = np.array(a, float), np.array(b, float)
            bone += [(tuple(a + (b - a) * .45), r * wide), (tuple(b), r * (wide + (.09 if wide > .8 else .02)))]
        finger = chain(f, bone, 1.2)
        # The back of the hand: a tendon and the flesh beside it, from the wrist to the knuckle
        back = chain(f, [(wrist(y), 8.5), ((11 + o * .7, y * .8, -26), 8.2), (k0, r * 1.08)], 3)
        finger = smin(finger, back, 2.5)
        hand = finger if hand is None else smin(hand, finger, .8)
        joints += way[:3]
        tip, d = np.array(way[3]), np.subtract(way[3], way[2])
        d = d / np.linalg.norm(d)
        out = np.cross(d, (0, 1, 0))
        out = out if out @ (np.array(way[2]) - (0, way[2][1], 0) if not (i == 0 and trigger) else np.array((1., 0, .3))) > 0 else -out
        nails.append((tip - d * 1.0, out, d, r * .80))
    palm = smin(ball(f, (4, -6, -20 - o), (13, 22, 22)), ball(f, (-2 - o * .3, 9, -28 - o * .5), (11, 14, 17)), 7)
    hand = smin(hand, palm, 4)
    thumb = [((2, 8, -32 - o), 9.5), ((-9 - o * .6, 17, -20 - o * .5), 8.6), ((-14.5 - o, 20.5, -9), 6.9), ((-16 - o, 22, 1), 7.5), ((-14.5 - o, 22, 10), 6.6), ((-12 - o, 21.5, 17), 5.6)]
    hand = smin(hand, chain(f, thumb, 2), 2.5)
    joints.append(thumb[3][0])
    nails.append((np.array(thumb[-1][0]) - (.4, 0, 1.5), np.array((-1., .25, .15)), np.array((.18, 0, 1.)), 5.7))
    hand = smin(hand, chain(f, [((3, -4, -36), 17), ((1, -2, -50), 14.5), ((0, 0, -66), 16)], 4, (.82, 1.12, 1)), 6)
    hand = smax(hand, -rod(f, (0, -60, 0), (0, 60, 0), R), 1.5)
    ob = f.mesh(hand, name, 1, 5200, (2, 6))
    co = np.array([(v.co.x, v.co.z, -v.co.y) for v in ob.data.vertices])
    value = -np.max([np.clip(1.15 - np.linalg.norm(co - p, axis=1) / 10, 0, 1) for p in np.array(joints, float)], 0)
    for p, out, d, r in nails:
        out = out / np.linalg.norm(out)
        d = d - out * (d @ out)
        d = d / np.linalg.norm(d)
        q = co - p - out * r * .9
        far = np.sqrt(((q @ np.cross(out, d)) / 3.6) ** 2 + ((q @ out) / 3.2) ** 2 + ((q @ d - .5) / 4.8) ** 2)
        value = np.maximum(value, np.clip(1.5 - far, -1, 1))
    ob.data.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', value.astype(np.float32))
    return ob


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
    strap = np.maximum(np.abs(ax - 66) - 19, np.maximum(186 - row, row - 262))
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


if __name__ == '__main__':          # SniperSculpt.py borrows the shapes above
    fist, hold, gun, side_arm = closed('Fist', 9.5, True), closed('Hold', 12, False), kalashnikov(.56), holster()
    for hand in (fist, hold):
        for v in hand.data.vertices:
            v.co *= .90             # hands no wider than his cuffs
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
