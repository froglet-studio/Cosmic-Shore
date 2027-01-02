#!/usr/bin/env python3
"""Four we lost: a dodo, a moa, a thylacine and a great auk."""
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


def not_coming_back(seed=0):
    """Four animals people have wiped out, side on, two over two: a dodo, fat with a hooked beak and tiny wings; a moa, a giant
    bird with a long neck and no wings at all; a thylacine with stripes over the back half and a stiff tail; and a great auk
    standing upright like a penguin with a deep beak."""
    f = Figure()
    # dodo
    ox, oy = -56.0, 14.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-26, 28), (-28, 42), (-16, 50), (0, 50), (9, 58), (12, 72), (20, 79), (30, 76), (33, 66), (27, 60), (25, 44), (18, 26), (4, 18), (-14, 19)), "fat body and bare face", (23, 70), 4.4, 3.8)
    shape(f, ((31, 76), (42, 76), (51, 70), (53, 61), (48, 58), (43, 63), (32, 64)), ox, oy, 1.0, "great hooked beak", 1.0, 3.2)
    for i in range(3):
        chain(f, ((ox + 1, oy + 41 - 4 * i, 8), (ox - 14 + 2 * i, oy + 34 - 4 * i, 9)), 3.6, 2.4, "tiny wing", 3.0, step=4.4)
    for i in range(4):
        a = math.radians(100 + 28 * i)
        chain(f, ((ox - 26, oy + 41, 0), (ox - 26 + 14 * math.cos(a), oy + 42 + 14 * math.sin(a), 0)), 4.4, 3.0, "curled plume of the tail", 3.0, step=4.4)
    for x, z in ((-5, 5), (7, -5)):
        chain(f, ((ox + x, oy + 19, z), (ox + x, oy + 5, z)), 5.6, 5.0, "stout leg", 4.4, step=4.8)
        chain(f, ((ox + x + 2, oy + 5, z), (ox + x + 11, oy + 4, z)), 3.4, 2.4, "toes", 3.0, step=4.4)
    # moa
    ox, oy = 54.0, 6.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-32, 42), (-30, 56), (-14, 65), (4, 62), (13, 70), (17, 92), (20, 108), (28, 112), (37, 106), (36, 102), (28, 100), (26, 86), (22, 62), (12, 46), (-6, 37), (-24, 37)), "shaggy round body and long neck", (26, 106), 3.6, 3.4)
    chain(f, ((ox + 36, oy + 104, 0), (ox + 45, oy + 101, 0)), 4.4, 2.0, "flat beak", 3.0, step=4.4)
    for x, z in ((-14, 5), (2, -5)):
        chain(f, ((ox + x, oy + 38, z), (ox + x + 7, oy + 24, z), (ox + x + 1, oy + 5, z)), 8.0, 4.6, "thick leg", 5.4, step=4.8)
        for d in (-4, 4):
            chain(f, ((ox + x + 2, oy + 5, z + d), (ox + x + 14, oy + 4, z + d)), 3.4, 2.4, "toes", 3.0, step=4.4)
    # thylacine
    ox, oy = -56.0, -80.0
    strip(f, ox, oy)
    legs(f, ox, oy, (-26, -19, 10, 17), 22, 5.0)
    shape(f, ((5, 23), (6, 41), (18, 45), (28, 38), (22, 24)), ox, oy, 1.0, "plain shoulders", 0.0, 3.5)
    for i in range(6):
        x = -30 + 6.6 * i
        chain(f, ((ox + x + 1, oy + 41 - 0.6 * abs(3 - i), 0), (ox + x, oy + 31, 3), (ox + x + 1, oy + 23, 0)), 3.6, 3.0, "stripe", 4.4, step=4.4)
    chain(f, ((ox - 32, oy + 36, 0), (ox - 48, oy + 32, 0), (ox - 66, oy + 24, 0)), 6.0, 2.8, "stiff tail", 4.4, step=5.0)
    beast(f, ox, oy, ((22, 38), (22, 52), (31, 56), (40, 50), (55, 46), (55, 41), (42, 38), (32, 34)), "long wolf's head", (35, 48), 3.8, 3.2, 3.0)
    chain(f, ((ox + 25, oy + 54, 4), (ox + 23, oy + 63, 4)), 6.0, 3.4, "ear", 3.0, step=4.2)
    # great auk
    ox, oy = 56.0, -84.0
    strip(f, ox, oy, "sea rock")
    beast(f, ox, oy, ((-14, 8), (-17, 28), (-13, 46), (-6, 58), (-5, 68), (3, 74), (13, 71), (16, 62), (13, 52), (15, 36), (13, 18), (6, 7)), "upright body", (7, 65), 4.2, 3.5)
    chain(f, ((ox + 15, oy + 65, 2), (ox + 26, oy + 64, 2), (ox + 33, oy + 58, 2)), 8.0, 3.4, "deep grooved beak", 4.4, step=4.4)
    chain(f, ((ox - 2, oy + 45, 8), (ox - 9, oy + 34, 9), (ox - 12, oy + 23, 8)), 5.6, 3.0, "stub of a wing", 3.4, step=4.4)
    for x in (-3, 7):
        chain(f, ((ox + x, oy + 6, 6), (ox + x + 9, oy + 5, 7)), 5.0, 6.0, "webbed foot", 3.0, step=4.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NotComingBack": (not_coming_back, "Four we lost: a dodo, a moa, a thylacine and a great auk.", "Each was common until it met us. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
