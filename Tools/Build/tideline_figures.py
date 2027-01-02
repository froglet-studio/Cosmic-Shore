#!/usr/bin/env python3
"""Four things from the beach: a scallop shell, a starfish, a crab's claw and a sand dollar."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def left_by_the_tide(seed=0):
    """Four things left on the beach by the tide, two above two: a scallop's shell, ribbed like a fan; a starfish; a
    crab's claw, open; and a sand dollar with its five-petalled star."""
    f = Figure()
    # scallop
    ox, oy = -56.0, 26.0
    n = 9
    tips = []
    for i in range(n):
        a = 0.36 + (math.pi - 0.72) * i / (n - 1)
        u = at(math.cos(a), math.sin(a))
        L = 58 + 5 * math.sin(math.pi * i / (n - 1))
        for t, w in ((0.2, 3.0), (0.36, 4.4), (0.52, 6.0), (0.68, 7.6), (0.84, 9.2), (0.98, 10.4)):
            f.plate(at(ox, oy) + u * L * t + NEAR * (9 * math.sin(math.pi * t)), NEAR, u, (w, 5.0, L * 0.15), "rib of the scallop")
        tips.append((ox + (L + 7) * math.cos(a), oy + (L + 7) * math.sin(a)))
    for a, b in zip(tips, tips[1:]):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        k = 0.86
        f.plate(at(ox + (m[0] - ox) * k, oy + (m[1] - oy) * k), NEAR, at(m[0] - ox, m[1] - oy), (8.0, 4.0, 9.0), "wavy edge")
    for s in (-1.0, 1.0):
        shape(f, ((1, -5), (1, 5), (11, 9), (20, 8), (17, -5)), ox, oy, 1.0, "ear of the shell", 1.0, 2.8, flip=s)
    # starfish
    ox, oy = 58.0, 50.0
    pts = []
    for i in range(10):
        a = math.pi / 2 + 0.2 + TAU * i / 10
        r = 45 if i % 2 == 0 else 17
        pts.append((r * math.cos(a), r * math.sin(a)))
    shape(f, pts, ox, oy, 1.0, "starfish", 9.0, 3.5)
    for i in range(5):
        a = math.pi / 2 + 0.2 + TAU * i / 5
        for r in (9, 18, 27, 36):
            f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a), 11 - 0.12 * r), NEAR, UP, (3.4, 4.0, 3.4), "knob")
    # claw
    ox, oy = -58.0, -70.0
    shape(f, ((-38, -22), (-42, -6), (-32, 10), (-14, 20), (8, 22), (28, 16), (44, 2), (28, 6), (12, 7), (2, 2), (6, -6), (-6, -20), (-22, -27)), ox, oy, 1.0, "crab's claw", 8.0, 3.7)
    shape(f, ((2, -10), (14, -4), (28, -4), (42, -6), (32, -17), (16, -23), (0, -22)), ox, oy, 1.0, "the finger that moves", 6.0, 3.3)
    for x, y in ((14, 3), (22, 2.6), (30, 1), (17, -0.6), (26, -0.8)):
        f.plate(at(ox + x, oy + y, 3), NEAR, UP, (3.0, 4.0, 3.0), "tooth")
    shape(f, ((-9, -9), (-11, 4), (0, 10), (9, 4), (8, -8)), ox - 48, oy - 24, 1.0, "wrist", 6.0, 3.0)
    # sand dollar
    ox, oy = 58.0, -70.0
    n = 22
    rim(f, [(ox + 39 * math.cos(TAU * i / n), oy + 37 * math.sin(TAU * i / n)) for i in range(n)], "sand dollar", 6.0, 6.0, step=6.0)
    for i in range(5):
        a = math.pi / 2 + TAU * i / 5
        u, v = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        c = at(ox, oy)
        for s in (-1.0, 1.0):
            for r, w in ((7, 2.2), (12, 4.6), (17, 5.8), (22, 5.0), (26, 2.0)):
                f.plate(c + u * r + v * s * w, NEAR, v, (2.6, 4.0, 4.2), "petal of the star")
        b = a + math.pi / 5
        w = at(-math.sin(b), math.cos(b))
        for r, half in ((14, 0.0), (19, 2.4), (24, 5.0), (29, 9.6)):
            for q in ((0.0,) if half == 0 else (-half, half)) + ((0.0,) if r > 28 else ()):
                f.plate(c + at(math.cos(b), math.sin(b)) * r + w * q, NEAR, w, (4.2, 4.0, 4.8 if r < 28 else 7.4), "shell between")
    f.plate(at(ox, oy), NEAR, UP, (5.0, 4.0, 5.0), "middle")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeftByTheTide": (left_by_the_tide, "Four things from the beach: a scallop shell, a starfish, a crab's claw and a sand dollar.", "The tide will want to know. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
