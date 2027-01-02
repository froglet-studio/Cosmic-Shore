#!/usr/bin/env python3
"""An ant carrying a stick insect's egg by its knob, the nest below with eggs in it, one hatching, and the young stick insect walking off."""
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



def carried_indoors():
    """How a stick insect gets its eggs looked after: on the ground at the left an ant side on, facing right, holding up an egg by the fatty knob on its lid; in the middle the way down into the nest; below, a round room in the soil with two eggs that still have their knobs and one with its lid off and a young stick insect climbing out of it; above at the right a young stick insect walking away, thin as a twig on long legs."""
    f = Figure()

    def egg(x, y, a, lid=True):
        u, v = np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))
        P = [np.array((x, y)) + u * 11 * math.cos(t) + v * 7.6 * math.sin(t) for t in np.linspace(0.62, TAU - 0.62, 11)]
        rim(f, [(float(p[0]), float(p[1])) for p in P], "egg", 3.4, 8.0, step=4.4, closed=False)
        if lid:
            p, q = np.array((x, y)) + u * 11, np.array((x, y)) + u * 17
            f.plate(at(p[0], p[1], 0), NEAR, RIGHT * v[0] + UP * v[1], (3.0, 6.0, 9.0), "lid of the egg")
            f.plate(at(q[0], q[1], 0), NEAR, RIGHT * v[0] + UP * v[1], (5.4, 6.0, 5.4), "fatty knob")

    for s in (-1, 1):
        chain(f, ((s * 94, 0, 0), (s * 50, 1, 0), (s * 13, 0, 0)), 5.0, 5.0, "ground", 12.0, step=5.8)
        chain(f, ((s * 11, -6, 0), (s * 10, -18, 0)), 4.0, 4.0, "way down", 12.0, step=5.4)
    cy, R = -64, 44
    chain(f, [(R * 1.25 * math.cos(a), cy + R * math.sin(a), 0) for a in np.linspace(math.pi / 2 + 0.22, math.pi * 2.5 - 0.22, 34)], 4.4, 4.4, "wall of the nest", 12.0, step=6.0)
    egg(-33, -78, 1.9)
    egg(-14, -88, 1.3)
    egg(17, -86, 1.45, lid=False)
    f.plate(at(36, -92, 0), NEAR, RIGHT, (3.0, 6.0, 9.0), "lid of the egg")
    chain(f, ((19, -78, 0), (20, -62, 0), (16, -46, 0), (10, -36, 0)), 3.4, 3.0, "young stick insect", 4.0, step=4.8)
    for (x0, y0), (x1, y1), (x2, y2) in (((20, -64), (32, -60), (40, -66)), ((20, -64), (8, -60), (0, -66)), ((17, -50), (30, -46), (38, -50)), ((17, -50), (4, -48), (-4, -54))):
        chain(f, ((x0, y0, 2), (x1, y1, 2), (x2, y2, 2)), 2.0, 2.0, "leg of the young one", 3.0, step=4.4)
    # the ant, facing right
    gx, gy = -74, 24
    for pts, name in (([(-15, 0), (-8, 8), (2, 9), (11, 4), (13, -1), (6, -7), (-6, -8)], "belly of the ant"), ([(17, 0), (23, 5), (32, 5), (37, 1), (32, -4), (22, -4)], "chest of the ant"), ([(40, 3), (44, 11), (52, 12), (57, 6), (53, 0), (45, -2)], "head of the ant")):
        shape(f, pts, gx, gy, 1.0, name, 1.6, 4.2)
    for x0, x1, x2 in ((22, 10, 0), (27, 24, 20), (32, 41, 45)):
        chain(f, ((gx + x0, gy - 4, 2), (gx + x1, gy - 6, 3), (gx + x2, 5, 3)), 3.0, 2.4, "leg of the ant", 4.0, step=4.8)
    chain(f, ((gx + 51, gy + 13, 0), (gx + 53, gy + 25, 0), (gx + 64, gy + 30, 0)), 2.4, 2.0, "feeler", 3.0, step=4.6)
    egg(gx + 73, gy + 22, math.pi * 1.25)
    # the young one walking off, facing right
    chain(f, ((26, 22, 0), (48, 25, 0), (70, 30, 0), (84, 36, 0)), 3.8, 3.2, "young stick insect", 4.0, step=5.0)
    for x0, y0, x1, y1, x2 in ((36, 23, 26, 17, 21), (52, 25, 45, 16, 40), (56, 26, 63, 17, 68), (76, 32, 88, 24, 94)):
        chain(f, ((x0, y0, 2), (x1, y1, 2), (x2, 5, 2)), 2.2, 2.0, "leg of the young one", 3.0, step=4.8)
    for q in (0, 7):
        chain(f, ((85, 38, 0), (95, 46 + q, 0), (104, 50 + 2 * q, 0)), 2.0, 1.8, "feeler", 3.0, step=4.6)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CarriedIndoors": (carried_indoors, "An ant carrying a stick insect's egg by its knob, the nest below with eggs in it, one hatching, and the young stick insect walking off.", "Paid the carriers with the handle. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
