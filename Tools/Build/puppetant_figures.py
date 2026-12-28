#!/usr/bin/env python3
"""An ant and the fungus that steers it."""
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


def not_its_idea():
    """The ant and the fungus that steers it: a big leaf hangs across the top on a stalk, its middle rib and side veins standing out below; upside down under it an ant holds the rib in its jaws, six legs hanging loose; out of the back of the ant's neck a long thin stalk has grown, bending down, with a round swollen head near its end that sheds a rain of spores; far below on the forest floor two more ants walk along underneath."""
    f = Figure()
    for m in range(19):                                                  # the leaf from its edge, a shallow roof
        x = -90.0 + 10.0 * m
        f.plate(at(x, 84.0 - 0.0016 * x * x), NEAR, W.unit(at(1.0, -0.0032 * x)), (5.0, 66.0 * math.sqrt(max(0.05, 1.0 - (x / 100.0) ** 2)), 9.4), "leaf")
    chain(f, ((-88.0, 68.0), (0.0, 77.0), (88.0, 68.0)), 5.0, 5.0, "rib", 5.0, step=7.0)
    k = 1.55
    def ant(x, y, k, up, z=0.0, legs=1.0):                               # head to the left; up = -1 hangs
        q = lambda a, b, e=0.0: at(x + k * a, y + up * k * b, z + k * e)
        for a, ws in ((-15.0, (9.0, 13.0, 11.0)), (0.0, (7.0, 10.0, 8.0)), (16.0, (8.0, 14.0, 16.0, 14.0, 8.0))):
            for m, w in enumerate(ws):
                f.plate(q(a + 4.4 * (m - 0.5 * (len(ws) - 1)), 0.0), NEAR, RIGHT, (k * w, k * w, k * 4.2), "ant")
        for a, d in ((-4.0, -8.0), (0.5, 1.0), (5.0, 9.0)):
            chain(f, (q(a, -4.0, 5.0), q(a + d, -11.0, 7.0), q(a + 1.5 * d, -22.0, 7.0)) and tuple((float(p @ RIGHT), float(p @ UP), float(p @ NEAR)) for p in (q(a, -4.0, 5.0), q(a + d, -9.0 * legs, 7.0), q(a + 1.5 * d, -21.0, 7.0))), 2.6 * k, 2.2 * k, "ant leg", 2.4 * k, step=5.0 * k)
        chain(f, tuple((float(p @ RIGHT), float(p @ UP), float(p @ NEAR)) for p in (q(-18.0, 5.0), q(-22.0, 13.0), q(-32.0, 11.0))), 2.4 * k, 2.0 * k, "feeler", 2.4 * k, step=5.0 * k)
    ant(8.0, 49.0, 1.55, 1.0)
    for d in (0.0, 5.0):                                                 # the jaws, shut on the rib
        f.plate(at(-23.0 + d, 65.0 + 0.4 * d), NEAR, W.unit(at(0.25 - 0.1 * d, 1.0)), (3.4, 5.0, 12.0), "jaw")
    chain(f, ((-6.0, 37.0, 0.0), (-14.0, 24.0, 0.0), (-28.0, 4.0, 0.0), (-34.0, -20.0, 0.0), (-32.0, -40.0, 0.0)), 5.4, 3.0, "stalk", 5.0, step=6.0)
    orb(f, -36.0, -14.0, 0.0, 10.0, "fruit")
    for m in range(16):
        f.plate(at(-46.0 + 27.0 * ((m * 0.618) % 1.0), -32.0 - 2.4 * m), NEAR, UP, (3.2, 3.2, 3.2), "spore")
    for m in range(18):
        f.plate(at(-93.0 + 11.0 * m, -102.0 + 1.6 * math.sin(1.4 * m)), NEAR, RIGHT, (8.0, 34.0, 10.4), "floor")
    ant(-46.0, -80.0, 0.8, 1.0)
    ant(26.0, -80.0, 0.8, 1.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotItsIdea": (not_its_idea, "An ant biting a leaf rib with a fungus growing out of its neck.", "It climbed up here, bit down and stayed. Nobody asked the ant. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
