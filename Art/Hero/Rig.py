"""Stage 3: fit the skeleton, weight the mesh and retarget the motion clips.

blender -b -P Art/Hero/Rig.py

Reads   Library/Hero/Body.blend and Art/Source/{Idle,Walk,Run,SlashA,SlashB,Spin,Attack,Impact}.fbx
Writes  Assets/StreamingAssets/Hero/Kastrioti.bytes

Both the sculpt and the clips use a T-pose that faces -Y. A bone's motion is
therefore its rotation away from that pose in world axes, and can be moved to
another skeleton without matching bone rolls. Every bone here binds with an
identity rotation; only the joint positions differ.
"""
import bpy, struct, numpy as np
from mathutils import Matrix, Quaternion, Vector
from pathlib import Path

root = Path.cwd()
SCALE, FLOOR, DEPTH = 1.2, -.9815, -.06      # sculpt units to rig units, sole height, root depth
bpy.ops.wm.open_mainfile(filepath=str(root / 'Library/Hero/Body.blend'))
hero = bpy.data.objects['Hero']

# ------------------------------------------------------------------- skeleton
bones, parent, joint = [], {}, {}


def bone(name, p, up=None):
    bones.append(name)
    parent[name] = up
    joint[name] = np.array(p, float)


bone('Hips', (0, -.095, -.035))
bone('Spine', (0, -.095, .065), 'Hips')
bone('Spine1', (0, -.095, .165), 'Spine')
bone('Spine2', (0, -.090, .285), 'Spine1')
bone('Neck', (0, -.055, .50), 'Spine2')
bone('Head', (0, -.075, .575), 'Neck')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'Shoulder', (s * .055, -.06, .455), 'Spine2')
    bone(k + 'Arm', (s * .205, -.052, .438), k + 'Shoulder')
    bone(k + 'ForeArm', (s * .478, -.050, .436), k + 'Arm')
    bone(k + 'Hand', (s * .776, -.064, .449), k + 'ForeArm')
    bone(k + 'HandThumb1', (s * .803, -.118, .432), k + 'Hand')
    bone(k + 'HandThumb2', (s * .842, -.140, .415), k + 'HandThumb1')
    bone(k + 'HandThumb3', (s * .872, -.146, .407), k + 'HandThumb2')
    for f, y in (('Index', -.098), ('Pinky', -.030)):
        bone(k + 'Hand' + f + '1', (s * .868, y, .449), k + 'Hand')
        bone(k + 'Hand' + f + '2', (s * .910, y, .445), k + 'Hand' + f + '1')
        bone(k + 'Hand' + f + '3', (s * .942, y, .439), k + 'Hand' + f + '2')
for s, k in ((1, 'Left'), (-1, 'Right')):
    bone(k + 'UpLeg', (s * .118, -.090, -.085), 'Hips')
    bone(k + 'Leg', (s * .152, -.082, -.470), k + 'UpLeg')
    bone(k + 'Foot', (s * .188, -.040, -.880), k + 'Leg')
    bone(k + 'ToeBase', (s * .200, -.185, -.945), k + 'Foot')
clip_bones = len(bones)
# The cape hangs from the shoulders in five chains. Unity swings them.
ROWS = [.36, .13, -.11, -.36, -.62]
HALF = lambda z: np.interp(z, [-.62, -.36, 0, .36], [.40, .36, .305, .25])
MIDY = lambda z: np.interp(z, [-.62, -.36, -.11, .13, .36], [.205, .165, .135, .105, .10])
for c in range(5):
    for r, z in enumerate(ROWS):
        bone(f'Cape{c}{r}', ((c / 2 - 1) * HALF(z), MIDY(z), z), f'Cape{c}{r - 1}' if r else 'Spine2')
index = {b: i for i, b in enumerate(bones)}

# -------------------------------------------------------------------- weights
me = hero.data
nv = len(me.vertices)
co = np.empty(nv * 3)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)
x, y, z = co.T
ax, side = np.abs(x), x > 0
W = np.zeros((nv, len(bones)))


def ease(a, b, v):
    t = np.clip((v - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def back(v):
    return np.interp(v, [-.60, -.42, -.36, -.32, -.30, -.20, -.10, 0, .10, .20, .28, .34],
                     [.06, .055, .085, .112, .112, .101, .089, .078, .05, .052, .07, .088])


cape = (z < .335) & (z > -.75) & (y > back(z) - np.maximum(0, ax - .17) * .62) & (ax < .47)

# Nothing but the cape reaches this far out below the arms.
cape |= (ax > .33) & (z < .27)
# The fur behind the shoulder guards hangs with the cape, fading into the arm.
shelf = np.interp(ax, [.18, .3, .4], [.052, .053, .038])
mantle = ease(-.030, .012, y - shelf) * ease(.20, .27, ax) * (z > .27) * (ax < .47) * ~cape


def add(name, w, both=False):
    if both:
        W[:, index['Left' + name]] += w * side
        W[:, index['Right' + name]] += w * ~side
    else:
        W[:, index[name]] += w


body = (~cape).astype(float)
# Trunk. The cuirass bends little; most of the give is at the waist.
s2, s1, s0 = ease(.17, .27, z), ease(.10, .18, z), ease(.02, .10, z)
trunk = {'Spine2': s2, 'Spine1': s1 * (1 - s2), 'Spine': s0 * (1 - s1) * (1 - s2)}
hips = 1 - sum(trunk.values())
# Arms, with the shoulder plate riding halfway between the collar bone and the arm.
reach = ease(.185, .262, ax - np.maximum(0, .40 - z) * .45) * (z > .25)
plate = (z > .435 + np.maximum(0, .27 - ax) * .12) & (ax > .15) & (ax < .385)
lift = ease(.16, .30, ax) * plate
elbow, wrist = ease(.440, .512, ax), ease(.758, .790, ax)
arm = body * np.where(plate, lift, reach)
rest = body - arm
for k, w in trunk.items():
    add(k, rest * w)
collar = np.where(plate, .42 * (1 - ease(.36, .40, ax)), 0)
add('Shoulder', arm * collar, True)
arm = arm * (1 - collar)
add('Arm', arm * (1 - elbow), True)
add('ForeArm', arm * elbow * (1 - wrist), True)
hand = arm * wrist
thumb = ease(-.108, -.124, y) * ease(.79, .815, ax) * (ax < .905)
t2, t3 = ease(.832, .852, ax), ease(.864, .880, ax)
add('HandThumb1', hand * thumb * (1 - t2), True)
add('HandThumb2', hand * thumb * t2 * (1 - t3), True)
add('HandThumb3', hand * thumb * t2 * t3, True)
hand = hand * (1 - thumb)
f1, f2, f3 = ease(.855, .881, ax), ease(.900, .920, ax), ease(.934, .950, ax)
outer = ease(-.100, -.028, y)
add('Hand', hand * (1 - f1), True)
for f, w in (('Index', 1 - outer), ('Pinky', outer)):
    add('Hand' + f + '1', hand * w * f1 * (1 - f2), True)
    add('Hand' + f + '2', hand * w * f2 * (1 - f3), True)
    add('Hand' + f + '3', hand * w * f3, True)
# Legs inside the skirt, then the skirt sharing the motion of both thighs.
inner = ((((ax - .13) / .098) ** 2 + ((y + .085) / .118) ** 2 < 1.0) & (z < -.17)) | (z < -.392)
below = rest * hips
leg = below * inner
knee, ankle, toe = ease(-.432, -.512, z), ease(-.852, -.892, z), ease(-.165, -.205, y) * (z < -.88)
add('UpLeg', leg * (1 - knee), True)
add('Leg', leg * knee * (1 - ankle), True)
add('Foot', leg * ankle * (1 - toe), True)
add('ToeBase', leg * ankle * toe, True)
skirt = below * ~inner
swing = ease(-.02, -.36, z) * .74
right = ease(-.085, .085, x)
add('Hips', skirt * (1 - swing))
add('LeftUpLeg', skirt * swing * right)
add('RightUpLeg', skirt * swing * (1 - right))
# Cape: blend two neighbouring chains and two neighbouring links.
# Near the neck it sits on the back; further out it follows the first links.
hold = ease(.20, .335, z) * (1 - ease(.15, .25, ax)) * cape
add('Spine2', hold)
u = np.clip(x / HALF(z), -1, 1) * 2 + 2
c0 = np.minimum(np.floor(u).astype(int), 3)
cu = u - c0
mid = [(a + b) / 2 for a, b in zip(ROWS, ROWS[1:])]
r = np.interp(-z, [-m for m in mid], range(4))
r0 = np.minimum(np.floor(r).astype(int), 2)
ru = r - r0
free = cape * (1 - hold)
first = index['Cape00']
for dc, wc in ((0, 1 - cu), (1, cu)):
    for dr, wr in ((0, 1 - ru), (1, ru)):
        W[np.arange(nv), first + (c0 + dc) * 5 + r0 + dr] += free * wc * wr
W *= (1 - mantle)[:, None]
for dc, wc in ((0, 1 - cu), (1, cu)):
    W[np.arange(nv), first + (c0 + dc) * 5] += mantle * wc
assert np.allclose(W.sum(1), 1, atol=1e-6), (W.sum(1).min(), W.sum(1).max())
# Even out the creases, then keep the four strongest influences.
edge = np.empty(len(me.edges) * 2, int)
me.edges.foreach_get('vertices', edge)
a, b = edge.reshape(-1, 2).T
same = cape[a] == cape[b]
a, b = a[same], b[same]
count = np.maximum(1, np.bincount(np.concatenate([a, b]), minlength=nv))[:, None]
for _ in range(3):
    acc = np.zeros_like(W)
    np.add.at(acc, a, W[b])
    np.add.at(acc, b, W[a])
    W = .5 * W + .5 * np.where(count > 0, acc / count, W)
top = np.argsort(-W, 1)[:, :4]
tw = np.take_along_axis(W, top, 1)
tw /= tw.sum(1, keepdims=True)

# ---------------------------------------------------------------------- mesh
# Tuck the hidden back of the tunic in, so that it cannot show through the cape.
tuck = ease(-.30, -.20, z) * (1 - ease(.24, .30, z)) * (1 - ease(.16, .22, ax)) * ease(-.03, .03, y) * ~cape
co[:, 1] -= tuck * .022
me.vertices.foreach_set('co', co.ravel())
me.update()
me.calc_tangents()
nl = len(me.loops)


def loops(attr, n):
    d = np.empty(nl * n, np.float32)
    me.loops.foreach_get(attr, d)
    return d.reshape(-1, n)


vi = np.empty(nl, np.int32)
me.loops.foreach_get('vertex_index', vi)
uv = np.empty(nl * 2, np.float32)
me.uv_layers.active.data.foreach_get('uv', uv)
row = np.concatenate([vi[:, None], np.round(loops('normal', 3), 3), np.round(loops('tangent', 3), 2),
                      loops('bitangent_sign', 1), np.round(uv.reshape(-1, 2), 5)], 1)
row, tri = np.unique(row, axis=0, return_inverse=True)
tri = tri.reshape(-1, 3)[:, ::-1]
v = row[:, 0].astype(int)


def turn(p):
    """Blender's right-handed Z-up, facing -Y, to Unity's left-handed Y-up, facing +Z."""
    return np.stack([-p[..., 0], p[..., 2], -p[..., 1]], -1)


def place(p):
    return turn((np.asarray(p) - np.array([0, DEPTH, FLOOR])) * SCALE)


# --------------------------------------------------------------------- clips
GRAB = 'mixamorig:'


def load(name):
    known, acts = set(bpy.data.objects), set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=str(root / f'Art/Source/{name}.fbx'))
    rig = next(o for o in bpy.data.objects if o not in known and o.type == 'ARMATURE')
    act = next(o for o in bpy.data.actions if o not in acts)
    f0, f1 = map(int, act.frame_range)
    scene = bpy.context.scene
    scene.render.fps = 30
    rest = {b.name: rig.matrix_world @ b.matrix_local for b in rig.data.bones}
    hipz = rest[GRAB + 'Hips'].translation.z
    k = (joint['Hips'][2] - FLOOR) * SCALE / hipz
    n = f1 - f0 + 1
    Q = np.zeros((n, clip_bones, 4))
    H = np.zeros((n, 3))
    feet = np.zeros((n, 2, 3))
    toes = np.zeros((n, 2, 3))
    for i in range(n):
        scene.frame_set(f0 + i)
        world = {}
        for j, b in enumerate(bones[:clip_bones]):
            M = rig.matrix_world @ rig.pose.bones[GRAB + b].matrix
            world[b] = (M.to_quaternion() @ rest[GRAB + b].to_quaternion().inverted()).normalized()
            up = parent[b]
            q = world[up].inverted() @ world[b] if up else world[b]
            Q[i, j] = q
        H[i] = (rig.matrix_world @ rig.pose.bones[GRAB + 'Hips'].matrix).translation * k
        for s, side_name in enumerate(('Left', 'Right')):
            feet[i, s] = (rig.matrix_world @ rig.pose.bones[GRAB + side_name + 'Foot'].matrix).translation * k
            toes[i, s] = (rig.matrix_world @ rig.pose.bones[GRAB + side_name + 'ToeBase'].matrix).translation * k
    rest_toe = min(rest[GRAB + s + 'ToeBase'].translation.z for s in ('Left', 'Right')) * k
    H[:, 2] -= hipz * k
    H[:, 1] -= rest[GRAB + 'Hips'].translation.y * k
    speed = 0.
    if name in ('Walk', 'Run'):
        # Ground speed is how fast the planted foot travels backwards.
        d = np.gradient(toes[:, :, 1], axis=0) * 30
        low = toes[:, :, 2] < np.percentile(toes[:, :, 2], 30)
        speed = float(np.median(d[low]))
        H[:, 1] -= np.linspace(0, H[-1, 1] - H[0, 1], n)
        # Start both loops as the left foot lands, so walk and run blend in step.
        start = int(np.argmin(toes[:-1, 0, 1]))
        order = np.r_[np.arange(start, n - 1), np.arange(0, start), start]
        H, Q = H[order], Q[order]
        print('  right foot lands at', round(((np.argmin(toes[:-1, 1, 1]) - start) % (n - 1)) / (n - 1), 2))
    if name == 'Attack':
        # The game owns the leap. Keep the crouch, drop the flight and the travel.
        air = np.maximum(0, toes[:, :, 2].min(1) - rest_toe - .02)
        print('  flight', np.round(air[::5], 2))
        H[:, 2] -= air
        w = np.exp(-.5 * (np.arange(-24, 25) / 7.) ** 2)
        w /= w.sum()
        H[:, 1] -= np.convolve(np.pad(H[:, 1], 24, mode='edge'), w, 'valid')
    # Continuous signs, so that neighbouring frames can be interpolated directly.
    for i in range(1, n):
        flip = (Q[i] * Q[i - 1]).sum(1) < 0
        Q[i][flip] *= -1
    tip = []
    for i in range(n):
        q = Quaternion((1, 0, 0, 0))
        for b in ('Hips', 'Spine', 'Spine1', 'Spine2', 'RightShoulder', 'RightArm', 'RightForeArm', 'RightHand'):
            q = q @ Quaternion(Q[i, index[b]])
        tip.append(q @ Vector((0, -1, 0)))
    tip = np.array(tip)
    fast = np.linalg.norm(np.gradient(tip, axis=0), axis=1)
    print('CLIP', name, n, 'speed %.2f' % speed, 'fastest blade frames', np.argsort(-fast)[:6].tolist(),
          'hip', np.round([H[:, 0].min(), H[:, 0].max(), H[:, 1].min(), H[:, 1].max(), H[:, 2].min(), H[:, 2].max()], 2))
    for o in [o for o in bpy.data.objects if o not in known]:
        bpy.data.objects.remove(o)
    return name, n, speed, H, Q


clips = [load(n) for n in ('Idle', 'Walk', 'Run', 'SlashA', 'SlashB', 'Spin', 'Attack', 'Impact')]

# -------------------------------------------------------------------- export
out = root / 'Assets/StreamingAssets/Hero/Kastrioti.bytes'
out.parent.mkdir(parents=True, exist_ok=True)
with out.open('wb') as f:
    def put(fmt, *a): f.write(struct.pack('<' + fmt, *a))
    def text(s): put('B', len(s)); f.write(s.encode())
    def raw(a, t): f.write(np.ascontiguousarray(a, t).tobytes())
    put('ii', len(bones), clip_bones)
    for b in bones:
        text(b)
        put('i', index[parent[b]] if parent[b] else -1)
        raw(place(joint[b]), '<f4')
        # The mesh was modelled in the T-pose, so the bind pose is the rest pose.
        raw(place(joint[b]), '<f4')
        put('4f', 0, 0, 0, 1)
    put('ii', len(row), tri.size)
    raw(place(co[v]), '<f4')
    raw(turn(row[:, 1:4]), '<f4')
    raw(np.concatenate([turn(row[:, 4:7]), -row[:, 7:8]], 1), '<f4')
    raw(row[:, 8:10], '<f4')
    raw(tw[v], '<f4')
    raw(top[v], 'u1')
    raw(tri, '<i4')
    put('i', len(clips))
    for name, n, speed, H, Q in clips:
        text(name)
        put('if', n, speed)
        raw(turn(H), '<f4')
        # A reflection keeps the angle and flips the axis: (x,y,z) -> (x,-z,y); stored x,y,z,w.
        raw(np.stack([Q[..., 1], -Q[..., 3], Q[..., 2], Q[..., 0]], -1), '<f4')
print('RIG', len(bones), 'bones', len(row), 'vertices', len(tri), 'triangles', out.stat().st_size // 1024, 'KB')
