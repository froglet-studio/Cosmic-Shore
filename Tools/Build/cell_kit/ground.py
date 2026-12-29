"""Ground the fungus cells share: what a mushroom fruits from. Laid on the shore of the core, between planting feet.

    husk(w, d, dom, turn)          the torn bag a fruit broke out of, round one foot
    cord(w, a, b, dom, k)          two twined cords between two feet, with fine threads, and planting ground by them
    tour(points)                   an order that visits every point by its nearest neighbour
"""
import math

import numpy as np

import world as W

FLOOR = 428.0


def arc(a, b, t):
    g = math.acos(float(np.clip(np.dot(a, b), -1, 1)))
    return (a * math.sin((1 - t) * g) + b * math.sin(t * g)) / math.sin(g)


def tour(points):
    """The nearest point not yet seen, until all are; the caller closes the loop."""
    left, out = set(range(1, len(points))), [0]
    while left:
        nxt = max(left, key=lambda j: float(np.dot(points[out[-1]], points[j])))
        out.append(nxt)
        left.remove(nxt)
    return out


def neighbours(points, count):
    """Pairs (i < j) joining each point to its `count` nearest."""
    P = np.asarray(points)
    return sorted({tuple(sorted((i, int(j)))) for i in range(len(P)) for j in np.argsort(-(P @ P[i]))[1:count + 1]})


def husk(w, d, dom, turn, g=1.0):
    """The torn bag the mushroom broke out of: three rows of ragged petals opening round its foot."""
    u, v = W.tangent_pair(d)
    w.part = "husk"
    for row, (r, y, n, lean, L) in enumerate(((70, 4, 13, 0.55, 30), (88, 22, 15, 0.38, 32), (102, 45, 13, 0.75, 26))):
        for k in range(n):
            if row == 2 and k % 3 == 1:
                continue                                  # the tear
            a = turn + (k + 0.5 * (row % 2)) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(d * (FLOOR + 12 * g + y * g) + o * r * g, W.unit(o - d * lean), W.unit(d + o * lean), ((24 - 4 * row) * g, 3.5, L * g), dom if row else W.BLUE)


def cord(w, a, b, dom, k, clear=90.0):
    """Two white cords twined on the floor between two feet, with fine threads running off them to nothing."""
    side = W.unit(np.cross(a, b))
    span = math.acos(float(np.dot(a, b)))
    w.part = "cord"
    lo, hi = clear / FLOOR / span, 1 - clear / FLOOR / span
    n = 46

    def path(t, m):
        s = lo + (hi - lo) * t
        fade = math.sin(math.pi * t) ** 0.6
        return arc(a, b, s) * (FLOOR + 9 + 7 * math.cos(9 * t + m * math.pi)) + side * (
            44 * math.sin(math.pi * t) * math.sin(2.2 * t + k) + m * 17 * fade * math.sin(9 * t + 0.6) + m * 8)
    for m in (-1, 1):
        w.rod([path(t, m) for t in np.linspace(0, 1, n)], 8, 6, 17, dom if m > 0 else W.BLUE, normal=W.unit,
              taper=lambda t: 1.15 - 0.4 * math.sin(math.pi * t))
    w.part = "thread"
    for j in range(7):
        t = 0.12 + 0.76 * j / 6
        m = 1 if j % 2 else -1
        root = path(t, m)
        along = W.unit(path(min(1, t + 0.02), m) - root)
        out = side * m
        for f, lean in ((-1, 0.7), (1, 0.55)):
            tip = lambda s: W.unit(root + (out * (0.9 + 0.1 * f) + along * f * lean) * (14 + 74 * s) + along * f * 26 * s * s) * (FLOOR + 5)
            w.rod([tip(s) for s in np.linspace(0, 1, 8)], 5, 3.5, 13, dom, normal=W.unit, taper=lambda s: 1.2 - 0.75 * s)
        if j % 2 == 0:
            at = W.unit(root + out * 40)
            w.sow(at * (FLOOR + 2), at, W.BED)
        else:
            at = W.unit(root + out * 96)
            w.sow(at * (FLOOR + 2), at, W.LEDGE)


def maze(seed, fineness, waves=30, turns=5):
    """The winding ridge lines of a brain coral on the unit sphere: the lines where a sum of random waves is nought.
    Returns (closed runs of directions, field), the field being above nought on one side of every ridge and below it on
    the other, so its peaks and pits are the middles of the valleys. Valleys are about 3.1 / fineness radians wide."""
    rng = np.random.default_rng(seed)
    K = W.unit(rng.normal(size=(waves, 3))) * fineness
    phase = rng.uniform(0, math.tau, waves)

    def field(d):
        return np.cos(np.asarray(d) @ K.T + phase).sum(-1) / math.sqrt(waves / 2)
    return zero_lines(field, turns), field


def zero_lines(field, turns=5):
    """Closed runs of directions on the unit sphere where field(directions) passes through nought, such as the rim a
    shape leaves on a shell (give it `lambda d: shape(d * r)`). turns 5 follows a line in steps of about 0.03 radians."""
    g = (1 + 5 ** 0.5) / 2
    V = [W.unit(np.array(v, float)) for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
         (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(turns):
        mid, finer = {}, []

        def half(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                V.append(W.unit(V[a] + V[b]))
                mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            x, y, z = half(a, b), half(b, c), half(c, a)
            finer += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = finer
    f = field(np.array(V))
    at, link = {}, {}
    for t in F:
        cut = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (f[a] > 0) != (f[b] > 0):
                k = (min(a, b), max(a, b))
                at[k] = W.unit(V[k[0]] + (V[k[1]] - V[k[0]]) * f[k[0]] / (f[k[0]] - f[k[1]]))
                cut.append(k)
        if len(cut) == 2:
            link.setdefault(cut[0], []).append(cut[1])
            link.setdefault(cut[1], []).append(cut[0])
    seen, runs = set(), []
    for start in link:
        if start in seen:
            continue
        run, k = [], start
        while k is not None:
            seen.add(k)
            run.append(at[k])
            k = next((q for q in link[k] if q not in seen), None)
        runs.append(np.array(run + run[:1]))
    return runs


def smooth(points, n):
    """n rows along a Catmull-Rom curve through `points` (rows of any width: a radius may ride along as a column)."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(p) - 3 - 1e-9, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def loft(w, path, radius, dom, step=22, pane=22, thick=3, ref=None, squash=1.0, skip=None, count=None, fill=0.86, twist=0.0):
    """Rings of panes along a path. `radius` is a list the length of the path. dom and skip take (ring, k, rings, count)."""
    p = np.asarray(path, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    m = max(2, int(round(d[-1] / step)))
    at = np.linspace(0, d[-1], m + 1)
    q = np.column_stack([np.interp(at, d, p[:, i]) for i in range(3)])
    r = np.interp((at[1:] + at[:-1]) / 2, d, np.asarray(radius, float))
    ref = np.array([0.13, 0.9, 0.41]) if ref is None else W.unit(ref)
    for i in range(m):
        z = W.unit(q[i + 1] - q[i])
        x = W.unit(np.cross(z, ref))
        y = np.cross(z, x)
        n = count or max(5, int(round(math.tau * r[i] / pane)))
        for k in range(n):
            if skip and skip(i, k, m, n):
                continue
            a = (k + 0.5 + twist * i) * math.tau / n
            o = x * math.cos(a) * squash + y * math.sin(a)
            slope = (r[min(m - 1, i + 1)] - r[max(0, i - 1)]) / (2 * step)
            w.plate((q[i] + q[i + 1]) / 2 + o * r[i], W.unit(o - z * slope), W.unit(z + o * slope),
                    (2 * r[i] * math.sin(math.pi / n) * fill, thick, step * fill),
                    dom(i, k, m, n) if callable(dom) else dom)
