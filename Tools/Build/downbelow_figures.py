#!/usr/bin/env python3
"""A sow with her piglets, and earthworms at work under the grass."""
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


def five_at_the_table():
    """A sow lying on her side in the straw with her piglets in a row along her belly, seen from in front and a little above: a long barrel of a body, a head at the left with a flat round snout and a flopped ear, four legs stuck out towards you, and five small fat piglets side by side with curly tails, all pushing in."""
    f = Figure()
    for i in range(20):                                                  # straw
        for g in range(5):
            f.plate(at(-90.0 + 180.0 * (i + 0.5) / 20, -44.0 + 1.2 * math.sin(1.7 * i + 2.0 * g), 44.0 - 15.0 * g), W.unit(UP + 0.12 * math.sin(3.0 * i + g) * RIGHT), RIGHT, (14.0, 3.4, 8.6), "straw")
    sow = ((-92, -20), (-92, -8), (-80, -4), (-70, 7), (-58, 12), (-49, 9), (-38, 17), (-16, 22), (10, 22), (36, 21), (56, 15), (68, 4), (72, -10), (68, -24), (56, -32), (20, -34), (-20, -34), (-44, -32), (-58, -34), (-74, -30), (-82, -22))
    shape(f, sow, 6.0, -2.0, 1.0, "sow", 18.0, 5.2, (), 1.0)
    for i in range(10):                                                  # the snout, a ring with two holes
        a = TAU * i / 10
        o = at(0.15 * math.cos(a), math.sin(a), math.cos(a))
        f.plate(at(-88.0, -15.0, 4.0) + o * 7.4, W.unit(at(-1.0, 0.0, 0.4)), np.cross(o, at(-1.0, 0.0, 0.0)), (4.4, 4.0, 4.6), "snout")
    u = W.unit(at(-0.5, -0.8, 0.5))
    for i, w in enumerate((11.0, 12.0, 8.0)):                             # the ear
        f.plate(at(-52.0, 6.0, 19.0) + u * (4.0 + 5.4 * i), W.unit(NEAR + UP * 0.3), u, (w, 3.0, 5.4), "ear")
    f.plate(at(-70.0, -10.0, 17.0), NEAR, RIGHT, (3.4, 4.4, 5.0), "eye")
    chain(f, ((81.0, 2.0, 0.0), (88.0, 8.0, 0.0), (92.0, 2.0, 0.0), (87.0, -3.0, 0.0), (85.0, 4.0, 4.0)), 2.6, 2.2, "tail", 2.6, 4.4)
    for x, d in ((-48.0, -0.6), (-38.0, 0.0), (62.0, 0.3), (68.0, 0.9)):        # her legs, towards you
        chain(f, ((x, -26.0, 18.0), (x + 7.0 * d, -31.0, 31.0), (x + 14.0 * d, -35.0, 42.0)), 8.4, 6.4, "leg", 7.0, 6.0)
    for i in range(5):                                                   # the piglets, tails towards you
        x = -20.0 + 17.0 * i
        y, z = -27.0, 40.0
        for (dy, dz, w) in ((0.0, 0.0, 11.0),):
            for a in range(8):
                t = TAU * a / 8
                o = RIGHT * math.cos(t) + UP * math.sin(t)
                for j, k in enumerate((0.82, 1.0, 0.94)):
                    f.plate(at(x, y, z - 9.0 + 7.0 * j) + o * 7.2 * k, o, NEAR, (6.2 * k, 2.6, 6.6), "piglet")
        f.plate(at(x, y, z + 9.6), NEAR, UP, (6.0, 2.6, 6.0), "piglet")
        chain(f, ((x, y + 1.0, z + 13.0), (x + 4.4, y + 5.0, z + 16.0), (x, y + 10.0, z + 17.0), (x - 4.4, y + 6.0, z + 17.0), (x - 1.0, y + 2.0, z + 18.0)), 2.4, 2.4, "curl", 2.4, 4.6)
        for s in (-1.0, 1.0):
            f.plate(at(x + 5.0 * s, y - 10.0, z + 5.0), RIGHT * s, UP, (3.0, 2.4, 4.6), "trotter")
            f.plate(at(x + 5.0 * s, y + 9.6, z - 9.0), W.unit(NEAR + UP), W.unit(UP + RIGHT * 0.5 * s), (4.0, 2.0, 4.6), "piglet")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def ploughs_by_night():
    """What earthworms do for a garden: a block of soil cut open, two worms in it, ringed all along with one smooth saddle, one winding down a tunnel of its own and one at the top with its head out dragging a fallen leaf towards the hole; little coiled heaps of cast soil on the grass above, and roots coming down an old tunnel."""
    f = Figure()
    TOPY = 30.0
    tun1 = ((-52.0, 32.0), (-54.0, 14.0), (-44.0, -4.0), (-54.0, -22.0), (-64.0, -40.0), (-52.0, -58.0), (-32.0, -66.0))
    tun2 = ((36.0, 32.0), (34.0, 12.0), (44.0, -8.0), (40.0, -30.0), (26.0, -46.0), (30.0, -64.0), (52.0, -72.0))
    def smooth(P, n):
        out = []
        for i in range(len(P) - 1):
            p0, p1, p2, p3 = (np.array(P[max(0, min(len(P) - 1, k))], float) for k in (i - 1, i, i + 1, i + 2))
            for j in range(n):
                t = j / n
                out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
        out.append(np.array(P[-1], float))
        return out
    A, B = smooth(tun1, 5), smooth(tun2, 5)
    near = lambda x, y: min(math.hypot(x - q[0], y - q[1]) for q in A + B)
    for i in range(25):                                                  # the cut face, open along the tunnels
        for j in range(16):
            x, y = -82.0 + 7.0 * i, TOPY - 5.0 - 7.0 * j
            if near(x, y) > 11.5 and math.hypot(x, y) > 15.0:
                f.plate(at(x, y, 0.0), NEAR, UP, (6.5, 4.0, 6.5), "soil")
    for i in range(20):
        x = -84.0 + 172.0 * (i + 0.5) / 20
        for g in range(2):
            if abs(x + 52.0) > 8.0 and abs(x - 36.0) > 8.0:
                f.plate(at(x, TOPY + 1.0, -7.0 - 14.0 * g), UP, RIGHT, (13.0, 3.6, 8.4), "turf")
        if i % 2 == 0 and abs(x + 52.0) > 12.0 and not 20.0 < x < 80.0:
            for s in (-0.35, 0.0, 0.4):
                bar(f, at(x, TOPY + 3.0, -6.0), at(x + 14.0 * s, TOPY + 17.0, -6.0), 2.4, 2.0, "grass", 7.0)

    def worm(P, saddle):
        for i, (p, q) in enumerate(zip(P, P[1:])):
            a, b = at(p[0], p[1], 5.0), at(q[0], q[1], 5.0)
            d = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            e = np.cross(d, NEAR)
            r = 4.6 * (0.55 + 0.45 * min(1.0, i / 3.0, (len(P) - 2 - i) / 4.0 + 0.2)) * (1.3 if saddle <= i <= saddle + 2 else 1.0)
            for t in range(6):
                o = e * math.cos(TAU * t / 6) + NEAR * math.sin(TAU * t / 6)
                f.plate((a + b) / 2 + o * r, o, d, (r * 1.02, 2.6, L * (0.98 if saddle <= i <= saddle + 2 else 0.8)), "worm")
    worm(A[8:], 6)
    head = [np.array(p, float) for p in ((52.0, 47.0), (45.0, 45.0), (39.0, 40.0))] + B[1:19]
    worm(head, 6)
    leaf = ((0, 0), (8, 7), (20, 10), (32, 6), (40, 0), (32, -6), (20, -10), (8, -7))
    shape(f, [(54.0 + 0.94 * x - 0.34 * y, 47.0 + 0.34 * x + 0.94 * y) for x, y in leaf], 0.0, 0.0, 1.0, "leaf", 1.0, 4.4, (), 1.0)
    for x in (-52.0, -14.0):                                             # casts, coiled like rope
        for k, (r, y) in enumerate(((8.0, 4.0), (5.4, 8.0), (2.6, 12.0))):
            for t in range(9 - 2 * k):
                a = TAU * t / (9 - 2 * k)
                o = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(at(x, TOPY + y, -6.0) + o * r, UP, np.cross(UP, o), (4.0, 3.6, TAU * r / (9 - 2 * k) * 0.95), "cast")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FiveAtTheTable": (five_at_the_table, "A sow lying on her side with five piglets in a row along her belly.", "Every one of them always sits in the same place. Each element is its own plant."),
    "PloughsByNight": (ploughs_by_night, "Earthworms at work in a block of soil: one winding down its tunnel, one pulling a fallen leaf into its hole, and little coiled casts on the grass.", "The oldest plough there is. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
