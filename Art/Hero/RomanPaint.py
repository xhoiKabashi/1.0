"""The Roman legionary, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/RomanPaint.py
blender -b -P Art/Hero/RomanPaint.py -- chief

Reads   Library/Hero/Roman[Chief]Parts.blend and Art/Source/Roman-sheet.jpg
Writes  Library/Hero/Roman[Chief].blend and Assets/StreamingAssets/Hero/Roman[Chief]{Albedo,Normal,Mask}.png
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

chief = 'chief' in sys.argv
name = 'RomanChief' if chief else 'Roman'
pieces = (('Gear', 5, 1.2), ('Rifle', 4, 1.2)) + ((('Cape', 3, .8),) if chief else (('Spear', 6, .7), ('Shield', 7, .85), ('Hilt', 8, 1.)))
W, E = ARMS['Roman'][-1], ARMS['Roman'][ELBOW]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
for piece in (4, 6, 7):
    crisp(me, piece)
flat, _ = views('Roman', GROUND['Roman'], VIEWS['Roman'], SCALE, faces=-1)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, caped, sword, gear, spear, shield, hilt = (t.part == i for i in range(9))
arms = sword | spear | shield
arm = cloth & (row < 480) & (ax > np.interp(row, [225, 250, 300, 345, 380, 420, 470], [112, 105, 101, 101, 106, 128, 170]))
skirts = cloth & ~arm & (row > 506) & (row < 706) & ~((row > 690) & (np.hypot((ax - 66) / 48, (z + 4) / 55) < 1))
apron = skirts & (ax < 49) & (z > 93 - .0026 * x * x + np.interp(row, [480, 520, 660], [6, 4, 9]))
legs = cloth & ~arm & ~skirts & (row > 690)
trunk = cloth & ~arm & ~skirts & ~legs
shin = legs & (row > 792)

# ---------------------------------------------------------------------- project
wide = np.interp(row, [225, 250, 300, 345, 392, 398, 508], [60, 100, 98, 95, 95, 86, 84])
fx = np.where(trunk, np.sign(x) * np.minimum(ax, wide), x)
hidden = skirts & ~apron
fx = np.where(hidden, np.sign(x) * np.clip(np.where((ax < 54) & (z > 0), 58 + ax * .5, ax), 0, np.interp(row, [500, 700], [82, 110])), fx)
fr = np.where(hidden, np.clip(row, 518, 684), row)
fx = np.where(legs, np.sign(x) * np.maximum(ax, np.interp(row, [700, 780, 840, 900, 940], [29, 37, 51, 61, 60])), fx)
fx, fr, along = unrolled(t, 'Roman', arm, fx, fr)
far = np.hypot(x, y - Y(120))
crest = head & (far > 45.5) & (np.abs(z - 14) < 16) & (row < 146) & ((far > 54) | (np.abs(z - 14) < 7) & (row < 118))
ahead = np.where(head & (z > 40), np.maximum(nz, .1), nz)
ws = np.where(legs, ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(legs & (row > 920), ease(.35, .65, np.abs(nx)) * 30, ws)
ws = np.where(head & ~crest, ease(.55, .82, np.abs(nx)) * (1 - ease(30, 50, z)) * 30, ws)
view = Projection(t, flat, fx, fr, ws, ahead)
col = view.col

skin = t.tone(.90, .68, .53, .2)
red = t.tone(.52, .13, .12, .3)
gold = t.tone(.68, .52, .27)
inward = skirts & ((nx * x / 112 ** 2 + nz * (z + 5) / 88 ** 2) < 0)
col = put(col, red * .8, inward)
under = legs & (row < 706)
col = put(col, t.tone(.33, .28, .20), under)
sole = legs & ((nu < -.6) & (row > 978) | (row > 977.5))
col = put(col, t.tone(.20, .125, .085), sole)
throat = (cloth & (row < 236) & (np.hypot(ax, z + 2) < 36)) | (head & (row > 214) & (np.hypot(ax, z + 2) < 36) & (z < 40))
col = put(col, skin * .8, throat & ~(cloth & (row > 214)))
scarf = trunk & (row < 262) & (ax < 58) & (np.abs(col[:, 0] - col[:, 2]) > .16) | (throat & cloth)
within = head & ~crest & (row > 150) & (nx * x + nz * (z - 8) < 0) & (z < 40)
col = put(col, t.tone(.16, .13, .11), within)

# ------------------------------------------------------------------------- gear
mounts, wood = np.zeros(len(x), bool), np.zeros(len(x), bool)
own = t.tone(.30, .19, .135)
for a, b, left in (((-107, 484, 6), (-145, 722, -10), False), ((104, 484, 22), (138, 676, -22), True)):
    a, b = np.array([a[0], Y(a[1]), a[2]]), np.array([b[0], Y(b[1]), b[2]])
    long = np.linalg.norm(b - a)
    s = (np.stack([x, y, z], 1) - a) @ (b - a) / long
    side_ = (x > 0) == left
    mounts |= side_ & gear & (s > -1) & (box(s, 0, 8, .5) + box(s, 14, 41, .5) + box(s, 59, 73, .5) + (s > long * .76) > .5)
    wood |= side_ & (gear | hilt) & (s < -1)
own = put(own, gold, mounts)
own = put(own, t.wood(.46, .30, .19), wood)
own = put(own, t.tone(.74, .66, .52), (hilt | gear) & wood & (np.abs(((np.stack([np.abs(x), y], 1) @ np.array([-.2, 1.])) / 9) % 1 - .5) < .42) & hilt)
col = put(col, own, gear | hilt)

# ----------------------------------------------------------------- hands, weapons
fist, _ = fists(t, hand, 'Roman', t.tone(.76, .53, .42, .25))
bare_ = hand
col = put(col, fist * np.array([1.18, 1.26, 1.25]), hand)
kinds = {0: t.tone(.74, .75, .77, .2), 1: t.wood(.50, .33, .20), 2: t.tone(.55, .09, .08), 3: gold * 1.15}
for k, c in kinds.items():
    col = put(col, c, arms & (t.stuff == k))
col = put(col, t.tone(.80, .73, .60), sword & (t.stuff == 1))
emblem = np.zeros(len(x), bool)
if not chief:
    # The field of the shield: a thunderbolt between four wings
    face = shield & (t.stuff == 2)
    u, v = ax / 173, np.abs(y) / 270
    bolt = (np.abs(x - 7 * (np.abs((np.abs(y) / 30) % 2 - 1) * 2 - 1)) < 5) & (v > .24) & (v < .84)
    wing = np.zeros(len(x), bool)
    for k in range(5):
        end = .80 - .11 * k
        wing |= (np.abs(v - .20 - .070 * k - .40 * np.maximum(u - .1, 0) ** 1.4) < .024 * np.sqrt(np.clip(1 - u / end, 0, 1)) + .003) & (u > .12) & (u < end)
    line = (np.abs(np.maximum(u / .88, v / .925) - 1) < .012)
    emblem = face & (bolt | wing | line)
    worn = noise(t.P, .35) > .13
    col = put(col, t.tone(.86, .66, .32), emblem & worn)
    col = put(col, t.wood(.42, .29, .19), shield & (t.stuff == 1))

# ----------------------------------------------------------------- the centurion
lum = col @ np.array([.3, .59, .11])
gilt = mounts | arms & (t.stuff == 3)
helmet = head & ~crest & (np.abs(col[:, 0] - col[:, 2]) < .13) & ((row < 152) | (z < 26) | (ax > 22)) & ~within & (lum > .13)
if chief:
    plate_ = trunk & (row < 348) & ((ax > 42) & (row < 331) | (np.abs(row - 341) < 6)) & (np.abs(col[:, 0] - col[:, 2]) < .12)
    rich = helmet | plate_ | (arm & (along < 72) & (np.abs(((along + 16) / 17.5) % 1 - .85) < .16) & (np.abs(col[:, 0] - col[:, 2]) < .12))
    col = mix(col, t.tone(.86, .64, .31) * np.clip(.35 + 1.15 * lum, .35, 1.15)[:, None], rich * .92)
    gilt |= rich
    plume = crest & (far > 67)
    col = put(col, t.tone(.90, .87, .80, .2) * np.clip(.62 + 1.3 * (lum - .12), .5, 1.05)[:, None], plume)
    v, u = cape_at(t, 'Roman')
    cloak = t.tone(.27, .085, .33, .4) * (1 - .35 * ease(.72, 1, v) * noise(t.P, .05))[:, None]
    border = np.maximum(np.maximum(ease(.940, .950, u), ease(.948, .955, v)), 1 - ease(.028, .034, v))
    line = np.maximum(band(u, .905, .917, .004), band(v, .921, .930, .003))
    weave = .82 + .3 * (np.sin(row * .55) * np.sin(x * .55) > 0)
    cloak = mix(cloak, t.tone(.82, .62, .30) * weave[:, None], np.maximum(border, line))
    col = put(col, cloak, caped)
    gilt |= caped & (np.maximum(border, line) > .5)
print('painted', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
grey = np.abs(warmth) < .13
steel = ((trunk & ~scarf | arm & (along < 74)) & grey) | helmet
brass = ((trunk | apron | head & ~crest & (row < 200)) & (warmth > .17) & (value > .52) & (col[:, 1] > col[:, 0] * .66) & ~(head & (row > 150) & (z > 25) & (ax < 40)))
flesh = bare_ | throat & head | (arm & (along > 104)) | (shin & (warmth > .16) & (value > .42)) | (head & ~crest & ~helmet & ~brass & ~within)
leather = (gear & ~mounts) | (trunk & ~steel & ~brass & ~scarf) | (apron & ~brass) | (shin & ~flesh)
gloss = np.where(leather, .42, .12) + .16 * flesh
gloss = np.where(steel, .64, np.where(brass, .56, gloss))
gloss = np.where(arms, np.where(t.stuff == 2, .34, np.where(t.stuff == 1, .38, .68)), np.where(gilt | emblem, .60, gloss))
metal = np.where(steel, .62, np.where(brass, .5, 0.))
metal = np.where(arms & (t.stuff == 0), .8, np.where(gilt, np.where(caped, .35, .72), np.where(emblem, .3, metal)))
gain = np.where(steel, 1.45, np.where(flesh, 1.10, 1.08))
drawn = 1. * ~(hand | arms | caped | gear | hilt | under | inward | within | throat)
tilt = view.slopes() * (drawn * np.where(steel, 1.0, np.where(flesh, .9, 1.5)))[:, None]
fine = np.where(arms | steel, .05, np.where(leather, .14, np.where(flesh, .08, np.where(caped, .4, .24))))
finish(name, t, col, tilt, metal, gloss, gain, fine)
