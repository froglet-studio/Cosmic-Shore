#!/usr/bin/env python3
"""Underfoot: joined trees and a walking dune."""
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


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def curve(f, pts, w0, w1, part, step=6.0):
    """A bent line of tiles through the points, from one width to another."""
    P0 = [np.asarray(p, float) for p in pts]
    fine = []
    for i in range(len(P0) - 1):
        a, b = P0[max(0, i - 1)], P0[i]
        c, d = P0[i + 1], P0[min(len(P0) - 1, i + 2)]
        for k in range(12):
            t = k / 12
            fine.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    fine.append(P0[-1])
    s = [0.0]
    for p, q in zip(fine, fine[1:]):
        s.append(s[-1] + float(np.linalg.norm(q - p)))
    n = max(1, round(s[-1] / step))

    def on(u):
        j = min(len(fine) - 2, max(0, int(np.searchsorted(s, u)) - 1))
        return fine[j] + (fine[j + 1] - fine[j]) * ((u - s[j]) / max(1e-6, s[j + 1] - s[j]))
    for i in range(n):
        a, b = on(s[-1] * i / n), on(s[-1] * (i + 1) / n)
        q = (i + 0.5) / n
        w = w0 + (w1 - w0) * q
        f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (w, max(1.8, w * 0.9), float(np.linalg.norm(b - a)) * 0.92), part)


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def under_the_wood():
    """How the trees of a wood are joined under the ground: an old broad tree and a young one standing apart, their roots spreading down, and between the roots a net of fine threads with a bead at every crossing, that runs from the one to the other and comes up in between as three mushrooms."""
    f = Figure()
    G = 12.0
    for i in range(24):                                          # the ground, seen a little from above
        x = -96.0 + 192.0 * (i + 0.5) / 24
        for g in range(3):
            f.plate(at(x, G + 0.9 * math.sin(1.7 * i), 8.0 - 7.4 * g), UP, RIGHT, (6.8, 3.2, 7.4), "ground")
    for x, w, top in ((-52.0, 9.4, 40.0), (62.0, 5.4, 30.0)):    # trunks
        n = round((top - G) / 6.4)
        for i in range(n):
            q = (i + 0.5) / n
            for g in range(6):
                a = TAU * g / 6
                d = at(math.cos(a), 0.0, math.sin(a))
                r = w * 0.56 * (1.0 + 0.7 * (1.0 - q) ** 3)
                f.plate(at(x, G + 3.0 + (top - G) * q) + d * r, d, UP, (r * 1.02, 2.8, (top - G) / n * 0.93), "trunk")
    for x, y, r in ((-52.0, 66.0, 21.0), (-73.0, 54.0, 14.0), (-31.0, 55.0, 14.0), (-60.0, 84.0, 14.0), (-41.0, 82.0, 13.0), (62.0, 48.0, 15.0), (54.0, 60.0, 9.0), (70.0, 61.0, 9.0)):
        shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r * 0.8, max(4, round(math.pi * r / 7.4)), max(8, round(TAU * r / 7.8)), "crown", thick=2.8)
    for pts, w in (([(-54.0, 8.0), (-60.0, -14.0), (-56.0, -40.0), (-62.0, -72.0)], 5.4), ([(-58.0, 7.0), (-74.0, -8.0), (-86.0, -30.0), (-90.0, -56.0)], 4.6), ([(-48.0, 7.0), (-36.0, -12.0), (-32.0, -34.0), (-36.0, -62.0)], 4.6), ([(-46.0, 8.0), (-30.0, -2.0), (-18.0, -14.0), (-14.0, -30.0)], 3.8), ([(-66.0, -6.0), (-74.0, -34.0), (-76.0, -58.0)], 3.0),
                   ([(62.0, 8.0), (64.0, -14.0), (61.0, -42.0)], 3.8), ([(65.0, 7.0), (78.0, -8.0), (86.0, -30.0)], 3.2), ([(59.0, 7.0), (47.0, -8.0), (42.0, -28.0)], 3.2), ([(63.0, -10.0), (72.0, -26.0), (75.0, -46.0)], 2.6)):
        curve(f, [at(*p) for p in pts], w, 2.0, "root", 6.2)
    beads = {"a": (-32.0, -36.0), "b": (-14.0, -32.0), "c": (-18.0, -54.0), "d": (2.0, -44.0), "e": (4.0, -20.0), "g": (18.0, -30.0), "h": (22.0, -52.0), "i": (36.0, -40.0), "j": (0.0, -68.0), "k": (-36.0, -64.0), "l": (43.0, -58.0), "m": (62.0, -46.0), "n": (22.0, -8.0), "o": (24.0, -74.0)}
    for p, q in ("ab", "ac", "bd", "be", "cd", "cj", "ck", "de", "dg", "dh", "eg", "gh", "gi", "hi", "hj", "hl", "il", "lm", "im", "gn", "en", "ho", "oj", "lo"):
        a, b = at(*beads[p]), at(*beads[q])
        d = W.unit(b - a)
        bar(f, a + d * 3.0, b - d * 3.0, 1.7, 1.7, "thread", 6.4)
    for x, y in beads.values():
        f.plate(at(x, y), NEAR, W.unit(at(1.0, 1.0)), (3.4, 3.4, 3.4), "bead")
    for x, h, r in ((4.0, 13.0, 9.0), (20.0, 19.0, 11.0), (34.0, 10.0, 7.0)):   # mushrooms
        n = max(1, round(h / 6.4))
        for i in range(n):
            f.plate(at(x, G + 2.4 + h * (i + 0.5) / n), NEAR, UP, (3.8, 3.8, h / n * 0.92), "stalk")
        for i in range(3):
            q = (i + 0.5) / 3 * 1.45
            m = max(5, round(TAU * r * math.cos(q) / 5.6))
            for k in range(m):
                a = TAU * (k + 0.5 * i) / m
                d = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, G + 2.0 + h + r * 0.75 * math.sin(q)) + d * r * math.cos(q), W.unit(d * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - d * math.sin(q)), (TAU * r * math.cos(q) / m * 0.9, 2.2, r * 0.48), "cap")
    bar(f, at(22.0, G - 3.0), at(22.0, -4.0), 1.7, 1.7, "thread", 6.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def dune_walks():
    """How a sand dune walks: a dune cut through from side to side, long and gentle where the wind comes from and steep on the far side, three arrows of wind over it, grains hopping up its back and sliding down its front, the beds inside it all slanting one way, and a dashed outline of where it will stand next year."""
    f = Figure()
    B = -92.0

    def top(x, s=0.0):
        x -= s
        if x < -92.0 or x > 72.0:
            return 0.0
        if x < 28.0:
            q = (x + 92.0) / 120.0
            return 84.0 * (3 * q * q - 2 * q ** 3) ** 1.05
        return 84.0 * max(0.0, 1.0 - (x - 28.0) / 44.0)
    # beds that slant like its steep face
    u, v = W.unit(at(44.0, -84.0)), W.unit(at(84.0, 44.0))
    for i in range(-22, 14):
        for j in range(-14, 13):
            p = u * 7.6 * (j + 0.5 * (i % 2)) + v * 6.2 * i + at(-10.0, -40.0)
            x, y = float(p @ RIGHT), float(p @ UP)
            if B + 1.5 < y < B + top(x) - 4.0:
                thin = i % 3 == 2                                 # every third bed is fine grains, set back
                f.plate(p - NEAR * (3.0 if thin else 0.0), NEAR, u, (2.6 if thin else 5.6, 3.0 if thin else 5.0, 5.4 if thin else 7.0), "bed")
    n = 30
    for i in range(n):                                           # its skin, and the ground
        x0, x1 = -96.0 + 192.0 * i / n, -96.0 + 192.0 * (i + 1) / n
        a, b = at(x0, B + top(x0)), at(x1, B + top(x1))
        L = float(np.linalg.norm(b - a))
        k = max(1, round(L / 6.6))
        for j in range(k):
            for g in range(6):
                rip = 1.4 * math.sin(1.05 * (i * 1.6 + j))
                f.plate(a + (b - a) * (j + 0.5) / k + NEAR * (6.0 - 7.4 * g) + UP * (1.4 + rip), W.unit(np.cross(NEAR, b - a)), NEAR, (L / k * 0.90, 2.8, 6.8), "sand")
    for i in range(26):                                          # where it will be
        x = -40.0 + 134.0 * (i + 0.5) / 26
        h, h1 = top(x - 2.4, 24.0), top(x + 2.4, 24.0)
        if h > top(x) + 5.0:
            f.plate(at(x, B + (h + h1) * 0.5 + 1.0), NEAR, W.unit(at(4.8, h1 - h)), (2.4, 2.4, min(9.0, math.hypot(4.8, h1 - h) * 0.72)), "next")
    for y, x0, x1 in ((38.0, -78.0, -12.0), (14.0, -86.0, -30.0), (-10.0, -92.0, -46.0)):   # the wind
        curve(f, [at(x0, y - 12.0), at(x0 * 0.6 + x1 * 0.4, y - 9.0), at(x1, y)], 2.8, 2.8, "wind", 6.0)
        for g in (-1.0, 1.0):
            d = W.unit(at(1.0, 0.24))
            s = W.unit(np.cross(NEAR, d))
            w = W.unit(-d + s * 0.8 * g)
            f.plate(at(x1, y) + d * 4.4 + w * 6.4, NEAR, w, (2.8, 2.4, 9.6), "wind")
    for i in range(4):                                           # grains hopping up its back
        x0 = -52.0 + 17.0 * i
        y0, y1 = B + top(x0) + 6.0, B + top(x0 + 14.0) + 6.0
        for k in range(4):
            q = (k + 0.5) / 4
            f.plate(at(x0 + 14.0 * q, y0 + (y1 - y0) * q + 8.0 * math.sin(math.pi * q)), NEAR, RIGHT, (2.6, 2.6, 2.6), "grain")
    for i in range(6):                                           # and sliding down its front
        x = 34.0 + 5.0 * i
        f.plate(at(x + 5.0, B + top(x) + 6.0, 4.0 - 5.0 * (i % 2)), NEAR, W.unit(at(1.0, -1.8)), (2.8, 2.8, 3.4), "grain")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "UnderTheWood": (under_the_wood, "How trees are joined under the ground: an old tree and a young one, and between their roots a net of fungus threads that comes up as three mushrooms", "Nobody up here has noticed them talking. Each element is its own plant."),
    "DuneWalks": (dune_walks, "How a sand dune walks: gentle on the windward side, steep on the other, wind arrows, hopping grains, slanting beds, a dashed outline of where it will stand next", "It has nowhere to be and goes there all the same. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
