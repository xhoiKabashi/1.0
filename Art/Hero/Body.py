"""Stage 1: turn the Skënderbeu sculpt into a game mesh.

blender -b -P Art/Hero/Body.py      (from the project root)

Reads   Art/Source/Skenderbeu-sculpt.glb   (T-pose, faces -Y, about 2 units tall)
Writes  Library/Hero/Body.blend            ("High" detail source, "Hero" game mesh)

Sculpt units are kept here. Rig.py applies the final scale.
"""
import bpy, bmesh, sys, numpy as np
from pathlib import Path

root = Path.cwd()
work = root / 'Library/Hero'
work.mkdir(parents=True, exist_ok=True)
TARGET = 54000

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(root / 'Art/Source/Skenderbeu-sculpt.glb'))
high = next(o for o in bpy.data.objects if o.type == 'MESH')
high.name = 'High'
high.parent = None
bpy.context.view_layer.objects.active = high
high.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)


# The back of the body against the inside of the cape, measured from slices.
BACK = [(-1.1, .06), (-.60, .06), (-.42, .055), (-.36, .085), (-.32, .112), (-.30, .112),
        (-.20, .101), (-.10, .089), (0, .078), (.10, .050), (.20, .052), (.28, .070), (.34, .088)]


def back(z):
    return np.interp(z, [a for a, _ in BACK], [b for _, b in BACK])


def is_cape(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    limit = back(z) - np.maximum(0, x - .17) * .62
    return (z < .335) & (z > -.75) & (y > limit) & (x < .47)


def is_head(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    beard = (x < .098) & (y < -.115) & (z > .478)
    skull = (x < .125) & (z > .612)
    crown = z > .655
    return beard | skull | crown


bm = bmesh.new()
bm.from_mesh(high.data)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
bm.verts.ensure_lookup_table()
P = np.array([v.co for v in bm.verts])
cape = is_cape(P)
head = is_head(P)
bridge = []
for f in bm.faces:
    ids = [v.index for v in f.verts]
    if head[ids].any():
        bridge.append(f)
    elif P[ids, 2].max() < .30:
        k = cape[ids]
        if k.any() and not k.all():
            bridge.append(f)
bmesh.ops.delete(bm, geom=bridge, context='FACES')
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')

# Drop crumbs left by the cuts and the closed pockets inside the voxel shell.
seen, islands = set(), []
for v in bm.verts:
    if v in seen:
        continue
    stack, group = [v], []
    seen.add(v)
    while stack:
        a = stack.pop()
        group.append(a)
        for e in a.link_edges:
            b = e.other_vert(a)
            if b not in seen:
                seen.add(b)
                stack.append(b)
    islands.append(group)
islands.sort(key=len, reverse=True)
print('ISLANDS', [(len(g), [round(c, 2) for c in g[0].co]) for g in islands[:8]], len(islands))
bmesh.ops.delete(bm, geom=[v for g in islands if len(g) < 6000 for v in g], context='VERTS')
bm.to_mesh(high.data)
bm.free()
high.data.shade_smooth()

hero = high.copy()
hero.data = high.data.copy()
hero.name = 'Hero'
bpy.context.collection.objects.link(hero)
bpy.ops.object.select_all(action='DESELECT')
hero.select_set(True)
bpy.context.view_layer.objects.active = hero
# Surface nets leave stair steps. Relax them before collapsing edges.
m = hero.modifiers.new('Relax', 'SMOOTH')
m.factor, m.iterations = .5, 4
m = hero.modifiers.new('Reduce', 'DECIMATE')
m.ratio = TARGET / (2 * len(hero.data.polygons) if len(hero.data.polygons[0].vertices) == 4 else len(hero.data.polygons))
m.use_collapse_triangulate = True
for m in list(hero.modifiers):
    bpy.ops.object.modifier_apply(modifier=m.name)

# Close the small holes that separating the cape left in it. The long borders stay open.
bm = bmesh.new()
bm.from_mesh(hero.data)
fill = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=70)['faces']
bmesh.ops.triangulate(bm, faces=fill)
print('filled', len(fill), 'holes; open edges left', sum(e.is_boundary for e in bm.edges))
bm.to_mesh(hero.data)
bm.free()
hero.data.shade_smooth()

bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.002, area_weight=.35)
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0016, shape_method='CONCAVE')
bpy.ops.object.mode_set(mode='OBJECT')
print('HERO', len(hero.data.vertices), 'verts', len(hero.data.polygons), 'tris')
bpy.ops.wm.save_as_mainfile(filepath=str(work / 'Body.blend'), compress=True)
