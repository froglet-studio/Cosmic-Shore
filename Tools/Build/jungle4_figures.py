#!/usr/bin/env python3
"""Four from the rainforest: a toucan, a sloth, a jaguar and a tree frog."""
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


def never_gets_quiet(seed=0):
    """Four animals of the rainforest, two over two: a toucan on a branch with its huge bill; a sloth hanging under a branch by
    long claws; a jaguar walking, spots as dark holes in its side; and a tree frog spread on a leaf with round toes, seen from above."""
    f = Figure()
    # toucan
    ox, oy = -58.0, 30.0
    chain(f, ((ox - 40, oy + 6, 0), (ox, oy + 9, 0), (ox + 38, oy + 5, 0)), 6.0, 5.0, "branch", 6.0, step=6.0)
    beast(f, ox, oy, ((-16, 8), (-19, 28), (-13, 46), (-4, 60), (6, 65), (15, 60), (16, 50), (10, 42), (10, 24), (2, 11)), "upright body", (6, 56), 4.2, 3.5)
    shape(f, ((14, 50), (15, 62), (30, 65), (46, 58), (54, 45), (50, 42), (40, 48), (28, 50)), ox, oy, 1.0, "huge bill", 2.0, 3.4)
    for i in range(3):
        chain(f, ((ox - 14 + 3 * i, oy + 12, 2 * i), (ox - 22 + 4 * i, oy - 8, 2 * i), (ox - 25 + 4 * i, oy - 22, 2 * i)), 4.4, 4.4, "long tail", 3.0, step=5.0)
    for x in (-6, 3):
        chain(f, ((ox + x, oy + 12, 6), (ox + x + 3, oy + 7, 8)), 4.0, 4.0, "foot on the branch", 3.4, step=4.0)
    # sloth
    ox, oy = 56.0, 32.0
    chain(f, ((ox - 42, oy + 54, 0), (ox, oy + 58, 0), (ox + 44, oy + 53, 0)), 7.0, 6.0, "branch", 7.0, step=6.0)
    shape(f, ((-24, 12), (-28, 0), (-20, -12), (-2, -17), (14, -13), (20, -2), (16, 10), (0, 15), (-12, 15)), ox, oy + 10, 1.0, "hanging round body", 0.0, 3.6)
    shape(f, ((-12, -10), (-13, 4), (-6, 12), (7, 12), (14, 3), (12, -9), (0, -14)), ox + 31, oy + 15, 1.0, "round face", 6.0, 3.1, holes=((-5, 2, 4.4), (6, 2, 4.4), (0.5, -6, 3.4)))
    for s in (-5, 6):
        f.plate(at(ox + 31 + s, oy + 17, 8), NEAR, UP, (3.0, 4.0, 3.0), "eye")
    for x, u, z in ((-20, -30, 5), (-13, -16, -5), (8, 4, 6), (17, 17, -5)):
        chain(f, ((ox + x, oy + 20, z), (ox + 0.5 * (x + u) - 2, oy + 37, z), (ox + u, oy + 51, z)), 6.4, 4.4, "long arm", 4.4, step=5.0)
        for d in (-3, 1, 5):
            chain(f, ((ox + u + d, oy + 53, z + 2), (ox + u + d, oy + 65, z + 1)), 2.0, 1.6, "claw hooked over", 2.6, step=4.4)
    # jaguar
    ox, oy = -58.0, -80.0
    strip(f, ox, oy, "forest floor")
    legs(f, ox, oy, (-26, -17, 10, 18), 22, 6.4)
    spots = tuple((x, y, 3.9) for x, y in ((-26, 38), (-17, 32), (-8, 39), (1, 32), (9, 39), (-26, 28), (-8, 27), (16, 31)))
    shape(f, ((-34, 26), (-34, 40), (-22, 46), (2, 44), (16, 47), (24, 42), (22, 26), (6, 22), (-16, 22)), ox, oy, 1.0, "spotted side", 0.0, 2.9, holes=spots)
    beast(f, ox, oy, ((21, 34), (19, 48), (27, 58), (38, 57), (45, 50), (53, 44), (52, 36), (42, 32), (30, 31)), "heavy head", (38, 49), 4.4, 3.3, 5.0)
    for x in (25, 34):
        f.plate(at(ox + x, oy + 60, 6), NEAR, UP, (6.0, 3.0, 6.0), "round ear")
    chain(f, ((ox - 34, oy + 38, 0), (ox - 44, oy + 26, 0), (ox - 48, oy + 12, 0), (ox - 58, oy + 10, 0), (ox - 62, oy + 18, 0)), 5.0, 4.0, "long tail", 4.0, step=5.0)
    # tree frog
    ox, oy = 56.0, -52.0
    leaf = [(38 * math.cos(a), 46 * math.sin(a)) for a in [TAU * i / 30 for i in range(30)]]
    rim(f, [(ox + x, oy + y) for x, y in leaf], "edge of the leaf", w=3.4, thick=4.0, z=-8.0, step=5.6)
    shape(f, ((-10, -20), (-14, -4), (-12, 8), (-16, 16), (-8, 25), (8, 25), (16, 16), (12, 8), (14, -4), (10, -20), (0, -24)), ox, oy, 1.0, "body from above", 3.0, 3.4)
    for s in (-1, 1):
        orb(f, ox + 14 * s, oy + 19, 6, 6.4, "bulging eye", 4.0)
        for pts in (((8, 8), (26, 7), (27, 24)), ((6, -16), (26, -8), (22, -29))):
            chain(f, [(ox + s * x, oy + y, 4) for x, y in pts], 5.4, 3.8, "bent leg", 3.6, step=4.2)
            x, y = pts[-1]
            for d in (-1, 0, 1):
                a = math.radians((90 if y > 0 else -90) - 38 * d)
                chain(f, ((ox + s * x, oy + y, 4), (ox + s * x + 9 * math.cos(a), oy + y + 9 * math.sin(a), 5)), 2.0, 2.0, "toe", 2.2, step=4.0)
                f.plate(at(ox + s * x + 12 * math.cos(a), oy + y + 12 * math.sin(a), 6), NEAR, UP, (5.0, 3.0, 5.0), "round toe pad")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverGetsQuiet": (never_gets_quiet, "Four from the rainforest: a toucan, a sloth, a jaguar and a tree frog.", "The sloth is not the one making the noise. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
