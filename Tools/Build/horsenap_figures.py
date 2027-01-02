#!/usr/bin/env python3
"""A horse asleep on its feet: its knees lock by themselves, and one hind hoof rests on its tip."""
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


def does_not_lie_down():
    """A horse asleep on its feet at night: the horse side on, facing right, its neck stretched low, eye shut to a line, ears fallen to the side, three legs straight and one hind leg bent so that only the tip of the hoof touches the ground; a tail hanging, grass underfoot, a thin moon and three stars over its back."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 26.0 + UP * 40.0, *a, **k)
    top = -72.0
    for i in range(34):
        x = -98 + 5.9 * i
        f.plate(at(x, top - 3 + 1.0 * math.sin(i)), NEAR, RIGHT, (6.0, 15.0, 5.7), "ground")
        if i % 2:
            for e in (-1, 1):
                f.plate(at(x + 2 * e, top + 4, 6 * e), NEAR, W.unit(UP + RIGHT * 0.3 * e), (1.8, 2.4, 8.0), "grass")
    ox, oy = -16.0, top
    B = [(-46, 58), (-49, 74), (-43, 88), (-28, 94), (-8, 90), (10, 90), (22, 95), (34, 96), (48, 90), (60, 80), (70, 68), (81, 54), (88, 42), (87, 33), (78, 30), (71, 35), (64, 40), (58, 50), (52, 60), (42, 66), (33, 62), (27, 53), (6, 48), (-16, 50), (-32, 54)]
    shape(f, B, ox, oy, 1.0, "horse", 1.0, 4.0, holes=((62, 66, 3.6), (67, 62, 3.6), (72, 61, 3.4)))
    chain(f, ((ox + 48, oy + 88, 5), (ox + 50, oy + 97, 7), (ox + 45, oy + 106, 8)), 7.0, 3.0, "ear", 4.0, step=4.0)
    for x, z in ((-36, -6), (13, 6), (24, -6)):
        chain(f, ((ox + x, oy + 54, z), (ox + x - (3 if x < 0 else 0), oy + 28, z), (ox + x, oy + 7, z)), 10.0 if x < 0 else 8.0, 5.0, "leg", 6.0, step=5.0)
        f.plate(at(ox + x + 1.5, oy + 3, z), NEAR, UP, (8.0, 9.0, 6.0), "hoof")
    chain(f, ((ox - 38, oy + 60, 8), (ox - 28, oy + 38, 9), (ox - 42, oy + 24, 9), (ox - 35, oy + 9, 9)), 12.0, 5.0, "bent hind leg", 6.0, step=5.0)
    f.plate(at(ox - 32, oy + 4, 9), NEAR, W.unit(UP - RIGHT * 0.9), (6.4, 8.0, 7.0), "tip of the hoof")
    for i in range(4):
        chain(f, ((ox - 47 - i, oy + 84 - 2 * i, 2 * i - 3), (ox - 56 - 1.6 * i, oy + 66, 2 * i - 3), (ox - 53 - 2.4 * i, oy + 28 + 3 * i, 2 * i - 3)), 3.4, 2.0, "tail", 3.0, step=5.4)
    for i in range(8):
        f.plate(at(ox + 24 + 4.0 * i, oy + 97 - 0.1 * i * i - 0.4 * i, -5), NEAR, W.unit(UP * 0.7 - RIGHT * 0.5), (3.4, 3.0, 11.0), "mane")
    M = [(cxy[0], cxy[1]) for cxy in [(20 * math.cos(math.radians(a)), 20 * math.sin(math.radians(a))) for a in range(60, 301, 24)]]
    M += [(7 + 15.6 * math.cos(math.radians(a)), 15.6 * math.sin(math.radians(a))) for a in range(282, 77, -24)]
    shape(f, M, -76, 52, 1.0, "thin moon", 2.0, 3.0)
    for x, y in ((-30, 48), (6, 52), (52, 38)):
        f.plate(at(x, y), NEAR, UP, (3.0, 2.6, 3.0), "star")
        for d, n in ((UP, 4.6), (-UP, 4.6), (RIGHT, 3.6), (-RIGHT, 3.6)):
            f.plate(at(x, y) + d * (2.0 + n / 2), NEAR, d, (1.7, 2.4, n), "star")
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "DoesNotLieDown": (does_not_lie_down, "A horse asleep on its feet: its knees lock by themselves, and one hind hoof rests on its tip.", "Shh. It is standing, not listening. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
