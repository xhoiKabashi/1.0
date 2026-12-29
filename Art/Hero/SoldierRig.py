"""The soldiers of the armies (all but the Serb), the UÇK soldiers and the defenders on the castle, stage 3: skeleton, weights and movement.

blender -b -P Art/Hero/SoldierRig.py -- Nazi           (or Ottoman, Roman, Greek, Italian, Sniper)
blender -b -P Art/Hero/SoldierRig.py -- Nazi chief
blender -b -P Art/Hero/SoldierRig.py -- Archer         (or Rifleman)
blender -b -P Art/Hero/SoldierRig.py -- UckLeader      (or UckRifleman, UckVeteran, UckScout, UckRecon)

Reads   Library/Hero/<name>.blend and the clips in Assets/StreamingAssets/Hero/Kastrioti.bytes
Writes  Assets/StreamingAssets/Hero/<name>.bytes      (see HeroModel.cs)

Each weapon has a bone of its own, moved by ArmsMan.cs. The commander's cape has the same five
chains as Kastrioti's.
"""
import bpy, sys, numpy as np
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.append(str(Path.cwd() / 'Art/Hero'))
from Soldier import *

base = next((a for a in sys.argv if a in ('Ottoman', 'Roman', 'Greek', 'Italian', 'Sniper', 'Archer', 'Rifleman')), 'Nazi')
chief = 'chief' in sys.argv
squad = next((a for a in sys.argv if a.startswith('Uck')), None)     # built like the German
name = squad or base + ('Chief' if chief else '')
wall = base in ('Archer', 'Rifleman')
german = base in ('Nazi', 'Italian', 'Sniper') or wall       # a coat and trousers; the others wear skirts
ancient = base in ('Roman', 'Greek')
K = {'Nazi': .00222, 'Sniper': .00222, 'Archer': .00222, 'Rifleman': .00222, 'Italian': .00223, 'Ottoman': .00226}.get(base, .00230)   # sheet pixels to rig units; all are as tall as the Serb
bpy.ops.wm.open_mainfile(filepath=str(work / f'{name}.blend'))
me = bpy.data.objects['Hero'].data
for piece in (4, 6, 7):
    crisp(me, piece)

# Joints on the sheet: x towards his left, y up, z forward.
bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


# Rows of the hips, the three joints of the spine, the neck and the head; the knee
HIPS, S0, S1, S2, NECK, HEAD, KNEE = {
    'Nazi': (455, 505, 570, 655, 790, 830, 252), 'Italian': (450, 500, 566, 652, 788, 826, 244), 'Sniper': (455, 505, 570, 655, 790, 830, 252), 'Ottoman': (452, 500, 565, 648, 778, 816, 238),
    'Archer': (458, 508, 573, 657, 792, 830, 258), 'Rifleman': (458, 508, 573, 657, 792, 830, 258),
    'Roman': (425, 474, 540, 628, 766, 806, 222), 'Greek': (420, 468, 534, 622, 756, 794, 236)}[base]
bone('Hips', (0, HIPS, 4))
bone('Spine', (0, S0, 6), 'Hips')
bone('Spine1', (0, S1, 4), 'Spine')
bone('Spine2', (0, S2, 0), 'Spine1')
bone('Neck', (0, NECK, -4), 'Spine2')
bone('Head', (0, HEAD, 2), 'Neck')
at = lambda i: np.array([ARMS[base][i][0], Y(ARMS[base][i][1]), ARMS[base][i][2]], float)
for s, k in ((1, 'Left'), (-1, 'Right')):
    flip = np.array([s, 1, 1])
    bone(k + 'Shoulder', (s * 34, at(0)[1] + 16, -16), 'Spine2')
    bone(k + 'Arm', at(0) * flip, k + 'Shoulder')
    bone(k + 'ForeArm', at(ELBOW) * flip, k + 'Arm')
    bone(k + 'Hand', at(-1) * flip, k + 'ForeArm')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * 55, HIPS - 14, 6), 'Hips')
    bone(k + 'Leg', (s * 67, KNEE, -4), k + 'UpLeg')
    bone(k + 'Foot', (s * 74, 58, -16), k + 'Leg')
    bone(k + 'ToeBase', (s * 88, 15, 44), k + 'Foot')
bone('Weapon', (0, 0, 0))
if wall:
    # The bow with its string and arrow, and the gun: both bodies have the bones of both, for ArmsMan.cs exchanges them.
    from WallSculpt import BRACE
    bone('String', (0, BRACE, 0), 'Weapon')
    bone('Arrow', (0, BRACE, 0), 'Weapon')
    bone('Musket', (0, 0, 0))
if not german and not chief:
    bone('Spear', (0, 0, 0))
    bone('Shield', (0, 0, 0))
if ancient and not chief:
    bone('Hilt', (0, HIPS, 0), 'Hips')         # the sword in its scabbard, for those who fight with the spear
rows_, wide_, zr, zs = CAPE.get(base, CAPE['Nazi'])
ROWS = [FLOOR - r for r in np.interp([.035, .25, .44, .65, .90], [0, 1], [rows_[0], rows_[-1]])]
HALF = lambda y: np.interp(FLOOR - y, rows_, wide_)
if chief:
    for c in range(5):
        for r, y0 in enumerate(ROWS):
            bone(f'Cape{c}{r}', ((c / 2 - 1) * HALF(y0), y0, np.interp(FLOOR - y0, zr, zs)), f'Cape{c}{r - 1}' if r else 'Spine2')
index = {b: i for i, b in enumerate(bones)}
rest = {b: p.copy() for b, p in joint.items()}
lean = {b: Quaternion((1, 0, 0, 0)) for b in bones}
for s, k in ((1, 'Left'), (-1, 'Right')):
    for a, b in (('Arm', 'ForeArm'), ('ForeArm', 'Hand')):
        v = joint[k + b] - joint[k + a]
        rest[k + b] = rest[k + a] + np.array([s * np.linalg.norm(v), 0, 0])
        lean[k + a] = Vector((s, 0, 0)).rotation_difference(Vector(v))
    lean[k + 'Hand'] = lean[k + 'ForeArm']
if wall:                                             # one skeleton for both: the archer's arms, from shoulder to hand
    a = np.array(ARMS['Archer'], float)
    a = np.stack([a[:, 0], Y(a[:, 1]), a[:, 2]], 1)
    for s, k in ((1, 'Left'), (-1, 'Right')):
        for i, j, b in ((0, ELBOW, 'ForeArm'), (ELBOW, -1, 'Hand')):
            rest[k + b] = rest[k + ('Arm' if i == 0 else 'ForeArm')] + np.array([s * np.linalg.norm(a[j] - a[i]), 0, 0])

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


trunk = ((part == 0) | (part == 10)).astype(float)           # 10: the archer's shoulder guard goes with what lies below it
limb = Limb(base)
along = limb.at(ax, y, z)[0]
bend = limb.s[ELBOW]
R = np.array([200, 260, 318, 345, 400, 430]) + {'Roman': 18, 'Greek': 26}.get(base, 0)
inner = [84, 92, 103, 117, 132, 165] if wall else [84, 92, 102, 106, 112, 160]       # the bandoliers stand off his sides
reach = ease(0, 1, (ax - np.interp(row, R, inner)) / np.interp(row, R, [48, 40, 14, 8, 8, 10])) * trunk * ((row < 505) | wall & (ax > 240))      # his wrists hang below his belt
elbow = ease(bend - 30, bend + 30, along)
add('Arm', reach * (1 - elbow), True)
add('ForeArm', reach * elbow, True)
core = trunk - reach
pull = core * ease(46, 100, ax) * ease(at(0)[1] - 45, at(0)[1] + 16, y) * .6
add('Shoulder', pull, True)
core = core - pull
mine = ease(-1, 1, x / np.interp(y, [290, 420], [8, 60]))
if german:
    # The coat follows the thighs a little; the legs follow them entirely.
    inside = (row > 552) | (row > 500) & (np.abs(z - 4) < 60) & (np.abs(ax - 56) < 46)
    share = np.where(inside, ease(505, 590, row), .55 * ease(470, 552, row))
elif ancient:
    # Bare legs under a short skirt
    hem = 694 if base == 'Roman' else 664
    inside = (row > hem + 6) | (np.hypot((ax - 60) / 46, (z - 2) / 52) < .96) & (row > 575) & (ax > 12)
    share = np.where(inside, ease(520, 625, row), .85 * ease(505, 640, row))
    mine = ease(-1, 1, x / np.where(inside, 12, np.interp(row, [500, 600, 694], [90, 60, 46])))
else:
    # The long skirts go with the thighs inside them, least at the back and front where they are open.
    inside = (row > 776) | (np.hypot((ax - 66) / 53, (z + 3) / 63) < .94) & (row > 560) & (ax > 14)
    share = np.where(inside, ease(500, 610, row), .92 * ease(480, 640, row))
    mine = ease(-1, 1, x / np.where(inside, 12, np.interp(row, [500, 640, 775], [90, 60, 46])))
leg = core * share
core = core - leg


def spine(w):
    s2, s1, s0 = ease(S2 - 50, S2 + 20, y), ease(S1 - 35, S1 + 25, y), ease(S0 - 20, S0 + 30, y)
    add('Spine2', w * s2)
    add('Spine1', w * s1 * (1 - s2))
    add('Spine', w * s0 * (1 - s1) * (1 - s2))
    add('Hips', w * (1 - s0) * (1 - s1) * (1 - s2))


spine(core)
knee, ankle, toe = ease(KNEE + 30, KNEE - 30, y), ease(80, 50, y), ease(22, 48, z) * (y < 62)
if not german:
    knee = np.where(inside, knee, knee * .35)
for k, m in (('Left', mine), ('Right', 1 - mine)):
    add(k + 'UpLeg', leg * m * (1 - knee))
    add(k + 'Leg', leg * m * knee * (1 - ankle))
    add(k + 'Foot', leg * m * knee * ankle * (1 - toe))
    add(k + 'ToeBase', leg * m * knee * ankle * toe)
head = (part == 1).astype(float)
if german:
    lap, nape = head * 0, head * ease(150, 184, row) * (1 - ease(4, 22, z))
elif ancient:
    # The neck bends; helmet and crest are stiff.
    deep = np.hypot(ax, z + 4) < 39.5
    lap, nape = head * 0, head * deep * ease(212, 236, row) * (row > 200)
else:
    # The mail stays on the shoulders and turns with the head above them.
    lap = ease(196, 224, row) * head * (1 - ease(20, 45, z) * (ax < 40))
    nape = (head - lap) * ease(168, 200, row) * (1 - ease(10, 36, z))
add('Spine2', lap)
add('Neck', nape)
add('Head', head - lap - nape)
add('Hand', (part == 2).astype(float), True)
add('Musket' if base == 'Rifleman' else 'Weapon', (part == 4).astype(float))
if wall:
    spine((part == 8).astype(float))                    # the badge on his breast
    add('Spine2', np.isin(part, (9, 11)).astype(float)) # the quiver
    add('Arrow', (part == 13).astype(float))
    middle = (part == 12) & (np.hypot(z, y - BRACE) < 12)
    add('String', middle.astype(float))
    add('Weapon', ((part == 12) & ~middle).astype(float))
    belly = (part == 14).astype(float)                  # the pistol in the sash
    add('Spine', belly * .4)
    add('Hips', belly * .6)
if squad or base == 'Sniper':
    spine((part == 8).astype(float))                    # the vest, and a sniper's pack, bend with his back
    add('RightUpLeg', (part == 9).astype(float))        # the holster
# Everything on the belt moves as one with the hips; the disc lies on the chest.
gear = (part == 5).astype(float)
disc = gear * (row < 385) * (base == 'Ottoman')
add('Spine2', disc * .5)
add('Spine1', disc * .5)
tail = gear * (base == 'Archer') * (x > 60) * ease(480, 590, row) * .5     # the end of the sash swings with his thigh
add('LeftUpLeg', tail)
add('Spine', (gear - disc - tail) * .4)
add('Hips', (gear - disc - tail) * .6)
if not german and not chief:
    add('Spear', (part == 6).astype(float))
    add('Shield', (part == 7).astype(float))
if ancient and not chief:
    add('Hilt', (part == 8).astype(float))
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
assert not W[(y < 400) & (part == 0)][:, [index[s + b] for s in ('Left', 'Right') for b in ('Arm', 'ForeArm', 'Hand')]].any(), 'a leg follows an arm'
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
export(name, me, bones, parent, joint, rest, lean, W, K, (part >= 3) & (part != 10))
