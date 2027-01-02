#!/usr/bin/env python3
"""A dog's nose cut open: scent in at the front and up to curled scrolls of bone, breath out by the side."""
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


def reads_the_news():
    """How a dog smells, its head very large side on, facing right, drawn only as an edge with ear, eye and nose, the nose cut open: from a bone on the ground at the right a stream of small dots of scent comes in at the front of the nostril; inside, the air splits in two, one arrow running on low down toward the throat, the other rising to a crowd of thin curled scrolls of bone at the back, all lined; the breath goes out by the slit at the side of the nose, blown backward so it does not disturb the scent."""
    f = Figure()
    H = [(70, 6), (76, 14), (72, 24), (56, 26), (36, 30), (20, 40), (8, 56), (-14, 64), (-40, 60), (-58, 44), (-66, 18), (-70, -20), (-74, -58), (-34, -62), (-26, -38), (-8, -26), (20, -24), (48, -20), (64, -14), (60, -8), (40, -8), (62, -2)]
    rim(f, H, "head of the dog", 4.8, 10.0, step=5.4)
    E = [(-52, 50), (-66, 40), (-78, 14), (-80, -14), (-70, -30), (-56, -20), (-46, 8), (-40, 40)]
    shape(f, E, 0, 0, 1.0, "hanging ear", 4.0, 4.6)
    rim(f, [(-2 + 7.4 * math.cos(TAU * i / 11), 40 + 6.6 * math.sin(TAU * i / 11)) for i in range(11)], "eye", 3.0, 6.0, z=2, step=4.0)
    f.plate(at(-1, 40, 2), NEAR, UP, (5.0, 4.0, 5.0), "eye")
    shape(f, [(66, 8), (62, 20), (68, 28), (79, 24), (82, 14), (76, 5)], 0, 0, 1.0, "wet nose", 5.0, 3.2, holes=((74, 14, 2.6),))
    # scrolls
    for k, (x, y, r) in enumerate(((-24, 24, 9), (-6, 20, 8.6), (11, 16, 7.8), (-30, 4, 8), (-12, 2, 7.6))):
        Q = [(x + (r - 0.62 * i) * math.cos(0.85 * i + k), y + (r - 0.62 * i) * math.sin(0.85 * i + k), 0) for i in range(12)]
        chain(f, Q, 2.6, 2.0, "scroll of thin bone", 6.0, step=3.4)
    chain(f, ((60, 12, 3), (42, 13, 3), (27, 12, 3)), 2.8, 2.8, "scent going in", 3.4, step=5.0)
    chain(f, ((34, 7, 3), (16, -3, 3), (-2, -11, 3), (-26, -17, 3)), 2.8, 2.8, "air to the lungs", 3.4, step=5.0)
    arrow(f, (-28, -18, 3), (-46, -32, 3), 2.8)
    chain(f, ((57, 21, 8), (50, 34, 9), (40, 42, 9)), 2.6, 2.6, "breath out by the side", 3.0, step=4.8)
    arrow(f, (38, 43, 9), (24, 52, 9), 2.6)
    # the bone and its scent
    for i in range(30):
        u = i / 29.0
        x, y = 88 - 5 * u + 13 * math.sin(i * i * 1.31 + i) * (1.05 - u), -50 + 60 * u
        f.plate(at(x, y, 4 * math.sin(i * 1.7)), NEAR, W.unit(UP + RIGHT * math.sin(i)), (2.6, 2.6, 2.6), "dot of scent")
    chain(f, ((68, -64, 0), (102, -60, 0)), 6.0, 6.0, "bone", 6.0, step=4.6)
    for x, y in ((64, -69), (65, -59), (105, -65), (106, -55)):
        shape(f, [(x + 5.4 * math.cos(TAU * i / 8), y + 5.4 * math.sin(TAU * i / 8)) for i in range(8)], 0, 0, 1.0, "bone", 4.0, 3.0)
    for i in range(35):
        f.plate(at(-90 + 5.9 * i, -78 + math.sin(i)), NEAR, RIGHT, (5.0, 14.0, 5.7), "ground")
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ReadsTheNews": (reads_the_news, "A dog's nose cut open: scent in at the front and up to curled scrolls of bone, breath out by the side.", "Yesterday's paper, by lamp post. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
