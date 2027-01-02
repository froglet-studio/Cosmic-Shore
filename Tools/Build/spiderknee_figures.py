#!/usr/bin/env python3
"""A living spider, a dead one with its legs folded, and a knee cut open: a muscle bends it, and only blood can push it straight."""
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



def pumps_its_legs_straight():
    """Why a dead spider curls up, in two parts: above, the same spider twice, at the left alive, seen from in front, a round body held up on eight long legs that arch out high to each side, at the right dead, on its back, all its legs folded in over its belly like a shut fist; below, in a round frame, one knee of a leg very large, cut open: two stiff tubes meeting in a bend, one muscle along the inner side that can only fold it, nothing on the outer side, and arrows of blood pressing along the tube to push it straight; two thin lines lead from the living spider's knee to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 12, *a, **k)
    ox, oy = -34, 50
    ringof(f, ox, oy, 10.5, "body of the spider", 5.0, 11.0, 4.8)
    for x in (-4, 4):
        f.plate(at(ox + x, oy + 2, 2), NEAR, UP, (3.8, 5.0, 3.8), "eye")
    for s in (-1, 1):
        for i, (h, w) in enumerate(((36, 42), (29, 35), (21, 28), (13, 22))):
            chain(f, ((ox + 12 * s, oy + 5 - 3 * i, 6 - 4 * i), (ox + (12 + (w - 12) * 0.45) * s, oy + h * 0.86, 6 - 4 * i), (ox + (w - 4) * s, oy + h * 0.72, 6 - 4 * i), (ox + (w + 5) * s, oy - 24, 6 - 4 * i)), 3.6, 1.8, "leg", 3.6, step=4.8)
    qx = 56
    ringof(f, qx, oy - 12, 10.5, "body of the dead spider", 5.0, 11.0, 4.8)
    for s in (-1, 1):
        for i, (h, w) in enumerate(((22, 21), (18, 15), (13, 9), (24, 26))):
            chain(f, ((qx + 9 * s, oy - 4, 6 - 4 * i), (qx + w * s, oy + h * 0.62, 6 - 4 * i), (qx + (w - 5) * s, oy + h, 6 - 4 * i), (qx + 2.5 * s, oy + h * 0.55 + 3, 6 - 4 * i)), 3.6, 1.8, "folded leg", 3.6, step=4.6)
    chain(f, ((-90, oy - 27, 0), (90, oy - 27, 0)), 4.4, 4.4, "ground", 13.0, step=5.6)
    cx, cy, R = 0, -72, 55
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((-32, oy - 34, 2), (cx - 34, cy + 50, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((26, oy - 34, 2), (cx + 32, cy + 50, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    # the knee: outer wall in one arch, inner wall broken by a soft fold
    chain(f, [(cx + x, cy + y, 0) for x, y in ((-49, -16), (-39, 6), (-26, 29), (-11, 40), (11, 40), (26, 29), (39, 6), (49, -16))], 6.0, 6.0, "stiff wall of the leg", 12.0, step=5.4)
    chain(f, [(cx + x, cy + y, 0) for x, y in ((-21, -45), (-13, -27), (-6, -14))], 6.0, 6.0, "stiff wall of the leg", 12.0, step=5.4)
    chain(f, [(cx + x, cy + y, 0) for x, y in ((21, -45), (13, -27), (6, -14))], 6.0, 6.0, "stiff wall of the leg", 12.0, step=5.4)
    chain(f, [(cx + x, cy + y, 0) for x, y in ((-5, -11), (0, -7), (5, -11))], 2.8, 2.8, "soft fold", 9.0, step=4.4)
    # the muscle on the inner side
    chain(f, [(cx + x, cy + y, 0) for x, y in ((-31, -30), (-22, -12), (-11, 1), (3, 1), (13, -12))], 4.4, 3.4, "muscle", 7.0, step=4.8)
    # blood pressing out along the tube
    arrow(f, (cx - 28, cy + 5, 0), (cx - 13, cy + 26, 0), 3.6)
    arrow(f, (cx + 12, cy + 23, 0), (cx + 29, cy - 5, 0), 3.6)
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PumpsItsLegsStraight": (pumps_its_legs_straight, "A living spider, a dead one with its legs folded, and a knee cut open: a muscle bends it, and only blood can push it straight.", "No pump, no legs. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
