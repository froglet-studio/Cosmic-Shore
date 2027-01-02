#!/usr/bin/env python3
"""Four plants that live on a bough: a staghorn fern, a bromeliad, an orchid and Spanish moss."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")

def no_garden_required():
    """A great bough of a rainforest tree and four plants that live on it without touching the ground: a staghorn fern, its leaves forked like antlers; a bromeliad, a cup of stiff straps with a flower spike;
    an orchid, bare roots round the bough and an arching spray of flowers; and Spanish moss hanging in long beards."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 26 - RIGHT * 6, *a, **k)
    B = [(-100, -14), (-66, -6), (-30, 2), (10, 4), (50, 10), (98, 22)]
    P = np.array(B, float)
    Y = lambda x: float(np.interp(x, P[:, 0], P[:, 1]))
    for i in range(27):
        x = -98 + 7.4 * i
        r = 10.5 - 0.09 * (i)
        for k in range(8):
            q = TAU * (k + 0.5 * (i % 2)) / 8
            f.plate(at(x, Y(x)) + UP * r * math.cos(q) + NEAR * r * math.sin(q), W.unit(UP * math.cos(q) + NEAR * math.sin(q)), W.unit(RIGHT + UP * 0.12), (7.4, 4.0, 6.6), "bark of the bough")
    # staghorn fern
    x0, y0 = -61.0, Y(-61) + 10
    for r, n in ((5, 6), (11, 9)):
        for i in range(n):
            q = math.radians(-10 + 200 * (i + 0.5) / n)
            f.plate(at(x0 + r * math.cos(q), y0 + 2 + r * math.sin(q), 8.0), NEAR, W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), (5.6, 3.0, 5.6), "round shield leaf")
    def horn(x, y, a, L, w, d):
        q = math.radians(a)
        x1, y1 = x + L * math.cos(q), y + L * math.sin(q)
        chain(f, ((x, y, 5), (x1, y1, 5)), w, w * 0.9, "antler leaf", 2.8, step=5.2)
        if d:
            horn(x1, y1, a + 24, L * 0.72, w * 0.76, d - 1)
            horn(x1, y1, a - 24, L * 0.72, w * 0.76, d - 1)
    for a, L in ((150, 18), (108, 22), (66, 22)):
        horn(x0 + 5 * math.cos(math.radians(a)), y0 + 12, a, L, 7.0, 2)
    # bromeliad
    x0, y0 = -2.0, Y(-2) + 9
    for a, L, z in ((14, 40, 5), (34, 44, -5), (54, 44, 6), (74, 42, -4), (106, 42, 4), (126, 44, -6), (146, 44, 5), (166, 40, -5)):
        q = math.radians(a)
        chain(f, ((x0 + 3 * math.cos(q), y0 + 2, z), (x0 + 0.5 * L * math.cos(q), y0 + 4 + 0.62 * L * math.sin(q), z), (x0 + 0.85 * L * math.cos(q), y0 + 4 + 0.82 * L * math.sin(q), z), (x0 + 1.1 * L * math.cos(q), y0 + 2 + 0.72 * L * math.sin(q), z)), 7.0, 2.4, "stiff strap", 2.8, step=5.4)
    chain(f, ((x0, y0 + 4, 0), (x0, y0 + 30, 0)), 3.6, 3.4, "flower spike", 3.6, step=5.4)
    for j in range(5):
        for s in (-1, 1):
            f.plate(at(x0 + s * (5.4 - 0.6 * j), y0 + 33 + 5.6 * j, 0), NEAR, W.unit(RIGHT * s + UP * 0.9), (5.4, 4.0, 8.4), "red bract")
    f.plate(at(x0, y0 + 64), NEAR, UP, (4.0, 4.0, 7.0), "red bract")
    # orchid
    x0, y0 = 68.0, Y(68) + 9
    for a, L in ((160, 26), (138, 22), (44, 24), (18, 27)):
        q = math.radians(a)
        chain(f, ((x0 + 3 * math.cos(q), y0 + 2, 4), (x0 + 0.6 * L * math.cos(q), y0 + 3 + 0.8 * L * math.sin(q), 4), (x0 + L * math.cos(q), y0 + 2 + 0.7 * L * math.sin(q), 4)), 9.0, 5.0, "thick leaf", 3.4, step=5.0)
    for x in (-13, -4, 6, 15):
        chain(f, ((x0 + 0.4 * x, y0 + 1, 11), (x0 + x, y0 - 14, 14), (x0 + 1.4 * x, y0 - 34, 10)), 2.6, 2.0, "bare root", 2.6, step=5.2)
    S = [(x0, y0 + 4), (x0 - 6, y0 + 28), (x0 - 2, y0 + 48), (x0 + 14, y0 + 58), (x0 + 32, y0 + 54)]
    chain(f, [(x, y, 0) for x, y in S], 2.8, 2.2, "arching stalk", 2.8, step=5.4)
    for cx, cy in ((x0 - 14, y0 + 44), (x0 + 1, y0 + 65), (x0 + 19, y0 + 70), (x0 + 38, y0 + 62)):
        for a, l, w in ((90, 10, 5), (210, 9.4, 5), (330, 9.4, 5), (162, 9, 8), (18, 9, 8)):
            e = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            f.plate(at(cx, cy, 4) + e * (0.5 * l + 1.4), NEAR, e, (w, 2.4, l), "petal")
        f.plate(at(cx, cy - 3.0, 8), NEAR, UP, (4.0, 5.0, 6.4), "lip")
    # Spanish moss
    for i, (x, L) in enumerate(((-90, 40), (-81, 58), (-73, 46), (-63, 66), (-53, 50), (-42, 34), (26, 42), (35, 60), (44, 48), (88, 38), (95, 52))):
        z = 5 if i % 2 else -5
        Q = [(x + 2.6 * math.sin(1.4 * j + i), Y(x) - 11 - 1.4 * L * j / 7, z) for j in range(8)]
        chain(f, Q, 3.0, 1.6, "beard of moss", 2.4, step=5.0)
        for j in (1, 3, 5):
            for s in (-1, 1):
                f.plate(at(Q[j][0] + s * 3.0, Q[j][1] - 2, z), NEAR, W.unit(-UP + RIGHT * 0.7 * s), (1.3, 1.3, 6.0), "wisp")
    lit(f, clear=10.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoGardenRequired": (no_garden_required, "Four plants that live on a bough: a staghorn fern, a bromeliad, an orchid and Spanish moss.", "They pay the tree in nothing at all, and the tree says it is fine. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
