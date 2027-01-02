#!/usr/bin/env python3
"""A tsunami coming ashore, and a moth that shows two eyes."""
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


def the_sea_goes_out():
    """How a tsunami is made, one long cut through the sea from left to right: the sea bed split and one side of it jumped up with an arrow beside it; over it the water lifted in a low broad hump; two smaller humps on the way in; and at the right, where the floor climbs to a beach with palms, the wave stood up into a tall curling wall."""
    f = Figure()
    def floor(x):
        if x < -52.0:
            return -78.0
        if x < 14.0:
            return -58.0
        return -58.0 + 50.0 * min(1.0, (x - 14.0) / 62.0) ** 1.3
    n = 34
    for i in range(n):                                                   # the sea bed, cut
        x = -95.0 + 190.0 * (i + 0.5) / n
        y = floor(x)
        for g in range(3):
            f.plate(at(x, y, 14.0 - 14.0 * g), W.unit(at(-0.6, 1.0)) if x > 16.0 and x < 76.0 else UP, W.unit(at(1.0, 0.6)) if x > 16.0 and x < 76.0 else RIGHT, (13.2, 4.0, 5.4), "floor")
        for j in range(1, 4):
            if y - 7.0 * j > -104.0:
                f.plate(at(x, y - 7.0 * j, 18.0), NEAR, UP, (5.2, 4.0, 6.4), "rock")
    arrow(f, at(-38.0, -50.0), at(-38.0, -16.0), 6.4, "push")
    def top(x):
        y = 4.0 + 13.0 * math.exp(-((x + 40.0) / 17.0) ** 2) + 10.0 * math.exp(-((x - 4.0) / 9.0) ** 2)
        return y
    for i in range(24):                                                  # the top of the sea
        x = -95.0 + 134.0 * (i + 0.5) / 24
        s = (top(x + 1.0) - top(x - 1.0)) / 2.0
        for g in range(3):
            f.plate(at(x, top(x), 14.0 - 14.0 * g), W.unit(at(-s, 1.0)), W.unit(at(1.0, s)), (13.2, 3.4, 5.6 * math.hypot(1.0, s)), "sea")
    wall = ((38.0, 4.0), (45.0, 13.0), (49.0, 27.0), (52.0, 42.0), (57.0, 55.0), (66.0, 63.0), (76.0, 62.0), (82.0, 55.0), (82.0, 47.0))
    back = ((82.0, 47.0), (75.0, 52.0), (68.0, 48.0), (64.0, 38.0), (62.0, 24.0), (62.0, 8.0))
    for P in (wall, back):
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            a, b = at(x0, y0), at(x1, y1)
            d = W.unit(b - a)
            L = float(np.linalg.norm(b - a))
            m = max(1, int(round(L / 7.5)))
            for i in range(m):
                for g in range(3):
                    f.plate(a + (b - a) * (i + 0.5) / m + NEAR * (14.0 - 14.0 * g), np.cross(NEAR, d), d, (13.2, 3.4, L / m * 0.95), "wave")
    side = [(38.0, 6.0), (45.0, 14.0), (49.0, 27.0), (52.0, 42.0), (57.0, 55.0), (66.0, 62.0), (76.0, 61.0), (81.0, 55.0), (81.0, 48.0), (75.0, 52.0), (68.0, 48.0), (64.0, 38.0), (62.0, 24.0), (62.0, 6.0)]
    for z in (-1.0, 1.0):                                                # its cut face, front and back
        for i in range(12):
            for j in range(14):
                x, y = 38.0 + 4.6 * i, 5.0 + 4.6 * j
                s, m = False, len(side) - 1
                for n in range(len(side)):
                    (x0, y0), (x1, y1) = side[n], side[m]
                    if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                        s = not s
                    m = n
                if s:
                    f.plate(at(x, y, 19.0 * z), NEAR * z, UP, (4.4, 2.6, 4.4), "wave")
    for x, y in ((87.0, 60.0), (88.0, 48.0), (80.0, 70.0), (91.0, 54.0)):
        f.plate(at(x, y), NEAR, W.unit(at(1.0, -0.6)), (3.0, 3.0, 4.0), "spray")
    for x, k in ((90.0, 1.0),):                                          # one palm on the shore
        y = floor(x) + 2.0
        chain(f, ((x, y, 0.0), (x + 1.0, y + 10.0, 0.0), (x - 1.0, y + 21.0, 0.0)), 3.4, 2.6, "palm", 3.4, 5.4)
        for a in (0.2, 0.9, 1.7, 2.5, 3.1):
            u = at(math.cos(a), math.sin(a))
            chain(f, [tuple((q @ RIGHT, q @ UP, 0.0)) for q in (at(x - 1.0, y + 21.0), at(x - 1.0, y + 21.0) + u * 6.0, at(x - 1.0, y + 19.0) + u * 11.0)], 3.0, 2.2, "frond", 2.4, 5.4)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def looks_back_at_you():
    """How a moth frightens a bird, in two pictures one over the other, seen from above: at rest with its plain front wings folded over its back like a leaf; and with the front wings thrown forward, showing on the hind wings two great round staring eyes."""
    f = Figure()

    def body(cx, cy, k):
        for i, (y, w) in enumerate(((17.0, 9.0), (10.0, 12.0), (3.0, 12.0), (-4.0, 10.0), (-11.0, 9.0), (-18.0, 7.0), (-24.0, 4.6))):
            for t in range(6):
                a = TAU * t / 6
                o = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(at(cx, cy + y * k) + o * w * 0.42 * k, o, UP, (w * 0.46 * k, 2.6, 6.4 * k), "body")
        for s in (-1.0, 1.0):                                            # feathered feelers
            P = [(cx + s * k * x, cy + k * y, 4.0) for x, y in ((3.0, 21.0), (6.0, 30.0), (11.0, 38.0), (17.0, 43.0))]
            chain(f, P, 2.2, 2.0, "feeler", 2.2, 4.6)
            for (x, y, z) in P[1:]:
                for g in (-1.0, 1.0):
                    bar(f, at(x, y, z), at(x + 2.0 * s, y + 6.0 * g, z), 1.8, 1.8, "feeler", 5.0)

    # shut: one leaf shape made of two plain wings
    cy = 52.0
    for s in (-1.0, 1.0):
        shape(f, ((1, 20), (14, 18), (30, 6), (42, -14), (45, -30), (32, -27), (16, -30), (2, -26)), 0.0, cy, 1.0, "forewing", 4.0, 5.0, (), s)
    body(0.0, cy + 6.0, 0.8)
    # open: front wings forward, eyes on the hind ones
    cy = -46.0
    for s in (-1.0, 1.0):
        shape(f, ((5, 14), (22, 34), (46, 46), (70, 48), (80, 42), (72, 30), (62, 18), (40, 12), (18, 8)), 0.0, cy, 1.0, "forewing", 3.0, 5.0, (), s)
        eye = (37.0, -14.0)
        side = ((5, 6), (18, 6), (40, 10), (60, 14), (68, 2), (67, -16), (56, -34), (38, -42), (22, -38), (10, -24))
        shape(f, side, 0.0, cy, 1.0, "hindwing", 3.0, 5.0, ((eye[0], eye[1], 19.0),), s)
        x, y = s * eye[0], cy + eye[1]
        for r, w, m in ((15.0, 4.6, 14), (5.0, 6.4, 6)):                 # a ring, a dark gap, a bright middle
            for i in range(m):
                a = TAU * i / m
                o = at(math.cos(a), math.sin(a))
                f.plate(at(x, y, 3.0) + o * r, NEAR, np.cross(NEAR, o), (w, 4.0, TAU * r / m * 0.92), "eye")
    body(0.0, cy, 1.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TheSeaGoesOut": (the_sea_goes_out, "How a tsunami is made: the sea bed jumps up, the water over it lifts in a low hump, and where the floor climbs to the beach it stands up into a wall.", "Out at sea nobody spills their tea. Each element is its own plant."),
    "LooksBackAtYou": (looks_back_at_you, "How a moth frightens a bird: folded up like a leaf, and with its front wings thrown forward over two great round eyes.", "The owl was never there. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
