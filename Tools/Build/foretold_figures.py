#!/usr/bin/env python3
"""Things with their future cut out of them: a leaf eaten into a butterfly, an acorn with its oak, and a turtle over the sea it came from (FigureFlora).

    python3 Tools/Build/foretold_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from found_stone_figures import facing, inside
from moonlit_figures import mirrored, moon
from primer_figures import smooth
from wild_figures import ROOM
import world as W

np = W.np


def face(f, outline, shapes, high, ways, part, step=7.6):
    """A curved face with any outline, `high(p)` tall at p, with a rim two plates deep and `shapes` cut right through it."""
    n, u, v = ways
    at = lambda p, h=0.0: u * p[0] + v * p[1] + n * (high(p) + h)
    away = lambda s, p: float(np.hypot(s[:, 0] - p[0], s[:, 1] - p[1]).min())
    k = int(np.abs(outline).max() / step) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            p = np.array([i, j]) * step
            if not inside(outline, p) or away(outline, p) < 3.0 or any(inside(s, p) or away(s, p) < 2.4 for s in shapes):
                continue
            gx, gy = (high(p + [1.0, 0.0]) - high(p - [1.0, 0.0])) / 2, (high(p + [0.0, 1.0]) - high(p - [0.0, 1.0])) / 2
            f.plate(at(p), W.unit(n - u * gx - v * gy), W.unit(v + n * gy), (step * 0.95 * math.sqrt(1 + min(gx * gx, 1.0)), 3.4, step * 0.95 * math.sqrt(1 + min(gy * gy, 1.0))), part)
    walls = []
    for s, name in [(s, "cut") for s in shapes] + [(outline, "rim")]:
        run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
        m = round(run[-1] / 8.0)
        go = lambda q: np.array([np.interp(q, run, s[:, 0]), np.interp(q, run, s[:, 1])])
        for i in range(m):
            a, c, b = (go(run[-1] * (i + q) / m) for q in (0.03, 0.5, 0.97))
            if name == "cut" and any(inside(o, c) for o in shapes if o is not s):
                continue
            d = W.unit(u * (b - a)[0] + v * (b - a)[1])
            for h in (1.0, -8.0):
                walls.append((name, (at(c, h), np.cross(d, n), d, (9.2, 3.0, float(np.hypot(*(b - a))) * 1.05))))
    near = min((i for i, w in enumerate(walls) if w[0] == "cut"), key=lambda i: float(np.linalg.norm(walls[i][1][0])))
    for i, (name, w) in enumerate(walls):
        f.plate(*w, name, root=i == near)


def what_it_was_for():
    """A leaf that something has eaten, and what it left out is the shape of a butterfly: a broad pointed leaf on a bent stalk, a raised rib down its middle and pairs of veins, and cut clean out of the middle of it a butterfly with its four wings open, a slim body and two feelers. The crystal is in the butterfly's body."""
    f = Figure()
    ways = facing(0.10)
    n, u, v = ways
    leaf = smooth(mirrored([(0.0, 132.0), (12.0, 112.0), (40.0, 84.0), (72.0, 48.0), (86.0, 4.0), (78.0, -44.0), (50.0, -80.0), (18.0, -96.0), (0.0, -92.0)]), passes=2)
    wings = smooth(mirrored([(0.0, 18.0), (5.0, 22.0), (12.0, 32.0), (30.0, 48.0), (56.0, 54.0), (66.0, 42.0), (62.0, 20.0), (46.0, 4.0), (32.0, 0.0), (50.0, -10.0), (54.0, -30.0), (42.0, -48.0), (26.0, -48.0), (12.0, -28.0), (6.0, -20.0), (5.0, -38.0), (0.0, -42.0)]), passes=1)
    high = lambda p: 4.0 - 0.0028 * p[0] ** 2 - 0.0011 * (p[1] - 10.0) ** 2
    face(f, leaf, [wings], high, ways, "leaf")

    def rod(a, b, w):
        a, b = np.array(a, float), np.array(b, float)
        m = max(1, round(float(np.hypot(*(b - a))) / 9.2))
        for i in range(m):
            p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
            c = (p + q) / 2
            f.plate(u * c[0] + v * c[1] + n * (high(c) + 3.6), n, u * (q - p)[0] + v * (q - p)[1], (w, 4.4, float(np.hypot(*(q - p))) * 0.95), "rib")
    rod((0.0, 26.0), (0.0, 122.0), 5.6)
    rod((0.0, -50.0), (0.0, -96.0), 6.4)
    for s in (-1.0, 1.0):
        rod((s * 4.0, 66.0), (s * 36.0, 84.0), 3.4)
        rod((s * 68.0, 6.0), (s * 82.0, 14.0), 3.4)
        rod((s * 4.0, -62.0), (s * 60.0, -52.0), 3.4)
    last = u * 0.0 - v * 92.0 + n * high(np.array([0.0, -92.0]))
    for k in range(5):          # the stalk
        here = last + W.unit(-v + u * (0.10 + 0.16 * k) - n * 0.15) * 9.6
        f.plate((last + here) / 2, n, W.unit(here - last), (6.4, 6.4, 9.6), "stalk")
        last = here
    return f.finish(13.0, heart=ROOM)


def all_of_it():
    """An acorn with its oak cut out of it: a smooth nut that ends in a small point, sitting in a wide scaly cup with a bent stalk, and cut clean through the nut the shape of a whole grown oak, a broad lumpy crown on a thick trunk that spreads into roots. The crystal is in the oak's crown."""
    f = Figure()
    ways = facing(0.10)
    n, u, v = ways
    nut = smooth(mirrored([(0.0, 44.0), (74.0, 44.0), (76.0, 0.0), (68.0, -46.0), (44.0, -86.0), (14.0, -104.0), (6.0, -118.0), (0.0, -120.0)]), passes=2)
    tree = smooth(mirrored([(0.0, 25.0), (14.0, 32.0), (28.0, 24.0), (44.0, 22.0), (46.0, 6.0), (58.0, -8.0), (48.0, -22.0), (42.0, -36.0), (24.0, -32.0), (10.0, -40.0), (9.0, -62.0), (16.0, -76.0), (32.0, -84.0), (10.0, -84.0), (0.0, -86.0)]), passes=1)
    wide = lambda y: 78.0 * math.sqrt(max(0.02, 1.0 - (max(0.0, -y) / 122.0) ** 2.2))
    high = lambda p: 34.0 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(p[0]) / wide(p[1])) ** 2)) * math.sqrt(max(0.0, 1.0 - (max(0.0, -p[1]) / 124.0) ** 2)) - 30.0
    face(f, nut, [tree], high, ways, "nut")
    rows = ((43.0, 85.0, 0.0), (51.5, 87.0, 2.0), (60.0, 85.0, 4.0), (70.0, 80.0, 6.0), (78.0, 70.0, 6.0), (85.0, 58.0, 6.0), (91.0, 43.0, 6.0), (95.0, 26.0, 5.0), (97.0, 10.0, 4.0))
    for g, (y, half, out) in enumerate(rows):          # the cup, in rows of scales
        m = max(2, round(math.pi * half * 0.80 / 9.2))
        for i in range(m):
            a = math.pi * (i + 0.5 * (g % 2) + 0.25) / m
            x, z = -half * math.cos(a), 40.0 * half / 90.0 * math.sin(a)
            o = W.unit(-u * math.cos(a) * 0.5 + n * math.sin(a) + v * (0.10 + 0.09 * g))
            f.plate(u * x + v * y + n * (z - 28.0 + out * 0.4), o, W.unit(v - o * float(v @ o)), (10.4, 5.0, 11.4), "cup")
    last = v * 96.0 + n * -14.0
    for k in range(4):          # the stalk
        here = last + W.unit(v + u * (0.15 + 0.22 * k)) * 9.6
        f.plate((last + here) / 2, n, W.unit(here - last), (7.0, 7.0, 9.6), "stalk")
        last = here
    return f.finish(13.0, heart=ROOM)


def same_beach():
    """A sea turtle seen from underneath: the round window of light a swimmer sees overhead, and cut clean out of it a turtle rowing across, a blunt head, two long swept front flippers, an oval shell and two small paddles behind. The crystal is under its shell."""
    turtle = smooth(mirrored([(0.0, 82.0), (13.0, 82.0), (20.0, 70.0), (14.0, 55.0), (17.0, 46.0), (30.0, 41.0), (48.0, 49.0), (74.0, 32.0), (94.0, -10.0), (78.0, -10.0), (58.0, 14.0), (33.0, 16.0), (32.0, -16.0), (23.0, -44.0), (44.0, -62.0), (46.0, -82.0), (26.0, -74.0), (10.0, -58.0), (0.0, -72.0)]), passes=1) + (7.0, 0.0)
    c, s = math.cos(0.35), math.sin(0.35)
    return moon(Figure(), [np.stack([turtle[:, 0] * c - turtle[:, 1] * s, turtle[:, 0] * s + turtle[:, 1] * c], 1)], (0.0, 0.0), big=110.0)


SPECIES = {
    "WhatItWasFor": (what_it_was_for, "a broad pointed leaf with a rib and veins, and a butterfly cut clean out of the middle of it",
        "Something ate all day and never said why. Each element is its own plant."),
    "AllOfIt": (all_of_it, "a smooth acorn in a wide scaly cup, with a whole oak tree cut clean out of the nut",
        "It is all in there already. It only needs three hundred years. Each element is its own plant."),
    "SameBeach": (same_beach, "a round window of light with a sea turtle cut clean out of it",
        "It is going back to the one beach it knows. It has only been there once. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
