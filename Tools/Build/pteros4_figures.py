#!/usr/bin/env python3
"""Four flying reptiles: a crested one, one as tall as a giraffe, one with a kite on its tail and one with a sail on its head."""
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


def stands_on_its_finger(seed=0):
    """Four flying reptiles by their heads and wings, two over two: Pteranodon gliding seen from below with a long crest behind
    and a beak in front; Quetzalcoatlus standing on its folded wings, tall as a giraffe; Rhamphorhynchus with a kite at the end of
    its tail; and Tupandactylus' head with a sail as tall as a door."""
    f = Figure()
    # Pteranodon from below, head up
    ox, oy = -52.0, 48.0
    shape(f, ((-5, -12), (-6, 6), (0, 14), (6, 6), (5, -12), (0, -18)), ox, oy, 1.0, "small body", 2.0, 3.0)
    for s in (-1, 1):
        shape(f, ((4, 8), (14, 18), (26, 16), (44, 2), (52, -10), (36, -6), (20, -10), (6, -10)), ox, oy, 1.0, "wing on one finger", 0.0, 3.4, flip=float(s))
        chain(f, ((ox + 3 * s, oy - 16, 0), (ox + 6 * s, oy - 26, 0)), 3.4, 2.4, "foot", 2.6, step=4.2)
    chain(f, ((ox, oy + 12, 3), (ox + 1, oy + 29, 3)), 5.0, 6.0, "neck", 4.0, step=4.2)
    chain(f, ((ox + 5, oy + 33, 4), (ox + 18, oy + 34, 4), (ox + 34, oy + 36, 4)), 8.0, 2.0, "long beak", 4.0, step=4.2)
    chain(f, ((ox - 1, oy + 34, 4), (ox - 12, oy + 39, 4), (ox - 24, oy + 45, 4)), 5.4, 2.4, "crest behind", 3.4, step=4.2)
    # Quetzalcoatlus standing
    ox, oy = 54.0, 10.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-14, 34), (-10, 44), (4, 54), (12, 52), (10, 40), (-2, 30)), "small body")
    chain(f, ((ox + 6, oy + 50, 0), (ox + 13, oy + 68, 0), (ox + 14, oy + 86, 0)), 8.0, 6.0, "very long neck", 5.0, step=4.8)
    beast(f, ox, oy, ((8, 84), (4, 96), (12, 98), (20, 94), (54, 82), (54, 79), (20, 82)), "spear of a head", (15, 90), 3.2, 3.0, 2.0)
    for x, z in ((8, 7), (2, -7)):
        chain(f, ((ox + x, oy + 48, z), (ox + x + 14, oy + 32, z), (ox + x + 13, oy + 5, z)), 6.0, 4.6, "folded wing as a leg", 4.4, step=4.8)
        chain(f, ((ox + x + 13, oy + 7, z), (ox + x - 4, oy + 30, z + 2), (ox + x - 20, oy + 54, z + 2)), 3.6, 2.4, "folded wing finger", 3.0, step=5.0)
    for x, z in ((-10, 4), (-4, -4)):
        chain(f, ((ox + x, oy + 34, z), (ox + x - 5, oy + 20, z), (ox + x - 2, oy + 5, z)), 4.6, 3.4, "hind leg", 3.4, step=4.8)
    # Rhamphorhynchus from below
    ox, oy = -52.0, -52.0
    shape(f, ((-4, -8), (-5, 6), (0, 12), (5, 6), (4, -8), (0, -12)), ox, oy, 1.0, "small body", 2.0, 3.0)
    for s in (-1, 1):
        shape(f, ((3, 7), (12, 16), (22, 16), (40, 8), (54, -4), (34, 2), (18, -2), (5, -7)), ox, oy, 1.0, "narrow wing", 0.0, 3.2, flip=float(s))
    chain(f, ((ox, oy - 10, 0), (ox + 1, oy - 28, 0), (ox, oy - 40, 0)), 2.8, 2.2, "stiff tail", 2.8, step=4.6)
    shape(f, ((0, 9), (7, 0), (0, -10), (-7, 0)), ox, oy - 46, 1.0, "kite at the end", 1.0, 2.8)
    chain(f, ((ox, oy + 11, 3), (ox, oy + 20, 3), (ox, oy + 33, 3)), 6.0, 2.0, "beak", 4.0, step=4.2)
    for i in range(3):
        for s in (-1, 1):
            chain(f, ((ox + 2 * s, oy + 21 + 4 * i, 4), (ox + 7 * s, oy + 25 + 4 * i, 5)), 1.6, 1.0, "forward tooth", 1.8, step=3.6)
    # Tupandactylus head
    ox, oy = 48.0, -80.0
    beast(f, ox, oy, ((-16, 12), (-18, 24), (-10, 32), (6, 32), (24, 24), (44, 10), (42, 4), (26, 10), (10, 10), (-4, 8)), "beaked head", (-2, 22), 4.0, 3.4)
    shape(f, ((-14, 30), (-22, 44), (-24, 62), (-12, 70), (2, 68), (13, 56), (20, 40), (22, 29), (6, 35)), ox, oy, 1.0, "sail on the head", 0.0, 3.6)
    chain(f, ((ox + 20, oy + 5, 0), (ox + 8, oy + 3, 0), (ox - 6, oy + 2, 0)), 4.0, 4.0, "lower jaw", 3.4, step=4.4)
    chain(f, ((ox - 15, oy + 14, 0), (ox - 26, oy + 4, 0), (ox - 32, oy - 10, 0)), 9.0, 10.0, "beginning of the neck", 5.0, step=4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StandsOnItsFinger": (stands_on_its_finger, "Four flying reptiles: a crested one, one as tall as a giraffe, one with a kite on its tail and one with a sail on its head.", "None of them was a dinosaur. They got tired of saying so. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
