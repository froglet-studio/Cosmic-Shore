#!/usr/bin/env python3
"""A tree drinking, and a skunk's warning."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def pulls_it_up():
    """How a tree drinks: a tree cut down the middle from its crown to its roots, drops of water in the soil around forked roots, one tall arrow after another climbing inside the open trunk, and the water going off into the air from the leaves as small arrows, with the sun over one shoulder."""
    f = Figure()
    G = -48.0
    for s in (-1.0, 1.0):                                                 # the two walls of the open trunk
        chain(f, ((26.0 * s, G - 2.0, 0.0), (19.0 * s, G + 14.0, 0.0), (17.0 * s, -10.0, 0.0), (18.0 * s, 16.0, 0.0), (28.0 * s, 32.0, 0.0)), 6.0, 5.0, "trunk", 14.0, 6.0)
        for P in (((25.0, -52.0), (40.0, -64.0), (60.0, -70.0), (78.0, -80.0)), ((17.0, -52.0), (24.0, -70.0), (34.0, -86.0), (36.0, -100.0)), ((40.0, -64.0), (52.0, -80.0), (58.0, -94.0))):
            chain(f, [(x * s, y, 0.0) for x, y in P], 5.4, 2.6, "root", 5.0, 5.4)
        for i in range(5):                                               # the ground either side
            for g in range(3):
                f.plate(at(s * (37.0 + 12.6 * i), G + 1.0 * math.sin(i + g), 14.0 - 14.0 * g), UP, RIGHT, (13.4, 4.4, 12.2), "ground")
    chain(f, ((0.0, -56.0, 0.0), (0.0, -74.0, 0.0), (0.0, -96.0, 0.0)), 5.4, 2.6, "root", 5.0, 5.4)

    def drop(x, y, k):
        shape(f, ((0, 12), (3.4, 5), (6, -1), (5, -5.4), (0, -7.4), (-5, -5.4), (-6, -1), (-3.4, 5)), x, y, k, "drop", 6.0, 3.2, (), 1.0)
    for x, y in ((-86.0, -64.0), (-62.0, -90.0), (-18.0, -86.0), (18.0, -88.0), (66.0, -62.0), (74.0, -96.0), (90.0, -70.0), (-80.0, -98.0)):
        drop(x, y, 1.15)
    arrow(f, at(0.0, -46.0), at(0.0, -18.0), 6.6, "climb")
    arrow(f, at(0.0, 17.0), at(0.0, 39.0), 6.6, "climb")
    lobes = ((-50.0, 44.0, 19.0), (-28.0, 66.0, 20.0), (3.0, 74.0, 20.0), (32.0, 64.0, 20.0), (52.0, 42.0, 18.0))
    for n, (x, y, r) in enumerate(lobes):                                 # a crown of round clouds of leaves
        for i in range(-3, 4):
            for j in range(-3, 4):
                p, q = x + 6.2 * i, y + 6.2 * j
                if (p - x) ** 2 + (q - y) ** 2 > r * r or any((p - a) ** 2 + (q - b) ** 2 < c * c for a, b, c in lobes[:n]):
                    continue
                z = 0.5 * math.sqrt(max(0.0, r * r - (p - x) ** 2 - (q - y) ** 2))
                f.plate(at(p, q, z), W.unit(NEAR + 0.3 * at(p - x, q - y) / r), UP, (5.7, 3.4, 5.7), "leaf")
    for x, y, a in ((-70.0, 50.0, 2.75), (-46.0, 82.0, 2.2), (3.0, 96.0, 1.57), (49.0, 78.0, 0.95), (72.0, 46.0, 0.35)):
        u = at(math.cos(a), math.sin(a))
        arrow(f, at(x, y), at(x, y) + u * 15.0, 4.0, "vapour")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def says_it_once():
    """How a skunk warns, in two pictures one over the other: above, a skunk side on with its back arched, stamping, and its great brush of a tail straight up; below, turned tail to a fox and spraying it, a fan of drops, the fox drawn back with its ears down."""
    f = Figure()

    def ground(y, x0, x1):
        n = int((x1 - x0) / 8.0)
        for i in range(n):
            for g in range(3):
                f.plate(at(x0 + (x1 - x0) * (i + 0.5) / n, y + 0.8 * math.sin(i + g), 14.0 - 14.0 * g), UP, RIGHT, ((x1 - x0) / n * 0.95, 3.4, 6.6), "ground")

    def skunk(cx, gy, s, legs):
        """Side on, its head towards -x times s. The white stripe is a gap along the back between two dark bands."""
        low = ((-46, 9), (-37, 16), (-28, 20), (-19, 17), (-6, 22), (8, 22), (19, 16), (22, 8), (18, 4), (6, 6), (-8, 6), (-18, 5), (-26, 7), (-34, 5))
        shape(f, low, cx, gy, 1.0, "skunk", 12.0, 4.0, (), s)
        chain(f, [(cx + s * x, gy + y, 0.0) for x, y in ((-23, 26), (-15, 24), (-6, 28), (8, 28), (18, 23))], 4.0, 4.0, "stripe", 10.0, 5.4)
        for g in (-1.0, 1.0):
            f.plate(at(cx - 27.0 * s, gy + 23.0, 5.0 * g), NEAR, UP, (5.0, 3.0, 4.0), "ear")
            for (a, b, c) in legs:
                chain(f, ((cx + s * a, gy + 8.0, 5.0 * g), (cx + s * b, gy + c, 5.0 * g)), 5.4, 4.4, "leg", 4.4, 4.4)
        brush = ((17, 16), (22, 12), (30, 18), (40, 34), (46, 52), (42, 66), (32, 74), (22, 70), (15, 58), (16, 44), (20, 32), (19, 23))
        shape(f, brush, cx, gy, 1.0, "tail", 10.0, 4.6, (), s)
        for x, y, a in ((40, 30, 0.9), (45, 42, 1.0), (47, 54, 1.15), (43, 66, 1.3), (35, 74, 1.5), (27, 73, 1.7), (19, 66, 1.95), (15, 56, 2.1), (16, 44, 2.2)):
            u = W.unit(at(s * math.cos(a), math.sin(a)))                 # tufts that lie along its edge
            f.plate(at(cx + s * x, gy + y) + u * 5.0, W.unit(np.cross(u, NEAR) + NEAR * 0.7), u, (5.0, 3.4, 5.4), "brush")
    ground(12.0, -62.0, 54.0)
    skunk(-12.0, 14.0, 1.0, ((-18.0, -23.0, 9.0), (13.0, 14.0, 2.0)))
    ground(-88.0, -94.0, 94.0)
    skunk(56.0, -86.0, -1.0, ((-18.0, -19.0, 2.0), (13.0, 14.0, 2.0)))
    # the spray, a widening fan towards the fox
    for i in range(5):
        for j in range(-1, 2):
            a = 0.15 * j + 0.37
            r = 6.0 + 11.0 * i
            f.plate(at(33.0 - r * math.cos(a), -73.0 + r * math.sin(a)), NEAR, W.unit(at(-math.cos(a), math.sin(a))), (3.4 + 0.4 * i, 3.4, 5.4), "spray")
    fox = ((-38, 8), (-30, 4), (-24, 12), (-12, 17), (0, 18), (7, 24), (9, 31), (15, 32), (20, 27), (30, 22), (29, 19), (19, 17), (16, 10), (13, 2), (12, -12), (6, -12), (6, 0), (0, 4), (-12, 2), (-14, -12), (-20, -12), (-21, 1), (-28, -2), (-37, -8), (-44, -4))
    shape(f, fox, -56.0, -73.0, 0.95, "fox", 9.0, 4.0, (), 1.0)
    for g in (-1.0, 1.0):
        f.plate(at(-49.0, -42.0, 4.0 * g), NEAR, W.unit(at(-1.0, 0.25)), (4.6, 2.8, 5.6), "ear")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PullsItUp": (pulls_it_up, "How a tree drinks: drops round its roots, arrows climbing inside the open trunk, and small arrows going off into the air from the leaves.", "A hundred feet without a pump. Each element is its own plant."),
    "SaysItOnce": (says_it_once, "How a skunk warns, in two pictures: stamping with its tail straight up, and turned round and spraying a fox.", "It only asks politely once. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
