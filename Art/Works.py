"""The engines of the great attacks, the ram of wave 14 and the siege tower of wave 21, and what the castle
gains as it holds out (Rise0 to Rise4, one after waves 3, 7, 11, 15 and 19).

python3 Art/Works.py         (from the project root; needs neither Blender nor packages)

Writes  Assets/Resources/Works.bytes, read by Valley.LoadParts. Unity's axes: x to the right, y up, z ahead,
the way the engine rolls. The Rise parts are in the places of the world. The wheels, the ram and the bridge are parts of their own; where they hang must
match Assets/Scripts/Engine.cs, which moves them and puts the crew in their places.
"""
import random, struct
from math import cos, pi, sin
from pathlib import Path

import Flag

random.seed(21)
parts = []
OAK, OLD, IRON, STEEL, HIDE, ROPE = (134, 97, 62), (98, 72, 50), (74, 80, 90), (150, 160, 172), (82, 56, 44), (188, 160, 112)
AMBER, NIGHT, BONE, GOLD = (226, 150, 44), (44, 40, 48), (232, 220, 192), (226, 178, 84)


def sub(a, b): return tuple(p - q for p, q in zip(a, b))
def add(a, b, k=1): return tuple(p + q * k for p, q in zip(a, b))
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def unit(a):
    k = sum(c * c for c in a) ** .5
    return tuple(c / k for c in a) if k > 1e-9 else (0, 1, 0)
def shade(rgb, k): return tuple(max(0, min(255, round(c * k))) for c in rgb)
def some(rgb, low=.86, high=1.1): return shade(rgb, random.uniform(low, high))


def start(name, pivot=(0, 0, 0)):
    global verts, faces
    verts, faces = [], []
    parts.append((name, pivot, verts, faces))


def face(ids, ink):
    n = cross(sub(verts[ids[1]], verts[ids[0]]), sub(verts[ids[2]], verts[ids[0]]))
    if sum(c * c for c in n) > 1e-12:
        faces.append((ids, ink, unit(n)))


def bar(a, b, w, h, ink, up=(0, 1, 0), chip=.012, taper=1.):
    """A sawn timber from a to b, w across and h thick, its corners a little uneven."""
    d = unit(sub(b, a))
    side = unit(cross(up if abs(sum(p * q for p, q in zip(d, up))) < .98 else (0, 0, 1), d))
    top, n = cross(d, side), len(verts)
    for at, k in ((a, 1), (b, taper)):
        for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            verts.append(tuple(c + random.uniform(-chip, chip) for c in add(add(at, side, i * w * k / 2), top, j * h * k / 2)))
    for q, k in (((0, 1, 5, 4), .66), ((2, 3, 7, 6), 1.), ((1, 2, 6, 5), .9), ((3, 0, 4, 7), .86), ((3, 2, 1, 0), .8), ((4, 5, 6, 7), .84)):
        face([n + i for i in q], shade(ink, k))


def pole(points, ink, n=12, bands=None):
    """A round piece through (point, radius); bands gives a colour of its own to some of its rings."""
    first, last, side = len(verts), len(points) - 1, None
    for h in range(last + 1):
        d = unit(sub(points[min(h + 1, last)][0], points[max(h - 1, 0)][0]))
        side = unit(cross((0, 1, 0) if abs(d[1]) < .9 else (0, 0, 1), d))
        up = cross(d, side)
        for k in range(n):
            a = 2 * pi * k / n
            verts.append(add(add(points[h][0], side, points[h][1] * cos(a)), up, points[h][1] * sin(a)))
    for h in range(last):
        c = (bands or {}).get(h, ink)
        for k in range(n):
            a, b = first + h * n + k, first + h * n + (k + 1) % n
            face([a, b, b + n, a + n], c)
    face([first + k for k in range(n)][::-1], (bands or {}).get(0, ink))
    face([first + last * n + k for k in range(n)], (bands or {}).get(last - 1, ink))


def slab(corners, thick, ink):
    """A flat piece with any outline, corners in order round its outer side."""
    n, k = len(verts), len(corners)
    out = unit(cross(sub(corners[1], corners[0]), sub(corners[2], corners[0])))
    for c in corners: verts.append(c)
    for c in corners: verts.append(add(c, out, -thick))
    face([n + i for i in range(k)], ink)
    face([n + k + i for i in range(k)][::-1], shade(ink, .7))
    for i in range(k):
        j = (i + 1) % k
        face([n + j, n + i, n + k + i, n + k + j], shade(ink, .82))


def stud(at, out, r=.05, ink=STEEL): pole([(at, r), (add(at, out, r * .8), r * .55)], ink, 6)


def wheel(name, r, w):
    """A solid wheel of planks with an iron tyre, turning about x."""
    start(name)
    n = 20
    pole([((-w / 2, 0, 0), r), ((w / 2, 0, 0), r)], IRON, n)
    for s in (-1, 1):
        x = s * (w / 2 + .012)
        for k in range(-3, 4):                                  # the planks of the disc
            z0, z1 = (k - .5) * r * .245, (k + .5) * r * .245 - .02
            q = [((r * .88) ** 2 - z * z) ** .5 for z in (z0, z1)]
            c = [(x, -q[0], z0), (x, q[0], z0), (x, q[1], z1), (x, -q[1], z1)]
            slab(c if s < 0 else c[::-1], .03, some(OAK, .9, 1.14))
        bar((x + s * .03, 0, -r * .8), (x + s * .03, 0, r * .8), .07, .12, OLD)
        pole([((x, 0, 0), .22), ((x + s * .16, 0, 0), .15)], IRON, 10)
        for k in range(8): stud((x + s * .02, r * .92 * sin(k * pi / 4 + .39), r * .92 * cos(k * pi / 4 + .39)), (s, 0, 0), .05)


# ---- The ram ---------------------------------------------------------------------------------------
# Its house: two sills on four wheels, bents of posts, and a steep roof of planks, hides and iron.
start('RamHouse')
HALF, LONG, EAVE, RIDGE = 1.28, 3.05, 2.75, 4.55
for s in (-1, 1):
    bar((s * HALF, 1.0, -LONG), (s * HALF, 1.0, LONG), .30, .32, OLD)
    bar((s * HALF, EAVE, -LONG - .1), (s * HALF, EAVE, LONG + .1), .24, .24, OAK)
    for z in (-2.85, -.95, .95, 2.85):
        bar((s * HALF, 1.1, z), (s * HALF, EAVE, z), .22, .22, some(OAK))
        bar((s * HALF, 1.2, z + (.8 if z < 0 else -.8)), (s * HALF, 2.4, z), .12, .14, some(OLD))
for z in (-2.85, -.95, .95, 2.85):
    bar((-1.5, .98, z), (1.5, .98, z), .20, .22, OLD)
    bar((-HALF - .1, EAVE + .1, z), (HALF + .1, EAVE + .1, z), .18, .20, OAK)
    for s in (-1, 1): bar((s * (HALF + .5), EAVE - .3, z), (0, RIDGE - .06, z), .15, .16, OAK)
    pole([((0, EAVE + .1, z), .035), ((0, 2.1, z), .035)], IRON, 6)                         # chains of the ram
for s in (-1, 1):
    # Two layers of boards, then a coat of wet hides against fire, laced along the ridge.
    lo, hi = (HALF + .62, EAVE - .42), (.02, RIDGE + .06)
    z = -LONG - .28
    while z < LONG + .25:
        w = random.uniform(.36, .52)
        c = [(s * lo[0], lo[1] + random.uniform(-.05, .05), z), (s * lo[0], lo[1], z + w - .03), (s * hi[0], hi[1], z + w - .03), (s * hi[0], hi[1], z)]
        slab(c if s < 0 else c[::-1], .07, some(OAK, .84, 1.12))
        z += w
    out = unit((s * (hi[1] - lo[1]), lo[0] - hi[0], 0))
    def on(u, z, lift=.03): return add((s * (lo[0] + (hi[0] - lo[0]) * u), lo[1] + (hi[1] - lo[1]) * u, z), out, lift)
    for z0, z1, u0, u1, ink in ((-2.9, -1.35, .26, 1, HIDE), (-1.2, .55, .20, 1, shade(HIDE, .84)), (.7, 2.75, .28, 1, shade(HIDE, 1.12))):
        m = 7
        low = [on(u0 + .05 * sin(i * 2.3 + z0), z0 + (z1 - z0) * i / m, .05) for i in range(m + 1)]
        top = [on(u1, z0 + (z1 - z0) * i / m, .05) for i in range(m + 1)]
        for i in range(m):
            c = [low[i], low[i + 1], top[i + 1], top[i]]
            slab(c if s < 0 else c[::-1], .05, shade(ink, 1 if i % 2 else .95))
    # An amber zigzag and iron straps, so that it reads from far away.
    for k in range(9):
        a, b = on(.10 if k % 2 else .24, -3 + k * .75, .06), on(.24 if k % 2 else .10, -2.25 + k * .75, .06)
        if k < 8: bar(a, b, .13, .05, AMBER, out)
    for z in (-3.2, -1.28, .62, 3.2):
        bar(on(.02, z, .10), on(1, z, .10), .16, .05, IRON, out)
        for u in (.1, .35, .6, .85): stud(on(u, z, .12), out, .07)
bar((0, RIDGE + .12, -LONG - .42), (0, RIDGE + .12, LONG + .42), .20, .20, OLD)
for z in (-3, -1.8, -.6, .6, 1.8, 3):                                                       # spikes on the ridge
    pole([((0, RIDGE + .18, z), .09), ((0, RIDGE + .72, z), .01)], STEEL, 6)
# The gable that the viewers see from behind: boards, a round shield and two crossed spears.
for z, d in ((-LONG - .12, -1), (LONG + .12, 1)):
    for k in range(-3, 4):
        x0, x1 = k * .36 - .17, k * .36 + .17
        y = lambda x: RIDGE - .12 - abs(x) * (RIDGE - EAVE + .4) / (HALF + .6)
        c = [(x0, EAVE + .15, z), (x0, y(x0), z), (x1, y(x1), z), (x1, EAVE + .15, z)]
        slab(c if d < 0 else c[::-1], .06, some(OAK, .8, 1.05))
for s in (-1, 1):
    pole([((-s * 1.0, EAVE - .15, -LONG - .28), .035), ((s * .85, RIDGE + .55, -LONG - .28), .035)], OLD, 6)
    pole([((s * .85, RIDGE + .55, -LONG - .28), .075), ((s * 1.1, RIDGE + .92, -LONG - .28), .005)], STEEL, 5)
pole([((0, 3.42, -LONG - .24), .56), ((0, 3.42, -LONG - .34), .54), ((0, 3.42, -LONG - .40), .40)], AMBER, 18, {0: IRON})
pole([((0, 3.42, -LONG - .38), .20), ((0, 3.42, -LONG - .52), .08)], STEEL, 12)

# The log, hung in chains. Its head is an iron ram with curled horns.
start('RamLog', (0, 1.95, 0))
pole([((0, 0, -3.3), .30), ((0, 0, -3.2), .36), ((0, 0, -2.2), .37), ((0, 0, -2.0), .37), ((0, 0, -.2), .38), ((0, 0, 0), .38), ((0, 0, 1.8), .39), ((0, 0, 2.0), .39), ((0, 0, 2.9), .40), ((0, 0, 3.0), .40)],
     (150, 108, 68), 14, {0: (190, 150, 100), 2: IRON, 4: IRON, 6: IRON, 8: IRON})
pole([((0, 0, 2.95), .50), ((0, .02, 3.3), .54), ((0, .02, 3.7), .46), ((0, -.04, 4.05), .34), ((0, -.10, 4.28), .22)], IRON, 14, {0: STEEL, 3: STEEL})
for s in (-1, 1):
    curl = []
    for i in range(12):
        a = -.5 + i * .5
        r = .50 - .028 * i
        curl.append(((s * (.42 + .045 * i), .08 + r * cos(a), 3.42 - r * sin(a) * .9), .17 - .0125 * i))
    pole(curl, BONE, 8)
    pole([((s * .30, .20, 3.86), .07), ((s * .36, .22, 3.94), .02)], AMBER, 6)
wheel('RamWheel', .92, .34)

# ---- The tower -------------------------------------------------------------------------------------
# Three floors on wheels, boarded and hung with hides in front and at the sides, open at the back, where
# the ladders are and where the viewers look in. Crossbowmen stand behind the parapet on top.
start('TowerHouse')
FLOORS = (.95, 3.0, 5.0, 6.9)
def wide(y): return 1.95 - .055 * y
for sx in (-1, 1):
    for sz in (-1, 1):
        bar((sx * wide(.8), .8, sz * wide(.8)), (sx * wide(8.0), 8.0, sz * wide(8.0)), .30, .30, OLD, (0, 0, 1))
for y in FLOORS:
    w = wide(y)
    for s in (-1, 1):
        bar((-w - .12, y, s * w), (w + .12, y, s * w), .24, .26, OAK)
        bar((s * w, y, -w - .12), (s * w, y, w + .12), .24, .26, OAK)
    x = -w
    while x < w - .1:
        q = min(random.uniform(.34, .46), w - x)
        bar((x + q / 2, y + .10, -w), (x + q / 2, y + .10, w), q - .03, .08, some(OAK, .9, 1.12))
        x += q
def boards(a, b, y0, y1, out, gap=None):
    """Upright boards between two corners; a and b are (x sign, z sign)."""
    k = 9
    for i in range(k):
        if gap and gap(i, y0): continue
        u0, u1 = i / k, (i + 1) / k - .012
        p = lambda u, y: (wide(y) * (a[0] + (b[0] - a[0]) * u) + out[0] * .16, y, wide(y) * (a[1] + (b[1] - a[1]) * u) + out[2] * .16)
        top = y1 + random.uniform(-.06, .06)
        c = [p(u0, y0), p(u0, top), p(u1, top), p(u1, y0)]
        n = cross(sub(c[1], c[0]), sub(c[2], c[0]))
        slab(c if sum(m * o for m, o in zip(n, out)) > 0 else c[::-1], .07, some(OAK, .80, 1.10))
for lo, hi in ((.75, 2.9), (2.95, 4.9), (4.95, 6.8)):
    slit = lambda i, y: y > 2 and i in (2, 6)
    boards((1, -1), (1, 1), lo, hi, (1, 0, 0), slit)
    boards((-1, -1), (-1, 1), lo, hi, (-1, 0, 0), slit)
    boards((-1, 1), (1, 1), lo, hi, (0, 0, 1))
    # The back: only its outer thirds are boarded.
    boards((-1, -1), (1, -1), lo, hi, (0, 0, -1), lambda i, y: 2 <= i <= 6)
for (a, b, out) in (((1, -1), (1, 1), (1, 0, 0)), ((-1, -1), (-1, 1), (-1, 0, 0)), ((-1, 1), (1, 1), (0, 0, 1)), ((-1, -1), (1, -1), (0, 0, -1))):
    boards(a, b, 7.0, 7.95, out)                                                            # the parapet
    w = wide(8) + .20
    bar((a[0] * w, 7.98, a[1] * w), (b[0] * w, 7.98, b[1] * w), .16, .12, OLD)
    for y in (2.95, 4.95, 6.95):                                                            # iron bands
        w = wide(y) + .25
        p, q = (a[0] * w, y, a[1] * w), (b[0] * w, y, b[1] * w)
        bar(p, q, .06, .22, IRON)
        for k in range(1, 8): stud(add(add(p, sub(q, p), k / 8), out, .03), out, .07)
for s in (-1, 1):                                                                           # hides at the sides
    for y0, y1, z0, z1, ink in ((3.2, 4.8, -1.4, .2, HIDE), (5.2, 6.7, -.2, 1.3, shade(HIDE, .86)), (1.0, 2.7, .1, 1.5, shade(HIDE, 1.1))):
        x = lambda y: s * (wide(y) + .27)
        c = [(x(y0), y0 + .12, z0), (x(y0), y0, (z0 + z1) / 2), (x(y0), y0 + .16, z1), (x(y1), y1, z1), (x(y1), y1, z0)]
        slab(c if s < 0 else c[::-1], .05, some(ink, .95, 1.05))
for y0, y1, x in ((1.05, 3.1, -.35), (3.1, 5.1, .35), (5.1, 7.0, -.35)):                    # ladders
    foot, top = -wide(y0) - .05, -wide(y1) + .5
    for s in (-1, 1): bar((x + s * .30, y0, foot), (x + s * .30, y1, top), .09, .10, ROPE)
    for k in range(1, 7):
        u = k / 7
        bar((x - .32, y0 + (y1 - y0) * u, foot + (top - foot) * u - .03), (x + .32, y0 + (y1 - y0) * u, foot + (top - foot) * u - .03), .07, .07, ROPE)
w = wide(7.4) + .30                                                                         # shields along the parapet, in the colours of the armies
for i, ink in enumerate(((47, 126, 90), AMBER, (58, 92, 168), (112, 70, 150), (194, 171, 124))):
    x = (i - 2) * .66
    pole([((x, 7.42, -w), .32), ((x, 7.42, -w - .07), .31), ((x, 7.42, -w - .11), .20)], ink, 14, {0: IRON})
    pole([((x, 7.42, -w - .09), .11), ((x, 7.42, -w - .17), .05)], STEEL, 8)
for s in (-1, 1):                                                                           # two standards at the back corners
    p = (s * (wide(8) + .06), 7.9, -wide(8))
    pole([(p, .05), (add(p, (0, 2.0, 0)), .035)], OLD, 6)
    pole([(add(p, (0, 2.0, 0)), .08), (add(p, (0, 2.35, 0)), .005)], GOLD, 6)
    m = 8
    row = [(p[0] + s * i * .19, p[1] + 1.88 - .02 * i, p[2] - .12 * sin(i * .9)) for i in range(m)]
    for i in range(m - 1):
        h0, h1 = .95 - .11 * i, .95 - .11 * (i + 1)
        c = [add(row[i], (0, -h0, 0)), row[i], row[i + 1], add(row[i + 1], (0, -h1, 0))]
        slab(c if s > 0 else c[::-1], .03, AMBER if i % 3 else NIGHT)

# The bridge that falls on the wall, hinged at the front of the third floor.
start('TowerBridge', (0, 5.1, 1.95))
for i in range(7):
    x = -1.26 + i * .42
    bar((x, .0, 0), (x, 0, 2.9 + random.uniform(-.08, .08)), .39, .10, some(OAK, .86, 1.1))
for z in (.3, 1.5, 2.6): bar((-1.5, -.08, z), (1.5, -.08, z), .20, .10, OLD)
for s in (-1, 0, 1): pole([((s * 1.2, -.02, 2.8), .08), ((s * 1.2, -.30, 3.25), .01)], STEEL, 6)
wheel('TowerWheel', .80, .36)


# ---- The castle grows -------------------------------------------------------------------------------
# The places are those of Castle.py and District.py: the wooden galleries, the long roof, the arch, the posts
# of the bridge, the turrets of the keep. Nothing here may stand in front of the archers.
RED, DEEP, TILE, WHITE = (200, 34, 38), (138, 20, 30), (176, 72, 48), (238, 232, 218)
BRIGHT = (246, 200, 104)
CELLS, BIRD = Flag.cloth(Path(__file__).resolve().parents[1])
FLAG_RED, FLAG_BLACK = Flag.RED, Flag.BLACK


def ball(at, r, ink, n=10, squash=1.):
    pole([(add(at, (0, squash * r * sin(a), 0)), max(.004, r * cos(a))) for a in (-1.5, -.9, -.3, .3, .9, 1.5)], ink, n)


def lay(place):
    """The flag of Albania from Art/Flag.py; place(u, v, out) puts a point of it, u and v from -.5 to .5, on its folds."""
    for pieces, ink, out in ((CELLS, FLAG_RED, 0), (BIRD, FLAG_BLACK, .03)):
        known = {}
        for piece in pieces:
            for q in piece:
                if q not in known:
                    known[q] = len(verts)
                    verts.append(place(*q, out))
            face([known[q] for q in piece[::-1]], ink)


def banner(x, top, z, w, turn=0.):
    """The flag, hung by its long side from a gilded rod; turn is its slope round a tower."""
    c, q, h = cos(turn), sin(turn), w * 5 / 7
    P = lambda u, y, out=0.: (x + u * c - out * q, y, z - u * q - out * c)
    pole([(P(-w * .53, top), .045), (P(w * .53, top), .045)], BRIGHT, 8)
    for s in (-1, 1): ball(P(s * w * .54, top), .08, BRIGHT, 8)
    lay(lambda u, v, out: P(u * w, top - .03 - (.5 - v) * h, .05 + .04 * sin(u * 11 + 1) * (.8 - v) + out))


def outline():
    """Half of the double eagle, from Assets/Scripts/Emblem.cs."""
    text = (Path(__file__).resolve().parents[1] / 'Assets/Scripts/Emblem.cs').read_text(encoding='utf-8')
    row = [int(q) for q in text.split('half={')[1].split('}')[0].replace('\n', ' ').split(',')]
    return [(row[i] / 1000, row[i + 1] / 1000) for i in range(0, len(row), 2)]


def ears(points):
    """Triangles of a simple polygon, by cutting ears."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    left, out = list(range(len(points))), []
    if area < 0: left.reverse()
    turn = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(left) > 3:
        for i in range(len(left)):
            a, b, c = left[i - 1], left[i], left[(i + 1) % len(left)]
            A, B, C = points[a], points[b], points[c]
            if turn(A, B, C) <= 0: continue
            if any(turn(A, B, points[q]) >= 0 and turn(B, C, points[q]) >= 0 and turn(C, A, points[q]) >= 0
                   for q in left if q not in (a, b, c) and points[q] not in (A, B, C)): continue
            out.append((a, b, c)); left.pop(i); break
        else: left.pop(0)
    return out + [tuple(left)]


HALF_EAGLE = outline()
CUTS = ears(HALF_EAGLE)


def crest(at, r, thick, ink, turn=0., lit=None):
    """The double eagle, r high from its middle, raised thick from the wall; it looks towards -z."""
    c, q = cos(turn), sin(turn)
    for s in (1, -1):
        n, k = len(verts), len(HALF_EAGLE)
        for out in (thick, 0):
            for x, y in HALF_EAGLE:
                u = x * r * s
                verts.append((at[0] + u * c - out * q, at[1] + y * r, at[2] - u * q - out * c))
        for t in CUTS:
            t = t if s < 0 else t[::-1]
            face([n + i for i in t], ink)
        for i in range(k):
            j = (i + 1) % k
            e = [n + i, n + j, n + k + j, n + k + i]
            face(e if s > 0 else e[::-1], shade(ink, .72))
            face((e if s < 0 else e[::-1]), shade(ink, .72))


# 1. Round shields along both galleries and flags on the walls below them.
start('Rise0')
for x0, x1 in ((-12.2, -5.4), (7.1, 11.9)):
    k = round((x1 - x0) / .92)
    for i in range(k + 1):
        x = x0 + (x1 - x0) * i / k
        ink, rim = ((RED, BRIGHT), ((38, 34, 42), RED), (BRIGHT, DEEP))[i % 3]
        pole([((x, 5.26, -1.27), .40), ((x, 5.26, -1.36), .39), ((x, 5.26, -1.40), .30), ((x, 5.26, -1.45), .12)], ink, 18, {0: rim, 1: rim})
        pole([((x, 5.26, -1.43), .12), ((x, 5.26, -1.54), .05)], BRIGHT, 10)
for x in (-9.95, -7.75, 8.65, 10.70): banner(x, 4.15, -.98, 1.85)

# 2. The long roof is whole again, its ridge gilded, and so is the arch over the gate.
start('Rise1')
low, high = (10.10, 13.86), (11.90, 17.02)
rows = 9
for j in range(rows):
    x = -12.02 - .22 * (j % 2)
    y0, z0 = (low[i] + (high[i] - low[i]) * j / rows for i in (0, 1))
    y1, z1 = (low[i] + (high[i] - low[i]) * (j + 1.25) / rows for i in (0, 1))
    while x < 12:
        w = .62
        a, b = max(-12.05, x), min(12.05, x + w - .03)
        if b > a: slab([(a, y0 + .20, z0), (a, y1 + .13, z1), (b, y1 + .13, z1), (b, y0 + .20, z0)], .08, some(TILE, .84, 1.12))
        x += w
bar((-12.15, 12.06, 17.0), (12.15, 12.06, 17.0), .26, .20, BRIGHT)
bar((-12.1, 10.16, 13.76), (12.1, 10.16, 13.76), .12, .16, BRIGHT)
for i in range(9):
    x = -12 + i * 3
    ball((x, 12.32, 17.0), .20, BRIGHT); pole([((x, 12.4, 17), .08), ((x, 12.95, 17), .01)], BRIGHT, 6)
for i in range(18):                                                                         # the arch
    a, b = pi * i / 18, pi * (i + 1) / 18
    for r, w, ink in ((2.52, .17, BRIGHT), (2.10, .10, GOLD)):
        slab([(.83 + (r + w) * cos(a), 2.36 + (r + w) * sin(a), -.80), (.83 + r * cos(a), 2.36 + r * sin(a), -.80), (.83 + r * cos(b), 2.36 + r * sin(b), -.80), (.83 + (r + w) * cos(b), 2.36 + (r + w) * sin(b), -.80)][::-1], .28, ink)
    if i % 2: ball((.83 + 2.36 * cos(a), 2.36 + 2.36 * sin(a), -.80), .085, BRIGHT, 8)
for s in (-1, 1):
    for r, w, ink in ((2.60, .17, BRIGHT), (2.15, .10, GOLD)): bar((.83 + s * r, .1, -.72), (.83 + s * r, 2.36, -.72), w, .14, ink)

# 3. Two eagles on pillars, on either side of the bridge.
start('Rise2')
for x in (-3.72, 5.38):
    z = -2.45
    bar((x, -.9, z), (x, .25, z), .84, .84, (150, 142, 130)); bar((x, .25, z), (x, 1.75, z), .62, .62, (206, 198, 182))
    bar((x, .42, z), (x, .56, z), .70, .70, BRIGHT); bar((x, 1.75, z), (x, 1.95, z), .82, .82, (222, 214, 198)); bar((x, 1.60, z), (x, 1.70, z), .70, .70, BRIGHT)
    s = 1 if x < 0 else -1                                                                  # they look at the road between them
    y = 1.95
    pole([((x, y, z), .16), ((x, y + .25, z - .02), .29), ((x + s * .02, y + .62, z - .05), .33), ((x + s * .05, y + .98, z - .08), .22), ((x + s * .08, y + 1.18, z - .10), .17), ((x + s * .13, y + 1.36, z - .13), .17), ((x + s * .17, y + 1.48, z - .15), .08)], BRIGHT, 12)
    pole([((x + s * .24, y + 1.36, z - .20), .09), ((x + s * .40, y + 1.30, z - .28), .05), ((x + s * .43, y + 1.20, z - .29), .01)], (238, 160, 60), 6)
    for w in (-1, 1):
        for k in range(6):                                                                  # half-open wings, feather by feather
            a = .35 + k * .24
            root_, tip = (x + w * .22, y + .92 - k * .07, z + .06), (x + w * (.42 + .62 * cos(a * .8) + .05 * k), y + 1.72 - .29 * k, z + .22 - .03 * k)
            d = unit(sub(tip, root_)); side = unit(cross(d, (0, 0, 1)))
            q = [add(root_, side, .09), add(tip, side, .07), add(tip, d, .16), add(tip, side, -.07), add(root_, side, -.09)]
            slab(q if cross(sub(q[1], q[0]), sub(q[2], q[0]))[2] < 0 else q[::-1], .05, shade(BRIGHT, 1.06 - .07 * k))

# 4. Red spires on the four turrets of the keep, and flags on the outer towers.
start('Rise3')
for x in (5.56, 11.67):
    for z in (20.0, 26.73):
        y, n = 19.05, 12
        for j, (r0, r1, h0, h1) in enumerate(((1.42, .98, 0, .80), (1.03, .54, .72, 1.72), (.59, .03, 1.64, 3.0))):
            for k in range(n):
                a, b = 2 * pi * k / n, 2 * pi * (k + 1) / n
                slab([(x + r0 * cos(a), y + h0, z + r0 * sin(a)), (x + r1 * cos(a), y + h1, z + r1 * sin(a)), (x + r1 * cos(b), y + h1, z + r1 * sin(b)), (x + r0 * cos(b), y + h0, z + r0 * sin(b))], .06, some(RED if j % 2 == 0 else shade(RED, .86), .93, 1.05))
            pole([((x, y + h0 - .05, z), r0 + .04), ((x, y + h0 + .07, z), r0 + .02)], BRIGHT, n)
        ball((x, y + 3.05, z), .18, BRIGHT); pole([((x, y + 3.15, z), .06), ((x, y + 3.9, z), .01)], BRIGHT, 6)
for x, turn in ((-13.25, .3), (13.25, -.3)): banner(x, 6.3, -1.38, 2.1, turn)  # high enough to be seen over the trees

# 5. The golden double eagle over the gate, in a wreath, with a lantern on each side.
start('Rise4')
pole([((.83, 5.66, -.80), 1.36), ((.83, 5.66, -.92), 1.36), ((.83, 5.66, -.98), 1.24), ((.83, 5.66, -.95), 1.20)], DEEP, 32, {0: BRIGHT, 1: BRIGHT, 2: DEEP})
crest((.83, 5.66, -.97), 1.08, .12, BRIGHT)
for k in range(26):
    a = -pi * .92 + k * (pi * .84) / 25
    p = (.83 + 1.48 * cos(a), 5.66 + 1.48 * sin(a), -.92)
    d = (-sin(a), cos(a), 0) if cos(a) > 0 else (sin(a), -cos(a), 0)
    pole([(p, .03), (add(p, d, .14), .085), (add(p, d, .32), .01)], (86, 132, 58) if k % 2 else (112, 156, 70), 6)
ball((.83, 4.16, -1.02), .16, RED)


# The pole and the cloth of the flags that go up when the match is won; Splendour.cs lets the cloth wave.
# It starts at the pole and is one long, with its middle at height 0.
start('FlagPole')
pole([((0, 0, 0), .10), ((0, 5.6, 0), .07)], OLD, 8)
ball((0, 5.68, 0), .15, BRIGHT); pole([((0, 5.75, 0), .06), ((0, 6.2, 0), .01)], BRIGHT, 6)
start('Flag')
lay(lambda u, v, out: (u + .5, v * 5 / 7, -out / 3.5))


def write(path):
    with path.open('wb') as f:
        f.write(struct.pack('<i', len(parts)))
        for name, pivot, points, polys in parts:
            f.write(bytes([len(name)]) + name.encode() + struct.pack('<3f2i', *pivot, len(points), len(polys)))
            for p in points: f.write(struct.pack('<3f', *p))
            for ids, ink, n in polys:
                f.write(bytes(ink) + struct.pack('<3fB', *n, len(ids)))
                for i in ids: f.write(struct.pack('<H', i))
            print(name, len(points), 'points', sum(len(i) - 2 for i, _, _ in polys), 'triangles')


write(Path(__file__).resolve().parents[1] / 'Assets/Resources/Works.bytes')
