#!/usr/bin/env python3
"""A cat's face at night with shining eyes, and one eye cut open: a mirror behind the lining sends the light through twice."""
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



def second_chance_light():
    """Why a cat's eyes shine at night, in two parts: at the upper left the cat's face from in front, ears up, whiskers, two round eyes with short rays about them, a thin moon beside it; below, one eye cut open very large from the side, the clear bulge and the lens at the left, the thin lining all round the back, and behind the lining a second curved layer of bright square tiles, the mirror; an arrow of light comes in through the lens to the mirror and another goes back out the way it came."""
    f = Figure()
    X, Y = -30, 54
    C = [(-26, -8), (-28, 10), (-26, 38), (-12, 22), (12, 22), (26, 38), (28, 10), (26, -8), (12, -22), (-12, -22)]
    rim(f, [(X + x, Y + y) for x, y in C], "cat's face", 4.4, 9.0, step=4.8)
    for s in (-1, 1):
        for i in range(10):
            a = TAU * i / 10
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(X + 12 * s, Y + 4, 3) + d * 5.4, NEAR, np.cross(d, NEAR), (3.0, 4.0, 3.2), "shining eye")
        f.plate(at(X + 12 * s, Y + 4, 3), NEAR, UP, (4.0, 4.0, 4.0), "shining eye")
        for g in (-5, 0, 5):
            chain(f, ((X + 13 * s, Y - 11 + 0.3 * g, 3), (X + 42 * s, Y - 12 + g, 5)), 1.4, 1.2, "whisker", 2.0, step=6.0)
    f.plate(at(X, Y - 8, 4), NEAR, UP, (6.0, 4.0, 4.0), "nose")
    for s in (-1, 1):
        chain(f, ((X, Y - 11, 4), (X + 6 * s, Y - 15, 4)), 1.8, 1.8, "mouth", 2.4, step=3.4)
    for i in range(11):
        g = 1.9 + 3.4 * i / 10
        w = 7.0 * math.sin(math.pi * (i + 0.6) / 11.2) + 1.6
        d = RIGHT * math.cos(g) + UP * math.sin(g)
        f.plate(at(38, 60) + d * (18 - w / 2), NEAR, np.cross(d, NEAR), (w, 5.0, 5.8), "thin moon")
    # the eye cut open, looking left
    cx, cy, R = 14, -46, 54.0
    def arc(r, a0, a1, w, th, part, z=0.0, step=5.4):
        n = max(2, round(abs(a1 - a0) * r / step))
        for i in range(n):
            a = a0 + (a1 - a0) * (i + 0.5) / n
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(cx, cy, z) + d * r, NEAR, np.cross(d, NEAR), (w, th, abs(a1 - a0) * r / n * 0.93), part)
    arc(R, -2.62, 2.62, 5.0, 13.0, "white of the eye")
    chain(f, [(cx - 47 - 20 * math.sin(math.pi * q / 8), cy + 27 * math.cos(math.pi * q / 8), 0) for q in range(9)], 3.4, 3.4, "clear bulge", 12.0, step=5.0)
    rim(f, [(cx - 30 + 12 * math.cos(TAU * q / 14), cy + 22 * math.sin(TAU * q / 14)) for q in range(14)], "lens", 4.4, 11.0, step=4.8)
    for s in (-1, 1):
        chain(f, ((cx - 44, cy + s * 27, 1), (cx - 45, cy + s * 13, 1)), 3.8, 3.4, "iris", 9.0, step=4.6)
    arc(33.0, -1.7, 1.7, 2.2, 10.0, "lining", step=4.6)
    arc(42.5, -1.35, 1.35, 7.0, 7.0, "mirror", step=7.6)
    arrow(f, (cx - 98, cy + 9, 4), (cx + 24, cy + 6, 4), 3.4, "light coming in")
    arrow(f, (cx + 24, cy - 6, 4), (cx - 98, cy - 9, 4), 3.4, "light going back")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SecondChanceLight": (second_chance_light, "A cat's face at night with shining eyes, and one eye cut open: a mirror behind the lining sends the light through twice.", "What it misses going in it catches coming out. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
