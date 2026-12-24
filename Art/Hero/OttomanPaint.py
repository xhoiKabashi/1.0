"""The Ottoman soldier, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/OttomanPaint.py
blender -b -P Art/Hero/OttomanPaint.py -- chief

Reads   Library/Hero/Ottoman[Chief]Parts.blend and Art/Source/Ottoman-sheet.jpg
Writes  Library/Hero/Ottoman[Chief].blend and Assets/StreamingAssets/Hero/Ottoman[Chief]{Albedo,Normal,Mask}.png

The sabre hangs at his side in the drawing. Here he holds it, so the sash and the brocade behind it
are continued from the other side of the coat.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

chief = 'chief' in sys.argv
name = 'OttomanChief' if chief else 'Ottoman'
pieces = (('Gear', 5, 1.2), ('Rifle', 4, 1.3)) + ((('Cape', 3, .8),) if chief else (('Spear', 6, .8), ('Shield', 7, 1.)))
W, E = ARMS['Ottoman'][-1], ARMS['Ottoman'][ELBOW]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
for piece in (4, 6, 7):
    crisp(me, piece)
flat, _ = views('Ottoman', PAGE, VIEWS['Ottoman'], SCALE)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, caped, sabre, gear, spear, shield = (t.part == i for i in range(8))
arms = sabre | spear | shield
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 330, 350, 400, 430], [110, 113, 106, 108, 122, 170]))
legs = cloth & ((row > 778) | (row > 600) & (ax < 117) & (ax > 16) & (np.abs(z + 5) < 57) & (np.hypot((ax - 66) / 53, (z + 3) / 63) < 1.04))
boot = legs & (row > 799)
skirts = cloth & ~arm & ~legs & (row > 484)
trunk = cloth & ~arm & ~legs & ~skirts

# ---------------------------------------------------------------------- project
wide = np.interp(row, [190, 218, 300, 345, 480], [84, 110, 108, 104, 103])
fx = np.where(trunk, np.sign(x) * np.minimum(ax, wide * .95), x)
flank = ease(.55, .8, np.abs(nx)) * trunk * (row > 347)
fx = fx * (1 - flank) + np.sign(x) * (92 - np.minimum(20, np.abs(z) * .5)) * flank
fr = row.copy()
# The armour ends at the arm hole; beyond it the brocade of the coat continues to the back.
hole = np.interp(row, [225, 246, 270, 300, 325, 345], [62, 72, 78, 81, 86, 98])
yoke = trunk & (row > 200) & (row < 345) & (ax > hole)
fx = np.where(yoke, np.sign(x) * np.clip(np.interp(np.abs(z), [0, 60], [103, 88]), hole + 7, 104), fx)
fx = np.where(trunk & (row > 225) & (row < 345) & ~yoke, np.sign(x) * np.minimum(ax, hole - 4), fx)
wrapped = trunk & (row > 409) & (x > 24) & (nz > 0)
fx = np.where(wrapped, -fx, fx)
# Behind the purse, the hilt and the scabbard: brocade from lower down on his right, where it hangs free
tail = cloth & (row > 480) & (row < 606) & (np.abs(ax - 63) < 19) & (z > 91.5 + np.interp(row, [476, 500, 640], [-4, 4, 6]))
apron = skirts & (nz > -.2) & ~tail
low = apron & (row < 566) & (ax > 68)
fx, fr = np.where(low, -np.clip(ax, 60, 126), fx), np.where(low, 566 + np.abs((row - 484) % 164 - 82) * .9 + 8, fr)
fx = np.where(apron & (x > 60) & (row >= 566) & (row < 668), -fx, fx)
fx = np.where(tail, -np.clip(ax, 50, 72), fx)
fx = np.where(legs, np.sign(x) * np.maximum(ax, np.interp(row, [770, 786, 798, 834, 900, 940], [26, 28, 33, 44, 54, 58])), fx)
fr = np.where(legs & ~boot, np.maximum(fr, 774), fr)
fx, fr, along = unrolled(t, 'Ottoman', arm, fx, fr)
# The guard of the nose stands off his face: behind it both are continued from beside it.
bar_ = head & (ax < 13) & (row > 40) & (row < 158) & (z > np.interp(row, [42, 53, 66, 100, 138, 156], [59, 65, 71, 82, 87.5, 89]))
behind = head & ~bar_ & (z > 40) & (row > 36) & (row < 157)
fx = np.where(behind, np.sign(x) * np.maximum(ax, np.interp(row, [36, 42, 62, 70, 96, 98, 120, 121], [8, 14, 14, 9, 9, 13, 13, 8.5])), fx)
ahead = np.where(head & (z > 40), np.maximum(nz, .1), nz)
helmet = head & (row < 121.5)
visor = head & (z > 60) & (row > 108) & (row < 128) & (np.hypot(x / 50, (z - 30) / 68) > .72) & (ax > 7)
helmet |= visor
ws = np.where(legs, ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(legs & (row > 920), ease(.35, .65, np.abs(nx)) * 30, ws)
ws = np.where(skirts & (row > 562), ease(.6, .85, np.abs(nx)) * 30, ws)
ws = np.where(head, ease(.55, .82, np.abs(nx)) * (1 - ease(46, 60, z)) * np.where(~helmet & (z > 36), ease(27, 35, ax), 1) * 30, ws)
view = Projection(t, flat, fx, fr, ws, ahead)
col = view.col

# Insides and what the sheet does not show
brocade = cubic(flat, 2560 + np.clip(58 + .75 * z + .8 * (ax - 92), 22, 100), 556 + (row - 225) * .85)
col = mix(col, brocade, yoke * ease(0, 3, ax - hole - 2))
inward = skirts & ((nx * x / 110 ** 2 + nz * (z + 5) / 90 ** 2) < 0)
col = put(col, col * .72, inward)          # the same cloth: the two sides change places where it folds
stockings = legs & ~boot & (row < 774)
col = put(col, t.tone(.31, .27, .21), stockings)
col = put(col, t.tone(.13, .10, .08), legs & (nu < -.6) & (row > 978))
skin = t.tone(.70, .47, .36, .25)
throat = (cloth & (row < 228) & (np.hypot(ax, z + 2) < 37)) | (head & (row > 206) & (np.hypot(ax, z + 2) < 36.5))
col = put(col, skin * .75, throat)
within = head & (nu < -.6) & (z < 34)
col = put(col, col * .5, within)

cheek = head & ~helmet & ~bar_ & (ax < 40.5) & (ax > 30) & (z < 46) & (z > -10) & (row < 214)
cheek = ease(46, 38, z) * cheek * ease(29, 34, ax)
col = mix(col, np.where((row < 158)[:, None], skin * .55, t.tone(.15, .115, .095)), cheek)
col = put(col, t.tone(.62, .47, .25), bar_ & (np.abs(nz) < .55))

# ------------------------------------------------------------------------- gear
disc = gear & (z > 82) & (row < 382)
purse = gear & (x < -90)
sheath = gear & ~disc & ~purse
gold = t.tone(.66, .50, .26)
own = np.where(disc[:, None], t.tone(.50, .50, .50), t.tone(.36, .22, .145))
fitting = sheath & ((x < 100) & (row > 480) & (z > 60) | (x > 196) | (np.abs(x - 117) < 6) & (z > 10) & (row > 520))
strap = sheath & (x < 140) & (row < 575) & ~fitting & (np.abs(z - np.interp(x, [88, 112, 130, 158], [84, 40, -14, -76])) > 14)
own = put(own, t.tone(.20, .135, .105), sheath & ~strap)
own = put(own, gold, fitting)
seen = np.where(disc, ease(.2, .5, nz), 0) + np.where(purse, ease(.35, .65, np.abs(nz)), 0)
col = np.where(gear[:, None], mix(own, col, seen), col)

# ----------------------------------------------------------------- hands, weapons
fist, bare = fists(t, hand, 'Ottoman', t.tone(.22, .15, .11))
col = put(col, fist, hand)
kinds = {0: t.tone(.74, .76, .78, .2), 1: t.wood(.34, .19, .11), 2: t.tone(.50, .07, .07), 3: gold * 1.15}
for k, c in kinds.items():
    col = put(col, c, arms & (t.stuff == k))
if not chief:
    # The shield: a crimson field wound in rings, leather inside. Its middle is the wrist it was built around.
    k = shield & (t.stuff == 2)
    r = np.hypot(x, y)
    cane = .72 + .4 * np.abs(np.sin(r * .55)) + .10 * (np.sin(np.arctan2(y, x) * 40) > 0)
    col = put(col, t.tone(.50, .085, .075) * cane[:, None], k)
    star = np.abs(((np.arctan2(y, x) / (np.pi / 4) + .5) % 1) - .5) < .09
    col = put(col, gold, k & ((np.abs(r - 96) < 2.5) | (np.abs(r - 58) < 2) | star & (r > 58) & (r < 96)))
    col = put(col, t.tone(.30, .19, .12), shield & (t.stuff == 1))

# ----------------------------------------------------------------- the commander
lum = col @ np.array([.3, .59, .11])
gilt = arms & (t.stuff == 3) | fitting | bar_
plume = np.zeros(len(x), bool)
if chief:
    r = np.hypot(x, z - 16)
    plume = head & (row < 97) & (np.abs(ax - np.interp(row, [18, 21, 38, 62, 96], [42, 33, 22, 13, 6])) < 14) \
        & (z > np.interp(row, [14, 21, 38, 62, 96], [10, 30, 48, 66, 76])) & (ax > 1)
    fluted = helmet & ~plume & ~visor & (np.floor((np.arctan2(x, z - 20) * 11 / np.pi)) % 2 == 0) & (row > 40) & (row < 94)
    rich = (helmet & ~plume & ((row > 93) | (row < 44) | fluted)) | (head & (ax > 47) & (np.abs(z - 20) < 26) & (row > 121) & (row < 177)) | disc
    col = mix(col, t.tone(.84, .62, .30) * np.clip(.45 + 1.15 * lum, .45, 1.15)[:, None], rich * .9)
    gilt |= rich
    col = put(col, t.tone(.86, .84, .78) * (.7 + .4 * noise(t.P * np.array([1, 1, .2]), .8))[:, None], plume)
    v, u = cape_at(t, 'Ottoman')
    cloak = t.tone(.055, .24, .205, .4) * (1 - .35 * ease(.72, 1, v) * noise(t.P, .05))[:, None]
    border = np.maximum(np.maximum(ease(.940, .950, u), ease(.948, .955, v)), 1 - ease(.028, .034, v))
    line = np.maximum(band(u, .910, .920, .004), band(v, .923, .931, .003))
    weave = .82 + .3 * (np.sin(row * .55) * np.sin(x * .55) > 0)
    cloak = mix(cloak, t.tone(.80, .58, .27) * weave[:, None], np.maximum(border, line))
    col = put(col, cloak, caped)
    gilt |= caped & (np.maximum(border, line) > .5)
print('painted', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
grey = np.abs(warmth) < .10
plate = (helmet & ~plume) | disc | (arm & grey & (along > 160) & (value > .36)) | (trunk & (nz < -.3) & (row > 232) & (row < 342) & (ax < 80) & grey)
plate |= head & (ax > 46) & (np.abs(z - 20) < 25) & (row > 121) & (row < 176)
mail = ((head & ~helmet & grey & ((ax > 38) | (z < 26))) | (trunk & (row > 228) & (row < 411) & grey) | (arm & grey)) & ~plate
brass = cloth & (warmth > .20) & (value > .52) & (row < 520) | (head & helmet & (warmth > .14))
flesh = bare | throat | (head & ~helmet & ~plate & ~mail & (warmth > .15) & (z > 26))
leather = boot | purse | (sheath & ~fitting)
gloss = np.where(leather, .42, .14) + .14 * flesh
gloss = np.where(mail, .50, np.where(plate, .62, np.where(brass, .5, gloss)))
gloss = np.where(arms, np.where((t.stuff == 1) | (t.stuff == 2), .36, .68), np.where(gilt, .62, gloss))
metal = np.where(mail, .38, np.where(plate, .60, np.where(brass, .3, 0.)))
metal = np.where(arms & (t.stuff == 0), .8, np.where(gilt, np.where(caped, .35, .72), metal))
gain = np.where(mail, 1.45, np.where(plate, 1.6, np.where(flesh, 1.12, 1.05)))
drawn = np.where(gear, seen, 1.) * ~(hand | arms | caped | plume | throat | stockings)
tilt = view.slopes() * (drawn * np.where(mail, 2.6, np.where(plate, 1.0, np.where(flesh, 1.0, 1.5))))[:, None]
fine = np.where(arms | plate, .05, np.where(leather, .14, np.where(flesh, .1, np.where(caped, .4, .24))))
finish(name, t, col, tilt, metal, gloss, gain, fine)
