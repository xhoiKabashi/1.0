"""The defenders on the castle, stage 2: join the parts, unwrap them and lay the model sheets on them.

blender -b -P Art/Hero/WallPaint.py -- Archer      (or Rifleman; from the project root)

Reads   Library/Hero/<name>Parts.blend and Art/Source/<name>-sheet.jpg
Writes  Library/Hero/<name>.blend and Assets/StreamingAssets/Hero/<name>{Albedo,Normal,Mask}.png

What the sheets do not show is painted here: the sides under his arms, the cloth behind his gear,
the felt cap, whose white is lost on the white page, his hands, the feathers and the bow.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
import WallSculpt as made
from WallSculpt import BONE, CORD, RED_, FACE, RIM, GUN, PISTOL, WRIST, bore

name = 'Rifleman' if 'Rifleman' in sys.argv else 'Archer'
archer = name == 'Archer'
SKIN = (.80, .575, .44) if archer else (.77, .53, .405)
HAIR = (.17, .12, .095)

W, E = ARMS[name][-1], ARMS[name][ELBOW]
pieces = [('Gear', 5, 1.1), ('Badge', 8, 1.5)]
pieces += [('Pauldron', 10, 1.1), ('Quiver', 9, 1.), ('Arrows', 11, .8), ('Bow', 4, 1.1), ('Cord', 12, .4), ('Shaft', 13, .7)] if archer else [('Pistol', 14, 1.5), ('Rifle', 4, 1.2)]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
for k in (4, 8, 11, 12, 13, 14):
    crisp(me, k)


def ground(page):
    """The light on the floor between the rifleman's boots is no part of him."""
    pale = (page.min(2) > .72) & (np.arange(len(page))[:, None] > 668)
    page[pale] = (.30, .22, .16)


flat, _ = views(name, GROUND[name], VIEWS[name], 1.5, None if archer else ground, -1)
sheet = bpy.data.images[f'{name}-sheet.jpg']
w_, h_ = sheet.size
page = np.empty(w_ * h_ * 4, np.float32)
sheet.pixels.foreach_get(page)
page = page.reshape(h_, w_, 4)[::-1, :, :3].copy()

t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
part = lambda *k: np.isin(t.part, k)
cloth, head, hand, gear, badge_, plates, quiver, arrows, cord, shaft, pistol = (part(k) for k in (0, 1, 2, 5, 8, 10, 9, 11, 12, 13, 14))
weapon = part(4)
low = np.interp(row, *made.SHIFT[name])                 # the row of the same place on the archer
limb = Limb(name)
along, across, ahead, rad, cx, cy, n_ = limb.at(ax, y, z)
at = lambda q: np.interp(q, limb.p[:, 0], limb.s)
arm = cloth & (row < 500) & (ax > np.interp(row, [196, 215, 240, 318, 350, 400, 430], [101, 107, 110, 111, 112, 122, 170]))
throat = cloth & (row < 300) & (np.hypot(ax, z) < 34.5)
trunk = cloth & ~arm & (low < 491)
leg = cloth & ~arm & ~trunk
boot = leg & (low > 765)
cuff = at(188 if archer else 204)

# ---------------------------------------------------------------------- project
fx = np.where(leg, np.sign(x) * np.clip(ax, np.interp(low, [585, 620, 650, 700, 740, 764, 800, 850, 900, 988], [2, 12, 20, 31, 42, 51, 53, 61, 69, 70]),
                                        np.interp(low, [500, 560, 600, 650, 700, 764, 800, 850, 900, 940, 965], [98, 110, 114, 115, 111, 117, 116, 112, 111, 112, 138])), x)
fx = np.where(trunk, np.clip(x, -94, 94), fx)
fx = np.where(head, np.clip(x, -37, 37), fx)
# The end of the sash, the pistol and the pouches hide his left thigh: the right one is drawn, so take that
thigh = leg & (low < 640)
fx = np.where(thigh & (nz > 0), -np.abs(fx), fx)
fx, fr, _ = unrolled(t, name, arm, fx, row.copy())
fr = np.where(arm, fr, np.minimum(fr, 978))
outer = nx * np.sign(x)
side_ = ease(.50, .80, np.abs(nx)) * 30
ws = np.where(leg & (outer > 0), side_, 0)
ws = np.where(head & (row < 200), ease(.50, .82, np.abs(nx)) * (1 - ease(52, 64, z)) * 30 + 30 * ease(16, 4, z) * (nz > -.6), ws)
ws = np.where(plates, ease(.1, .4, nx) * 30, ws)
ws = np.where(quiver, ease(.6, .85, nx) * 30, ws)
view = Projection(t, flat, fx, fr, ws)
col = view.col
drawn = np.ones(len(x))                                 # how much of the drawing stays

fall_ = (.93 + .14 * noise(t.P * np.array([1, 1, .2]) + 5, .07))[:, None]
wool = t.tone(*((.875, .84, .755) if archer else (.85, .80, .715)), .08) * fall_
linen = t.tone(.855, .81, .715, .08) * fall_
hide = t.tone(.42, .27, .18, .35)
dark = t.tone(.185, .175, .17, .3)
red = t.tone(.52, .145, .13, .3)
vest = wool if archer else t.tone(.36, .10, .115, .28)
skin = t.tone(*SKIN, .14)
turned_ = 1 - ease(.30, .55, np.abs(nz))


def hide_at(k, own, amount=1.):
    """Paint own over the drawing at the places k."""
    global col, drawn
    k = np.clip(k * amount, 0, 1).astype(np.float32)
    col, drawn = mix(col, own, k), drawn * (1 - k)


# The sides of his chest, under the arms
girth = low + made.girdle(x, z)
own = vest.copy()
own = put(own, dark, (np.abs(low - 395) < 7) | (np.abs(np.abs(z + 14) - 38) < 4) & (low < 330))
own = put(own, linen, (low > 401) & (girth < 409))
own = put(own, red * (.80 + .25 * np.sin(girth * .5 + z * .05))[:, None], girth >= 409)
bent = (434, 467) if archer else (441, 470)
own = put(own, hide * (1 - .4 * (np.minimum(np.abs(girth - bent[0] - 1), np.abs(girth - bent[1] + 1)) < 1.6))[:, None], (girth > bent[0]) & (girth < bent[1]))
if archer:
    d, *_ = made.line(-np.abs(x), low, (76, 196), (-108, 386))
    own = put(own, hide, (low > 350) & (low < 390) & (np.abs(low - 374 - .10 * z) < 11))
else:
    k = (np.abs(low - 377) < 14) & (low < 396)
    shells = .5 + .5 * np.sin(z * 2 * pi / 9.4)
    own = put(own, mix(hide * .6, t.tone(.62, .47, .24), ease(.35, .6, shells) * (np.abs(low - 377) < 11)), k)
hide_at(trunk & ~throat, own, np.maximum(turned_ * ease(56, 74, ax), ease(83, 92, ax)))
nape = trunk & (nz < .3) & (low < 200) & (np.hypot(ax, z + 4) < 47)
hide_at(nape, linen, .8)
if archer:                                              # the quiver covers his back
    behind = trunk & (nz < 0) & (np.abs(made.line(x, low, (24, 412), (-70, 228))[0]) < 46) & (low < 440)
    hide_at(behind, own)
    strap = trunk & (nz < 0) & (made.line(x, low, (108, 372), (-66, 196))[0] < 11.5) & behind
    hide_at(strap, hide)
else:                                                   # the pistol lies in front of the sash
    front_ = trunk & (nz > 0) & (made.line(x, row, (-30, 405), (145, 565))[0] < 26) & (row > 392) & (x > -46)
    belly = trunk & (nz > 0) & (low < 409) & (ax < 45) & (row > 372) & ~throat
    hide_at(front_ & ~belly, own)
    hide_at(belly, t.tone(.74, .665, .55, .12) * fall_, ease(372, 398, row))
# Under the shoulder guard and beside the feathers
hide_at(arm, linen, (nu > .75) * (along < 20.))
if archer:
    hide_at(arm & (x > 0) & (along < 62) & (across > -14), linen)
    hide_at((arm | trunk) & (x < -58) & (nz < .3), linen, ease(222, 206, row))
# Sleeve, skin and bracer meet where the sculpt has them
bare = arm & (np.hypot(across, ahead) < np.interp(along, [cuff - 10, cuff + 14, cuff + 40, limb.s[-1]], [26, 28.5, 27, 17.5]) + 2.4) & (along > cuff - 4)
hide_at(arm & (along < cuff) & (along > cuff - 16) & (np.abs(col - np.array([.80, .575, .44])).max(1) < .12), linen)
fore = arm & (along > cuff + 1)
if archer:
    plate_ = fore & ~bare & (np.cos(np.arctan2(ahead, across) - .3) > -.1)
    hide_at(fore & bare, skin, .55)
    hide_at(plate_, t.tone(.56, .42, .235, .4), .30)
    hide_at(fore & ~bare & ~plate_, hide * .8, .6)
else:
    hide_at(fore & bare, skin, .5)
    hide_at(fore & ~bare, hide * .75, .5)
# Behind the pouches, the end of the sash and the pistol
trouser = leg & ~boot
flank = trouser * ease(.45, .7, np.abs(nx)) * (z > -26)
if archer:
    hide_at(trouser * (nz > 0), wool, ease(556, 540, row) * ease(82, 88, ax))
    hide_at(trouser * (nz <= 0) * (x > 0), wool, ease(556, 540, row) * ease(82, 92, ax))
    hide_at(flank, wool, ease(626, 604, row))
    hide_at(trouser * (nz <= 0) * (x < 0), wool, ease(626, 604, row) * ease(96, 104, ax))
else:
    hide_at(trouser * (nz > 0), wool, ease(548, 530, row) * ease(56, 64, ax))
    hide_at(flank, wool, ease(606, 588, row))
    hide_at(trouser * (nz <= 0), wool, ease(556, 540, row) * ease(70, 82, ax))
# The braid of the trousers goes on where the drawing was covered
seam = trouser & (drawn < .5) & (np.abs(nx) > .5) & (np.abs(z - 1) < 4.4) & (row > 494)
col = put(col, dark * (.8 + .5 * (np.sin(row * .9) > 0))[:, None], seam)
sole = leg & (row > 976)
hide_at(sole, t.tone(.13, .10, .08))
hide_at(trouser, wool, ease(-.35, -.6, outer))
page_pale = ease(.74, .84, col.min(1) - .5 * (col.max(1) - col.min(1)))
hide_at((boot | fore) & (page_pale > 0), hide, page_pale)
hide_at(throat, skin * .92, np.maximum(ease(.3, .0, nz), .25))

# ------------------------------------------------------------------------ gear
if archer:
    pouch, tail = gear & (x < -60), gear & (x > 60)
    rough_red = red * (.78 + .30 * noise(t.P * np.array([1, 1, .12]), .35))[:, None]
    gold = t.tone(.66, .36, .16, .3)
    rough_red = put(rough_red, gold, (np.abs(row - 548) < 3) | (np.abs(row - 580) < 3) | ((row > 552) & (row < 576) & (np.sin(x * .55 + z * .55) * np.sin(row * .5) > .25)))
    hide_at(tail, rough_red, .75)
    hide_at(pouch, hide * (.8 + .3 * t.AO)[:, None], .75)
    front_view = gear & ~pouch & ~tail
    hide_at(front_view, t.tone(.60, .58, .53), .5)
else:
    sack = gear & ((x < -50) | (x > 60))
    hide_at(sack, hide * (.8 + .3 * t.AO)[:, None], .8)
    hide_at(gear & ~sack, t.tone(.60, .58, .53), .5)
bronze = t.tone(.60, .455, .235, .3)
hide_at(badge_, bronze, np.where(nz > .5, .15, .9))
if archer:
    hard = t.tone(.45, .285, .20, .35) * (.7 + .4 * t.AO)[:, None]
    hide_at(plates, hard, np.maximum.reduce([.2 + 0 * x, ease(.2, -.2, nz) * (nx < .4), ease(.6, .9, nu), ease(.34, .46, col[:, 2]), ease(.2, .5, -outer)]))
    fur = quiver & (t.raw > .5)
    tube = quiver & ~fur
    hide_at(quiver, hide, ease(.0, .5, nz))
    hide_at(tube & (page_pale > 0), hide, page_pale)
    hide_at(fur, t.tone(.82, .78, .70, .3) * (.62 + .45 * t.AO)[:, None], .8)
    # Only the back view shows the quiver without the shoulder before it
    feather = arrows & (t.stuff == BONE)
    hide_at(arrows, np.select([(t.stuff == BONE)[:, None], (t.stuff == BLACK)[:, None]], [t.tone(.80, .77, .71, .3) * (.86 + .14 * np.sin(row * 1.5))[:, None], dark], t.wood(.46, .29, .18)))
    pieces_ = {WOOD: t.wood(.42, .265, .17), BONE: t.tone(.79, .71, .555, .35), RED_: t.tone(.43, .15, .125, .3) * (.82 + .22 * np.sin(row * 0 + z * 1.1))[:, None], CORD: t.tone(.36, .33, .29), STEEL: t.tone(.62, .64, .66), BLACK: dark}
    for k, c in pieces_.items():
        hide_at((weapon | cord | shaft) & (t.stuff == k), c)
else:
    # The rifle and the pistol are drawn from the side
    def side_of(r, c):
        """The colours of the page of equipment at rows r and columns c."""
        r0, r1, c0, c1 = int(r.min()) - 3, int(r.max()) + 4, int(c.min()) - 3, int(c.max()) + 4
        cut = page[r0:r1, c0:c1]
        cut = grown_out(np.pad(cut, ((8, 8), (8, 8), (0, 0)), 'edge'), np.pad((np.array([.87, .90, .92]) - cut).max(2) > .12, 8))
        return cubic(cut, c - c0 + 8, r - r0 + 8).astype(np.float32)

    steel, brass, wood_ = t.tone(.40, .405, .41, .3), t.tone(.68, .52, .25, .3), t.wood(.44, .255, .165)
    plain = {STEEL: steel, WOOD: wood_, BRIGHT: brass, CORD: t.tone(.30, .195, .14, .3), BLACK: dark}
    for k, c in plain.items():
        hide_at((weapon | pistol) & (t.stuff == k), c)
    r = WRIST[0] - z / GUN
    c = bore(r) - (y / GUN + bore(WRIST[0]) - WRIST[1])
    k = weapon & (t.stuff != CORD)
    seen = side_of(np.clip(r, 77, 409)[k], np.clip(c, 1201, 1268)[k])
    share = (ease(.35, .7, np.abs(nx)) * .85)[k]
    col[k] = mix(col[k], seen, share)
    q = (np.stack([x, y, z], 1) - made.STUCK) @ made.AXES.T
    r, c = 487 - q[:, 1] / PISTOL, 1212 + q[:, 2] / PISTOL
    seen = side_of(np.clip(r, 463, 524)[pistol], np.clip(c, 1172, 1298)[pistol])
    share = ease(.35, .7, np.abs(np.stack([nx, nu, nz], 1) @ made.AXES[0]))[pistol] * .85
    col[pistol] = mix(col[pistol], seen, share)
steel_ = part(4, 13, 14) & (t.stuff == STEEL)

# ------------------------------------------------------------------------ cap, face, hair
rows, off, look_ = FACE[name]
zz = z + off
rim = np.interp(z, *RIM[name])
dome = (np.sqrt((x / 47.5) ** 2 + ((zz - 9) / 50.5) ** 2 + (np.minimum(row - 96, 0) / 53.5) ** 2) - 1) * 47
cap = head & (row < rim + .004 * x ** 2 * ease(-25, 15, z) + 1.2) & (dome > -2.2)
felt = t.tone(.845, .80, .695, .16) * (.90 + .10 * ease(-.2, .6, nu))[:, None] * (.95 + .08 * noise(t.P, .5))[:, None]
hide_at(cap, felt)
line_ = np.interp(row, [84, 100, 114, rows[0] + 12, rows[0] + 28, 164], [40, 36, 27, 15, 14, 14])
grown = head & ~cap & (zz < line_ + 1) & (row < 162) & (row > 80)
ear = head & (ax > 39.5) & (np.abs(zz - 1) < 14) & (np.abs(row - rows[0] - 12) < 18)
strands = .5 + .28 * np.sin(z * 2.2 + 9 * noise(t.P, .10)) + .5 * (noise(t.P, .8) - .5)
hide_at(grown & ~ear, np.array(HAIR, np.float32) * (.6 + 1.1 * strands)[:, None], ease(.2, -.2, nz) * .8 + .2)
hide_at(ear, skin * (.75 + .3 * t.AO)[:, None], .45)
hide_at(head & (row > rows[3] + 1) & (nu < .2), skin * .78, .6)
hide_at(head & (np.hypot(ax, z) < 36.5) & (zz < 34), skin * (.55 + .4 * t.AO)[:, None], ease(0, 10, row - np.interp(zz, [-40, 0, 12, 30], [150, 156, 176, 196])))
tash = head & (np.abs(row - np.interp(ax, [0, 10, 20, 32, 40], [rows[2] - 8.5, rows[2] - 6.5, rows[2], rows[2] + 2, rows[2]])) < np.interp(ax, [0, 10, 20, 30, 40], [5, 6.5, 5.5, 4, 2.5]) * (1 if archer else 1.25)) & (z > 40) & (ax < (28 if archer else 42))
hide_at(tash, np.array(HAIR, np.float32) * (.55 + .9 * strands)[:, None], .55)
if not archer:
    turn_ = row - np.interp(z, [-44, 5, 55], [125, 104, 92.5]) - .0028 * x ** 2
    wrap = head & (np.abs(turn_) < 13.5) & (dome > .4) | head & (z < -38) & (x > 14) & (row > 112) & (np.hypot(x, z) > 40)
    folds_ = .5 + .5 * np.sin(turn_ * .55 + 1.2 * np.sin(np.arctan2(x, zz) * 2))
    hide_at(wrap, t.tone(.215, .205, .205, .3) * (.72 + .45 * folds_)[:, None])
    cap &= ~wrap
# The eyes: the sculpt leaves the ball open between the lids
EX, ER, EZ, R = 18.2, rows[0], 48.6 - off, 10.6
out = np.sqrt((ax - EX) ** 2 + (row - ER) ** 2 + (z - EZ) ** 2)
eye = head & (out < R + .55) & (z > EZ + 3) & (np.abs(ax - EX) < 10.2) & (np.abs(row - ER) < 5)
ones = np.ones((len(x), 1), np.float32)
look = np.hypot(ax - EX + .2, row - ER + .2)
ball_ = t.tone(.60, .55, .50, .08) * (1 - .30 * ease(5, 10, np.abs(ax - EX)) - .34 * ease(ER - 1.4, ER - 4.2, row))[:, None]
ball_ = mix(ball_, np.array([.16, .10, .06], np.float32) * ones, 1 - ease(3.5, 4.1, look))
ball_ = mix(ball_, np.array([.02, .02, .02], np.float32) * ones, 1 - ease(1.6, 2.1, look))
ball_ = np.where((np.hypot(x - np.sign(x) * EX - 1.3, row - ER + 1.8) < .75)[:, None], .92, ball_)
hide_at(eye, ball_)

# ------------------------------------------------------------------------- hands
fist, naked = fists(t, hand, name, skin)
fist = fist * np.array(SKIN, np.float32) / np.array([.76, .53, .42], np.float32)
nail = hand & (t.raw > .52)
fist = put(mix(fist, fist * np.array([1., .84, .80], np.float32), .7 * np.clip(-t.raw, 0, 1) * hand), skin * 1.1, nail)
hide_at(hand, np.where(naked[:, None], fist, skin))
print('painted', clock())

# --------------------------------------------------------------------- materials
flesh = naked | throat | (fore & bare) | (head & ~cap & ~grown)
if not archer:
    flesh &= ~wrap
leather = boot | plates | (quiver & (t.raw < .5)) | gear
metal = np.where(badge_, .55, np.where(steel_, .65, np.where((weapon | pistol) & (t.stuff == BRIGHT), .6, 0.)))
gloss = np.where(leather, .30, .10) + flesh * .16
gloss = np.where(badge_ | (weapon | pistol) & (t.stuff != CORD), .46, np.where(eye, .8, gloss))
gain = np.where(flesh, 1.08, np.where(steel_, 1.7, 1.05))
relief_ = view.slopes() * (drawn * np.where(head, .8, 1.7))[:, None] * (~(hand | weapon | arrows | shaft | cord | eye))[:, None]
fine = np.where(weapon | badge_ | pistol | eye, .05, np.where(leather, .16, np.where(flesh, .14, .34)))
finish(name, t, np.clip(col, 0, 1), np.clip(relief_, -.8, .8), metal, gloss, gain, np.where(eye, 0, fine))
