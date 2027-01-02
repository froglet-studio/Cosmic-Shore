#!/usr/bin/env python3
"""How a flying fish escapes: a dash under the sea, a run along its top on the tail alone, and a glide on four spread fins."""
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


def small(f, ox, oy, a, k, wings):
    """A flying fish side on facing right, turned by a degrees; its fins folded, half open or spread."""
    t = math.radians(a)
    R = lambda x, y: (ox + k * (x * math.cos(t) - y * math.sin(t)), oy + k * (x * math.sin(t) + y * math.cos(t)))
    D = lambda q: RIGHT * math.cos(t + math.radians(q)) + UP * math.sin(t + math.radians(q))
    B = [(34, 1), (28, 6), (14, 9), (-6, 8), (-26, 3), (-36, 2), (-36, -2), (-26, -4), (-6, -7), (14, -8), (28, -5)]
    e = R(24.5, 1.8)
    beast(f, 0, 0, [R(x, y) for x, y in B], "flying fish", e, 3.0, 3.2, 1.0)
    for x, y, L in ((-46, 8, 20), (-49, -11, 28)):
        p, q = R(-35, 0), R(-35 + (x + 35) * L / 16, y * L / 16)
        chain(f, ((p[0], p[1], 0), (q[0], q[1], 0)), 4.4, 2.4, "tail", 3.0, step=4.4)
    if wings == 0:
        for i in range(5):
            p = R(6 - 6 * i, 0.5)
            f.plate(at(p[0], p[1], 6), NEAR, D(178), (3.6, 2.6, 6.0), "folded fin")
        return
    for s, n, L in ((1, 8, 44), (-1, 5, 25)):
        for i in range(n):
            q = i / (n - 1)
            ang = (62 + 84 * q) if s > 0 else (-116 - 40 * q)
            x0 = (16 - 9 * q) if s > 0 else (-14 - 5 * q)
            p = R(x0, 6.5 * s)
            r = L * wings * (1 - 0.42 * q)
            g = at(p[0], p[1], 2) + D(ang) * r * k
            c = max(2, round(r * k / 6))
            for m in range(c):
                f.plate(at(p[0], p[1], 2) + (g - at(p[0], p[1], 2)) * ((m + 0.5) / c), NEAR, D(ang), (2.4 + 3.4 * (m + 1) / c, 2.6, r * k / c * 0.92), "fin spread like a wing")


def leaves_the_sea_briefly():
    """How a flying fish escapes, caught three times over one wavy line of the sea's top: at the lower left a big hunting fish with its mouth open; in front of it a flying fish swimming fast with its fins folded; next the same fish climbing out at a slant, its fins half open and only the long lower half of its tail still beating in the water, with rings and splashes; and at the upper right gliding clear of the sea with four fins spread like wings."""
    f = Figure()
    for i in range(37):
        x = -101 + 5.6 * i
        f.plate(at(x, -8 + 2.6 * math.sin(i * 0.8)), NEAR, W.unit(RIGHT + UP * 0.33 * math.cos(i * 0.8)), (4.4, 15.0, 5.5), "top of the sea")
    B = [(52, 12), (40, 18), (20, 25), (-6, 25), (-32, 15), (-52, 5), (-52, -3), (-32, -11), (-6, -19), (20, -18), (38, -11), (50, -6), (36, 2)]
    beast(f, -40, -58, B, "hunting fish", (30, 12), 4.6, 3.8, 1.0)
    for a, L in ((128, 28), (232, 28)):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        chain(f, ((-91, -57, 0), (-91 + d[0] * L * 0.6, -57 + d[1] * L, 0)), 7.0, 3.0, "tail of the hunter", 4.0, step=5.0)
    for x, y, a, L in ((-38, -30, 112, 18), (-52, -80, 248, 16), (-24, -66, 215, 20)):
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        chain(f, ((x, y, 6), (x + d[0] * L, y + d[1] * L, 6)), 7.0, 3.0, "fin of the hunter", 3.4, step=5.0)
    for i in range(6):
        f.plate(at(-46 - 5.4 * i, -34 - 2.0 * i), NEAR, W.unit(UP - RIGHT * 0.7), (3.0, 3.0, 5.0), "small fin")
    small(f, 58, -44, 14, 0.92, 0)
    small(f, -36, 34, 24, 0.95, 0.62)
    for k, x in enumerate((-86, -74, -62)):
        for a in (60, 92, 124):
            d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            f.plate(at(x, -1) + d * (6 + 2 * k), NEAR, d, (2.4, 3.0, 6.0), "splash")
    small(f, 48, 66, 6, 1.0, 1.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeavesTheSeaBriefly": (leaves_the_sea_briefly, "How a flying fish escapes: a dash under the sea, a run along its top on the tail alone, and a glide on four spread fins.", "The best way out of trouble is up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
