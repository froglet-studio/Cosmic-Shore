#!/usr/bin/env python3
"""A flea folded up among the hairs, and the same flea in the air."""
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


def jumps_on_springs(seed=0):
    """How a flea jumps: below, a flea side on among a dog's hairs, thin as a leaf from in front but tall from the side,
    armour in overlapping plates, a comb of bristles under its cheek, its great back legs folded up; from it a dotted bow
    goes up and over to the same flea upside down in the air, legs thrown out straight."""
    f = Figure()
    side = ((-34, -7), (-36, 0), (-32, 8), (-22, 14), (-8, 21), (10, 24), (26, 19), (36, 8), (37, -4), (30, -14), (14, -19), (-6, -17), (-22, -13))
    def flea(cx, cy, k, turn, out):
        c, s = math.cos(turn), math.sin(turn)
        def p(x, y, z=0.0):
            return (cx + k * (c * x - s * y), cy + k * (s * x + c * y), k * z)
        shape(f, [(c * x - s * y, s * x + c * y) for x, y in side], cx, cy, k, "flea", 7.0, 4.2, holes=((c * -27 - s * 2, s * -27 + c * 2, 5.4),))
        for i, x in enumerate((-15.0, -5.0, 5.0, 15.0, 25.0)):            # the edge of each plate, standing off
            top = 19.0 + 5.0 * math.sin(math.pi * (x + 15) / 50.0) - (4.0 if x > 20 else 0.0)
            for g in (1.0, -1.0):
                chain(f, (p(x - 2, top - 4, 12.0 * g), p(x + 4, 2, 13.5 * g), p(x + 1, -13, 12.0 * g)), 2.6 * k, 2.6 * k, "plate edge", 3.0, step=5.0)
            a = at(*p(x + 6, top + 4))
            f.plate(a, NEAR, W.unit(at(c * 0.8 - s * 0.6, s * 0.8 + c * 0.6)), (1.8, 2.0, 9.0 * k), "bristle")
        for i in range(5):                                                # the comb
            a = at(*p(-28.0 + 3.2 * i, -14.0 - 0.6 * i))
            f.plate(a, NEAR, W.unit(at(s + 0.5 * c, -c + 0.5 * s)), (1.9, 4.0, 7.0 * k), "comb")
        for z in (4.0, -4.0):                                             # the beak
            chain(f, (p(-34, -6, z * 0.4), p(-37, -20, z * 0.4)), 2.6 * k, 1.8 * k, "beak", 3.0, step=4.4)
        legs = (((-20, -12), (-30, -20), (-26, -34), (-34, -40)), ((-6, -15), (-12, -26), (-4, -36), (-12, -42)), ((16, -14), (34, 6), (42, -26), (52, -42)))
        if out:
            legs = (((-20, -12), (-32, -26), (-46, -34), (-56, -36)), ((-6, -15), (-14, -34), (-24, -50), (-30, -58)), ((16, -14), (32, -30), (54, -46), (74, -52)))
        for i, L in enumerate(legs):
            for z in (9.0, -9.0):
                w = 12.0 if i == 2 else 6.4
                q = [p(x + (2.0 if z < 0 else 0.0), y, z * (1.0 + 0.2 * m)) for m, (x, y) in enumerate(L)]
                for (a, b), ww in zip(zip(q, q[1:]), (w, 0.62 * w, 0.42 * w)):
                    chain(f, (a, b), ww * k, 0.8 * ww * k, "leg", 0.8 * ww * k, step=5.4)
    flea(26.0, -42.0, 1.0, 0.12, False)
    flea(-46.0, 58.0, 0.8, math.pi + 0.5, True)
    # the way it went
    for i in range(12):
        q = i / 11.0
        a = math.radians(-6.0 + 118.0 * q)
        f.plate(at(8.0 + 42.0 * math.cos(a) + 6.0 * (1 - q), 22.0 + 48.0 * math.sin(a), 0.0), NEAR, W.unit(at(-math.sin(a), math.cos(a))), (3.4, 3.4, 5.4), "path")
    # the hairs, and the skin they stand in
    for m in range(27):
        f.plate(at(-90.0 + 7.0 * m, -92.0 + 1.2 * math.sin(m), 0.0), UP, RIGHT, (34.0, 6.0, 6.6), "skin")
    for i, (x, l, z) in enumerate(((-82, 62, 6), (-68, 74, -8), (-54, 58, 8), (-40, 70, -6), (-24, 60, 10), (82, 66, -8), (92, 74, 6), (0, 36, 16), (52, 34, 17))):
        chain(f, ((x, -90, z), (x + 3, -90 + 0.5 * l, z), (x + 12, -90 + l, z)), 4.2, 2.0, "hair", 3.6, step=6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "JumpsOnSprings": (jumps_on_springs, "A flea folded up among the hairs, and the same flea in the air.", "It has a scrap of rubber in each hip. It squeezes them, lets go, and turns up a hundred fleas away. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
