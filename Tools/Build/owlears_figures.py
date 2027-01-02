#!/usr/bin/env python3
"""A barn owl's face and a mouse in the grass: one of the owl's ears sits higher than the other, so a squeak reaches them at different moments."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def one_ear_higher():
    """How a barn owl finds a mouse in the dark by ear: above, the owl's bare head from in front, a heart-shaped face as a thick edge, two dark eyes, a long bill between them, and a slit of an ear beside each eye, the one at the left set high and the one at the right set low; far below at the lower right a mouse in the grass, side on, long tail behind it, squeaking; from its mouth sound goes up in wide curved bands, and two straight lines run from the mouse to the two ears, the one to the near low ear short and the one to the far high ear longer."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 8 + RIGHT * -4, *a, **k)
    cx, cy = -14, 52
    H = [(0, 26), (13, 38), (30, 41), (45, 32), (52, 14), (48, -8), (36, -26), (18, -39), (0, -45)]
    H = H + [(-x, y) for x, y in H[-2:0:-1]]
    rim(f, [(cx + x, cy + y) for x, y in H], "heart-shaped face", 6.4, 12.0, step=5.6)
    for s in (-1, 1):
        ringof(f, cx + s * 19, cy + 9, 8.4, "eye", 4.0, 8.0, 4.4)
        f.plate(at(cx + s * 19, cy + 9, 3), NEAR, UP, (5.0, 6.0, 5.0), "pupil")
    chain(f, ((cx, cy + 6, 4), (cx, cy - 6, 6), (cx, cy - 18, 6), (cx, cy - 25, 4)), 6.4, 2.6, "bill", 6.0, step=4.8)
    # the ears: slits, one high one low
    for x, y in ((cx - 37, cy + 17), (cx + 31, cy - 12)):
        rim(f, [(x - 3.6, y - 9), (x - 4.6, y), (x - 3.6, y + 9), (x + 3.6, y + 9), (x + 4.6, y), (x + 3.6, y - 9)], "slit of an ear", 3.0, 9.0, z=3, step=4.4)
    # mouse, facing left
    mx, my = 58, -78
    M = [(-26, -4), (-18, 3), (-10, 7), (2, 12), (15, 11), (24, 3), (25, -7), (14, -10), (-6, -9), (-20, -8)]
    rim(f, [(mx + x, my + y) for x, y in M], "mouse", 4.2, 9.0, step=4.8)
    ringof(f, mx - 7, my + 12, 5.2, "ear of the mouse", 3.2, 4.0, 4.0)
    f.plate(at(mx - 14, my - 1, 0), NEAR, UP, (3.4, 5.0, 3.4), "eye of the mouse")
    chain(f, ((mx + 27, my - 7, 0), (mx + 37, my - 2, 0), (mx + 44, my + 8, 0), (mx + 43, my + 19, 0)), 3.0, 1.8, "tail", 3.0, step=4.8)
    chain(f, [(x, my - 15, 0) for x in range(-60, 107, 6)], 4.4, 4.4, "ground", 14.0, step=5.6)
    for i, x in enumerate((-56, -44, -30, -14, 0, 94, 103)):
        h = 14 + 6 * ((i * 2) % 3)
        chain(f, ((x, my - 11, 0), (x + 2, my - 11 + h * 0.6, 0), (x + 6 * (-1) ** i, my - 11 + h, 0)), 2.8, 1.2, "grass", 2.6, step=4.6)
    # the sound
    sx, sy = mx - 27, my + 4
    for r in (16, 30, 44):
        A = [(sx + r * math.cos(a), sy + r * math.sin(a), 0) for a in np.linspace(1.62, 2.72, 3 + r // 6)]
        chain(f, A, 3.0, 3.0, "sound", 4.0, step=4.8)
    chain(f, ((sx + 2, sy + 22, 6), (cx + 33, cy - 25, 6)), 2.0, 2.0, "way to the low ear", 2.6, step=4.8)
    chain(f, ((sx - 14, sy + 20, -6), (cx - 36, cy + 4, -6)), 2.0, 2.0, "way to the high ear", 2.6, step=4.8)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneEarHigher": (one_ear_higher, "A barn owl's face and a mouse in the grass: one of the owl's ears sits higher than the other, so a squeak reaches them at different moments.", "Crooked on purpose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
