#!/usr/bin/env python3
"""A honeybee dancing the way to the flowers, with others crowding in to follow."""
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


def bee(f, X, Y, a, k=1.0, z=8.0, part="bee", stripes=5):
    """a bee from above, head towards the angle a"""
    c, s = math.cos(a), math.sin(a)
    def q(u, v, w=0.0):                                                   # u ahead, v to its left
        return at(X + k * (u * c - v * s), Y + k * (u * s + v * c), z + w)
    fwd, side = at(c, s), at(-s, c)
    for u, w in ((19.0, 9.0), (15.0, 12.0)):
        f.plate(q(u, 0), NEAR, side, (3.6 * k, 6.0 * k, w * k), part + " head")
    for u, w in ((9.5, 11.0), (5.0, 14.0), (0.5, 11.0)):
        f.plate(q(u, 0, 1.0), NEAR, side, (4.0 * k, 9.0 * k, w * k), part + " chest")
    for i in range(stripes):
        t = (i + 0.5) / stripes
        f.plate(q(-5.5 - 5.0 * i, 0), NEAR, side, (3.4 * k, 9.0 * k, k * 15.0 * math.sin(math.pi * (0.25 + 0.66 * t))), part + " belly")
    for g in (-1.0, 1.0):
        for r in (4.6, 9.2):
            for i in range(4):
                u = 5.0 - 6.6 * i
                f.plate(q(u, g * (3.4 + r * 0.55 + 2.3 * i), 7.0), NEAR, W.unit(-0.92 * fwd + 0.36 * g * side), (4.0 * k, 1.6, 6.2 * k), part + " wing")
        for u, d in ((9.0, 0.7), (4.0, 0.0), (0.0, -0.8)):
            p, m, e = q(u, 7.0 * g, -2.0), q(u + 7.0 * d, 15.0 * g, -2.0), q(u + 14.0 * d - 1.0, 20.0 * g, -4.0)
            for A, B in ((p, m), (m, e)):
                f.plate((A + B) / 2, NEAR, W.unit(B - A), (2.2 * k, 2.2, float(np.linalg.norm(B - A)) * 0.92), part + " leg")
        A, B = q(20.0, 3.0 * g), q(29.0, 8.0 * g)
        f.plate((A + B) / 2, NEAR, W.unit(B - A), (2.0 * k, 2.0, float(np.linalg.norm(B - A))), part + " feeler")


def says_it_with_steps(seed=0):
    """A honeybee's waggle dance on the comb: in the middle one bee on the straight run of a figure of eight, the run
    a zigzag, a loop out to each side and back to its start, marked with a trail of small arrowheads; four bees round
    it with their heads turned in to follow; a border of six-sided cells all the way round."""
    f = Figure()
    # the comb: six-sided cells, left open in the middle for the dance floor
    R = 10.6
    seen = set()
    for i in range(-7, 8):
        for j in range(-7, 8):
            x, y = 1.5 * R * i, math.sqrt(3.0) * R * (j + 0.5 * (i % 2))
            r = math.hypot(x / 1.0, y / 1.12)
            if not 93.0 < r < 110.0:
                continue
            for m in range(6):
                a, b = TAU * m / 6, TAU * (m + 1) / 6
                p, q = (x + R * math.cos(a), y + R * math.sin(a)), (x + R * math.cos(b), y + R * math.sin(b))
                key = (round(p[0] + q[0]), round(p[1] + q[1]))
                if key in seen:
                    continue
                seen.add(key)
                f.plate(at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, -4.0), NEAR, W.unit(at(q[0] - p[0], q[1] - p[1])), (2.6, 9.0, R * 0.9), "comb")
    bee(f, 0.0, 38.0, 0.5 * math.pi, 1.1, 8.0, "dancer")
    zig = [((7.0 if i % 2 else -7.0) if 0 < i < 7 else 0.0, -64.0 + 10.4 * i, 0.0) for i in range(8)]
    for a, b in zip(zig, zig[1:]):                                        # the wagging run
        bar(f, at(*a), at(*b), 4.6, 4.6, "run", 5.6)
    for g in (-1.0, 1.0):                                                 # the two loops back
        n = 20
        for i in range(n):
            a = math.pi * (0.5 - (i + 0.5) / n)
            p = at(g * (6.0 + 62.0 * math.cos(a)), 66.0 * math.sin(a), 0.0)
            t = W.unit(at(g * 62.0 * math.sin(a), -66.0 * math.cos(a)))
            f.plate(p, NEAR, t, (4.4, 3.4, 7.6), "way round")
            if i in (4, 10, 15):
                o = W.unit(np.cross(NEAR, t))
                for h in (-1.0, 1.0):
                    f.plate(p + 4.2 * h * o - 2.0 * t, NEAR, W.unit(t - 0.9 * h * o), (4.0, 3.4, 10.0), "way round")
    for x, y in ((-36.0, 14.0), (36.0, 14.0)):
        bee(f, x, y, math.atan2(20.0 - y, -x), 0.95, 8.0, "follower", 4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaysItWithSteps": (says_it_with_steps, "A honeybee dancing the way to the flowers, with others crowding in to follow.", "That way, about a mile, and it is good. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
