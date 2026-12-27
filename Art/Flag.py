"""The double-headed eagle of the Albanian flag as polygons.

The drawing is Art/Flag/al.svg from lipis/flag-icons (MIT, see Art/Flag/LICENSE). It
holds one half of the bird and mirrors it, and so does this module. Coordinates are
centred so that the eagle just fits a circle of radius 1, with y upwards.
"""
import re
from math import acos, ceil, cos, pi, radians, sin, sqrt
from pathlib import Path
from xml.etree import ElementTree


def _arc(p, rx, ry, turn, large, sweep, q):
    if p == q or not rx or not ry:
        return [q]
    c, s = cos(radians(turn)), sin(radians(turn))
    dx, dy = (p[0] - q[0]) / 2, (p[1] - q[1]) / 2
    x, y = c * dx + s * dy, c * dy - s * dx
    k = max(1, sqrt((x / rx) ** 2 + (y / ry) ** 2))
    rx, ry = rx * k, ry * k
    f = sqrt(max(0, (rx * ry) ** 2 / ((rx * y) ** 2 + (ry * x) ** 2) - 1)) * (-1 if large == sweep else 1)
    cx, cy = f * rx * y / ry, -f * ry * x / rx
    ox, oy = c * cx - s * cy + (p[0] + q[0]) / 2, s * cx + c * cy + (p[1] + q[1]) / 2

    def angle(ux, uy):
        a = acos(max(-1, min(1, ux / sqrt(ux * ux + uy * uy))))
        return a if uy >= 0 else -a
    a = angle((x - cx) / rx, (y - cy) / ry)
    d = (angle((-x - cx) / rx, (-y - cy) / ry) - a) % (2 * pi)
    if not sweep:
        d -= 2 * pi
    n = max(2, ceil(abs(d) / .45))
    pts = [(ox + c * rx * cos(a + d * i / n) - s * ry * sin(a + d * i / n),
            oy + s * rx * cos(a + d * i / n) + c * ry * sin(a + d * i / n)) for i in range(1, n)]
    return pts + [q]


def _flatten(d):
    """Subpaths of an SVG path, with curves cut into short lines."""
    need = dict(m=2, l=2, h=1, v=1, c=6, s=4, q=4, t=2, a=7, z=0)
    number = re.compile(r'[\s,]*([-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?)')
    flag = re.compile(r'[\s,]*([01])')
    i, op, p, start, ctrl, last, loops = 0, '', (0., 0.), (0., 0.), None, '', []
    while True:
        while i < len(d) and d[i] in ' ,\n\t\r':
            i += 1
        if i >= len(d):
            break
        if d[i].isalpha():
            op = d[i]
            i += 1
        k, rel, v = op.lower(), op.islower(), []
        for j in range(need[k]):
            m = (flag if k == 'a' and j in (3, 4) else number).match(d, i)
            v.append(float(m[1]))
            i = m.end()
        o = p if rel else (0., 0.)
        at = lambda j: (v[j] + o[0], v[j + 1] + o[1])
        if k == 'm':
            p = start = at(0)
            loops.append([p])
            op = 'l' if rel else 'L'
        elif k == 'z':
            p = start
            op = ''
        else:
            if last == 'z':
                loops.append([p])
            if k == 'l':
                new, q = [at(0)], at(0)
            elif k == 'h':
                q = (v[0] + o[0], p[1])
                new = [q]
            elif k == 'v':
                q = (p[0], v[0] + o[1])
                new = [q]
            elif k == 'a':
                q = at(5)
                new = _arc(p, abs(v[0]), abs(v[1]), v[2], v[3], v[4], q)
            else:
                mirror = (2 * p[0] - ctrl[0], 2 * p[1] - ctrl[1]) if ctrl and (k in 'sc') == (last in 'sc') else p
                if k in 'qt':
                    c0 = at(0) if k == 'q' else mirror
                    q = at(2) if k == 'q' else at(0)
                    ctrl = c0
                    a = (p[0] + (c0[0] - p[0]) * 2 / 3, p[1] + (c0[1] - p[1]) * 2 / 3)
                    b = (q[0] + (c0[0] - q[0]) * 2 / 3, q[1] + (c0[1] - q[1]) * 2 / 3)
                else:
                    a, b, q = (at(0), at(2), at(4)) if k == 'c' else (mirror, at(0), at(2))
                    ctrl = b
                size = sum(sqrt((m[0] - n[0]) ** 2 + (m[1] - n[1]) ** 2) for m, n in ((p, a), (a, b), (b, q)))
                n = max(2, min(9, ceil(size / 4.5)))
                new = [tuple((1 - t) ** 3 * p[e] + 3 * t * (1 - t) ** 2 * a[e] + 3 * t * t * (1 - t) * b[e] + t ** 3 * q[e]
                             for e in (0, 1)) for t in (j / n for j in range(1, n + 1))]
            loops[-1].extend(new)
            p = q
            if k not in 'csqt':
                ctrl = None
        last = k
    out = []
    for loop in loops:
        kept = [loop[0]]
        for q in loop[1:]:
            if sqrt((q[0] - kept[-1][0]) ** 2 + (q[1] - kept[-1][1]) ** 2) > .3:
                kept.append(q)
        if sqrt((kept[0][0] - kept[-1][0]) ** 2 + (kept[0][1] - kept[-1][1]) ** 2) <= .3:
            kept.pop()
        out.append(kept)
    return out


def eagle(root):
    """[(outline, [holes]), ...] for the two halves."""
    svg = ElementTree.parse(Path(root) / 'Art/Flag/al.svg').getroot()
    d = next(e.get('d') for e in svg.iter() if e.get('id') == 'al-a')
    half = _flatten(d)
    ys = [y for y in range(200, 320)]
    far = lambda c: max(sqrt((x - 256) ** 2 + (y - c) ** 2) for x, y in half[0])
    middle = min(ys, key=far)
    k = 1 / far(middle)
    side = [[((x - 256) * k, (middle - y) * k) for x, y in loop] for loop in half]
    halves = [side, [[(-x, y) for x, y in reversed(loop)] for loop in side]]
    return [(h[0], h[1:]) for h in halves]


# ---- The long banner of the castle -----------------------------------------------------------------
# Red with a thin gold hem and a forked end, and the eagle whole in its upper half. Art/Castle.py hangs
# two at the gate and Art/Works.py two on the walls, so that all four carry the eagle of the shield.
RED, BLACK, GOLD = (206, 24, 32), (26, 17, 22), (239, 173, 66)
FOLDS = 24


def _thin(points, slack):
    """The outline without the points that lie closer than slack to the line between their neighbours."""
    def run(a, b):
        (x0, y0), (x1, y1) = points[a], points[b % len(points)]
        dx, dy = x1 - x0, y1 - y0
        size = sqrt(dx * dx + dy * dy) or 1e-9
        far, at = max(((abs(dx * (points[i][1] - y0) - dy * (points[i][0] - x0)) / size, i) for i in range(a + 1, b)), default=(0, 0))
        return run(a, at) + run(at, b) if far > slack else [points[a]]
    half = max(range(len(points)), key=lambda i: (points[i][0] - points[0][0]) ** 2 + (points[i][1] - points[0][1]) ** 2)
    return run(0, half) + run(half, len(points))


def _turn(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _area(loop):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(loop, loop[1:] + loop[:1])) / 2


def _triangles(outline, holes):
    """Counter-clockwise triangles of a polygon with holes, by cutting ears."""
    ring = outline if _area(outline) > 0 else outline[::-1]
    for hole in holes:
        hole = hole if _area(hole) < 0 else hole[::-1]
        i, j = min(((i, j) for i in range(len(ring)) for j in range(len(hole))),
                   key=lambda p: (ring[p[0]][0] - hole[p[1]][0]) ** 2 + (ring[p[0]][1] - hole[p[1]][1]) ** 2)
        ring = ring[:i + 1] + hole[j:] + hole[:j + 1] + ring[i:]
    ring, out = list(ring), []
    while len(ring) > 3:
        for i in range(len(ring)):
            a, b, c = ring[i - 1], ring[i], ring[(i + 1) % len(ring)]
            if _turn(a, b, c) <= 1e-12:
                continue
            if any(q not in (a, b, c) and _turn(a, b, q) >= 0 and _turn(b, c, q) >= 0 and _turn(c, a, q) >= 0 for q in ring):
                continue
            out.append((a, b, c))
            ring.pop(i)
            break
        else:
            # Only points in one line are left over here; they have no area.
            ring.pop(min(range(len(ring)), key=lambda i: abs(_turn(ring[i - 1], ring[i], ring[(i + 1) % len(ring)]))))
    return out + [tuple(ring)]


def _cut(poly, low, high):
    """The part of a convex polygon between two upright lines."""
    for limit, side in ((low, 1), (high, -1)):
        kept = []
        for a, b in zip(poly, poly[1:] + poly[:1]):
            da, db = (a[0] - limit) * side, (b[0] - limit) * side
            if da >= 0:
                kept.append(a)
            if (da > 0 > db) or (da < 0 < db):
                t = da / (da - db)
                kept.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
        poly = kept
        if len(poly) < 3:
            return []
    return poly


def fold(x, y):
    """How far the cloth stands out at a point of the banner. In y it is straight, so a fold needs no cuts across."""
    return (.022 - .012 * y) * sin(x * 23 + .8)


def banner(root, long, wide=.80, middle=.60):
    """[(colour, layer, polygon)] of a banner one wide and long high, counter-clockwise, seen from the front.

    x runs from -.5 to .5 and y down from 0. Layer 0 is the cloth; 1 and 2, the hem and the eagle, lie on it.
    The eagle is wide across, with its middle that far below the rod."""
    xs = [i / FOLDS - .5 for i in range(FOLDS + 1)]
    end = lambda x: -long + .16 * long * (1 - 2 * abs(x))
    out = []
    for a, b in zip(xs, xs[1:]):
        out.append((RED, 0, [(a, end(a)), (b, end(b)), (b, 0), (a, 0)]))
        out.append((GOLD, 1, [(a, end(a)), (b, end(b)), (b, end(b) + .04), (a, end(a) + .04)]))
    for a, b in ((xs[0], xs[1]), (xs[-2], xs[-1])):
        out.append((GOLD, 1, [(a, end(a)), (b, end(b)), (b, 0), (a, 0)]))
    bird = eagle(root)
    outline = [p for half, _ in bird for p in half]
    k = wide / (2 * max(x for x, _ in outline))
    centre = (min(y for _, y in outline) + max(y for _, y in outline)) / 2
    for half, holes in bird:
        loops = [[(x * k, (y - centre) * k - middle) for x, y in _thin(loop, .003)] for loop in [half] + holes]
        for tri in _triangles(loops[0], loops[1:]):
            for a, b in zip(xs, xs[1:]):
                piece = _cut(list(tri), a, b)
                if piece and _area(piece) > 1e-8:
                    out.append((BLACK, 2, piece))
    return out
