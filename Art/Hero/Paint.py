"""Stage 2: bake the sculpt's detail and paint the armour.

blender -b -P Art/Hero/Paint.py

Reads   Library/Hero/Body.blend
Writes  Library/Hero/{Albedo,Normal,Mask}.png      Mask = metal, smoothness, occlusion

Every colour is a function of the position on the body, so there are no seams
between UV islands. Regions were measured on the sculpt (see the plan document).
"""
import sys, shutil, bpy, numpy as np, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

root = Path.cwd()
work = root / 'Library/Hero'
SIZE = 2048
t0 = time.time()
bpy.ops.wm.open_mainfile(filepath=str(work / 'Body.blend'))
scene = bpy.context.scene
high, hero = bpy.data.objects['High'], bpy.data.objects['Hero']


# ---------------------------------------------------------------- Cycles bakes
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception as e:
    print('CPU bake', e)
scene.cycles.samples = 24
scene.cycles.use_denoising = False


def material(ob, name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return m


low_mat = material(hero, 'Low')
slot = low_mat.node_tree.nodes.new('ShaderNodeTexImage')
low_mat.node_tree.nodes.active = slot
hm = material(high, 'High').node_tree
geo = hm.nodes.new('ShaderNodeNewGeometry')
emit = hm.nodes.new('ShaderNodeEmission')
out = next(n for n in hm.nodes if n.type == 'OUTPUT_MATERIAL')
old_surface = out.inputs[0].links[0].from_socket
b = scene.render.bake
b.use_selected_to_active, b.cage_extrusion, b.max_ray_distance, b.margin = True, .014, .035, 0
bpy.ops.object.select_all(action='DESELECT')
high.select_set(True)
hero.select_set(True)
bpy.context.view_layer.objects.active = hero


def bake(kind, **kw):
    img = bpy.data.images.new(kind, SIZE, SIZE, float_buffer=True, alpha=True, is_data=True)
    img.generated_color = (0, 0, 0, 0)
    slot.image = img
    bpy.ops.object.bake(type=kind, **kw)
    a = np.empty(SIZE * SIZE * 4, np.float32)
    img.pixels.foreach_get(a)
    print('baked', kind, round(time.time() - t0, 1))
    return a.reshape(SIZE, SIZE, 4)


normal_map = bake('NORMAL', normal_space='OBJECT', normal_r='POS_X', normal_g='POS_Y', normal_b='POS_Z')
occlusion = bake('AO')
hm.links.new(geo.outputs['Pointiness'], emit.inputs[0])
hm.links.new(emit.outputs[0], out.inputs[0])
scene.cycles.samples = 1
edges = bake('EMIT')


def grow(a, filled, n=10):
    """Bleed colours past the island borders so mipmaps stay clean."""
    a, filled = a.copy(), filled.copy()
    for _ in range(n):
        acc, cnt = np.zeros_like(a), np.zeros(filled.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            f = np.roll(filled, (dy, dx), (0, 1))
            acc += np.roll(a, (dy, dx), (0, 1)) * f[..., None]
            cnt += f
        k = ~filled & (cnt > 0)
        a[k] = acc[k] / cnt[k][:, None]
        filled |= k
    return a



# Rays that missed leave black texels along the island borders. Fill them from the neighbours.
valid = (normal_map[..., 3] > .5) & (occlusion[..., 0] > .02) & (edges[..., 0] > .02)
normal_map, occlusion, edges = (grow(m, valid, 5) for m in (normal_map, occlusion, edges))
reached = grow(valid[..., None].astype(np.float32), valid, 5)[..., 0] > .5


# ---------------------------------------------------- rasterise the low surface
me = hero.data
me.calc_tangents()
nl = len(me.loops)


def loops(attr, n):
    a = np.empty(nl * n, np.float32)
    me.loops.foreach_get(attr, a)
    return a.reshape(-1, n)


vi = np.empty(nl, np.int32)
me.loops.foreach_get('vertex_index', vi)
co = np.empty(len(me.vertices) * 3, np.float32)
me.vertices.foreach_get('co', co)
co = co.reshape(-1, 3)[vi]
uv = np.empty(nl * 2, np.float32)
me.uv_layers.active.data.foreach_get('uv', uv)
uv = uv.reshape(-1, 2) * SIZE - .5
sign = loops('bitangent_sign', 1)
data = np.concatenate([co, loops('normal', 3), loops('tangent', 3), sign], 1)
surf = np.zeros((SIZE, SIZE, 10), np.float32)
hit = np.zeros((SIZE, SIZE), bool)
tri = np.arange(nl).reshape(-1, 3)
for t in tri:
    p = uv[t]
    lo = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
    hi = np.minimum(np.ceil(p.max(0)).astype(int) + 2, SIZE)
    (x0, y0), (x1, y1), (x2, y2) = p
    det = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if abs(det) < 1e-9:
        continue
    X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
    a = ((y1 - y2) * (X - x2) + (x2 - x1) * (Y - y2)) / det
    c = ((y2 - y0) * (X - x2) + (x0 - x2) * (Y - y2)) / det
    g = 1 - a - c
    k = (a > -.02) & (c > -.02) & (g > -.02)
    if k.any():
        w = np.stack([a[k], c[k], g[k]], 1).astype(np.float32)
        surf[Y[k], X[k]] = w @ data[t]
        hit[Y[k], X[k]] = True
print('raster', round(time.time() - t0, 1), 'coverage', round(hit.mean(), 3))
P = surf[hit][:, :3]
N = surf[hit][:, 3:6]
T = surf[hit][:, 6:9]
BS = np.sign(surf[hit][:, 9:10])
H = normal_map[hit][:, :3] * 2 - 1
bad = (np.linalg.norm(H, axis=1) < .5) | ~reached[hit] | ((H * N).sum(1) < -.2)
H[bad] = N[bad]
H /= np.linalg.norm(H, axis=1, keepdims=True)
AO = np.where(reached[hit], occlusion[hit][:, 0], .8)
E = np.where(reached[hit], edges[hit][:, 0], .5)
E = np.clip((E - np.median(E)) * 14, -1, 1)
print('missed', round(bad.mean(), 4), 'edge', np.percentile(E, [2, 50, 98]))


# -------------------------------------------------------------- pattern helpers
def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def band(x, a, b, soft=.003):
    return step(a - soft, a + soft, x) * (1 - step(b - soft, b + soft, x))


def noise(p, f):
    q = p * f + 71.3
    i = np.floor(q).astype(np.int64)
    u = q - i
    u = u * u * (3 - 2 * u)
    r = np.zeros(len(p), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                n = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791)
                n = (n ^ (n >> 13)) * 1274126177 & 0x7fffffff
                h = (n ^ (n >> 16)) % 65521 / 65521.
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                r += (h * w).astype(np.float32)
    return r


def fbm(p, f, n=4):
    return sum(noise(p, f * 2 ** k) / 2 ** k for k in range(n)) / sum(1 / 2 ** k for k in range(n))


def inside(poly, x, y):
    r = np.zeros(len(x), bool)
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if y0 != y1:
            r ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0) + x0)
    return r


# The eagle of the national flag, as on the shield.
sys.dont_write_bytecode = True
sys.path.insert(0, str(root / 'Art'))
from Flag import eagle
EAGLE = eagle(root)

RED, DEEP = (.36, .021, .029), (.19, .016, .026)
STEEL, GOLD = (.47, .485, .51), (.71, .47, .17)
HIDE, DARK = (.205, .105, .055), (.085, .052, .036)
FUR, CLOTH = (.67, .60, .50), (.115, .062, .058)


def paint(p):
    """Colour, metal, smoothness and relief height at each point."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    ax = np.abs(x)
    n = len(p)
    col = np.tile(np.array(RED, np.float32), (n, 1))
    metal, gloss, height = np.zeros(n, np.float32), np.full(n, .22, np.float32), np.zeros(n, np.float32)
    mottled = fbm(p, 9)
    fine = noise(p, 260)

    def lay(mask, c, m=0., g=.25, h=None):
        nonlocal col, metal, gloss, height
        k = mask.astype(np.float32)
        col = col * (1 - k[:, None]) + np.asarray(c, np.float32) * k[:, None] if np.ndim(c) == 1 \
            else col * (1 - k[:, None]) + c * k[:, None]
        metal = metal * (1 - k) + m * k
        gloss = gloss * (1 - k) + g * k
        if h is not None:
            height = height * (1 - k) + h * k

    cape = (z < .335) & (z > -.75) & (y > np.interp(
        z, [-.60, -.42, -.36, -.32, -.30, -.20, -.10, 0, .10, .20, .28, .34],
        [.06, .055, .085, .112, .112, .101, .089, .078, .05, .052, .07, .088]) - np.maximum(0, ax - .17) * .62) & (ax < .47)
    behind = (z > .30) & (z < .48) & (ax < .40) & (y > np.interp(ax, [.18, .3, .4], [.052, .053, .038]))
    arm = (ax > .205 + np.maximum(0, .40 - z) * .42) & (z > .30) & ~cape & ~behind
    torso = ~cape & ~arm

    # Wool of the tunic and mantle
    weave = .5 + .25 * np.sin(z * 1500) + .25 * np.sin((x + y) * 1500)
    cloth_h = weave * .00016 + fbm(p, 60, 2) * .0006
    height = cloth_h.astype(np.float32)
    # Quilted sleeves
    a = np.arctan2(z - .445, y + .062)
    q = np.minimum(np.abs(((ax * 22 + a * 1.6) % 1) - .5), np.abs(((ax * 22 - a * 1.6) % 1) - .5))
    lay(arm, DEEP, 0, .2, (np.minimum(q * 3, .5) * .0055 + cloth_h).astype(np.float32))
    stitch = arm & (q < .035) & (((ax * 130) % 1) > .35)
    lay(stitch, (.45, .30, .13), .2, .35)

    # Cuirass, with a fluted waist and hammered surface
    hammered = fbm(p, 34, 3) * .0011 + fine * .00012
    plate = torso * band(z, .172, .475, .002)
    lay(plate, STEEL, 1, .60, hammered.astype(np.float32))
    ring = np.hypot(y + .085, z - .41)
    lay(torso * (ax > .162) * (z < .47) * band(ring, .108, .124, .002), GOLD, 1, .64)
    for h in (.196,):
        lay(torso * band(z, h - .006, h + .006, .0015), GOLD, 1, .64)
    mark, groove = np.zeros(n, bool), np.zeros(n, bool)
    front = torso & (y < -.12) & (z > .18) & (z < .45) & (ax < .15)
    ix = np.nonzero(front)[0]

    def bird(dx, dz):
        m = np.zeros(len(ix), bool)
        u, v = (x[ix] + dx) / .132, (z[ix] + dz - .333) / .132
        for outline, holes in EAGLE:
            half = inside(outline, u, v)
            for w in holes:
                half &= ~inside(w, u, v)
            m |= half
        return m
    if len(ix):
        mark[ix] = bird(0, 0)
        # Engraved line around the gilding
        for dx, dz in ((.0022, 0), (-.0022, 0), (0, .0022), (0, -.0022)):
            groove[ix] |= bird(dx, dz)
    lay(groove & ~mark, (.075, .062, .055), .6, .35, hammered.astype(np.float32))
    lay(mark, (.62, .36, .09), 1, .62, (hammered + .0032).astype(np.float32))
    # Mantle over the collar, clasps
    # The plate stops at the edge of the shoulder guards, everything between is cloth.
    drape = (z > .455) & (ax < .175 + np.maximum(0, z - .47) * .45) & ~cape
    drape |= (y > .035) & (z > .30) & (ax < .21) & ~cape
    drape |= behind
    lay(drape, RED, 0, .24, cloth_h.astype(np.float32))
    guard = ~behind & (ax > .175 + np.maximum(0, z - .47) * .45) & (ax < .385) & (z > .43 + np.maximum(0, .27 - ax) * .12)
    rim = guard & (E_ > .20)
    lay(guard, STEEL, 1, .6, hammered.astype(np.float32))
    lay(guard & (np.abs(z - (.445 + np.maximum(0, ax - .27) ** 2 * 5.5)) < .012) & (y < .03), GOLD, 1, .64)
    lay(rim, GOLD, 1, .62)
    clasp = np.sqrt((ax - .135) ** 2 + (y + .20) ** 2 + (z - .466) ** 2)
    petals = np.abs(np.sin(np.arctan2(z - .466, ax - .135) * 6)) * .0032
    lay(clasp < .058, GOLD, 1, .66, petals.astype(np.float32))
    lay((np.hypot(ax - .135, z - .466) < .017) & (clasp < .07), (.42, .02, .03), .1, .9, np.zeros(n, np.float32))

    # Belt, buckle, pouches
    grain = (fbm(p, 95, 3) * .0012).astype(np.float32)
    lay(torso * band(z, .098, .172, .002), HIDE, 0, .42, grain)
    for h in (.105, .165):
        lay(torso * band(z, h - .0035, h + .0035, .001), GOLD, 1, .6)
    # Laminated tassets
    skirt_front = (y < -.16) & (ax < .098 + np.maximum(0, .02 - z) * .02)
    tasset = torso & (z < .098) & (z > -.183) & ~skirt_front
    lay(tasset, STEEL, 1, .58, hammered.astype(np.float32))
    for h in (.054, -.004, -.078, -.128):
        lay(tasset * band(z, h - .0045, h + .0045, .0012), GOLD, 1, .6)
        rivet = tasset & (np.abs(z - h - .018) < .0055) & (np.abs(((np.arctan2(x, -y - .09) * 9) % 1) - .5) < .05)
        lay(rivet, GOLD, 1, .7, np.full(n, .004, np.float32))
    pouch = torso & (ax > .066) & (ax < .134) & (y < -.24) & (z > -.034 + ((ax - .1) * 9) ** 4) & (z < .135)
    lay(pouch, DARK, 0, .4, grain)
    disc = np.hypot(x, z - .131)
    lay((disc < .057) & (y < -.24), GOLD, 1, .66,
        (np.abs(np.sin(np.arctan2(z - .131, x) * 8)) * band(disc, .016, .043, .004) * .004).astype(np.float32))
    lay((disc < .014) & (y < -.24), (.42, .02, .03), .1, .9)

    # Tunic below the plates: gold hem and a woven border
    hem = -.335 - np.maximum(0, .26 - np.hypot(x, 0)) * .19 * (y < -.1)
    tunic = torso & (z < -.183) & (z > -.40)
    lay(tunic & (np.abs(z - hem - .016) < .010), GOLD, .8, .45)
    lay(tunic & (np.abs(z - hem - .040) < .0028), GOLD, .8, .45)

    # Legs: dark hose, knee cops, greaves, boots
    leg = (z < -.385) & ~cape
    inner = (((ax - .13) / .098) ** 2 + ((y + .085) / .118) ** 2 < .93) & (z < -.205) & ~cape
    lay(inner | leg, CLOTH, 0, .2, cloth_h.astype(np.float32))
    lay(leg & (y < .005), STEEL, 1, .6, hammered.astype(np.float32))
    lay(leg & (y >= .005) & (z < -.52), HIDE, 0, .38, grain)
    v = np.abs(ax - .163)
    for h in (-.505, -.545):
        lay(leg & (np.abs(z - h - v * .55 + .02) < .0055) & (y < -.02), GOLD, 1, .62)
    lay(leg & (np.abs(z + .592 - v * 1.0) < .006) & (y < -.05), GOLD, 1, .62)
    lay(leg * band(z, -.872, -.858, .002), GOLD, 1, .6)
    lay(z < -.872, HIDE, 0, .44, grain)
    lay(z < -.957, DARK, 0, .3, grain)

    # Bracers and gloves
    brace = arm & (ax > .50 + np.clip(z - .43, -.1, .1) * -.28)
    lay(brace, HIDE, 0, .4, grain)
    lay(brace & (z > .428), STEEL, 1, .62, hammered.astype(np.float32))
    edge = .50 + np.clip(z - .43, -.1, .1) * -.28
    lay(brace & (ax < edge + .014), GOLD, 1, .64)
    lay(brace & (np.abs(z - .431) < .006), GOLD, 1, .62)
    lay(arm * band(ax, .752, .776, .0015), GOLD, 1, .64)
    lay(ax > .776, (.17, .085, .045), 0, .4, grain)

    # Cape: madder wool with a wolf-fur border
    folds = fbm(p * np.array([1, 1, .25]), 26, 3)
    lay(cape, np.array(RED, np.float32) * (1.02 + .22 * (folds - .5))[:, None], 0, .24, cloth_h.astype(np.float32))
    roll = np.interp(z, [-.62, -.50, -.38, -.20, 0, .20, .34], [.42, .42, .40, .375, .345, .325, .32])
    fur = (cape | (behind & (ax > .285))) & ((ax > roll - .046) | (z < -.528 + .010 * np.sin(ax * 60)))
    hair = fbm(p * np.array([1, 1, .33]) + .012 * noise(p, 40)[:, None], 150, 3)
    c = np.array(FUR, np.float32) * (.42 + 1.05 * hair)[:, None]
    lay(fur, c, 0, .16, (hair * .012).astype(np.float32))
    return col, metal, gloss, height, mottled, cape


E_ = E
# One pass for colour and three nudged passes for the relief, side by side.
eps = .0011
with ThreadPoolExecutor(4) as pool:
    passes = list(pool.map(paint, [P] + [P + np.eye(3, dtype=np.float32)[i] * eps for i in range(3)]))
height, mottled = passes[0][3], passes[0][4]
# The nudges are about one texel, so their mean also softens the painted borders.
col, metal, gloss = (sum(q[i] for q in passes) / 4 for i in range(3))

# Relief: tilt the baked normal by the slope of the painted height.
grad = np.stack([(q[3] - height) / eps for q in passes[1:]], 1)
grad -= (grad * H).sum(1, keepdims=True) * H
grad *= np.minimum(1, .9 / np.maximum(1e-6, np.linalg.norm(grad, axis=1, keepdims=True)))
H = H - grad * .8
H /= np.linalg.norm(H, axis=1, keepdims=True)
print('painted', round(time.time() - t0, 1))

# Age: soot in the recesses, bare bright edges, faint blotches.
wear, soot = np.clip(E, 0, 1), np.clip(-E, 0, 1)
dirt = np.clip(1.15 * soot + .9 * (1 - AO) ** 1.4, 0, 1)
col *= (.86 + .30 * mottled)[:, None]
col *= (1 - .62 * dirt)[:, None]
col += (metal * wear * .34)[:, None] * np.array([1, .97, .9])
col += ((1 - metal) * wear * .06)[:, None]
gloss = np.clip(gloss + .10 * wear * metal - .26 * dirt - .18 * (mottled - .5), .05, .92)
# Dust on the boots
dust = step(-.72, -.98, P[:, 2]) * .17 * (.5 + mottled)
col = col * (1 - dust[:, None]) + np.array([.38, .29, .20]) * dust[:, None]
gloss *= 1 - .5 * dust

B = np.cross(N, T) * BS
tangent = np.stack([(H * T).sum(1), (H * B).sum(1), np.maximum(.08, (H * N).sum(1))], 1)
tangent /= np.linalg.norm(tangent, axis=1, keepdims=True)


def save(name, values, blank):
    a = np.tile(np.array(blank, np.float32), (SIZE, SIZE, 1))
    a[hit] = values
    a = np.clip(grow(a, hit), 0, 1)
    img = bpy.data.images.new(name, SIZE, SIZE, alpha=False, is_data=True)
    img.pixels.foreach_set(np.concatenate([a, np.ones((SIZE, SIZE, 1), np.float32)], 2).astype(np.float32).ravel())
    img.filepath_raw = str(work / (name + '.png'))
    img.file_format = 'PNG'
    img.save()


srgb = np.where(col < .0031308, col * 12.92, 1.055 * np.clip(col, 1e-6, 1) ** (1 / 2.4) - .055)
save('Albedo', srgb, (.2, .05, .05))
save('Normal', tangent * .5 + .5, (.5, .5, 1))
save('Mask', np.stack([metal, gloss, .35 + .65 * AO], 1), (0, .2, 1))
print('PAINT done', round(time.time() - t0, 1))
for n in ('Albedo', 'Normal', 'Mask'):
    shutil.copy(work / f'{n}.png', root / f'Assets/StreamingAssets/Hero/Kastrioti{n}.png')
