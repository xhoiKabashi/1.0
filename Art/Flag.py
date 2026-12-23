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
