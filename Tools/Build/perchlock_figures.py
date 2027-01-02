#!/usr/bin/env python3
"""One bird twice on a branch: standing with its toes open, and squatting asleep with its toes shut tight."""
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



def squats_to_hold_on():
    """Why a sleeping bird does not fall off its branch, the same bird twice side on: at the left standing tall on a straight leg, one cord slack down the back of the leg and its toes lying open along the branch; at the right squatting asleep with its bill in its back, the leg folded, the cord pulled tight round the bend of the ankle and the toes shut down over the branch."""
    f = Figure()
    A = [(-22, 8), (-30, 22), (-28, 40), (-18, 54), (-14, 66), (-20, 72), (-30, 74), (-20, 79), (-12, 86), (2, 87), (10, 78), (11, 64), (17, 48), (22, 28), (32, 4), (38, -14), (28, -12), (14, 0), (-4, 2)]
    shape(f, A, -52, 14, 1.0, "bird awake", 2.0, 4.6, holes=((-6, 78, 3.8),))
    f.plate(at(-58, 92, 1), NEAR, UP, (2.8, 6.0, 2.8), "eye")
    B = [(-26, 2), (-34, 14), (-34, 28), (-30, 42), (-30, 54), (-22, 64), (-8, 67), (4, 62), (9, 52), (12, 44), (24, 38), (38, 22), (50, 2), (56, -14), (44, -12), (26, -4), (0, -4)]
    shape(f, B, 44, -22, 1.0, "bird asleep", 2.0, 4.6, holes=((-20, 53, 2.6), (-15, 50, 2.6), (-10, 53, 2.6)))
    chain(f, ((48, 32, 5), (60, 29, 5), (70, 22, 5)), 8.0, 3.6, "bill in its back feathers", 6.0, step=4.8)
    for y in (-88, -98):
        chain(f, [(x, y, 0) for x in range(-108, 109, 24)], 8.6, 8.6, "branch", 14.0, step=6.4)
    chain(f, ((-54, 10, 0), (-58, -28, 0), (-52, -74, 0)), 5.6, 4.6, "straight leg", 7.0, step=5.4)
    chain(f, ((-44, 8, 0), (-48, -28, 0), (-42, -70, 0)), 2.0, 2.0, "slack cord", 3.0, step=5.0)
    for x0, x1 in ((-56, -82), (-48, -22)):
        chain(f, ((x0, -78, 0), ((x0 + x1) / 2, -75, 0), (x1, -80, 0)), 4.8, 3.4, "open toe", 7.0, step=5.0)
    chain(f, ((40, -28, 0), (32, -40, 0), (62, -53, 0), (48, -74, 0)), 5.6, 4.6, "folded leg", 7.0, step=5.0)
    chain(f, ((52, -28, 0), (61, -41, 0), (71, -53, 0), (58, -73, 0)), 2.0, 2.0, "tight cord", 3.0, step=4.8)
    chain(f, ((34, -79, 9), (48, -78, 9), (62, -79, 9)), 4.8, 4.8, "foot", 6.0, step=5.0)
    for x in (32, 41, 55, 64):
        chain(f, ((x, -82, 12), (x - 1, -94, 13), (x, -108, 9)), 5.0, 3.0, "shut toe", 5.0, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SquatsToHoldOn": (squats_to_hold_on, "One bird twice on a branch: standing with its toes open, and squatting asleep with its toes shut tight.", "Its own weight does the holding. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
