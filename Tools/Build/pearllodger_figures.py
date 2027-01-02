#!/usr/bin/env python3
"""A pearlfish at home inside a sea cucumber, looking out of the back door."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def lodger_in_a_cucumber(seed=0):
    """A pearlfish living in a sea cucumber: a fat warty sea cucumber lying along the sand, a ring of branching feelers
    round its mouth at the left, its side cut open in a long window; in the window the body of a thin fish tapering to a
    thread, and the fish's head looking out of the hole at the cucumber's back end at the right."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.88 * p + RIGHT * 3.0 + UP * -2.0, n, a, tuple(0.88 * v for v in s), part)
    cy = -34.0
    def rad(x):
        return 27.0 * max(0.0, 1.0 - (abs(x + 12.0) / 62.0) ** 3.2) ** 0.5
    for i in range(22):
        x = -70.0 + 5.4 * i
        r = max(9.0, rad(x))
        for k in range(18):
            a = TAU * k / 18
            up, near = math.sin(a), math.cos(a)
            if near > 0.1 and abs(up) < 0.68 and -52.0 < x < 38.0:         # the window
                continue
            if near < -0.35 and abs(up) < 0.6 and -52.0 < x < 38.0:        # and the sky behind it
                continue
            o = UP * up + NEAR * near
            f.plate(at(x, cy) + o * r, o, RIGHT, (TAU * r / 18 * 0.92, 4.0, 5.0), "sea cucumber")
        if i % 2 == 0 and r > 14:                                          # soft spikes
            for a in (0.9, 1.57, 2.2):
                o = UP * math.sin(a) + NEAR * math.cos(a) * 0.9
                f.plate(at(x, cy) + o * (r + 5.0), RIGHT, W.unit(o), (4.4, 4.4, 7.0), "wart")
    for y in (18.4, -18.4):                                                # the lips of the window
        chain(f, ((-52.0, cy + y, 20.0), (-10.0, cy + y, 21.0), (38.0, cy + y, 18.0)), 4.0, 4.0, "cut edge", 4.6, step=5.4)
    for k in range(9):                                                     # feelers like little trees
        a = TAU * (k + 0.5) / 9
        o = UP * math.sin(a) + NEAR * math.cos(a)
        b = at(-73.0, cy) + o * 9.0
        e = b - RIGHT * 14.0 + o * 13.0
        f.plate(0.5 * (b + e), W.unit(np.cross(e - b, o)), W.unit(e - b), (3.4, 3.0, 18.0), "feeler")
        for m in range(5):
            q = W.unit(-RIGHT + o * (m - 2) * 0.55 + np.cross(o, RIGHT) * (0.6 if m % 2 else -0.6))
            f.plate(e + q * 5.0, W.unit(np.cross(q, NEAR + 0.01 * UP)), q, (2.4, 2.4, 8.0), "feeler tip")
    # the fish: thread-tailed, its head out in the open
    n = 34
    pts = []
    for i in range(n + 1):
        q = i / n
        x = -48.0 + 136.0 * q
        y = cy - 2.0 + 5.0 * math.sin(6.0 * q) * (1 - q) + 13.0 * max(0.0, q - 0.72) / 0.28
        pts.append(at(x, y, 3.0))
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        q = (i + 0.5) / n
        h = 2.2 + 11.5 * q ** 1.1 if q < 0.84 else 16.5 - 50.0 * (q - 0.84)
        d = W.unit(b - a)
        s = W.unit(np.cross(d, NEAR))
        m = max(1, int(round(h / 4.4)))
        for k in range(m):
            c = 0.5 * (a + b) + s * (h * ((k + 0.5) / m - 0.5))
            f.plate(c, NEAR, d, (h / m * 0.9, 5.0, float(np.linalg.norm(b - a)) * 0.92), "pearlfish")
    e = pts[-4] + UP * 2.6                                                # a big round eye, both sides, and a mouth a little open
    for z in (6.0, -6.0):
        for k in range(8):
            a = TAU * k / 8
            f.plate(e + NEAR * z + (UP * math.sin(a) + RIGHT * math.cos(a)) * 4.4, NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (2.0, 4.0, 3.2), "eye")
    for y in (2.6, -3.4):
        f.plate(pts[-1] + RIGHT * 4.0 + UP * y, NEAR, W.unit(RIGHT + UP * y * 0.09), (2.8, 5.0, 9.0), "jaw")
    for m in range(28):
        f.plate(at(-98.0 + 7.2 * m, cy - 33.0 + 1.6 * math.sin(0.7 * m), 0.0), UP, RIGHT, (44.0, 5.0, 6.8), "sand")
    del f.plate
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyMindsHim": (lodger_in_a_cucumber, "A pearlfish at home inside a sea cucumber, looking out of the back door.", "It comes home at dawn, knocks at the wrong end, and backs in tail first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
