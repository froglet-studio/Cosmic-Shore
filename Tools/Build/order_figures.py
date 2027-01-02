#!/usr/bin/env python3
"""Order: a flower made of circles, a ring wound with cord and the Hunter in the sky (FigureFlora).

    python3 Tools/Build/order_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from small_figures import cord
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def flower_of_circles():
    """A flower made of nothing but circles: nineteen rings of one size, each through the middle of the next, so that six-petalled flowers appear wherever they cross."""
    f = Figure()
    F = W.unit(NEAR * 0.985 + UP * 0.17)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(F, X)
    r = 38.0
    # every petal is an arc a sixth of a circle long between two crossings
    pts = {}
    for i in range(-4, 5):
        for j in range(-4, 5):
            p = (i + j * 0.5, j * 3 ** 0.5 / 2)
            pts[(i, j)] = p
    centres = [p for p in pts.values() if math.hypot(*p) < 2.01]
    seen, first = set(), True
    for c in centres:
        for k in range(6):
            a0, a1 = k * TAU / 6, (k + 1) * TAU / 6
            mid = ((c[0] + math.cos((a0 + a1) / 2)) * r, (c[1] + math.sin((a0 + a1) / 2)) * r)
            key = (round(mid[0], 1), round(mid[1], 1))
            if key in seen:
                continue
            seen.add(key)
            n = 4
            pad = 0.09
            for q in range(n):
                a = a0 + pad + (a1 - a0 - 2 * pad) * (q + 0.5) / n
                s = X * math.cos(a) + Y * math.sin(a)
                p = (X * c[0] + Y * c[1]) * r + s * r
                f.plate(p + F * 5.0 * math.cos(math.pi * min(1.0, float(np.linalg.norm(p)) / 125.0)), F, np.cross(F, s), (4.4, 3.0, (a1 - a0 - 2 * pad) / n * r * 0.95), "petal", root=first)
                first = False
    return f.finish(13.0, heart=ROOM)


def wound_ring():
    """A ring wound with cord: one long cord going round and round a doughnut that isn't there, sixteen times through the hole and three times about, so that only the winding shows where it was. The crystal is in the hole."""
    f = Figure()
    n = W.unit(UP * 0.72 + B * 0.69)
    x = W.unit(A - n * float(A @ n))
    z = np.cross(n, x)

    def at(t):
        a, b = 3 * t, 16 * t
        rr = 66.0 + 33.0 * math.cos(b)
        return (x * math.cos(a) + z * math.sin(a)) * rr + n * 33.0 * math.sin(b)
    fine = [at(t) for t in np.linspace(0, TAU, 9000)]

    def out(p):
        q = p - n * float(p @ n)
        return p - W.unit(q) * 66.0
    start = min(range(len(fine) - 1), key=lambda i: float(np.linalg.norm(fine[i])))
    cord(f, fine[start:-1] + fine[:start], 5.4, 3.4, "cord", toward=lambda p: W.unit(out(p)), root=True)
    return f.finish(13.0, heart=ROOM)


def hunter():
    """The Hunter: Orion, two bright stars for shoulders, three close together in a slanting row for a belt, two for the knees, a small faint row hanging below the belt for a sword and a bow of little stars held out in front."""
    f = Figure()
    F = W.unit(NEAR * 0.98 + UP * 0.12)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    stars = {          # where it stands, and how bright
        "left": (-40, 58, 1.45), "right": (34, 50, 1.05), "head": (-2, 84, 0.70), "b1": (-17.5, -8, 1.0), "b2": (0, -2.5, 1.0), "b3": (17.5, 3, 1.0),
        "kneel": (-30, -72, 1.0), "kneer": (42, -64, 1.5), "s1": (-3, -24, 0.55), "s2": (-5, -38, 0.75), "s3": (-7, -52, 0.55),
        "w1": (80, 74, 0.6), "w2": (90, 56, 0.6), "w3": (95, 36, 0.75), "w4": (92, 16, 0.6), "w5": (82, -2, 0.6)}
    lines = [("left", "right"), ("left", "head"), ("right", "head"), ("left", "b1"), ("right", "b3"), ("b1", "b2"), ("b2", "b3"), ("b1", "kneel"), ("b3", "kneer"), ("kneel", "kneer"), ("s1", "s2"), ("s2", "s3"), ("b2", "s1"), ("w1", "w2"), ("w2", "w3"), ("w3", "w4"), ("w4", "w5"), ("right", "w3")]
    at = {k: X * v[0] + Y * v[1] + F * 10.0 * math.sin(i * 1.9) for i, (k, v) in enumerate(stars.items())}
    shift = Y * -20.0
    for i, (k, v) in enumerate(stars.items()):
        p, b = at[k] + shift, v[2]
        f.plate(p, F, Y, (8.4 * b, 8.4 * b, 8.4 * b), "star", root=k == "b2")
        rays = 8 if b > 1.2 else 4
        for q in range(rays):
            a = q * TAU / rays
            s = X * math.sin(a) + Y * math.cos(a)
            long = (9.5 if q % 2 == 0 or rays == 4 else 6.0) * b
            f.plate(p + s * (5.0 * b + long / 2), F, s, (3.4 * b, 2.8, long * 0.95), "ray")
    for a, b in lines:
        p, q = at[a] + shift, at[b] + shift
        d = W.unit(q - p)
        p, q = p + d * (4.0 + 9.0 * stars[a][2]), q - d * (4.0 + 9.0 * stars[b][2])
        long = float((q - p) @ d)
        if long < 3.0:
            continue
        n = max(1, round(long / 10.0))
        for k in range(n):
            f.plate(p + d * long * (k + 0.5) / n, F, d, (2.4, 2.2, long / n * 0.72), "line")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "FlowerOfCircles": (flower_of_circles, "nineteen circles of one size, each through the middle of the next, so that six-petalled flowers appear where they cross",
        "Somebody was given a compass and an afternoon. Each element is its own plant."),
    "WoundRing": (wound_ring, "one long cord wound round and round a doughnut that isn't there, sixteen times through the hole",
        "You can see exactly what it is wrapped round. There is nothing there. Each element is its own plant."),
    "Hunter": (hunter, "two bright stars for shoulders, three in a slanting row for a belt, two for the knees, a faint sword and a bow of little stars",
        "It has been about to let go of that arrow for a very long time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
