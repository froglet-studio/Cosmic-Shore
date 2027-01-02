#!/usr/bin/env python3
"""A duck on the ice, and its leg cut open: warm blood going down beside cold blood coming up, trading heat all the way."""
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




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def warms_its_own_return():
    """How a duck stands on ice with bare feet, a drawing in two parts: at the left a duck side on, facing left, round body, flat bill, on short legs with webbed feet on a sheet of ice; at the right one leg very large and cut open, thigh above and webbed foot below on the ice, and inside it two blood vessels lying side by side the whole way, joined under the toes in a loop: one runs down, thick at the top and thinner as it cools, with an arrow down, the other runs up, thin at the foot and thicker as it warms, with an arrow up, and short bars of heat cross over from the one to the other."""
    f = Figure()
    ox, oy = -50, -22
    B = [(-34, 34), (-28, 44), (-16, 46), (-8, 38), (-8, 24), (2, 20), (24, 20), (44, 28), (38, 12), (26, -2), (4, -10), (-14, -8), (-26, 4), (-26, 22)]
    rim(f, [(ox + x, oy + y) for x, y in B], "duck", 4.4, 9.0, step=5.0)
    f.plate(at(ox - 20, oy + 38, 2), NEAR, UP, (4.0, 4.0, 4.0), "eye")
    for q in (0, 1):
        chain(f, ((ox - 35, oy + 36 - 4.6 * q, 0), (ox - 47, oy + 33 - 4.4 * q, 0)), 3.4, 3.4, "flat bill", 6.0, step=4.4)
    shape(f, [(-2, 14), (20, 15), (34, 18), (24, 4), (6, -2), (-6, 2)], ox, oy, 1.0, "wing", 5.0, 4.0)
    for x in (-6, 12):
        chain(f, ((ox + x, oy - 12, 0), (ox + x, oy - 30, 0)), 4.0, 3.6, "leg", 4.0, step=4.4)
        chain(f, ((ox + x + 4, oy - 32, 0), (ox + x - 14, oy - 33, 0)), 3.6, 3.6, "webbed foot", 9.0, step=4.4)
    # the big leg
    L = [(30, 92), (34, 60), (44, 34), (44, -20), (40, -34), (20, -42), (4, -50), (4, -58), (104, -58), (104, -50), (84, -40), (72, -30), (68, -14), (68, 34), (84, 60), (92, 92)]
    rim(f, L, "leg cut open", 4.6, 10.0, step=5.4, closed=False)
    DN = [(50, 88), (51, 60), (52, 30), (52, -20), (50, -36), (38, -46), (52, -50)]
    UPW = [(74, 88), (70, 60), (61, 30), (61, -20), (64, -34), (74, -46), (56, -50)]
    chain(f, [(x, y, 2) for x, y in DN], 7.6, 2.4, "warm blood going down", 6.0, step=4.4)
    chain(f, [(x, y, 2) for x, y in UPW], 7.6, 2.4, "cold blood coming up", 6.0, step=4.4)
    for i in range(6):
        f.plate(at(56.6, 26 - 9.0 * i, 6), NEAR, RIGHT, (2.0, 2.4, 4.6), "heat crossing over")
    arrow(f, (18, 70, 0), (18, 40, 0), 4.2)
    arrow(f, (104, 34, 0), (104, 66, 0), 4.2)
    # the ice, with cracks of light
    for x0, x1, y in ((-96, -20, -60), (-6, 116, -66)):
        for r in range(2):
            chain(f, ((x0, y - 6.4 * r, 0), (x1, y - 6.4 * r, 0)), 5.4, 5.4, "ice", 20.0 - 6 * r, step=6.6)
    for x, y in ((-86, 62), (-70, 84), (-26, 60), (-46, 80), (-8, 78)):
        for i in range(3):
            a = math.pi * i / 3
            f.plate(at(x, y, 1.6 * i - 1.6), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.8, 1.5, 9.0), "snowflake")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WarmsItsOwnReturn": (warms_its_own_return, "A duck on the ice, and its leg cut open: warm blood going down beside cold blood coming up, trading heat all the way.", "Cold feet, on purpose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
