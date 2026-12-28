#!/usr/bin/env python3
"""A moon snail drilling a clam, and the holed shells it left."""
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


def neat_round_hole(seed=0):
    """A moon snail and its suppers: above, the snail side on, a big round shell with one smooth spiral, its foot spread
    like a wet blanket and folded over a clam, the snout pressed to it; below on the sand, three empty clam shells, each
    with one neat round hole near the hinge."""
    f = Figure()
    def clam(cx, cy, R, hole, turn, z=0.0):
        """A ribbed fan of a shell, hinge up, with (or without) the hole."""
        c, s = math.cos(turn), math.sin(turn)
        def p(x, y, w):
            return at(cx + c * x - s * y, cy + s * x + c * y, z + w)
        hinge = 0.62 * R
        for ring in range(1, 8):
            r = 1.62 * R * ring / 7.0
            n = max(3, round(2.3 * r / 6.6))
            for i in range(n):
                a = 1.15 * (2 * (i + 0.5) / n - 1.0)
                rr = r * (1.0 - 0.17 * abs(a) ** 1.6)
                x, y = rr * math.sin(a), hinge - rr * math.cos(a)
                if hole and math.hypot(x, y - (hinge - 0.56 * R)) < 6.6:
                    continue
                d = W.unit(p(math.cos(a), math.sin(a), 0) - p(0, 0, 0))
                bulge = 9.0 * math.sin(math.pi * min(1.0, ring / 8.0)) * math.cos(a * 0.9)
                f.plate(p(x, y, bulge), NEAR, d, (1.62 * R / 7.0 * 0.86, 3.4, 2.3 * r / n * 0.92), "clam")
        if hole:
            for k in range(10):
                a = TAU * k / 10
                f.plate(p(7.4 * math.cos(a), hinge - 0.56 * R + 7.4 * math.sin(a), 11.0), NEAR, W.unit(p(-math.sin(a), math.cos(a), 0) - p(0, 0, 0)), (2.6, 3.4, 4.4), "hole")
    # the snail
    cx, cy, R = 16.0, 66.0, 38.0
    foot = ((-70, 30), (-62, 42), (-48, 50), (-34, 50), (-22, 40), (0, 34), (30, 32), (56, 36), (74, 34), (90, 24), (84, 18), (60, 16), (20, 16), (-14, 18), (-20, 14), (-30, 12), (-34, 18), (-40, 26), (-52, 28), (-60, 22))
    shape(f, foot, 0.0, 0.0, 1.0, "foot", 13.0, 5.0)
    for lat in (0.0, 0.42):                                    # the globe, the crown of it turned to you
        for g in ((1.0,) if lat == 0 else (1.0, -1.0)):
            r = R * math.cos(lat)
            n = max(6, round(TAU * r / 8.0))
            for k in range(n):
                a = TAU * k / n
                o = (RIGHT * math.cos(a) + UP * math.sin(a)) * math.cos(lat) + NEAR * (g * math.sin(lat))
                if (o * R + at(cx, cy))[1] < 36.0:
                    continue
                f.plate(at(cx, cy) + o * R, o, W.unit(np.cross(o, NEAR)), (13.0, 3.0, TAU * r / n * 0.93), "shell")
    P = []
    for k in range(200):                                                  # the spiral, a ridge standing off the globe
        a = 0.075 * k
        r = 2.6 * math.exp(0.183 * a)
        if r > R - 3.0:
            break
        x, y = -8.0 * (1 - r / R) + r * math.cos(a + 2.2), 6.0 * (1 - r / R) + r * math.sin(a + 2.2)
        P.append((cx + x, cy + y, math.sqrt(max(1.0, R * R - x * x - y * y)) + 3.5))
    chain(f, P, 4.0, 7.0, "spiral", 4.4, step=4.4)
    clam(-48.0, 30.0, 17.0, False, 0.25, 15.0)
    for x, y in ((-60.0, 44.0), (-38.0, 48.0)):                           # its two feelers
        chain(f, ((x, y, 6.0), (x - 6.0, y + 14.0, 8.0), (x - 15.0, y + 20.0, 8.0)), 4.6, 2.6, "feeler", 3.0, step=4.6)
    # what is left of the others
    for x, y, t in ((-60.0, -50.0, 0.25), (0.0, -52.0, -0.1), (60.0, -49.0, -0.35)):
        clam(x, y, 28.0, True, t)
    for m in range(27):
        x = -91 + 7.0 * m
        f.plate(at(x, -84.0 + 2.0 * math.sin(m * 0.8), 0), UP, RIGHT, (32.0 if m % 2 else 25.0, 4.0, 6.6), "sand")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeatRoundHole": (neat_round_hole, "A moon snail drilling a clam, and the holed shells it left.", "It folds a clam up in its foot and licks until it is through. The beach is full of its little round doors. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
