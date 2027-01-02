#!/usr/bin/env python3
"""What is inside a barnacle: a cone of plates on a rock, cut open, and in it a small animal on its back kicking its feathery legs out of the door."""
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




def stands_on_its_head(seed=0):
    """What is inside a barnacle, cut open on its rock: a little volcano of steep plates, two small doors standing open at
    the top, and in it a shrimp of a creature lying on its back, stuck to the rock by its head, its six pairs of long curled
    feathery legs thrown up and out of the door like a hand grasping."""
    f = Figure()
    for x in range(-84, 88, 8):
        for k in range(2):
            f.plate(at(x + 4 * k, -96 - 7 * k + 1.6 * math.sin(0.3 * x)), NEAR, RIGHT, (6.0, 13.0, 7.4), "rock")
    for s in (-1.0, 1.0):                                                 # the wall, cut
        rim(f, ((s * 66, -90), (s * 56, -58), (s * 42, -20), (s * 32, 10), (s * 26, 12), (s * 30, -20), (s * 42, -62), (s * 48, -90)), "wall", 4.8, 10.0)
        bar(f, at(s * 24, 12), at(s * 32, 36), 6.0, 9.0, "door", 6.0)
    # the animal: head on the rock, body bent up, legs out
    rim(f, ((-30, -86), (22, -86), (32, -70), (30, -48), (18, -28), (10, -10), (-6, -10), (-8, -28), (-24, -44), (-34, -66)), "animal", 3.4, 8.0, 1.0)
    chain(f, ((-20, -76, 2), (-6, -70, 2), (10, -72, 2), (18, -58, 2), (8, -42, 2), (4, -24, 2)), 4.6, 3.6, "gut", 5.0, step=4.8)
    for k in range(6):                                                    # six feathery legs
        d = 0.62 - 0.25 * k
        pts, x, y = [], 1.0 - 1.4 * (k - 2.5) * -1.0, -4.0
        a = math.pi / 2 - d * 0.55
        L = 15.5 - 0.7 * abs(k - 2.5)
        for i in range(8):
            pts.append((x, y, 2.0 * (k % 2)))
            x += L * math.cos(a)
            y += L * math.sin(a)
            a += (-0.02 if i < 3 else 0.30) * (1.0 if k >= 3 else 1.0) * (-1.0 if d > 0 else 1.0)
        chain(f, pts, 3.6, 1.8, "feathery leg", 4.0, step=5.4)
        for i in range(3, 8):
            (px, py, pz), (qx, qy, _) = pts[i - 1], pts[i]
            t = math.atan2(qy - py, qx - px)
            for s in (-1.0, 1.0):
                o = at(qx, qy, pz)
                bar(f, o, o + at(math.cos(t + 1.0 * s), math.sin(t + 1.0 * s)) * 8.0, 1.5, 2.0, "hair", 4.2)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandsOnItsHead": (stands_on_its_head, "What is inside a barnacle: a cone of plates on a rock, cut open, and in it a small animal on its back kicking its feathery legs out of the door.", "It glued its own head to the floor and eats with its feet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
