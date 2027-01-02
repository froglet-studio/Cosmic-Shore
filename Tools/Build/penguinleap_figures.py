#!/usr/bin/env python3
"""How a penguin leaves the sea: it lets the air out of its feathers, shoots up in a sleeve of bubbles and lands on the ice."""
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


def bird(f, ox, oy, a, k, part):
    """A penguin side on, turned by a degrees from flying flat to the right: a long smooth body, a short beak, a flipper swept back and feet trailing."""
    t = math.radians(a)
    R = lambda x, y: (ox + k * (x * math.cos(t) - y * math.sin(t)), oy + k * (x * math.sin(t) + y * math.cos(t)))
    B = [(56, 0), (46, 3), (40, 8), (31, 9), (20, 11), (0, 14), (-20, 11), (-38, 4), (-48, 1), (-38, -4), (-20, -11), (0, -14), (18, -11), (30, -7), (40, -5), (46, -2)]
    beast(f, 0, 0, [R(x, y) for x, y in B], part, R(36, 3.4), 3.0, 3.2, 1.0)
    P = [R(x, y) for x, y in ((14, -4), (2, -14), (-12, -26), (-20, -30))]
    chain(f, [(x, y, 7) for x, y in P], 9.5 * k, 4.0 * k, "flipper", 3.4, step=4.4)
    P = [R(x, y) for x, y in ((10, 8), (0, 18), (-12, 25))]
    chain(f, [(x, y, -7) for x, y in P], 8.0 * k, 4.0 * k, "far flipper", 3.4, step=4.4)
    for y0 in (-3, 3):
        p, q = R(-44, y0), R(-56, y0 * 2)
        chain(f, ((p[0], p[1], 0), (q[0], q[1], 0)), 4.4 * k, 3.4 * k, "foot", 3.0, step=4.0)


def rides_its_own_bubbles():
    """How a penguin gets out of the sea: at the left the water cut open, one penguin shooting straight up through it inside a sleeve of bubbles that trail away below; above the top of the water a second one in the air, leaning over to the right with a splash under it; and at the right a tall shelf of ice with a third standing on it."""
    f = Figure()
    for i in range(20):
        x = -100 + 6.0 * i
        if abs(x + 46) < 10:
            continue
        f.plate(at(x, -2 + 1.6 * math.sin(i * 0.9)), NEAR, RIGHT, (4.4, 15.0, 5.8), "top of the sea")
    I = [(24, 38), (40, 42), (100, 42), (100, -96), (34, -96), (28, -70), (34, -44), (22, -20), (28, 8)]
    shape(f, I, 0, 0, 1.0, "ice", 5.0, 6.4)
    bird(f, -46, -44, 90, 0.82, "penguin going up")
    for i in range(34):
        q = i / 33
        s = 1 if i % 2 else -1
        x, y = -46 + s * (15 + 7 * q + 5 * math.sin(i * 2.1)), -20 - 82 * q
        r = 2.3 + 1.2 * (i % 3)
        if i % 4 == 0 and q > 0.55:
            x = -46 + 5 * math.sin(i)
        if r < 3:
            f.plate(at(x, y, 4 * math.sin(i * 1.3)), NEAR, UP, (3.2, 3.6, 3.2), "small bubble")
        else:
            rim(f, [(x + r * math.cos(TAU * j / 8), y + r * math.sin(TAU * j / 8)) for j in range(8)], "bubble", 1.9, 3.4, z=4 * math.sin(i * 1.3), step=2.4)
    bird(f, -22, 58, 34, 0.86, "penguin in the air")
    for a, L in ((112, 20), (98, 27), (82, 25), (66, 18), (130, 14), (50, 13)):
        d = RIGHT * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
        for m in range(3):
            f.plate(at(-46, 2, 2) + d * (5 + L * (m + 0.5) / 3), NEAR, d, (3.0 - 0.5 * m, 3.4, L / 3 * 0.8), "splash")
    # the one that is up
    ox, oy = 74, 45
    B = [(-9, 0), (-13, 12), (-13, 28), (-9, 38), (-7, 45), (-10, 49), (-20, 50), (-9, 54), (-3, 58), (5, 56), (8, 49), (8, 40), (12, 28), (12, 12), (9, 2), (15, -1), (4, 0)]
    beast(f, ox, oy, [(x, y) for x, y in B], "penguin on the ice", (-3, 51.5), 3.0, 3.2, 1.0)
    chain(f, ((ox + 1, oy + 37, 7), (ox + 6, oy + 24, 8), (ox + 7, oy + 11, 7)), 8.0, 4.0, "flipper", 3.4, step=4.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RidesItsOwnBubbles": (rides_its_own_bubbles, "How a penguin leaves the sea: it lets the air out of its feathers, shoots up in a sleeve of bubbles and lands on the ice.", "No ladder, no steps, no hands. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
