"""Adem Jashari, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/AdemPaint.py

Reads   Library/Hero/AdemParts.blend and Art/Source/Adem-sheet.jpg
Writes  Library/Hero/Adem.blend and Assets/StreamingAssets/Hero/Adem{Albedo,Normal,Mask}.png

Drawn details come from the sheet. Where a surface turns away from all three views the
camouflage continues as a pattern in space, in the colours of the drawing.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

(CX, FLOOR, CZ), BACK = frame(438.5, 1047., 1018.), 1562.
me = opened('Adem', (306, 541, -6), (207, 608, -26), (('Gear', 3, 1.5), ('Rifle', 4, 1.6)))
crisp(me, 4)
flat = load('Adem', lambda s: (s.max(2) < .62) | (s.max(2) - s.min(2) > .09), (130, 1056))
q, hit = raster(me, 'stuff')
x, y, z = q[:, 0], q[:, 2], -q[:, 1]
N = q[:, 3:6] / np.linalg.norm(q[:, 3:6], axis=1, keepdims=True)
T, BS, AO, part, stuff = q[:, 6:9], np.sign(q[:, 9:10]), q[:, 10], np.round(q[:, 11]), np.round(q[:, 12])
nx, nz, nu = N[:, 0], -N[:, 1], N[:, 2]
row, ax, col0 = FLOOR - y, np.abs(x), x + CX
outer = nx * np.sign(x)
P = q[:, :3]
print('raster', clock(), 'coverage', round(hit.mean(), 3))

cloth, head, hand, gear, gun = (part == i for i in range(5))
arm = cloth & (row < 570) & (ax > np.interp(row, [300, 320, 440, 500], [128, 132, 126, 126]))
boot = cloth & (row > 925)
trunk = cloth & ~arm & ~boot
mix = lambda a, b, k: a * (1 - k)[:, None] + b * k[:, None]
tone = lambda *c: np.tile(np.array(c, np.float32), (len(x), 1))

# ------------------------------------------------------------- patterns in space
blot = .5 * noise(P, .11) + .3 * noise(P, .27) + .2 * noise(P, .6)


def field(seed, f):
    p = P * np.array([.8, .8, 1.35]) + seed
    return .62 * noise(p, f) + .27 * noise(p + 9, f * 2.3) + .11 * noise(p + 31, f * 5)


camo = tone(.35, .405, .235)
for seed, f, limit, colour in ((11, .040, .555, (.60, .555, .375)), (57, .036, .56, (.39, .30, .21)), (93, .047, .625, (.215, .22, .175))):
    n = field(seed, f)
    camo = mix(camo, tone(*colour), ease(limit - .012, limit + .012, n))
camo *= (.90 + .2 * blot)[:, None]
leather = tone(.37, .225, .145) * (.80 + .4 * blot)[:, None]
skin = tone(.78, .53, .39) * (.86 + .25 * blot)[:, None]
fur = tone(.215, .175, .145) * (.75 + .5 * noise(P * np.array([1, 1, .25]), .9))[:, None]

# ---------------------------------------------------------------------- project
fx, fr = x.copy(), row.copy()
# Behind the binoculars the shirt continues; its lower part is drawn clean.
hidden = trunk & (nz > 0) & (ax < 55) & (row > 398) & (row < 497)
fr = np.where(hidden, 499 + (row - 398) * .2, fr)
# Between the legs the sheet shows its page.
fork = trunk & (row > 655)
fx = np.where(fork, np.sign(x) * np.maximum(np.abs(fx), np.interp(row, [655, 690, 925], [0, 8, 36])), fx)
# The hair stands out beside the temples, where the side view shows the forehead.
sx = CZ - z
edge = np.interp(row, [150, 165, 180, 192, 215], [990, 1003, 1003, 997, 1006])
sx = np.where(head & (ax > np.interp(row, [150, 165, 185, 205], [26, 31, 37, 41])) & (row < 222), edge + np.abs(sx - edge), sx)
front, rear, side = cubic(flat, fx + CX, fr), cubic(flat, BACK - fx, fr), cubic(flat, sx, row)
wf, wb = np.maximum(nz, 0) ** 2 + 1e-4, np.maximum(-nz, 0) ** 2 + 1e-4
ws = np.where(trunk & (row > 652), ease(.55, .8, outer) * 30, 0)
ws = np.where(boot, ease(.55, .8, np.abs(nx)) * 30, ws)
cheek = np.maximum(ease(36, 42.5, ax), 1 - ease(24, 44, z))
ws = np.where(head, ease(.5, .82, np.abs(nx)) * cheek ** 2 * 12, ws)
total = wf + wb + ws
wf, wb, ws = wf / total, wb / total, ws / total
col = front * wf[:, None] + rear * wb[:, None] + side * ws[:, None]

# Cloth that faces neither view
free = (1 - ease(.34, .60, np.abs(nz))) * (arm | trunk) * (1 - np.minimum(1, ws * 1.2))
col = mix(col, camo, free)
# The beard and hair hang over the collar in the drawing, the pouches over the jacket.
ink = col.max(1)
under = trunk & (((row < 304) & (ax < 57) & (nz > -.2) & ((ink < .27) | (row < 284))) | ((row < 274) & (nz < .1)))
girdle = row - np.interp(z, [-70, 92], [524, 549])
belt = trunk & (np.abs(girdle) < 14.5)
packed = trunk & ~belt & (row > 500) & (row < 612) & (((ax > 50) & (row < 577)) | (ax > 108))
col = mix(col, camo, np.maximum(under, packed).astype(float))
strap = np.maximum(1 - ease(.5, .7, np.abs(nz)), ((ax > 54) & (nz > -.3)).astype(float)) * belt
col = mix(col, leather, strap)
# Bare throat and chest
inside = np.interp(row, [262, 286, 362], [36, 34, 1]) - ax
bare = trunk & (nz > 0) & (row < 364) & (z < np.interp(row, [262, 300, 362], [60, 62, 84]))
col = mix(col, skin * np.array([.96, .92, .9]), ease(0, 2, inside) * bare * (1 - ease(306, 318, row)))
col = mix(col, skin, (head & ((row > 262) & (z < 12) | (row > 306))).astype(float))
col = mix(col, fur, head * ease(.45, .7, -nu) * (row > 262) * (z > 8))
col = np.where(hand[:, None], skin * (1 - (1 - ease(.45, .95, AO))[:, None] * np.array([.35, .5, .55])), col)
# Boots: rubber soles
sole = boot & (row > 1031)
col[sole] = (.085, .083, .08)
inner = boot & (outer < -.55)
col = mix(col, tone(.17, .168, .165) * (.8 + .4 * blot)[:, None], inner * .6)

# The emblem on his left arm is drawn from the side.
d = np.array([89., -61.]) / np.hypot(89, 61)
along = (x - 112) * d[0] + (y - 692) * d[1]
u, v = (z + 31.5) / 18.7, (along - 53) / 27.
shield = np.maximum(np.abs(u), np.maximum(-v, v + np.maximum(0, np.abs(u) - .05) * .22 + .0))
ghost = arm & (x > 0) & (np.abs(along - 53) < 40) & (nz > -.75) & (col[:, 0] > col[:, 1] * 1.45)
ghost |= arm & (x > 0) & (col0 > 580) & (col0 < 642) & (row > 334) & (row < 390) & (np.abs(nz) > .2)
col = mix(col, camo, ghost.astype(float))
badge = arm & (x > 0) & (nx * -d[1] + nu * d[0] > .25) & (shield < .97)
emblem = cubic(flat, 1049.6 - (z + 31.5), 372.5 + (along - 53))
col = np.where(badge[:, None], emblem, col)

# Pouches and binoculars
metalwork = gear & (z > 84) & (row < 492) & (ax < 54)
iron = tone(.19, .19, .195) * (.85 + .3 * blot)[:, None]
face = ease(.35, .6, nz) * gear
seen = mix(np.where(metalwork[:, None], iron, leather), front, face)
seen = np.where((gear & ~metalwork & (seen[:, 1] > seen[:, 0] * .93) & (seen.max(1) < .7))[:, None], leather, seen)
col = np.where(gear[:, None], seen, col)

# The rifle: blued steel worn at the corners, and oiled laminate
wear = ease(.4, .8, noise(P, .7)) * ease(.93, 1, AO) * .3
grain = noise(P * np.array([1, .06, 1.]), .55) * .6 + .4 * np.sin((P[:, 2] + 2.2 * noise(P, .05) * 6) * 1.9 + P[:, 0] * .3) * .5 + .2
wood = tone(.46, .215, .095) * (.62 + .62 * grain)[:, None]
steel = mix(tone(.135, .14, .155) * (.85 + .3 * blot)[:, None], tone(.42, .42, .43), wear * .45)
rifle = np.where((stuff == 1)[:, None], wood, np.where((stuff == 2)[:, None], tone(.03, .03, .03), np.where((stuff == 3)[:, None], tone(.55, .55, .55), steel)))
col = np.where(gun[:, None], rifle, col)
print('projected', clock())

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
hide = (belt & (warmth > .10)) | (gear & ~metalwork)
buckle = cloth & (nz > .2) & (np.abs(row - 551) < 20) & (np.abs(x) < 17) & (np.abs(warmth) < .06) & (value > .3)
stud = gear & ~metalwork & (np.abs(warmth) < .09) & (value > .5)
skinny = hand | (bare & (inside > 0)) | (head & (warmth > .17))
gloss = np.where(hide, .42, .14) + .11 * skinny
gloss = np.where(head & (value < .42) & ~skinny, .36, gloss)
gloss = np.where(boot, np.where(sole, .22, .46), gloss)
gloss = np.where(metalwork, .50, np.where(buckle | stud, .62, gloss))
gloss = np.where(gun, np.where(stuff == 1, .50, .56), gloss)
metal = np.where(buckle | stud, .8, np.where(metalwork, .25, 0.))
metal = np.where(gun & (stuff != 1), .82, metal)
linear = np.where(col < .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4)
linear = linear * (.93 + .14 * blot)[:, None]
linear = np.where((gun & (stuff == 0))[:, None], linear * 2.6 + .012, linear)       # metals show their colour only in reflections

# Relief: shallow grooves along the ink lines, a weave in the cloth and strands in the hair
lum = flat @ np.array([.3, .59, .11], np.float32)
soft = lum.copy()
for _ in range(2):
    soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
gy, gx = np.gradient(soft)
slope = np.stack([gx, gy], 2)
X, U, D = np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])
sf, sb, ss = cubic(slope + .5, fx + CX, fr) - .5, cubic(slope + .5, BACK - fx, fr) - .5, cubic(slope + .5, sx, row) - .5
tilt = (sf[:, :1] * X - sf[:, 1:] * U) * wf[:, None] + (-sb[:, :1] * X - sb[:, 1:] * U) * wb[:, None] \
    + (ss[:, :1] * D - ss[:, 1:] * U) * ws[:, None]
hairy = head & (value < .45) & ~skinny
# The blotches of the camouflage are flat: only its thin dark lines may press into the cloth.
drawn = (1 - free) * ~(under | packed | hand | gun | badge | ghost) * (1 - strap)
tilt = tilt * (drawn * np.where(head, np.where(hairy, 1.7, .55), np.where(cloth & ~boot, .75, 1.3)))[:, None]
grain = np.stack([noise(P + d, .8) for d in (0, np.array([.5, 0, 0]), np.array([0, .5, 0]), np.array([0, 0, .5]))], 1)
tilt = tilt + (grain[:, 1:] - grain[:, :1]) * np.where(gun, .05, np.where(cloth & ~boot & ~belt, .42, .14))[:, None]
tilt -= (tilt * N).sum(1, keepdims=True) * N
H = N - tilt
H /= np.linalg.norm(H, axis=1, keepdims=True)
B = np.cross(N, T) * BS
tangent = np.stack([(H * T).sum(1), (H * B).sum(1), np.maximum(.1, (H * N).sum(1))], 1)
tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)

save('AdemAlbedo', hit, np.where(linear < .0031308, linear * 12.92, 1.055 * np.clip(linear, 1e-6, 1) ** (1 / 2.4) - .055), (.35, .4, .25))
save('AdemNormal', hit, tangent * .5 + .5, (.5, .5, 1))
save('AdemMask', hit, np.stack([metal, gloss, AO], 1), (0, .2, 1))
print('saved', clock())
