#!/usr/bin/env python3
"""A spider on the wind, one tree into another, an opossum playing dead."""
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


def rides_the_wind():
    """How a small spider flies, in three pictures from left to right: on tiptoe at the top of a grass blade with its tail in the air, the threads let out and rising, and the spider hanging under its threads high over the grass."""
    f = Figure()
    B = -76.0

    def spider(cx, cy, k, tilt, air):
        """Seen from the side; the tail end up by tilt."""
        c, s = math.cos(tilt), math.sin(tilt)
        w = lambda x, y, z=0.0: at(cx + (x * c - y * s) * k, cy + (x * s + y * c) * k, z)
        for x, y, r in ((10.0, 1.0, 11.5), (-8.0, -1.0, 6.6)):            # the belly behind, the head in front
            q = w(x, y)
            orb(f, float(q @ RIGHT), float(q @ UP), 0.0, r * k, "spider", 3.0)
        for i in range(4):
            for g in (-1.0, 1.0):
                x0 = -11.0 + 4.2 * i
                p = w(x0, -4.0, 5.0 * g)
                if not air:                                              # stiff straight legs, on tiptoe
                    q = at(cx - 4.0 + (-23.0, -13.0, 14.0, 25.0)[i] * k, cy - 7.0 * k, 9.0 * g)
                    e = at(cx + (-13.0, -6.0, 5.0, 12.0)[i] * k, cy - 28.0 * k, 5.0 * g)
                else:                                                    # legs spread wide in the air
                    a = -2.75 + 0.74 * i
                    q = p + at(13.0 * math.cos(a), 13.0 * math.sin(a), 5.0 * g) * k
                    e = q + at(12.0 * math.cos(a - 0.35), 12.0 * math.sin(a - 0.35), 2.0 * g) * k
                bar(f, p, q, 3.0, 2.6, "leg", 6.0)
                bar(f, q, e, 2.6, 2.4, "leg", 6.0)
        return w(22.0, 2.0)

    def blade(x0, x1, top, wide=6.0):
        chain(f, ((x0, B, 0.0), (x0 + (x1 - x0) * 0.35, B + (top - B) * 0.55, 0.0), (x1, top, 0.0)), wide, 3.0, "grass", 2.6, 6.4)

    def threads(p, reach, n, L):
        for i in range(n):
            a = 1.25 - 0.34 * i / max(1, n - 1) * reach
            pts = [(float(p @ RIGHT) + L * q * math.cos(a) + 5.0 * math.sin(5.0 * q + 1.6 * i), float(p @ UP) + L * q * math.sin(a), (i - (n - 1) / 2) * 7.0 * q) for q in (0.02, 0.25, 0.5, 0.75, 1.0)]
            chain(f, pts, 1.7, 1.5, "thread", 1.7, 7.0)
    blade(-70.0, -66.0, -27.0)
    e = spider(-66.0, 0.0, 1.0, 0.95, False)
    blade(-10.0, -13.0, -58.0)
    e = spider(-13.0, -31.0, 1.0, 0.95, False)
    threads(e, 1.0, 4, 74.0)
    e = spider(56.0, 6.0, 1.0, 1.15, True)
    threads(e, 1.4, 5, 72.0)
    for i, (x, h_) in enumerate(((-90.0, 26.0), (-81.0, 38.0), (-56.0, 30.0), (-46.0, 20.0), (-32.0, 34.0), (-21.0, 22.0), (12.0, 26.0), (23.0, 38.0), (36.0, 28.0), (48.0, 40.0), (62.0, 30.0), (74.0, 38.0), (86.0, 24.0))):
        blade(x, x + (6.0 if i % 2 else -5.0), B + h_, 5.0)
    n = 26
    for i in range(n):
        for g in range(3):
            f.plate(at(-94.0 + 188.0 * (i + 0.5) / n, B - 3.0, 14.0 - 14.0 * g), UP, RIGHT, (12.4, 4.0, 188.0 / n * 0.92), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def two_trees_in_one():
    """How a tree is grafted, in three pictures from left to right on one strip of ground: a rooted stump split at the top and a cut twig coming down into it, the twig bound in with string and putting out its first leaves, and a grown tree with a knuckle low on its trunk, hung with round fruit."""
    f = Figure()
    B = -62.0

    def stem(x, y0, y1, r, part="trunk"):
        rows = max(1, round((y1 - y0) / 6.4))
        for i in range(rows):
            q = (i + 0.5) / rows
            rr = r * (1.0 + 0.45 * max(0.0, 1.0 - 4.0 * q))
            m = max(5, round(TAU * rr / 6.2))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y0 + (y1 - y0) * q) + o * rr, o, UP, (TAU * rr / m * 0.9, 2.8, (y1 - y0) / rows * 0.92), part)

    def roots(x, n, L):
        for i in range(n):
            a = -math.pi * (0.14 + 0.72 * i / (n - 1))
            chain(f, ((x + 5.0 * math.cos(a), B - 4.0, 0.0), (x + L * 0.55 * math.cos(a), B - 4.0 + L * 0.5 * math.sin(a), 5.0 * (-1) ** i), (x + L * math.cos(a), B - 4.0 + L * math.sin(a), 9.0 * (-1) ** i)), 4.4, 1.8, "root", 3.0)

    def leaf(x, y, a, L):
        d = at(math.cos(a), math.sin(a), 0.1)
        for i, w in enumerate((0.34, 0.52, 0.44, 0.2)):
            f.plate(at(x, y, 1.0) + d * L * (i + 0.5) / 4, W.unit(NEAR + UP * 0.1), W.unit(d), (L * w, 2.0, L / 4 * 0.9), "leaf")
    # one: the cut stump and the twig on its way down
    stem(-68.0, B, B + 34.0, 9.0)
    roots(-68.0, 5, 28.0)
    for s in (-1.0, 1.0):                                                # the split, two lips with a dark V between
        chain(f, ((-68.0 + 3.6 * s, B + 34.0, 0.0), (-68.0 + 10.0 * s, B + 51.0, 0.0)), 7.0, 5.0, "lip", 11.0, 5.6)
    f.plate(at(-68.0, B + 55.0, 0.0), NEAR, UP, (2.0, 4.4, 5.6), "twig")  # the wedge
    chain(f, ((-68.0, B + 58.0, 0.0), (-68.0, B + 92.0, 0.0)), 5.2, 3.6, "twig", 5.0, 5.8)
    for y, s in ((72.0, 1.0), (82.0, -1.0), (90.0, 1.0)):
        f.plate(at(-68.0 + 4.6 * s, B + y, 0.0), NEAR, W.unit(at(0.7 * s, 1.0)), (3.4, 3.4, 5.6), "budlet")
    for s in (-1.0, 1.0):                                                # an arrow either side, pointing down
        for i in range(3):
            f.plate(at(-68.0 + 17.0 * s, B + 84.0 - 6.4 * i, 0.0), NEAR, UP, (2.8, 2.8, 5.6), "arrow")
        for e in (-1.0, 1.0):
            f.plate(at(-68.0 + 17.0 * s + 2.8 * e, B + 66.4, 0.0), NEAR, W.unit(at(0.8 * e, 1.0)), (2.8, 2.8, 6.4), "arrow")
    # two: bound and leafing
    stem(-14.0, B, B + 33.0, 9.0)
    roots(-14.0, 5, 28.0)
    for i in range(4):                                                   # turns of string, standing proud
        m = 10
        for j in range(m):
            a = TAU * j / m
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(-14.0, B + 36.0 + 5.4 * i + 0.4 * j) + o * 12.0, o, W.unit(np.cross(UP, o)), (3.0, 3.8, TAU * 12.0 / m * 0.94), "string")
    chain(f, ((-14.0, B + 58.0, 0.0), (-14.0, B + 86.0, 0.0)), 5.2, 3.6, "twig", 5.0, 5.8)
    for y, a, L in ((66.0, 0.45, 17.0), (72.0, 2.7, 17.0), (80.0, 0.7, 15.0), (86.0, 2.3, 14.0), (89.0, 1.45, 14.0)):
        leaf(-14.0 + 3.0 * math.cos(a), B + y, a, L)
    # three: the grown tree
    roots(56.0, 5, 28.0)
    stem(56.0, B, B + 16.0, 8.6)
    for i in range(2):                                                   # the knuckle where the two trees meet
        m = 12
        for j in range(m):
            a = TAU * (j + 0.5 * i) / m
            o = at(math.cos(a), 0.0, math.sin(a))
            f.plate(at(56.0, B + 19.6 + 6.0 * i) + o * 12.4, W.unit(o + UP * (0.5 * (2 * i - 1))), UP, (TAU * 12.4 / m * 0.9, 4.0, 5.6), "knuckle")
    stem(56.0, B + 29.0, B + 52.0, 7.0)
    c = at(56.0, B + 86.0, 0.0)
    for i in range(9):
        th = math.pi * (i + 0.5) / 9
        m = max(3, round(TAU * 34.0 * math.sin(th) / 9.6))
        for j in range(m):
            p = TAU * (j + 0.5 * (i % 2)) / m
            o = UP * math.cos(th) + (RIGHT * math.cos(p) + NEAR * math.sin(p)) * math.sin(th)
            r = 34.0 + 2.6 * math.sin(3.0 * p + 2.0 * th)
            fruit = (i + 2 * j) % 5 == 0 and 1 <= i <= 7
            if not fruit:
                f.plate(c + o * r, o, W.unit(np.cross(UP, o) + RIGHT * 1e-3), (9.0, 3.0, 8.0), "crown")
            else:
                q = c + o * (r + 3.0)
                orb(f, float(q @ RIGHT), float(q @ UP), float(q @ NEAR), 4.2, "fruit", 2.4)
    for i in range(27):
        x = -94.0 + 188.0 * (i + 0.5) / 27
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(x, B - 2.0, 15.0 * g), UP, RIGHT, (13.6, 3.6, 188.0 / 27 * 0.92), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def not_worth_eating():
    """How an opossum plays dead, in two pictures, one over the other: above, a fox stalking up to an opossum that stands with its hair on end and its mouth wide open; below, the opossum flat on its back with its feet in the air and its tongue out, and the fox walking off."""
    f = Figure()

    def fox(cx, cy, k, flip):
        """From the side, facing right, low to the ground; flip turns it round."""
        o = ((-26.0, 4.0), (-20.0, 9.0), (6.0, 9.0), (13.0, 14.0), (15.0, 23.0), (20.0, 17.0), (25.0, 14.0), (38.0, 7.0), (36.0, 4.0), (22.0, 3.0), (15.0, -3.0), (4.0, -5.0), (-18.0, -5.0), (-26.0, -3.0))
        shape(f, o, cx, cy, k, "fox", 6.0, 5.0, ((23.6, 9.6, 2.8),), flip)
        s = flip
        tail = ((-29.0, 4.0), (-40.0, 0.0), (-52.0, -3.0), (-62.0, -2.0))
        for q, w in enumerate((7.0, 12.0, 11.0, 6.0)):                   # the great brush
            x = -31.0 - 7.6 * q
            for g in (-1.0, 1.0):
                f.plate(at(cx + s * k * x, cy + k * (2.0 - 1.6 * q), 3.0 * g), NEAR * g, RIGHT, (w * k, 4.0, 7.0 * k), "brush")
        for x, a in ((-21.0, -0.5), (-14.0, 0.35), (3.0, -0.4), (11.0, 0.5)):
            p = at(cx + s * k * x, cy - 7.0 * k, 4.0 if a > 0 else -4.0)
            bar(f, p, p + at(s * 17.0 * math.sin(a), -17.0 * math.cos(a)) * k, 4.2 * k, 4.0, "leg", 5.6)

    def possum(cx, cy, k, dead):
        """Facing left; dead turns it on its back."""
        v = -1.0 if dead else 1.0
        o = [(-40.0, 5.0), (-31.0, 9.0), (-22.0, 13.0), (-14.0, 13.0), (0.0, 18.0), (15.0, 16.0), (25.0, 8.0), (27.0, -3.0), (20.0, -9.0), (0.0, -10.0), (-14.0, -7.0), (-22.0, -8.0), (-37.0, -13.0), (-39.0, -10.0), (-25.0, 0.0)]
        if dead:
            o = [(-40.0, -3.0), (-30.0, -9.0), (-21.0, -13.0), (-13.0, -11.0), (0.0, -14.0), (16.0, -13.0), (25.0, -7.0), (27.0, 2.0), (21.0, 10.0), (4.0, 14.0), (-12.0, 9.0), (-22.0, 2.0), (-36.0, 5.0), (-37.0, 2.0), (-25.0, -2.0)]
        shape(f, o, cx, cy, k, "possum", 9.0, 5.0, ((-25.4, 6.0 if not dead else -6.0, 2.8),))
        m = 7                                                            # one round bare ear
        for j in range(m):
            a = TAU * j / m
            f.plate(at(cx - 15.0 * k + 5.0 * k * math.cos(a), cy + v * (18.0 if not dead else 16.0) * k + 5.0 * k * math.sin(a), 6.0), NEAR, at(-math.sin(a), math.cos(a)), (3.2, 2.6, 4.2 * k), "ear")
        if not dead:
            for i in range(9):                                           # its hair on end
                x = -7.0 + 4.2 * i
                y = 18.0 - 0.02 * (x - 2.0) ** 2
                f.plate(at(cx + x * k, cy + (y + 5.4) * k, 0.0), NEAR, W.unit(at(0.02 * x, 1.0)), (2.0, 2.4, 6.4 * k), "hair")
            for i in range(4):                                           # teeth
                f.plate(at(cx - (36.0 - 3.6 * i) * k, cy + (2.2 - 0.6 * i) * k, 0.0), NEAR, UP, (1.8, 2.4, 3.4), "tooth")
        else:
            chain(f, ((cx - 38.0 * k, cy - 1.0 * k, 0.0), (cx - 43.0 * k, cy - 8.0 * k, 0.0), (cx - 42.0 * k, cy - 14.0 * k, 0.0)), 4.6, 3.8, "tongue", 2.6, 5.0)
        for x, a in ((-11.0, 0.25), (-4.0, -0.3), (13.0, 0.3), (21.0, -0.25)):
            y0 = -11.0 if not dead else 15.0
            p = at(cx + x * k, cy + y0 * k, 4.0 if a > 0 else -4.0)
            e = p + at(11.0 * math.sin(a), (-11.0 if not dead else 13.0) * math.cos(a)) * k
            bar(f, p, e, 4.0 * k, 4.0, "leg", 5.6)
            for j in range(3):
                f.plate(e + at((-3.4 + 3.4 * j) * k, (-1.6 if not dead else 3.0) * k), NEAR, W.unit(at(0.45 * (j - 1), 1.0)), (1.9, 2.4, 4.4 * k), "toe")
        y1 = -4.0 if not dead else -8.0
        chain(f, ((cx + 29.0 * k, cy + y1 * k, 0.0), (cx + 40.0 * k, cy + (y1 - 6.0) * k, 0.0), (cx + 52.0 * k, cy + (y1 - (6.0 if dead else 9.0)) * k, 0.0), (cx + 60.0 * k, cy + (y1 - (2.0 if dead else 3.0)) * k, 0.0)), 4.4, 2.0, "tail", 4.0)

    def strip(y):
        for i in range(27):
            x = -96.0 + 192.0 * (i + 0.5) / 27
            for g in (-1.0, 0.0, 1.0):
                f.plate(at(x, y, 13.0 * g), UP, RIGHT, (11.6, 3.6, 192.0 / 27 * 0.92), "ground")
    fox(-46.0, 44.0, 0.84, 1.0)
    possum(45.0, 45.0, 0.92, False)
    strip(20.0)
    possum(-32.0, -56.0, 1.0, True)
    fox(64.0, -46.0, 0.80, 1.0)
    strip(-73.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "RidesTheWind": (rides_the_wind, "A small spider flying in three pictures: on tiptoe on a grass blade with its tail up, its threads let out and rising, and the spider hanging under them over the grass.", "It has no wings and has crossed an ocean. Each element is its own plant."),
    "TwoTreesInOne": (two_trees_in_one, "A tree being grafted in three pictures: a split stump and a cut twig, the twig bound in and leafing, and a grown tree with a knuckle low on its trunk.", "The roots of one and the fruit of the other. Each element is its own plant."),
    "NotWorthEating": (not_worth_eating, "An opossum playing dead in two pictures: a fox stalking up to it while it bristles and gapes, then flat on its back with its tongue out as the fox walks off.", "The best actor in the wood gives one show. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
