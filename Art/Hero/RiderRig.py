"""The Albanian horseman, stage 3: skeleton, weights and export.

blender -b -P Art/Hero/RiderRig.py

Reads   Library/Hero/Rider.blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/Rider.bytes      (see HeroModel.cs)

The sabre and the lance have a bone each and lie at the origin; the flag of the lance has three more. The
scabbard hangs from the hips on its own bone, with the hilt that shows while the sabre is in it. The cape has
the same five chains as Kastrioti's. Horseman.cs moves all of them.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *
import RiderSculpt as made

name = 'Rider'
K = .00222                                      # sheet pixels to rig units: as tall as the archers
bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}.blend'))
me = bpy.data.objects['Hero'].data
for piece in (4, 6, 8, 11):
    crisp(me, piece)

bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


HIPS, S0, S1, S2, NECK, HEAD, KNEE = 458, 508, 573, 657, 786, 822, 236
bone('Hips', (0, HIPS, 4))
bone('Spine', (0, S0, 6), 'Hips')
bone('Spine1', (0, S1, 4), 'Spine')
bone('Spine2', (0, S2, 0), 'Spine1')
bone('Neck', (0, NECK, -4), 'Spine2')
bone('Head', (0, HEAD, 2), 'Neck')
arm_ = np.array(ARMS[name], float)
arm_[:, 1] = Y(arm_[:, 1])
at = lambda i: arm_[i, :3].copy()
for s, k in ((1, 'Left'), (-1, 'Right')):
    flip = np.array([s, 1, 1])
    bone(k + 'Shoulder', (s * 34, at(0)[1] + 16, -16), 'Spine2')
    bone(k + 'Arm', at(0) * flip, k + 'Shoulder')
    bone(k + 'ForeArm', at(ELBOW) * flip, k + 'Arm')
    bone(k + 'Hand', at(-1) * flip, k + 'ForeArm')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * 55, HIPS - 14, 6), 'Hips')
    bone(k + 'Leg', (s * 74, KNEE, -8), k + 'UpLeg')
    bone(k + 'Foot', (s * 80, 58, -18), k + 'Leg')
    bone(k + 'ToeBase', (s * 90, 15, 44), k + 'Foot')
bone('Sabre', (0, 0, 0))
bone('Lance', (0, 0, 0))
lo, hi, long = made.FLAG
FLAGS = [-6 - long * u for u in (0, .34, .68)]
for i, y_ in enumerate(FLAGS):
    bone(f'Flag{i}', (0, y_, (lo + hi) / 2), f'Flag{i - 1}' if i else 'Lance')
bone('Case', (92, Y(478), 66), 'Hips')
bone('Hilt', made.HILT, 'Case')
for c in range(5):
    for r, t in enumerate((.035, .25, .44, .65, .90)):
        a = c / 2 - 1
        row_, x_, z_, _ = made.cape_place(a, t)
        bone(f'Cape{c}{r}', (x_, Y(row_), np.interp(row_, *made.CAPE_DEEP) + 22 * abs(a) ** 2.6 * (1 - .4 * t)), f'Cape{c}{r - 1}' if r else 'Spine2')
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


class At:
    x, y, z = x, y, z


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * left
        W[:, index['Right' + name]] += w * ~left
    else:
        W[:, index[name]] += w


body = (part == 0).astype(float)
limb = Limb(name)
along = limb.at(ax, y, z)[0]
bend = limb.s[ELBOW]
reach = ease(0, 1, (ax - np.interp(row, [200, 260, 318, 345, 400, 430], [88, 96, 104, 108, 122, 165])) / np.interp(row, [200, 260, 318, 345, 400, 430], [44, 34, 14, 8, 8, 10])) * body * (row < 505)
# The mantle lies on the shoulders and stays there when he lifts an arm.
top, low, _ = made.mantle_rows(At, row, ax)
trunk_, over, *_ = made.under(At)
mantle = body * (over > 5.5) * (row < low + 8) * (ax < 126)
reach *= 1 - .75 * mantle
elbow = ease(bend - 30, bend + 30, along)
add('Arm', reach * (1 - elbow), True)
add('ForeArm', reach * elbow, True)
core = body - reach
pull = core * ease(46, 100, ax) * ease(at(0)[1] - 45, at(0)[1] + 16, y) * .5
add('Shoulder', pull, True)
core = core - pull
# Hoops, mail and leather go with the thighs inside them.
skirt = made.sweep(At, made.SKIRT, 2.3) > -8
skirt &= (row > 462) & (row < 696)
inside = ~skirt & (row > 500)
share = np.where(inside, ease(500, 610, row), np.where(skirt, .94 * ease(474, 585, row), 0))
mine = ease(-1, 1, x / np.where(inside, 12, np.interp(row, [500, 690], [50, 10])))
leg = core * share
core = core - leg


def spine(w):
    s2, s1, s0 = ease(S2 - 50, S2 + 20, y), ease(S1 - 35, S1 + 25, y), ease(S0 - 20, S0 + 30, y)
    # Steel does not bend: breast and back plate move as one piece.
    stiff = w * (trunk_ > 2.2) * (row > 214) * (row < 416)
    add('Spine2', stiff * .5)
    add('Spine1', stiff * .5)
    w = w - stiff
    add('Spine2', w * s2)
    add('Spine1', w * s1 * (1 - s2))
    add('Spine', w * s0 * (1 - s1) * (1 - s2))
    add('Hips', w * (1 - s0) * (1 - s1) * (1 - s2))


spine(core)
knee, ankle, toe = ease(KNEE + 34, KNEE - 26, y), ease(80, 50, y), ease(22, 48, z) * (y < 62)
knee = np.where(inside, knee, 0)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * (1 - knee))
    add(k + 'Leg', leg * m * knee * (1 - ankle))
    add(k + 'Foot', leg * m * knee * ankle * (1 - toe))
    add(k + 'ToeBase', leg * m * knee * ankle * toe)
head = (part == 1).astype(float)
lap = ease(190, 218, row) * head * (1 - ease(20, 45, z) * (ax < 40))
nape = (head - lap) * ease(168, 200, row) * (1 - ease(10, 36, z))
add('Spine2', lap)
add('Neck', nape)
add('Head', head - lap - nape)
add('Hand', (part == 2).astype(float), True)
guard = (part == 10).astype(float)               # the shoulder plates rise with the arm, the lowest most
lift = .35 + .55 * ease(0, 70, along)
add('Arm', guard * lift, True)
add('Shoulder', guard * (1 - lift), True)
add('Spine2', (part == 8).astype(float))
add('Sabre', (part == 4).astype(float))
flagged = part == 7
add('Lance', (part == 6).astype(float) + flagged * ease(FLAGS[0] - 2, FLAGS[0] + 6, y))
u = np.interp(-y, [-f for f in FLAGS], range(3))
near = flagged * (1 - ease(FLAGS[0] - 2, FLAGS[0] + 6, y))
for i in range(3):
    add(f'Flag{i}', near * np.clip(1 - np.abs(u - i), 0, 1))
add('Case', (part == 9).astype(float))
add('Hilt', (part == 11).astype(float))
gear = (part == 5).astype(float)
hang = gear * (x < -40) * ease(470, 540, row) * .9       # the end of the belt lies on his right thigh
add('RightUpLeg', hang)
add('Hips', gear - hang)
cape = part == 3
half = np.interp(row, *made.CAPE_WIDE)
across = np.clip(x / half, -1, 1)
u = across * 2 + 2
end = made.CAPE_HEM - (made.CAPE_HEM - made.CAPE_SIDE) * np.abs(across) ** 1.7
down = (row - made.CAPE_TOP) / (end - made.CAPE_TOP)
c0 = np.minimum(np.floor(u).astype(int), 3)
cu = u - c0
stops = (.035, .25, .44, .65, .90)
r = np.interp(down, [(a + b) / 2 for a, b in zip(stops, stops[1:])], range(4))
r0 = np.minimum(np.floor(r).astype(int), 2)
ru = r - r0
for dc, wc in ((0, 1 - cu), (1, cu)):
    for dr, wr in ((0, 1 - ru), (1, ru)):
        W[np.arange(nv), index['Cape00'] + (c0 + dc) * 5 + r0 + dr] += cape * wc * wr
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export(name, me, bones, parent, joint, rest, lean, W, K, (part >= 3) & (part != 10), wanted=('Idle',))
