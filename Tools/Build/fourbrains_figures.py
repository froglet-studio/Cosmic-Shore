#!/usr/bin/env python3
"""Four brains with their owners above them: a fish's beads, a bird's smooth dome, a cat's few folds, a dolphin's many."""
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


def brain(f, ox, oy, P, ridges):
    """One brain side on: an open edge, and inside it either smooth tiles or thick ridges with dark folds between."""
    rim(f, [(ox + x, oy + y) for x, y in P], "edge of the brain", 3.6, 8.0, step=4.6)
    if not ridges:
        cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
        shape(f, [(cx + (x - cx) * 0.86, cy + (y - cy) * 0.84) for x, y in P], ox, oy, 1.0, "smooth brain", 5.0, 3.8)
    for R in ridges:
        chain(f, [(ox + x, oy + y, 3) for x, y in R], 5.6, 5.6, "fold of the brain", 7.0, step=4.4)


def outline(f, ox, oy, k, P, eye):
    rim(f, [(ox + k * x, oy + k * y) for x, y in P], "its owner", 2.6, 4.0, step=3.6)
    f.plate(at(ox + k * eye[0], oy + k * eye[1], 2), NEAR, UP, (2.6, 3.0, 2.6), "eye")


def folds_are_room():
    """Four brains side on, two over two, each with a small outline of its owner above it: a fish's, a short row of smooth beads one behind another; a bird's, one smooth round dome with a small ridged ball behind; a cat's, a longer dome with three shallow folds; and a dolphin's, the largest, folded over and over with winding grooves all through; behind each a stalk running down to the back."""
    f = Figure()
    A, B, C, D = (-52, 26), (52, 26), (-52, -62), (52, -62)
    # fish: beads
    ox, oy = A
    for x, r in ((-26, 5.0), (-13, 8.0), (3, 10.5), (19, 7.0)):
        n = 7 if r < 7 else 11
        rim(f, [(ox + x + r * math.cos(TAU * i / n), oy + r * math.sin(TAU * i / n)) for i in range(n)], "bead of the brain", 3.0, 7.0, step=3.8)
        shape(f, [(x + (r - 2.6) * math.cos(TAU * i / 8), (r - 2.6) * math.sin(TAU * i / 8)) for i in range(8)], ox, oy, 1.0, "bead of the brain", 5.0, 3.2)
    chain(f, ((ox + 27, oy - 1, 0), (ox + 38, oy - 3, 0), (ox + 46, oy - 5, 0)), 4.0, 3.0, "stalk", 5.0, step=4.4)
    outline(f, ox, oy + 42, 0.62, [(-32, 0), (-22, 9), (-4, 13), (14, 8), (22, 3), (34, 13), (30, 0), (34, -13), (22, -3), (14, -8), (-4, -13), (-22, -9)], (-20, 2))
    # bird
    ox, oy = B
    brain(f, ox, oy, [(-28, -4), (-20, 10), (-4, 18), (10, 14), (16, 2), (10, -10), (-10, -13), (-24, -12)], ())
    for r in range(4):
        chain(f, [(ox + 25 + (12 - 0.5 * r) * math.cos(t) * (0.35 + 0.22 * r), oy - 2 + 11 * math.sin(t) * (0.35 + 0.22 * r), 0) for t in np.linspace(-1.3, 1.9, 7)], 2.0, 2.0, "ridged small brain", 6.0, step=3.4)
    chain(f, ((ox + 14, oy - 14, 0), (ox + 24, oy - 22, 0), (ox + 32, oy - 30, 0)), 4.0, 3.0, "stalk", 5.0, step=4.4)
    outline(f, ox, oy + 44, 0.62, [(-38, 4), (-24, 10), (-14, 15), (-2, 8), (14, 6), (40, 2), (38, -4), (18, -6), (2, -12), (-14, -10), (-22, 2)], (-16, 8))
    # cat
    ox, oy = C
    R = [[(-28, -8), (-8, -9), (14, -8)], [(-28, 0), (-20, 5), (-4, 6), (12, 4), (18, -1)], [(-18, 12), (-6, 14), (8, 14)]]
    brain(f, ox, oy, [(-34, -6), (-28, 10), (-12, 20), (10, 20), (22, 10), (24, -4), (12, -14), (-14, -15), (-28, -14)], R)
    for r in range(4):
        chain(f, [(ox + 33 + 13 * math.cos(t) * (0.3 + 0.22 * r), oy - 6 + 12 * math.sin(t) * (0.3 + 0.22 * r), 0) for t in np.linspace(-1.5, 1.9, 7)], 2.0, 2.0, "ridged small brain", 6.0, step=3.4)
    chain(f, ((ox + 22, oy - 18, 0), (ox + 32, oy - 26, 0), (ox + 38, oy - 34, 0)), 4.6, 3.4, "stalk", 5.0, step=4.4)
    outline(f, ox, oy + 44, 0.62, [(-34, 8), (-30, 18), (-24, 13), (-17, 18), (-14, 8), (6, 8), (22, 7), (30, 20), (34, 19), (27, 2), (25, -16), (20, -16), (18, -4), (-8, -5), (-10, -16), (-15, -16), (-16, -3), (-32, 0)], (-27, 7))
    # dolphin
    ox, oy = D
    R = []
    for g in range(7):
        x0 = -36 + 11.0 * g
        lo = -14 if g not in (0, 6) else -8
        hi = (6, 17, 23, 24, 22, 17, 6)[g]
        R.append([(x0 + 3.4 * math.sin(math.pi * 2.6 * u + 0.6), lo + (hi - lo) * u) for u in np.linspace(0, 1, 9)])
    for g in (0, 2, 4):
        R.append([(R[g][-1][0], R[g][-1][1]), (R[g + 1][-1][0], R[g + 1][-1][1])])
    for g in (1, 3, 5):
        R.append([(R[g][0][0], R[g][0][1]), (R[g + 1][0][0], R[g + 1][0][1])])
    brain(f, ox, oy, [(-46, -6), (-42, 14), (-24, 28), (4, 30), (28, 22), (36, 4), (30, -14), (8, -20), (-20, -21), (-40, -18)], R)
    for r in range(5):
        chain(f, [(ox + 42 + 14 * math.cos(t) * (0.3 + 0.2 * r), oy - 14 + 14 * math.sin(t) * (0.3 + 0.2 * r), 0) for t in np.linspace(-1.5, 1.7, 8)], 2.0, 2.0, "ridged small brain", 6.0, step=3.4)
    chain(f, ((ox + 26, oy - 24, 0), (ox + 36, oy - 32, 0), (ox + 42, oy - 38, 0)), 5.0, 4.0, "stalk", 5.0, step=4.4)
    outline(f, ox, oy + 48, 0.66, [(-42, -2), (-30, 3), (-24, 10), (-6, 13), (2, 24), (9, 12), (26, 5), (40, 12), (36, 0), (38, -9), (24, -2), (2, -8), (-10, -18), (-12, -8), (-30, -5)], (-24, 3))
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FoldsAreRoom": (folds_are_room, "Four brains with their owners above them: a fish's beads, a bird's smooth dome, a cat's few folds, a dolphin's many.", "Crumple a thing and more of it fits. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
