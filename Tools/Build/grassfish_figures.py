#!/usr/bin/env python3
"""A bed of seagrass with one pipefish standing in it like a blade and another swimming off."""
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


def two_are_fish(seed=0):
    """Pipefish hiding in seagrass: a bed of long narrow blades all leaning with the current, and among them one
    pipefish standing on its tail and leaning the same way, as long and as narrow as the blades, ringed from end to
    end, with a tube of a snout, an eye and a small fin half way up the back; another swims off across the blades."""
    f = Figure()
    def line(x0, top, lean, sway):
        return tuple((x0 + lean * u * u + sway * math.sin(math.pi * 1.6 * u), -88.0 + (top + 88.0) * u, 0.0) for u in [i / 9.0 for i in range(10)])
    blades = ((-84, -14, 12, 4), (-68, 4, 14, 5), (-46, -10, 12, 5), (-28, 0, 14, 4), (18, 54, 14, 5), (26, 104, 24, 5), (54, 84, 20, 4), (68, 48, 14, 5), (80, 76, 16, 4))
    for i, (x, t, l, s) in enumerate(blades):
        P = line(x, t, l, s)
        chain(f, tuple((a, b, 7.0 * math.sin(2.3 * i)) for a, b, _ in P), 8.0, 5.0, "blade", 2.6, step=10.0)
    def pipe(x, top, lean, sway, g):
        P = line(x, top, lean, sway)
        z = 10.0
        for u, v in zip(P, P[1:]):
            pass
        n = 34
        for i in range(n):
            q = (i + 0.5) / n
            k = q * 9
            j = min(8, int(k))
            t = k - j
            p = at(P[j][0] * (1 - t) + P[j + 1][0] * t, P[j][1] * (1 - t) + P[j + 1][1] * t, z)
            d = W.unit(at(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]))
            e = W.unit(np.cross(d, NEAR)) * g
            w = 5.0 + 6.5 * math.sin(math.pi * min(1.0, 0.12 + 0.8 * q)) ** 1.2
            f.plate(p, NEAR, d, (w + (2.4 if i % 2 else 0.0), 8.0, 3.7), "pipefish")
            if 15 <= i <= 21:
                f.plate(p + e * (0.5 * w + 5.0), NEAR, W.unit(e + 0.3 * d), (3.2, 2.0, 7.4), "back fin")
        p = at(P[-1][0], P[-1][1], z)
        for i, w in enumerate((10.0, 11.5, 11.0)):
            if i != 1:
                f.plate(p + d * 3.4 * i, NEAR, d, (w, 8.0, 3.2), "head")
        for s in (-1.0, 1.0):
            f.plate(p + d * 3.4 + e * 4.6 * s, NEAR, d, (2.4, 8.0, 3.2), "head")
        f.plate(p + d * 3.4, NEAR, d, (2.8, 3.0, 2.4), "eye")
        for i in range(6):
            f.plate(p + d * (11.0 + 3.4 * i) - e * (0.7 * i), NEAR, W.unit(d - 0.2 * e), (4.2 if i < 5 else 6.0, 5.0, 3.2), "snout")
        b = at(P[0][0], P[0][1], z)
        for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
            f.plate(b - UP * 4.0 + RIGHT * 2.4 * s, NEAR, W.unit(at(0.7 * s, -1.0)), (2.6, 2.4, 9.0), "tail fan")
    pipe(40, 34, 18, 4, 1.0)
    # the other one has let go, and is swimming off to the left
    n = 36
    for i in range(n):
        q = (i + 0.5) / n
        x, y = -90.0 + 88.0 * q, 48.0 + 7.0 * math.sin(4.6 * q)
        d = W.unit(at(88.0, 32.0 * math.cos(4.6 * q)))
        w = (5.0 if q < 0.17 else 9.0 if q < 0.195 else 15.0 if q < 0.30 else 17.0 - 13.0 * (q - 0.30) ** 0.8)
        if 0.19 < q < 0.26:
            for s in (-1.0, 1.0):
                f.plate(at(x, y + 6.0 * s, 16.0), NEAR, d, (3.4, 8.0, 2.8), "head")
            f.plate(at(x, y, 16.0), NEAR, d, (3.2, 3.0, 2.4), "eye")
        else:
            f.plate(at(x, y, 16.0), NEAR, d, (w + (2.4 if i % 2 and q > 0.3 else 0.0), 8.0, 2.6), "pipefish")
        if 0.50 < q < 0.72:
            f.plate(at(x + 2.0, y + 0.5 * w + 6.0, 16.0), NEAR, W.unit(at(0.4, 1.0)), (2.6, 2.0, 9.0), "back fin")
    for s in (-1.0, -0.5, 0.0, 0.5, 1.0):
        f.plate(at(4.0, 39.0 + 3.6 * s, 16.0), NEAR, W.unit(at(1.0, 0.9 * s - 0.2)), (3.0, 2.4, 14.0), "tail fan")
    for m in range(26):
        f.plate(at(-90.0 + 7.4 * m, -98.0 + 1.6 * math.sin(1.7 * m)), UP, RIGHT, (44.0, 5.0, 6.8), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoAreFish": (two_are_fish, "A bed of seagrass with one pipefish standing in it like a blade and another swimming off.", "Count the grass again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
