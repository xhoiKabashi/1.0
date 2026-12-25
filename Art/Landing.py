"""The two timber landings in the moat where Skuadra e Lirisë stands, one on each side of the bridge.

python3 Art/Landing.py         (from the project root; needs neither Blender nor packages)

Writes  Assets/Resources/Landing.bytes, read by Valley.LoadParts. Unity's axes: x to the right, y up, z to
the castle. The ends must match Landings and the places in Assets/Scripts/Squad.cs; the moat is in Road.py.
"""
import random, struct
from math import cos, pi, sin
from pathlib import Path

DECK, BACK, FRONT = .12, -1.42, -3.12
random.seed(11)
parts = []


def start(name):
    global verts, faces
    verts, faces = [], []
    parts.append((name, verts, faces))


def face(ids, ink):
    a, b, c = (verts[i] for i in ids[:3])
    u, v = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]
    n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
    k = sum(q * q for q in n) ** .5
    if k > 1e-9:
        faces.append((ids, ink, [q / k for q in n]))


def shade(rgb, k):
    return tuple(max(0, min(255, round(c * k))) for c in rgb)


def beam(x0, x1, y0, y1, z0, z1, ink, chip=.012):
    """A sawn piece of timber, its corners a little uneven."""
    n = len(verts)
    for x in (x0, x1):
        for y in (y0, y1):
            for z in (z0, z1):
                verts.append(tuple(c + random.uniform(-chip, chip) for c in (x, y, z)))
    for ids, k in (((0, 1, 3, 2), .9), ((4, 6, 7, 5), .9), ((0, 4, 5, 1), .6), ((2, 3, 7, 6), 1.), ((0, 2, 6, 4), .84), ((1, 5, 7, 3), .8)):
        face([n + i for i in ids], shade(ink, k))


def sandbag(x, y, z, turn=0.):
    """A filled sack: a flattened, squarish lump, sewn at both ends."""
    ink = shade((171, 151, 112), random.uniform(.88, 1.08))
    n, rings, ribs = len(verts), 7, 10
    sag, turn = random.uniform(-.02, .02), turn + random.uniform(-.05, .05)
    for i in range(rings):
        t = -1 + 2 * i / (rings - 1)
        r = (1 - abs(t) ** 3.2) ** .5 * .93 + .07
        for j in range(ribs):
            a = 2 * pi * j / ribs
            p = lambda v: abs(v) ** .72 * (1 if v > 0 else -1)
            px, py, pz = .335 * t, .125 * r * p(sin(a)) - sag * t * t, .20 * (r if abs(t) < 1 else .55) * p(cos(a))
            verts.append((x + px * cos(turn) - pz * sin(turn), y + .115 + py, z + px * sin(turn) + pz * cos(turn)))
    for i in range(rings - 1):
        for j in range(ribs):
            k = (j + 1) % ribs
            low = .74 + .30 * (sin(2 * pi * (j + .5) / ribs) * .5 + .5)
            face([n + i * ribs + j, n + i * ribs + k, n + (i + 1) * ribs + k, n + (i + 1) * ribs + j], shade(ink, low))
    face([n + j for j in range(ribs)][::-1], shade(ink, .7))
    face([n + (rings - 1) * ribs + j for j in range(ribs)], shade(ink, .7))


def landing(name, x0, x1):
    start(name)
    oak = (140, 106, 74)
    x = x0
    while x < x1 - .1:
        w = min(random.uniform(.34, .44), x1 - x)
        beam(x + .012, x + w - .012, DECK - .09, DECK, FRONT + random.uniform(-.05, .05), BACK + random.uniform(-.03, .03), shade(oak, random.uniform(.84, 1.10)))
        x += w
    for z in (FRONT + .22, BACK - .25):
        beam(x0 - .06, x1 + .06, DECK - .27, DECK - .09, z - .09, z + .09, shade(oak, .72))
        k = max(2, round((x1 - x0) / 1.7))
        for i in range(k + 1):
            p = x0 + .12 + (x1 - x0 - .24) * i / k
            beam(p - .10, p + .10, -1.25, DECK - .1, z - .10, z + .10, shade(oak, .60))
    for row in range(3):                         # breastwork, a little broken along the top
        count = int((x1 - x0) / .62)
        step = (x1 - x0) / count
        for i in range(count - (row % 2)):
            p = x0 + step * (i + .5 + .5 * (row % 2))
            if row == 2 and i % 4 == 2:
                continue
            sandbag(p, DECK + row * .195, FRONT + .24 + random.uniform(-.02, .02))


landing('LandingWest', -9.65, -4.10)
landing('LandingEast', 6.35, 10.75)
path = Path('Assets/Resources/Landing.bytes')
with path.open('wb') as f:
    f.write(struct.pack('<i', len(parts)))
    for name, verts, faces in parts:
        f.write(struct.pack('<B', len(name)) + name.encode() + struct.pack('<3f', 0, 0, 0) + struct.pack('<ii', len(verts), len(faces)))
        for v in verts:
            f.write(struct.pack('<3f', *v))
        for ids, ink, n in faces:
            f.write(bytes(ink) + struct.pack('<3f', *n) + struct.pack('<B', len(ids)) + struct.pack(f'<{len(ids)}H', *ids))
        print(name, len(verts), 'points', sum(len(i) - 2 for i, _, _ in faces), 'triangles')
