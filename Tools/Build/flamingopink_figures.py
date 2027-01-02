#!/usr/bin/env python3
"""A grey flamingo chick among shrimps, and the same bird grown up and filled in with their colour."""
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


def bird(f, ox, oy, k, P, part, eye, tint):
    """One bird side on: an edge; the pink one is filled with tiles, the grey one left empty."""
    rim(f, [(ox + k * x, oy + k * y) for x, y in P], part, 3.8 if k > 0.7 else 3.2, 7.0, step=4.6 if k > 0.7 else 3.8)
    if tint:
        cx, cy = -6, 8
        shape(f, [(cx + (x - cx) * 0.78, cy + (y - cy) * 0.74) for x, y in P], ox, oy, k, "pink feathers", 5.0, 3.8)


BODY = [(-34, 6), (-22, 18), (-4, 24), (14, 20), (22, 8), (16, -4), (0, -10), (-18, -6)]


def you_are_what_you_eat():
    """Why flamingos are pink, in two pictures side by side with an arrow between: at the left a young flamingo, small, short-necked, straight-billed and downy, drawn only as an empty edge, in shallow water full of small shrimps with curled tails and feelers; at the right the same bird grown up, tall on thin legs, its long neck in an S and its bill bent, its body filled in with colour."""
    f = Figure()
    # the chick
    ox, oy = -66, -22
    bird(f, ox, oy, 0.8, BODY, "chick, still grey", None, False)
    chain(f, ((ox + 16, oy + 12, 0), (ox + 24, oy + 26, 0), (ox + 26, oy + 38, 0)), 5.0, 4.6, "neck", 6.0, step=4.6)
    rim(f, [(ox + 30 + 9 * math.cos(TAU * i / 10), oy + 46 + 8 * math.sin(TAU * i / 10)) for i in range(10)], "head", 3.2, 6.0, step=4.2)
    f.plate(at(ox + 32, oy + 48, 3), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    chain(f, ((ox + 40, oy + 45, 0), (ox + 47, oy + 42, 0), (ox + 51, oy + 37, 0)), 4.2, 2.8, "bill", 5.0, step=3.8)
    for x in (-8, 4):
        chain(f, ((ox + x, oy - 9, 0), (ox + x + 1, oy - 26, 0), (ox + x, oy - 44, 0)), 3.0, 2.8, "leg", 3.6, step=4.6)
    for i in range(7):
        a = 1.0 + 0.36 * i
        f.plate(at(ox - 6 + 27 * math.cos(a), oy + 6 + 19 * math.sin(a), 3), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.6, 1.6, 4.6), "down")
    # the grown bird
    ox, oy = 56, 14
    bird(f, ox, oy, 1.0, BODY, "grown, and pink", None, True)
    N = [(18, 14, 0), (32, 20, 0), (39, 32, 0), (32, 46, 0), (20, 56, 0), (17, 70, 0), (25, 82, 0), (37, 84, 0)]
    chain(f, [(ox + x, oy + y, z) for x, y, z in N], 5.4, 5.0, "neck in an S", 6.0, step=4.2)
    rim(f, [(ox + 44 + 8.6 * math.cos(TAU * i / 10), oy + 81 + 7.6 * math.sin(TAU * i / 10)) for i in range(10)], "head", 3.2, 6.0, step=4.2)
    f.plate(at(ox + 45, oy + 83, 3), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    chain(f, ((ox + 53, oy + 78, 0), (ox + 61, oy + 74, 0), (ox + 63, oy + 66, 0), (ox + 60, oy + 58, 0)), 6.0, 3.6, "bent bill", 6.0, step=3.8)
    for x in (-6, 6):
        chain(f, ((ox + x, oy - 10, 0), (ox + x + 2, oy - 44, 0), (ox + x, oy - 80, 0)), 3.2, 3.0, "leg", 3.6, step=5.0)

    def shrimp(x, y, d=1):
        chain(f, [(x + d * 7.4 * math.cos(math.radians(g)), y + 7.4 * math.sin(math.radians(g)), 0) for g in range(10, 221, 30)], 4.4, 2.6, "shrimp", 4.0, step=3.4)
        for e in (0, 4):
            chain(f, ((x + d * 8, y + 3 + e * 0.7, 0), (x + d * 16, y + 6 + 1.6 * e, 0)), 1.3, 1.1, "feeler", 1.6, step=4.0)
        for e in (-3, 1):
            f.plate(at(x + e, y + 0.6), NEAR, UP, (1.3, 1.6, 4.6), "leg of the shrimp")
    for x, y, d in ((-104, -88, 1), (-60, -92, -1), (-30, -84, 1), (8, -92, -1), (38, -86, 1), (92, -90, -1), (-16, 10, -1)):
        if y < 0:
            shrimp(x, y, d)
    chain(f, [(-112 + 7.2 * i, -62 + 1.6 * math.sin(1.1 * i), 0) for i in range(32)], 2.6, 2.6, "top of the water", 12.0, step=5.6)
    strip(f, 0, -104, "mud", w=112.0)
    arrow(f, (-14, 44, 0), (16, 44, 0), 4.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "YouAreWhatYouEat": (you_are_what_you_eat, "A grey flamingo chick among shrimps, and the same bird grown up and filled in with their colour.", "It was the soup all along. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
