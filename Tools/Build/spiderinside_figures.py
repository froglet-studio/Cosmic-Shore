#!/usr/bin/env python3
"""What is inside a spider, drawn in its outline: heart, book lung, silk bags with their pipes, poison bag and fangs."""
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




def eight_legs_and_a_mill(seed=0):
    """What is inside a spider: the spider side on, facing right, drawn only as an edge with its eight legs, and in it a
    folded book of a lung low at the front of the belly, a long heart along its back, three bags of silk with their pipes
    running to the nozzles at the very end, and one thread going out from them; in front the fangs and their bag of poison."""
    f = Figure()
    put = f.plate
    f.plate = lambda p, n, a, s, part: put(0.92 * p + RIGHT * -4.0 + UP * 4.0, n, a, tuple(0.92 * v for v in s), part)
    rim(f, ((78, 4), (72, 20), (52, 26), (30, 22), (20, 10), (26, -6), (48, -12), (68, -10)), "front half", 4.8, 7.0)
    rim(f, ((14, 8), (6, 30), (-18, 48), (-50, 52), (-78, 38), (-92, 14), (-90, -10), (-72, -26), (-40, -34), (-8, -26), (8, -10)), "belly", 5.0, 8.0)
    chain(f, ((10, 26, 0), (-14, 40, 0), (-44, 44, 0), (-68, 34, 0)), 7.4, 4.0, "heart", 6.0, step=5.0)
    for i in range(6):                                                    # the leaves of the lung
        chain(f, ((-6 - 0.6 * i, 3 - 4.6 * i, 0), (-28 - 0.6 * i, 0 - 4.6 * i, 0)), 2.6, 2.6, "book lung", 8.0, step=5.6)
    for (x, y), r in (((-44, 18), 8.0), ((-62, 22), 7.4), ((-54, 3), 8.6)):
        orb(f, x, y, 0, r, "silk bag")
        chain(f, ((x - 6, y - 5, 0), (-78, -4 + 0.2 * y, 0), (-86, -14, 0)), 2.4, 2.0, "silk pipe", 2.6, step=4.8)
    for d in (-1.0, 0.0, 1.0):
        chain(f, ((-88 + 3 * d, -18 - 2 * d, 0), (-94 + 4 * d, -28 - 2 * d, 0)), 4.4, 2.8, "nozzle", 3.6, step=4.8)
    chain(f, ((-96, -32, 0), (-100, -60, 0), (-96, -90, 0)), 1.6, 1.6, "thread", 1.8, step=6.0)
    for i, (x, y) in enumerate(((68, 14), (62, 20), (72, 7))):
        f.plate(at(x, y, 7), NEAR, UP, (4.4, 4.0, 4.4), "eye")
    orb(f, 56, 5, 0, 6.6, "poison bag")
    chain(f, ((66, -6, 3), (74, -16, 3)), 7.0, 6.0, "jaw", 6.0, step=4.8)
    chain(f, ((76, -20, 3), (72, -32, 3)), 4.0, 1.6, "fang", 3.6, step=4.4)
    chain(f, ((44, 6, 0), (32, 6, 0), (18, 6, 0)), 4.0, 3.6, "gut", 4.0, step=4.6)
    for z in (9.0, -9.0):
        d = 0.0 if z > 0 else 6.0
        for pts in (((70, -6), (94, 22), (106, -4), (110, -66)), ((56, -14), (68, -42), (80, -48), (86, -94)), ((42, -14), (36, -46), (24, -52), (18, -94)), ((32, -10), (6, -46), (-16, -46), (-40, -92))):
            chain(f, [(x - d, y + 0.5 * d if i in (1, 2) else y, z * (1 + 0.5 * i)) for i, (x, y) in enumerate(pts)], 4.6, 2.2, "leg", 4.0, step=5.6)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MillInTheBack": (eight_legs_and_a_mill, "What is inside a spider, drawn in its outline: heart, book lung, silk bags with their pipes, poison bag and fangs.", "A library to breathe with and a mill at the back. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
