"""The Serbian man-at-arms, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/SerbPaint.py
blender -b -P Art/Hero/SerbPaint.py -- chief

Reads   Library/Hero/Serb[Chief]Parts.blend and Art/Source/Serb-sheet.jpg
Writes  Library/Hero/Serb[Chief].blend and Assets/StreamingAssets/Hero/Serb[Chief]{Albedo,Normal,Mask}.png

Everything he wears comes from the pictures. The commander has the same body; his helmet, hems and
buckle are gilded here, and his cape is painted here.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

chief = 'chief' in sys.argv
name = 'SerbChief' if chief else 'Serb'
(CX, FLOOR, CZ), BACK = frame(512., 988., 1548.), 2560.
me = opened(name, (352, 686, -19), (225, 690, -19), (('Rifle', 4, 1.3),) + ((('Cape', 3, .8),) if chief else ()))
crisp(me, 4)
flat = load('Serb', lambda s: np.abs(s - .824).max(2) > .11, (36, 992))
# The tie of the armhole in the side picture would lie on his ribs: cover it with the cloth beside it.
rows, cols = np.mgrid[366:420, 1532:1588]
patch = (ease(366, 372, rows) * (1 - ease(412, 420, rows)) * ease(1532, 1540, cols) * (1 - ease(1580, 1588, cols)))[..., None]
flat[366:420, 1532:1588] = flat[366:420, 1532:1588] * (1 - patch) + flat[366:420, 1482:1538] * patch
q, hit = raster(me, 'stuff')
x, y, z = q[:, 0], q[:, 2], -q[:, 1]
N = q[:, 3:6] / np.linalg.norm(q[:, 3:6], axis=1, keepdims=True)
T, BS, AO, part, stuff = q[:, 6:9], np.sign(q[:, 9:10]), q[:, 10], np.round(q[:, 11]), np.round(q[:, 12])
nx, nz, nu = N[:, 0], -N[:, 1], N[:, 2]
row, ax = FLOOR - y, np.abs(x)
P = q[:, :3]
print('raster', clock(), 'coverage', round(hit.mean(), 3))

cloth, head, hand, cape, arms = (part == i for i in range(5))
arm = cloth & (row < 372) & (ax > np.interp(row, [235, 330, 372], [107, 109, 111]))
trunk = cloth & ~arm & (row < 692)
leg = cloth & ~arm & ~trunk
mix = lambda a, b, k: a * (1 - k)[:, None] + b * k[:, None]
tone = lambda *c: np.tile(np.array(c, np.float32), (len(x), 1))
band = lambda v, a, b, s=1.: ease(a - s, a + s, v) * (1 - ease(b - s, b + s, v))
blot = .5 * noise(P, .11) + .3 * noise(P, .27) + .2 * noise(P, .6)

rim = np.interp(z, [-44, 10, 50, 80], [164, 156, 149, 144.5]) + 3 * (1 - ease(0, 9, ax)) * (z > 40)

# ---------------------------------------------------------------------- project
fx, fr = x.copy(), row.copy()
# Unroll the arms: a sleeve seen from the front hides its top and underside at the outline.
mid = np.interp(ax, [60, 110, 132, 152, 172, 192, 203, 232, 256, 292, 312, 336, 360], [287, 289, 289, 292.5, 297.5, 300, 297.5, 297.5, 295, 295, 297, 301, 303])
rad = np.interp(ax, [60, 92, 110, 132, 152, 200, 203, 232, 256, 292, 312, 336, 360], [40, 49, 52, 50, 46.5, 45, 37, 35.5, 34, 31, 29, 23, 21])
lift = np.arctan2(row - mid, np.abs(z + 19)) / (np.pi / 2)
fr = np.where(arm, mid + rad * .90 * lift, fr)
# The beard hangs over the collar, and the buttons of the armhole over the side.
under = trunk & (nz > 0) & (row < 243) & (ax < 44)
fr = np.where(under, row + 38, fr)
fx = np.where(trunk & (row < 480), np.sign(x) * np.minimum(ax, np.interp(row, [232, 400, 440], [104, 98, 92])), fx)
# The flat tops of the shoulders and the sides below the arms are seen edge on: continue the mail
# and the cloth beside them, at their own scale.
top = ease(.45, .7, nu) * trunk * (row < 262) * (ax > 30)
fr = fr * (1 - top) + np.where(ax < 88, 238 + np.abs(z + 15) * .65, 330 + z * .8) * top
fx = fx * (1 - top) + np.sign(x) * np.where(ax < 88, ax * .8, ax - 16) * top
flank = ease(.5, .75, np.abs(nx)) * trunk * (row < 372) * (1 - top)
fx = fx * (1 - flank) + np.sign(x) * (96 - np.minimum(42, np.abs(z + 19) * .8)) * flank
# Between the legs the sheet shows its page.
fx = np.where(leg, np.sign(x) * np.maximum(np.abs(fx), np.interp(row, [680, 740, 800, 880, 960], [15, 25, 37, 48, 53])), fx)
front, rear = cubic(flat, fx + CX, fr), cubic(flat, BACK - fx, fr)
sx = CZ - z
over = cubic(flat, sx, row)
ahead = np.where(head & (z > 40), np.maximum(nz, .1), nz)        # the sides of the nose, too, belong to the front
wf, wb = np.maximum(ahead, 0) ** 2 + 1e-4, np.maximum(-ahead, 0) ** 2 + 1e-4
wide = np.where(trunk, nx * np.sign(x), np.abs(nx))
ws = np.where(trunk, ease(.58, .82, wide) * ease(372, 392, row) * 30, 0)
ws = np.where(leg, ease(.55, .8, wide) * 30, ws)
ws = np.where(leg & (row > 925), ease(.35, .65, wide) * 30, ws)
ws = np.where(head, ease(.55, .82, wide) * (1 - ease(50, 64, z)) * np.where((row > rim) & (z > 36), ease(27, 35, ax), 1) * 30, ws)
total = wf + wb + ws
wf, wb, ws = wf / total, wb / total, ws / total
col = front * wf[:, None] + rear * wb[:, None] + over * ws[:, None]

# Where the pieces lie on him (see SerbSculpt.py)
helmet = head & (row < rim + .5)
opened_ = np.maximum(ax - np.interp(row, [140, 200, 222, 236], [36.5, 37, 31, 12]), 40 - z)
face = head & ~helmet & (opened_ < 1.5) & (row < 240)
hem = np.where(z > 0, 302 - 62 * (np.minimum(ax, 92) / 92) ** 2.2, 277 - 40 * (np.minimum(ax, 92) / 92) ** 2.2)
mail = (head & ~helmet & ~face) | (trunk & (row < hem + 1) & (ax < 93)) | (arm & (ax < 201))
# Surfaces that look up or down inside the hood and under the helmet have no picture of their own.
col = np.where((head & (nu < -.7) & ~face)[:, None], col * .55, col)

# The beard reaches back to the hood, where no picture shows it whole.
bristle = face & (row > 194) & (ax > 19) & (col[:, 0] - col[:, 2] > .13)
col = np.where(bristle[:, None], tone(.17, .135, .115) * (.6 + .8 * noise(P * np.array([1, 1, .3]), .9))[:, None], col)
# Under the coat it is dark.
lining = trunk & (nu < -.4) & (row > 630)
col = np.where(lining[:, None], tone(.13, .13, .12) * (.7 + .5 * blot)[:, None], col)

# Hands, in the colour of his own
skin = tone(.76, .53, .42) * (.86 + .25 * blot)[:, None]
skin = skin * (1 - (1 - ease(.45, .95, AO))[:, None] * np.array([.40, .52, .56]))
cuffed = hand & (ax < 362)
col = np.where(hand[:, None], skin, col)
col = np.where(cuffed[:, None], tone(.17, .18, .17) * (.8 + .4 * blot)[:, None], col)
sole = leg & (nu < -.6) & (row > 980)
col[sole] = (.16, .11, .08)

# ------------------------------------------------------------- crossbow and sword
grain = noise(P * np.array([1, .06, 1.]), .55) * .6 + .4 * np.sin((P[:, 2] + 2.2 * noise(P, .05) * 6) * 1.9 + P[:, 0] * .3) * .5 + .2
wear = ease(.4, .8, noise(P, .7)) * .5
if chief:
    kinds = {0: tone(.80, .82, .84) * (.9 + .2 * blot)[:, None], 1: tone(.20, .11, .07) * (.7 + .6 * grain)[:, None], 3: tone(.80, .58, .26) * (.85 + .3 * blot)[:, None]}
else:
    kinds = {0: mix(tone(.25, .25, .255), tone(.45, .45, .45), wear), 1: tone(.36, .215, .125) * (.62 + .62 * grain)[:, None], 3: tone(.62, .57, .47) * (.85 + .3 * blot)[:, None]}
for k, c in kinds.items():
    col = np.where((arms & (stuff == k))[:, None], c, col)

# ------------------------------------------------------------------ the commander
lum = col @ np.array([.3, .59, .11])
gilt = np.zeros(len(x), bool)
if chief:
    ribs = np.maximum(band(ax, -9, 9), band(np.abs(z - 10), -9, 9)) > .5
    gilt = helmet & ((rim - row < 16) | ribs | (row < 72))
    gilt |= trunk & (ws < .5) & (np.abs(row - hem + 5) < 4.5) & (ax < 93)
    red = np.clip((col[:, 0] - col[:, 1] - .06) / .10, 0, 1) * trunk
    col = mix(col, np.clip(col * np.array([1.30, .80, .85]), 0, 1), red)
    trim = trunk & (row > 621) & (row < 646) & (red > .15)
    clasp = trunk & (nz > .2) & (np.abs(row - 468) < 19) & (x > -20) & (x < 14) & (z > 88)
    gilt |= trim | clasp
    gold = tone(.84, .62, .30) * np.clip(.45 + 1.25 * lum, .45, 1.15)[:, None]
    col = mix(col, gold, gilt * .92)
    # The cape: crimson wool with a woven gold border, and a dark lining
    t, a = (row - 231) / 569, ax / np.interp((row - 231) / 569, [0, .15, .5, 1], [96, 112, 138, 168])
    wool = tone(.46, .085, .10) * (.78 + .42 * blot)[:, None]
    wool = wool * (1 - .35 * ease(.72, 1, t) * noise(P, .05))[:, None]
    border = np.maximum(np.maximum(ease(.945, .955, a), ease(.950, .957, t)), 1 - ease(.028, .034, t))
    line = np.maximum(band(a, .915, .925, .004), band(t, .925, .933, .003))
    weave = .82 + .3 * (np.sin(row * .55) * np.sin(x * .55) > 0)
    wool = mix(wool, tone(.80, .58, .27) * weave[:, None], np.maximum(border, line))
    col = np.where(cape[:, None], wool, col)
    gilt |= cape & (np.maximum(border, line) > .5)
print('projected', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
plates = arm & (ax > 262) & (ax < 328) & (np.abs(warmth) < .09) & (value > .38)
buckle = trunk & (nz > .3) & (np.abs(row - 468) < 18) & (x > -18) & (x < 13) & (np.abs(warmth) < .08) & (value > .3)
leather = (leg & (row > 804)) | (trunk & (np.abs(row - 458) < 14)) | (arm & (ax > 254) & (ax < 336) & ~plates)
skinny = (hand & ~cuffed) | (face & (warmth > .17))
steel = helmet | plates | buckle
gloss = np.where(leather, .40, .13) + .13 * skinny
gloss = np.where(mail, .50, np.where(steel, .62, gloss))
gloss = np.where(arms, np.where(stuff == 1, .42, .66), gloss)
gloss = np.where(gilt, .62, gloss)
metal = np.where(mail, .38, np.where(steel, .62, 0.))
metal = np.where(arms & (stuff == 0), .8, metal)
metal = np.where(gilt, .72, metal)
metal = np.where(gilt & cape, .35, metal)
linear = np.where(col < .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4)
linear = linear * np.where(mail, 1.45, np.where(steel, 1.7, np.where(skinny, 1.12, .92)))[:, None] * (.95 + .1 * blot)[:, None]

# Relief from the light and dark of the pictures: rings, rivets, folds and stitches
shade = flat @ np.array([.3, .59, .11], np.float32)
soft = shade.copy()
for _ in range(2):
    soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
gy, gx = np.gradient(soft)
slope = np.stack([gx, gy], 2)
X, U, D = np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])
sf, sb, ss = cubic(slope + .5, fx + CX, fr) - .5, cubic(slope + .5, BACK - fx, fr) - .5, cubic(slope + .5, sx, row) - .5
tilt = (sf[:, :1] * X - sf[:, 1:] * U) * wf[:, None] + (-sb[:, :1] * X - sb[:, 1:] * U) * wb[:, None] \
    + (ss[:, :1] * D - ss[:, 1:] * U) * ws[:, None]
tilt = tilt * np.where(hand | arms | cape, 0, np.where(mail, 3.2, np.where(face, 1.2, np.where(steel, 1.2, 2.2))))[:, None]
grain = np.stack([noise(P + d, .8) for d in (0, np.array([.5, 0, 0]), np.array([0, .5, 0]), np.array([0, 0, .5]))], 1)
tilt = tilt + (grain[:, 1:] - grain[:, :1]) * np.where(arms | steel, .05, np.where(cape, .4, np.where(skinny, .1, .22)))[:, None]
tilt -= (tilt * N).sum(1, keepdims=True) * N
H = N - tilt
H /= np.linalg.norm(H, axis=1, keepdims=True)
B = np.cross(N, T) * BS
tangent = np.stack([(H * T).sum(1), (H * B).sum(1), np.maximum(.1, (H * N).sum(1))], 1)
tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)

save(name + 'Albedo', hit, np.where(linear < .0031308, linear * 12.92, 1.055 * np.clip(linear, 1e-6, 1) ** (1 / 2.4) - .055), (.3, .25, .22))
save(name + 'Normal', hit, tangent * .5 + .5, (.5, .5, 1))
save(name + 'Mask', hit, np.stack([metal, gloss, AO], 1), (0, .2, 1))
# Soft maps need fewer texels than the colours, and every soldier of the army loads these.
for kind in ('Normal', 'Mask'):
    img = bpy.data.images[name + kind]
    img.scale(1024, 1024)
    img.filepath_raw = str(root / f'Assets/StreamingAssets/Hero/{name}{kind}.png')
    img.save()
print('saved', clock())
