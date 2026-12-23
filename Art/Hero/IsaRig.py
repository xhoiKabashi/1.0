"""Isa Boletini, stage 3: skeleton, weights and movement.

blender -b -P Art/Hero/IsaRig.py

Reads   Library/Hero/Isa.blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/Isa.bytes      (same format, see HeroModel.cs)

The sheet shows him with lowered arms, while the clips start from a T-pose. Each bone
therefore stores two places: its rest in the T-pose and where the mesh was modelled.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

K = .00243          # sheet pixels to rig units
bpy.ops.wm.open_mainfile(filepath=str(work / 'Isa.blend'))
me = bpy.data.objects['Hero'].data

# ------------------------------------------------------------------- skeleton
# Joints on the sheet: x towards his left, y up, z forward.
bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


bone('Hips', (0, 446, 0))
bone('Spine', (0, 490, 0), 'Hips')
bone('Spine1', (0, 548, -4), 'Spine')
bone('Spine2', (0, 612, -8), 'Spine1')
bone('Neck', (0, 738, -4), 'Spine2')
bone('Head', (0, 780, 4), 'Neck')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'Shoulder', (s * 30, 712, -14), 'Spine2')
    bone(k + 'Arm', (s * 101, 704, -29), k + 'Shoulder')
    bone(k + 'ForeArm', (s * 184, 606, -25), k + 'Arm')
    bone(k + 'Hand', (s * 266, 503, -5), k + 'ForeArm')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * 53, 436, 0), 'Hips')
    bone(k + 'Leg', (s * 73, 236, -8), k + 'UpLeg')
    bone(k + 'Foot', (s * 80, 58, -24), k + 'Leg')
    bone(k + 'ToeBase', (s * 98, 16, 34), k + 'Foot')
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
ax, left, row = np.abs(x), x > 0, 1046 - y
W = np.zeros((nv, len(bones)))


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * left
        W[:, index['Right' + name]] += w * ~left
    else:
        W[:, index[name]] += w


trunk = (part == 0).astype(float)
S = np.array([101, 704, -29.])
aim = joint['LeftHand'] - S
along = (np.stack([ax, y, z], 1) - S) @ aim / np.linalg.norm(aim)
bend = np.linalg.norm(joint['LeftForeArm'] - S)
reach = ease(0, 1, (ax - np.interp(row, [300, 340, 400], [84, 95, 103])) / np.interp(row, [300, 340, 400], [42, 26, 11])) * (row < 575)
reach = np.where(along > 95, (ax > 112).astype(float), reach) * trunk * (y > 470)
elbow = ease(bend - 32, bend + 32, along)
add('Arm', reach * (1 - elbow), True)
add('ForeArm', reach * elbow, True)
core = trunk - reach
pull = core * ease(48, 96, ax) * ease(655, 715, y) * .55
add('Shoulder', pull, True)
core = core - pull
# The fork of the trousers stays with the hips longer than the outside of the thigh.
t = np.clip((y - np.interp(ax, [0, 42], [430, 468])) / (np.interp(ax, [0, 42], [346, 386]) - np.interp(ax, [0, 42], [430, 468])), 0, 1)
leg = core * t * t * (3 - 2 * t)
scabbard = (x > 45) & (y > 428) & (y < 500) & (z > np.interp(x, [60, 131], [62, 38]))
leg = np.where(scabbard, 0, leg)
core = core - leg
s2, s1, s0 = ease(566, 632, y), ease(512, 566, y), ease(462, 508, y)
add('Spine2', core * s2)
add('Spine1', core * s1 * (1 - s2))
add('Spine', core * s0 * (1 - s1) * (1 - s2))
add('Hips', core * (1 - s0) * (1 - s1) * (1 - s2))
mine = ease(-1, 1, x / np.interp(y, [330, 390], [8, 28]))
knee, ankle, toe = ease(266, 206, y), ease(74, 50, y), ease(20, 42, z) * (y < 60)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * (1 - knee))
    add(k + 'Leg', leg * m * knee * (1 - ankle))
    add(k + 'Foot', leg * m * knee * ankle * (1 - toe))
    add(k + 'ToeBase', leg * m * knee * ankle * toe)
head = (part == 1).astype(float)
nape = ease(262, 292, row) * (1 - ease(26, 40, z))
add('Neck', head * nape)
add('Head', head * (1 - nape))
add('Hand', (part == 2).astype(float), True)
assert not W[y < 400][:, [index[s + b] for s in ('Left', 'Right') for b in ('Arm', 'ForeArm', 'Hand')]].any(), 'a leg follows an arm'
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export('Isa', me, bones, parent, joint, rest, lean, W, K)
