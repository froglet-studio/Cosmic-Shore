#!/usr/bin/env python3
"""A tree frog calling: the breath goes from the lung into the throat, which swells to a ball, mouth shut."""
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


def frog(f, ox, oy, sac):
    """A tree frog sitting side on, facing right, only its edge drawn, a lung inside, its throat flat or blown up to a ball of radius sac."""
    B = [(-34, 0), (-37, 10), (-28, 24), (-12, 35), (2, 42), (8, 50), (17, 52), (24, 46), (36, 40), (41, 33), (36, 28), (24, 26), (16, 18), (12, 6), (6, 0), (-12, -2)]
    rim(f, [(ox + x, oy + y) for x, y in B], "frog", 4.2, 8.0, step=4.8)
    orb_ring = [(ox + 15.5 + 5.0 * math.cos(TAU * i / 9), oy + 45 + 5.0 * math.sin(TAU * i / 9)) for i in range(9)]
    shape(f, orb_ring, 0, 0, 1.0, "eye", 4.0, 3.0)
    chain(f, ((ox + 39, oy + 34, 3), (ox + 26, oy + 34, 3)), 2.0, 2.0, "mouth, shut", 3.0, step=4.0)
    chain(f, ((ox - 30, oy + 9, 6), (ox - 7, oy + 8, 7), (ox - 24, oy - 1, 7), (ox - 10, oy - 5, 7)), 6.4, 4.0, "folded hind leg", 5.0, step=4.4)
    chain(f, ((ox + 11, oy + 14, 6), (ox + 17, oy + 4, 7), (ox + 18, oy - 4, 7)), 5.0, 3.6, "front leg", 4.4, step=4.2)
    for x in (-10, 19):
        for d in (-4, 0, 4):
            f.plate(at(ox + x + 4 + d, oy - 6, 7), NEAR, RIGHT, (3.0, 3.0, 3.0), "toe")


def one_breath_many_calls():
    """How a tree frog calls, in two pictures one over the other, the frog drawn as an edge with its mouth shut and its lung inside: above, the lung is big and full and the throat is flat; below, the lung is squeezed small, the air has gone forward by an arrow into the throat, blown up to a ball as big as its head, and rings of sound go out from it."""
    f = Figure()
    for x0, y0, part in ((-20, 26, 0), (-20, -66, 1)):
        frog(f, x0, y0, 0)
        for i in range(34):
            if i % 1 == 0:
                f.plate(at(-90 + 5.6 * i, y0 - 11 + math.sin(i)), NEAR, RIGHT, (4.4, 9.0, 5.4), "branch")
        if part == 0:
            shape(f, [(x0 - 9 + 17 * math.cos(TAU * i / 14), y0 + 24 + 8.6 * math.sin(TAU * i / 14)) for i in range(14)], 0, 0, 1.0, "full lung", 4.0, 3.4)
        else:
            shape(f, [(x0 - 14 + 9 * math.cos(TAU * i / 10), y0 + 25 + 5.6 * math.sin(TAU * i / 10)) for i in range(10)], 0, 0, 1.0, "empty lung", 3.0, 3.0)
            arrow(f, (x0 - 1, y0 + 20, 3), (x0 + 19, y0 + 20, 3), 3.0)
            cx, cy = x0 + 41, y0 + 15
            rim(f, [(cx + 18 * math.cos(TAU * i / 18), cy + 17 * math.sin(TAU * i / 18)) for i in range(18)], "blown up throat", 3.6, 12.0, step=4.6)
            for r in (30, 41, 52):
                Q = [(cx + r * math.cos(math.radians(g)), cy + r * math.sin(math.radians(g)), 0) for g in range(-20, 47, 11)]
                chain(f, Q, 2.6, 2.6, "ring of sound", 3.4, step=5.0)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneBreathManyCalls": (one_breath_many_calls, "A tree frog calling: the breath goes from the lung into the throat, which swells to a ball, mouth shut.", "It keeps the same air all night. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
