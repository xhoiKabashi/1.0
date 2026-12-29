"""The war horse, stage 3: skeleton, weights and export.

blender -b -P Art/Hero/HorseRig.py

Reads   Library/Hero/Warhorse.blend
Writes  Assets/StreamingAssets/Hero/Warhorse.bytes      (see HeroModel.cs; it has no clips)

Horseman.cs moves every bone. The bones of the legs have no parent: the feet are placed on the road and the
rest of a leg follows from there.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *
import HorseSculpt as made
from HorseSculpt import Place, p, STIRRUP, REIN

name, K = 'Warhorse', .00172                    # units to rig units: a little larger beside the rider than on the sheet
bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}.blend'))
me = bpy.data.objects['Hero'].data
for k in (5, 6, 7):
    crisp(me, k)
bones, parent, joint = [], {}, {}


def bone(name, at, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(at, float)


TAIL = [p(1160, 897), p(1232, 975), p(1258, 1140), p(1264, 1320)]
bone('Barrel', p(760, 1060))
bone('Rump', p(960, 960), 'Barrel')
bone('NeckLow', p(450, 950), 'Barrel')
bone('NeckHigh', p(345, 800), 'NeckLow')
bone('Skull', p(240, 700), 'NeckHigh')
for i, at in enumerate(TAIL):
    bone(f'Tail{i}', at, f'Tail{i - 1}' if i else 'Rump')
FORE = [(520, 1170), (527, 1480), (534, 1652)]
HIND = [(1085, 1010), (1034, 1235), (1184, 1428), (1187, 1655)]
for s, k in ((1, 'Left'), (-1, 'Right')):
    for n, (c, r) in zip(('Upper', 'Shin', 'Hoof'), FORE):
        bone(f'Fore{n}{k}', p(c, r, s * 95))
    for n, (c, r) in zip(('Thigh', 'Gaskin', 'Shin', 'Hoof'), HIND):
        bone(f'Hind{n}{k}', p(c, r, s * 102))
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone('Stirrup' + k, p(STIRRUP[0], STIRRUP[1], s * STIRRUP[2]), 'Barrel')
bone('Rein', p(*REIN), 'Barrel')
index = {b: i for i, b in enumerate(bones)}

nv = len(me.vertices)
co = np.empty(nv * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
part = np.empty(nv, np.float32)
me.attributes['part'].data.foreach_get('value', part)
part = np.round(part)


class At:
    x, y, z = co[:, 0], co[:, 2], -co[:, 1]


q = Place(At)
x, ax, col, row = q.x, q.ax, q.col, q.row
W = np.zeros((nv, len(bones)))


def add(name, w):
    W[:, index[name]] += w


def both(name, w):
    add(name + 'Left', w * (x > 0))
    add(name + 'Right', w * (x <= 0))


skin = np.isin(part, (0, 1, 3, 7)).astype(float)         # coat, mane, blanket and studs move alike
# Legs
fore = skin * (col < 640) * (col > 400)
hind = skin * (col > 900)
hip = np.where(part == 3, .55, 1.)
a = fore * ease(1090, 1225, row) * ease(18, 58, ax)
b = hind * np.maximum(ease(1150, 1290, row), .62 * ease(960, 1130, row) * ease(930, 1040, col)) * ease(14, 62, ax) * hip
knee, ankle = ease(1440, 1516, row), ease(1640, 1666, row)
both('ForeUpper', a * (1 - knee))
both('ForeShin', a * knee * (1 - ankle))
both('ForeHoof', a * knee * ankle)
stifle = ease(1175, 1290, row + .35 * (1100 - col))
hock, ankle = ease(1392, 1462, row), ease(1642, 1668, row)
both('HindThigh', b * (1 - stifle))
both('HindGaskin', b * stifle * (1 - hock))
both('HindShin', b * stifle * hock * (1 - ankle))
both('HindHoof', b * stifle * hock * ankle)
rest_ = skin - a - b
# Neck and head
up = np.array([245. - 480, 720. - 930])
long = np.hypot(*up)
s = ((col - 480) * up[0] + (row - 930) * up[1]) / long ** 2
low, high = ease(.0, .42, s), ease(.38, .80, s)
skull = ease(14, -24, col - np.interp(row, [640, 870], [250, 262])) * (row < 1000)
low, high = np.maximum(low, skull), np.maximum(high, skull)
add('Skull', rest_ * skull)
add('NeckHigh', rest_ * (1 - skull) * high)
add('NeckLow', rest_ * (1 - skull) * (1 - high) * low)
trunk = rest_ * (1 - skull) * (1 - high) * (1 - low)
back = ease(850, 1010, col)
add('Rump', trunk * back)
add('Barrel', trunk * (1 - back))
hair = (part == 2).astype(float)
u = np.interp(row, [900, 975, 1140, 1320], range(4))
for i in range(4):
    add(f'Tail{i}', hair * np.clip(1 - np.abs(u - i), 0, 1))
add('Barrel', (part == 4).astype(float))
add('StirrupLeft', (part == 5).astype(float))
add('StirrupRight', (part == 6).astype(float))
rein = part == 8
u = np.clip((col - 148) / (REIN[0] - 148), 0, 1)
add('Rein', rein * u)
add('Skull', rein * (1 - u))
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
rest = {b: v.copy() for b, v in joint.items()}
export(name, me, bones, parent, joint, rest, {b: Quaternion((1, 0, 0, 0)) for b in bones}, W, K, np.isin(part, (4, 5, 6, 7, 8)), wanted=())
