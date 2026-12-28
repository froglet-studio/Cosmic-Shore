#!/usr/bin/env python3
"""How a fern unrolls in four steps: a tight fist, a crook, half open, and the whole frond spread."""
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

def one_curl_at_a_time():
    """How a fern leaf unrolls, in four steps from left to right on one strip of wood floor: a tight fist of a coil on the ground; a crook on a hairy stalk with its first side leaves; half open, the top still
    rolled over; and the whole frond spread, side leaf by side leaf to the tip."""
    f = Figure()
    strip(f, 0.0, -78.0, "wood floor", 184.0)
    def frond(x0, base_y, S, turns, r0, half, part_open):
        """S: the straight part as points; then a coil of the given turns and radius; side leaves on the open part."""
        P = [np.array(p, float) for p in S]
        d = P[-1] - P[-2]
        a = math.atan2(d[1], d[0])
        coil = []
        if turns:
            c = P[-1] + r0 * np.array([math.cos(a - math.pi / 2), math.sin(a - math.pi / 2)])
            for i in range(1, 50):
                t = i / 49
                q = a + math.pi / 2 - TAU * turns * t
                r = r0 * (1 - t) ** 0.8 + 1.0
                coil.append(c + r * np.array([math.cos(q), math.sin(q)]))
        Q = P + coil
        n = len(P)
        chain(f, [(x0 + p[0], base_y + p[1], 0) for p in P], 6.4, 4.6, "stalk", 5.0, step=5.4)
        if coil:
            chain(f, [(x0 + p[0], base_y + p[1], 0) for p in [P[-1]] + coil], 6.4, 2.6, "rolled tip", 9.0, step=4.8)
        A = np.array(P)
        L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))))
        g = lambda v: np.array([np.interp(v, L, A[:, 0]), np.interp(v, L, A[:, 1])])
        m = int(L[-1] * (1 - part_open) / 8.4)
        for i in range(m):
            s = L[-1] * part_open + 8.4 * (i + 0.5)
            p = g(s)
            e = g(min(L[-1], s + 1)) - g(s - 1)
            e = e / np.linalg.norm(e)
            u = (i + 0.5) / max(1, m)
            h = half * (math.sin(math.pi * (0.22 + 0.74 * u)) if not turns else 0.35 + 0.65 * (1 - u))
            for k in (-1, 1):
                o = np.array([-e[1], e[0]]) * k * 0.92 + e * 0.38
                o = o / np.linalg.norm(o)
                chain(f, [(x0 + p[0] + 2 * o[0], base_y + p[1] + 2 * o[1], 0), (x0 + p[0] + h * o[0], base_y + p[1] + h * o[1] - 0.004 * h * h, 1)], 5.4, 2.0, "side leaf", 2.2, step=5.0)
    # fist
    frond(-88, -74, ((4, 0), (0, 8), (0, 14)), 2.1, 13.0, 0, 1.0)
    for x in (-97, -76):
        f.plate(at(x, -72), W.unit(UP + RIGHT * 0.4), RIGHT, (8.0, 2.4, 7.0), "brown scale")
    # crook
    frond(-54, -74, ((0, 0), (-3, 22), (-2, 46), (2, 60)), 2.0, 14.0, 13.0, 0.55)
    # half open
    frond(-8, -74, ((0, 0), (-4, 28), (-5, 58), (0, 88), (9, 108)), 1.7, 12.0, 23.0, 0.3)
    # spread
    frond(58, -74, ((0, 0), (-5, 30), (-6, 64), (0, 100), (10, 134), (24, 164)), 0, 0, 36.0, 0.18)
    base = None
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneCurlAtATime": (one_curl_at_a_time, "How a fern unrolls in four steps: a tight fist, a crook, half open, and the whole frond spread.", "It has done this for three hundred million springs and still will not be hurried. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
