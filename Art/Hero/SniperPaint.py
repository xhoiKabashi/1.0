"""The sniper, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/SniperPaint.py      (from the project root)

Reads   Library/Hero/SniperParts.blend and Art/Source/Sniper-sheet.jpg
Writes  Library/Hero/Sniper.blend and Assets/StreamingAssets/Hero/Sniper{Albedo,Normal,Mask}.png

The game is streamed: the two patches on his chest are painted over on the page. Keep it so.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *


def plain(page):
    """Cloth of the plate carrier over the patches."""
    for (y0, y1), (x0, x1) in (((214, 242), (257, 274)), ((215, 243), (274, 298))):
        page[y0:y1, x0:x1] = page[243:247, 262:292].mean((0, 1)) * (.94 + .10 * np.random.default_rng(2).random((y1 - y0, x1 - x0, 1)))


W, E = ARMS['Sniper'][-1], ARMS['Sniper'][ELBOW]
me = opened('Sniper', (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), (('Vest', 8, 1.15), ('Gear', 5, 1.), ('Holster', 9, .9), ('Rifle', 4, 1.3)))
crisp(me, 4)
flat, _ = views('Sniper', GROUND['Sniper'], VIEWS['Sniper'], 1.52, plain, -1)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, gun, belt, vest, holster = (t.part == i for i in (0, 1, 2, 4, 5, 8, 9))
leaf = cloth & (t.stuff == 2)
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 318, 350, 400, 430], [104, 106, 106, 108, 120, 170]))
trunk = cloth & ~arm & (row < 492)
leg = cloth & ~arm & ~trunk
boot = leg & (row > 874)

# ---------------------------------------------------------------------- project
fx = np.where(leg, np.sign(x) * np.clip(ax, np.interp(row, [560, 600, 650, 700, 780, 850, 880, 960], [0, 13, 28, 44, 50, 55, 69, 70]),
                                        np.interp(row, [500, 600, 650, 700, 780, 850, 880, 960], [104, 114, 114, 108, 115, 122, 113, 138])), x)
fx = np.where(head, np.clip(x, -62, 62), fx)
fx, fr, along = unrolled(t, 'Sniper', arm, fx, row.copy())
side_ = ease(.55, .82, np.abs(nx)) * 30
ws = np.where(leg, side_, 0)
ws = np.where(leg & (row > 930), ease(.35, .65, np.abs(nx)) * 30, ws)
ws = np.where(head & (row < 178) & (t.stuff != 2), side_, ws)
ws = np.where(vest & (z < -76) & (row > 222), side_, ws)
ws = np.where(belt & (z < 34), side_, ws)
view = Projection(t, flat, fx, fr, ws)
col = view.col

# What the sheet does not show: the sides of his chest under the arms and whatever lies behind the gear
P = t.P + 9 * np.stack([noise(t.P + d, .035) for d in (0., 40., 80.)], 1)
blob = lambda f, d: noise(P * np.array([1, 1, 1.7]) + d, f) * .72 + noise(P * np.array([1, 1, 1.5]) + d, f * 2.6) * .28
jacket = t.tone(.475, .425, .335, .22)
camo = t.tone(.47, .43, .325, .22)
camo = put(camo, t.tone(.385, .37, .275, .25), blob(.032, 11) > .50)
camo = put(camo, t.tone(.325, .28, .215, .25), blob(.036, 200) > .58)
kit = t.tone(.41, .375, .285, .25)
black = t.tone(.17, .175, .18, .35)
turned_ = 1 - ease(.28, .55, np.abs(nz))
hidden = np.zeros(len(x))
hidden = np.where(trunk & (row > 235), np.maximum(turned_, (row < 416)), hidden)
hidden = np.where(trunk & (row <= 235), turned_ * .6, hidden)
hidden = np.where(arm & (along < 50), turned_ * (nu < .3), hidden)
hidden = np.where(vest & (ws == 0), turned_, hidden)
hidden = np.where(belt & (ws == 0), turned_, hidden)
hidden = np.where(holster, np.maximum(turned_, nz < -.3), hidden)
hidden = np.where(leg & (row < 566) & (ax > 92) & (x < 0), np.maximum(hidden, ease(.4, .7, np.abs(nx))), hidden)
hidden = np.where(leg & (x < 0) & (row > 540) & (row < 660) & (z > -45), hidden * 0 + ease(.6, .8, np.abs(nx)), hidden)      # his left leg is drawn there
own = np.select([(trunk & (row < 440))[:, None], trunk[:, None], arm[:, None], leg[:, None]], [jacket, kit, jacket, camo], kit)
col = mix(col, own, hidden)
dark = (vest | holster) & (t.stuff == 1)
col = put(col, mix(black, col, .55 * (1 - hidden) * (col.max(1) < .42)), dark)
# The page may shine through at an edge: nothing he wears is so pale.
pale = ease(.60, .70, col.min(1)) * ~gun
col = mix(col, np.where(arm[:, None], jacket, own), pale)
sole = leg & (nu < -.6) & (row > 976)
col = put(col, t.tone(.10, .09, .08), sole)

# --------------------------------------------------------------------- leaves
way = noise(t.P, .07)
green = mix(t.tone(.27, .31, .17, .3), t.tone(.42, .44, .27, .3), ease(.35, .65, way))
green = mix(green, t.tone(.42, .36, .21, .3), ease(.60, .72, noise(t.P + 60, .05)))
green = green * (.55 + .55 * t.AO)[:, None]
col = put(col, mix(green, col, .25 * np.ones(len(x))), leaf)

# ----------------------------------------------------------------------- head
wool = t.tone(.265, .285, .225, .2) * (.95 + .07 * np.sin(x * 1.9))[:, None]
hood = head & (t.stuff == 0)
col = put(col, mix(wool, col, .75 * np.where(np.abs(nx) > .5, .6, 1) * (row < 176) * (col.max(1) < .45)), hood)
rim = head & (t.stuff == 1)
col = put(col, t.tone(.30, .315, .235, .15), rim)
lens = head & (t.stuff == 2)
shine = band(x + .7 * (row - 115), -34, -20, 3) + .6 * band(x + .7 * (row - 115), -14, -9, 2)
col = put(col, t.tone(.085, .095, .11, .15) + .22 * shine[:, None], lens)
col = put(col, t.tone(.20, .21, .185), head & (t.stuff == 3))
col = put(col, t.tone(.17, .18, .16), head & (t.stuff == 4))
cups = head & (t.stuff == 5)
col = put(col, put(t.tone(.335, .35, .25, .25), black, (np.abs(ax - 48) < 5) | (ax > 63)), cups)
col = put(col, black * .7, head & (t.stuff == 6))

# ------------------------------------------------------------- gloves and rifle
glove = t.tone(.36, .30, .215, .3) * (.55 + .5 * t.AO)[:, None]
knuckle = hand & (t.raw < -.55) & (nx * np.sign(x) > .2)
col = put(col, put(glove, t.tone(.15, .15, .15), knuckle), hand)
worn = ease(.4, .8, noise(t.P, .7)) * .4
spots = t.tone(.40, .37, .245, .2)
spots = put(spots, t.tone(.30, .30, .19, .2), noise(t.P, .085) > .54)
spots = put(spots, t.tone(.51, .47, .33, .2), noise(t.P + 50, .095) > .63)
steel = mix(t.tone(.14, .145, .15), t.tone(.36, .36, .36), worn * .6)
for k, c in {0: steel, 1: spots, 2: t.tone(.055, .055, .055), 3: t.tone(.30, .33, .40)}.items():
    col = put(col, c, gun & (t.stuff == k))
print('painted', clock())

# --------------------------------------------------------------------- materials
pad = leg & (nz > .2) & (np.abs(ax - 78) < 37) & (np.abs(row - 728) < 45)
gloss = np.where(boot, .34, np.where(vest | belt | holster, .16, .10))
gloss = np.where(dark | pad, .40, np.where(lens, .85, np.where(rim | cups | (head & (t.stuff == 4)), .34, gloss)))
gloss = np.where(gun, np.select([t.stuff == 1, t.stuff == 2, t.stuff == 3], [.32, .30, .9], .55), gloss)
metal = np.where(gun & (t.stuff == 0), .7, 0.)
gain = np.where(gun & (t.stuff == 0), 2.0, np.where(lens, 1.3, 1.08))
drawn = (1 - hidden) * ~(hand | gun | leaf | lens | rim)
tilt = view.slopes() * (drawn * np.where(head, 1., 1.9))[:, None]
fine = np.where(gun | lens | dark | rim, .05, np.where(boot, .14, .34))
finish('Sniper', t, col, tilt, metal, gloss, gain, fine)
