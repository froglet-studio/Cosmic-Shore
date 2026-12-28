#!/usr/bin/env python3
"""Four apes: a gorilla on its knuckles, an orangutan hanging by one arm, a chimpanzee with a hand to its chin and a gibbon swinging."""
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

def no_tails_at_this_table():
    """Four apes, two over two: a gorilla walking on its knuckles, all shoulder; an orangutan hanging from a bough by one long arm; a chimpanzee sat with a hand to its
    chin; and a gibbon swinging under a branch on arms longer than its legs."""
    f = Figure()
    # gorilla
    ox, oy = -52.0, 14.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-34, 22), (-36, 36), (-26, 48), (-8, 58), (8, 68), (16, 60), (20, 46), (14, 34), (0, 28), (-16, 22)), "sloping back and great shoulders")
    beast(f, ox + 22, oy + 62, ((-12, -10), (-13, 6), (-5, 18), (4, 15), (9, 6), (17, 1), (18, -9), (8, -15), (-3, -16)), "crested head", (7, 0), 3.4, 3.2, 5.0)
    chain(f, ((ox + 10, oy + 52, 8), (ox + 20, oy + 30, 10), (ox + 24, oy + 6, 9)), 15.0, 10.0, "thick arm on its knuckles", 9.0, step=5.6)
    chain(f, ((ox + 1, oy + 44, -8), (ox + 2, oy + 24, -9), (ox + 5, oy + 6, -8)), 13.0, 9.0, "far arm", 8.0, step=5.6)
    chain(f, ((ox - 26, oy + 24, 7), (ox - 20, oy + 13, 9), (ox - 27, oy + 5, 8)), 13.0, 9.0, "short leg", 8.0, step=5.4)
    # orangutan
    ox, oy = 54.0, 34.0
    chain(f, ((ox - 42, oy + 60, 0), (ox, oy + 64, 0), (ox + 42, oy + 60, 0)), 8.0, 6.0, "bough", 7.0, step=6.0)
    chain(f, ((ox + 10, oy + 14, 5), (ox + 21, oy + 36, 6), (ox + 16, oy + 60, 9)), 10.0, 7.0, "long arm up", 7.0, step=5.6)
    beast(f, ox, oy, ((-17, -20), (-19, 0), (-12, 14), (2, 18), (13, 12), (17, -4), (13, -20), (-2, -26)), "round body")
    shape(f, ((-19, 0), (-17, 12), (-8, 19), (8, 19), (17, 12), (19, 0), (11, -10), (6, -17), (-6, -17), (-11, -10)), ox - 4, oy + 28, 1.0, "wide cheeks", 6.0, 3.2, holes=((-6, 5, 3.6), (6, 5, 3.6), (0, -9, 2.8)))
    for x in (-10, 2):
        f.plate(at(ox + x, oy + 33, 9), NEAR, UP, (3.0, 3.6, 3.0), "eye")
    chain(f, ((ox - 14, oy + 8, 7), (ox - 31, oy - 8, 9), (ox - 27, oy - 34, 8)), 10.0, 6.4, "long arm down", 6.0, step=5.6)
    for i in range(7):
        t = i / 6
        x, y = ox - 18 - 13 * math.sin(math.pi * t * 0.8), oy + 2 - 32 * t
        chain(f, ((x - 3, y, 7), (x - 9, y - 10, 7)), 2.2, 1.4, "shaggy hair", 2.0, step=4.6)
    for s in (-1, 1):
        chain(f, ((ox + s * 8, oy - 20, 6), (ox + s * 17, oy - 30, 10), (ox + s * 8, oy - 38, 9)), 9.0, 6.4, "bent leg", 6.0, step=5.2)
    # chimpanzee
    ox, oy = -56.0, -86.0
    strip(f, ox, oy)
    beast(f, ox, oy, ((-20, 6), (-24, 22), (-20, 40), (-8, 48), (5, 44), (8, 28), (6, 8)), "sat body")
    beast(f, ox + 2, oy + 58, ((-15, -9), (-16, 6), (-8, 16), (5, 15), (11, 8), (12, 1), (18, -2), (18, -11), (10, -14), (-4, -14)), "head and long lips", (6, 5), 3.4, 3.1, 5.0)
    orb(f, ox - 10, oy + 61, 9, 6.6, "round ear", 3.4)
    chain(f, ((ox - 4, oy + 9, 7), (ox + 20, oy + 27, 9), (ox + 26, oy + 6, 9)), 10.0, 7.0, "drawn-up leg", 7.0, step=5.4)
    chain(f, ((ox + 24, oy + 5, 9), (ox + 37, oy + 4, 9)), 6.0, 5.0, "foot", 5.0, step=5.0)
    chain(f, ((ox - 4, oy + 40, 9), (ox + 9, oy + 29, 14), (ox + 21, oy + 36, 14), (ox + 21, oy + 44, 13)), 8.0, 5.0, "arm to its chin", 5.4, step=5.0)
    # gibbon
    ox, oy = 54.0, -66.0
    chain(f, ((ox - 42, oy + 48, 0), (ox, oy + 45, 0), (ox + 42, oy + 48, 0)), 6.0, 4.6, "branch", 5.0, step=6.0)
    beast(f, ox, oy, ((-9, -14), (-11, 0), (-7, 12), (4, 14), (10, 4), (8, -12), (0, -18)), "small body", None, 4.0, 3.2)
    shape(f, ((-9, -6), (-10, 5), (-3, 11), (5, 11), (10, 5), (9, -6), (0, -10)), ox + 5, oy + 23, 1.0, "small round face", 5.0, 2.9, holes=((-3, 2, 2.6), (4, 2, 2.6)))
    chain(f, ((ox + 6, oy + 10, 4), (ox + 22, oy + 22, 5), (ox + 31, oy + 44, 6)), 6.0, 4.4, "long arm to the branch", 4.6, step=5.2)
    chain(f, ((ox - 7, oy + 9, 4), (ox - 26, oy + 10, 6), (ox - 40, oy + 25, 6)), 6.0, 4.0, "long arm reaching back", 4.6, step=5.2)
    for x, dx in ((-5, 2), (4, 6)):
        chain(f, ((ox + x, oy - 15, 4), (ox + x + 6, oy - 26, 6), (ox + x + dx, oy - 33, 5)), 5.4, 4.0, "short leg", 4.4, step=5.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NoTailsAtThisTable": (no_tails_at_this_table, "Four apes: a gorilla on its knuckles, an orangutan hanging by one arm, a chimpanzee with a hand to its chin and a gibbon swinging.", "There is a fifth, and it draws the pictures. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
