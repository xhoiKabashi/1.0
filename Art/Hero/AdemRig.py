"""Adem Jashari, stage 3: skeleton, weights and movement.

blender -b -P Art/Hero/AdemRig.py

Reads   Library/Hero/Adem.blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/Adem.bytes      (see HeroModel.cs)

The rifle hangs on a bone of its own. Rifleman.cs moves it and both hands follow.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

K = .00243          # sheet pixels to rig units
bpy.ops.wm.open_mainfile(filepath=str(work / 'Adem.blend'))
me = bpy.data.objects['Hero'].data
crisp(me, 4)

# Joints on the sheet: x towards his left, y up, z forward.
bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


bone('Hips', (0, 448, 2))
bone('Spine', (0, 492, 4), 'Hips')
bone('Spine1', (0, 550, 2), 'Spine')
bone('Spine2', (0, 616, -4), 'Spine1')
bone('Neck', (0, 742, -8), 'Spine2')
bone('Head', (0, 782, 0), 'Neck')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'Shoulder', (s * 34, 704, -22), 'Spine2')
    bone(k + 'Arm', (s * 112, 692, -33), k + 'Shoulder')
    bone(k + 'ForeArm', (s * 207, 608, -26), k + 'Arm')
    bone(k + 'Hand', (s * 306, 541, -6), k + 'ForeArm')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * 55, 438, 2), 'Hips')
    bone(k + 'Leg', (s * 72, 234, 0), k + 'UpLeg')
    bone(k + 'Foot', (s * 79, 62, -15), k + 'Leg')
    bone(k + 'ToeBase', (s * 91, 16, 46), k + 'Foot')
bone('Rifle', (0, 0, 0))
index = {b: i for i, b in enumerate(bones)}
rest = {b: p.copy() for b, p in joint.items()}
lean = {b: Quaternion((1, 0, 0, 0)) for b in bones}
for s, k in ((1, 'Left'), (-1, 'Right')):
    for a, b in (('Arm', 'ForeArm'), ('ForeArm', 'Hand')):
        v = joint[k + b] - joint[k + a]
        rest[k + b] = rest[k + a] + np.array([s * np.linalg.norm(v), 0, 0])
        lean[k + a] = Vector((s, 0, 0)).rotation_difference(Vector(v))
    lean[k + 'Hand'] = lean[k + 'ForeArm']

# -------------------------------------------------------------------- weights
nv = len(me.vertices)
co = np.empty(nv * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
x, y, z = co[:, 0], co[:, 2], -co[:, 1]
part = np.empty(nv, np.float32)
me.attributes['part'].data.foreach_get('value', part)
part = np.round(part)
ax, left, row = np.abs(x), x > 0, 1047 - y
W = np.zeros((nv, len(bones)))


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * left
        W[:, index['Right' + name]] += w * ~left
    else:
        W[:, index[name]] += w


trunk = (part == 0).astype(float)
S = joint['LeftArm']
aim = joint['LeftHand'] - S
along = (np.stack([ax, y, z], 1) - S) @ aim / np.linalg.norm(aim)
bend = np.linalg.norm(joint['LeftForeArm'] - S)
reach = ease(0, 1, (ax - np.interp(row, [300, 340, 400, 440], [100, 113, 119, 120])) / np.interp(row, [300, 340, 400, 440], [44, 28, 13, 10]))
reach = np.where(along > 95, (ax > 126).astype(float), reach) * trunk * (y > 470)
elbow = ease(bend - 32, bend + 32, along)
add('Arm', reach * (1 - elbow), True)
add('ForeArm', reach * elbow, True)
core = trunk - reach
pull = core * ease(54, 108, ax) * ease(650, 706, y) * .55
add('Shoulder', pull, True)
core = core - pull
# The skirt of the jacket goes with the thighs beneath it.
top, end = np.interp(ax, [0, 46], [432, 474]), np.interp(ax, [0, 46], [342, 384])
leg = core * ease(0, 1, (top - y) / (top - end))
core = core - leg
s2, s1, s0 = ease(568, 636, y), ease(514, 568, y), ease(464, 510, y)
add('Spine2', core * s2)
add('Spine1', core * s1 * (1 - s2))
add('Spine', core * s0 * (1 - s1) * (1 - s2))
add('Hips', core * (1 - s0) * (1 - s1) * (1 - s2))
mine = ease(-1, 1, x / np.interp(y, [320, 390], [8, 30]))
knee, ankle, toe = ease(266, 204, y), ease(84, 54, y), ease(24, 50, z) * (y < 66)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * (1 - knee))
    add(k + 'Leg', leg * m * knee * (1 - ankle))
    add(k + 'Foot', leg * m * knee * ankle * (1 - toe))
    add(k + 'ToeBase', leg * m * knee * ankle * toe)
head = (part == 1).astype(float)
nape = ease(258, 292, row) * (1 - ease(4, 18, z))
add('Neck', head * nape)
add('Head', head * (1 - nape))
add('Hand', (part == 2).astype(float), True)
glass = (part == 3) & (z > 84) & (y > 555)
add('Spine2', .6 * glass)
add('Spine1', .4 * glass)
add('Spine', .7 * ((part == 3) & ~glass))
add('Hips', .3 * ((part == 3) & ~glass))
add('Rifle', (part == 4).astype(float))
assert not W[y < 400][:, [index[s + b] for s in ('Left', 'Right') for b in ('Arm', 'ForeArm', 'Hand')]].any(), 'a leg follows an arm'
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export('Adem', me, bones, parent, joint, rest, lean, W, K, part >= 3)
