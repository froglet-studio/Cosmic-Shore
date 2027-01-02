#!/usr/bin/env python3
"""A tendril."""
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


def one_way_then_the_other():
    """How a climbing plant pulls itself up: at the left the plant's own stem with two broad leaves; from it a tendril stretches across to a bare twig at the right, hooks round it, and is wound up like a spring, half of the coils turning one way and half the other, with one straight piece in the middle where the turn changes."""
    f = Figure()
    chain(f, ((-74.0, -108.0), (-70.0, -60.0), (-76.0, -10.0), (-70.0, 40.0), (-74.0, 96.0)), 9.0, 6.0, "stem", 9.0, step=10.0)
    chain(f, ((84.0, -108.0), (80.0, -40.0), (84.0, 30.0), (80.0, 104.0)), 9.0, 7.0, "twig", 9.0, step=11.0)
    chain(f, ((83.0, 40.0), (100.0, 58.0)), 5.0, 3.4, "twig", 5.0, step=8.0)
    def leaf(p, a, L, w):
        d = at(math.sin(a), math.cos(a))
        e = W.unit(np.cross(d, NEAR))
        for m in range(7):
            u = (m - 3) / 3.6
            h = L * (1.0 - abs(u) ** 1.8)
            f.plate(p + d * (L * 0.55 - 0.16 * L * abs(u)) + e * w * 0.5 * u, NEAR, d, (w / 7 * 0.96, 3.4, h), "leaf")
    chain(f, ((-74.0, 48.0), (-56.0, 58.0)), 3.6, 3.0, "stalk", 3.6, step=7.0)
    leaf(at(-54.0, 58.0), 0.9, 42.0, 40.0)
    chain(f, ((-74.0, -56.0), (-58.0, -58.0)), 3.6, 3.0, "stalk", 3.6, step=7.0)
    leaf(at(-56.0, -58.0), 1.75, 42.0, 40.0)
    pts = [at(-73.0, 4.0), at(-64.0, 5.0)]                               # out from the stem
    for part in (0, 1):
        s = 1.0 if part == 0 else -1.0
        x0 = -58.0 if part == 0 else 14.0
        n = 45
        for m in range(n + 1):
            a = s * TAU * 3.0 * m / n
            r = 14.0 * min(1.0, 6.0 * m / n, 6.0 * (n - m) / n + 0.05)
            pts.append(at(x0 + 46.0 * m / n, 0.0) + UP * r * math.cos(a) + NEAR * r * math.sin(a))
    pts += [at(68.0, 0.0), at(74.0, 0.0, 6.0)]
    for m in range(16):                                                  # and round the twig, twice
        a = 0.5 * math.pi + TAU * 1.6 * m / 15
        pts.append(at(82.0 - 9.5 * math.cos(a), 0.0 + 1.1 * m, 9.5 * math.sin(a)))
    path = [pts[0]]
    for q in pts[1:]:
        if float(np.linalg.norm(q - path[-1])) >= 5.6:
            path.append(q)
    for p, q in zip(path, path[1:]):
        L = float(np.linalg.norm(q - p))
        d = (q - p) / L
        v = NEAR - d * float(NEAR @ d)
        f.plate((p + q) / 2, W.unit(v if float(np.linalg.norm(v)) > 0.2 else UP), d, (4.4, 4.0, L * 0.94), "tendril")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PullsItselfUp": (one_way_then_the_other, "A climbing stem holding a twig by a tendril wound into two springs that turn opposite ways.", "One end cannot turn, and nor can the other, so the middle changes its mind. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
