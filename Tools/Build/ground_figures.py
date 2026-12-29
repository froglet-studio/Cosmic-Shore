#!/usr/bin/env python3
"""Plants for the gaps between the giants: ground cover, mid-sized plants, and one that needs no ground (FigureFlora).

    python3 Tools/Build/ground_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def clover():
    """A patch of clover: thin stalks at every height, each holding three heart-shaped leaves; one has four."""
    f = Figure()
    spots = [(10.0, 0.0, 38.0, 1.1), (10.0, TAU / 3, 25.0, 0.95), (10.0, 2 * TAU / 3, 31.0, 1.0)] \
        + [(31.0, 0.55 + k * TAU / 5, (12.0, 17.0, 10.0, 14.5, 19.0)[k], 1.0) for k in range(5)]
    for k, (r, a, tall, big) in enumerate(spots):
        o, far = polar(1, a), r > 12
        path = walk(o * (9.0 if far else 7.4) - UP * 7.0, lambda t, o=o, far=far: UP + o * (1.9 if far else 0.5) * (1 - t) ** 1.2, 6, (tall + (13 if far else 0)) / 6)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, W.unit(o - go * float(np.dot(o, go))), go, (1.1, 1.1, L * 0.92), "stalk", j == 0)
        top = path[-1][0] + path[-1][1] * (path[-1][2] / 2 + 0.6)
        n = 4 if k == 4 else 3
        for i in range(n):                                 # a leaf is two lobes in a V, whole and broad: the gap between them is the heart's
            b = a + i * TAU / n + 0.5 + 0.3 * k
            for m in (-1, 1):
                v, side = polar(1, b + m * 0.37), polar(1, b + m * 0.37 + math.pi / 2)
                v = W.unit(v + UP * 0.14)
                up = W.unit(np.cross(side, v))
                for at, wide, long, off in ((3.0, 1.5, 3.0, 0.0), (6.4, 3.7, 3.4, 0.0), (9.5, 4.6, 2.5, -0.3), (11.4, 2.7, 1.0, -0.5)):
                    f.plate(top + (v * at + side * m * off) * big, up, v, (wide * big, 0.6, long * big), "leaf")
    return f.finish(9.0, heart=ROOM)


def ocotillo():
    """Ocotillo: a dozen long whips from one foot, thorned and leafed all the way, each ending in a flame of blossom."""
    f = Figure()
    n = 12
    for k in range(n):
        a = k * W.GOLDEN
        q = (k + 0.5) / n
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        lean, tall = 0.16 + 0.50 * q, 1.0 - 0.22 * q + 0.10 * math.sin(2.2 * k)
        path = walk(o * (7.0 + 2.6 * q) - UP * 7.0,
                    lambda t, o=o, side=side, k=k, lean=lean: UP + o * lean * (1.15 - 0.55 * t) + side * 0.16 * math.sin(5.5 * t + 1.7 * k) + o * 0.10 * math.sin(7.0 * t + k), 20, 5.5 * tall)
        for j, (c, go, L, t) in enumerate(path):
            x = W.unit(side - go * float(np.dot(side, go)))
            y = W.unit(np.cross(go, x))
            if j < 17:
                f.plate(c, y, go, (1.5 * (1 - 0.45 * t), 1.5 * (1 - 0.45 * t), L * 0.92), "whip", j == 0)
                if j > 1:                                  # two small leaves a step, a quarter turn on each time
                    b = x * math.cos(2.4 * j) + y * math.sin(2.4 * j)
                    for m in (-1, 1):
                        v = W.unit(b * m + go * 0.75)
                        f.plate(c + b * m * 1.0 + v * 1.5, W.unit(go - v * float(np.dot(go, v))), v, (1.3, 0.5, 2.8), "leaf")
            else:                                          # the flame: florets that lean up the whip, fewer toward its point
                g = (1.0, 0.8, 0.45)[j - 17]
                for i in range(5):
                    b = x * math.cos(i * TAU / 5 + j) + y * math.sin(i * TAU / 5 + j)
                    v = W.unit(b * 0.55 + go)
                    f.plate(c + b * (0.7 + 1.5 * g), W.unit(b - v * float(np.dot(b, v))), v, (1.5 * g + 0.3, 0.7, L * 1.05), "flame")
    return f.finish(11.0, heart=ROOM)


def horsetail():
    """Horsetails: jointed canes, a toothed collar at every joint and a ring of fine needles that shortens to the tip."""
    f = Figure()
    for k in range(6):
        a = k * W.GOLDEN + 0.5
        o = polar(1, a)
        joints, tall = 9 - k % 3, 1.0 - 0.07 * k
        p = o * (8.2 + 1.9 * k) - UP * 7.0
        for j in range(joints):
            t = j / (joints - 1)
            go = W.unit(UP + o * (0.05 + 0.03 * k) * (1 - 0.6 * t))
            L, r = (11.5 - 5.0 * t) * tall, 2.0 * (1 - 0.55 * t)
            x, y = W.tangent_pair(go)
            for i in range(4):                             # the cane: four staves with the seams open
                b = x * math.cos(i * TAU / 4 + 0.6 * j) + y * math.sin(i * TAU / 4 + 0.6 * j)
                f.plate(p + go * L * 0.46 + b * r * 0.62, b, go, (r * 1.12, 0.6, L * 0.84), "cane", j == 0 and i == 0)
            p = p + go * L
            m, long = 9, (15.0 * math.sin(math.pi * (0.24 + 0.70 * t)) + 1.5) * tall
            for i in range(m):                             # the whorl at the joint
                b = x * math.cos((i + 0.5 * (j % 2)) * TAU / m) + y * math.sin((i + 0.5 * (j % 2)) * TAU / m)
                for s, (from_, to, up) in enumerate(((0.0, 0.5, 0.42), (0.5, 1.0, 0.95))):
                    v0, v1 = W.unit(b + go * 0.42), W.unit(b + go * up)
                    start = p + b * (r * 0.75 + 0.7) + (v0 * long * 0.5 if s else 0)
                    f.plate(start + v1 * long * 0.24, W.unit(go - v1 * float(np.dot(go, v1))), v1, (0.95 - 0.25 * s, 0.6, long * 0.46), "needle")
        for i in range(3):                                 # the cone
            f.plate(p + go * (1.6 + 2.0 * i), x, go, (2.2 - 0.6 * i, 2.2 - 0.6 * i, 1.8), "cone")
    return f.finish(10.0, heart=ROOM)


def air_plant():
    """An air plant: it needs no ground. Leaves leave the light on every side, taper, and curl right back on themselves."""
    f = Figure()
    n = 30
    for k in range(n):
        y = 1 - 1.72 * (k + 0.5) / n
        a = k * W.GOLDEN
        d = np.array([math.sqrt(max(0, 1 - y * y)) * math.cos(a), y, math.sqrt(max(0, 1 - y * y)) * math.sin(a)])
        side = W.unit(np.cross(d, UP) + polar(0.05, a))
        fall = W.unit(np.cross(side, d))
        curl = (2.7 + 0.7 * math.sin(2.3 * k)) * (-1 if y > 0.1 else 1)
        long = 3.7 + 0.6 * math.sin(1.3 * k + 0.5)

        def heading(t, d=d, fall=fall, curl=curl, side=side, k=k):
            th = curl * t ** 1.9
            return d * math.cos(th) + fall * math.sin(th) * (-1 if curl < 0 else 1) * (1 if curl < 0 else -1) + side * 0.35 * math.sin(2 * t + k) * t
        strap(f, walk(d * 7.4, heading, 13, lambda t, long=long: long * (1.12 - 0.45 * t)), side,
              lambda t: 4.6 * (1 - t) ** 0.75 + 0.7, lanes=2, thick=0.6, keel=0.45, part="leaf", root=True, fill=0.92)
    for j in range(9):                                     # its one flower, straight up out of the middle
        for i in range(3):
            b = polar(1, i * TAU / 3 + 1.05 * j)
            g = 1.0 - 0.075 * j
            v = W.unit(b * 0.62 + UP)
            f.plate(UP * (9.0 + 2.8 * j) + b * 1.7 * g + v * 1.6, W.unit(b - v * float(np.dot(b, v))), v, (2.0 * g, 0.7, 5.0 * g), "flower", j == 0)
    return f.finish(10.0, heart=ROOM)


def sundew():
    """A sundew: a low wheel of round paddles, every one fringed with bead-tipped hairs, and one coiled flower stalk."""
    f = Figure()
    n = 11
    for k in range(n):                                     # seven lie open, four stand up inside them
        inner = k >= 7
        a = (k - 7) * TAU / 4 + 0.35 if inner else k * TAU / 7
        q = 0.0 if inner else 1.0
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rise = 1.75 if inner else 0.05
        path = walk(o * 7.2 - UP * (5.4 - 2.0 * (1 - q)), lambda t, o=o, rise=rise: o + UP * (rise * (1 - 0.35 * t)), 4, 3.6 + 2.0 * q)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, W.unit(UP - go * go[1]), go, (1.3 + 0.7 * t, 0.7, L * 0.92), "stalk", j == 0)
        go = path[-1][1]
        up = W.unit(UP - go * go[1])
        c = path[-1][0] + go * (path[-1][2] / 2 + 5.0)
        dish = lambda x, y: c + go * x + side * y + up * 0.045 * (x * x + y * y)
        for i, (x, w) in enumerate(((-3.6, 5.2), (-1.2, 8.6), (1.2, 8.6), (3.6, 5.2))):    # the paddle, four slats with a seam down it
            for m in (-1, 1):
                f.plate(dish(x, m * w / 4), W.unit(up - side * m * 0.2), go, (w / 2 * 0.9, 0.6, 2.1), "paddle")
        for i in range(12):                                # the fringe
            b = (i + 0.5) * TAU / 12
            if abs(math.cos(b) + 1) < 0.08:
                continue
            r = go * math.cos(b) + side * math.sin(b)
            v = W.unit(r + up * (0.75 if i % 2 else 0.35))
            base = dish(4.9 * math.cos(b), 4.9 * math.sin(b)) + v * 0.6
            f.plate(base + v * 2.0, W.unit(up - v * float(np.dot(up, v))), v, (0.55, 0.55, 3.8), "hair")
            f.plate(base + v * 4.9, W.unit(up - v * float(np.dot(up, v))), v, (1.5, 1.5, 1.5), "bead")
    s = polar(1, 0.9)                                      # the flower stalk, coiled over like a watch spring
    path = walk(s * 7.0 - UP * 5.0, lambda t: (UP + s * 0.12) if t < 0.55 else UP * math.cos(11 * (t - 0.55) + 22 * (t - 0.55) ** 2) + s * math.sin(11 * (t - 0.55) + 22 * (t - 0.55) ** 2), 30, lambda t: 3.0 if t < 0.55 else 2.7 - 2.6 * (t - 0.55))
    for j, (c, go, L, t) in enumerate(path):
        f.plate(c, W.unit(np.cross(go, polar(1, 0.9 + math.pi / 2))), go, (1.1, 1.1, L * 0.92), "stem", j == 0)
        if t > 0.58 and j % 2 == 0:
            out = W.unit(np.cross(polar(1, 0.9 + math.pi / 2), go))
            f.plate(c + out * 2.0, go, out, (1.7, 1.2, 2.2), "bud")
    return f.finish(9.0, heart=ROOM)


SPECIES = {
    "Clover": (clover, "a patch of thin stalks at every height, each with three heart-shaped leaves",
        "A patch of clover: thin stalks at every height, each holding three heart-shaped leaves. One of them has four. Each element is its own plant."),
    "Ocotillo": (ocotillo, "a dozen long leafed whips from one foot, each tipped with a flame of blossom",
        "A dozen long whips from one foot, leafed all the way up, each ending in a flame of blossom. Each element is its own plant."),
    "Horsetail": (horsetail, "jointed canes with a ring of fine needles at every joint",
        "The oldest plant in the marsh: jointed canes, with a ring of fine needles at every joint that shortens to the tip. Each element is its own plant."),
    "AirPlant": (air_plant, "leaves on every side that taper and curl back on themselves, round one upright flower",
        "It needs no ground: leaves leave the light on every side, taper and curl right back on themselves, round one upright flower. Each element is its own plant."),
    "Sundew": (sundew, "a low wheel of round paddles fringed with bead-tipped hairs, and a coiled flower stalk",
        "A low wheel of round paddles, every one fringed with hairs that end in a bead, and one flower stalk coiled like a watch spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
