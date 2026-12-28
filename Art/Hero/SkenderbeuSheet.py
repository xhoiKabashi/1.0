"""Places on Skënderbeu's model sheet that his three scripts share. See SkenderbeuSculpt.py for the units."""
import numpy as np

Y = lambda r: 988. - r
PAGE = {'front': 267.5, 'side': 617., 'back': 959.5}     # the middle of each view on the sheet, in its pixels
GROUND, ZOOM = 701., 1.5
# The sword and the shield are drawn apart: their places on the sheet, and units to a pixel.
BLADE = {'hand': (1280, 121), 'along': (-.650, .760), 'edge': (.760, .650), 'scale': 500 / 239.}
SHIELD = (1238.5, 401.5, 2.33)

# x, row, z and radius from the shoulder to the wrist
ARM = np.array([(112, 292, -36, 42), (150, 342, -38, 39), (198, 405, -38, 36), (232, 445, -24, 31), (262, 478, -8, 25), (283, 500, 4, 20), (292, 510, 9, 19)], float)
# x, row, z and half the width of the scabbard, from its mouth to its tip
CASE = np.array([(122, 526, 64, 15), (128, 551, 36, 16), (138, 578, 8, 16.5), (150, 604, -22, 17), (166, 632, -56, 17), (184, 660, -92, 17), (204, 688, -128, 16.5), (222, 712, -162, 15.5), (236, 731, -192, 12.5), (246, 746, -216, 7), (249, 751, -226, 2)], float)
# Hoops, skirt and hem, which the brush has to tell apart: row, half the width, z at the front, z at the back
SKIRT = [(505, 100, 88, -64), (560, 116, 89, -74), (640, 130, 91, -86), (700, 141, 92, -95), (742, 146, 93, -97)]


def tube(g, table, n=2.2, mid=0.):
    """Rounded cross sections. table: row, half the width, z at the front, z at the back [, middle in x]."""
    t = np.array(table, float)
    row = Y(0) - g.y
    f = lambda i: np.interp(row, t[:, 0], t[:, i]).astype(np.float32)
    a, b, c = f(1), (f(2) - f(3)) / 2, (f(2) + f(3)) / 2
    m = f(4) if t.shape[1] > 4 else mid
    q = (np.abs((g.x - m) / a) ** n + np.abs((g.z - c) / b) ** n) ** (1 / n)
    return (q - 1) * np.minimum(a, b)
