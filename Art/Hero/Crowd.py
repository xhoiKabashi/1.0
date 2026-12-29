"""Light bodies for the crowd: `python Crowd.py [Serb Roman ...]`, after a soldier's .bytes or textures have changed.

In the battle picture a soldier is some eighty pixels high, and 48 of them march there at once with 50 men
on the wall. For that picture each has a second body with a fraction of the triangles and one small texture.
The sculpted bodies wear thousands of texture patches, which no simplifier can cross. So the shape is
simplified without them, unwrapped again, and the paint is carried over from the nearest place on the full body.

It writes <name>Crowd.bytes (two counts; for every vertex the vertex of the full body that lends it place,
normal and bones; the texture places; the triangles), <name>CrowdAlbedo.png and <name>CrowdMask.png.
HeroModel.cs reads them and SkinnedRig.cs picks the body by its size on the screen.
Needs `pip install numpy scipy pillow meshoptimizer xatlas`. It takes a few seconds for each soldier.
"""
import ctypes
import struct
import sys
import uuid
from pathlib import Path
import numpy as np
import xatlas
from PIL import Image
from meshoptimizer._loader import lib
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

FOLDER = Path(__file__).resolve().parents[2] / 'Assets' / 'StreamingAssets' / 'Hero'
ARMIES = ('Serb', 'Greek', 'Italian', 'Nazi', 'Ottoman', 'Roman')
# The most triangles for each.
SIZE = {**{a: 4200 for a in ARMIES}, **{a + 'Chief': 5000 for a in ARMIES},
        'Sniper': 5000, 'Archer': 3400, 'Rifleman': 3400, 'Rider': 5500, 'Warhorse': 4500,
        **{'Uck' + a: 5000 for a in ('Leader', 'Rifleman', 'Veteran', 'Scout', 'Recon')}}
PAGE = 512
SLACK = .012        # how far the shape may give way; a third of a pixel in the battle picture

# The package's own call does not declare its arguments, so a float would arrive as rubbish.
shorten = lib.meshopt_simplify
shorten.restype = ctypes.c_size_t
_u, _f, _n = ctypes.POINTER(ctypes.c_uint), ctypes.POINTER(ctypes.c_float), ctypes.c_size_t
shorten.argtypes = [_u, _u, _n, _f, _n, _n, _n, ctypes.c_float, ctypes.c_uint, _f]
ABSOLUTE = 4


def read(name):
    """Positions, normals, texture places, strongest bone and triangles, in the layout that HeroModel.cs reads."""
    data = (FOLDER / (name + '.bytes')).read_bytes()
    at = 8
    for _ in range(struct.unpack_from('<i', data)[0]):
        at += 1 + data[at] + 4 + 12 + 12 + 16
    nv, ni = struct.unpack_from('<ii', data, at)
    at += 8
    floats = lambda width, start: np.frombuffer(data, '<f4', nv * width, start).reshape(nv, width)
    p, n, uv, w = floats(3, at), floats(3, at + nv * 12), floats(2, at + nv * 40), floats(4, at + nv * 48)
    bone = np.frombuffer(data, 'u1', nv * 4, at + nv * 64).reshape(nv, 4)[np.arange(nv), w.argmax(1)]
    return p, n, uv, bone, np.frombuffer(data, '<i4', ni, at + nv * 68).reshape(-1, 3)


def simplify(points, tri, most):
    source, place = tri.astype(np.uint32).ravel(), np.ascontiguousarray(points, np.float32)
    out = np.zeros(len(source), np.uint32)
    slack = SLACK
    while True:
        count = shorten(out.ctypes.data_as(_u), source.ctypes.data_as(_u), len(source), place.ctypes.data_as(_f),
                        len(place), 12, most * 3, slack, ABSOLUTE, None)
        if count <= most * 3 * 1.1 or slack > .03:
            return out[:count].reshape(-1, 3).astype(np.int64)
        slack *= 1.25


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def across(p, tri):
    return np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])


def slender(points, tri):
    """The triangles of the loose sticks: parts of a few triangles, long for their width."""
    links = np.vstack([tri[:, :2], tri[:, 1:]])
    _, part = connected_components(coo_matrix((np.ones(len(links)), (links[:, 0], links[:, 1])), shape=(len(points),) * 2), False)
    keep = np.zeros(len(tri), bool)
    of = part[tri[:, 0]]
    for k in np.unique(of):
        mine = of == k
        if mine.sum() <= 24:
            q = points[np.unique(tri[mine])]
            size = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(q.T)), 0))
            keep |= mine & (size[1] < size[2] * .15) & (size[2] > .04)
    return keep


def light(name):
    p, n, uv, bone, tri = read(name)
    # One point for all vertices in the same place on the same bone.
    _, first, point = np.unique(np.column_stack([np.round(p, 5), bone]), axis=0, return_index=True, return_inverse=True)
    point = point.ravel()
    points, whole = p[first], point[tri]
    real = (whole[:, 0] != whole[:, 1]) & (whole[:, 1] != whole[:, 2]) & (whole[:, 2] != whole[:, 0])
    solid = whole[real]
    # The arrows in the quiver are thinner than the slack: they would vanish and leave their feathers in the air.
    stiff = slender(points, solid) if name == 'Archer' else np.zeros(len(solid), bool)
    small = np.vstack([simplify(points, solid[~stiff], SIZE[name] - stiff.sum()), solid[stiff].astype(np.int64)])
    # Every corner takes the vertex there whose normal goes best with the triangle.
    order = np.argsort(point, kind='stable')
    start = np.searchsorted(point[order], np.arange(len(points) + 1))
    way = unit(across(points, small))
    corner = np.empty_like(small)
    for t, abc in enumerate(small):
        for k, q in enumerate(abc):
            here = order[start[q]:start[q + 1]]
            corner[t, k] = here[np.argmax(n[here] @ way[t])]
    # A new texture page.
    atlas = xatlas.Atlas()
    used, compact = np.unique(small, return_inverse=True)
    chart, pack = xatlas.ChartOptions(), xatlas.PackOptions()
    chart.max_cost = 4.
    pack.resolution, pack.padding, pack.bilinear = PAGE, 2, True
    atlas.add_mesh(points[used].astype(np.float32), compact.reshape(-1, 3).astype(np.uint32))
    atlas.generate(chart_options=chart, pack_options=pack)
    _, faces, place = atlas[0]
    place = place * np.array([atlas.width, atlas.height]) / max(atlas.width, atlas.height)
    # A vertex is a place on the page and a vertex of the full body.
    both, faces_out = np.unique(np.column_stack([faces.ravel(), corner.ravel()]), axis=0, return_inverse=True)
    faces_out = faces_out.reshape(-1, 3)
    lend, where = both[:, 1], place[both[:, 0]]

    paint(name, p, uv, tri, whole, points, small, p[lend], where, faces_out)
    path = FOLDER / (name + 'Crowd.bytes')
    path.write_bytes(struct.pack('<ii', len(lend), faces_out.size) + lend.astype('<i4').tobytes()
                     + where.astype('<f4').tobytes() + faces_out.astype('<u2').tobytes())
    for end in ('Crowd.bytes', 'CrowdAlbedo.png', 'CrowdMask.png'):
        meta = FOLDER / (name + end + '.meta')
        if not meta.exists():
            old = (FOLDER / (name + '.bytes.meta')).read_text()
            guid = old.split('guid: ')[1].split()[0]
            meta.write_text(old.replace(guid, uuid.uuid5(uuid.NAMESPACE_URL, name + end + guid).hex))
    print(f'{name}: {len(tri)} triangles and {len(p)} vertices, light {len(faces_out)} and {len(lend)}', flush=True)


def paint(name, p, uv, tri, whole, points, small, q, where, faces):
    """Carry the colours over: every texel looks for the nearest place on the same part of the full body."""
    links = np.vstack([whole[:, :2], whole[:, 1:]])
    _, part = connected_components(coo_matrix((np.ones(len(links)), (links[:, 0], links[:, 1])), shape=(len(points),) * 2), False)
    # Points all over the full body, denser than the texels.
    area = np.linalg.norm(across(p, tri), axis=1) / 2
    rng = np.random.default_rng(7)
    count = np.maximum(3, np.ceil(area / area.sum() * 900000)).astype(int)
    pick = np.repeat(np.arange(len(tri)), count)
    a, b = rng.random(len(pick)), rng.random(len(pick))
    a, b = np.where(a + b > 1, 1 - a, a), np.where(a + b > 1, 1 - b, b)
    mix = np.column_stack([1 - a - b, a, b])
    at = np.einsum('ij,ijk->ik', mix, p[tri[pick]])
    look = np.einsum('ij,ijk->ik', mix, uv[tri[pick]])
    facing = unit(across(p, tri))[pick]
    # Parts lie far from each other in a fourth direction, so that a cloth never takes the colour of the skin below.
    tree = cKDTree(np.column_stack([at, part[whole[pick, 0]] * 10.]))

    fine = PAGE * 2
    texel = []
    for t, abc in enumerate(faces):
        c = where[abc] * fine - .5
        lo, hi = np.maximum(np.floor(c.min(0)).astype(int) - 1, 0), np.minimum(np.ceil(c.max(0)).astype(int) + 1, fine - 1)
        x, y = [g.ravel() for g in np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))]
        (x0, y0), (x1, y1), (x2, y2) = c
        det = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(det) < 1e-9:
            continue
        u = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / det
        v = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / det
        inside = (u > -.02) & (v > -.02) & (u + v < 1.02)
        texel.append(np.column_stack([np.full(inside.sum(), t), x[inside], y[inside], u[inside], v[inside]]))
    texel = np.vstack(texel)
    t, x, y = texel[:, 0].astype(int), texel[:, 1].astype(int), texel[:, 2].astype(int)
    u, v = texel[:, 3], texel[:, 4]
    spot = np.einsum('ij,ijk->ik', np.column_stack([1 - u - v, u, v]), q[faces[t]])
    front = unit(across(q, faces))[t]
    _, near = tree.query(np.column_stack([spot, part[small[t, 0]] * 10.]), k=6, workers=1)
    fits = np.einsum('ijk,ik->ij', facing[near], front) > .2
    best = near[np.arange(len(near)), np.where(fits.any(1), fits.argmax(1), 0)]
    for kind, size in (('Albedo', PAGE), ('Mask', PAGE // 2)):
        full = np.asarray(Image.open(FOLDER / f'{name}{kind}.png').convert('RGB'))
        h, w = full.shape[:2]
        page = np.zeros((fine, fine, 3), np.float32)
        page[y, x] = full[np.clip(((1 - look[best, 1]) * h).astype(int), 0, h - 1), np.clip((look[best, 0] * w).astype(int), 0, w - 1)]
        known = np.zeros((fine, fine), np.float32)
        known[y, x] = 1
        step = fine // size
        weight = known.reshape(size, step, size, step).sum((1, 3))
        soft = page.reshape(size, step, size, step, 3).sum((1, 3)) / np.maximum(weight, 1)[..., None]
        # The empty places between the patches take the nearest colour, so that no dark edge shows from far away.
        have = np.argwhere(weight > 0)
        empty = np.argwhere(weight == 0)
        source = have[cKDTree(have).query(empty)[1]]
        soft[empty[:, 0], empty[:, 1]] = soft[source[:, 0], source[:, 1]]
        Image.fromarray(np.clip(soft + .5, 0, 255).astype(np.uint8)[::-1]).save(FOLDER / f'{name}Crowd{kind}.png')


if __name__ == '__main__':
    for name in sys.argv[1:] or SIZE:
        light(name)
