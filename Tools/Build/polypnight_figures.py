#!/usr/bin/env python3
"""One coral animal by day, shut in its cup, and by night, with its beaded arms spread for supper."""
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

def opens_after_dark():
    """One coral animal by day and by night, two cut open side by side on one floor of stone: at the left under a sun, drawn down into its cup, a low button with its arms folded away; at the right under a moon and stars, stretched up tall like a flower, its
    ring of beaded arms spread wide with small shrimps drifting among them, its mouth in the middle and the folds of its stomach showing below."""
    f = Figure()
    for i in range(34):
        f.plate(at(-94 + 5.7 * i, -78), NEAR, RIGHT, (7.0, 12.0, 5.4), "stone the coral built")
    for ox in (-48.0, 46.0):
        for s in (-1, 1):
            chain(f, ((ox + 32 * s, -72, 0), (ox + 30 * s, -56, 0), (ox + 34 * s, -40, 0)), 7.0, 6.0, "wall of the cup", 9.0, step=5.0)
        for i in range(-3, 4):
            f.plate(at(ox + 7.6 * i, -66 + 1.2 * abs(i)), NEAR, UP, (2.6, 8.0, 13.0 - abs(i)), "rib of the cup")
    # day
    ox = -48.0
    P = [(-27, -50), (-26, -38), (-17, -29), (-6, -27), (0, -31), (6, -27), (17, -29), (26, -38), (27, -50)]
    rim(f, [(ox + x, y) for x, y in P], "coral animal shut", 4.6, 7.0, step=4.8, closed=False)
    for i in range(-3, 4):
        orb(f, ox + 6.0 * i, -41 + 1.0 * abs(i), 0, 2.7, "arm folded in", 2.6)
    for i in range(12):
        a = TAU * i / 12
        f.plate(at(ox + 12 * math.cos(a), 48 + 12 * math.sin(a)), NEAR, UP * math.cos(a) - RIGHT * math.sin(a), (3.6, 5.0, 6.0), "sun")
        if i % 1 == 0:
            f.plate(at(ox + 23 * math.cos(a), 48 + 23 * math.sin(a)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (2.4, 3.0, 8.0), "ray of the sun")
    # night
    ox = 46.0
    for s in (-1, 1):
        chain(f, ((ox + 22 * s, -52, 0), (ox + 17 * s, -30, 0), (ox + 16 * s, -8, 0), (ox + 21 * s, 2, 0)), 4.6, 4.6, "stretched body", 7.0, step=4.8)
        chain(f, ((ox + 5 * s, 2, 0), (ox + 4.6 * s, -12, 0), (ox + 7 * s, -22, 0)), 2.8, 2.8, "throat", 5.0, step=4.4)
        for x in (6, 12):
            chain(f, ((ox + x * s, -28, 0), (ox + (x + 1.4) * s, -50, 0)), 2.0, 2.0, "fold of the stomach", 4.0, step=4.8)
    chain(f, ((ox - 20, 6, 0), (ox - 6, 9, 0)), 4.0, 4.0, "rim of the mouth", 7.0, step=4.6)
    chain(f, ((ox + 6, 9, 0), (ox + 20, 6, 0)), 4.0, 4.0, "rim of the mouth", 7.0, step=4.6)
    for k in range(10):
        q = k / 9
        a = math.radians(174 - 168 * q)
        x0, y0 = ox + 19 * (2 * q - 1), 9
        r = 31 + 5 * math.sin(math.pi * q)
        bend = 9 * (1 if q > 0.5 else -1)
        Q = [(x0 + r * t * math.cos(a) + bend * t * t * 0.5, y0 + r * t * math.sin(a) - 5 * t * t, 3 if k % 2 else -3) for t in (0, 0.35, 0.7, 1.0)]
        chain(f, Q, 3.4, 2.0, "arm", 3.4, step=4.4)
        orb(f, Q[-1][0], Q[-1][1], Q[-1][2], 2.8, "bead at the tip", 2.4)
    for x, y, g in ((-46, 26, 1), (40, 36, -1)):
        chain(f, ((ox + x, y, 2), (ox + x + 5 * g, y + 3, 2), (ox + x + 10 * g, y, 2), (ox + x + 12 * g, y - 5, 2)), 3.0, 1.6, "small shrimp", 3.0, step=3.6)
        for j in range(3):
            f.plate(at(ox + x + (2 + 3 * j) * g, y - 3, 2), NEAR, UP, (1.0, 1.6, 4.2), "leg of the shrimp")
    P = [(14 * math.cos(math.radians(d)), 14 * math.sin(math.radians(d))) for d in range(60, 301, 20)]
    P += [(5 + 11.5 * math.cos(math.radians(d)), 11.5 * math.sin(math.radians(d))) for d in range(280, 79, -20)]
    rim(f, [(ox + 4 + x, 66 + y) for x, y in P], "moon", 3.0, 5.0, step=4.4)
    for x, y in ((-28, 62), (32, 74), (-10, 80), (34, 56)):
        for a in range(4):
            a = math.pi / 4 + a * math.pi / 2
            f.plate(at(ox + x + 3.4 * math.cos(a), y + 3.4 * math.sin(a)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.7, 2.4, 5.4), "star")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OpensAfterDark": (opens_after_dark, "One coral animal by day, shut in its cup, and by night, with its beaded arms spread for supper.", "The reef is a restaurant, and it does not do lunch. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
