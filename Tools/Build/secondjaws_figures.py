#!/usr/bin/env python3
"""How a moray eel swallows: the front jaws hold a fish, then a second pair comes forward out of its throat to fetch it."""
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


def bites_twice():
    """How a moray eel swallows, in two pictures, one over the other: each time the eel's head and neck side on, facing right, drawn only as an edge with an eye, its long toothed jaws open; above, a fish caught between the front jaws and a second small pair of toothed jaws waiting far back in the throat; below, the second pair has come forward along the throat on its two long strips of muscle and holds the fish too."""
    f = Figure()
    for k, oy in enumerate((48.0, -48.0)):
        up = [(-82, 27), (-70, 28), (-40, 32), (-14, 34), (8, 29), (28, 22), (48, 17), (60, 13), (60, 8), (44, 8), (24, 7), (8, 5), (-6, 7)]
        lo = [(-6, -14), (8, -12), (26, -17), (42, -24), (52, -30), (50, -35), (36, -34), (12, -31), (-14, -30), (-40, -31), (-70, -28), (-82, -27)]
        rim(f, [(x, oy + y) for x, y in up], "upper edge of the eel", 5.0, 8.0, step=5.4, closed=False)
        rim(f, [(x, oy + y) for x, y in lo], "lower edge of the eel", 5.0, 8.0, step=5.4, closed=False)
        for x, y, L in ((56, 6, 10), (48, 6, 7), (40, 6, 8), (32, 5, 6)):
            f.plate(at(x, oy + y - L / 2, 2), NEAR, W.unit(UP + RIGHT * 0.25), (3.0, 3.4, L), "front tooth")
        for x, y, L in ((49, -26, 9), (41, -22, 7), (32, -18, 7), (24, -14, 5)):
            f.plate(at(x, oy + y + L / 2, 2), NEAR, W.unit(UP - RIGHT * 0.2), (3.0, 3.4, L), "front tooth")
        rim(f, [(16 + 5 * math.cos(TAU * i / 11), oy + 17 + 5 * math.sin(TAU * i / 11)) for i in range(11)], "eye", 2.4, 5.0, step=2.8)
        f.plate(at(16, oy + 17, 3), NEAR, UP, (3.4, 4.0, 3.4), "pupil")
        for i in range(6):
            f.plate(at(-30 - 9 * i, oy + 36 - 0.7 * i, 0), NEAR, W.unit(UP - RIGHT * 0.5), (3.0, 3.0, 9.0), "long back fin")
        # the fish, held across
        fx = 48.0 if k == 0 else 44.0
        F = [(-22, 1), (-14, 7), (0, 10), (14, 7), (24, 3), (34, 10), (32, 0), (34, -10), (24, -3), (14, -7), (0, -9), (-14, -6)]
        beast(f, fx, oy - 7, [(x * 0.92, y * 0.92) for x, y in F], "fish", (-13, 2), 2.2, 2.8, 1.0)
        # the second jaws
        jx = -54.0 if k == 0 else 1.0
        for s in (-1, 1):
            J = [(0, 3), (8, 8), (18, 11), (27, 9), (32, 3), (26, 4.5), (16, 5), (7, 2)]
            shape(f, [(jx + x * 0.8, oy - 3 + s * y * 1.1) for x, y in J], 0, 0, 1.0, "second jaw", 1.0, 2.8)
            for x in (22, 16, 10):
                f.plate(at(jx + x * 0.8, oy - 3 + s * 2.6, 2), NEAR, W.unit(UP + RIGHT * 0.5 * s), (2.4, 3.0, 5.0), "small tooth")
            chain(f, ((-84, oy - 3 + 9 * s, 0), ((jx - 84) / 2, oy - 3 + 8 * s, 0), (jx, oy - 3 + 4.4 * s, 0)), 4.0, 3.0, "strip of muscle", 4.0, step=5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BitesTwice": (bites_twice, "How a moray eel swallows: the front jaws hold a fish, then a second pair comes forward out of its throat to fetch it.", "The first bite is only to say hello. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
