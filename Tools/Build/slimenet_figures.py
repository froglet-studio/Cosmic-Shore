#!/usr/bin/env python3
"""A slime mould and seven oat flakes: first it creeps everywhere, then only the shortest roads between them are left."""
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


START = (-40, -40)
FLAKES = [(START[0] + r * math.cos(a), START[1] + r * math.sin(a)) for r, a in ((32, 0.18), (34, 1.32), (62, 0.0), (52, 0.74), (62, 1.56), (76, 0.42), (74, 1.08))]


def flake(f, x, y, k):
    d = W.unit(UP * math.cos(k) + RIGHT * math.sin(k))
    c = np.cross(d, NEAR)
    for s in (-1, 1):
        f.plate(at(x, y, 7) + c * 2.4 * s, NEAR, d, (4.0, 3.0, 9.6), "oat flake")
        f.plate(at(x, y, 7) + c * 6.0 * s, NEAR, d, (2.6, 3.0, 6.0), "oat flake")


def spread(f, ox, oy):
    """The creeping fan: from one corner veins fork wider and wider, up to a thick uneven front."""
    x0, y0 = ox + START[0], oy + START[1]
    P = lambda r, a: (x0 + r * math.cos(a), y0 + r * math.sin(a), 0)
    lo, hi = -0.22, 1.79
    front = lambda a: 90 + 4.0 * math.sin(5.3 * a) + 3.0 * math.sin(11 * a + 1)
    # rings of forking: each vein splits in two on its way out
    row = [0.12, 0.60, 1.05, 1.50]
    r0 = 6.0
    for lev, r1 in enumerate((26.0, 49.0, 80.0)):
        nxt = []
        w = (5.0, 3.6, 2.4)[lev]
        for a in row:
            kids = [a - 0.12, a + 0.12] if lev == 0 else [a - 0.06, a + 0.06] if lev == 1 else [a]
            if lev == 0:
                chain(f, (P(r0, 0.8), P(16, (a + 0.8) / 2), P(r1, a)), w, w * 0.8, "vein", 4.0, step=4.6)
                nxt += kids
            else:
                q = r1 + (0 if lev == 1 else 0)
                m = (a - lo) / (hi - lo)
                b = lo + 0.1 + (hi - lo - 0.2) * ((m - 0.5) * 1.12 + 0.5)
                chain(f, (P(r0, a), P((r0 + r1) / 2, (a + b) / 2 + 0.03 * math.sin(9 * a)), P(q, b)), w, w * 0.8, "vein", 3.4, step=4.4)
                nxt += [b - 0.055, b + 0.055] if lev == 1 else []
        # the fork itself: short stubs that join a parent to its two children
        row = nxt
        r0 = r1
    n = 38
    for i in range(n):
        a = lo + (hi - lo) * i / (n - 1)
        for k in range(3):
            if k == 2 and i % 2:
                continue
            c = P(front(a) - 5.4 * k, a)
            f.plate(at(*c), NEAR, RIGHT * -math.sin(a) + UP * math.cos(a), (4.8, 5.0 - k, 5.4), "creeping front")
    for i in range(7):
        a = TAU * i / 7
        f.plate(at(x0 + 4.4 * math.cos(a), y0 + 4.4 * math.sin(a)), NEAR, UP, (3.8, 5.0, 3.8), "where it began")


def no_brain_no_map():
    """How a slime mould finds its food without a brain, in two pictures, an arrow between: at the upper left it has crept out from one corner as a wide fan of forking veins with a thick uneven front, over seven scattered oat flakes; at the lower right every vein that led nowhere is gone, and a few thick ones are left that join its corner and the seven flakes by the shortest roads."""
    f = Figure()
    ax, ay, bx, by = -46, 46, 50, -54
    spread(f, ax, ay)
    for k, (x, y) in enumerate(FLAKES):
        flake(f, ax + x, ay + y, k)
        flake(f, bx + x, by + y, k)
    F = FLAKES
    H, K, M = (START[0] + 20, START[1] + 20), (F[3][0] + 1, F[3][1]), None
    for p, q in ((START, H), (H, F[0]), (H, F[1]), (H, F[3]), (F[0], F[2]), (F[1], F[4]), (F[3], F[5]), (F[3], F[6])):
        mx, my = (p[0] + q[0]) / 2 + 0.07 * (q[1] - p[1]), (p[1] + q[1]) / 2 - 0.07 * (q[0] - p[0])
        chain(f, [(bx + u, by + v, 0) for u, v in (p, (mx, my), q)], 5.4, 4.8, "thick vein", 5.4, step=4.7)
    arrow(f, (26, 58, 0), (54, 16, 0), 5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoBrainNoMap": (no_brain_no_map, "A slime mould and seven oat flakes: first it creeps everywhere, then only the shortest roads between them are left.", "It tried everything, and kept what worked. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
