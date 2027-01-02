#!/usr/bin/env python3
"""Four ways not to be eaten: a hedgehog in a ball, a tortoise shut in its shell, a skunk spraying and a pufferfish blown up."""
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




def leave_me_alone(seed=0):
    """Four ways not to be eaten, two above two: a hedgehog rolled into a ball of spines; a tortoise pulled into its shell,
    only the nose showing; a skunk with its tail straight up, spraying; and a pufferfish blown up round and spiky."""
    f = Figure()
    # hedgehog ball
    ox, oy = -58.0, 46.0
    n = 20
    shape(f, [(25 * math.cos(TAU * i / n), 25 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "hedgehog", 9.0, 3.7)
    for ring, (r0, r1) in enumerate(((27, 37), (19, 29), (11, 20))):
        m = (30, 22, 14)[ring]
        for i in range(m):                                               # spines everywhere but where the face is tucked
            a = TAU * (i + 0.5 * ring) / m
            if -1.35 < (a + math.pi) % TAU - math.pi < 0.12:
                continue
            u = at(math.cos(a), math.sin(a))
            v = at(math.cos(a + 0.35), math.sin(a + 0.35))
            z = NEAR * (4.0 + 5.0 * ring)
            bar(f, at(ox, oy) + u * r0 + z, at(ox, oy) + v * r1 + z, 2.4, 3.0, "spine", 5.4)
    shape(f, ((-10, 4), (-3, 9), (6, 6), (14, -3), (12, -8), (0, -9), (-9, -5)), ox + 20, oy - 13, 1.35, "tucked face", 16.0, 2.9, holes=((1, 2, 2.3),))
    orb(f, ox + 39, oy - 18, 12.0, 3.4, "nose")
    for x in (6, 17):
        bar(f, at(ox + x, oy - 29, 12), at(ox + x + 7, oy - 28, 12), 3.6, 3.0, "paw", 4.4)
    bar(f, at(ox - 44, oy - 42), at(ox + 44, oy - 42), 3.6, 9.0, "ground", 7.0)
    # tortoise
    ox, oy = 58.0, 46.0
    rim(f, [(ox - 44 * math.cos(math.pi * i / 16), oy - 8 + 40 * math.sin(math.pi * i / 16)) for i in range(17)], "shell", 4.6, 11.0, closed=False, step=5.6)
    for cx, cy, r in ((-26, 4, 14.5), (0, 12, 17.0), (26, 4, 14.5)):       # three great scutes, a dark line round each
        k = r / 13.0
        shape(f, [(11.4 * k * math.cos(TAU * i / 6), 13 * k * math.sin(TAU * i / 6)) for i in range(6)], ox + cx, oy + cy, 1.0, "scute", 13.0, 3.4)
    bar(f, at(ox - 44, oy - 13), at(ox + 44, oy - 13), 6.0, 12.0, "rim of the shell", 6.6)
    bar(f, at(ox - 28, oy - 21), at(ox + 24, oy - 21), 5.0, 9.0, "belly plate", 6.4)
    shape(f, ((-6, -5), (-6, 5), (3, 5), (8, 0), (6, -5)), ox + 48, oy - 22, 1.7, "nose", 7.0, 2.8, holes=((2, 2, 2.2),))
    for x in (-34, 30):
        bar(f, at(ox + x, oy - 20), at(ox + x, oy - 28), 8.0, 7.0, "pulled in foot", 5.0)
    # skunk
    ox, oy = -56.0, -80.0
    shape(f, ((-24, -8), (-26, 6), (-14, 14), (6, 11), (18, 6), (20, -4), (10, -10)), ox + 8, oy, 1.0, "skunk", 6.0, 3.5)
    shape(f, ((-9, -6), (-8, 5), (-1, 8), (7, 4), (14, -3), (8, -7)), ox + 34, oy - 1, 1.0, "head", 6.0, 2.9, holes=((2, 1, 2.1),))
    bar(f, at(ox + 29, oy + 9), at(ox + 28, oy + 14), 4.0, 3.0, "ear", 4.4)
    for x in (-13, -5, 16, 23):
        bar(f, at(ox + x, oy - 11), at(ox + x, oy - 23), 4.4, 5.0, "leg", 4.6)
    shape(f, ((4, 0), (-6, 2), (-14, 16), (-17, 34), (-11, 50), (0, 57), (10, 50), (13, 34), (10, 16)), ox - 16, oy + 10, 1.0, "plume of a tail", 7.0, 4.0)
    for j, d in enumerate((2.75, 3.05, 3.35)):
        for k in range(4):
            r = 10 + 8 * k
            f.plate(at(ox - 20 + r * math.cos(d), oy + 6 + r * math.sin(d)), NEAR, at(math.cos(d), math.sin(d)), (2.4 + 0.5 * k, 3.4, 5.0), "spray")
    # pufferfish
    ox, oy = 58.0, -76.0
    n = 20
    shape(f, [(25 * math.cos(TAU * i / n), 24 * math.sin(TAU * i / n)) for i in range(n)], ox, oy, 1.0, "pufferfish", 9.0, 3.7, holes=((13, 9, 6.6),))
    f.plate(at(ox + 13, oy + 9, 8), NEAR, UP, (4.4, 4.0, 4.4), "eye")
    for i in range(24):
        a = TAU * i / 24 + 0.13
        if abs((a + math.pi) % TAU - math.pi) < 0.22 or abs(a - math.pi) < 0.24:
            continue
        u = at(math.cos(a), math.sin(a))
        bar(f, at(ox, oy) + u * 29, at(ox, oy) + u * 38, 2.6, 3.0, "spine", 5.0)
    for d in (0.55, -0.55):
        bar(f, at(ox + 27, oy + 2 * d), at(ox + 27, oy + 2 * d) + at(math.cos(d), math.sin(d)) * 8, 4.0, 6.0, "lips", 4.4)
    shape(f, ((0, -4), (0, 4), (-13, 13), (-10, 0), (-13, -13)), ox - 28, oy, 1.0, "tail fin", 4.0, 2.9)
    for d in (2.7, 3.14, 3.58):
        bar(f, at(ox + 4, oy - 3, 8), at(ox + 4, oy - 3, 8) + at(math.cos(d), math.sin(d)) * 14, 4.0, 2.6, "side fin", 4.8)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LeaveMeAlone": (leave_me_alone, "Four ways not to be eaten: a hedgehog in a ball, a tortoise shut in its shell, a skunk spraying and a pufferfish blown up.", "None of them has to win a fight. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
