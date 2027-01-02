#!/usr/bin/env python3
"""Four baby birds: a bare nestling begging, a duckling on its first run, an owlet and an ostrich chick half out of its egg."""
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

def still_growing_into_it():
    """Four baby birds, two above two: a bare nestling with shut eyes and its beak wide open, begging in a cup of a nest; a duckling running on its first day, all down and flat bill;
    an owlet, a round ball of fluff with a flat face and great eyes; and an ostrich chick half out of its egg, long neck up."""
    f = Figure()
    def eye(x, y, r=3.2):
        f.plate(at(x, y, 2), NEAR, UP, (r, 3.0, r), "eye")
    # nestling in the nest
    ox, oy = -55.0, 46.0
    for j in range(4):
        w = 25 + 4.6 * j
        n = round(TAU * w / 11)
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox, oy - 34 + 6.4 * j) + o * w, W.unit(o - UP * 0.4), W.unit(np.cross(o, UP) + UP * (0.3 if (i + j) % 2 else -0.3)), (4.4, 4.4, 12.6), "nest of sticks")
    chain(f, ((ox - 2, oy - 16, 0), (ox - 4, oy - 4, 0), (ox - 3, oy + 8, 0)), 9.0, 8.0, "thin bare neck", 6.0, step=4.6)
    pts = [(-15, 12), (-18, 22), (-13, 32), (-4, 38), (6, 45), (15, 49), (16, 42), (11, 31), (6, 22), (17, 25), (30, 33), (35, 29), (27, 16), (12, 7), (-3, 5)]
    shape(f, pts, ox, oy, 1.0, "bare head, all mouth", 1.0, 3.0, holes=((-6, 26, 3.6),))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the head", 3.4, 6.0)
    f.plate(at(ox - 6, oy + 26, 2), NEAR, RIGHT, (1.8, 2.6, 6.0), "shut eye")
    chain(f, ((ox - 14, oy - 14, 8), (ox - 24, oy - 6, 8), (ox - 31, oy + 5, 8)), 5.0, 3.0, "stub of a wing", 3.6, step=4.6)
    # duckling
    ox, oy = 55.0, 46.0
    strip(f, ox, oy - 34, "ground", 88.0)
    pts = [(-30, -2), (-35, 8), (-24, 10), (-8, 11), (0, 15), (0, 28), (7, 37), (18, 37), (25, 29), (23, 17), (18, 8), (17, -6), (6, -17), (-14, -17)]
    shape(f, pts, ox, oy, 1.0, "downy body", 1.0, 3.4, holes=((14, 27, 3.8),))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the duckling", 3.4, 7.0)
    eye(ox + 14, oy + 27)
    chain(f, ((ox + 26, oy + 24, 0), (ox + 33, oy + 21, 0), (ox + 40, oy + 21, 0)), 6.0, 7.0, "flat bill", 3.6, step=4.2)
    chain(f, ((ox - 2, oy + 2, 9), (ox - 11, oy + 1, 9), (ox - 19, oy + 5, 9)), 8.0, 3.0, "wing the size of a leaf", 3.0, step=4.4)
    for a, b, z in ((-3, -14, 5), (6, 18, -4)):
        chain(f, ((ox + a, oy - 19, z), (ox + (a + b) / 2, oy - 27, z)), 4.0, 3.4, "leg", 4.0, step=4.2)
        chain(f, ((ox + (a + b) / 2, oy - 30, z), (ox + (a + b) / 2 + 10, oy - 29, z)), 5.0, 8.0, "webbed foot", 3.0, step=4.4)
    # owlet
    ox, oy = -55.0, -66.0
    chain(f, ((ox - 42, oy - 27, 0), (ox, oy - 25, 0), (ox + 42, oy - 27, 0)), 7.0, 6.0, "branch", 7.0, step=6.0)
    pts = [(-20, -16), (-26, -2), (-25, 10), (-20, 18), (-23, 28), (-17, 39), (0, 44), (17, 39), (23, 28), (20, 18), (25, 10), (26, -2), (20, -16), (0, -21)]
    shape(f, pts, ox, oy, 1.0, "ball of fluff", 1.0, 3.4, holes=((-9, 27, 6.6), (9, 27, 6.6)))
    for i in range(34):
        q = TAU * i / 34
        c, s = math.cos(q), math.sin(q)
        k = min(26 / max(abs(c), 1e-6), 33 / max(abs(s), 1e-6))
        r = 1 / math.sqrt((c / 27.0) ** 2 + (s / 33.0) ** 2)
        f.plate(at(ox + c * r, oy + 12 + s * r), NEAR, RIGHT * c + UP * s, (3.0, 5.0, 8.0), "fluff")
    for s in (-1, 1):
        f.plate(at(ox + s * 9, oy + 27, 2), NEAR, UP, (5.6, 3.0, 5.6), "great eye")
        f.plate(at(ox + s * 8, oy - 22, 8), NEAR, UP, (8.0, 5.0, 7.0), "foot")
    chain(f, ((ox, oy + 22, 7), (ox, oy + 15, 8)), 5.0, 2.6, "beak", 4.4, step=3.6)
    # ostrich chick half out of the egg
    ox, oy = 55.0, -76.0
    strip(f, ox, oy - 27, "sand", 88.0)
    for j in range(7):
        y = -20 + 6.4 * j
        w = 27 * math.sqrt(max(0.05, 1 - ((y - 4) / 29.0) ** 2))
        n = max(6, round(TAU * w / 7.4))
        for i in range(n):
            q = TAU * (i + 0.5 * (j % 2)) / n
            if j == 6 and i % 2:
                continue
            o = RIGHT * math.cos(q) + NEAR * math.sin(q)
            f.plate(at(ox - 4, oy + y) + o * w, W.unit(o + UP * (y - 4) / 40), UP, (TAU * w / n * 0.9, 3.0, 6.0), "egg shell")
    chain(f, ((ox - 2, oy + 24, 0), (ox + 3, oy + 34, 0), (ox + 1, oy + 48, 0)), 8.0, 6.0, "long neck", 6.0, step=4.8)
    pts = [(-9, 50), (-9, 60), (0, 66), (10, 64), (14, 57), (10, 49), (0, 46)]
    shape(f, pts, ox, oy, 1.0, "head", 1.0, 3.0, holes=((4, 58, 3.4),))
    rim(f, [(ox + x, oy + y) for x, y in pts], "edge of the head", 3.0, 6.0)
    eye(ox + 4, oy + 58)
    chain(f, ((ox + 15, oy + 56, 0), (ox + 25, oy + 53, 0)), 6.0, 3.6, "flat short beak", 3.6, step=4.2)
    beast(f, ox, oy, ((22, -18), (26, -6), (36, -2), (44, -10), (42, -20)), "piece of the shell", None, 2.0, 3.4, 3.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StillGrowingIntoIt": (still_growing_into_it, "Four baby birds: a bare nestling begging, a duckling on its first run, an owlet and an ostrich chick half out of its egg.", "The feet arrived first. The rest is on its way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
