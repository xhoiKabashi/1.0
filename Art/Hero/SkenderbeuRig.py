"""Skënderbeu from his model sheet, stage 3: skeleton, weights and movement.

blender -b -P Art/Hero/SkenderbeuRig.py

Reads   Library/Hero/Kastrioti.blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/Kastrioti.bytes      (see HeroModel.cs)

All soldiers take their clips from this file, so it keeps every clip and all bones that they move, the
fingers too, though his fists are closed for good. The sword and the shield have bones of their own.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Sheet import *
from SkenderbeuSheet import *

K = .00262          # units to rig units
bpy.ops.wm.open_mainfile(filepath=str(work / 'Kastrioti.blend'))
me = bpy.data.objects['Hero'].data
crisp(me, 4)
crisp(me, 6)

# Joints on the sheet: x towards his left, y up, z forward.
parent, joint = {}, {}


def bone(name, p, up=None):
    parent[name] = up
    joint[name] = np.array(p, float)


on = lambda x, row, z: (x, Y(row), z)
bone('Hips', on(0, 555, 2))
bone('Spine', on(0, 505, 4), 'Hips')
bone('Spine1', on(0, 455, 2), 'Spine')
bone('Spine2', on(0, 390, -4), 'Spine1')
bone('Neck', on(0, 265, -8), 'Spine2')
bone('Head', on(0, 235, -2), 'Neck')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'Shoulder', on(s * 34, 284, -16), 'Spine2')
    for b, i, up in (('Arm', 0, 'Shoulder'), ('ForeArm', 2, 'Arm'), ('Hand', -1, 'ForeArm')):
        a = ARM[i]
        bone(k + b, on(s * a[0], a[1], a[2]), k + up)
    for f, finger in enumerate(('Thumb', 'Index', 'Pinky')):
        for i in (1, 2, 3):
            bone(f'{k}Hand{finger}{i}', joint[k + 'Hand'] + (s * (8 + 9 * i), -10 - 10 * i, 14 - 14 * f), f'{k}Hand{finger}{i - 1}' if i > 1 else k + 'Hand')
    bone(k + 'UpLeg', on(s * 52, 563, 0), 'Hips')
    bone(k + 'Leg', on(s * 88, 760, -8), k + 'UpLeg')
    bone(k + 'Foot', on(s * 100, 935, -36), k + 'Leg')
    bone(k + 'ToeBase', on(s * 118, 972, 18), k + 'Foot')
order = motions()[0]                    # the clips store the bones in this order
assert set(order) == set(joint), set(order) ^ set(joint)
bone('Weapon', (0, 0, 0), 'RightHand')
bone('Shield', (0, 0, 0), 'LeftForeArm')
ROWS = [310, 440, 570, 700, 830]
half = lambda r: np.interp(r, [296, 330, 400, 500, 600, 700, 800, 870], [96, 118, 134, 150, 168, 188, 206, 216])
back = lambda r: np.interp(r, [296, 330, 360, 500, 600, 700, 800, 870], [-108, -118, -120, -137, -156, -178, -200, -210])
for c in range(5):
    for i, r in enumerate(ROWS):
        bone(f'Cape{c}{i}', on((c / 2 - 1) * half(r), r, back(r)), f'Cape{c}{i - 1}' if i else 'Spine2')
bones = order + [b for b in joint if b not in order]
index = {b: i for i, b in enumerate(bones)}

# He was drawn with his arms lowered and his legs apart; the clips begin with the arms out and the legs together.
rest = {b: p.copy() for b, p in joint.items()}
lean = {b: Quaternion((1, 0, 0, 0)) for b in bones}
rest['Hips'][1] += 3
for s, k in ((1, 'Left'), (-1, 'Right')):
    rest[k + 'UpLeg'][1] += 3
    for a, b, way in (('Arm', 'ForeArm', (1, 0, 0)), ('ForeArm', 'Hand', (1, 0, 0)),
                      ('UpLeg', 'Leg', (18, -200, -4)), ('Leg', 'Foot', (16, -175, -19)), ('Foot', 'ToeBase', (6, -37, 56))):
        v = joint[k + b] - joint[k + a]
        d = np.array(way) * (s, 1, 1) / np.linalg.norm(way)
        rest[k + b] = rest[k + a] + d * np.linalg.norm(v)
        lean[k + a] = Vector(d).rotation_difference(Vector(v))
    lean[k + 'Hand'] = lean[k + 'ForeArm']
    lean[k + 'ToeBase'] = lean[k + 'Foot']
    for b in order:
        if b.startswith(k + 'Hand') and b != k + 'Hand':
            lean[b] = lean[k + 'Hand']
            rest[b] = rest[k + 'Hand'] + np.array(lean[b].inverted() @ Vector(joint[b] - joint[k + 'Hand']))
rest['Weapon'] = rest['RightHand'] + (-48, 0, 0)
rest['Shield'] = rest['LeftForeArm'] + (88, 44, 2)

# -------------------------------------------------------------------- weights
nv = len(me.vertices)
co = np.empty(nv * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
x, y, z = co[:, 0], co[:, 2], -co[:, 1]
part = np.empty(nv, np.float32)
me.attributes['part'].data.foreach_get('value', part)
part = np.round(part)
ax, left, row = np.abs(x), x > 0, Y(0) - y
W = np.zeros((nv, len(bones)))


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * left
        W[:, index['Right' + name]] += w * ~left
    else:
        W[:, index[name]] += w


# The trunk; hoops and skirt swing with the thighs, so that a wide stance does not push the knees through them.
core = (part == 0).astype(float)


class At:
    x, y, z = x, y, z


cloth = (tube(At, SKIRT, 2.35) > -8.5) & (row < 746)
swing = .94 * ease(512, 610, row)
leg = core * np.where(cloth, swing, ease(560, 620, row))
core = core - leg
s2, s1, s0 = 1 - ease(380, 450, row), 1 - ease(445, 495, row), 1 - ease(490, 535, row)
add('Spine2', core * s2)
add('Spine1', core * s1 * (1 - s2))
add('Spine', core * s0 * (1 - s1) * (1 - s2))
add('Hips', core * (1 - s0) * (1 - s1) * (1 - s2))
mine = ease(-1, 1, x / np.interp(row, [560, 700], [60, 14]))
knee, ankle, toe = ease(738, 790, row), ease(908, 938, row), ease(0, 34, z) * (row > 920)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * np.where(cloth, 1, 1 - knee))
    add(k + 'Leg', leg * m * np.where(cloth, 0, knee * (1 - ankle)))
    add(k + 'Foot', leg * m * np.where(cloth, 0, knee * ankle * (1 - toe)))
    add(k + 'ToeBase', leg * m * np.where(cloth, 0, knee * ankle * toe))
# The mail at his neck lies between the collar and the helmet.
head = (part == 1).astype(float)
nape = head * ease(196, 226, row) * (1 - ease(6, 26, z)) * (np.hypot(ax, z + 6) < 46)
add('Neck', nape)
add('Head', head - nape)
bend = ease(-24, 24, ((ax - ARM[2, 0]) + (row - ARM[2, 1])) / 2 ** .5)
arm = (part == 5).astype(float)
add('Arm', arm * (1 - bend), True)
add('ForeArm', arm * bend, True)
hand = (part == 2).astype(float)
add('Hand', hand, True)
# The shoulder guards rise with the arms, but only half the way.
guard = (part == 8).astype(float)
lift = .30 + .35 * ease(95, 175, ax)
add('Arm', guard * lift, True)
add('Shoulder', guard * (1 - lift), True)
add('Spine2', ((part == 9) | (part == 7) & (row < 320)).astype(float))
case = ((part == 7) & (row >= 320)).astype(float)
add('Hips', case * .7)
add('LeftUpLeg', case * .3)
add('Weapon', (part == 4).astype(float))
add('Shield', (part == 6).astype(float))
# The cape hangs from five chains.
cape = part == 3
u = np.clip(x / half(row), -1, 1) * 2 + 2
c0 = np.minimum(np.floor(u).astype(int), 3)
cu = u - c0
r = np.interp(row, [(a + b) / 2 for a, b in zip(ROWS, ROWS[1:])], range(4))
r0 = np.minimum(np.floor(r).astype(int), 2)
ru = r - r0
for dc, wc in ((0, 1 - cu), (1, cu)):
    for dr, wr in ((0, 1 - ru), (1, ru)):
        W[np.arange(nv), index['Cape00'] + (c0 + dc) * 5 + r0 + dr] += cape * wc * wr
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export('Kastrioti', me, bones, parent, joint, rest, lean, W, K, np.isin(part, (3, 4, 6, 7)), wanted=list(motions()[2]))

# The cutting edge from the guard to the point, for the trail in EagleRig.cs
at = co[part == 4]
print('edge', [(round(-at[k][:, 0].min() * K, 3), round(h * K, 3)) for h in np.linspace(60, at[:, 1].min() * -1, 6)
               for k in [np.abs(-at[:, 1] - h) < 22]])
