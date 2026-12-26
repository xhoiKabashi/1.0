"""The Greek hoplite, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/GreekPaint.py
blender -b -P Art/Hero/GreekPaint.py -- chief

Reads   Library/Hero/Greek[Chief]Parts.blend and Art/Source/Greek-sheet.jpg
Writes  Library/Hero/Greek[Chief].blend and Assets/StreamingAssets/Hero/Greek[Chief]{Albedo,Normal,Mask}.png

In the front view the shield shows behind his arms and in the side view he stretches one out, so the
arms and flanks take their colours from places that lie free.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

chief = 'chief' in sys.argv
name = 'GreekChief' if chief else 'Greek'
pieces = (('Gear', 5, 1.2), ('Rifle', 4, 1.2)) + ((('Cape', 3, .8),) if chief else (('Spear', 6, .7), ('Shield', 7, .85), ('Hilt', 8, 1.)))
W, E = ARMS['Greek'][-1], ARMS['Greek'][ELBOW]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
for piece in (4, 6, 7):
    crisp(me, piece)
flat, _ = views('Greek', GROUND['Greek'], VIEWS['Greek'], SCALE, faces=-1)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, caped, sword, gear, spear, shield, hilt = (t.part == i for i in range(9))
arms = sword | spear | shield
arm = cloth & (row < 500) & (ax > np.interp(row, [235, 262, 310, 355, 390, 430, 480], [112, 106, 103, 101, 106, 128, 170]))
skirts = cloth & ~arm & (row > 492) & (row < 674) & ~((row > 640) & (np.hypot((ax - 60) / 48, (z - 2) / 50) < 1))
legs = cloth & ~arm & ~skirts & (row > 640)
trunk = cloth & ~arm & ~skirts & ~legs

# ---------------------------------------------------------------------- project
wide = np.interp(row, [240, 262, 310, 340, 395, 400, 492], [70, 97, 94, 90, 88, 78, 78])
fx = np.where(trunk, np.sign(x) * np.minimum(ax, wide), x)
# The sword hangs in front of his left side: that part comes from his right.
behind = (trunk & (x > 58) & (row > 398)) | (skirts & (x > 70) & (nz > -.1))
fx = np.where(behind, -np.minimum(ax, 88), fx)
fx = np.where(skirts & (nz <= -.1), np.where(x > 0, -1, 1) * np.minimum(ax, np.interp(row, [490, 670], [86, 108])), fx)
fx = np.where(skirts & (nz > -.1), np.sign(fx) * np.minimum(np.abs(fx), np.interp(row, [490, 670], [84, 106])), fx)
fx = np.where(skirts & (nz <= -.1) & (x < 0), -fx, fx)
fx = np.where(legs, np.sign(x) * np.maximum(ax, np.interp(row, [680, 740, 800, 860, 900, 940], [27, 41, 48, 62, 67, 68])), fx)
fx, fr, along = unrolled(t, 'Greek', arm, fx, row.copy())
fr = np.where(skirts, np.minimum(fr, 660), fr)
dz, dy = z - 15, y - Y(151)
far, way = np.hypot(dz, dy), np.arctan2(dz, dy)
crest = head & (((far > 50) & (row < 152) & (ax < 24) & (way > -1.75) & ((row < 101) | (far > 57) & (z < -20) | (far > 52) & (z > 50) & (ax < 9.5) & (row < 118))) | (z < -51) & (ax < 16) & (row > 118) & ((row < 200) | (z < -56)))
ahead = np.where(head & (z > 40) & ~crest, np.maximum(nz, .1), nz)
ahead = np.where(arm, -np.abs(nz) - .05, ahead)                 # the shield does not show behind his back
ws = np.where(legs, ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(legs & (row > 920), ease(.35, .65, np.abs(nx)) * 30, ws)
ws = np.where(head, ease(.55, .82, np.abs(nx)) * (1 - ease(30, 50, z)) * 30, ws)
ws = np.where(crest, ease(.25, .5, np.hypot(nx, 0) + (row < 96) * .15) * 30 + (np.abs(nz) < .5) * 30, ws)
view = Projection(t, flat, fx, fr, ws, ahead)
col = view.col

skin = t.tone(.90, .68, .53, .2)
red = t.tone(.52, .13, .12, .3)
gold = t.tone(.68, .52, .27)
inward = skirts & ((nx * x / 110 ** 2 + nz * (z - 4) / 86 ** 2) < 0)
col = put(col, red * .75, inward)
thigh = legs & (row < 672)
col = put(col, skin * .8, thigh)
sole = legs & ((nu < -.6) & (row > 978) | (row > 977.5))
col = put(col, t.tone(.20, .125, .085), sole)
throat = (cloth & (row < 262) & (np.hypot(ax / 41, (z + 4) / 37) < 1.02)) | (head & (row > 226) & (np.hypot(ax, z + 4) < 40) & (z < 34))
col = put(col, skin * .82, throat)
around_ear = head & ~crest & (np.hypot((z - 1) / 10, (row - 183) / 15) < 1) & (ax < 46)
within = head & ~crest & (row > 120) & (nx * x + nz * (z - 12) < 0) & (z < 60) & ~throat & ~((ax < 38) & (z > 34) & (row > 158) & (row < 192))
col = put(col, t.tone(.16, .11, .07), within)

# ------------------------------------------------------------------------- gear
a, b = np.array([101, Y(482), 34]), np.array([150, Y(706), -72])
long = np.linalg.norm(b - a)
s = (np.stack([x, y, z], 1) - a) @ (b - a) / long
mounts = gear & (box(s, -2, 11, .5) + box(s, 23, 45, .5) + (s > long * .80) > .5)
own = put(t.tone(.31, .20, .14), gold, mounts | hilt)
own = put(own, t.wood(.42, .26, .16), hilt & (s < -10) & (s > -58))
col = put(col, own, gear | hilt)

# ----------------------------------------------------------------- hands, weapons
fist, _ = fists(t, hand, 'Greek', t.tone(.76, .53, .42, .25))
col = put(col, fist * np.array([1.20, 1.26, 1.20]), hand)
bronze = t.tone(.72, .54, .27, .3)
kinds = {0: t.tone(.74, .75, .77, .2), 1: t.wood(.44, .28, .17), 2: t.tone(.30, .10, .08), 3: gold * 1.1}
for k, c in kinds.items():
    col = put(col, c, arms & (t.stuff == k))
key = np.zeros(len(x), bool)


def meander(u, v):
    """The Greek key: u counts its repeats, v runs across the band from 0 to 1."""
    i, j = np.floor((u % 1) * 8).astype(int), np.clip(np.floor(v * 7), 0, 6).astype(int)
    key = np.array([[1, 1, 1, 1, 1, 1, 1, 0], [1, 0, 0, 0, 0, 0, 1, 0], [1, 0, 1, 1, 1, 0, 1, 0], [1, 0, 1, 0, 1, 0, 1, 0],
                    [1, 0, 0, 0, 1, 0, 1, 0], [1, 1, 1, 1, 1, 0, 1, 0], [0, 0, 0, 0, 0, 0, 1, 1]], bool)
    return key[j, np.clip(i, 0, 7)] & (v > 0) & (v < 1)


if not chief:
    r, turn = np.hypot(x, y), np.arctan2(y, x)
    face = shield & (t.stuff == 0)
    beaten = .80 + .28 * noise(t.P, .09) + .12 * noise(t.P, .45)
    col = put(col, bronze * beaten[:, None], face)
    key = shield & (r > 191) & (r < 222) & (nz > .1) & meander(turn * 26 / (2 * np.pi), (r - 193) / 27)
    col = put(col, bronze * .95, shield & (t.stuff == 3))
    col = put(col, t.tone(.23, .14, .075), key)
    lines = face & ((np.abs(r - 172) < 2.5) | (np.abs(r - 160) < 1.2) | (np.abs(r - 46) < 2))
    col = put(col, t.tone(.42, .085, .07), lines)
    key |= lines
    col = put(col, t.wood(.36, .24, .15), shield & (t.stuff == 1))

# ---------------------------------------------------------------- the commander
lum = col @ np.array([.3, .59, .11])
gilt = mounts | hilt & ~((s < -10) & (s > -58)) | arms & (t.stuff == 3)
if chief:
    plume = crest & (far > 71) | crest & (row > 150)
    whitish = np.clip((col[:, 1] - .16) / .5, 0, 1)
    # Blue and white hair instead of red and white
    col = put(col, mix(t.tone(.07, .16, .42, .3) * np.clip(.4 + 2.2 * lum, .5, 1.3)[:, None], t.tone(.88, .87, .82, .2), ease(.35, .6, whitish)), plume)
    dyed = (skirts | arm | trunk) & (col[:, 0] - col[:, 1] > .19) & (col[:, 0] - col[:, 2] > .19) & (np.abs(col[:, 1] - col[:, 2]) < .09) & ~(arm & (along > 100))
    col = put(col, t.tone(.09, .175, .37, .2) * np.clip(.35 + 2.6 * lum, .4, 1.25)[:, None], dyed)
    v, u = cape_at(t, 'Greek')
    cloak = t.tone(.07, .17, .42, .4) * (1 - .35 * ease(.72, 1, v) * noise(t.P, .05))[:, None]
    border = np.maximum(ease(.985, .99, u), np.maximum(ease(.985, .99, v), 1 - ease(.028, .034, v)))
    line = np.maximum(band(u, .855, .866, .003), band(v, .905, .913, .003))
    pattern = caped & (meander(row / 26, (u - .875) / .10) & (v < .905) | meander(x / 26, (v - .92) / .058) & (u < .99))
    border = np.maximum(np.maximum(border, line), pattern)
    cloak = mix(cloak, t.tone(.85, .74, .46), border)
    col = put(col, cloak, caped)
    gilt |= caped & (border > .5)
print('painted', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
yellow = (warmth > .13) & (col[:, 1] > col[:, 0] * .70) & (col[:, 1] > col[:, 2] * 1.22)
fleshy = head & ~crest & ~within & (z > 46) & (np.where(row < 188, np.interp(row, [161, 166, 176, 186, 190], [28, 35, 36, 26, 14]), np.interp(row, [186, 194, 214, 246], [14, 16, 15, 21])) > ax) & (row > 160) & ~((ax < 6) & (row < 196))
helmet = head & ~crest & ~fleshy & ~within & ~throat & ~around_ear
mid = np.interp(row, [700, 780, 860, 920], [63, 74, 81, 82])
greave = legs & (row > 712) & (row < 928) & yellow & (value > .25)
brass = helmet | greave | (crest & (far < 71) & (row < 170)) | ((skirts | arm & (along < 84)) & yellow & (value > .45))
flesh = hand | throat | fleshy | (arm & (along > 98)) | (legs & ~greave & (value > .5) & ~thigh) | around_ear
leather = (gear & ~mounts) | ((skirts | arm & (along < 84)) & ~brass & (col[:, 1] > col[:, 0] * .5)) | (legs & ~greave & ~flesh)
gloss = np.where(leather, .38, .12) + .16 * flesh + .08 * trunk
gloss = np.where(brass, .62, gloss)
gloss = np.where(arms, np.where(t.stuff == 1, .38, np.where(t.stuff == 2, .25, .66)), np.where(gilt, .60, gloss))
metal = np.where(brass, .62, 0.)
metal = np.where(arms & (t.stuff == 0), .74, np.where(gilt | arms & (t.stuff == 3), np.where(caped, .35, .72), metal))
metal = np.where(key & shield, .2, metal)
gain = np.where(brass, 1.35, np.where(flesh, 1.10, np.where(trunk & (warmth < .2), .92, 1.05)))
gain = np.where(shield & (t.stuff != 1), 1.3, gain)
drawn = 1. * ~(hand | arms | caped | gear | hilt | thigh | inward | within | throat)
tilt = view.slopes() * (drawn * np.where(brass, 1.0, np.where(flesh, .9, 1.4)))[:, None]
fine = np.where(arms | brass, .06, np.where(leather, .14, np.where(flesh, .08, np.where(caped, .4, .22))))
finish(name, t, col, tilt, metal, gloss, gain, fine)
