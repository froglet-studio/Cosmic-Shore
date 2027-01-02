#!/usr/bin/env python3
"""How a spider sheds its skin: the old one left hanging empty from a bough, and the new spider soft on a thread below."""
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

def hangs_up_its_old_self():
    """How a spider sheds its skin: from a bough across the top hangs the old skin by its feet, an empty shell, only an edge, its eight legs bent in like a cage and its lid hanging open; and below it on a thread the spider that has just come out of it, larger, all filled in, its eight soft
    legs hanging down together."""
    f = Figure()
    chain(f, ((-88, 80, 0), (-30, 84, 0), (30, 82, 0), (88, 86, 0)), 10.0, 7.0, "bough", 10.0, step=6.0)
    for x, s in ((-66, 1), (64, 1), (-40, -1)):
        for j, w in enumerate((3.0, 7.0, 8.4, 6.0, 3.0)):
            d = W.unit(UP * (-0.8) + RIGHT * 0.6 * s)
            f.plate(at(x, 78) + d * (4 + 4.4 * j), NEAR, d, (w, 2.6, 4.2), "leaf")
    # old skin
    ox, oy = 0.0, 40.0
    rim(f, [(ox + 13 * math.cos(TAU * i / 18), oy + 9 * math.sin(TAU * i / 18)) for i in range(18)], "empty front half", 2.2, 5.0, step=4.0)
    rim(f, [(ox + 22 + 13 * math.cos(TAU * i / 18) + 3, oy - 3 + 10 * math.sin(TAU * i / 18)) for i in range(18)], "empty hind half", 2.0, 5.0, step=4.0)
    rim(f, [(ox - 14, oy - 5), (ox - 20, oy - 12), (ox - 16, oy - 20), (ox - 7, oy - 20), (ox - 3, oy - 11)], "lid hanging open", 2.2, 4.0, step=4.0, closed=False)
    for k, (x0, xk, yk, x1) in enumerate(((-12, -40, 20, -28), (-9, -28, 26, -18), (-5, -15, 29, -8), (-2, -5, 30, 0), (3, 8, 30, 8), (6, 19, 28, 16), (9, 32, 24, 26), (12, 46, 17, 38))):
        chain(f, ((ox + x0, oy + 6, 0), (ox + xk, oy + yk * 0.72, 3 if k % 2 else -3), (ox + x1, oy + 41, 0)), 1.8, 1.4, "empty leg", 2.6, step=4.6)
    # thread
    chain(f, ((ox, oy - 9, 0), (ox, 12, 0)), 1.2, 1.2, "thread", 2.0, step=5.0)
    # new spider
    ox, oy = 0.0, -44.0
    shape(f, [(13 * math.cos(TAU * i / 18), 12 * math.sin(TAU * i / 18) - 6) for i in range(18)], ox, oy, 1.0, "front half of the new spider", 4.0, 3.3, holes=((-5, -10, 1.8), (5, -10, 1.8)))
    shape(f, [(17 * math.cos(TAU * i / 20), 17 * math.sin(TAU * i / 20) + 21) for i in range(20)], ox, oy, 1.0, "hind half of the new spider", 5.0, 3.5)
    for s in (-1, 1):
        chain(f, ((ox + 5 * s, oy - 18, 3), (ox + 6 * s, oy - 27, 3)), 3.4, 2.4, "jaw", 4.0, step=4.4)
        for k, (y0, xk, yk, x1, y1) in enumerate(((-1, 34, 6, 38, -46), (-5, 28, -6, 29, -56), (-9, 21, -16, 20, -60), (-13, 14, -24, 12, -56))):
            chain(f, ((ox + 12 * s, oy + y0, 0), (ox + xk * s, oy + yk, 4 - 2 * k), (ox + (xk + x1) / 2 * s + 2 * s, oy + (yk + y1) / 2, 4 - 2 * k), (ox + x1 * s, oy + y1, 0)), 3.4, 2.0, "soft new leg", 3.6, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HangsUpItsOldSelf": (hangs_up_its_old_self, "How a spider sheds its skin: the old one left hanging empty from a bough, and the new spider soft on a thread below.", "Every so often it steps out and leaves itself on the hook. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
