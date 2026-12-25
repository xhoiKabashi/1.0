"""The five men of Skuadra e Lirisë, stage 2: join the parts, unwrap them and paint them.

blender -b -P Art/Hero/UckPaint.py -- Leader       (or Rifleman, Veteran, Scout, Recon)

Reads   Library/Hero/Uck<name>Parts.blend, Art/Source/Uck-sheet.jpg and Art/Flag/al.svg
Writes  Library/Hero/Uck<name>.blend and Assets/StreamingAssets/Hero/Uck<name>{Albedo,Normal,Mask}.png

Art/Source/Uck-sheet.jpg shows each man only 200 pixels high. It is enlarged and laid on his face,
clothes and gear, from the front, the side and the back. The finer half is painted over it: eyes,
hairs, pores, weave and seams. Hands, hats and rifle are painted here in the colours of the sheet.
The leader has a picture of his own, Art/Source/Uck-Leader.png, 870 pixels high: `large`, `OWN` and
`own_clothes` are for such pictures, and little is painted over them.
The badges carry the eagle of the flag, as on the castle's defenders, and no letters: the game is
streamed. Keep it so.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path += [str(Path.cwd() / 'Art/Hero'), str(Path.cwd() / 'Art')]
import Sheet
Sheet.SIZE = 2048
from Soldier import *
from Kalashnikov import rifle_colours
from Flag import eagle

who = next(n for n in ('Leader', 'Rifleman', 'Veteran', 'Scout', 'Recon') if n in sys.argv)
name = 'Uck' + who
fighter = who != 'Rifleman'
large = who in ('Leader',)                  # he has a picture of his own, Art/Source/Uck-<name>.png, four times larger
SKIN = {'Leader': (.80, .575, .445), 'Rifleman': (.77, .60, .505), 'Veteran': (.70, .52, .43), 'Scout': (.73, .56, .465), 'Recon': (.66, .495, .39)}[who]
HAIR = {'Leader': (.13, .095, .075), 'Rifleman': (.25, .15, .09), 'Veteran': (.40, .385, .37), 'Scout': (.14, .10, .08), 'Recon': (.09, .07, .06)}[who]


# Where the sheet shows his face, in its pixels. From the front: the rows of the eyes, the nose, the mouth
# and the chin, the middle and half the width. From the side: the same rows, the brow and the ear.
DRAWN = {'Leader': ((95.5, 121., 134.5, 158.), 312., 36.2, (91.5, 116.5, 130., 151.), 770., 826.),
         'Rifleman': ((89., 95.4, 99., 104.2), 497., 9.1, (312.2, 317.5, 320.3, 326.), 483.8, 498.2),
         'Veteran': ((89.6, 95., 100.4, 104.8), 725.6, 9.7, (311.8, 317.5, 321.5, 327.2), 712., 727.),
         'Scout': ((89.4, 93.9, 99., 104.4), 955., 8.8, (311.5, 316.6, 321.5, 327.2), 940.8, 955.5),
         'Recon': ((88.8, 95.2, 98.4, 103.6), 1184., 9.3, (311.5, 317.2, 320.5, 326.6), 1169.5, 1184.8)}[who]


def page():
    """The model sheet as an array of colours."""
    img = bpy.data.images.load(str(root / 'Art/Source' / (f'Uck-{who}.png' if large else 'Uck-sheet.jpg')))
    w, h = img.size
    a = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[::-1, :, :3].copy()


def enlarged(sheet, left, right, top, bottom, big, sharp):
    """A piece of the sheet, enlarged, without page and outline: a function of column and row on the sheet."""
    rr, cc = np.mgrid[0:int((bottom - top) * big), 0:int((right - left) * big)].astype(np.float32) / big
    cut = cubic(sheet, (cc + left).ravel(), (rr + top).ravel()).reshape(rr.shape + (3,)).astype(np.float32)
    empty = np.median(sheet[:, :30].reshape(-1, 3), 0)
    cut = grown_out(cut, np.abs(cut - empty).max(2) > .16)
    soft = cut
    for d in (3, 3, 3, 3):                      # a little sharper than the enlargement
        soft = (soft + sum(np.roll(soft, k, a) for k in (d, -d) for a in (0, 1))) / 5
    cut = np.clip(cut + sharp * (cut - soft).mean(2, keepdims=True), 0, 1)
    return lambda u, v: cubic(cut, (np.clip(u, left + 1, right - 1) - left) * big, (np.clip(v, top + 1, bottom - 1) - top) * big)


def drawn_face():
    """The face on the sheet laid on the head."""
    front, mid, half, flank, brow_, ear_ = DRAWN
    out, k, unit = [], 3.6 if large else 1, 1.2 if large else 4.7
    for rows, left, right, u in ((front, mid - 22 * k, mid + 22 * k, mid + x * half / 42.5), (flank, brow_ - 8 * k, ear_ + 18 * k, brow_ + (66 - z) * (ear_ - brow_) / 73)):
        v = np.interp(row, [114 - 80, 114, 146.5, 159, 189, 189 + 40], [rows[0] - 80 / unit, *rows, rows[3] + 40 / unit])
        out.append(enlarged(SHEET, left, right, rows[0] - 22 * k, rows[0] + 28 * k, *((2, .15) if large else (8, .55)))(u, v))
    turned_ = ease(.50, .82, np.abs(nx)) * (1 - ease(44, 60, z))
    return mix(out[0], out[1], np.maximum(turned_, ease(12, 0, z))).astype(np.float32)


# The figures on the sheet: the middle column of each man, the ground in the three views, and the size of a pixel
COLUMN = {'Leader': 268., 'Rifleman': 497., 'Veteran': 726., 'Scout': 955., 'Recon': 1184.}[who]
GROUND = {'front': 273., 'side': 496., 'back': 720.}
PIXEL = 4.69
# His belt sits lower on the sheet and his legs are shorter: straps, neckline, pouches, belt, hem, straps on the
# thigh, knee and trousers, as the row on the model and on the sheet
ROWS = np.array([(186, 203), (239, 274), (306, 354), (383, 445), (397, 458), (423, 490), (546, 564), (628, 629), (676, 682), (739, 754), (858, 869), (988, 988)], float)
# The middle of an arm on the sheet, from the shoulder to the cuff: columns from his middle, rows above the ground, half the width
SLEEVE = np.array([(20., 151.8, 10.5), (29.8, 146., 9.7), (46.2, 134., 7.3), (58.2, 125.8, 6.8), (70.7, 116., 4.6)])


def drawn_clothes():
    """Clothes and gear from the three views of the sheet, and how well each place is seen there."""
    look = {k: enlarged(SHEET, COLUMN - 88, COLUMN + 88, g - 205, g + 3, 6, .9) for k, g in GROUND.items()}
    v = (988 - np.interp(row, *ROWS.T)) / PIXEL
    u = np.sign(x) * np.minimum(ax, np.where(row < 560, 111, 200)) * np.where(leg, 1.04, 1.) / PIXEL
    ahead_ = ease(-.12, .12, nz)
    flat = mix(look['back'](COLUMN - u, GROUND['back'] - v), look['front'](COLUMN + u, GROUND['front'] - v), ahead_)
    flank = look['side'](COLUMN - (z - 15) / PIXEL, GROUND['side'] - v)
    beside = ease(.55, .80, np.abs(nx)) * (leg & (row > 552))
    seen = np.where(beside > .5, 1, np.where(trunk & fighter & plain, ease(.22, .50, np.abs(nz)), ease(.04, .26, np.abs(nz))))
    flat = mix(flat, flank, beside)
    # An arm is unrolled: half around it lies in the front view and half in the back view.
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(SLEEVE[:, :2], axis=0).T))])
    at = np.clip(along, -12, cuff * .94) / cuff * way[-1]
    d = np.gradient(SLEEVE[:, :2], way, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    mx, my, half, dx, dy = (np.interp(at, way, k) + np.minimum(at, 0) * e for k, e in ((SLEEVE[:, 0], d[0, 0]), (SLEEVE[:, 1], d[0, 1]), (SLEEVE[:, 2], 0), (d[:, 0], 0), (d[:, 1], 0)))
    over = .86 * np.arctan2(across, np.abs(ahead)) / (np.pi / 2) * half
    su, sv = np.sign(x) * (mx - dy * over), my + dx * over
    sleeve_ = mix(look['back'](COLUMN - su, GROUND['back'] - sv), look['front'](COLUMN + su, GROUND['front'] - sv), ease(-6, 6, ahead))
    k = arm * ease(4, 34, along)
    return mix(flat, sleeve_, k).astype(np.float32), np.maximum(seen, k)


# The same for a picture of one man: pixels are about as large as the units of the model
OWN = {'Leader': dict(middle=dict(front=313., back=1365.), side=(700, 950), ground=900.,
                      rows=[(150, 765), (186, 742), (239, 682), (306, 614), (383, 540), (397, 530), (423, 502), (546, 438), (628, 385), (676, 337), (735, 255), (858, 128), (988, 0)],
                      sleeve=[(83, 694, 37), (125, 653, 34), (180, 603, 29), (234, 553, 22), (253, 535, 19)])}


def own_clothes():
    """Clothes and gear from a large picture. Every leg is fitted between its two outlines, on the model and on the picture."""
    o = OWN[who]
    base, mid = o['ground'], o['middle']
    look = {k: enlarged(SHEET, m - 300, m + 300, 20, base + 8, 1.5, .15) for k, m in mid.items()}
    look['side'] = enlarged(SHEET, *o['side'], 20, base + 8, 1.5, .15)
    figure = np.abs(SHEET - np.median(SHEET[:, :30].reshape(-1, 3), 0)).max(2) > .16
    rows = np.array(o['rows'], float)
    v = base - np.interp(row, *rows.T)
    # The trunk: wider on the model below the straps
    u = x * np.interp(row, [186, 290, 543], [.955, .86, .885])
    u = np.where(trunk & (row > 392) & (row < 470), np.sign(x) * np.minimum(np.abs(u), 80), u)
    u = np.where(holster, np.sign(x) * np.interp(ax, [111, 131], [108, 134]), u)
    v = np.where(holster, np.interp(row, [585, 697], [467, 576]), v)
    ub = u.copy()
    w = np.zeros(len(x))
    at = np.arange(552, 989, 12.)
    limits = {k: [] for k in ('model', 'front', 'back', 'z', 'side')}
    for r in at:
        near = leg & (np.abs(row - r) < 8)
        limits['model'].append(np.percentile(ax[near], (1, 99)))
        limits['z'].append(np.percentile(z[near], (99, 1)))
        line = int(min(base - np.interp(r, *rows.T), base - 6))
        middle = np.interp(r, [560, 730, 988], [0, -4, -6])
        for k, way in (('front', 1), ('back', -1)):
            on = [figure[line, int(mid[k] + (middle * way) + way * i)] for i in range(150)]
            out_ = max(i for i in range(150) if on[i])
            in_ = out_
            while in_ and (on[in_] or on[max(in_ - 2, 0)]):
                in_ -= 1
            limits[k].append((in_ + 1 if in_ else 0, out_ - 1))
        on = np.where(figure[line, o['side'][0]:o['side'][1]])[0] + o['side'][0]
        limits['side'].append((on[0] + 1, on[-1] - 1))
    even = lambda a: np.apply_along_axis(lambda k: np.convolve(np.pad(k, 1, 'edge'), (.25, .5, .25), 'valid'), 0, np.array(a, float))
    limits = {k: [np.interp(row, at, c) for c in even(a).T] for k, a in limits.items()}
    middle = np.interp(row, [560, 730, 988], [0, -4, -6])
    fit = lambda value, a, b: b[0] + np.clip((value - a[0]) / (a[1] - a[0]), 0, 1) * (b[1] - b[0])
    u = np.where(leg, np.sign(x) * fit(ax, limits['model'], limits['front']) + middle, u)
    ub = np.where(leg, np.sign(x) * fit(ax, limits['model'], limits['back']) + middle, ub)
    flat = mix(look['back'](mid['back'] - ub, v), look['front'](mid['front'] + u, v), ease(-.12, .12, nz))
    beside = ease(.60, .85, np.abs(nx)) * leg
    flat = mix(flat, look['side'](fit(z, limits['z'], limits['side']), v), beside)
    seen = np.where(beside > .5, 1, np.where(trunk, ease(.10, .34, np.abs(nz)), ease(.04, .26, np.abs(nz))))
    seen = seen * (1 - beside * (straps & (x < 0)))
    axis = np.array(o['sleeve'], float)
    way = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(axis[:, :2], axis=0).T))])
    s = np.clip(along, -12, cuff * .97) / cuff * way[-1]
    d = np.gradient(axis[:, :2], way, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    mx, my, half, dx, dy = (np.interp(s, way, k) for k in (*axis.T, *d.T))
    mx, my = mx + np.minimum(s, 0) * d[0, 0], my + np.minimum(s, 0) * d[0, 1]
    over = .93 * np.arctan2(across, np.abs(ahead)) / (np.pi / 2) * half
    su, sv = np.sign(x) * (mx - dy * over), base - my - dx * over
    sleeve_ = mix(look['back'](mid['back'] - su, sv), look['front'](mid['front'] + su, sv), ease(-6, 6, ahead))
    k = arm * ease(4, 34, along)
    return mix(flat, sleeve_, k).astype(np.float32), np.maximum(seen, k)


SHEET = page()


def rise(height, d=.25):
    """How a height, a function of (x, row, z), slopes along the surface: relief for finish()."""
    h = height(x, row, z)
    return np.stack([height(x + d, row, z) - h, h - height(x, row, z + d), height(x, row - d, z) - h], 1).astype(np.float32) / d


def bird(u, v):
    """Is the point inside the eagle of the flag, in a circle of radius 1?"""
    out = np.zeros(len(u), bool)
    for outline, holes in eagle(Path.cwd()):
        for k, loop in enumerate([outline, *holes]):
            odd = np.zeros(len(u), bool)
            for (x0, y0), (x1, y1) in zip(loop, loop[1:] + loop[:1]):
                if y0 != y1:
                    odd ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
            mine = odd if k == 0 else mine & ~odd
        out |= mine
    return out


W, E = ARMS['Uck'][-1], ARMS['Uck'][ELBOW]
pieces = (('Vest', 8, 1.15), ('Gear', 5, .9), ('Rifle', 4, 1.6)) + ((('Holster', 9, .9),) if fighter else ())
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
crisp(me, 4)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, gun, belt, vest, holster = (t.part == i for i in (0, 1, 2, 4, 5, 8, 9))
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 318, 350, 400, 430], [112, 112, 106, 108, 120, 170]))
trunk = cloth & ~arm & (row < 556)
leg = cloth & ~arm & ~trunk
boot = leg & (row > 859)
limb = Limb('Uck')
along, across, ahead, rad, *_ = limb.at(ax, y, z)
bend, cuff, around = limb.s[ELBOW], limb.s[-2], np.arctan2(ahead, across)

# ----------------------------------------------------------------------- cloth
P = t.P + 9 * np.stack([noise(t.P + d, .035) for d in (0., 40., 80.)], 1)
blob = lambda f, d: noise(P * np.array([1, 1, 1.7]) + d, f) * .72 + noise(P * np.array([1, 1, 1.5]) + d, f * 2.6) * .28


def camouflage():
    c = t.tone(.50, .48, .33, .22)
    c = put(c, t.tone(.33, .355, .22, .25), blob(.030, 11) > .50)
    c = put(c, t.tone(.355, .265, .18, .25), blob(.033, 200) > .56)
    return put(c, t.tone(.155, .165, .115, .3), blob(.040, 400) > .635)


camo, sage = camouflage() * np.array([.86, .84, .82], np.float32), t.tone(.435, .455, .335, .26)
if large:
    sage = t.tone(.46, .435, .305, .2)
plain = who in ('Leader', 'Scout')
shirt = sage if plain else camo
col = np.where((trunk | arm)[:, None], shirt, camo)
seam = lambda k, c=.62: np.where(k[:, None], col * c, col)
front = nz > .15
col = seam(trunk & front & (np.abs(x + 7) < 1.1) & (row > 210))
u = ax - 55
col = seam(trunk & front & ((np.abs(np.abs(u) - 24) < 1) & (row > 261) & (row < 330) | (np.abs(row - 282 + np.abs(u) * .16) < 1.1) & (np.abs(u) < 25) | (np.abs(row - 330) < 1) & (np.abs(u) < 25)))
u = ax - 68 - (row - 480) * .10
col = seam(trunk & front & ((np.abs(np.abs(u) - 31) < 1.1) & (row > 439) & (row < 527) | (np.abs(row - 462 + u * .16) < 1.2) & (np.abs(u) < 32)))
col = seam(leg & (ax > 84) & (np.abs(nx) > .4) & ((np.abs(row - 655) < 1.3) | (np.abs(row - 707) < 1.2)) & (z > -34) & (z < 28))
col = seam((trunk & (np.abs(row - 543) < .9)) | leg & (np.abs(row - 845) < 1.3))
# The sleeves: light on the folds, the seam below the shoulder and behind the arm, two stitches and a button on the cuff
fold = folds(along, around, bend, cuff) * arm
col = col * (1 + .085 * fold)[:, None]
wide_ = np.hypot(across, ahead)
sleeve = arm & (along > 14)
col = seam(sleeve & (np.abs(along - 22 + 5 * np.cos(around)) < .8), .68)
col = seam(sleeve & (np.abs(np.arctan2(np.sin(around - 2.75), np.cos(around - 2.75))) * wide_ < .7) & (along < cuff - 24), .70)
col = seam(sleeve & (np.abs(along - cuff + 23.5) < 1.1), .50)
col = seam(sleeve & ((np.abs(along - cuff + 20) < .45) | (np.abs(along - cuff + 3) < .45)) & (np.sin(around * wide_ * 1.6) > -.3), .72)
col = seam(sleeve & (np.hypot(along - cuff + 11, (np.arctan2(np.sin(around - 1.9), np.cos(around - 1.9))) * wide_) < 2.6), .42)
web = t.tone(.17, .175, .17, .35) * (.88 + .18 * (np.sin(row * 2.2) > 0))[:, None]
black = t.tone(.205, .212, .205, .4)
olive = t.tone(.345, .335, .215, .35)
kit = black if fighter else olive
col = put(col, (web if fighter else olive * .9), trunk & (np.abs(row - 409) < 14))
if fighter:
    pads = leg & (nz > .05) & (((ax - 63) / 41) ** 2 + ((row - 738) / 48) ** 2 < 1.02)
    straps = leg & ((np.abs(row - 716) < 6.5) | (np.abs(row - 762) < 6.5))
    slant = row - .22 * x
    straps |= leg & (x < 0) & ((np.abs(slant - 642) < 8.5) | (np.abs(slant - 690) < 8.5))
    col = put(col, web, straps)
    col = put(col, t.tone(.205, .21, .215, .3) * (.9 + .2 * ease(20, 45, np.hypot(ax - 63, row - 738)))[:, None], pads)
hide = t.tone(.105, .10, .10, .4) if who == 'Rifleman' else t.tone(.285, .215, .16, .45)
col = put(col, hide, boot)
col = put(col, hide * .55, boot & (nz > .3) & (np.abs(ax - 66) < 12) & (np.sin(row * .55) < -.2) & (row < 925))
col = put(col, t.tone(.085, .08, .075), leg & (row > 975))
throat = cloth & (row < 236) & (np.hypot(ax, z + 3) < 40.5)
undershirt = throat & (row > 192)
skin = t.tone(*SKIN, .16)
col = put(col, skin * .84, throat)
col = put(col, t.tone(.16, .17, .13), undershirt)

# The badge on the arms: red with a black edge and the black eagle
u, v = ahead / 18., (69 - along) / 21.
badge = arm & (across > 2) & (np.abs(u) < 1) & (np.abs(v) < 1 - .16 * np.abs(u) * (v < 0))
red = t.tone(.66, .085, .085, .2)
col = put(col, t.tone(.08, .07, .07), badge)
inside = badge & (np.abs(u) < .86) & (np.abs(v) < .86)
col = put(col, red, inside)
k = inside.copy()
k[k] = bird(u[k] * 18 / 14.5, v[k] * 21 / 14.5)
col = put(col, t.tone(.05, .045, .05), k)

# ------------------------------------------------------------------------ gear
webbing = kit * (.90 + .16 * (np.sin(row * .74) > .2) * (nz < 0))[:, None]
col = put(col, webbing, vest | belt | holster)
if who == 'Veteran':
    col = put(col, t.tone(.22, .23, .23) * .8, vest & (np.abs(x) < 3) & (nz > .3) & (row < 388))
# The drawing over all of this, where it shows the place; the badges, the throat and the soles stay painted
drawn, seen = own_clothes() if large else drawn_clothes()
worn = (cloth | vest | belt | holster) & ~throat & ~undershirt & ~(leg & (row > 972))
red_ = arm * ease(*((1.10, 1.20) if plain and not large else (1.30, 1.42)), drawn[:, 0] / np.maximum(drawn[:, 1], .02))     # badges, and the scout's bare wrists
drawn = mix(drawn, shirt * .95, red_)
seen = np.where(vest | belt | holster, seen * .92, seen) * worn * ~badge
if plain:                                   # page and wrist, blurred into his cuffs, are less green than the shirt
    seen *= 1 - arm * ease(.80, .90, drawn[:, 2] / np.maximum(drawn[:, 1], .02))
seen *= 1 - ease(*((.52, .64) if plain else (.70, .80)), drawn.min(1)) * (belt | holster | arm)   # the page beside him
if fighter and not large:                   # his pouches are black: what is light there is his shirt
    seen *= np.where(belt | holster, 1 - ease(.28, .36, drawn.max(1)), 1)
seen *= np.where(trunk & (ax < 66), ease(*((168, 180) if large else (204, 226)), row), 1)               # his chin hides the collar on the sheet
if plain and not large:                     # from behind, the sheet shows the shirt below the belt as camouflage by mistake
    seen *= np.where(trunk & (row > 420), ease(-.1, .25, nz), 1)
hang = noise(t.P * np.array([1, 1, .18]) + 5, .075)                         # where nothing is drawn the cloth hangs in soft folds
col = np.where((cloth & worn & ~boot)[:, None], col * (.80 + .36 * hang)[:, None], col)
if not plain:
    col = mix(col, t.tone(.33, .335, .225), .55 * trunk * (row < 226))
under = col.copy()
col = mix(col, drawn * (1.0 + .20 * t.AO)[:, None], seen)
# The finer half again: seams, folds and weave are sharper than the pixels of the sheet
fine_ = np.clip((under / np.maximum(shirt, .02)).mean(1), .55, 1.1)
col = np.where((arm | trunk)[:, None] & worn[:, None], col * (1 - (0 if large else .55) * seen * (1 - fine_))[:, None], col)
weave = .5 + .25 * np.sin(t.P[:, 0] * 5.2 + t.P[:, 1] * 5.2) + .25 * np.sin(t.P[:, 2] * 5.2)
col = np.where(worn[:, None], col * (.95 + .07 * weave + .05 * (noise(t.P, .9) - .5))[:, None], col)
gloved = hand & (who in ('Scout', 'Recon'))
_, bare = fists(t, hand, 'Uck', shirt * .55)
wrist = np.array([W[0], Y(W[1]), W[2]], float)
d = wrist - np.array([E[0], Y(E[1]), E[2]])
far = (np.stack([ax, y, z], 1) - wrist) @ (d / np.linalg.norm(d))
# Skin: darker between the fingers, redder on the knuckles and the tips, veins and spots on the back
pits = 1 - ease(.35, .9, t.AO)
flush = ease(.45, .75, noise(t.P, .13))
fist = t.tone(*(np.array(SKIN) * (.95, 1.0, 1.05)), .20) * (1 - pits[:, None] * np.array([.42, .56, .60]))
fist = mix(fist, fist * np.array([1.02, .92, .90]), .7 * flush)
fist = mix(fist, fist * np.array([.90, .93, .95]), .8 * ease(.55, .62, noise(t.P * np.array([1, 1, .5]) + 70, .16)) * (far < 40))
fist = mix(fist, fist * np.array([1., .84, .80]), .8 * np.clip(-t.raw, 0, 1) * hand)
fist = mix(fist, fist * .66, .55 * ease(.35, .9, -t.raw) * ease(.75, .95, np.sin(far * 2.1 + 2 * noise(t.P, .2))) * hand)
fist = mix(fist, fist * .92, .5 * ease(.60, .75, noise(t.P * np.array([1, 1, 1.]) + 31, .55)))
rim, nail = hand & (t.raw > .36), hand & (t.raw > .52)
fist = put(put(fist, fist * .84, rim), t.tone(*(np.array(SKIN) * (1.10, 1.12, 1.12)), .08), nail)
col = put(col, np.where(bare[:, None], fist, shirt * .45), hand)
if gloved.any():
    glove = bare & ((far < 58) | (who == 'Scout'))          # the other one has cut off the fingers
    col = put(col, t.tone(.12, .125, .12, .5) * (.55 + .45 * t.AO)[:, None], glove)
    bare &= ~glove
col = put(col, rifle_colours(t.P, t.AO, t.stuff, t.blot), gun)

# ------------------------------------------------------------------------ face
slant = {'Scout': (.45, 21), 'Recon': (.30, 11)}.get(who, (.16, 0))        # SLANT in UckSculpt.py
tilt = row + slant[0] * z - slant[1]
oval = lambda a, b, c=0: ((ax / a) ** 2.1 + (np.abs(z - c) / b) ** 2.1) ** (1 / 2.1)
face = head & (nz > -.35) & (z > 4)
age = {'Leader': .7, 'Rifleman': .1, 'Veteran': 1.25, 'Scout': .35, 'Recon': .5}[who]
soft = lambda px, r, w, h: np.exp(-((ax - px) / w) ** 2 - ((row - r) / h) ** 2) * face
rough = lambda f, a=0.: noise(t.P + a, f)


def strands(at, lie, f=1.):
    """Hair: fine lines that wave a little, across the direction they lie in, between 0 and 1."""
    return np.clip(.5 + .20 * np.sin(at * 3.1 * f + 11 * rough(.10) + lie * .1) + .20 * np.sin(at * 7.3 * f + 15 * rough(.16, 9.) + lie * .25) + 1.1 * (rough(.45, 5.) - .5) + .5 * (rough(1.2, 25.) - .5), 0, 1)


# The drawing gives light, colour and likeness; what follows is finer than its pixels
true_row, row = row, lower_face(row)
faint = .12 if large else 1.                # a large picture needs less help
c = drawn_face()
# The game adds its own light: take half of the drawn light and shadow out of the skin, not out of the hair
light = c @ np.array([.3, .59, .11], np.float32)
tan = np.array(SKIN, np.float32) @ np.array([.3, .59, .11], np.float32)
bare_ = ease(.24, .40, light) if who in ('Leader', 'Veteran') else ease(.10, .24, light)
c = c * (1 + bare_ * ((tan / np.maximum(light, .05)) ** (.30 if large else .55) - 1))[:, None]
c = mix(c, light[:, None] ** .45 * tan ** .55 * np.array(SKIN) / tan, (.12 if large else .35) * bare_)
c = c * (1 - pits[:, None] * np.array([.10, .16, .18]))
c = c * (.965 + .07 * rough(.42, 60.))[:, None] * (.97 + .06 * rough(1.3, 7.))[:, None]
c = mix(c, c.mean(1, keepdims=True) * np.array(SKIN) / np.mean(SKIN), .45 * faint * (1 - ease(136, 146, row)) * (1 - ease(.5, .8, noise(t.P, .02))))      # one skin above the beard
c = mix(c, skin * .95, .75 * faint * soft(0, 134, 9, 6.5))
if who == 'Scout':                          # the shadow of his nose is drawn brown and wide: skin with a trace of beard instead
    c = mix(c, skin * np.array([1.0, .93, .90]), .80 * np.exp(-(ax / 22) ** 2 - ((row - 149) / 11) ** 4) * face)
c = mix(c, skin * .86, head * ease(183, 192, row))
crease = lambda v, w: np.exp(-(v / w) ** 2)
lines = crease(ax - np.interp(row, [136, 142, 150, 160], [13.4, 16.8, 21, 23]), .9) * band(row, 138, 157, 3) * (.25 + .5 * age)
lines = lines + age * .38 * crease((np.sin((row - .006 * ax ** 2) * .85 + 1.3 * rough(.06))) - 1, .10) * band(row, 78, 96, 2) * (ax < 27)
lines = lines + age * .5 * crease(ax - 3.4 - .06 * (row - 103), .6) * band(row, 98, 107, 2)
for up in (-3.2, 0, 3.2):
    lines = lines + age * .35 * crease(row - 114.5 - up - (ax - 29) * up * .13, .5) * band(ax, 30.5, 36.5, 1)
lines = lines + (.18 + .25 * age) * crease(row - 121.5 - .02 * (ax - 18) ** 2 * -1, .9) * band(ax, 9, 27, 2)
lines = np.clip(lines, 0, 1) * face
c = c * (1 - .6 * faint * lines[:, None] * np.array([.30, .42, .46]))
stubble = {'Leader': .1, 'Rifleman': .03, 'Veteran': .22, 'Scout': .26, 'Recon': .18}[who]
jaw = np.clip(ease(138, 150, row + .30 * np.maximum(26 - z, 0)) * (1 - ease(182, 198, row)) * ease(-6, 6, z) + 0., 0, 1) * (1 - .8 * soft(0, 154, 13, 5)) * (1 - .45 * soft(25, 150, 10, 9))
c = mix(c, np.array(HAIR, np.float32) * 1.25, head * jaw * stubble * (.55 + .9 * ease(.45, .7, rough(1.1))))
shade_ = np.array(HAIR, np.float32) * (1.15 if who != 'Veteran' else 1.05)
tuft = lambda k: shade_ * (.50 + 1.0 * k)[:, None]
# The mouth: the upper lip in shade, the lower one lighter, a dark line between them
lips = face * (1 - ease(11.5, 14.5, ax)) * ease(147.8, 149.4, row + .10 * ax - .9 * crease(ax, 2)) * (1 - ease(157.4, 159.6, row + .012 * ax ** 2))
c = mix(c, t.tone(*(np.array(SKIN) * (.88, .70, .68)), .15) * np.where(row < 152.6, .88, 1.04)[:, None], .30 * faint * lips)
c = c * (1 - .50 * faint * crease(row - 152.5 - .001 * ax ** 2, .75) * (1 - ease(12.5, 15.5, ax)) * face)[:, None]
c = c * (1 - .70 * faint * np.exp(-((ax - 6.6) / 2.9) ** 4 - ((row - 141.3) / 1.7) ** 4) * face * (nu < .1))[:, None]        # nostrils
hairs = np.zeros(len(x))                    # where hair lies, and how it rises
if who == 'Leader':
    line = np.interp(z, [-10, 4, 20, 40, 56, 66], [190, 124, 139, 144, 144, 145])
    k = strands(np.arctan2(x, z - 5) * 40, row)
    grown = ease(-3.5, 4.5, row - line + 7 * (rough(.6) - .5)) * (1 - ease(184, 194, row)) * ease(-10, -1, z) * (1 - lips) * head
    c = mix(c, tuft(k) * (1 - .25 * soft(0, 166, 12, 4))[:, None], .60 * faint * grown)
    hairs = np.maximum(hairs, faint * grown * k)
if who in ('Leader', 'Veteran'):
    k = strands(ax * .55 + row * .8, ax)
    middle = np.interp(ax, [0, 9, 17, 22], [145.4, 146.8, 150.5, 157])
    grown = face * (z > 46) * (1 - ease(2.6, 4.8, np.abs(row - middle) + 2.6 * (rough(.8) - .5))) * (1 - ease(20.5, 23.5, ax))
    c = mix(c, tuft(k) * (.8 if who == 'Veteran' else 1.), .65 * faint * grown)
    hairs = np.maximum(hairs, faint * grown * k)
# Brows: short hairs, dense in the middle and thin at both ends
k = strands(ax * .9 + row * .75, ax, .8)
brow = np.interp(ax, [5, 12, 21, 28, 34], [104.6, 102.6, 100.4, 101.2, 104.8])
grown = face * (z > 26) * (1 - ease(1.1, 3.0, np.abs(row - brow) + 1.7 * (rough(.9) - .5) + .05 * np.abs(ax - 15))) * band(ax, 6.5, 31.5, 2.2)
c = mix(c, tuft(k) * (.55 if who == 'Veteran' else .9), .62 * faint * grown)
hairs = np.maximum(hairs, faint * grown * k)
row = true_row
# The eyes: the sculpt leaves the ball open between the lids
EX, ER, EZ, R = 18.2, 114., 48.6, 10.6
out = np.sqrt((ax - EX) ** 2 + (row - ER) ** 2 + (z - EZ) ** 2)
eye = head & (out < R + .55) & (z > EZ + 3) & (np.abs(ax - EX) < 10.2) & (np.abs(row - ER) < 5)
white = t.tone(.54, .49, .45, .08) * (1 - .30 * ease(5, 10, np.abs(ax - EX)) - .34 * ease(112.6, 109.8, row))[:, None]
look = np.hypot(ax - EX + .2, row - ER + .4)
iris = {'Leader': (.20, .125, .075), 'Rifleman': (.27, .33, .34), 'Veteran': (.25, .29, .30), 'Scout': (.23, .15, .085), 'Recon': (.17, .11, .07)}[who]
ball_ = mix(white, np.array(iris, np.float32) * (.75 + .5 * ease(1.5, 3.6, look))[:, None], 1 - ease(3.4, 4.0, look))
ball_ = mix(ball_, np.array([.10, .07, .06], np.float32) * np.ones((len(x), 1), np.float32), .65 * band(look, 3.2, 3.9, .3))
ball_ = mix(ball_, np.array([.02, .02, .02], np.float32) * np.ones((len(x), 1), np.float32), 1 - ease(1.5, 2.0, look))
ball_ = np.where((np.hypot(x - np.sign(x) * EX - 1.3, row - ER + 1.8) < .75)[:, None], .92, ball_)
c = put(c, ball_, eye)
g_ = np.clip(1 - ((ax - EX) / 10.2) ** 2, 0, 1)
open_ = {'Leader': .92, 'Rifleman': 1.06, 'Veteran': .86, 'Scout': .98, 'Recon': .95}[who]
upper, lower = ER + .4 - .08 * (ax - EX) - 2.9 * g_ ** .8 * open_, ER + .4 + 1.8 * g_ * open_
lid = face & ~eye & (z > EZ - 4) & (np.abs(ax - EX) < 11)
c = c * (1 - .72 * crease(row - upper + .5, .85) * lid - .28 * crease(row - lower - .4, .7) * lid - .22 * crease(row - upper + 3.6, .8) * lid)[:, None]
c = mix(c, c * np.array([1., .76, .72]), .6 * crease(row - lower - .9, 1.) * lid)
# The hair ends in an uneven line, thin at its edge
edge = np.interp(row, [90, 104, 118, 130, 150], [33, 28, 9, -10, -18])
ear = (ax > 38.8) & (np.abs(z + 9) < 17) & (np.abs(row - 126) < 17) & (who != 'Scout')
k = strands(z * .9 + row * .25, row)
grown = head * ease(-1.5, 3.2, edge - z + 6 * (rough(.7) - .5)) * (row > 70) * (1 - ease(143, 150, row + 5 * (rough(.6) - .5))) * ~ear
c = mix(c, c.mean(1, keepdims=True) * np.array(SKIN) / np.mean(SKIN), .7 * ear)
c = mix(c, tuft(k), (.55 if large else .90) * grown)
hairs = np.maximum(hairs, grown * k)

# ---------------------------------------------------------------------- headgear
if who in ('Leader', 'Veteran'):
    band_ = (np.abs(tilt - 95) < 9) & (oval(46.5, 58, 2) > .955)
    lean = np.radians(-15)
    px, py = (x + 16) * np.cos(lean) + (row - 77) * np.sin(lean), (row - 77) * np.cos(lean) - (x + 16) * np.sin(lean)
    hat = band_ | (tilt < 87) | (np.sqrt((px / 58) ** 2 + (z / 68) ** 2 + (py / 18) ** 2) < 1.14) & (tilt < 96)
    felt = t.tone(.105, .108, .115, .3) if who == 'Leader' else t.tone(.50, .065, .075, .3)
    felt = put(felt, t.tone(.07, .065, .065), band_ & (tilt > 88))
    u, v = (x - 19) / 10.5, (77 - row) / 12.
    disc = hat & (nz > .2) & (z > 44) & (np.hypot(u, v) < 1)
    felt = put(felt, t.tone(.70, .56, .27) if who == 'Veteran' else red, disc)
    disc &= np.hypot(u, v) < .84
    felt = put(felt, red, disc)
    disc[disc] = bird(u[disc] / .78, v[disc] * 12 / 10.5 / .78)
    felt = put(felt, t.tone(.05, .045, .05), disc)
elif who == 'Rifleman':
    q = np.sqrt((x / 45) ** 2 + ((z - 32) / 63) ** 2)
    peak = (z > 33) & (q > .78) & (np.abs(row - 91.5 - .20 * (z - 55) - .006 * x ** 2) < 5) & (oval(47.5, 58.5, 1) > .96)
    hat = (tilt < 104) & (oval(47.5, 58.5, 1) > .955) | (tilt < 80) | peak | (z > 20) & (row < 97)
    cap_ = t.tone(.375, .385, .265, .35)
    felt = np.where((np.abs(tilt - 87.5) < .9)[:, None], cap_ * .6, cap_)
    felt = put(felt, cap_ * .5, peak & (nu < -.3))
elif who == 'Scout':
    hat = (tilt < 81) | (tilt < 103.5) & (oval(50.5, 62) > .93)
    felt = t.tone(.125, .13, .135, .3) * (.86 + .22 * np.sin(np.arctan2(x, z) * 44))[:, None]
else:
    hat = (tilt < 103.5) & (np.sqrt((x / 47) ** 2 + ((z - 1) / 58.5) ** 2 + ((row - 92) / 46) ** 2) > .95) | (z < -53) & (row > 116) & (row < 184) & (np.hypot(ax - 11, z + 66) < 24)
    felt = t.tone(.205, .215, .20, .3) * (.93 + .07 * np.sin(tilt * .5 + ax * .05))[:, None]
hat &= head
col = put(col, put(c, felt, hat), head)
print('painted', clock())

# --------------------------------------------------------------------- materials
flesh = bare | (throat & ~undershirt) | (head & ~hat)
hairy = ease(.05, .3, hairs) * (head & ~hat)
gloss = np.where(boot, .42, np.where(vest | belt | holster, .20, .10)) + flesh * (.17 + .10 * soft(0, 134, 9, 8) + .06 * soft(0, 88, 24, 10) - .10 * hairy + .12 * lips)
if fighter:
    gloss = np.where(pads, .42, gloss)
gloss = np.where(eye & head, .78, np.where(gun, np.where(t.stuff == 1, .46, .60), gloss))
metal = np.where(gun & ((t.stuff == 0) | (t.stuff == 3)), .8, 0.)
gain = np.where(flesh, 1.10, np.where(gun & (t.stuff == 0), 2.6, 1.0))
fine = np.where(gun, .05, np.where(boot, .15, np.where(flesh, .16, .34)))
fine = np.where(eye & head, 0, fine)


# Relief of what the mesh is too coarse for: hairs, wrinkles, pores, and the folds of thin cloth
def slope(value, d=.35):
    """A painted value has no formula: compare each texel with its neighbours on the picture."""
    img = np.zeros(t.hit.shape, np.float32)
    img[t.hit] = value
    at = np.zeros(t.hit.shape + (3,), np.float32)
    at[t.hit] = t.P
    out = np.zeros((len(value), 3), np.float32)
    for a in (0, 1):
        dv, dp = np.roll(img, -1, a) - np.roll(img, 1, a), np.roll(at, -1, a) - np.roll(at, 1, a)
        both = np.roll(t.hit, -1, a) & np.roll(t.hit, 1, a) & (np.abs(dp).sum(-1) < 6)
        out += ((dv * both)[..., None] * dp / np.maximum((dp ** 2).sum(-1), 1e-3)[..., None])[t.hit]
    return out


skin_ = head & ~hat & ~eye
tilt_ = slope(.55 * hairs * skin_ - .55 * lines * skin_ - .22 * ease(.55, .8, rough(1.5, 13.)) * (skin_ | bare))
tilt_ += rise(lambda x, r, z: .55 * noise(np.stack([x, -z, FLOOR - r], 1) * np.array([1, 1, .6]) + 17, .085) * 3) * ((cloth & ~boot & ~throat) * .35)[:, None]
tilt_ += slope(.45 * fold)
ink = col @ np.array([.3, .59, .11], np.float32)
tilt_ += slope((1.6 if large else 3.2) * ink * worn) * (seen * np.where(plain & (trunk | arm) | vest | belt | holster | boot, 1., .35))[:, None]
finish(name, t, col, np.clip(tilt_, -.8, .8), metal, gloss, gain, fine)
