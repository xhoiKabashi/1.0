"""The AK-47 of Adem and of the UÇK soldiers: the mesh and its colours."""
import numpy as np
from Sheet import *


def kalashnikov(mm):
    """Laid out in millimetres; mm is the size of one in the units of the sheet."""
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
    return machine('Rifle', HOLD, mm)


def rifle_colours(P, AO, stuff, blot):
    """Blued steel worn at the corners, and oiled laminate."""
    tone = lambda *c: np.tile(np.array(c, np.float32), (len(P), 1))
    wear = ease(.4, .8, noise(P, .7)) * ease(.93, 1, AO) * .3
    grain = noise(P * np.array([1, .06, 1.]), .55) * .6 + .4 * np.sin((P[:, 2] + 2.2 * noise(P, .05) * 6) * 1.9 + P[:, 0] * .3) * .5 + .2
    wood = tone(.46, .215, .095) * (.62 + .62 * grain)[:, None]
    k = (wear * .45)[:, None]
    steel = tone(.135, .14, .155) * (.85 + .3 * blot)[:, None] * (1 - k) + tone(.42, .42, .43) * k
    return np.select([(stuff == n)[:, None] for n in (1, 2, 3)], [wood, tone(.03, .03, .03), tone(.55, .55, .55)], steel)
