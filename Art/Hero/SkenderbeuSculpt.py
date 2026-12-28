"""Skënderbeu, stage 1: build him from the model sheet with the goat-head helmet.

blender -b -P Art/Hero/SkenderbeuSculpt.py                 (from the project root)
blender -b -P Art/Hero/SkenderbeuSculpt.py -- Head Cape    (only these pieces again)

Reads   nothing; the measurements were taken from Art/Source/Skenderbeu-sheet.png
Writes  Library/Hero/KastriotiParts.blend

A unit is two thirds of a pixel of the sheet. Rows run down the page and the ground is row 988, as on the
other sheets. x runs to his left and z to the front; the side view shows -z to the right. The arms hang
in the A-pose of the sheet; SkenderbeuRig.py lifts them.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *
from Soldier import Warp, skull, foot, grip, turned, slab
from SkenderbeuSheet import *

frame(512., 988., 1548.)
box = lambda v, a, b, s=1.5: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))
PIECES = ('Body', 'Mantle', 'Arm', 'Guard', 'Head', 'Trim', 'Sword', 'Shield', 'Cape', 'Fist', 'Hold')
again = [a for a in sys.argv if a in PIECES]
if again:
    bpy.ops.wm.open_mainfile(filepath=str(work / 'KastriotiParts.blend'))
    for piece in again:
        bpy.data.objects.remove(bpy.data.objects[piece])
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
wanted = lambda *names: any(n in (again or PIECES) for n in names)


def poly(u, v, pts):
    """Signed distance to an outline drawn on the sheet, negative inside."""
    p = np.array(pts, np.float32)
    d, inside = None, None
    for (ax, ay), (bx, by) in zip(p, np.roll(p, -1, 0)):
        ex, ey = bx - ax, by - ay
        wx, wy = u - ax, v - ay
        t = np.clip((wx * ex + wy * ey) / (ex * ex + ey * ey), 0, 1)
        q = (wx - t * ex) ** 2 + (wy - t * ey) ** 2
        d = q if d is None else np.minimum(d, q)
        with np.errstate(divide='ignore', invalid='ignore'):
            cross = ((ay > v) != (by > v)) & (u < ex * (v - ay) / (ey if ey else 1e-9) + ax)
        inside = cross if inside is None else inside ^ cross
    return np.sqrt(d) * np.where(inside, -1, 1)


def rows(f, row, top, bottom, k=1.5):
    return smax(smax(f, top - row, k), row - bottom, k)


def shell(f, thick):
    return smax(f, -(f + thick), .8)


def rope(edge, wide, high):
    """The raised rim of a plate: edge is the distance to its outline, negative inside."""
    return high * (1 - ease(wide - 1, wide + 1, -edge))


# ------------------------------------------------------------------------ trunk
if wanted('Body'):
    g = Grid((-152, -104, -2), (152, 106, 768), 1.6)
    row, ax, s = 988 - g.y, np.abs(g.x), -g.z
    turn = np.arctan2(g.x, g.z)

    chest = tube(g, [(232, 38, 22, -46), (246, 52, 34, -56), (262, 74, 48, -60), (280, 86, 66, -62), (300, 92, 79, -62), (320, 96, 90, -62), (340, 100, 96, -62), (360, 104, 98, -62),
                     (385, 109, 98, -62), (400, 105, 97, -61), (420, 100, 95, -59), (440, 96, 90, -57), (470, 95, 86, -56), (520, 100, 86, -58)], 2.25)
    chest = chest + 2.2 * (1 - ease(0, 9, ax)) * (g.z > 20) * ease(300, 330, row)
    # The gorget above the breastplate ends in a gilded V, and the breastplate is cut out for the arms.
    vee = np.interp(ax, [0, 14, 44, 60], [306, 300, 288, 280])
    chest = chest - 2.4 * box(row, vee - 6, vee) * (g.z > 0) * (ax < 62)
    hole = ax - np.interp(row, [285, 300, 330, 350, 372, 388], [74, 78, 85, 92, 102, 112])
    chest = chest - 2.4 * box(hole, -7, 0) * (row < 390) * (row > 285) * (g.z > -20) + 5 * ease(0, 2, hole) * (row < 390)
    # Two narrow straps over the ribs
    strap = np.abs(row - np.interp(ax, [48, 60, 100, 106], [382, 392, 424, 428])) - 3.2
    chest = chest - 1.8 * (1 - ease(-1, 1, strap)) * (ax > 48) * (g.z > 0)
    chest = rows(chest, row, 234, 520, 6)
    neck = rod(g, (0, Y(275), -8), (0, Y(205), -6), 42, 37)
    gorget = tube(g, [(244, 52, 40, -46), (262, 58, 50, -50), (276, 64, 58, -52)], 2.1)
    gorget = shell(rows(gorget - 1.5 * box(row, 244 + 26 * (1 - ease(0, 52, ax)) - 0, 250 + 26 * (1 - ease(0, 52, ax))), row, 244 + 22 * (1 - ease(0, 52, ax)) * (g.z > 0), 290), 6)
    body = np.minimum(np.minimum(chest, smax(neck, 205 - row, 2)), gorget)

    # The sash is wound twice round him and crosses at the front; the belt lies over it.
    sash = tube(g, [(436, 98, 91, -60), (462, 99, 92, -61), (500, 101, 93, -65), (520, 107, 94, -68)], 2.3)
    top = np.interp(ax, [0, 30, 60, 100], [461, 456, 449, 439])
    low = np.interp(ax, [0, 50, 100], [512, 518, 520])
    braid = 1.4 * np.sin(row * .55 + ax * .16 + turn * 2) + 1.2 * np.sin(row * .27 - turn * 5)
    sash = rows(sash - 1.2 - braid, row, np.where(g.z > 0, top, 439), np.where(g.z > 0, low, 516), 5)
    belt = tube(g, [(450, 100, 95, -63), (500, 103, 96, -67)], 2.3) - 4.5
    rise = np.where(g.z > 0, np.interp(ax, [0, 60, 100], [0, -3, -10]), -10)
    belt = belt - 1.4 * np.maximum(box(row - rise, 466, 470, 1), box(row - rise, 492, 496, 1))
    belt = rows(belt, row, 465 + rise, 497 + rise, 1.5)
    face_z = 100.
    buckle = smax(np.sqrt((g.x / 24.5) ** 2 + ((row - 483) / 19.5) ** 2) * 19.5 - 19.5, np.abs(g.z - face_z) - 4 - 3 * np.sqrt(np.clip(1 - (g.x / 24.5) ** 2 - ((row - 483) / 19.5) ** 2, 0, 1)), 2)
    body = np.minimum(np.minimum(body, sash), np.minimum(belt, buckle))
    for x, r, z, a, b, ang in ((59, 480, 82, 12, 15.5, 30), (36, 484, 95, 6.5, 6.5, 14), (84, 474, 60, 5, 5, 50), (99, 473, 25, 10, 14, 80)):
        for m in (1, -1):
            u, v, w = turned(g, (m * x, Y(r), z), m * ang)
            body = np.minimum(body, smax(np.sqrt((u / a) ** 2 + (v / b) ** 2) * a - a, np.abs(w) - 4.5, 2))
    print('trunk', clock())

    # Skirt: open at the front, in deep pleats, with an embroidered hem
    round_ = 738 - 33 * ease(.15, 1.45, np.abs(turn))
    cloth = tube(g, SKIRT, 2.35)
    fold = np.sin(turn * 15 + .8 * np.sin(row * .012)) + .45 * np.sin(turn * 27 + 2)
    cloth = cloth - 4.2 * fold * ease(520, 650, row) - 1.2 * box(row, round_ - 20, round_ - 17, 1)
    cloth = rows(shell(cloth, 4.5), row, 505, round_, 1.2)
    cloth = smax(cloth, np.where(g.z > 0, np.interp(row, [560, 640, 740], [2, 14, 18]) - ax, -99), 1.2)
    body = np.minimum(body, cloth)
    # Four hoops of steel hang from the belt round his hips, open at the front.
    hoops = tube(g, [(508, 104, 91, -68), (552, 113, 93, -76), (580, 121, 95, -82), (610, 128, 97, -88), (642, 136, 98, -93)], 2.3)
    curve = 5 * ease(.6, 1.5, np.abs(turn))
    cuts = [508, 553, 581, 611, 643]
    step, rim = np.zeros_like(row + turn), np.zeros_like(row + turn)
    for a, b in zip(cuts, cuts[1:]):
        here = (row + curve >= a) & (row + curve < b) if a > 508 else row + curve < b
        step = np.where(here, 1.5 + 4.5 * np.clip((row + curve - a) / (b - a), 0, 1), step)
        rim = np.maximum(rim, box(row + curve, b - 5, b, .8))
    inner = np.interp(row, [508, 552, 580, 610, 642], [46, 57, 66, 74, 81])
    gap = np.where(g.z > 0, inner - ax, -40.)
    hoops = hoops - step - 1.8 * np.maximum(rim, box(-gap, 0, 5, .8))
    hoops = smax(rows(shell(hoops, 7), row, 508, 643 - curve, 1.2), gap, 1.2)
    body = np.minimum(body, hoops)
    for r, x in ((570, 74), (600, 83), (630, 90)):
        for m in (1, -1):
            body = np.minimum(body, ball(g, (m * x, Y(r), np.interp(x, [74, 90], [83, 77]) + 5), 3.6))
    # Its front ends in a short plate, over five straps with gilded tips.
    fauld = tube(g, [(505, 102, 95, -60), (540, 106, 98, -60)], 2.3) - 4
    tip = np.interp(ax, [0, 50], [538, 520])
    fauld = smax(rows(fauld - 1.8 * box(row, tip - 5, tip, .8), row, 505, tip, 1.2), 40 - g.z, 2)
    body = np.minimum(body, fauld)
    for x0, x1, w, end in ((0, 0, 10.5, 701), (24, 27, 10, 683), (40, 49, 9.5, 666)):
        m = np.interp(row, [530, 660], [x0, x1])
        point = end - 22 + 22 * (1 - np.clip(np.abs(ax - m) / (w + 2), 0, 1))
        width = w + 1.5 * box(row, end - 26, end, 1)
        z = np.interp(row, [520, 600, 700], [97, 100, 103]) - np.interp(ax, [0, 30, 55], [0, 3, 11])
        t = np.abs(g.z - z) - 2.6 - 1.3 * box(row, end - 25, end, 1) - .9 * box(np.abs(ax - m), w - 2.5, w, .6)
        body = np.minimum(body, smax(smax(t, np.abs(ax - m) - width, 1), np.maximum(525 - row, row - point), 1))
    print('skirt', clock())

    # ------------------------------------------------------------------------- legs
    hips = tube(g, [(505, 92, 74, -54), (600, 100, 74, -62), (690, 104, 66, -62)], 2.3)
    body = np.minimum(body, rows(hips, row, 505, 655, 10))
    for m in (1, -1):
        x = g.x * m
        thigh = tube(g, [(600, 46, 52, -50, m * 54), (690, 42, 44, -52, m * 74), (740, 38, 36, -58, m * 82), (770, 36, 26, -60, m * 84), (795, 36, 14, -64, m * 86)], 2.1)
        thigh = thigh - 2.4 * np.sin(row * .33 + g.z * .06) * box(row, 705, 795, 8) * (g.z < 10)
        leg = rows(thigh, row, 610, 800, 3)
        shin = tube(g, [(785, 40, 18, -69, m * 86), (810, 39, 15, -70, m * 88), (835, 37, 8, -68, m * 89), (860, 33, 2, -65, m * 92), (890, 26, 0, -62, m * 96), (905, 27, 1, -62, m * 98), (922, 31, 5, -64, m * 101), (945, 31, 6, -66, m * 101)], 2.1)
        # The steel covers the shin; leather straps close it over the calf.
        steel = ease(-2, 2, g.z + np.interp(row, [790, 830, 900, 940], [30, 43, 38, 36]))
        keel = 2.5 * (1 - ease(0, 8, np.abs(x - np.interp(row, [800, 860, 910], [100, 101, 108])))) * (g.z > 0)
        edge = np.interp(np.abs(x - 101), [0, 32], [916, 934])
        low = np.where(g.z > -34, edge + np.interp(g.z, [-34, 0], [6, 0]) * 1., 928)
        shin = shin - (4 + keel) * steel - 2 * box(row, low - 6, low, 1) * steel
        for r0 in (817, 902):
            shin = shin - 3 * box(row, r0 - 7, r0 + 7, 1) * (1 - steel)
            shin = np.minimum(shin, slab(((x - np.interp(r0, [817, 902], [124, 122]), 4), (row - r0, 6), (g.z + 52, 5)), 1.5))
            shin = np.minimum(shin, slab(((x - np.interp(r0, [817, 902], [51, 72]), 4), (row - r0, 6), (g.z + 30, 5)), 1.5))
        leg = np.minimum(leg, rows(shin, row, 786, low, 1.5))
        # Knee: a domed cap with a pointed lower edge and a wing to the outside, and a lame below it
        u = x - 87
        cap = ball(g, (m * 87, Y(753), -16), (42.5, 47, 61))
        cap = cap - 3.5 * (1 - ease(0, 16, np.abs(u - 4))) * box(row, 730, 768, 12) * (g.z > 10)
        out_f = poly(x, row, [(66, 727), (40, 745), (40, 772), (99, 796), (138, 770), (138, 740), (112, 722), (90, 718)])
        out_s = poly(s, row, [(-60, 722), (-28, 724), (6, 743), (16, 732), (30, 729), (37, 742), (43, 762), (34, 774), (13, 769), (-20, 798), (-60, 798)])
        out_i = poly(s, row, [(-60, 722), (-28, 724), (4, 745), (4, 768), (-20, 798), (-60, 798)])
        side_ = np.where(x > 87, out_s, out_i)
        outline = smax(np.where(g.z > 0, out_f, -99), side_, 1)
        leg = np.minimum(leg, smax(shell(cap - rope(outline, 5, 1.8), 9), outline, 1))
        lame = tube(g, [(770, 40, 30, -62, m * 87), (800, 41, 24, -66, m * 88), (825, 40, 14, -68, m * 90)], 2.1) - 6
        vee = np.interp(x, [50, 100, 126], [796, 820, 790])
        vee = np.where(g.z > 0, vee, np.interp(s, [0, 25], [805, 782]))
        lame = smax(rows(lame - 2 * box(row, vee - 6, vee, .8), row, 772, vee, 1.2), -8 - g.z, 1.5)
        leg = np.minimum(leg, lame)
        shoe, welt = foot(g, m, 95, -33, 16, .985)
        # The plates of the sabaton overlap from the ankle to the toe.
        ang = np.radians(16)
        along = (x - 95) * np.sin(ang) + (g.z + 33) * np.cos(ang)
        for a in (6, 26, 48):
            lap = along - g.y * .42 - a + 14
            shoe = shoe - 2.6 * ease(-22, 0, lap) * (1 - ease(0, 1.5, lap)) * (g.y > 14)
        for a, w in ((66, 26), (88, 20), (66, -26), (88, -20)):
            shoe = np.minimum(shoe, ball(g, (m * (95 + a * np.sin(ang) + w * np.cos(ang)), 19, -33 + a * np.cos(ang) - w * np.sin(ang)), 3))
        leg = np.minimum(leg, np.minimum(shoe, welt))
        body = np.minimum(body, leg)
    g.mesh(body, 'Body', 1, 26000)


# ------------------------------------------------------------------ fur and cowl
if wanted('Mantle'):
    g = Grid((-104, -40, 600), (104, 150, 792), 1.6)
    row, ax, s = 988 - g.y, np.abs(g.x), -g.z
    hump = ball(g, (0, Y(304), -78), (90, 78, 55))
    hump = smin(hump, ball(g, (0, Y(262), -58), (74, 38, 40)), 12)
    for m in (1, -1):
        hump = smin(hump, chain(g, [((m * 61, Y(278), 34), 13), ((m * 65, Y(252), 20), 20), ((m * 66, Y(240), -10), 22), ((m * 58, Y(246), -50), 28)], 6), 8)
    # Swags of cloth at the back, tufts of fur at the sides and round the neck
    swag = np.abs(((row - 24 * (1 - (ax / 90) ** 2)) % 17) - 8.5) / 8.5
    back = ease(20, 60, s) * (row > 238 + 14 * (1 - ax / 80))
    hump = hump - 3.4 * swag * back * (1 - ease(58, 84, ax))
    way = np.arctan2(g.x, g.z + 40)
    tuft = np.abs(np.sin(row * .16 + way * 7 + 1.7 * np.sin(way * 13))) * np.abs(np.sin(way * 23 + row * .05))
    hump = hump - 5 * tuft * (1 - back * (1 - ease(50, 74, ax)))
    hump = smax(hump, -rod(g, (0, Y(275), -4), (0, Y(195), -10), 44, 45), 4)
    hump = smax(hump, row - 372, 3)
    g.mesh(hump, 'Mantle', 1, 5200)
    print('mantle', clock())


# --------------------------------------------------------------------- left arm
if wanted('Arm', 'Guard'):
    g = Grid((62, -72, 440), (330, 122, 792), 1.4)
    row, s = 988 - g.y, -g.z
    arm = chain(g, [((x, Y(r), z), q) for x, r, z, q in ARM], 6)
    way = ARM[-1, :3] - ARM[0, :3]
    d = np.array([way[0], -way[1], way[2]]) / np.linalg.norm(way)
    P = np.stack([ARM[:, 0], Y(ARM[:, 1]), ARM[:, 2]], 1)
    T = (P - P[0]) @ d
    rel = (g.x - P[0, 0]) * d[0] + (g.y - P[0, 1]) * d[1] + (g.z - P[0, 2]) * d[2]
    cx, cy, cz, cr = (np.interp(rel, T, v) for v in (P[:, 0], P[:, 1], P[:, 2], ARM[:, 3]))
    up = np.array([.77, .64])                       # outwards across the arm in the front view
    across, ahead = (g.x - cx) * up[0] + (g.y - cy) * up[1], g.z - cz
    spin = np.arctan2(ahead, across)                # 0 on the outside, + to the front
    away = np.sqrt(across ** 2 + ahead ** 2)
    mail = arm - .5 * np.sin(row * 1.0 + 2 * np.sin(g.x)) * (rel < T[2])
    mail = smax(mail, 60 - g.x, 2)
    bend = T[2]
    # Leather sleeve on the forearm with two straps, fur at its upper end
    sleeve = away - np.interp(rel, [bend, bend + 12, T[3], T[4], T[5], T[6]], [40, 38, 33, 27, 22, 20])
    sleeve = sleeve - 2 * np.maximum(box(rel, bend + 34, bend + 44, 1), box(rel, bend + 72, bend + 81, 1))
    sleeve = smax(smax(sleeve, bend + 6 - rel, 2), rel - T[-1] - 4, 2)
    furry = np.abs(np.sin(spin * 11)) * 5 + 3 * np.sin(spin * 5 + 1)
    cuff = away - 41 - 2.5 * np.abs(np.sin(spin * 9 + rel * .1))
    cuff = smax(cuff, np.abs(rel - bend - 4) - 10 - furry * (rel < bend + 4), 2)
    arms = np.minimum(np.minimum(mail, sleeve), cuff)
    # Three lames below the shoulder guard
    for k, a in enumerate((26, 45, 64)):
        lap = rel - a - T[0]
        wide = np.interp(np.abs(spin), [0, 1.75], [0, 14])
        lame = away - np.interp(rel, T, ARM[:, 3]) - 6 - 5 * np.clip((lap + 6) / 26, 0, 1)
        e = np.maximum(lap - 24 + wide * .2, np.abs(spin) * 40 - 66)
        lame = smax(smax(shell(lame - rope(e, 4.5, 1.8), 6), -6 - lap, 1), e, 1)
        arms = np.minimum(arms, lame)
    band_ = away - np.interp(rel, T, ARM[:, 3]) - 2.5
    arms = np.minimum(arms, smax(band_, np.abs(rel - 72 - .0 * spin) - 6, 1))
    # The plate on the forearm rises to a point at the elbow; a small one covers the back of the hand.
    cop = away - np.interp(rel, [bend - 40, bend, T[3], T[4], T[5]], [54, 50, 40, 32, 27])
    cop = cop - 2.2 * (1 - ease(0, 9, np.abs(spin) * 30)) * (rel > bend)
    out_f = poly(g.x, row, [(232, 374), (248, 398), (264, 426), (284, 462), (300, 480), (297, 487), (264, 488), (258, 478), (240, 454), (214, 432), (211, 420), (221, 391)])
    out_s = poly(s, row + 24, [(45, 398), (60, 424), (69, 450), (61, 468), (48, 490), (36, 506), (20, 530), (-29, 504), (-16, 480), (-10, 455), (-9, 430), (4, 412), (25, 403)])
    e = smax(out_f, np.where(across > 0, out_s, -99), 1)      # the side view shows the forearm 24 rows lower
    arms = np.minimum(arms, smax(shell(cop - rope(e, 5, 2), 8), e, 1))
    hand = P[-1] + d * 0
    palm = np.array([.36, -.77, .30])
    palm /= np.linalg.norm(palm)
    u = (g.x - 296) * palm[0] + (g.y - Y(506)) * palm[1] + (g.z - 12) * palm[2]
    n = np.array([up[0], up[1], 0.])
    n -= palm * (n @ palm)
    n /= np.linalg.norm(n)
    w = (g.x - 296) * n[0] + (g.y - Y(506)) * n[1] + (g.z - 12) * n[2]
    q = np.cross(palm, n)
    v = (g.x - 296) * q[0] + (g.y - Y(506)) * q[1] + (g.z - 12) * q[2]
    e = np.maximum(np.abs(v) - 22 - .08 * u, np.abs(u - 8) - 21)
    guard = np.sqrt((w + 14) ** 2 + (v * .9) ** 2) - 37
    arms = np.minimum(arms, smax(shell(guard - rope(e, 4, 1.2), 5), np.maximum(e, 4 - w), 1))
    if wanted('Arm'):
        g.mesh(arms, 'Arm', 1, 8600)
    print('arm', clock())

    # --------------------------------------------------------------- shoulder guards
    dome = ball(g, (100, Y(316), -31), (85, 88, 77))
    out_f = poly(g.x, row, [(88, 100), (230, 100), (230, 262), (186, 284), (160, 295), (145, 306), (128, 329), (95, 319), (84, 311), (73, 291), (80, 255)])
    out_s = poly(s, row, [(-60, 296), (-60, 100), (120, 100), (108, 305), (99, 327), (84, 310), (60, 293), (35, 284), (10, 291), (-15, 309), (-35, 331)])
    e = smax(out_f, out_s, 1)
    pad = smax(shell(dome - rope(e, 7, 2.4), 7), e, 1)
    # The upright rim towards the neck
    R = np.sqrt((s - 29) ** 2 + (row - 303) ** 2)
    lean = np.interp(row, [208, 226, 250, 290, 312], [96, 93, 86, 77, 80])
    rim = smax(np.abs(g.x - lean) - 3.4 - 1.6 * (1 - ease(2, 5, 88 - R)), np.maximum(R - 91, 70 - R), 1.5)
    rim = smax(rim, row - 310, 2)
    pad = smin(pad, rim, 3)
    # The head of the eagle stands out from the steel.
    head = chain(g, [((128, Y(262), -33), 10), ((148, Y(253), -34), 13), ((160, Y(253), -34), 11), ((170, Y(257), -34), 7), ((175, Y(268), -34), 2.5)], 5)
    pad = smin(pad, head, 3)
    for x0, r0, z0 in ((104, 305, 38), (122, 307, 34)):
        pad = np.minimum(pad, ball(g, (x0, Y(r0), z0), 4))
    if wanted('Guard'):
        g.mesh(pad, 'Guard', 1, 5200)
    print('guard', clock())


# ------------------------------------------------------------------------- head
if wanted('Head'):
    h = Grid((-60, -76, 690), (60, 80, 976), .9)
    hr, hx, hs = 988 - h.y, np.abs(h.x), -h.z
    # The flesh of the cheeks fills the helmet; the skull stays inside the bowl.
    face = smin(skull(Warp(h, (177, 216, 246), -15.5, .97), False), ball(h, (0, Y(194), 11), (42, 50, 38)), 5)
    face = smin(face, chain(h, [((0, Y(172), 44), 10), ((0, Y(196), 50), 11)], 3), 5)
    face = smin(face, ball(h, (0, Y(168), 34), (38, 9, 20)), 4)
    for m in (1, -1):
        face = smax(face, -ball(h, (m * 18.5, Y(177), 60), (10.5, 6, 11)), 4)
        face = np.minimum(face, ball(h, (m * 18.5, Y(177), 42), (9.5, 8, 9.5)))
        lids = [chain(h, [((m * 9, Y(178.5), 48.5), 1.2), ((m * 18.5, Y(172.5), 50.5), 2), ((m * 28, Y(177), 44.5), 1.4)], 1),
                chain(h, [((m * 10, Y(180.5), 48), 1.2), ((m * 18.5, Y(183.5), 49.5), 1.8), ((m * 27, Y(180.5), 45), 1.3)], 1)]
        face = smin(face, np.minimum(*lids), 2)
    face = smax(face, -32 - h.z, 4)
    way = np.arctan2(h.x, h.z - 8)
    strand = np.sin(way * 26 + 2.4 * np.sin(hr * .07)) + .6 * np.sin(way * 47 - hr * .11)
    beard = chain(h, [((0, Y(226), 31), 31), ((0, Y(244), 38), 28), ((0, Y(260), 48), 19.5), ((0, Y(274), 56), 10), ((0, Y(286), 58), 2.5)], 8, (1.12, 1, .9))
    for m in (1, -1):
        beard = smin(beard, chain(h, [((m * 39, Y(188), 2), 6), ((m * 38, Y(208), 14), 11), ((m * 27, Y(226), 26), 18)], 5), 8)
    beard = smax(beard, -smin(ball(h, (0, Y(217), 66), (17, 7, 14)), ball(h, (0, Y(196), 50), (31, 17, 26)), 3), 3)
    beard = beard - (1.1 * strand) * ease(212, 236, hr)
    face = np.minimum(face, beard)
    face = smin(face, ball(h, (0, Y(217), 54), (12, 4, 6)), 1.5)
    for m in (1, -1):
        face = smin(face, chain(h, [((m * 2, Y(204), 59), 5), ((m * 13, Y(207), 57), 6.6), ((m * 24, Y(216), 49), 6.4), ((m * 30, Y(230), 41), 5)], 3), 1.5)
        # A heavy brow, drawn down in the middle
        face = smin(face, chain(h, [((m * 6, Y(170), 57), 3), ((m * 17, Y(168), 55), 3.6), ((m * 30, Y(167), 46), 2.6)], 2), 3)
    face = np.minimum(face, rod(h, (0, Y(262), -10), (0, Y(178), -2), 38, 40))

    # Helmet: a bowl, a gilded crown in two bands and a rim that drops to the neck
    bowl = tube(h, [(99, 8, 14, -8), (102, 20, 26, -14), (106, 28, 34, -20), (112, 35, 41, -26), (118, 40, 47, -31), (126, 44, 53, -36), (134, 46.5, 57, -39), (150, 48, 59, -41), (170, 47, 58, -40), (182, 46, 57, -39)], 2.1)
    drop = np.interp(h.z, [-42, 60], [178, 162])
    drop = drop + 4 * (1 - ease(0, 10, hx)) * (h.z > 30)
    upper = drop - 36 + 4 * ease(0, 60, h.z) - 6 * (1 - ease(4, 13, hx)) * (h.z > 40)
    middle = drop - 14
    crown = bowl - 2.2 - 1.4 * box(hr, middle, drop, 1)
    crown = crown - 1.6 * np.maximum(box(hr, upper, upper + 3.5, .8), np.maximum(box(hr, middle - 3, middle + .5, .8), box(hr, drop - 3.5, drop, .8)))
    crown = rows(shell(crown, 6), hr, upper, drop, 1)
    helm = np.minimum(shell(rows(bowl, hr, 98, np.minimum(drop - 3, 176), 1), 4), crown)
    for a, r0, q in ((36, 137, 7.5), (62, 139, 8.5), (102, 144, 7), (140, 146, 7), (180, 147, 6)):
        for m in (1, -1):
            w = np.radians(a)
            k = ((abs(np.sin(w)) / 48) ** 2.1 + (abs(np.cos(w)) / 50) ** 2.1) ** (-1 / 2.1)
            c = (m * np.sin(w) * k, Y(r0), 9 + np.cos(w) * k)
            u, v, t = turned(h, c, m * a)
            disc = np.sqrt(u ** 2 + v ** 2)
            helm = np.minimum(helm, smax(disc - q, np.abs(t) - 4 - 1.2 * box(disc, q - 2.5, q, .6) - 1.8 * (1 - ease(1, 3, disc)), 1))
            helm = np.minimum(helm, ball(h, (c[0] * 1.03 + 4 * m, Y(np.interp(c[2], [-42, 60], [171, 155])), c[2] * .97 + 4), 2.6))
    diamond = np.abs(h.x) * .95 + np.abs(hr - 134) * .86
    helm = np.minimum(helm, smax(diamond - 11.5, np.abs(h.z - 59.5) - 3.5 - 1.3 * box(diamond, 8.5, 11.5, .6), 1))
    helm = np.minimum(helm, np.minimum(ball(h, (0, Y(134), 62), 4.2), ball(h, (0, Y(154), 62), 3.4)))
    # Cheek guards and neck guard
    cheek = tube(h, [(168, 48.5, 58, -58), (196, 48.5, 56, -58), (208, 46, 55, -56), (222, 42, 54, -50), (236, 35, 52, -46)], 2.05)
    e = poly(hs, hr, [(-20, 166), (-20, 183), (-33, 197), (-29, 212), (-37, 234), (-20, 229), (-5, 216), (2, 200), (4, 171), (4, 166)])
    helm = np.minimum(helm, smax(shell(cheek - rope(e, 3.2, 1.3), 4), e, .8))
    nape = tube(h, [(168, 46, 44, -39), (182, 46, 44, -40), (196, 49, 46, -45), (212, 56, 50, -54)], 2.2)
    e = poly(hs, hr, [(10, 166), (12, 185), (20, 203), (34, 208), (60, 212), (60, 166)])
    helm = np.minimum(helm, smax(shell(nape - rope(e, 3.2, 1.3), 4), e, .8))
    face = np.minimum(face, helm)

    # The goat: head, horns bent backwards, ears, and a strip down the back of the bowl
    goat = chain(h, [((0, Y(110), 45), 8.5), ((0, Y(103), 41), 10), ((0, Y(92), 27), 13), ((0, Y(83), 13), 18), ((0, Y(80), 3), 18.5)], 7, (1, 1, 1))
    goat = smin(goat, chain(h, [((0, Y(84), -2), 17), ((0, Y(98), -10), 20), ((0, Y(114), -16), 21)], 8), 7)
    goat = smin(goat, ball(h, (0, Y(70), 12), (15, 8, 12)), 5)
    for m in (1, -1):
        goat = smin(goat, chain(h, [((m * 10, Y(77), 24), 3.4), ((m * 16, Y(76), 16), 4), ((m * 18, Y(80), 8), 3)], 2), 3)
        goat = smax(goat, -ball(h, (m * 18, Y(82), 19), (4, 3, 5)), 1.5)
        goat = np.minimum(goat, ball(h, (m * 15.5, Y(82), 19), 3.4))
        goat = smax(goat, -ball(h, (m * 5, Y(108), 53), (2, 2.6, 2.4)), 1)
        goat = smax(goat, -rod(h, (m * 3, Y(116), 50), (m * 12, Y(110), 34), .9), 1)
        pts = [(12, 68, 4, 8.6), (15, 58, -1, 8), (18.5, 48, -6, 7.2), (23, 39, -14, 6.2), (30, 31, -26, 5), (39, 25, -42, 3.6), (47, 20.5, -56, 2.2), (52.5, 17, -65, .6)]
        horn = chain(h, [((m * x, Y(r), z), q) for x, r, z, q in pts], 2)
        t = (h.y - 920) * .8 - h.z * .75
        horn = horn - .9 * np.abs(np.sin(t * .42)) * (hr < 62) * ease(20, 34, hr)
        goat = smin(goat, horn, 2)
        ear = [((m * 18, Y(79), -4), 3.4), ((m * 29, Y(75), -13), 5.6), ((m * 36, Y(71), -21), 4.4), ((m * 42, Y(66), -29), .8)]
        leaf = chain(h, ear, 2)
        hollow = chain(h, [((m * 24, Y(76), -5), 1.5), ((m * 31, Y(73), -11), 3.4), ((m * 37, Y(70), -18), 2)], 2)
        goat = smin(goat, smax(leaf, -hollow, 1), 2)
    strip = shell(bowl - 3.4 - 1.2 * box(hx, np.interp(hr, [100, 150], [13, 8]) - 2.5, np.interp(hr, [100, 150], [13, 8]), .6), 5)
    strip = smax(smax(strip, hx - np.interp(hr, [100, 150], [14, 9]), 1), np.maximum(np.maximum(h.z + 6, 100 - hr), hr - 150), 1)
    base = smax(smax(bowl - 3, hr - np.interp(hs, [-45, -5, 30], [119, 109, 122]), 1), np.maximum(hx - 15, 101 - hr), 2)
    goat = np.minimum(smin(goat, base, 2), strip)
    face = np.minimum(face, goat)
    h.mesh(rows(face, hr, -9, 292, 1), 'Head', 1, 17000, (2.5, 7))


# --------------------------------------------------------- roundels and scabbard
def lathe(c, normal, profile, kind, n=28):
    """A turned disc: profile gives (radius, height) from the middle outwards."""
    normal = np.array(normal, float) / np.linalg.norm(normal)
    a = np.cross(normal, (0, 1, 0) if abs(normal[1]) < .9 else (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(normal, a)
    pts = [tuple(np.array(c) + normal * profile[0][1])]
    for r, z in profile[1:]:
        pts += [tuple(np.array(c) + normal * z + r * (a * cos(2 * pi * i / n) + b * sin(2 * pi * i / n))) for i in range(n)]
    f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)]
    for j in range(len(profile) - 2):
        f += [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for i in range(n)]
    f.append([1 + (len(profile) - 2) * n + i for i in range(n)])
    solid(pts, f, kind)


p = np.stack([CASE[:, 0], Y(CASE[:, 1]), CASE[:, 2]], 1)
fwd = np.gradient(p, axis=0)
fwd /= np.linalg.norm(fwd, axis=1, keepdims=True)
flat = np.cross(fwd, (.93, -.1, .3))
flat /= np.linalg.norm(flat, axis=1, keepdims=True)
thin = np.cross(flat, fwd)
ring = [(cos(t) * (abs(cos(t)) ** -.25 if abs(cos(t)) > .05 else 1), sin(t)) for t in np.linspace(0, 2 * pi, 14, endpoint=False)]


def case(k0, k1, grow, kind, cap=True):
    """A length of the scabbard between two places on its path."""
    ks = np.unique(np.r_[k0, np.arange(np.ceil(k0), np.floor(k1) + 1), k1])
    at = lambda a, k: np.array([np.interp(k, range(len(p)), a[:, i]) for i in range(a.shape[1])])
    pts = []
    for k in ks:
        o, a, b, w = at(p, k), at(flat, k), at(thin, k), np.interp(k, range(len(p)), CASE[:, 3])
        pts += [tuple(o + a * (w + grow) * u + b * (min(6.5, w * .6) + grow) * v) for u, v in ring]
    n = len(ring)
    f = [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for j in range(len(ks) - 1) for i in range(n)]
    solid(pts, f + [list(range(n)), list(range((len(ks) - 1) * n, len(ks) * n))], kind)


if wanted('Trim'):
    for m in (1, -1):
        lathe((m * 57, Y(282), 57), (m * .32, .22, 1), [(0, 6), (4, 5.6), (6, 4), (9.5, 4), (11, 6), (13.2, 5.5), (14.6, 3), (14.6, -10)], BRIGHT)
    case(0, 10, 0, WOOD)
    case(-.02, .35, 1.8, BRIGHT)
    case(2.5, 3.0, 1.8, BRIGHT)
    case(3.4, 3.85, 1.8, BRIGHT)
    case(7.2, 10, 1.6, BRIGHT)
    machine('Trim', np.zeros(3), 1.)


# ------------------------------------------------------------------ sword, shield
def sword():
    """After the drawing of the sword. The hand is at the origin, the blade runs to the front, its edge away from him."""
    S = BLADE['scale']
    m, a, b = (np.array(BLADE[k]) for k in ('hand', 'along', 'edge'))
    place = lambda p, y=0.: (-((np.array(p) - m) @ b) * S, y, ((np.array(p) - m) @ a) * S)
    back = [(1254, 141), (1240, 163), (1225, 184), (1210, 202), (1195, 216), (1186, 223), (1178, 230), (1168, 245), (1155, 258), (1142, 268), (1132, 274)]
    edge = [(1271, 151), (1255, 174), (1240, 193), (1225, 212), (1210, 231), (1195, 247), (1180, 259), (1165, 266.5), (1150, 272), (1140, 274.5), (1132, 275)]
    n = 31
    line = lambda q: np.stack([np.interp(np.linspace(0, 10, n), range(11), [k[i] for k in q]) for i in (0, 1)], 1)
    back, edge = line(back), line(edge)
    pts, f = [], []
    for i in range(n):
        thick = np.interp(i / (n - 1), [0, .7, 1], [4.4, 3.2, .4])
        for t, h_ in ((0, .7), (.34, 1), (.62, .75), (1, .04)):
            pts += [place(back[i] * (1 - t) + edge[i] * t, q * thick * h_) for q in (1, -1)]
    for i in range(n - 1):
        k, l = i * 8, i * 8 + 8
        for j in range(0, 6, 2):
            f += [[k + j, k + j + 2, l + j + 2, l + j], [k + j + 1, l + j + 1, l + j + 3, k + j + 3]]
        f += [[k, l, l + 1, k + 1], [k + 6, k + 7, l + 7, l + 6]]
    f += [[0, 1, 3, 5, 7, 6, 4, 2], [(n - 1) * 8 + j for j in (0, 2, 4, 6, 7, 5, 3, 1)]]
    solid(pts, f, STEEL)
    grip_ = np.stack([np.interp(np.linspace(0, 3, 11), range(4), v) for v in ((1266, 1275, 1284, 1294), (138, 127, 116, 106))], 1)
    for p, q in zip(grip_, grip_[1:]):
        bar(place(p), place(p + (q - p) * .94), 4.6 * S, WOOD, 5.1 * S, 12)
    cross = [(1238, 130), (1247, 126), (1252, 131), (1262, 133), (1268, 135), (1274, 143), (1283, 150), (1291, 151), (1291, 159), (1281, 163), (1275, 157), (1269, 152),
             (1261, 154), (1251, 162), (1254, 150), (1253, 143), (1246, 136), (1240, 139)]
    k = len(cross)
    solid([place(p, q * 9.) for q in (-1, 1) for p in cross], [list(range(k)), list(range(k, 2 * k))] + [[i, (i + 1) % k, (i + 1) % k + k, i + k] for i in range(k)], BRIGHT, 2.4)
    lathe(place((1299, 104)), (0, 1, 0), [(0, 5.4 * S), (5 * S, 5 * S), (8.5 * S, 3.4 * S), (9.4 * S, 0), (8.5 * S, -3.4 * S), (5 * S, -5 * S)], BRIGHT, 18)
    return machine('Sword', np.zeros(3), 1.)


def shield():
    """After the drawing of the shield: its face looks up, its top to the front. The arm lies below it."""
    half = [(x * SHIELD[2], y * SHIELD[2]) for x, y in ((0, 81.5), (10, 77), (20, 71), (35, 64), (50, 60.5), (57.5, 59.5), (57.5, 45), (56, 25), (52, 0), (44, -25), (31, -49), (15, -69), (0, -81.5))]
    out = [(x, z) for x, z in half] + [(-x, z) for x, z in half[-2:0:-1]]
    n = len(out)
    rise = lambda x, z: 52 - 30 * (x / 134) ** 2 - 8 * (z / 190) ** 2 + 5 * (1 - min(1, abs(x) / 14))
    rings = [(1., 0, BRIGHT), (.975, 5, BRIGHT), (.865, 5, BRIGHT), (.845, 1, WOOD), (.6, 1, WOOD), (.3, 1, WOOD)]
    for y0, sign in ((0, 1), (-7, -1)):
        pts, f = [], []
        for k, lift, _ in rings:
            pts += [(x * k, rise(x * k, z * k) + y0 + (lift if sign > 0 else 0), z * k) for x, z in out]
        pts.append((0, rise(0, 0) + y0 + (1 if sign > 0 else 0), 0))
        for j in range(len(rings) - 1):
            f += [[j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i] for i in range(n)]
        f += [[(len(rings) - 1) * n + i, (len(rings) - 1) * n + (i + 1) % n, len(pts) - 1] for i in range(n)]
        base = len(verts)
        verts.extend(pts)
        stuff.extend([(BRIGHT if j < 3 else BLACK) if sign > 0 else WOOD for j in range(len(rings)) for _ in range(n)] + [BLACK if sign > 0 else WOOD])
        for q in f:
            for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3])) if len(q) == 4 else (q,):
                t = tuple(base + i for i in t)
                a, b, c = (np.array(verts[i]) for i in t)
                faces.append(t if (np.cross(b - a, c - a)[1] > 0) == (sign > 0) else t[::-1])
        if sign > 0:
            top_ = base
        else:
            for i in range(n):                              # the edge between front and back
                a, b, c, d = top_ + i, top_ + (i + 1) % n, base + (i + 1) % n, base + i
                mid = np.array(verts[a]) * (1, 0, 1)
                q = np.cross(np.array(verts[b]) - verts[a], np.array(verts[d]) - verts[a])
                faces.extend([(a, b, c), (a, c, d)] if q @ mid > 0 else [(a, c, b), (a, d, c)])
    for k in (0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22):
        x, z = out[k][0] * .92, out[k][1] * .92
        lathe((x, rise(x, z) + 4.5, z), (0, 1, 0), [(0, 4), (3, 3.2), (5, 0)], STEEL, 8)
    for z in (-52, 34):
        bar((-44, 6, z), (44, 6, z), 7, WOOD, None, 8, 1)
        for x in (-44, 44):
            bar((x, 4, z), (x, 46, z), 7, WOOD, None, 6)
    return machine('Shield', np.zeros(3), 1.)


def cape():
    """The cloak: an outer side of red cloth and a dark lining, bordered with fur that ends in tufts."""
    rng = np.random.default_rng(7)
    nu, nv = 76, 30
    tuft = lambda k: .5 + .5 * abs(sin(k * 1.9)) * abs(sin(k * .83 + 1)) + .25 * rng.random()
    jag = [tuft(i) for i in range(nu + 1)]
    fray = [[tuft(j + 40 * k) for j in range(nv + 1)] for k in (0, 1)]
    top, dark = [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            a = i / nu * 2 - 1
            hem = np.interp(abs(a), [0, .25, .5, .64, .66, .9, 1], [896, 878, 852, 850, 842, 852, 868]) + 13 * (jag[i] - .6)
            r = 296 + (hem - 296) * t
            half = np.interp(r, [296, 330, 400, 500, 600, 700, 800, 870], [96, 118, 134, 150, 168, 188, 206, 216])
            half = half + (4 * (fray[a > 0][j] - .5) if abs(a) > .99 else 0)
            back = np.interp(r, [296, 330, 360, 500, 600, 700, 800, 870], [-108, -118, -120, -137, -156, -178, -200, -210])
            rim_ = np.interp(r, [296, 330, 400, 500, 700, 870], [-72, -84, -92, -104, -118, -122])
            wave = .6 * cos(a * 4.6 * pi) + .4 * cos(a * 8.2 * pi + .7)
            z = back + (rim_ - back) * abs(a) ** 2.3 - 9 * wave * min(1, t * 2.5) * (1 - .4 * abs(a) ** 4)
            top.append((a * half, z, 988 - r))
            dark.append(.80 + .2 * -wave * min(1, t * 3))
    n = len(top)
    f = [(k, k + 1, k + nu + 2, k + nu + 1) for j in range(nv) for i in range(nu) for k in [j * (nu + 1) + i]]
    outer = [t for a, b, c, d in f for t in ((a, b, c), (a, c, d))]
    pts = [(x, -z, y) for x, z, y in top] + [(x, -z - (0 if i % (nu + 1) in (0, nu) or i >= n - nu - 1 else 3.2), y) for i, (x, z, y) in enumerate(top)]
    me = bpy.data.meshes.new('Cape')
    me.from_pydata(pts, [], outer + [(a + n, c + n, b + n) for a, b, c in outer])
    ob = bpy.data.objects.new('Cape', me)
    bpy.context.scene.collection.objects.link(ob)
    if me.polygons[0].normal.y < 0:
        me.flip_normals()
    me.shade_smooth()
    me.attributes.new('ao', 'FLOAT', 'POINT').data.foreach_set('value', np.clip(np.r_[dark, np.array(dark) * .8], .3, 1).astype(np.float32))
    me.attributes.new('stuff', 'FLOAT', 'POINT').data.foreach_set('value', np.r_[np.zeros(n), np.ones(n)].astype(np.float32))
    return ob


for piece, make in (('Sword', sword), ('Shield', shield), ('Cape', cape), ('Fist', lambda: grip('Fist', 9.5, False)), ('Hold', lambda: grip('Hold', 7.5, False))):
    if wanted(piece):
        make()
for ob in bpy.data.objects:
    if 'stuff' not in ob.data.attributes:
        at = ob.data.attributes.new('stuff', 'FLOAT', 'POINT')
        if ob.name in ('Fist', 'Hold'):                         # the gloves leave the fingers free
            at.data.foreach_set('value', [float(-v.co.y > 3) for v in ob.data.vertices])
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'KastriotiParts.blend'), compress=False)
print('done', clock(), {o.name: len(o.data.polygons) for o in bpy.data.objects})
