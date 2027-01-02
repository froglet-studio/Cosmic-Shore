#!/usr/bin/env python3
"""How a hunter and the hunted see, from above: an owl with both eyes ahead, a rabbit with one on each side."""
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



def one_looks_one_looks_out(seed=0):
    """What a hunter sees and what the hunted sees, two heads from above, noses up: on the left an owl flying, both eyes in
    front, its two fans of sight narrow and crossing ahead; on the right a rabbit with long ears laid back, an eye on each
    side of its head and two wide fans that reach nearly all the way round."""
    f = Figure()

    def fan(x, y, a0, a1, R, part):
        for a in (a0, a1):
            chain(f, ((x + 9 * math.cos(a), y + 9 * math.sin(a), 0), (x + R * math.cos(a), y + R * math.sin(a), 0)), 3.2, 3.2, part, 3.0, step=6.4)
        for r in (R * 0.45, R * 0.72, R):
            n = max(2, round(abs(a1 - a0) * r / 7.0))
            for i in range(n):
                a = a0 + (a1 - a0) * (i + 0.5) / n
                f.plate(at(x + r * math.cos(a), y + r * math.sin(a)), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (2.8, 2.8, 4.6 if r < R else 6.4), part)
    # owl from above, flying
    ox, oy = -44.0, -48.0
    shape(f, ((-13, 0), (-17, 10), (-12, 21), (12, 21), (17, 10), (13, 0), (13, -26), (6, -34), (-6, -34), (-13, -26)), ox, oy, 1.0, "round head and body", 6.0, 3.6)
    shape(f, ((-4, 0), (0, 12), (4, 0)), ox, oy + 22, 1.0, "hooked beak", 4.0, 2.3)
    for s in (-1.0, 1.0):
        orb(f, ox + s * 9, oy + 21, 5, 6.2, "great round eye")
        shape(f, ((14, 2), (24, 9), (38, 8), (46, -2), (49, -9), (43, -10), (45, -17), (38, -17), (38, -24), (31, -22), (26, -27), (14, -20)), ox, oy, 1.0, "broad soft wing", 2.0, 3.8, flip=s)
        fan(ox + s * 9, oy + 27, math.pi / 2 + s * 0.46, math.pi / 2 - s * 0.4, 100.0, "what one eye sees")
    for k in (-2, -1, 0, 1, 2):
        chain(f, ((ox + 2.6 * k, oy - 37, 0), (ox + 5.2 * k, oy - 56 + abs(k), 0)), 4.6, 5.4, "fanned tail", 3.4, step=5.4)
    # rabbit from above
    ox, oy = 62.0, 8.0
    shape(f, ((-6, 34), (0, 38), (6, 34), (13, 18), (17, 2), (14, -14), (8, -22), (-8, -22), (-14, -14), (-17, 2), (-13, 18)), ox, oy, 1.0, "narrow head", 7.0, 3.4)
    for s in (-1.0, 1.0):
        orb(f, ox + s * 17, oy + 8, 0, 5.4, "eye on the side")
        shape(f, ((3, -18), (11, -22), (16, -44), (11, -62), (5, -50), (2, -32)), ox, oy, 1.0, "long ear laid back", 3.0, 3.2, flip=s)
        c = 0.0 if s > 0 else math.pi
        fan(ox + s * 20, oy + 8, c + s * 1.75, c - s * 1.3, 46.0, "what one eye sees")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLooksOneLooksOut": (one_looks_one_looks_out, "How a hunter and the hunted see, from above: an owl with both eyes ahead, a rabbit with one on each side.", "Only one of them sleeps well. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
