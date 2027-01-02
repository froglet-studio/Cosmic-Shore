#!/usr/bin/env python3
"""A wasp that makes jars."""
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


def one_each():
    """A potter wasp at her pot: a leaning twig with two leaves; stuck on it a round clay jar with a narrow neck and a flared rim, cut open right through to show a small egg hanging inside by a thread over two curled caterpillars; and the wasp hovering at the rim, a thin waist as long as her body, wings up, a ball of mud in her jaws."""
    f = Figure()
    J = at(-6.0, -30.0)                                                  # the jar
    for m in range(9):
        b = -1.35 + 2.62 * (m + 0.5) / 9
        r, y = 38.0 * math.cos(b), 38.0 * math.sin(b)
        n = max(5, round(2 * math.pi * r / 13.0))
        for q in range(n):
            a = TAU * (q + 0.5 * (m % 2)) / n
            if abs(math.sin(a)) > (0.62 if math.sin(a) < 0 else 0.45) and -1.05 < b < 0.85:                   # open to the front
                continue
            u = at(math.cos(b) * math.cos(a), math.sin(b), math.cos(b) * math.sin(a))
            f.plate(J + u * 38.0, u, np.cross(u, W.unit(np.cross(UP, u))), (2 * math.pi * r / n * 0.92, 5.0, 38.0 * 2.62 / 9 * 0.94), "clay")
    for y, r in ((39.0, 10.0), (45.0, 11.5), (50.0, 16.0)):               # neck and rim
        n = 9
        for q in range(n):
            a = TAU * q / n
            u = at(math.cos(a), 0.0, math.sin(a))
            f.plate(J + at(0.0, y) + u * r, u, UP, (2 * r * math.tan(math.pi / n) * 0.94, 3.6, 5.6), "rim")
    chain(f, ((-6.0, 4.0), (-6.0, -14.0)), 2.2, 2.2, "thread", 1.6, step=5.0)
    for m, w in enumerate((5.0, 8.0, 8.0, 5.0)):
        f.plate(J + at(0.0, 12.0 - 3.6 * m), NEAR, UP, (w, w, 3.4), "egg")
    for x, y, g in ((-15.0, -20.0, 1.0), (10.0, -21.0, -1.0)):            # supper, curled up
        for m in range(8):
            a = 0.3 + 4.6 * m / 7
            f.plate(J + at(x + 8.6 * math.cos(a) * g, y + 8.0 * math.sin(a), 0.0), NEAR, at(-math.sin(a) * g, math.cos(a)), (7.0, 7.0, 5.4), "grub")
    chain(f, ((-88.0, -92.0), (-40.0, -78.0), (0.0, -74.0), (44.0, -66.0), (90.0, -46.0)), 9.0, 6.0, "twig", 9.0, step=9.0)
    for x, y, b in ((-60.0, -80.0, 2.5), (58.0, -58.0, 1.1)):
        u = at(math.cos(b), math.sin(b))
        for m, w in enumerate((5.0, 13.0, 17.0, 15.0, 9.0, 3.6)):
            f.plate(at(x, y) + u * (8.0 + 7.4 * m), NEAR, u, (w, 3.0, 7.0), "leaf")
    d = W.unit(at(-0.80, -0.60))                                         # the wasp, facing down to the rim
    e = W.unit(np.cross(d, NEAR))
    if e[1] < 0:
        e = -e
    H = at(24.0, 44.0)
    for m, w in enumerate((10.0, 13.0, 12.0)):
        f.plate(H - d * 4.2 * m, NEAR, d, (w, w, 4.0), "head")
    f.plate(H - d * 3.4 + NEAR * 6.8, NEAR, d, (6.6, 2.4, 4.4), "eye")
    for m, w in enumerate((2.6, 5.6, 5.6)):                              # the mud she carries
        f.plate(H + d * (13.0 - 3.6 * m) - e * 1.0, NEAR, d, (w, w, 3.4), "mud")
    for m, w in enumerate((11.0, 15.0, 16.0, 13.0)):
        f.plate(H - d * (15.0 + 5.0 * m), NEAR, d, (w, 0.9 * w, 4.8), "wasp")
    W0 = H - d * 33.0
    for m in range(4):                                                   # the thread of a waist
        f.plate(W0 - d * (2.6 + 4.6 * m) + e * 0.6 * m, NEAR, d, (3.0 + 0.9 * m, 3.0 + 0.9 * m, 4.4), "waist")
    for m, w in enumerate((10.0, 15.0, 17.0, 16.0, 12.0, 7.0, 3.0)):
        f.plate(W0 - d * (22.4 + 4.8 * m) + e * (2.4 - 0.5 * m * m * 0.6), NEAR, d, (w, 0.9 * w, 4.5), "wasp")
    for z in (3.0, -3.0):
        chain(f, [tuple((H + d * a + e * b)[:2]) for a, b in ((0.0, 5.0), (3.0, 13.0), (12.0, 16.0))], 2.4, 2.0, "feeler", 2.2, step=4.6, z=z)
    for a0, z in ((1.05, 7.0), (0.62, -7.0)):
        for m in range(2):
            u = at(math.cos(a0 - 0.22 * m), math.sin(a0 - 0.22 * m))
            for q in range(5 - m):
                r = 8.0 + 9.0 * (q + 0.5)
                f.plate(H - d * 21.0 + e * 5.0 + u * r + NEAR * z, NEAR, u, (min(0.215 * r, 8.0), 2.4, 8.4), "wing")
    for m in range(3):
        for z in (7.0, -7.0):
            p = H - d * (16.0 + 5.0 * m) - e * 6.0
            q = p - e * 9.0 - d * 3.0 * (m - 0.6)
            chain(f, (tuple(p[:2]), tuple(q[:2]), tuple((q - e * 8.0 - d * 7.0 * (m - 0.3))[:2])), 2.6, 1.8, "leg", 2.4, step=5.0, z=z)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneRoomEach": (one_each, "A potter wasp at her clay jar on a twig, an egg and two grubs inside.", "One egg to a jar, supper already in, and she never sees who eats it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
