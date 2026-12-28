#!/usr/bin/env python3
"""What floats in the blood: red cells, a white cell, one eating a germ, and platelets in their net."""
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


def works_in_the_blood(seed=0):
    """What floats in the blood, as a biology book draws it, two over two: red cells like cushions with a hollow middle, one
    tipped on its side; a white cell with a lobed heart and grains; a white cell reaching round a germ to eat it; and small
    spiky platelets caught in a net of threads."""
    f = Figure()

    def ring(ox, oy, rx, ry, part, w=5.0, tilt=0.0, bump=0.0, n=30, z=0.0):
        pts = []
        for i in range(n):
            a = TAU * i / n
            r = 1.0 + bump * math.cos(9 * a)
            x, y = rx * r * math.cos(a), ry * r * math.sin(a)
            pts.append((ox + x * math.cos(tilt) - y * math.sin(tilt), oy + x * math.sin(tilt) + y * math.cos(tilt)))
        rim(f, pts, part, w=w, thick=7.0, z=z, step=5.0)

    # red cells
    ox, oy = -52.0, 46.0
    ring(ox - 10, oy + 8, 24, 24, "edge of the red cell", 8.0)
    ring(ox - 10, oy + 8, 12, 12, "hollow of the red cell", 3.0)
    ring(ox + 26, oy - 24, 17, 6.5, "red cell on its side", 6.0, tilt=-0.7, z=6.0)
    # white cell with a lobed heart
    ox, oy = 52.0, 44.0
    ring(ox, oy, 31, 31, "edge of the white cell", 4.4, bump=0.03, n=44)
    for x, y in ((-11, 8), (1, 13), (12, 5), (6, -9)):
        shape(f, [(8.4 * math.cos(a), 8.4 * math.sin(a)) for a in [TAU * i / 12 for i in range(12)]], ox + x, oy + y, 1.0, "lobe of its heart", 2.0, 3.0)
    for i in range(16):
        a, r = 2.4 * i, 9 + 1.15 * i
        x, y = r * math.cos(a), r * math.sin(a)
        if min(math.hypot(x - u, y - v) for u, v in ((-11, 8), (1, 13), (12, 5), (6, -9))) > 11:
            f.plate(at(ox + x, oy + y, 0), NEAR, UP + RIGHT * math.cos(i), (2.8, 2.8, 2.8), "grain")
    # white cell eating a germ
    ox, oy = -52.0, -46.0
    rim(f, [(ox + x, oy + y) for x, y in ((14, 27), (0, 29), (-18, 24), (-30, 8), (-29, -12), (-16, -27), (4, -30), (20, -26), (30, -16), (22, -11), (10, -13), (5, -2), (10, 10), (24, 11), (28, 19))], "white cell reaching out", w=5.0, thick=7.0, step=4.8)
    shape(f, [(10 * math.cos(a), 8 * math.sin(a)) for a in [TAU * i / 14 for i in range(14)]], ox - 12, oy - 1, 1.0, "its heart", 2.0, 3.0)
    chain(f, ((ox + 17, oy - 1, 0), (ox + 32, oy + 1, 0)), 8.0, 8.0, "germ", 6.0, step=4.2)
    for i in range(4):
        for v in (-1, 1):
            chain(f, ((ox + 18 + 4.4 * i, oy + 4.6 * v, 0), (ox + 17 + 4.8 * i, oy + 8.4 * v, 0)), 1.2, 1.0, "hair of the germ", 1.6, step=3.4)
    # platelets in a net
    ox, oy = 52.0, -46.0
    for a0, b0 in (((-34, 24), (34, 12)), ((-34, -10), (32, 20)), ((-30, -30), (34, -12)), ((-28, 32), (6, -34)), ((10, 34), (-20, -34)), ((30, 32), (22, -34)), ((-34, 4), (30, -30))):
        chain(f, ((ox + a0[0], oy + a0[1], -4), (ox + b0[0], oy + b0[1], -4)), 1.8, 1.8, "thread of the net", 2.0, step=5.0)
    for x, y, r in ((-14, 11, 7.0), (14, 14, 6.4), (-9, -14, 6.4), (15, -11, 7.4)):
        for i in range(8):
            a = TAU * i / 8 + x
            chain(f, ((ox + x + 0.4 * r * math.cos(a), oy + y + 0.4 * r * math.sin(a), 3), (ox + x + 1.4 * r * math.cos(a), oy + y + 1.4 * r * math.sin(a), 3)), 3.4, 1.4, "spiky platelet", 3.0, step=3.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WorksInTheBlood": (works_in_the_blood, "What floats in the blood: red cells, a white cell, one eating a germ, and platelets in their net.", "One carries, one looks, one eats and one mends. None of them has met you. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
