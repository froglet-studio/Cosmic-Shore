#!/usr/bin/env python3
"""The skeleton of a giraffe: a neck as long as its legs, made of just seven bones."""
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




def only_seven(seed=0):
    """A giraffe's skeleton from the side, facing right: a small long skull with two knobs, a very long neck of just
    seven great bones, tall spines over the shoulders, a back that slopes down to the hips, a short basket of ribs, a
    broad shoulder blade, four very long thin legs with a knee halfway, and a thin tail."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.95 * p + RIGHT * -26, n, a, tuple(0.95 * v for v in s), part)
    skull = ((56, 108), (68, 110), (80, 102), (94, 90), (92, 84), (78, 88), (64, 92), (54, 96))
    shape(f, skull, -6.0, 0.0, 1.0, "skull", 3.0, 3.4, holes=((69, 101, 3.8),))
    chain(f, ((52, 92, 0), (68, 84, 0), (82, 78, 0)), 3.4, 2.8, "jaw", 3.6, step=4.6)
    for x in (52.0, 58.0):
        bar(f, at(x, 111.0), at(x - 4.0, 121.0), 3.6, 4.0, "knob", 5.0)
    neck = [(46.0, 96.0), (41.0, 83.0), (36.0, 70.0), (31.0, 57.0), (26.0, 44.0), (21.0, 31.0), (15.0, 18.0), (8.0, 6.0)]
    for (x0, y0), (x1, y1) in zip(neck, neck[1:]):                        # seven bones, no more
        a, b = at(x0, y0, 4.0), at(x1, y1, 4.0)
        d = W.unit(b - a)
        o = W.unit(np.cross(d, NEAR))
        f.plate(a + d * 6.0, NEAR, d, (6.4, 7.0, 7.6), "neck bone")
        for q, w in ((1.0, 10.4), (11.2, 11.4)):
            f.plate(a + d * q, NEAR, o, (2.8, 8.4, w), "neck bone's end")
    spine = [(4.0 - 6.4 * i, 1.0 - 1.9 * i - 0.05 * i * i) for i in range(13)]
    for i, (x, y) in enumerate(spine):
        f.plate(at(x, y, 4.0), NEAR, W.unit(RIGHT + UP * 0.33), (6.0, 6.0, 5.4), "backbone")
        L = 24.0 * math.exp(-((i - 2.5) / 3.6) ** 2) + 5.0
        bar(f, at(x, y + 4.0, 4.0), at(x - 0.28 * L, y + 4.0 + L, 4.0), 2.6, 3.0, "spine", 5.4)
    for i in range(9):
        x, y = spine[1 + i]
        L = 40.0 - 0.8 * (i - 3) ** 2
        for z in (-1.0, 1.0):
            chain(f, ((x, y - 4, 4), (x - 2, y - 0.4 * L, 4 + 11 * z), (x + 2, y - 0.8 * L, 4 + 9 * z), (x + 5, y - L, 4 + 3 * z)), 2.4, 2.0, "rib", 2.6, step=5.4)
    shape(f, ((6, 14), (14, 10), (16, -14), (18, -28), (12, -28), (4, -8)), 0.0, -2.0, 1.0, "shoulder blade", 9.0, 3.6)
    shape(f, ((-74, -26), (-62, -26), (-56, -40), (-62, -48), (-72, -44), (-80, -36)), 0.0, 0.0, 1.0, "hip", 4.0, 3.6)
    for x, y, k, z in ((18.0, -32.0, 1.0, 12.0), (12.0, -32.0, 1.0, -8.0), (-66.0, -46.0, -1.0, 12.0), (-72.0, -46.0, -1.0, -8.0)):
        m = x + (-6.0 if k > 0 else 9.0)
        n = m + (2.0 if k > 0 else -10.0)
        chain(f, ((x, y, z), (m, y - 16, z)), 5.0, 4.6, "upper leg", 5.0, step=5.0)
        f.plate(at(m, y - 19, z), NEAR, UP, (6.8, 6.6, 5.0), "joint")
        chain(f, ((m, y - 22, z), (n, -78, z)), 4.4, 4.0, "leg", 4.6, step=5.2)
        f.plate(at(n, -81, z), NEAR, UP, (6.4, 6.4, 5.0), "joint")
        chain(f, ((n, -84, z), (n, -112, z)), 3.8, 3.6, "shin", 4.4, step=5.2)
        f.plate(at(n + 1.6, -116, z), NEAR, UP, (8.0, 7.0, 4.6), "hoof")
    chain(f, ((-78, -34, 4), (-86, -50, 4), (-86, -76, 4)), 2.8, 1.8, "tail", 3.0, step=4.8)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OnlySeven": (only_seven, "The skeleton of a giraffe: a neck as long as its legs, made of just seven bones.", "The same number as a mouse. Nobody added any; they were only asked to stretch. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
