"""The Italian bersagliere, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/ItalianPaint.py
blender -b -P Art/Hero/ItalianPaint.py -- chief

Reads   Library/Hero/Italian[Chief]Parts.blend and Art/Source/Italian-sheet.jpg
Writes  Library/Hero/Italian[Chief].blend and Assets/StreamingAssets/Hero/Italian[Chief]{Albedo,Normal,Mask}.png
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

chief = 'chief' in sys.argv
name = 'ItalianChief' if chief else 'Italian'
pieces = (('Gear', 5, 1.2), ('Rifle', 4, 1.3)) + ((('Cape', 3, .8),) if chief else ())
W, E = ARMS['Italian'][-1], ARMS['Italian'][ELBOW]
me = opened(name, (W[0], Y(W[1]), W[2]), (E[0], Y(E[1]), E[2]), pieces)
crisp(me, 4)
flat, _ = views('Italian', GROUND['Italian'], VIEWS['Italian'], SCALE, faces=-1)
t = Texels(me)
x, y, z, ax, row, nx, nz, nu = t.x, t.y, t.z, t.ax, t.row, t.nx, t.nz, t.nu
cloth, head, hand, caped, arms, gear = (t.part == i for i in range(6))
arm = cloth & (row < 480) & (ax > np.interp(row, [200, 230, 318, 350, 400, 430], [114, 113, 107, 109, 120, 170]))
trunk = cloth & ~arm & (row < 563) & ~((row > 548) & (np.abs(ax - 58) < 47) & (np.abs(z + 2) < 58))
leg = cloth & ~arm & ~trunk
wrap = leg & (row > 782) & (row < 911)
boot = leg & (row >= 911)

# ---------------------------------------------------------------------- project
wide = np.interp(row, [190, 212, 300, 340, 396, 490, 556], [74, 106, 104, 101, 101, 107, 112])
fx = np.where(trunk, np.sign(x) * np.minimum(ax, wide * .95), x)
# Bag and bayonet hang on his left, the bottle and the trowel on his back.
fx = np.where((trunk & (row > 432) | leg & (row < 668)) & (x > 82) & (nz > 0), -ax * .97, fx)
fx = np.where(leg, np.sign(fx) * np.maximum(np.abs(fx), np.interp(row, [600, 640, 700, 750, 790, 870, 920], [6, 12, 20, 29, 41, 51, 54])), fx)
fx, fr, along = unrolled(t, 'Italian', arm, fx, row.copy())
seat = trunk & (nz < 0) & (row > 436)
fx = np.where(seat, np.interp(x, [-110, 110], [-52, 8]), fx)
hidden = leg & (row < 668) & (x > 80) & (nz < 0)
fx = np.where(hidden, -ax, fx)
ahead = np.where(head & (z > 40), np.maximum(nz, .1), nz)
badge = cloth & (x > 0) & (row > 250) & (row < 300) & (ax > 118) & (nx > .3)
ws = np.where(leg & (row > 668), ease(.55, .8, np.abs(nx)) * 30, 0)
ws = np.where(leg & (row > 920), ease(.35, .65, np.abs(nx)) * 30, ws)
rim = np.interp(z, [-60, -8, 22, 52, 86], [135, 130, 120, 108.5, 105.5])
helmet = head & (row < rim + 1)
ws = np.where(head, ease(.55, .82, np.abs(nx)) * (1 - ease(28, 48, z)) * ~helmet * np.where(~helmet & (z > 32), ease(27, 35, ax), 1) * 30, ws)
view = Projection(t, flat, fx, fr, ws, ahead)
col = view.col

wool = t.tone(.375, .405, .33, .28)
belt = trunk & (np.abs(row - 418) < 14.5)
hide = t.tone(.42, .26, .17)
# Wool where nothing is drawn: at the sides and behind the gear
free = (1 - ease(.25, .5, np.abs(nz))) * ((trunk & (row > 205)) | (arm & (along < 60) & (nu < .2)))
packed = trunk & ((nz > 0) & (ax > 32) & (row > 384) & (row < 452) | (nz < .2) & (row > 388) & (row < 455))
patchy = (arm | trunk) & ((col[:, 1] - col[:, 0] > .10) | (col[:, 0] - col[:, 1] > .16)) & (row > 238) & (ax > 105) & (row < 310)
col = mix(col, wool, np.maximum(np.maximum(free, packed), patchy))
col = put(col, hide, belt & (free + packed > .5))
paint = t.tone(.395, .42, .345, .25)              # the sheet draws the feathers over the sides of the helmet
col = mix(col, paint, helmet * np.maximum(ease(.45, .75, np.abs(nx)), (col.max(1) < .30) * (row < rim - 4)))
sole = leg & (nu < -.6) & (row > 978)
col = put(col, t.tone(.09, .085, .08), sole)
skin = t.tone(.84, .61, .48, .22)
throat = (cloth & (row < 200) & (np.hypot(ax, z + 6) < 40.5)) | (head & (row > 192) & ~helmet)
col = put(col, skin * .84, throat & ~(cloth & (z > 26) & (row > 186)))
inside = helmet & ((nu < -.5) & (row > 95) | (nx * x + nz * (z - 1) < 0)) & ~chief
col = put(col, t.tone(.12, .11, .09), inside)
nape = head & ~helmet & (z < -20) & (row < 156)
col = put(col, t.tone(.17, .12, .09), nape)
# The colours of his country on the left arm, as the sheet has them
s, across, ahead_, rad, *_ = Limb('Italian').at(ax, y, z)
u, v = (ahead_ + 6) / 19, (s - 56) / 13
col = put(col, wool, arm & (x > 0) & (s > 28) & (s < 88) & (across > -4))
flag = arm & (x > 0) & (np.abs(u) < 1) & (np.abs(v) < 1) & (across > 0)
edge = np.maximum(np.abs(u), np.abs(v)) > .92
tri = np.where((u > .33)[:, None], t.tone(.13, .40, .20, .2), np.where((u < -.33)[:, None], t.tone(.68, .13, .12, .2), t.tone(.86, .85, .80, .2)))
col = put(col, np.where(edge[:, None], tri * .45, tri), flag)

# ------------------------------------------------------------------------- gear
pouch = gear & (z > -8) & (row < 452)
bottle = gear & (z < -66) & (row < 516) & (x > 4) & (x < 97) & ~pouch
bag = gear & (x > 60) & (z < -14) & (row > 414) & (row < 530) & ~bottle & ~pouch
trowel = gear & (x < -50) & ~pouch
knife = gear & (x > 90) & ~pouch & ~bag & ~bottle
own = np.select([bottle[:, None], bag[:, None]], [t.tone(.52, .45, .29), t.tone(.55, .48, .32)], t.tone(.40, .245, .155))
own = put(own, t.tone(.30, .31, .28), bottle & (row < 408))
strap = np.abs(x - 53 + .2 * (y - Y(462))) < 4.5
own = put(own, t.tone(.33, .27, .17), bottle & (row > 412) & (strap | (np.abs(row - 454) < 4.5)))
own = put(own, t.wood(.40, .25, .16), trowel & (row < 456))
own = put(own, t.tone(.33, .33, .33), knife & (row > 602))
seen = np.where(pouch, ease(.3, .6, nz), 0) + np.where(bag | trowel, ease(.35, .65, -nz), 0) + np.where(bottle, ease(.3, .6, -nz), 0)
col = np.where(gear[:, None], mix(own, col, seen), col)

# ----------------------------------------------------------------- hands, weapons
fist, bare_ = fists(t, hand, 'Italian', wool * .6)
col = put(col, fist, hand)
worn = ease(.4, .8, noise(t.P, .7)) * .5
kinds = {0: mix(t.tone(.17, .175, .19), t.tone(.40, .40, .41), worn * .6), 1: t.wood(.40, .22, .12), 2: t.tone(.075, .07, .065), 3: t.tone(.58, .58, .58)}
if chief:
    kinds[0], kinds[3] = t.tone(.74, .75, .77, .2), t.tone(.74, .57, .28)
for k, c in kinds.items():
    col = put(col, c, arms & (t.stuff == k))

# --------------------------------------------------------- feathers and the officer
plume = head & (x < np.where(z > -14, -56, np.interp(row, [20, 60, 100, 140], [-30, -46, -52, -56]))) & ~((np.hypot(row - 88, z - 9) < 13) & (x > -62))
if not chief:
    # Everything outside the bowl of the helmet
    shell = np.hypot(x / np.interp(row, [40, 58, 82, 106, 136], [22, 45, 55, 61, 68]), (z - np.interp(row, [40, 58, 136], [13, 11, 13])) / np.interp(row, [40, 58, 82, 106, 136], [22, 50, 62, 72, 76]))
    plume = head & (x < -24) & (shell > 1.07) & ((row > 66) | (shell > 1.3)) & (row < 170) & ~((np.hypot(row - 88, z - 9) < 13) & (x > -62))
sheen = .5 + .5 * np.sin((x * .7 + y + z * .8) * .9)
col = put(col, t.tone(.075, .10, .095, .3) * (.7 + .8 * sheen ** 3)[:, None], plume)
gloss_cap = np.full(len(x), .14)
cap = np.zeros(len(x), bool)
gilt = np.zeros(len(x), bool)
if chief:
    tilt_ = row + .16 * (z - 5) + .13 * x
    out = (((ax / 82) ** 2.1 + (np.abs(z + 2) / 90) ** 2.1) ** (1 / 2.1))
    cap = head & ~plume & ((tilt_ < 99) | (np.abs(tilt_ - 102 + .00066 * (x * x + z * z)) < 4.5) & (out > .62))
    brown = t.tone(.14, .10, .08) * (.7 + .6 * noise(t.P * np.array([1, 1, .3]), .9))[:, None]
    temple = head & ~cap & (row < 134) & (ax > 33) & (nz < .8)
    line = np.abs(z - np.interp(row, [126, 172, 190], [2, 26, 46]))
    strap = head & ~cap & (row > 108) & (row < 194) & ((line < 15) & (ax > 12) | (ax > 31) & (z > 12) & (z < 58) & (col.max(1) < .36))
    col = put(col, skin, (temple | strap) & ~plume)
    col = put(col, skin * .86, head & (row < 118) & ~cap & ~plume & ((col[:, 1] > col[:, 0] * .92) | (row < 108)))
    fringe = z < np.interp(row, [90, 118, 134, 152], [38, 30, -2, -20])
    col = put(col, brown, head & fringe & ~cap & ~plume & (row < 154) & ~((ax > 40) & (np.abs(z - 2) < 10) & (row > 122)))
    col = put(col, t.tone(.085, .10, .09, .25), cap)
    cord = cap & (tilt_ > 85) & (tilt_ < 99.5) & (out < .74)
    col = put(col, t.tone(.10, .23, .15) * (.8 + .3 * (np.sin((tilt_ + np.arctan2(x, z) * 30) * 1.2) > 0))[:, None], cord)
    gilt = cap & (z > 40) & (np.hypot(x, tilt_ - 74) < 11)
    ring = np.hypot(x, tilt_ - 74)
    col = put(col, np.where((ring < 4.5)[:, None], t.tone(.13, .40, .20, .2), np.where((ring < 8)[:, None], t.tone(.86, .85, .80, .2), t.tone(.68, .13, .12, .2))), gilt)
    gilt = head & (np.hypot(np.hypot(row - 86, z - 16), x + 54) < 15) & ~plume
    col = put(col, t.tone(.74, .57, .28), gilt)
    gloss_cap = np.where(cap, .34, .14)
    dress = (trunk | arm | (leg & ~boot & ~wrap)) & (np.abs(col[:, 0] - col[:, 2]) < .13) & ~throat & ~flag
    col = put(col, col * np.array([.80, .84, .86]), dress)
    col = put(col, t.tone(.10, .08, .07), wrap)                              # leather gaiters instead of puttees
    v, u = cape_at(t, 'Italian')
    coat = t.tone(.25, .29, .235, .30) * (1 - .25 * ease(.7, 1, v) * noise(t.P, .05))[:, None]
    coat = mix(coat, t.tone(.50, .10, .10, .2), 1 - ease(.050, .056, v))
    trim = np.maximum(np.maximum(band(v, .053, .062, .002), band(u, .945, .965, .004)), band(v, .935, .944, .002))
    coat = mix(coat, t.tone(.76, .60, .30), trim)
    col = put(col, coat, caped)
    gilt |= caped & (trim > .5) | arms & (t.stuff == 3)
print('painted', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
steel = helmet & ~inside & ~plume & (not chief)
leather = boot | belt | pouch | trowel | knife | (wrap & chief) | ((trunk | arm) & (warmth > .16) & (value < .62) & ~flag)
flesh = bare_ | throat | (head & ~helmet & ~cap & ~nape & ~plume & (warmth > .15))
gloss = np.where(leather, .44, .10) + .15 * flesh
gloss = np.where(steel, .34, np.where(plume, .46, gloss))
gloss = np.where(arms, np.where(t.stuff == 1, .46, .62), np.where(cap, gloss_cap, gloss))
gloss = np.where(gilt, .6, gloss)
metal = np.where(steel, .15, np.where(gilt, .5, 0.))
metal = np.where(arms & ((t.stuff == 0) | (t.stuff == 3)), .8, metal)
gain = np.where(steel, 1.1, np.where(flesh, 1.10, np.where(arms & (t.stuff == 0) & (not chief), 2.2, 1.0)))
drawn = np.where(gear, seen, (1 - free) * ~packed * ~patchy) * ~(hand | arms | caped | cap | throat | inside | plume | flag | nape)
tilt = view.slopes() * (drawn * np.where(head, np.where(steel, .8, 1.0), 1.7))[:, None]
fine = np.where(arms | steel, .05, np.where(leather | cap | plume, .12, np.where(flesh, .1, .34)))
finish(name, t, col, tilt, metal, gloss, gain, fine)
