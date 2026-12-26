"""The Serbian man-at-arms, stage 3: skeleton, weights and movement.

blender -b -P Art/Hero/SerbRig.py
blender -b -P Art/Hero/SerbRig.py -- chief

Reads   Library/Hero/Serb[Chief].blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/Serb[Chief].bytes      (see HeroModel.cs)

The crossbow or sword hangs on a bone of its own. ArmsMan.cs moves it and the hands follow. The
commander's cape has the same five chains as Kastrioti's.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *

chief = 'chief' in sys.argv
name = 'SerbChief' if chief else 'Serb'
K = .00234          # sheet pixels to rig units
FLOOR = 988.
bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}.blend'))
me = bpy.data.objects['Hero'].data
crisp(me, 4)

# Joints on the sheet: x towards his left, y up, z forward.
bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


bone('Hips', (0, 450, 6))
bone('Spine', (0, 500, 8), 'Hips')
bone('Spine1', (0, 560, 6), 'Spine')
bone('Spine2', (0, 630, 0), 'Spine1')
bone('Neck', (0, 752, -4), 'Spine2')
bone('Head', (0, 792, 2), 'Neck')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'Shoulder', (s * 34, 716, -16), 'Spine2')
    bone(k + 'Arm', (s * 104, 698, -19), k + 'Shoulder')
    bone(k + 'ForeArm', (s * 228, 691, -19), k + 'Arm')
    bone(k + 'Hand', (s * 352, 686, -19), k + 'ForeArm')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * 55, 438, 6), 'Hips')
    bone(k + 'Leg', (s * 68, 232, -8), k + 'UpLeg')
    bone(k + 'Foot', (s * 74, 58, -16), k + 'Leg')
    bone(k + 'ToeBase', (s * 87, 15, 42), k + 'Foot')
bone('Weapon', (0, 0, 0))
ROWS = [735, 610, 500, 380, 250]
HALF = lambda y: np.interp(FLOOR - y, [231, 316, 515, 800], [94, 112, 138, 168])
BACK = lambda y: np.interp(FLOOR - y, [234, 277, 373, 572, 800], [-76, -92, -106, -118, -144])
if chief:
    for c in range(5):
        for r, y0 in enumerate(ROWS):
            bone(f'Cape{c}{r}', ((c / 2 - 1) * HALF(y0), y0, BACK(y0)), f'Cape{c}{r - 1}' if r else 'Spine2')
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
ax, left, row = np.abs(x), x > 0, FLOOR - y
W = np.zeros((nv, len(bones)))


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * left
        W[:, index['Right' + name]] += w * ~left
    else:
        W[:, index[name]] += w


trunk = (part == 0).astype(float)
reach = ease(86, 130, ax) * trunk * (row < 372)
elbow = ease(204, 252, ax)
add('Arm', reach * (1 - elbow), True)
add('ForeArm', reach * elbow, True)
core = trunk - reach
pull = core * ease(46, 100, ax) * ease(655, 715, y) * .6
add('Shoulder', pull, True)
core = core - pull
# The skirts follow the thighs a little; the legs follow them entirely.
limb = ease(0, 1, (row - 690) / 6)
inside = (row > 575) & (row <= 690) & (np.abs(z + 2) < 47) & (np.abs(ax - 58) < 46)
skirt = np.where(inside, .85, .62) * ease(530, 670, row)
leg = core * np.maximum(limb, skirt)
core = core - leg
s2, s1, s0 = ease(580, 650, y), ease(530, 585, y), ease(484, 530, y)
add('Spine2', core * s2)
add('Spine1', core * s1 * (1 - s2))
add('Spine', core * s0 * (1 - s1) * (1 - s2))
add('Hips', core * (1 - s0) * (1 - s1) * (1 - s2))
mine = ease(-1, 1, x / np.interp(y, [290, 420], [8, 60]))
knee, ankle, toe = ease(262, 202, y), ease(80, 50, y), ease(22, 48, z) * (y < 62)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * (1 - knee))
    add(k + 'Leg', leg * m * knee * (1 - ankle))
    add(k + 'Foot', leg * m * knee * ankle * (1 - toe))
    add(k + 'ToeBase', leg * m * knee * ankle * toe)
# The hood stays on the shoulders and turns with the head above them.
head = (part == 1).astype(float)
lap = ease(208, 240, row) * head * (1 - ease(20, 45, z) * (ax < 40) * (row < 240))
nape = (head - lap) * ease(186, 214, row) * (1 - ease(10, 36, z))
add('Spine2', lap)
add('Neck', nape)
add('Head', head - lap - nape)
add('Hand', (part == 2).astype(float), True)
add('Weapon', (part == 4).astype(float))
if chief:
    cape = part == 3
    u = np.clip(x / HALF(y), -1, 1) * 2 + 2
    c0 = np.minimum(np.floor(u).astype(int), 3)
    cu = u - c0
    middle = [(a + b) / 2 for a, b in zip(ROWS, ROWS[1:])]
    r = np.interp(-y, [-m for m in middle], range(4))
    r0 = np.minimum(np.floor(r).astype(int), 2)
    ru = r - r0
    for dc, wc in ((0, 1 - cu), (1, cu)):
        for dr, wr in ((0, 1 - ru), (1, ru)):
            W[np.arange(nv), index['Cape00'] + (c0 + dc) * 5 + r0 + dr] += cape * wc * wr
assert not W[y < 400][:, [index[s + b] for s in ('Left', 'Right') for b in ('Arm', 'ForeArm', 'Hand')]].any(), 'a leg follows an arm'
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export(name, me, bones, parent, joint, rest, lean, W, K, part >= 3)
