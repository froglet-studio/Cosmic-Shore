#!/usr/bin/env python3
"""A frigatebird bullying a tropicbird into dropping its fish."""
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


def takes_it_in_the_air(seed=0):
    """A frigatebird robbing a tropicbird: above, the frigatebird from below, enormous narrow wings bent like a bow, a
    long tail split in a deep fork, a long hooked bill reaching for the other's tail; under it a smaller stout bird with
    two long thin streamers, twisting away, its bill open; and under that the fish it has let go, falling head first."""
    f = Figure()
    def bird(cx, cy, k, turn, half, part, step, eye=None):
        c, s = math.cos(turn), math.sin(turn)
        def p(x, y):
            return (c * x - s * y, s * x + c * y)
        full = [p(x, y) for x, y in half] + [p(-x, y) for x, y in reversed(half) if abs(x) > 0.01]
        shape(f, full, cx, cy, k, part, 3.0, step)
        return lambda x, y, z=0.0: (cx + k * p(x, y)[0], cy + k * p(x, y)[1], z)
    frig = ((0, 34), (5, 31), (6, 24), (14, 22), (34, 30), (56, 26), (78, 10), (100, -14), (78, -1), (56, 12), (36, 13), (18, 6), (10, -2), (8, -14), (13, -30), (20, -54), (15, -54), (6, -34), (0, -24))
    p = bird(24.0, 58.0, 0.88, 0.5, frig, "frigatebird", 4.2)
    chain(f, (p(0, 34, 1.0), p(0, 45, 1.0), p(0, 55, 1.0)), 5.0, 3.4, "long bill", 4.0, step=4.4)
    chain(f, (p(0, 56, 1.0), p(-5, 58, 2.0), p(-7, 53, 3.0)), 3.4, 2.4, "hook", 4.0, step=4.0)
    for k in range(7):                                                    # the red pouch at the throat
        a = TAU * k / 7
        q = at(*p(4.4 * math.cos(a), 27.0 + 4.4 * math.sin(a), 8.0))
        f.plate(q, W.unit(q - at(*p(0, 27, 3.0))), W.unit(at(-math.sin(a), math.cos(a))), (5.0, 3.0, 4.4), "pouch")
    trop = ((0, 27), (5, 24), (7, 16), (20, 18), (38, 12), (58, -4), (38, 1), (22, 1), (9, -4), (6, -16), (0, -24))
    t = bird(6.0, -40.0, 0.84, 0.85, trop, "tropicbird", 4.0)
    for g in (-1.0, 1.0):
        chain(f, (t(2.6 * g, -26, 0.0), t(5.0 * g, -48, 0.0), t(11.0 * g, -72, 0.0)), 2.8, 2.0, "streamer", 2.8, step=5.0)
        chain(f, (t(1.6 * g, 28, 0.0), t(5.6 * g, 38, 0.0)), 3.6, 2.2, "open bill", 3.6, step=4.2)
    # the fish, dropped
    fish = ((0, -17), (4.6, -10), (5.6, 0), (3.4, 10), (1.8, 14), (7.4, 23), (0, 19))
    h = bird(-66.0, -58.0, 1.35, -0.25, fish, "fish", 2.8)
    lit(f, clear=11.0, far=170.0)
    return f.finish(46.0, heart=8.0)


SPECIES = {
    "TakesItInTheAir": (takes_it_in_the_air, "A frigatebird bullying a tropicbird into dropping its fish.", "Its feathers are not waterproof, so it lets somebody else do the getting wet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
