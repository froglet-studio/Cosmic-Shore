#!/usr/bin/env python3
"""What is inside a snail, drawn in its outline: a gut that climbs into the shell and comes back, a lung and a heart."""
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




def upstairs_downstairs(seed=0):
    """What is inside a snail: the snail side on, facing right, drawn only as an edge: a long foot, a neck with two eyes on
    stalks, and the round coil of its shell; in the shell the airy net of its lung and a small heart, and the gut that
    climbs from the mouth up into the coil, turns, and comes all the way back to a door beside its neck."""
    f = Figure()
    rim(f, ((-96, -62), (-70, -48), (-40, -44), (10, -44), (34, -40), (48, -20), (58, 4), (72, 14), (86, 10), (92, -2), (88, -22), (80, -46), (62, -64), (20, -68), (-50, -68)), "body", 4.6, 7.0)
    for x, y, z in ((74, 48, 3), (92, 42, -3)):
        chain(f, ((x - 6, 14, z), (x, y, z)), 3.6, 3.0, "stalk", 3.6, step=5.0)
        orb(f, x + 1, y + 5, z, 4.6, "eye")
    for x in (90, 96):
        chain(f, ((88, -6, x - 93), (x + 6, -12, x - 93)), 3.0, 2.4, "short feeler", 3.0, step=4.6)
    # the shell: one line coiling in
    pts = []
    for i in range(46):
        q = i / 45.0
        a = math.radians(-62) + q * 2.1 * TAU
        r = 58.0 * (1.0 - q) ** 0.9 + 6.0
        pts.append((-18 + r * math.cos(a), 20 + r * math.sin(a), 0))
    chain(f, pts, 6.0, 3.6, "shell", 8.0, step=5.6)
    # gut, up and back
    chain(f, ((84, -14, 0), (68, -22, 0), (54, -38, 0), (34, -56, 0), (6, -57, 0), (-10, -56, 0)), 4.0, 5.4, "gut going in", 5.0, step=5.0)
    chain(f, ((-14, -40, 3), (-32, -28, 6), (-54, -10, 8), (-62, 16, 8), (-52, 40, 8)), 7.0, 5.0, "stomach", 6.0, step=5.0)
    chain(f, ((-44, 50, 9), (-22, 64, 9), (6, 62, 9), (26, 44, 9), (34, 18, 9), (32, -10, 9)), 3.6, 3.0, "gut coming back", 4.0, step=5.0)
    for i in range(5):                                                    # the lung's net
        a = math.radians(-20 + 24 * i)
        chain(f, ((4, 14, 12), (4 + 14 * math.cos(a), 14 + 14 * math.sin(a), 12), (4 + 25 * math.cos(a + 0.14), 14 + 25 * math.sin(a + 0.14), 11)), 2.4, 1.8, "lung", 2.6, step=5.0)
    orb(f, -2, 8, 12, 5.4, "heart")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UpstairsAndBack": (upstairs_downstairs, "What is inside a snail, drawn in its outline: a gut that climbs into the shell and comes back, a lung and a heart.", "Dinner goes up the stairs, round, and out by the front door. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
