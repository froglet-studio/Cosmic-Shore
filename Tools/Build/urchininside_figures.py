#!/usr/bin/env python3
"""What is inside a sea urchin cut down the middle: a spiny shell, a lantern of bars holding its teeth, a looped gut and eggs."""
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




def teeth_in_a_lantern(seed=0):
    """What is inside a sea urchin, cut down the middle: a round shell as a thick edge, long spines standing out all round it
    but not at the mouth underneath; in the mouth a five-sided lantern of bars holding a bunch of teeth that point down, a
    gut that goes up from it and loops once round under the shell to the hole at the very top, and a bag of eggs each side."""
    f = Figure()
    R = 52.0

    def on(a, r=R):
        return (r * math.cos(a), 8 + 0.84 * r * math.sin(a))
    arc = [-math.pi / 2 + 0.38 + (TAU - 0.76) * i / 34 for i in range(35)]
    for a, b in ((0, 17), (18, 35)):                                      # shell, open at the top
        rim(f, [on(t) for t in arc[a:b]], "shell", 6.0, 11.0, closed=False)
    n = 27
    for i in range(n):                                                    # spines
        a = -math.pi / 2 + 0.52 + (TAU - 1.04) * i / (n - 1)
        if abs(a - math.pi / 2) < 0.10:
            continue
        L = 38.0 if i % 2 else 28.0
        (x0, y0), (x1, y1) = on(a, R + 7), on(a, R + 7 + L)
        chain(f, ((x0, y0, 0), (x1, y1, 0)), 3.6, 1.5, "spine", 3.6, step=5.8)
    for s in (-1.0, 1.0):                                                 # tube feet to the ground
        for k in range(3):
            chain(f, ((s * (24 + 8 * k), -37 + 3 * k, 2), (s * (27 + 11 * k), -52, 2), (s * (26 + 12 * k), -66, 2)), 2.0, 2.0, "tube foot", 3.0, step=5.0)
            f.plate(at(s * (26 + 12 * k), -69, 2), NEAR, RIGHT, (3.4, 4.0, 7.0), "sucker")
    # the lantern
    for x0, x1 in ((-21, -6), (-11, -3), (0, 0), (11, 3), (21, 6)):
        chain(f, ((x0, -8, 2), (x0 * 0.86, -22, 2), (x1, -45, 2)), 4.0, 3.0, "lantern", 6.0, step=5.2)
    chain(f, ((-23, -6, 2), (0, -4, 2), (23, -6, 2)), 3.4, 3.4, "lantern", 6.0, step=5.2)
    for x in (-5, 0, 5):
        chain(f, ((x, -47, 3), (x * 0.5, -58, 3)), 3.8, 2.2, "tooth", 5.0, step=5.4)
    # gut and eggs
    chain(f, ((0, -2, 2), (-4, 14, 2), (-10, 17, 2), (-22, 14, 2), (-34, 4, 2), (-41, 14, 2), (-32, 27, 2), (-16, 33, 2), (-4, 38, 2), (0, 52, 2)), 5.0, 4.0, "gut", 6.0, step=4.8)
    shape(f, ((14, 34), (24, 30), (35, 20), (39, 8), (34, 0), (26, 4), (20, 14), (12, 24)), 0.0, 0.0, 1.0, "eggs", 5.0, 3.4)
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TeethInALantern": (teeth_in_a_lantern, "What is inside a sea urchin cut down the middle: a spiny shell, a lantern of bars holding its teeth, a looped gut and eggs.", "It holds a lantern and has never seen a light. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
