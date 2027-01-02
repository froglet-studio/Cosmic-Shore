#!/usr/bin/env python3
"""A pond becoming a wood, and how a hen grinds its food."""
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


def fills_itself_in():
    """How a pond turns into a wood, in three pictures from the top down: a deep bowl of open water with one lily leaf and a fish in it; the same bowl half full of mud, with reeds standing round what is left of the water; the bowl full to the brim and trees grown up on it."""
    f = Figure()
    def dip(u):                                                          # the bowl, the same three times
        return -26.0 * max(0.0, 1.0 - (u / 66.0) ** 4)
    for n, Y in enumerate((74.0, 6.0, -72.0)):
        for i in range(21):
            u = -88.0 + 8.8 * i
            f.plate(at(u, Y + dip(u) - 4.0), W.unit(at(-(dip(u + 1.0) - dip(u - 1.0)) * 0.5, 1.0)), W.unit(at(2.0, dip(u + 1.0) - dip(u - 1.0))), (18.0, 6.0, 9.6 if abs(u) < 50 or abs(u) > 70 else 13.0), "ground")
        fill = (0.0, 13.0, 25.0)[n]
        for i in range(15):                                              # the mud
            u = -57.4 + 8.2 * i
            a, b = Y + dip(u) + 0.6, Y - 26.0 + fill
            if fill and b - a > 2.0 and not (n == 1 and abs(u) < 15.0):
                f.plate(at(u, 0.5 * (a + b)), NEAR, UP, (7.2, 8.0, b - a), "mud")
            elif fill and b - a > 2.0:
                f.plate(at(u, Y - 26.0 + 0.5 * fill), NEAR, UP, (7.2, 8.0, fill), "mud")
        if n < 2:                                                        # the water's face
            for i in range(14 if n == 0 else 7):
                u = (-58.0 if n == 0 else -26.0) + 8.9 * i
                f.plate(at(u, Y - 5.0), UP, RIGHT, (20.0, 2.6, 7.6), "water")
        if n == 0:
            for g in range(5):                                           # a lily leaf and its flower
                f.plate(at(-36.0 + 6.0 * g, Y - 1.4, 7.0), UP, RIGHT, (10.0, 2.4, 5.6), "lily")
            for g in (-0.7, 0.0, 0.7):
                f.plate(at(-24.0 + 4.0 * g, Y + 5.0, 7.0), NEAR, W.unit(at(g, 1.0)), (4.0, 3.0, 9.0), "flower")
            shape(f, ((-14, 0), (-7, 5), (3, 5), (12, 0), (3, -5), (-7, -5)), 26.0, Y - 15.6, 1.0, "fish", 3.0, 3.4, (), 1.0)
            for g in (-1.0, 1.0):
                f.plate(at(8.6, Y - 15.6 + 3.4 * g), NEAR, W.unit(at(-1.0, 0.8 * g)), (3.4, 4.0, 8.4), "fish")
        if n == 1:
            for i, u in enumerate((-60.0, -53.0, -46.0, -39.0, -33.0, 38.0, 45.0, 52.0, 60.0)):      # reeds
                q = 20.0 + 5.0 * (i % 3); a = 0.10 * (-1) ** i
                f.plate(at(u, Y - 9.0 + 0.5 * q), NEAR, W.unit(at(a, 1.0)), (2.6, 4.0, q), "reed")
                f.plate(at(u + a * 0.9 * q, Y - 4.0 + q), NEAR, W.unit(at(a, 1.0)), (4.6, 5.0, 9.0), "reed")
        if n == 2:
            for u, q, s in ((-58.0, 25.0, 13.0), (-22.0, 31.0, 15.0), (18.0, 27.0, 13.0), (54.0, 32.0, 15.0)):
                chain(f, ((u, Y - 1.0, 0.0), (u, Y + q - 0.6 * s, 0.0)), 6.0, 4.4, "trunk", 7.0, 6.0)
                puffs(f, u, Y + q + 0.2 * s, 0.0, s, "crown", 6.2)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def no_teeth_needed():
    """How a bird eats without teeth: a hen side on, drawn in outline and filled in only along the way its food goes: down the neck, into a round bag at the breast full of grain, then to a small thick-walled mill with little stones in it, and out through a coil of gut."""
    f = Figure()
    skin = ((-88, 38), (-80, 62), (-66, 74), (-60, 52), (-46, 34), (-20, 26), (8, 28), (28, 40), (40, 58), (46, 78), (58, 88), (70, 84), (74, 74), (68, 62), (66, 44), (70, 20), (66, -6), (50, -30), (24, -44), (-8, -46), (-38, -36), (-62, -12), (-76, 12))
    p = [at(x, y) for x, y in skin]
    for a, b in zip(p, p[1:] + p[:1]):
        bar(f, a, b, 5.0, 9.0, "skin", 7.4)
    for g in (-1.0, 1.0):                                                # bill, open on a grain
        f.plate(at(83.0, 76.0 + 3.6 * g), NEAR, W.unit(at(1.0, 0.24 * g)), (4.4, 6.0, 15.0), "bill")
    orb(f, 95.0, 76.0, 0.0, 2.6, "grain", 5.0)
    for i in range(4):                                                   # comb and wattle
        f.plate(at(47.0 + 6.6 * i, (88.0, 96.0, 97.0, 91.0)[i]), NEAR, W.unit(at(-0.3 + 0.2 * i, 1.0)), (6.0, 6.0, 11.0), "comb")
    f.plate(at(76.0, 61.0), NEAR, UP, (6.0, 6.0, 12.0), "comb")
    f.plate(at(60.0, 78.0, 1.0), W.unit(at(0.3, 0.3, 1.0)), W.unit(at(1.0, 1.0)), (5.0, 5.0, 5.0), "eye")
    for x in (-6.0, 18.0):                                               # legs
        chain(f, ((x, -47.0, 0.0), (x + 2.0, -66.0, 0.0), (x, -90.0, 0.0)), 5.0, 4.0, "leg", 6.0, 7.0)
        for a in (-0.45, 0.0, 0.45):
            f.plate(at(x + 7.0, -93.0 + 4.0 * a, 9.0 * a), UP, W.unit(at(1.0, 0.0, 1.4 * a)), (3.4, 3.4, 15.0), "leg")
    for g in (-1.0, 1.0):                                                # the pipe down the neck
        chain(f, ((66.0, 72.0 + 2.8 * g, 0.0), (55.0 + 3.0 * g, 62.0, 0.0), (52.0 + 3.0 * g, 46.0, 0.0), (51.0 + 3.0 * g, 30.0, 0.0)), 2.8, 2.8, "pipe", 7.0, 6.0)
    orb(f, 51.0, 14.0, 0.0, 12.6, "crop", 8.0)                           # the bag, and what is in it
    for x, y in ((46.0, 10.0), (54.0, 9.0), (50.0, 17.0), (57.0, 17.0), (43.6, 18.0)):
        f.plate(at(x, y, 7.0), NEAR, W.unit(at(1.0, 0.6)), (3.4, 4.0, 5.4), "grain")
    for g in (-1.0, 1.0):
        chain(f, ((40.0, 6.0 + 2.6 * g, 0.0), (27.0, -8.0 + 2.6 * g, 0.0), (12.0, -21.0 + 2.6 * g, 0.0)), 2.8, 2.8, "pipe", 6.0, 6.0)
    for i in range(14):                                                  # the mill: thick walls, stones within
        a = 2 * math.pi * i / 14
        f.plate(at(-4.0 + 15.0 * math.cos(a), -28.0 + 12.0 * math.sin(a)), NEAR, W.unit(at(-math.sin(a), 0.8 * math.cos(a))), (8.0, 11.0, 6.0), "mill")
    for x, y in ((-8.0, -30.0), (-1.0, -29.0), (-4.0, -23.0)):
        f.plate(at(x, y, 4.0), W.unit(at(0.4, 0.3, 1.0)), W.unit(at(1.0, 0.7)), (4.6, 5.0, 5.0), "stone")
    chain(f, ((-20.0, -24.0, 0.0), (-34.0, -26.0, 0.0), (-46.0, -16.0, 0.0), (-24.0, -8.0, 0.0), (-22.0, 2.0, 0.0), (-52.0, 0.0, 0.0), (-54.0, 11.0, 0.0), (-34.0, 16.0, 0.0), (-50.0, 26.0, 0.0), (-76.0, 26.0, 0.0)), 6.4, 6.0, "gut", 7.0, 6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FillsItselfIn": (fills_itself_in, "A pond, the same pond half full of mud and reeds, and the wood that stands on it now.", "Nobody saw it stop being water. Each element is its own plant."),
    "NoTeethNeeded": (no_teeth_needed, "A hen in outline with its food's way drawn in: the bag of grain at its breast and the mill with stones in it.", "It swallows the stones on purpose. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
