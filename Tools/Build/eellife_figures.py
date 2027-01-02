#!/usr/bin/env python3
"""The four ages of an eel: a larva like a willow leaf, a glass eel, a river eel, and a silver eel bound for the sea."""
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

def four_coats_one_swim():
    """The four ages of an eel, from the sea at the bottom to the river at the top: a see-through larva flat as a willow leaf with a tiny head; a glass eel, a thin thread that is only an edge and a backbone; a thick river eel lying in a wide bend,
    with a long low fin all the way round its tail; and at the left the grown silver eel with a great eye, heading back down to the sea. Arrows run round them."""
    f = Figure()
    def eel(P, w0, wm, part, m=None, fin=True, eye=3.0):
        m = m or 34
        Q = []
        for i in range(m + 1):
            q = i / m * (len(P) - 1)
            k = min(len(P) - 2, int(q)); u = q - k
            a, b, c, d = P[max(0, k - 1)], P[k], P[k + 1], P[min(len(P) - 1, k + 2)]
            Q.append(tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * u + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * u * u + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * u ** 3) for j in (0, 1)))
        for i in range(m):
            (x0, y0), (x1, y1) = Q[i], Q[i + 1]
            L = math.hypot(x1 - x0, y1 - y0); q = (i + 0.5) / m
            w = w0 * (0.45 + 0.55 * min(1, q * 14)) + (wm - w0) * min(1, q * 5) if q < 0.4 else wm * (1 - 0.93 * ((q - 0.4) / 0.6) ** 1.3)
            d = RIGHT * ((x1 - x0) / L) + UP * ((y1 - y0) / L); n = np.cross(d, NEAR)
            c = at((x0 + x1) / 2, (y0 + y1) / 2)
            if i == 2:
                for s in (-1, 1):
                    f.plate(c + n * s * (w / 2 - 0.6), NEAR, d, (w * 0.3, 6.0, L * 0.95), part)
                f.plate(c, NEAR, d, (1.6, 6.0, 1.6), "eye")
            else:
                f.plate(c, NEAR, d, (w, 6.0, L * 0.95), part)
            if i in (7, 8):
                f.plate(c + n * (w / 2 + 1.6 - (i - 7)) , NEAR, W.unit(d * 0.8 + n), (3.4, 3.0, 7.0), "breast fin")
            if fin and q > 0.34:
                for s in (-1, 1):
                    f.plate(c + n * s * (w / 2 + 2.0), NEAR, d, (2.8, 2.6, L * 0.92), "long low fin")
        return Q
    # larva, a leaf
    ox, oy = -52.0, -74.0
    L = [(-38, 0), (-31, 5), (-18, 12), (0, 15), (18, 12), (32, 5), (41, 0), (32, -5), (18, -12), (0, -15), (-18, -12), (-31, -5)]
    rim(f, [(x + ox, y + oy) for x, y in L], "edge of the leaf", 2.8, 4.0, step=4.8)
    for i in range(14):
        x = -26 + 4.4 * i
        f.plate(at(ox + x, oy), NEAR, RIGHT, (1.8, 2.6, 3.8), "backbone")
        h = 12.0 * (1 - (x / 40.0) ** 2)
        for s in (-1, 1):
            f.plate(at(ox + x - 1.8, oy + s * h * 0.5), NEAR, W.unit(UP * s - RIGHT * 0.5), (1.3, 2.0, h * 0.72), "muscle seen through it")
    orb(f, ox - 42.5, oy, 0, 4.2, "tiny head", 3.0)
    # glass eel
    P = [(28, -62), (40, -58), (52, -64), (64, -72), (76, -68), (88, -60)]
    for s in (-1, 1):
        chain(f, [(x, y + 3.4 * s * (1 - (i / 5) ** 3), 0) for i, (x, y) in enumerate(P)], 1.8, 1.4, "clear edge", 3.0, step=4.4)
    chain(f, [(x, y, 0) for x, y in P], 1.2, 1.0, "thread of a backbone", 2.0, step=4.4)
    orb(f, 25, -62, 0, 3.8, "glass head", 3.0)
    # river eel
    eel([(20, 40), (34, 50), (52, 44), (60, 26), (74, 10), (92, 18), (96, 36)], 9.5, 12.0, "river eel")
    # silver eel
    eel([(-32, 6), (-42, 22), (-60, 28), (-76, 40), (-72, 60), (-54, 70), (-36, 66)], 10.5, 13.5, "silver eel")
    arrow(f, (-6, -76, 0), (16, -70, 0), 3.4)
    arrow(f, (74, -44, 0), (78, -14, 0), 3.4)
    arrow(f, (14, 62, 0), (-18, 66, 0), 3.4)
    arrow(f, (-46, -8, 0), (-52, -46, 0), 3.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourCoatsOneSwim": (four_coats_one_swim, "The four ages of an eel: a larva like a willow leaf, a glass eel, a river eel, and a silver eel bound for the sea.", "People ate them for ages before anyone knew where they came from. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
