#!/usr/bin/env python3
"""How a wasp makes paper: it scrapes dry wood, chews it to a ball, and lays the first six-sided cells under a twig."""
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


def wasp(f, ox, oy, a, k):
    """A wasp side on, facing right, turned by a degrees: head with a feeler, chest, thread of a waist, striped pointed tail, two narrow wings."""
    t = math.radians(a)
    R = lambda x, y, z=0: (ox + k * (x * math.cos(t) - y * math.sin(t)), oy + k * (x * math.sin(t) + y * math.cos(t)), z)
    D = lambda q: RIGHT * math.cos(t + math.radians(q)) + UP * math.sin(t + math.radians(q))
    H = [(22 + 7 * math.cos(TAU * i / 11), 1 + 8.4 * math.sin(TAU * i / 11)) for i in range(11)]
    e = R(23, 3)
    beast(f, 0, 0, [R(x, y)[:2] for x, y in H], "head", (e[0], e[1]), 2.4, 2.6, 1.0)
    shape(f, [R(6 + 9.6 * math.cos(TAU * i / 13), 2 + 9.0 * math.sin(TAU * i / 13))[:2] for i in range(13)], 0, 0, 1.0, "chest", 2.0, 2.8)
    chain(f, (R(-4, 1), R(-12, -1)), 2.4, 2.4, "thread of a waist", 3.0, step=3.0)
    for i, w in enumerate((6.0, 11.0, 13.0, 12.5, 10.5, 7.5, 4.0)):
        p = R(-15 - 5.2 * i, -2 - 0.9 * i)
        f.plate(at(*p), NEAR, D(6), (w * k, 8.0, 3.9 * k), "striped tail")
    chain(f, (R(-50, -8), R(-57, -9.5)), 1.8, 1.4, "sting", 2.0, step=3.0)
    for s, L in ((0, 38), (1, 28)):
        chain(f, (R(4, 10, 6 - 12 * s), R(4 - 0.6 * L, 18 + 3 * s, 6 - 12 * s), R(4 - L, 21 + 5 * s, 6 - 12 * s)), 4.4 * k, 6.6 * k, "wing", 2.4, step=4.6)
    chain(f, (R(26, 7), R(32, 15), R(40, 17)), 2.0, 1.6, "feeler", 2.4, step=3.8)
    for x, u, z in ((11, 8, 5), (6, 0, -5), (1, -9, 5)):
        chain(f, (R(x, -6, z), R(x + u, -13, z), R(x + u * 1.4, -22, z)), 2.4, 1.6, "leg", 2.8, step=3.8)


def chews_its_own_walls():
    """How a wasp makes paper, in three pictures: above, a wasp on a dead branch, facing right, head down, scraping it, with a row of curls peeled off the wood in front of it; at the lower left the wasp's face very large from in front, two bean-shaped eyes and strong jaws holding a round ball of pulp; at the lower right the first of the nest, a stalk under a twig opening into a cup of six-sided cells seen from below."""
    f = Figure()
    chain(f, ((-98, 32, 0), (-50, 34, 0), (0, 32, 0), (50, 35, 0), (96, 33, 0)), 11.0, 9.0, "dead branch", 13.0, step=6.0)
    chain(f, ((-70, 38, 0), (-84, 58, 0)), 6.0, 4.0, "stub of the branch", 6.0)
    wasp(f, -14, 62, -14, 1.12)
    for i in range(4):
        x = 28 + 12.5 * i
        P = [(x + (5.6 - 0.55 * j) * math.cos(0.75 * j - 1.4), 46 + (5.6 - 0.55 * j) * math.sin(0.75 * j - 1.4), 2) for j in range(9)]
        chain(f, P, 3.0, 2.4, "curl of wood", 6.0, step=2.8)
    # the face
    cx, cy = -54.0, -40.0
    F = [(0, 33), (17, 31), (30, 20), (32, 4), (23, -13), (11, -22), (0, -24), (-11, -22), (-23, -13), (-32, 4), (-30, 20), (-17, 31)]
    rim(f, [(cx + x, cy + y) for x, y in F], "face", 4.8, 9.0, step=5.0)
    for s in (-1, 1):
        E = [(9, 22), (17, 27), (25, 22), (27, 8), (23, -6), (14, -11), (11, -4), (16, 6), (11, 13)]
        shape(f, [(s * x, y) for x, y in E], cx, cy, 1.0, "bean-shaped eye", 1.0, 3.6)
        chain(f, ((cx + 6 * s, cy + 20, 4), (cx + 12 * s, cy + 40, 4), (cx + 26 * s, cy + 51, 4), (cx + 38 * s, cy + 47, 4)), 3.8, 2.8, "feeler", 3.6, step=4.4)
        chain(f, ((cx + 14 * s, cy - 22, 3), (cx + 19 * s, cy - 34, 3), (cx + 12 * s, cy - 47, 3)), 7.0, 4.0, "jaw", 6.0, step=4.0)
    shape(f, [(cx + 9.0 * math.cos(TAU * i / 11), cy - 35 + 9.0 * math.sin(TAU * i / 11)) for i in range(11)], 0, 0, 1.0, "ball of pulp", 3.0, 2.8)
    # the first cells
    X, Y = 50.0, -52.0
    chain(f, ((10, 6, 0), (50, 9, 0), (96, 4, 0)), 6.0, 4.0, "twig", 7.0)
    chain(f, ((X, 5, 0), (X, Y + 32, 0)), 4.4, 6.0, "stalk of the nest", 5.0, step=4.0)
    s = 10.4
    for q, r in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)):
        hx, hy = X + s * math.sqrt(3) * (q + r / 2), Y + s * 1.5 * r
        rim(f, [(hx + (s - 1.6) * math.cos(TAU * (k + 0.5) / 6), hy + (s - 1.6) * math.sin(TAU * (k + 0.5) / 6)) for k in range(6)], "six-sided cell", 3.0, 11.0, step=4.6)
    rim(f, [(X + 31 * math.cos(math.radians(200 - 22 * i)), Y + 3 + 29 * math.sin(math.radians(200 - 22 * i))) for i in range(11)], "paper cap", 4.0, 13.0, z=-3, step=5.0, closed=False)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ChewsItsOwnWalls": (chews_its_own_walls, "How a wasp makes paper: it scrapes dry wood, chews it to a ball, and lays the first six-sided cells under a twig.", "It had paper long before we did. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
