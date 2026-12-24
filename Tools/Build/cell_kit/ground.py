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
