#!/usr/bin/env python3
"""A grasshopper seen through: a row of small holes along its side, and from each a pipe that forks into twigs."""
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


def breathes_through_its_sides():
    """How an insect breathes: a grasshopper very large, side on, facing right, drawn as an edge, with big eye, feelers, a great folded hind leg and two pairs of small legs; along its side a row of eight small round holes, and from every hole a pipe runs in and forks and forks again into fine twigs, all of them joined by one long pipe that runs from head to tail; above one hole an arrow in, and beside it another out; no lungs anywhere."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -8 + RIGHT * 2, *a, **k)
    B = [(-104, 8), (-84, 24), (-52, 34), (-16, 38), (18, 40), (44, 44), (56, 48), (74, 46), (84, 34), (84, 14), (78, -4), (66, -10), (56, 0), (44, -12), (14, -16), (-20, -14), (-56, -8), (-86, -2)]
    rim(f, B, "grasshopper", 4.6, 10.0, step=5.2)
    rim(f, [(71 + 5.6 * math.cos(TAU * i / 9), 33 + 6.6 * math.sin(TAU * i / 9)) for i in range(9)], "eye", 2.6, 6.0, z=3, step=3.8)
    f.plate(at(71, 33, 3), NEAR, UP, (4.0, 4.0, 5.0), "eye")
    for q in (0, 1):
        chain(f, ((78, 47, 0), (92, 62 + 5 * q, 0), (110 - 6 * q, 70 + 14 * q, 0)), 2.2, 1.5, "feeler", 3.0, step=4.8)
    # the great hind leg, behind the body
    chain(f, ((-18, -8, 8), (-42, 28, 8), (-64, 66, 8)), 10.0, 5.0, "hind leg", 6.0, step=5.0)
    chain(f, ((-64, 66, 8), (-76, 16, 8), (-86, -44, 8)), 4.0, 3.2, "shin", 4.0, step=5.2)
    chain(f, ((-86, -46, 8), (-72, -48, 8)), 3.4, 3.0, "foot", 5.0, step=4.4)
    for x in (24, 46):
        chain(f, ((x, -16, 2), (x + 10, -30, 2), (x + 4, -46, 2)), 3.6, 2.8, "leg", 4.0, step=4.6)
        chain(f, ((x + 4, -47, 2), (x + 14, -48, 2)), 3.0, 2.6, "foot", 5.0, step=4.2)
    # the long pipe and the holes
    L = lambda x: 12 + 0.06 * (x + 90) + 3.0 * math.sin((x + 90) / 60)
    chain(f, [(x, L(x), 0) for x in range(-84, 63, 8)], 3.6, 3.6, "long pipe", 5.0, step=5.2)
    for k in range(8):
        x = -80 + 17.6 * k
        y0 = 2.5 - 0.045 * (x + 80)
        rim(f, [(x + 3.8 * math.cos(TAU * i / 7), y0 + 3.8 * math.sin(TAU * i / 7)) for i in range(7)], "breathing hole", 2.4, 6.0, z=5, step=3.2)
        chain(f, ((x, y0 + 5, 0), (x + 1, L(x) - 3, 0)), 2.8, 2.8, "pipe", 4.0, step=3.6)
        top = 34 + 0.07 * (x + 20) if x > -60 else 26 + 0.4 * (x + 80)
        h = min(top - L(x) - 6, 19)
        if h < 7:
            continue
        for s in (-1, 1):
            chain(f, ((x + 1, L(x) + 3, 0), (x + 1 + 3.4 * s, L(x) + 0.5 * h, 0), (x + 1 + 6.0 * s, L(x) + h, 0)), 1.9, 1.2, "twig of the pipe", 2.4, step=3.8)
            chain(f, ((x + 1 + 3.4 * s, L(x) + 0.5 * h, 0), (x + 1 + 1.2 * s, L(x) + h, 0)), 1.4, 1.1, "twig of the pipe", 2.0, step=3.8)
    arrow(f, (4, -52, 4), (4, -26, 4), 3.4)
    arrow(f, (-32, -26, 4), (-32, -52, 4), 3.4)
    strip(f, 6, -56, "ground", w=112.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BreathesThroughItsSides": (breathes_through_its_sides, "A grasshopper seen through: a row of small holes along its side, and from each a pipe that forks into twigs.", "Sixteen nostrils and not one nose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
