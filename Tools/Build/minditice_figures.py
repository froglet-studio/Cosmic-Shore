#!/usr/bin/env python3
"""An egg handed over, and a bean that feeds the ground."""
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


def penguin(f, x0, y0, s, k=1.0, bow=0.0, part="penguin"):
    """An emperor penguin side on, facing s; bow leans its head down towards its feet."""
    for a, lo, hi, d in ((-21.0, 8.0, 40.0, 18.0), (-15.0, 4.0, 62.0, 26.0), (-9.0, 4.0, 76.0, 32.0), (-3.0, 5.0, 82.0, 34.0), (3.0, 7.0, 82.0, 34.0), (9.0, 9.0, 76.0, 32.0), (15.0, 13.0, 64.0, 26.0), (21.0, 24.0, 48.0, 18.0)):
        n = 2 if hi - lo > 44.0 else 1
        for m in range(n):
            h = (hi - lo) / n
            f.plate(at(x0 + s * k * a, y0 + k * (lo + h * (m + 0.5)), 0.0), NEAR, UP, (5.8 * k, d * k, h * k * 0.985), part)
    c = (x0 + s * k * (2.0 + 13.0 * bow), y0 + k * (97.0 - 9.0 * bow))
    for m in range(3):                                                   # a thick neck, so that the head belongs to the body
        f.plate(at(x0 + s * k * (-7.0 + 6.0 * m + 4.0 * bow), y0 + k * (82.0 + 2.0 * m)), NEAR, UP, (5.8 * k, 22.0 * k, 11.0 * k), part)
    for a, h in ((-10.0, 14.0), (-4.6, 21.0), (0.8, 23.0), (6.2, 21.0), (11.6, 14.0)):
        f.plate(at(c[0] + s * k * a, c[1]), NEAR, UP, (5.2 * k, 19.0 * k, h * k), "head")
    f.plate(at(c[0] + s * k * 4.0, c[1] + 3.0 * k, 11.0 * k), NEAR, UP, (4.0 * k, 3.0 * k, 4.0 * k), "eye")
    a = 0.1 - 1.0 * bow
    b = at(s * math.cos(a), math.sin(a))
    for m in range(3):
        f.plate(at(c[0] + s * k * 13.0, c[1] - 1.0 * k) + b * k * (3.6 + 6.0 * m) - UP * (0.5 * m * m * k), NEAR, W.unit(b - UP * 0.18 * m), ((5.4 - 1.2 * m) * k, 5.0 * k, 5.8 * k), "bill")
    for m in range(5):                                                   # the flipper, hanging, a little lifted
        f.plate(at(x0 + s * k * (-3.0 - 1.4 * m), y0 + k * (66.0 - 9.0 * m), (20.0 + 1.4 * m) * k), NEAR, W.unit(at(0.16 * s, 1.0)), ((9.0 - 1.1 * m) * k, 4.0 * k, 8.8 * k), "flipper")
    for m in range(2):
        f.plate(at(x0 - s * k * (22.0 + 6.0 * m), y0 + k * (5.0 - 1.4 * m)), NEAR, W.unit(at(-s, -0.3)), (6.0 * k, 12.0 * k, 7.0 * k), "tail")


def mind_the_ice():
    """Two emperor penguins handing over their egg on the ice: they stand breast to breast with bowed heads, their feet toe to toe, and the big egg is just rolling from the feet of the one to the feet of the other; a row of others stands small and far behind."""
    f = Figure()
    G = -86.0
    for i in range(13):
        f.plate(at(-84.0 + 14.0 * i, G - 8.0 + 0.8 * math.sin(2.0 * i)), NEAR, UP, (13.4, 60.0, 10.0), "ice")
    for s in (-1.0, 1.0):
        penguin(f, 47.0 * s, G + 2.0, -s, 1.0, 1.0)
        for z in (12.0, -12.0):                                          # feet, toes up, towards the other
            for m in range(3):
                f.plate(at(s * (31.0 - 6.4 * m), G + 1.4 + 1.4 * m, z), NEAR, W.unit(at(-s, 0.2)), (5.4, 9.0, 6.2), "foot")
    A = W.unit(at(1.0, 0.16))                                            # the egg, clear of the ice on their toes, one end rounder than the other
    for m in range(11):
        u = (m - 5) / 5.6
        w = 25.0 * math.sqrt(1.0 - u * u) * (1.0 - 0.17 * u)
        f.plate(at(1.0, G + 25.0, 1.0) + A * 17.5 * u, NEAR, A, (w, 0.9 * w, 3.05), "egg")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def beans_pay_the_rent():
    """Why beans feed the ground they grow in: a bean plant standing with its roots in a block of soil cut open, broad leaves in threes and hanging pods above, and on the branching roots round knobs like beads; at the right one knob drawn very big and cut in half, packed with tiny rods."""
    f = Figure()
    for i in range(14):                                                  # the soil: a frame, open in front of the roots
        x = -92.0 + 13.6 * i
        f.plate(at(x, -112.0 + 1.0 * math.sin(2.1 * i)), NEAR, UP, (12.8, 34.0, 8.0), "soil")
        if not -8.0 < x < 88.0:
            f.plate(at(x, -14.0 + 1.6 * math.sin(1.7 * i), -14.0), NEAR, UP, (12.8, 10.0, 10.0), "soil")
    chain(f, ((-46.0, -14.0), (-44.0, 16.0), (-48.0, 46.0), (-44.0, 78.0)), 6.0, 4.0, "stem", 6.0, step=9.0)
    def leaf(p, d, L, w):
        d = W.unit(d)
        e = W.unit(np.cross(d, NEAR))
        for m in range(5):
            u = (m - 2) / 2.7
            h = L * (1.0 - abs(u) ** 1.7)
            f.plate(p + d * L * 0.52 + e * (w * 0.5 * u) - d * 0.06 * L * abs(u), NEAR, d, (w / 5 * 0.96, 3.0, h), "leaf")
    for x, y, a in ((-45.0, 28.0, 1.0), (-48.0, 44.0, -1.0), (-46.0, 64.0, 1.0), (-44.0, 80.0, -0.6)):
        q = at(x + 13.0 * a, y + 8.0)
        chain(f, ((x, y), (x + 13.0 * a, y + 8.0)), 3.0, 2.6, "stalk", 3.0, step=7.0)
        for b in (-0.95, 0.0, 0.95):
            t = 1.15 * a + b
            leaf(q, at(math.sin(t), math.cos(t)), 25.0, 21.0)
    for x, y in ((-31.0, 16.0), (-61.0, 22.0)):                          # pods
        for m in range(4):
            f.plate(at(x + 0.9 * m, y - 8.0 * m, 9.0), NEAR, W.unit(at(-0.1, 1.0)), (5.4 if 0 < m < 3 else 3.6, 4.0, 7.6), "pod")
    roots = (((-46.0, -18.0), (-48.0, -50.0), (-44.0, -78.0), (-48.0, -98.0)), ((-47.0, -32.0), (-66.0, -46.0), (-84.0, -70.0)), ((-47.0, -36.0), (-28.0, -52.0), (-14.0, -78.0)), ((-47.0, -58.0), (-64.0, -78.0), (-72.0, -96.0)), ((-46.0, -62.0), (-32.0, -80.0), (-26.0, -98.0)))
    for r in roots:
        chain(f, r, 4.6, 2.6, "root", 4.0, step=8.0)
    for x, y in ((-60.0, -36.0), (-71.0, -58.0), (-80.0, -58.0), (-34.0, -40.0), (-15.0, -66.0), (-27.0, -62.0), (-55.0, -74.0), (-71.0, -82.0), (-38.0, -88.0), (-40.0, -56.0)):
        orb(f, x, y, 6.0, 5.6, "knob", 3.0)
    C = at(46.0, -58.0)                                                  # one knob, very big, cut in half
    for m in range(18):
        a = TAU * m / 18
        d = at(math.cos(a), math.sin(a))
        f.plate(C + d * 38.0, d, W.unit(np.cross(d, NEAR)), (26.0, 6.0, TAU * 38.0 / 18 * 0.95), "bigknob")
    for r, n in ((8.0, 3), (18.5, 7), (28.5, 11)):
        for m in range(n):
            a = TAU * m / n + 0.4 * r
            t = 2.3 * m + r
            f.plate(C + at(math.cos(a), math.sin(a)) * r + NEAR * 2.0, NEAR, at(math.cos(t), math.sin(t)), (4.0, 4.0, 9.4), "rod")
    chain(f, ((-9.0, -66.0), (6.0, -62.0)), 2.6, 2.6, "pointer", 2.6, step=7.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindTheIce": (mind_the_ice, "Two emperor penguins, heads bowed, rolling their egg from one pair of feet to the other.", "Two minutes on the ice and it is lost. Each element is its own plant."),
    "PaysItsRent": (beans_pay_the_rent, "A bean plant with knobs on its roots, and one knob drawn big and cut open, full of tiny rods.", "It leaves the ground richer than it found it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
