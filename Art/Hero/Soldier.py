"""What the soldiers of the armies and the UÇK soldiers share: measurements of the arms, shapes and brushes.

The sheets show the side view, the front view and the back view on one page, the arms spread
downwards. views() in Sheet.py lays them out like the Serb's; rows and columns below are of that.
"""
import numpy as np
from Sheet import *

CX, FLOOR, CZ = frame(512., 988., 1548.)
Y = lambda r: FLOOR - r
side = lambda t: [(r, a + 1024, b + 1024) for r, a, b in t]
box = lambda v, a, b, s=2.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))
# Columns of the views on the page: front, side, back.
VIEWS = {'Nazi': (672, 213, 1104), 'Ottoman': (672, 219, 1097), 'Roman': (275, 684, 1070), 'Greek': (273, 684, 1070), 'Italian': (283, 677, 1062), 'Sniper': (285, 645, 995), 'Archer': (284, 631, 957), 'Rifleman': (272, 630, 949), 'Rider': (265, 590, 912)}
# The left arm from the shoulder to the wrist: x, row, z, radius. The second to last is the edge of the cuff.
ARMS = {'Nazi': [(104, 248, -22, 43), (134, 293, -25, 40), (185, 349, -24, 38), (235, 401, -2, 32), (277, 447, 19, 26), (287, 457, 24, 20)],
        'Ottoman': [(102, 252, -19, 43), (134, 296, -20, 42), (190, 358, -18, 36), (225, 395, 0, 29), (264, 437, 20, 22), (274, 448, 25, 19)]}
# The squad: shoulders that slope, and sleeves that follow the arm
ARMS['Roman'] = [(100, 272, -20, 44), (134, 318, -23, 41), (186, 374, -24, 29), (230, 403, -6, 26), (262, 427, 12, 20), (274, 436, 18, 17.5)]
ARMS['Greek'] = [(100, 280, -14, 43), (134, 326, -18, 41), (186, 388, -20, 29), (230, 419, -4, 26), (262, 443, 14, 20), (274, 454, 20, 17.5)]
ARMS['Italian'] = [(103, 246, -22, 42), (138, 290, -26, 38), (186, 340, -26, 34), (236, 384, -4, 31), (280, 424, 16, 29), (290, 433, 20, 20)]
ARMS['Sniper'] = [(100, 247, -14, 40), (140, 279, -18, 39), (190, 330, -20, 36), (238, 374, -4, 31), (278, 414, 14, 25), (289, 426, 19, 18)]
# The archer and the rifleman of the castle: sleeves rolled up above the elbow; the radius is that of the sleeve
ARMS['Archer'] = [(102, 252, -18, 43), (142, 295, -23, 41), (188, 343, -28, 36), (234, 390, -20, 34), (276, 434, -2, 26), (289, 448, 5, 20)]
ARMS['Rifleman'] = [(102, 252, -18, 43), (143, 300, -23, 43), (190, 354, -28, 40), (234, 404, -16, 36), (272, 446, 4, 26), (284, 459, 10, 20)]
# The horseman: mail under plates
ARMS['Rider'] = [(104, 250, -18, 44), (144, 296, -20, 42), (192, 346, -22, 38), (236, 394, -10, 33), (276, 440, 2, 27), (288, 452, 6, 20)]
ARMS['Uck'] = [(100, 251, -20, 33), (131, 294, -24, 32.5), (184, 350, -24, 29), (233, 401, -2, 25), (277, 447, 19, 21.5), (287, 457, 24, 16)]
# The faces of the squad are measured with a short lower half: from the row on a head to the row of the measurements
lower_face = lambda row: np.interp(row, [0, 114, 143, 159, 189, 289], [0, 114, 142, 152.5, 183, 283])
ELBOW = 2
PAGE = 719          # the row of the ground on the page, for the first two sheets
GROUND = {'Roman': 698, 'Greek': 699, 'Italian': 700, 'Sniper': 698, 'Archer': 717, 'Rifleman': 705, 'Rider': 698}
SCALE = 1.6
SOFT = 1024         # texels of the soft maps


class Limb:
    """The place of points along and around an arm."""
    def __init__(self, name):
        a = np.array(ARMS[name], float)
        self.p = np.stack([a[:, 0], Y(a[:, 1]), a[:, 2]], 1)
        self.r = a[:, 3]
        self.s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))])
        d = self.p[-1] - self.p[0]
        self.d = d / np.linalg.norm(d)
        t = np.stack([(self.p - self.p[0]) @ self.d], 1)[:, 0]
        self.t = t

    def at(self, ax, y, z):
        """along, then the offsets from the middle: upwards across the arm (in the front view) and to the front, and the radius."""
        rel = (ax - self.p[0, 0]) * self.d[0] + (y - self.p[0, 1]) * self.d[1] + (z - self.p[0, 2]) * self.d[2]
        s = np.interp(rel, self.t, self.s)
        s = s + np.minimum(rel, 0) + np.maximum(rel - self.t[-1], 0)
        cx, cy, cz = (np.interp(rel, self.t, self.p[:, i]) for i in range(3))
        n = np.array([-self.d[1], self.d[0]]) / np.hypot(*self.d[:2])     # up and outwards in the front view
        across = (ax - cx) * n[0] + (y - cy) * n[1]
        return s, across, z - cz, np.interp(rel, self.t, self.r), cx, cy, n


def folds(s, around, bend, cuff):
    """The folds of a rolled out sleeve: in the crook of the elbow, above the cuff and below the shoulder."""
    f = np.sin(s * .30 + 1.5 * np.cos(around + .4)) * box(s, bend - 30, bend + 34, 10) * (.6 + 1.2 * ease(-.3, .9, np.cos(around - .5)))
    f = f + .9 * np.sin(s * .27 + 2.1 * np.sin(around)) * box(s, cuff - 58, cuff - 28, 8)
    return f + .9 * np.sin(s * .13 + around * 2) * box(s, 18, 60, 12)


class Warp:
    """A grid seen in the proportions of the face below: rows are moved so that eyes, mouth and chin fit."""
    def __init__(self, g, rows, z=0., wide=1.):
        row = FLOOR - g.y
        self.x, self.z = g.x / wide, g.z - z
        a, b = np.array(rows, float), np.array([156.5, 199, 229])
        k0, k1 = (b[1] - b[0]) / (a[1] - a[0]), (b[2] - b[1]) / (a[2] - a[1])
        r = np.where(row < a[0], b[0] + (row - a[0]) * k0, np.where(row > a[2], b[2] + (row - a[2]) * k1, np.interp(row, a, b)))
        self.row, self.y = r, FLOOR - r


def skull(w, beard):
    """A man's head without hair, in the coordinates of a Warp."""
    Z = lambda c: 524 - c
    f = smin(ball(w, (0, Y(149), Z(518)), (43, 57, 52)), ball(w, (0, Y(190), Z(492)), (38, 37, 32)), 14)
    for s in (-1, 1):
        f = smin(f, ball(w, (s * 25, Y(174), Z(474)), (12, 11, 12)), 8)
    f = smax(f, np.abs(w.x) - np.interp(w.row, [130, 160, 190, 220], [41.5, 41.5, 39, 30]), 7)
    for s in (-1, 1):
        f = smin(f, chain(w, [((0, Y(150), Z(456)), 4), ((s * 13, Y(149.5), Z(455)), 4.8), ((s * 29, Y(149), Z(465)), 2.6)], 2), 5)
    for s in (-1, 1):
        f = smax(f, -ball(w, (s * 19, Y(156.5), Z(448)), (11.5, 7, 9.5)), 5)
        f = np.minimum(f, ball(w, (s * 19, Y(156), Z(467)), (9.5, 8, 9.5)))
        lid = chain(w, [((s * 9, Y(158), Z(459)), 1.2), ((s * 19, Y(151), Z(456.5)), 1.8), ((s * 29, Y(156.5), Z(463)), 1.3)], 1)
        bag = chain(w, [((s * 10, Y(159.5), Z(459.5)), 1.1), ((s * 19, Y(162.5), Z(457.5)), 1.6), ((s * 28, Y(159.5), Z(463)), 1.2)], 1)
        f = smin(f, np.minimum(lid, bag), 2)
    nose = chain(w, [((0, Y(153), Z(455)), 4.6), ((0, Y(167), Z(449.5)), 5.4), ((0, Y(179), Z(446.5)), 7)], 3)
    for s in (-1, 1):
        nose = smin(nose, ball(w, (s * 8, Y(181), Z(453)), (5.6, 5, 7)), 3)
    f = smin(f, nose, 4)
    if beard:
        b = ball(w, (0, Y(207), Z(478)), (37, 30, 31))
        for s in (-1, 1):
            b = smin(b, chain(w, [((s * 39, Y(172), Z(500)), 5), ((s * 37, Y(190), Z(489)), 10), ((s * 24, Y(206), Z(474)), 15)], 5), 8)
        b = smax(b, -smin(ball(w, (0, Y(199), Z(444)), (15, 5, 13)), ball(w, (0, Y(178), Z(460)), (31, 13, 22)), 3), 4)
        way = np.arctan2(w.x, w.z - Z(505))
        b = b - (.7 * np.sin(way * 19 + 2.2 * np.sin(w.y * .09)) + .4 * np.sin(way * 41 - w.y * .12)) * ease(190, 208, w.row)
        f = np.minimum(f, b)
        for s in (-1, 1):
            f = smin(f, chain(w, [((s * 2, Y(190), Z(452)), 4), ((s * 13, Y(192), Z(453.5)), 5), ((s * 24, Y(199), Z(461)), 4.4), ((s * 30, Y(208), Z(467)), 3)], 2), 1.5)
    else:
        f = smin(f, ball(w, (0, Y(195), Z(468)), (23, 13, 13)), 7)
        f = smin(f, ball(w, (0, Y(218), Z(467)), (17, 11, 14)), 9)
        f = smin(f, chain(w, [((-10, Y(195.5), Z(458)), 2), ((0, Y(195), Z(455)), 2.8), ((10, Y(195.5), Z(458)), 2)], 1), 2)
        for s in (-1, 1):
            f = smin(f, smax(ball(w, (s * 43, Y(168), Z(514)), (5, 15, 10)), -ball(w, (s * 48, Y(166), Z(512)), (4, 9, 6)), 2), 2.5)
    return smin(f, ball(w, (0, Y(199.5), Z(455)), (12, 3.6, 5.5)), 1.5)


def foot(g, s, x, z, turn, long=1., curl=0.):
    """A boot from the instep down, along a line that turns outwards, with its welt."""
    ang = np.radians(turn)
    dx, dz = s * np.sin(ang), np.cos(ang)
    u = ((g.x - s * x) * dx + (g.z - z) * dz) / long
    w = (g.x - s * x) * dz - (g.z - z) * dx
    y = g.y - curl * ease(78, 116, u) ** 1.5
    wide = np.interp(u, [-38, -32, -16, 10, 38, 68, 93, 106, 112], [8, 19, 26, 27, 29, 33, 29, 19, 7])
    tall = np.interp(u, [-38, -30, -14, 14, 32, 50, 70, 91, 104, 112], [34, 60, 84, 84, 70, 54, 44, 35, 27, 16])
    shoe = ((np.abs(w / wide) ** 2.4 + np.abs(y / tall) ** 2.4) ** (1 / 2.4) - 1) * np.minimum(wide, tall)
    shoe = smax(shoe, np.abs(u - 37) - 76, 5)
    welt = smax((np.abs(w / (wide + 3)) - 1) * (wide + 3), np.abs(y - 5) - 5, 1.5)
    return shoe, smax(smax(welt, np.abs(u - 37) - 79, 5), -smax(np.abs(u + 2) - 6, y - 4, 1), 1)


def sandal(g, s, x, z, turn, long=1.):
    """A foot with toes in an open shoe: the foot and the sole under it."""
    ang = np.radians(turn)
    dx, dz = s * np.sin(ang), np.cos(ang)
    u = ((g.x - s * x) * dx + (g.z - z) * dz) / long
    w = ((g.x - s * x) * dz - (g.z - z) * dx) * s               # towards the little toe
    wide = np.interp(u, [-38, -32, -16, 10, 38, 68, 93, 106, 112], [8, 18, 24, 23, 26, 31, 30, 22, 9])
    tall = np.interp(u, [-38, -30, -14, 14, 32, 50, 70, 88, 104, 112], [30, 56, 84, 82, 64, 49, 38, 29, 23, 14])
    f = ((np.abs(w / wide) ** 2.3 + np.abs(g.y / tall) ** 2.2) ** (1 / 2.2) - 1) * np.minimum(wide, tall)
    f = smax(f, np.abs(u - 36) - 71 + .16 * np.maximum(w, 0), 4)
    for k in (-10, 1, 11, 20):
        f = smax(f, 4.5 * ease(80, 92, u) - np.hypot(w - k, np.maximum(0, 14 - g.y) * .4), 3)
    f = f - 1.5 * box(np.abs(((u + g.y * .35) % 24) - 12), -1, 5, 1.2) * (g.y > 14) * (u < 74)      # straps
    sole = smax((np.abs(w / (wide + 4)) - 1) * (wide + 4), np.abs(g.y - 5.5) - 5.5, 1.5)
    return f, smax(sole, np.abs(u - 37) - 78, 5)


def pleated(g, front, sides, hem, gather, top, count=13, thick=4.5):
    """A skirt that hangs in folds from the row top down to hem."""
    row, turn = FLOOR - g.y, np.arctan2(g.x, g.z)
    f = hull(g, front, side(sides), 2.3)
    fold = np.sin(turn * count + 1.2 * np.sin(row * .012)) + .5 * np.sin(turn * (2 * count - 3) + 2)
    f = f - gather * fold * ease(top, top + 60, row)
    f = clip(smax(f, -(f + thick), 1), g, top, None, 2)
    return smax(f, row - hem, 1.5)


def bare(s, elbow, wrist, big, thin):
    """The radius of a naked arm along its length: biceps, elbow, forearm and wrist."""
    return np.interp(s, [0, elbow - 62, elbow - 38, elbow - 6, elbow + 26, elbow + 50, wrist - 14, wrist + 20],
                     [big, big + 1, big, big - 5, big - 3.5, big - 7, thin + .5, thin])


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


def slab(q, r):
    """A box with rounded edges; q holds (distance from its middle, half its size) for each direction."""
    q = [np.abs(k) - m + r for k, m in q]
    return np.sqrt(sum(np.maximum(k, 0) ** 2 for k in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r


def facing(first, forward):
    """Turn the faces of a shield made since the given one: those of these kinds to the front, the others to the arm."""
    for i in range(first, len(faces)):
        a, b, c = (np.array(verts[k]) for k in faces[i])
        if (np.cross(b - a, c - a)[2] < 0) == (stuff[faces[i][0]] in forward):
            faces[i] = faces[i][::-1]


def turned(g, at, yaw, lean=0.):
    """Coordinates of a piece at a place: to its left, up, and out of its front."""
    a, t = np.radians(yaw), np.radians(lean)
    px, py, pz = g.x - at[0], g.y - at[1], g.z - at[2]
    px, py = px * np.cos(t) + py * np.sin(t), py * np.cos(t) - px * np.sin(t)
    return px * np.cos(a) - pz * np.sin(a), py, px * np.sin(a) + pz * np.cos(a)


# The cape of a commander, as (row, half its width) and (row, z); its hem ends at CAPE[-1].
CAPE = {'Nazi': ([176, 262, 470, 790], [96, 118, 138, 166], [176, 196, 240, 330, 540, 790], [-52, -66, -84, -94, -104, -132]),
        'Ottoman': ([190, 270, 480, 805], [94, 114, 138, 170], [190, 212, 256, 350, 560, 805], [-68, -82, -92, -98, -110, -142]),
        'Roman': ([226, 300, 500, 850], [84, 112, 136, 164], [226, 244, 290, 380, 580, 850], [-72, -88, -98, -98, -110, -138]),
        'Greek': ([238, 310, 510, 850], [82, 110, 136, 164], [238, 256, 300, 390, 590, 850], [-84, -97, -103, -103, -110, -136]),
        'Italian': ([184, 268, 476, 790], [94, 116, 138, 164], [184, 204, 248, 338, 548, 790], [-62, -80, -95, -102, -110, -136])}


def cape(name):
    """A cloth from shoulder to shoulder down to the boots; AO is baked by hand from its folds."""
    rows, wide, zrows, zs = CAPE[name]
    nu, nv = 34, 26
    pts, dark = [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            a = i / nu * 2 - 1
            r = rows[0] + (rows[-1] - rows[0]) * t
            half = np.interp(r, rows, wide)
            wave = cos(a * 5 * pi + .5) * .6 + .4 * cos(a * 9 * pi + 2)
            z = np.interp(r, zrows, zs) + (34 if name in ('Nazi', 'Ottoman') else 8) * abs(a) ** 2.6 * (1 - .35 * t) - 9 * wave * min(1, t * 3)
            pts.append((a * half, z, FLOOR - r - 6 * a * a))
            dark.append(.78 + .22 * -wave * min(1, t * 3))
    faces = [(k, k + 1, k + nu + 2, k + nu + 1) for j in range(nv) for i in range(nu) for k in [j * (nu + 1) + i]]
    me = bpy.data.meshes.new('Cape')
    me.from_pydata([(x, -z, y) for x, z, y in pts], [], [t for a, b, c, d in faces for t in ((a, b, c), (a, c, d))])
    ob = bpy.data.objects.new('Cape', me)
    bpy.context.scene.collection.objects.link(ob)
    me.shade_smooth()
    me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(dark, .3, 1).astype(np.float32))
    me.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.zeros(len(pts), np.float32))
    return ob


def keep(name, pieces):
    """Write the file of parts with these objects only; the other ones stay for the next file."""
    away = [ob for ob in bpy.context.scene.collection.objects if ob not in pieces.values()]
    for ob in away:
        bpy.context.scene.collection.objects.unlink(ob)
    for ob in away:
        ob.use_fake_user = True
        ob.name = 'Away' + ob.name
    for n, ob in pieces.items():
        ob.name = n
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=str(work / f'{name}Parts.blend'), compress=False)
    for ob in away:
        ob.use_fake_user = False
        ob.name = ob.name[4:]
        bpy.context.scene.collection.objects.link(ob)


# ---------------------------------------------------------------------- painting
class Texels:
    """The surface of a joined mesh, one row for each texel, and what every painting needs of it."""
    def __init__(self, me):
        q, self.hit = raster(me, 'stuff')
        self.x, self.y, self.z = q[:, 0], q[:, 2], -q[:, 1]
        self.N = N = q[:, 3:6] / np.linalg.norm(q[:, 3:6], axis=1, keepdims=True)
        self.T, self.BS, self.AO = q[:, 6:9], np.sign(q[:, 9:10]), q[:, 10]
        self.part, self.stuff, self.raw = np.round(q[:, 11]), np.round(q[:, 12]), q[:, 12]
        self.nx, self.nz, self.nu = N[:, 0], -N[:, 1], N[:, 2]
        self.row, self.ax = FLOOR - self.y, np.abs(self.x)
        self.P = P = q[:, :3]
        self.blot = .5 * noise(P, .11) + .3 * noise(P, .27) + .2 * noise(P, .6)
        self.grain = noise(P * np.array([1, .06, 1.]), .55) * .6 + .4 * np.sin((P[:, 2] + 2.2 * noise(P, .05) * 6) * 1.9 + P[:, 0] * .3) * .5 + .2
        print('raster', clock(), 'coverage', round(self.hit.mean(), 3))

    def tone(self, r, g, b, rough=.35):
        """One colour with the unevenness of a worn surface."""
        return np.array([r, g, b], np.float32) * (1 - rough / 2 + rough * self.blot)[:, None]

    def wood(self, r, g, b):
        return np.array([r, g, b], np.float32) * (.62 + .62 * self.grain)[:, None]


mix = lambda a, b, k: a * (1 - k)[:, None] + b * k[:, None]
put = lambda a, b, mask: np.where(mask[:, None], b, a)
band = lambda v, a, b, s=1.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))


def unrolled(t, name, arm, fx, fr):
    """Seen from the front an arm hides its top and underside at the outline: spread the drawing around it."""
    s, across, ahead, rad, cx, cy, n = Limb(name).at(t.ax, t.y, t.z)
    out = rad * .90 * np.arctan2(across, np.abs(ahead)) / (np.pi / 2)
    return np.where(arm, np.sign(t.x) * (cx + n[0] * out), fx), np.where(arm, FLOOR - (cy + n[1] * out), fr), s


class Projection:
    """The three views laid on the surface. ws: how much of the side view; ahead: the normal's part to the front."""
    def __init__(self, t, flat, fx, fr, ws, ahead=None):
        nz = t.nz if ahead is None else ahead
        wf, wb = np.maximum(nz, 0) ** 2 + 1e-4, np.maximum(-nz, 0) ** 2 + 1e-4
        total = wf + wb + ws
        self.w = wf / total, wb / total, ws / total
        self.flat, self.at = flat, ((fx + CX, fr), (2560. - fx, fr), (CZ - t.z, t.row))
        self.col = sum(cubic(flat, *a) * w[:, None] for a, w in zip(self.at, self.w))

    def slopes(self):
        """Relief from the light and dark of the pictures: folds, rings, rivets and stitches."""
        soft = self.flat @ np.array([.3, .59, .11], np.float32)
        for _ in range(2):
            soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
        gy, gx = np.gradient(soft)
        slope = np.stack([gx, gy], 2)
        X, U, D = np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])
        return sum((e[:, :1] * a - e[:, 1:] * U) * w[:, None]
                   for (at, a, w) in zip(self.at, (X, -X, D), self.w) for e in [cubic(slope + .5, *at) - .5])


def finish(name, t, col, tilt, metal, gloss, gain, fine):
    """Write the three textures. col is sRGB, gain its brightness in the game, fine the strength of the grain."""
    linear = np.where(col < .04045, col / 12.92, ((np.maximum(col, 0) + .055) / 1.055) ** 2.4)
    linear = linear * gain[:, None] * (.95 + .1 * t.blot)[:, None]
    g = np.stack([noise(t.P + d, .8) for d in (0, np.array([.5, 0, 0]), np.array([0, .5, 0]), np.array([0, 0, .5]))], 1)
    tilt = tilt + (g[:, 1:] - g[:, :1]) * fine[:, None]
    tilt -= (tilt * t.N).sum(1, keepdims=True) * t.N
    H = t.N - tilt
    H /= np.linalg.norm(H, axis=1, keepdims=True)
    B = np.cross(t.N, t.T) * t.BS
    tangent = np.stack([(H * t.T).sum(1), (H * B).sum(1), np.maximum(.1, (H * t.N).sum(1))], 1)
    tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)
    save(name + 'Albedo', t.hit, np.where(linear < .0031308, linear * 12.92, 1.055 * np.clip(linear, 1e-6, 1) ** (1 / 2.4) - .055), (.3, .25, .22))
    save(name + 'Normal', t.hit, tangent * .5 + .5, (.5, .5, 1))
    save(name + 'Mask', t.hit, np.stack([metal, gloss, t.AO], 1), (0, .2, 1))
    # Soft maps need fewer texels than the colours, and every soldier of the army loads these.
    for kind in ('Normal', 'Mask'):
        img = bpy.data.images[name + kind]
        img.scale(SOFT, SOFT)
        img.filepath_raw = str(root / f'Assets/StreamingAssets/Hero/{name}{kind}.png')
        img.save()
    print('saved', clock())


def cape_at(t, name):
    """Down the cape from 0 to 1, and from its middle to its edge."""
    rows, wide, *_ = CAPE[name]
    return (t.row - rows[0]) / (rows[-1] - rows[0]), t.ax / np.interp(t.row, rows, wide)


def fists(t, hand, arm, sleeve):
    """Hands in the colour of his own; what goes into the sleeve is dark."""
    skin = t.tone(.76, .53, .42, .25)
    skin = skin * (1 - (1 - ease(.45, .95, t.AO))[:, None] * np.array([.40, .52, .56]))
    wrist, elbow = (np.array([a[0], Y(a[1]), a[2]], float) for a in (ARMS[arm][-1], ARMS[arm][ELBOW]))
    d = (wrist - elbow) / np.linalg.norm(wrist - elbow)
    cuffed = hand & ((np.stack([t.ax, t.y, t.z], 1) - wrist) @ d < -9)
    return put(skin, sleeve, cuffed), hand & ~cuffed
