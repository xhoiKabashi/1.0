"""Isa Boletini, stage 2: join the parts, unwrap them and project the model sheet.

blender -b -P Art/Hero/IsaPaint.py

Reads   Library/Hero/IsaParts.blend and Art/Source/Isa-sheet.jpg
Writes  Library/Hero/Isa.blend and Library/Hero/Isa{Albedo,Normal,Mask}.png,
        copied to Assets/StreamingAssets/Hero

The three views share one scale with the sculpt, so a point on the body looks up its
colour by position. Places the sheet cannot show are continued from what it does show.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

(CX, FLOOR, CZ), BACK = frame(393.5, 1046., 1015.), 1606.5
me = opened('Isa', (266, 503, -5), (184, 606, -25))
flat = load('Isa', lambda s: (s.max(2) < .47) | (s[..., 0] - s[..., 2] > .035), (130, 1055))
q, hit = raster(me)
x, y, z = q[:, 0], q[:, 2], -q[:, 1]
N = q[:, 3:6] / np.linalg.norm(q[:, 3:6], axis=1, keepdims=True)
T, BS, AO, part = q[:, 6:9], np.sign(q[:, 9:10]), q[:, 10], np.round(q[:, 11])
nx, nz = N[:, 0], -N[:, 1]
row, ax = FLOOR - y, np.abs(x)
print('raster', clock(), 'coverage', round(hit.mean(), 3))


# ---------------------------------------------------------------------- project
lum = flat @ np.array([.3, .59, .11], np.float32)
soft = lum.copy()
for _ in range(2):
    soft = (soft + sum(np.roll(soft, d, a) for d in (1, -1) for a in (0, 1))) / 5
gy, gx = np.gradient(soft)
slope = np.stack([gx, gy], 2)

is_head, is_hand = part == 1, part == 2
arm = ~is_head & ~is_hand & (ax > np.interp(row, [285, 300, 340, 420, 560], [96, 101, 104, 108, 112])) & (row < 575)
trunk = ~is_head & ~is_hand & ~arm
fx, fr = x.copy(), row.copy()
# Under the arms the sheet shows only the dark armhole, seen edge on. Continue the plain wool.
flank = trunk & (row > 300) & (row < 482)
plain = np.where(x > 0, np.interp(row, [338, 350], [76, 85]), 85)
k = ease(.68, .78, np.abs(nx)) * flank * ease(334, 352, row) * (1 - ease(.25, .45, N[:, 2]))
# On top of the shoulders, too, the edge of the armhole would smear.
k = np.maximum(k, ease(.55, .72, N[:, 2]) * ease(60, 78, ax) * trunk * (row < 345))
fx = fx * (1 - k) + np.sign(x) * np.minimum(ax, plain) * k
# The trim of the armhole is drawn onto the seam below, so keep its projection out.
vest = trunk & (nz > -.3) & (row > 280) & (row < 412)
fx = np.where(vest, np.sign(x) * np.minimum(np.abs(fx), 81), fx)
# Between the legs the sheet shows its background.
fork = trunk & (row > 645)
fx = np.where(fork, np.sign(x) * np.maximum(np.abs(fx), np.interp(row, [645, 664, 760], [0, 10, 24])), fx)
# The scabbard is a solid piece now. Behind it, borrow the clean side of the sash and trousers.
rod = [np.array(v, float) for v in ((58, 488, 66), (98, 460, 60), (131, 440, 48))]
reach = np.full(len(x), 99.)
for a, b in zip(rod, rod[1:]):
    d = b - a
    t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / d.dot(d), 0, 1)
    reach = np.minimum(reach, np.sqrt((x - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2))
scabbard = trunk & (reach < 10)
behind = trunk & ~scabbard & (x > 40) & (row > 558) & (row < 650)
fx = np.where(behind, -fx, fx)
# The drawing lights one half of the face. Use that half twice, to leave the light to the game.
fx = np.where(is_head, -np.abs(fx), fx)
front, rear = cubic(flat, fx + CX, fr), cubic(flat, BACK - fx, fr)
# Carry the row of cartridges round the hips.
k = (ease(.45, .6, np.abs(nx)) * trunk * ease(508, 511, row) * (1 - ease(558, 562, row)))[:, None]
c = 299 + (z + 400) % 77
loop = cubic(flat, c, row + (c - 300) * .19 - 2)
front, rear = front * (1 - k) + loop * k, rear * (1 - k) + loop * k
# His hand hides the hip in the side view, so the seam below it is mirrored upwards.
rs = np.where(trunk & (row < 650), 1300 - row, row)
side = cubic(flat, CZ - z, rs)
wf, wb = np.maximum(nz, 0) ** 2 + 1e-4, np.maximum(-nz, 0) ** 2 + 1e-4
outer = nx * np.sign(x)
ws = np.where(trunk, ease(.60, .84, outer) * ease(576, 584, row) * 30, 0)
# The arm hangs in the same place in the side view.
middle = np.interp(row, [342, 440, 543], [-29, -25, -5])
ws = np.where(arm, ease(.42, .66, outer) * ease(318, 340, row) * (1 - ease(552, 560, row)) * (1 - ease(17, 25, np.abs(z - middle))) * 12, ws)
ws = np.where(is_head, ease(.62, .86, np.abs(nx)) * (1 - ease(28, 42, z)) * 30, ws)
# The far shoe hides behind the near one in the side view.
total = wf + wb + ws
wf, wb, ws = wf / total, wb / total, ws / total
col = front * wf[:, None] + rear * wb[:, None] + side * ws[:, None]
# Tops and undersides have no view of their own: use the view they lean towards, softened.
print('projected', clock())


P = q[:, :3]
blot = .5 * noise(P, .11) + .3 * noise(P, .27) + .2 * noise(P, .6)
skin = np.array([.80, .565, .425], np.float32)
hand = skin * (.86 + .25 * blot)[:, None]
hand = hand * (1 - (1 - ease(.45, .95, AO))[:, None] * np.array([.35, .5, .55]))
col = np.where(is_hand[:, None], hand, col)
# Felt of the plis: one even colour with the drawn rim
rim = row - (186 + (61 - z) * .352 + (ax / 45) ** 2 * 1.5)
felt = (is_head * (1 - ease(-5, -2, rim)) * .88)[:, None]
col = col * (1 - felt) + np.array([.90, .865, .785]) * felt * (.94 + .1 * blot)[:, None]
# Moustache: dark strands wherever its solid shape is
locks = [((1, 246, 950), 5.6), ((11, 248, 951), 6.6), ((20, 253, 957), 5), ((27, 255.5, 965), 2.9), ((31, 252, 969), 1.4)]
gap = np.full(len(x), 99.)
for (a, ra), (b, rb) in zip(locks, locks[1:]):
    a, b = np.array((a[0], FLOOR - a[1], CZ - a[2])), np.array((b[0], FLOOR - b[1], CZ - b[2]))
    d = b - a
    t = np.clip(((ax - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / d.dot(d), 0, 1)
    gap = np.minimum(gap, np.sqrt((ax - a[0] - t * d[0]) ** 2 + (y - a[1] - t * d[1]) ** 2 + (z - a[2] - t * d[2]) ** 2) - ra - (rb - ra) * t)
strand = .5 + .5 * np.sin(ax * .55 + y * 2.3 + 3 * noise(P, .25))
hairy = (is_head * (1 - ease(.5, 1.3, gap)))[:, None]
col = col * (1 - hairy) + (np.array([.125, .10, .088]) * (.75 + .75 * strand)[:, None]) * hairy
# Trim of the armhole: a dark band, then a cream cord and a row of scallops
seam = np.interp(row, [285, 300, 340, 420], [96, 101, 104, 108]) - ax
ink = ease(-1, 0, seam) * (1 - ease(9, 10, seam))
scallop = np.abs(seam - 13.2 - 2.6 * np.abs(np.sin(np.pi * row / 6.5)))
ink = np.maximum(ink * (.94 + .06 * np.sin(seam * 2.1)), 1 - ease(.5, 1.25, scallop))
ink = (ink * trunk * ease(-.3, -.1, nz) * ease(284, 290, row) * (1 - ease(422, 432, row)))[:, None]
col = col * (1 - ink) + np.array([.165, .17, .165]) * (.9 + .25 * blot)[:, None] * ink
# Throat and neck
throat = trunk & (ax < np.interp(row, [276, 300, 338], [30, 22, 2])) & (nz > .2) & (row < 338)
neck = np.where(throat, .6, is_head * ease(280, 290, row))[:, None]
col = col * (1 - neck) + np.array([.70, .475, .36]) * (.92 + .14 * blot)[:, None] * neck
# Soles are leather
sole = trunk & (row > 1040) & (N[:, 2] < -.5)
col[sole] = (.24, .17, .13)

# --------------------------------------------------------------------- materials
value, warmth = col.max(1), col[:, 0] - col[:, 2]
leather = trunk & ~throat & (warmth > .13) & (value < .72)
brass = trunk & ~throat & (row > 335) & (row < 565) & (warmth > .22) & (value > .56) & (col[:, 1] > .40)
steel = trunk & (row > 485) & (row < 612) & (nz > .2) & (np.abs(warmth) < .07) & (value > .28) & (value < .75) & \
    (np.abs((row - 500) - (fx + CX - 372) * .66) < 30) & (fx + CX > 335) & (fx + CX < 505)
skinny = is_hand | throat | (is_head & (warmth > .15) & (row > 185))
gloss = np.where(leather, .42, .16) + .10 * skinny
gloss = np.where(is_head & (value < .33), .38, gloss)
gloss = np.where(brass, .62, np.where(steel, .60, gloss))
metal = np.where(brass, .75, np.where(steel, .8, 0.))
linear = np.where(col < .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4)
# Wool under the game's bright sun would clip to white.
cream = ease(.62, .85, value) * (1 - np.clip(warmth * 3, 0, 1))
linear = linear * (1 - .20 * cream * ~is_hand)[:, None] * (.93 + .14 * blot)[:, None]
linear = np.where(brass[:, None], linear * np.array([1.35, 1.12, .7]), linear)

# Relief: shallow grooves along the ink lines, and a weave in the cloth.
X, U, D = np.array([1, 0, 0.]), np.array([0, 0, 1.]), np.array([0, 1, 0.])
sf, sb, ss = cubic(slope + .5, fx + CX, fr) - .5, cubic(slope + .5, BACK - fx, fr) - .5, cubic(slope + .5, CZ - z, rs) - .5
tilt = (sf[:, :1] * X - sf[:, 1:] * U) * wf[:, None] + (-sb[:, :1] * X - sb[:, 1:] * U) * wb[:, None] \
    + (ss[:, :1] * D - ss[:, 1:] * U) * ws[:, None]
tilt = tilt * np.where(is_head, 1.1, 2.4)[:, None] * ~is_hand[:, None]
cloth = ~leather & ~skinny & ~brass & ~steel
grain = np.stack([noise(P + d, .8) for d in (0, np.array([.5, 0, 0]), np.array([0, .5, 0]), np.array([0, 0, .5]))], 1)
tilt = tilt + (grain[:, 1:] - grain[:, :1]) * (.35 * cloth + .12)[:, None]
tilt -= (tilt * N).sum(1, keepdims=True) * N
H = N - tilt
H /= np.linalg.norm(H, axis=1, keepdims=True)
B = np.cross(N, T) * BS
tangent = np.stack([(H * T).sum(1), (H * B).sum(1), np.maximum(.1, (H * N).sum(1))], 1)
tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)


save('IsaAlbedo', hit, np.where(linear < .0031308, linear * 12.92, 1.055 * np.clip(linear, 1e-6, 1) ** (1 / 2.4) - .055), (.5, .45, .4))
save('IsaNormal', hit, tangent * .5 + .5, (.5, .5, 1))
save('IsaMask', hit, np.stack([metal, gloss, AO], 1), (0, .2, 1))
print('saved', clock())
