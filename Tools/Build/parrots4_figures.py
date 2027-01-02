#!/usr/bin/env python3
"""Four parrots: a macaw with its long tail, a cockatoo with its crest up, two budgerigars and a kakapo on foot."""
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

def everyone_talks():
    """Four parrots, two above two: a macaw side on on a branch with a huge hooked bill and a tail longer than itself; a cockatoo with its crest thrown up in a fan;
    two small budgerigars shoulder to shoulder on one twig; and a kakapo, fat and round, walking on the ground because it cannot fly."""
    f = Figure()
    def twig(ox, y, a=-34, b=34):
        chain(f, ((ox + a, y - 2, 0), (ox, y + 1, 0), (ox + b, y - 1, 0)), 5.4, 4.4, "branch", 5.4, step=6.0)
    def feet(ox, y, *xs):
        for x in xs:
            f.plate(at(ox + x, y + 4, 4), NEAR, UP, (5.0, 4.0, 6.0), "foot")
    # macaw
    ox, oy = -55.0, 60.0
    beast(f, ox, oy, ((-13, -14), (-14, 2), (-9, 14), (-8, 24), (-2, 33), (8, 35), (15, 29), (16, 20), (12, 12), (13, -2), (6, -16), (-4, -20)), "body and head", (6.0, 26.0), 4.0, 3.4, 1.0)
    beast(f, ox, oy, ((17, 32), (27, 32), (34, 24), (34, 12), (29, 3), (27, 12), (22, 17), (16, 18)), "great hooked bill", None, 2.0, 3.4, 5.0)
    chain(f, ((ox + 14, oy + 13, 0), (ox + 23, oy + 9, 0)), 5.0, 4.0, "lower bill", 5.0, step=4.0)
    for k, (x, L) in enumerate(((-8, 48), (-3, 40), (-13, 38))):
        chain(f, ((ox + x + 2, oy - 21, -3 + k), (ox + x - 3, oy - 21 - L * 0.5, -3 + k), (ox + x - 7, oy - 21 - L, -3 + k)), 4.6, 2.6, "long tail feather", 2.6, step=5.4)
    twig(ox + 8, oy - 24, -12, 32)
    feet(ox, oy - 24, 5, 11)
    # cockatoo
    ox, oy = 55.0, 56.0
    beast(f, ox, oy, ((-14, -16), (-15, 2), (-10, 14), (-11, 24), (-5, 33), (6, 35), (14, 28), (14, 18), (11, 10), (12, -6), (5, -20), (-6, -22)), "body and head", (4.0, 25.0), 4.0, 3.4, 1.0)
    beast(f, ox, oy, ((15, 30), (22, 29), (27, 22), (26, 12), (22, 8), (21, 15), (15, 17)), "short round bill", None, 2.0, 3.2, 5.0)
    for k in range(6):
        a = math.radians(66 + 17 * k)
        x0, y0 = ox + 1 + 9 * math.cos(a), oy + 28 + 9 * math.sin(a)
        L = 27 - 1.6 * k
        chain(f, ((x0, y0, 0), (x0 + L * 0.6 * math.cos(a), y0 + L * 0.6 * math.sin(a), 0), (x0 + L * math.cos(a + 0.3), y0 + L * math.sin(a + 0.3), 0)), 3.4, 3.0, "crest feather", 2.6, step=5.0)
    chain(f, ((ox - 2, oy - 23, 0), (ox - 7, oy - 44, 0)), 12.0, 10.0, "short tail", 3.0, step=5.0)
    twig(ox + 8, oy - 24, -7, 30)
    feet(ox, oy - 24, 5, 11)
    # budgerigars
    ox, oy = -55.0, -50.0
    for s in (-1, 1):
        X = ox + s * 15
        pts = [(-11, -12), (-12, 4), (-9, 9), (-12, 15), (-12, 24), (-6, 32), (0, 33), (6, 32), (12, 24), (12, 15), (9, 9), (12, 4), (11, -12), (4, -19), (-4, -19)]
        shape(f, pts, X, oy, 1.0, "budgerigar", 1.0, 3.2, holes=((-6.4, 22, 3.6), (6.4, 22, 3.6)))
        rim(f, [(X + x, oy + y) for x, y in pts], "edge of the bird", 3.0, 5.0)
        for e in (-1, 1):
            f.plate(at(X + 6.4 * e, oy + 22, 2), NEAR, UP, (2.8, 2.8, 2.8), "eye")
        chain(f, ((X, oy + 21, 7), (X, oy + 13, 9)), 7.0, 2.6, "small bill", 4.4, step=3.8)
        for e in (-1, 1):
            chain(f, ((X + 13 * e, oy + 6, 0), (X + 12 * e, oy - 10, 0), (X + 7 * e, oy - 22, 0)), 5.0, 3.0, "folded wing", 3.0, step=4.8)
        chain(f, ((X, oy - 27, -3), (X, oy - 52, -3)), 7.0, 3.0, "tail", 2.6, step=5.2)
        feet(X, oy - 24, -4, 4)
    twig(ox, oy - 25, -40, 40)
    # kakapo
    ox, oy = 55.0, -54.0
    strip(f, ox, oy - 26, "ground", 84.0)
    beast(f, ox, oy, ((-32, -4), (-26, 10), (-10, 19), (2, 22), (6, 34), (16, 41), (28, 39), (35, 29), (33, 16), (26, 4), (20, -10), (6, -18), (-14, -16)), "fat round body", (23.0, 28.0), 4.6, 3.6, 1.0)
    beast(f, ox, oy, ((35, 30), (42, 28), (45, 20), (42, 11), (39, 18), (34, 19)), "short bill", None, 2.0, 3.0, 5.0)
    chain(f, ((ox - 32, oy - 5, 0), (ox - 43, oy - 12, 0)), 10.0, 8.0, "short tail", 3.0, step=5.0)
    chain(f, ((ox + 6, oy + 14, 11), (ox - 10, oy + 6, 11), (ox - 26, oy - 4, 11)), 9.0, 4.0, "wing too small to fly", 3.0, step=5.0)
    for x, z in ((2, 5), (12, -4)):
        chain(f, ((ox + x, oy - 17, z), (ox + x + 3, oy - 23, z)), 5.4, 5.0, "thick leg", 5.4, step=4.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "EveryoneTalks": (everyone_talks, "Four parrots: a macaw with its long tail, a cockatoo with its crest up, two budgerigars and a kakapo on foot.", "Three of them repeat what you said. The fourth walked off. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
