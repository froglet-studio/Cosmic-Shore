#!/usr/bin/env python3
"""What a reef has grown over: an anchor, a diver's helmet and a tall jar leaning in the sand (FigureFlora).

    python3 Tools/Build/wreck_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A, B = W.unit(RIGHT * 0.94 + NEAR * 0.34), W.unit(NEAR * 0.94 - RIGHT * 0.34)


def ring(f, c, u, v, r, n, wide, thick, part, face=None, root=False):
    for i in range(n):
        g0, g1 = (u * math.cos(a) + v * math.sin(a) for a in (i * TAU / n, (i + 1) * TAU / n))
        bar(f, c + g0 * r, c + g1 * r, W.unit(g0 + g1) if face is None else face, wide, thick, part, root and i == 0)


def anemone(f, c, up, size, k=0):
    """A short column with a double crown of tentacles curling out."""
    u = W.unit(np.cross(up, RIGHT * 0.9 + UP * 0.2 + NEAR * 0.1))
    v = np.cross(up, u)
    P, r = bent([c, c + up * size * 0.7], [size * 0.30, size * 0.40], 7.0)
    lathe(f, P, r, 7, 2.4, "column")
    top = c + up * size * 0.7
    for i in range(15):
        a = i * W.GOLDEN + k
        o = u * math.cos(a) + v * math.sin(a)
        q = 0.18 + 0.24 * (i % 3) / 2
        string(f, [top + o * size * q, top + o * size * (q + 0.16) + up * size * 0.40, top + o * size * (q + 0.55) + up * size * 0.62], [3.6, 3.2, 2.2], 0.9, "tentacle", step=7.4)


def branch(f, c, up, size, k=0, depth=3):
    """A stub of branching coral."""
    def grow(p, d, long, wide, left, s):
        q = p + d * long
        string(f, [p, q], [wide, wide * 0.84], 0.95, "coral", step=7.6)
        if left:
            for e in range(2 + (s % 2)):
                g = turned(e, 2 + (s % 2), s * 1.3)
                grow(q, W.unit(d + g * 0.62 + UP * 0.12), long * 0.78, wide * 0.80, left - 1, s * 2 + e)
    grow(c, up, size * 0.40, size * 0.20, depth, k + 3)


def tufts(f, c, up, n, size, k=0):
    """Ribbons of weed streaming one way."""
    for i in range(n):
        o = turned(i, 0, k)
        b = c + o * 3.4 * math.sqrt(i)
        t = size * (0.8 + 0.25 * math.sin(i * 2.1 + k))
        string(f, [b, b + up * t * 0.4 + o * 3.0, b + up * t * 0.75 + RIGHT * t * 0.24, b + up * t * 0.92 + RIGHT * t * 0.56], [4.6, 6.0, 5.4, 2.6], 0.32, "weed", step=8.4)


def anchor():
    """An old anchor taken by the reef: ring, crossbar and shank, two arms sweeping up to broad pointed flukes, three links of chain, coral on the arms and anemones where the stock crosses."""
    f = Figure()
    low, top = -98.0, 92.0
    for x in (-3.6, 3.6):          # the shank
        for z in (-3.6, 3.6):
            string(f, [A * x + B * z + UP * low, A * x * 0.8 + B * z + UP * (top - 8.0)], [7.4, 6.4], 1.0, "iron", root=(x < 0 and z < 0))
    for e in (-1.0, 1.0):          # the arms and the flukes
        run = [A * e * 92.0 * math.sin(a) + UP * (low + 92.0 * (1.0 - math.cos(a)) - 6.0) for a in (0.0, 0.22, 0.44, 0.66, 0.88, 1.10)]
        P, r = bent(run, [10.0, 10.0, 9.4, 8.4, 7.4, 6.0], 8.4)
        lathe(f, P, r, 8, 3.2, "iron")
        d = W.unit(run[-1] - run[-2])
        n = W.unit(np.cross(d, B))
        tip = run[-1]
        for i in range(6):
            w = (30.0, 34.0, 28.0, 20.0, 12.0, 5.0)[i]
            m = max(1, round(w / 7.4))
            for j in range(m):
                f.plate(tip + d * (-13.0 + 8.0 * i) + B * ((j + 0.5) / m * 2.0 - 1.0) * w / 2, n, d, (w / m * 0.94, 4.6, 7.6), "fluke")
    P, r = bent([-B * 62.0 + UP * (top - 26.0), UP * (top - 26.0), B * 62.0 + UP * (top - 26.0)], [6.0, 7.4, 6.0], 8.4)          # the stock, across the arms
    lathe(f, P, r, 7, 3.0, "stock")
    P, r = bent([-A * 52.0 + UP * (top - 26.0), UP * (top - 26.0), A * 52.0 + UP * (top - 26.0)], [6.0, 7.0, 6.0], 8.4)
    lathe(f, P, r, 7, 3.0, "stock")
    for e in (-1.0, 1.0):
        ring(f, A * e * 54.0 + UP * (top - 26.0), UP, B, 8.6, 8, 7.0, 6.0, "stock")
    hole = UP * (top + 9.0)
    ring(f, hole, A, UP, 16.0, 13, 6.4, 6.4, "iron")
    c = hole + UP * 14.0
    way = [W.unit(UP * 0.8 + A * 0.6), W.unit(UP * 0.35 + A), W.unit(A - UP * 0.25)]
    for k, d in enumerate(way):          # the chain
        s = B if k % 2 == 0 else W.unit(np.cross(d, B))
        mid = c + d * 15.0
        for i in range(12):
            a0, a1 = i * TAU / 12, (i + 1) * TAU / 12
            p, q = (mid + d * 18.0 * math.cos(a) + s * 9.4 * math.sin(a) for a in (a0, a1))
            bar(f, p, q, W.unit((p + q) / 2 - mid), 5.0, 5.0, "chain")
        c = mid + d * 13.0
    for k, (x, y, size) in enumerate(((-58.0, 26.0, 34.0), (-22.0, 9.0, 26.0), (46.0, 18.0, 36.0), (22.0, 8.0, 22.0))):
        up = W.unit(UP * 0.9 - A * x * 0.004 + B * (0.45 if k % 2 else -0.45))
        (branch if k % 2 == 0 else tufts)(f, A * x + UP * (low + y - 2.0), up, *((size, k) if k % 2 == 0 else (6, size * 1.7, k)))
    anemone(f, A * 9.0 + B * 9.0 + UP * (top - 22.0), W.unit(B * 0.8 + UP * 0.6 + A * 0.3), 24.0, 1)
    anemone(f, -A * 34.0 + UP * (top - 18.0), UP, 20.0, 2)
    f.c = [c - A * 38.0 for c in f.c]          # the crystal hangs in the curve of one arm
    return f.finish(13.0, heart=ROOM)


def helmet():
    """A diver's helmet the reef has moved into, its back rusted open: a round copper dome bolted to a wide breastplate, a barred round window in front with the glass gone, two side windows, a valve on top and anemones, coral and weed growing on it."""
    f = Figure()
    c = UP * 10.0
    R = 62.0
    look = W.unit(B + A * 0.10)
    sides = (W.unit(A - B * 0.15), W.unit(-A - B * 0.15))
    rows = 13
    for j in range(rows):          # the dome
        z = math.pi * (0.05 + 0.75 * (j + 0.5) / rows)
        n = max(5, round(TAU * R * math.sin(z) / 8.8))
        for i in range(n):
            o = turned(i + 0.5 * (j % 2), n) * math.sin(z) + UP * math.cos(z)
            if float(o @ look) > 0.900 or float(o @ -look) > 0.780 or any(float(o @ s) > 0.945 for s in sides):
                continue
            f.plate(c + o * R, o, W.unit(np.cross(o, UP)), (R * math.pi * 0.75 / rows * 0.93, 3.6, TAU * R * math.sin(z) / n * 0.93), "copper")
    for o, r, m in ((look, 27.0, 20), (sides[0], 20.0, 15), (sides[1], 20.0, 15)):          # the windows
        u = W.unit(np.cross(o, UP))
        v = np.cross(u, o)
        d = math.sqrt(R * R - r * r)
        ring(f, c + o * (d + 1.0), u, v, r + 1.0, m, 9.0, 6.0, "rim")
        ring(f, c + o * (d + 9.0), u, v, r, m, 8.0, 5.0, "rim")
        for s in (-0.42, 0.42) if m > 15 else (0.0,):          # the bars
            h = math.sqrt(1.0 - s * s) * r
            string(f, [c + o * (d + 11.0) + u * s * r - v * h, c + o * (d + 13.0) + u * s * r + v * h], [4.4, 4.4], 1.0, "bar")
            string(f, [c + o * (d + 11.0) + v * s * r - u * h, c + o * (d + 13.0) + v * s * r + u * h], [4.4, 4.4], 1.0, "bar")
    neck = c - UP * R * math.cos(math.pi * 0.20)
    for j, (h, r, w, t) in enumerate(((0.0, 40.0, 8.0, 6.0), (-8.0, 43.0, 8.0, 5.0))):
        ring(f, neck + UP * h, A, B, r, 30, w, t, "collar")
    for j in range(6):          # the breastplate, wider side to side and dipping front and back
        q0, q1 = (j / 6, (j + 1) / 6)
        for i in range(40):
            a = (i + 0.5 * (j % 2)) * TAU / 40
            def at(q):
                x = 44.0 + 46.0 * q
                y = 42.0 + 26.0 * q
                return neck + A * math.cos(a) * x + B * math.sin(a) * y - UP * (12.0 + 30.0 * q ** 1.5 + 9.0 * q * abs(math.sin(a)))
            p, q = at(q0), at(q1)
            o = A * math.cos(a) + B * math.sin(a)
            wide = (44.0 + 46.0 * (q0 + q1) / 2) * 0.86 * TAU / 40 * 0.92
            bar(f, p, q, W.unit(o * 0.5 + UP), wide, 3.4, "plate", root=(j == 5 and i == 3))
    for i in range(12):          # the bolts
        o = A * math.cos((i + 0.5) * TAU / 12) * 56.0 + B * math.sin((i + 0.5) * TAU / 12) * 48.0
        f.plate(neck + o - UP * (11.0 + 4.0 * abs(math.sin((i + 0.5) * TAU / 12))), UP, A, (7.0, 8.0, 7.0), "bolt")
    P, r = bent([c + UP * (R - 2.0), c + UP * (R + 14.0)], [9.0, 8.0], 7.6)          # the valve
    lathe(f, P, r, 8, 3.0, "valve")
    P, r = bent([c + W.unit(UP * 0.75 - B * 0.66) * (R - 1.0), c + W.unit(UP * 0.75 - B * 0.66) * (R + 14.0), c + UP * (R + 22.0) - B * 72.0, c + UP * (R - 6.0) - B * 98.0], [9.0, 8.0, 7.0, 6.4], 8.0)
    lathe(f, P, r, 8, 2.8, "hose")
    for k, (a, h, size, kind) in enumerate(((0.75, 0.72, 34.0, "a"), (2.35, 0.62, 38.0, "b"), (3.4, 0.30, 26.0, "a"), (5.5, 0.55, 30.0, "b"), (1.9, 0.92, 24.0, "w"))):
        o = W.unit((A * math.cos(a) + B * math.sin(a)) * math.sqrt(1.0 - h * h) + UP * h)
        b = c + o * (R + 1.0)
        if kind == "a":
            anemone(f, b, o, size, k)
        elif kind == "b":
            branch(f, b, W.unit(o + UP * 0.4), size, k)
        else:
            tufts(f, b, W.unit(o + UP), 7, 46.0, k)
    return f.finish(13.0, heart=ROOM)


def amphora():
    """A tall jar standing where it sank, leaning, its pointed foot in the sand: round shoulder, a narrow neck between two looped handles, a hole broken in its flank and the reef growing in at the hole and out of the mouth."""
    f = Figure()
    ax = W.unit(UP * 0.95 + A * 0.32)
    o0 = A * 2.0 + UP * 4.0
    shape = [(-118.0, 7.0), (-106.0, 10.0), (-92.0, 19.0), (-72.0, 32.0), (-48.0, 43.0), (-20.0, 50.0), (6.0, 52.0), (28.0, 47.0), (42.0, 36.0), (50.0, 25.0), (60.0, 19.0), (84.0, 17.0), (104.0, 18.0)]
    P, r = bent([o0 + ax * h for h, _ in shape], [q for _, q in shape], 7.6)
    u = W.unit(np.cross(ax, B))
    v = np.cross(u, ax)
    n = 26
    hole = W.unit(np.cross(u, ax) * -1.0 + u * 0.12)
    hole = hole if float(hole @ B) > 0 else -hole
    m = len(P) - 1
    for k in range(m):
        rr = (r[k] + r[k + 1]) / 2
        c = max(7, min(n, round(TAU * rr / 8.6)))
        for i in range(c):
            a = (i + 0.5 * (k % 2)) * TAU / c
            o = u * math.cos(a) + v * math.sin(a)
            mid = (P[k] + P[k + 1]) / 2 + o * rr
            g = float((mid - o0) @ ax)
            jag = 23.0 + 5.0 * math.sin(5.0 * a) + 4.0 * math.sin(k * 2.0)
            if float(np.linalg.norm(mid - (o0 - ax * 14.0 + hole * 48.0))) < jag:
                continue
            bar(f, P[k] + o * r[k], P[k + 1] + o * r[k + 1], o, TAU * rr / c * 0.93, 3.4, "clay", root=(k == m // 2 and i == 0))
    for h, q, w in ((106.0, 21.0, 9.0), (56.0, 23.0, 4.0)):
        ring(f, o0 + ax * h, u, v, q, 16, w, 5.0, "lip")
    for e in (-1.0, 1.0):          # the handles
        s = u * e
        H = [o0 + ax * 96.0 + s * 19.0, o0 + ax * 98.0 + s * 36.0, o0 + ax * 82.0 + s * 47.0, o0 + ax * 56.0 + s * 48.0, o0 + ax * 34.0 + s * 44.0]
        Q, w = bent(H, [6.0] * 5, 8.0)
        lathe(f, Q, w, 6, 2.6, "handle")
    mouth = o0 + ax * 100.0
    for k in range(7):          # out of the mouth
        g = u * math.cos(k * 2.4) + v * math.sin(k * 2.4)
        b = mouth + g * 8.0
        t = 48.0 + 12.0 * math.sin(k * 1.7)
        string(f, [b - ax * 8.0, b + ax * t * 0.4 + g * 6.0, b + ax * t * 0.75 + g * 18.0, b + ax * t * 0.72 + g * 38.0], [5.0, 6.4, 5.4, 2.6], 0.32, "weed", step=8.4)
    rim = o0 - ax * 14.0 + hole * 46.0
    for k, (x, y) in enumerate(((-25.0, 10.0), (-20.0, -16.0), (14.0, 25.0))):
        b = rim + ax * x + W.unit(np.cross(ax, hole)) * y
        d = W.unit(b - (o0 - ax * 14.0) - ax * float((b - o0 + ax * 14.0) @ ax) * 0.4)
        b = o0 + ax * float((b - o0) @ ax) + W.unit((b - o0) - ax * float((b - o0) @ ax)) * 48.0
        (branch if k != 2 else anemone)(f, b, W.unit(d + UP * 0.4), (36.0, 32.0, 24.0)[k], k)
    for k, h in enumerate((38.0, -66.0)):
        i = min(range(len(P)), key=lambda q: abs(float((P[q] - o0) @ ax) - h))
        g = W.unit(u * (1.0 if k else -1.0) + hole * 0.4)
        anemone(f, P[i] + g * (r[i] + 1.0), W.unit(g + UP * 0.5), (22.0, 26.0)[k], k)
    foot = o0 - ax * 98.0
    for i in range(-6, 7):          # the sand it stands in, heaped round the foot
        for j in range(-5, 6):
            d = math.hypot(i * 9.0, j * 9.0)
            if 12.0 < d < 52.0 + 5.0 * math.sin(i * 1.3 + j):
                o = (A * i + B * j) * 9.0
                f.plate(foot + o + UP * (9.0 * math.exp(-(d / 26.0) ** 2) - 4.0), W.unit(UP + o * 0.008), A, (8.6, 3.6, 8.6), "sand")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "AnchorReef": (anchor, "an old anchor with a ring, two crossed bars and broad flukes, three links of chain, coral on its arms and anemones where the bars cross",
        "It still holds, though nothing is asking it to. Each element is its own plant."),
    "HelmetReef": (helmet, "a diver's round copper helmet on its breastplate, a barred window with the glass gone, a valve and hose, its back rusted open, and anemones, coral and weed growing on it",
        "Something is looking out of the window. It only wants to know who you are. Each element is its own plant."),
    "AmphoraReef": (amphora, "a tall pointed jar leaning where it sank, two looped handles at its neck, a hole broken in its flank, and the reef growing in at the hole and out of the mouth",
        "It was sent full of oil and arrived full of everything else. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
