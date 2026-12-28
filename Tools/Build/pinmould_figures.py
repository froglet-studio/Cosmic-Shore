#!/usr/bin/env python3
"""Pin mould with its runners, its roots and its round spore cases on stalks."""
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


def fur_on_yesterday(seed=0):
    """Bread mould as the schoolbook draws it: runners arching along the top of the food from tuft to tuft; at each foot
    a bunch of branching roots going down into it; from each foot two or three tall stalks, every one with a round
    black ball of spores on its end; one ball has burst and its spores drift off."""
    f = Figure()
    feet = (-66.0, 0.0, 62.0)
    y0 = -28.0
    for a, b in zip(feet, feet[1:]):                                      # the runners
        chain(f, ((a, y0, 0), (a + 0.25 * (b - a), y0 + 14, 0), (a + 0.75 * (b - a), y0 + 14, 0), (b, y0, 0)), 5.4, 5.4, "runner", 5.4, step=5.6)
    chain(f, ((62, y0, 0), (76, y0 + 12, 0), (92, y0 + 14, 0)), 5.4, 3.0, "runner", 5.4, step=5.6)
    for n, x in enumerate(feet):
        for d, l in ((-0.8, 34.0), (-0.3, 44.0), (0.25, 46.0), (0.8, 34.0)):   # the roots
            p = at(x, y0 - 4.0)
            e = p + l * W.unit(at(d, -1.0))
            m = p + 0.5 * l * W.unit(at(0.7 * d, -1.0))
            bar(f, p, m, 4.4, 3.6, "root", 5.0)
            bar(f, m, e, 3.2, 2.0, "root", 5.0)
            for h in (-0.7, 0.7):
                q = m + 0.5 * (e - m)
                bar(f, q, q + 12.0 * W.unit(at(d + h, -0.9)), 2.2, 1.6, "root", 5.0)
        stalks = (((-9.0, 78.0), (13.0, 58.0)), ((-22.0, 60.0), (0.5, 102.0), (22.0, 66.0)), ((-12.0, 56.0), (12.0, 84.0)))[n]
        for i, (dx, h) in enumerate(stalks):
            tx, ty = x + dx, y0 + h
            if n == 1 and i == 1:                                         # keep clear of the crystal
                chain(f, ((x, y0, -12), (tx, y0 + 0.5 * h, -16), (tx, ty, -8)), 4.4, 4.0, "stalk", 4.4, step=5.4)
            else:
                chain(f, ((x + 0.3 * dx, y0, 0), (tx, y0 + 0.4 * h, 0), (tx, ty, 0)), 4.4, 4.0, "stalk", 4.4, step=5.4)
            z = -8.0 if n == 1 and i == 1 else 0.0
            burst = n == 2 and i == 1
            r = 12.0
            for j in range(6):
                b = math.pi * ((j + 0.5) / 6 - 0.5)
                if burst and j > 2:
                    continue
                k = max(4, round(TAU * r * math.cos(b) / 6.4))
                for c in range(k):
                    a = TAU * (c + 0.5 * (j % 2)) / k
                    o = at(math.cos(a) * math.cos(b), math.sin(b), math.sin(a) * math.cos(b))
                    f.plate(at(tx, ty + r, z) + o * r, o, at(-math.sin(a), 0.0, math.cos(a)), (5.6, 2.6, TAU * r * math.cos(b) / k * 0.86), "spore case")
            if burst:
                rng = np.random.default_rng(6)
                for m in range(26):
                    a, q = float(rng.uniform(0.3, 2.6)), 6.0 + 28.0 * float(rng.uniform(0, 1)) ** 0.7
                    f.plate(at(tx + q * math.cos(a), ty + 10.0 + q * math.sin(a), 6.0 * float(rng.normal())), NEAR, at(math.cos(2.0 * m), math.sin(2.0 * m)), (3.0, 3.0, 3.0), "spore")
    for i in range(25):                                                   # the top of the food, a thin skin the roots go through
        f.plate(at(-92.0 + 7.8 * i, y0 - 6.0, -16.0), UP, RIGHT, (22.0, 4.0, 7.2), "food")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FurOnYesterday": (fur_on_yesterday, "Pin mould with its runners, its roots and its round spore cases on stalks.", "Nobody saw it arrive. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
