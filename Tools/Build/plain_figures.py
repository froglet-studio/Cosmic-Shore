#!/usr/bin/env python3
"""Six plants for the bare places: low ground cover, thin things for still water, and big single faces (FigureFlora).

    python3 Tools/Build/plain_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Lithops lies on dry ground, MermaidCup stands in still water, Thistle and Sunflower in open country, Iris at a wet edge, Cycad anywhere old.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def tip(path):
    """The end of a walk and its heading."""
    c, g, L, _ = path[-1]
    return c + g * L / 2, g


def stalk(f, path, o, thick, thin, part="stem", root=True):
    for j, (c, g, L, t) in enumerate(path):
        w = thick + (thin - thick) * t
        f.plate(c, square(o, g), g, (w, w, L * 0.93), part, root and j == 0)


def around(g, o):
    """Two axes square to the heading g, the first as near to o as it can be."""
    x = square(o, g)
    return x, W.unit(np.cross(g, x))


def lithops():
    """Living stones: pairs of flat-topped pebbles pressed together with a slit between, some with a daisy pushed out of it."""
    f = Figure()
    base = -8.0
    spots = [(15.0, 0.2, 7.8), (16.5, 1.5, 9.6), (14.5, 2.75, 7.0), (16.0, 4.0, 9.0), (15.0, 5.25, 7.4),
             (34.0, 0.8, 8.4), (32.5, 1.75, 6.4), (34.5, 2.6, 9.4), (32.0, 3.5, 6.8), (35.0, 4.45, 9.8), (32.0, 5.45, 7.2)]
    for q, (r, a, s) in enumerate(spots):
        p = polar(r, a, base)
        high = s * (0.95 + 0.25 * (q % 3))
        x = polar(1, a * 2.3 + q)                          # across the slit
        z = W.unit(np.cross(UP, x))
        for m in (-1, 1):
            c = p + x * m * s * 0.14                       # each half is a half round with its flat side to the slit
            for i in range(5):                             # the wall, wider at the shoulder than at the foot
                b = (i - 2) * TAU / 10
                d = x * m * math.cos(b) + z * math.sin(b)
                up = W.unit(UP + d * 0.22)
                f.plate(c + d * s * 0.80 + UP * high * 0.44, square(d, up), up, (s * 0.44, 0.9, high * 0.84), "stone", i == 2 and q < 6)
            n = W.unit(UP - x * m * 0.10)
            for row, (out, half) in enumerate(((0.30, 0.44), (0.76, 0.32))):       # the lid: two rows of two, the outer one shorter
                for h in (-1, 1):
                    f.plate(c + x * m * s * out + z * h * s * half + UP * (high + 0.8), n, z, (s * 0.44, 1.1, s * half * 1.90), "window")
        if q in (1, 7):                             # the daisy
            c = p + UP * (high + 4.2)
            f.plate(p + UP * (high * 0.5 + 1.6), x, UP, (0.7, 0.7, high + 2.6), "neck")
            for i in range(13):
                d = polar(1, i * TAU / 13)
                e = W.unit(d + UP * (0.16 + 0.14 * (i % 2)))
                f.plate(c + e * s * 0.76, square(UP, e), e, (s * 0.25, 0.6, s * 0.92), "petal")
            for i in range(5):
                f.plate(c + polar(s * 0.15, i * TAU / 5) + UP * 0.9, UP, polar(1, i * TAU / 5), (s * 0.13, 1.4, s * 0.13), "heart")
    return f.finish(12.0, heart=ROOM)


def mermaid_cup():
    """Mermaid's cups: one thread of a stem each and on it a shallow ribbed cup like a parasol blown inside out."""
    f = Figure()
    for q in range(13):
        a, r = q * W.GOLDEN + 0.4, 8.8 + 1.55 * q
        o = polar(1, a)
        tall = (52.0, 30.0, 41.0, 22.0, 60.0, 34.0, 47.0, 26.0, 38.0, 18.0, 44.0, 28.0, 33.0)[q]
        size = 6.4 + 0.115 * tall
        n = max(3, round(tall / 6.4))
        path = walk(polar(r, a, -8.0), lambda t: UP + o * 0.22 * math.sin(2.6 * t) + polar(1, a + 1.57) * 0.10 * math.cos(5 * t + q), n, tall / n)
        stalk(f, path, o, 1.2, 0.9, "stem", q < 5)
        p, g = tip(path)
        g = W.unit(g + o * 0.16)
        x, z = around(g, o)
        for i in range(14):                                # the cup: rays in two lengths, turned up at the rim
            b = i * TAU / 14
            d = x * math.cos(b) + z * math.sin(b)
            e, h = W.unit(d + g * 0.24), W.unit(d + g * 0.75)
            f.plate(p + g * 0.9 + e * size * 0.50, square(g, e), e, (size * 0.20, 0.8, size * 0.72), "ray")
            f.plate(p + g * 0.9 + e * size * 0.90 + h * size * 0.16, square(g, h), h, (size * 0.36, 0.7, size * 0.26), "rim")
        f.plate(p + g * 1.6, x, g, (1.8, 1.8, 2.0), "knob")
        for i in range(6):
            b = i * TAU / 6
            d = x * math.cos(b) + z * math.sin(b)
            f.plate(p + g * 2.3 + d * 1.9, square(d, g), g, (0.8, 0.8, 1.6), "knob")
    return f.finish(12.0, heart=ROOM)


def sunflower():
    """Sunflowers: a wheel of seeds in two sets of spirals inside a double ring of petals, on a thick stalk that nods."""
    f = Figure()
    sun = polar(1, -0.7)
    for q, (a, tall, big) in enumerate(((2.4, 84.0, 1.0), (4.6, 54.0, 0.74), (0.5, 36.0, 0.58))):
        o = polar(1, a)
        n = round(tall / 6.4)
        path = walk(o * 8.8 - UP * 8.0, lambda t: UP + o * 0.12 * (1 - t) + sun * 1.5 * max(0.0, t - 0.78) / 0.22, n, tall / n)
        for j, (c, g, L, t) in enumerate(path):
            w = big * 3.4 * (1 - 0.35 * t)
            x, z = around(g, o)
            for i in range(3):
                d = x * math.cos(i * TAU / 3) + z * math.sin(i * TAU / 3)
                f.plate(c + d * w * 0.45, d, g, (w * 0.9, w * 0.42, L * 0.93), "stem", j == 0)
        p, _ = tip(path)
        g = W.unit(sun + UP * 0.34)                        # the way the face looks
        x, z = around(g, UP)
        disc = 15.0 * big
        c0 = p + g * 2.2
        seeds = round(72 * big)
        for i in range(seeds):
            r, b = disc * math.sqrt((i + 0.5) / seeds), i * W.GOLDEN
            d = x * math.cos(b) + z * math.sin(b)
            f.plate(c0 + d * r + g * (2.6 - 2.0 * (r / disc) ** 2), g, square(d, g), (disc * 0.150, 1.5, disc * 0.150), "seed")
        for ring, (count, long, lean, off) in enumerate(((17, 15.0, 0.30, 0.0), (17, 17.0, 0.02, 0.5))):
            for i in range(count):
                b = (i + off) * TAU / count
                d = x * math.cos(b) + z * math.sin(b)
                L = long * big * (1 + 0.10 * math.sin(3.1 * i))
                e, h = W.unit(d + g * lean), W.unit(d + g * (lean - 0.35))
                s = c0 + d * disc * 1.05 - g * (1.0 + 1.6 * ring)
                f.plate(s + e * L * 0.28, square(g, e), e, (5.0 * big, 0.7, L * 0.52), "petal")
                f.plate(s + e * L * 0.56 + h * L * 0.22, square(g, h), h, (3.3 * big, 0.7, L * 0.42), "petal")
        for i in range(12):                                # the green back
            b = i * TAU / 12
            d = x * math.cos(b) + z * math.sin(b)
            f.plate(c0 + d * disc * 0.62 - g * 2.4, square(g, d), d, (disc * 0.30, 0.8, disc * 0.86), "sepal")
        for k in range(round(6 * big) + 1):                # heart-shaped leaves on their own stalks, turn about
            c, h, L, t = path[1 + round(k * (n - 5) / max(1, round(6 * big)))]
            b = a + 1.2 + k * 2.4
            d = polar(1, b)
            arm = walk(c + d * 2.2 * big, lambda s: d + UP * (0.55 - 0.9 * s), 2, 5.0 * big)
            stalk(f, arm, UP, 1.3, 0.9, "petiole", False)
            e, _ = tip(arm)
            side = polar(1, b + math.pi / 2)
            strap(f, walk(e, lambda s: d - UP * (0.10 + 0.75 * s), 4, 5.2 * (1.25 - 0.5 * t) * big), side,
                  lambda s: 21.0 * big * (1.1 - 0.45 * t) * (1 - s) ** 0.75, lanes=2, thick=0.7, keel=0.20, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def thistle():
    """Thistles: a scaled ball bristling with spines, a soft brush standing out of the top, and torn leaves with a thorn on every point."""
    f = Figure()
    for q, (a, tall, size, lean) in enumerate(((0.4, 72.0, 9.6, 0.03), (2.2, 52.0, 8.2, 0.24), (3.8, 60.0, 8.8, 0.18), (5.3, 36.0, 6.8, 0.36))):
        o = polar(1, a)
        n = round(tall / 6.0)
        path = walk(o * 8.8 - UP * 8.0, lambda t: UP + o * lean * (0.3 + t), n, tall / n)
        stalk(f, path, o, 2.0, 1.3)
        p, g = tip(path)
        x, z = around(g, o)
        c = p + g * size * 0.86
        for j in range(5):                                 # the ball: rows of scales, each with its spine
            v = -1.05 + 0.46 * j
            for i in range(9):
                b = (i + 0.5 * (j % 2)) * TAU / 9
                d = (x * math.cos(b) + z * math.sin(b)) * math.cos(v) + g * math.sin(v)
                t = W.unit(g * math.cos(v) - (x * math.cos(b) + z * math.sin(b)) * math.sin(v))
                f.plate(c + d * size * 0.86, d, t, (size * 0.56 * math.cos(v), 0.9, size * 0.42), "scale")
                e = W.unit(d + t * 0.55)
                if j < 4:
                    f.plate(c + d * size * 0.98 + e * size * 0.26, square(t, e), e, (0.8, 0.6, size * 0.42), "spine")
        for i in range(26):                                # the brush
            r, b = math.sqrt((i + 0.5) / 26), i * W.GOLDEN
            d = x * math.cos(b) + z * math.sin(b)
            e = W.unit(g + d * 0.72 * r)
            L = size * (1.65 - 0.35 * r)
            f.plate(c + g * size * 0.62 + d * r * size * 0.42 + e * L * 0.5, square(d, e), e, (size * 0.125, size * 0.125, L * 0.92), "brush")
        for k in range(max(2, n // 3)):                    # torn leaves up the stem
            e, h, L, t = path[1 + 3 * k]
            b = a + 0.9 + 2.4 * k
            d, side = polar(1, b), polar(1, b + math.pi / 2)
            long = 24.0 * (1 - 0.55 * t)
            leaf = walk(e + d * 1.4, lambda s: d + UP * (0.75 - 1.1 * s), 5, long / 5)
            for i, (u, w, M, s) in enumerate(leaf):
                f.plate(u, square(UP, w), w, (3.2 * (1 - 0.6 * s), 0.8, M * 0.93), "leaf")
                for m in (-1, 1):
                    y = W.unit(side * m + w * 0.55 + UP * 0.25)
                    R = 7.6 * (1 - 0.55 * s) * (1 - 0.3 * t)
                    f.plate(u + y * (1.4 + R * 0.42), square(UP, y), y, (2.3, 0.7, R * 0.80), "leaf")
    return f.finish(12.0, heart=ROOM)


def iris():
    """Irises: three petals that stand up and lean together, three that fall away in tongues, over fans of flat swords."""
    f = Figure()
    for k in range(5):                                     # the fans of swords
        a = k * TAU / 5 + 0.3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for i in range(5):
            m = i - 2
            long = 46.0 - 7.0 * abs(m) + 3.0 * (k % 3)
            n = round(long / 6.0)
            strap(f, walk(o * (9.2 + 0.7 * abs(m)) + side * m * 2.1 - UP * 8.0, lambda t, m=m: UP + side * m * (0.13 + 0.10 * t) + o * 0.22 * t, n, long / n), side,
                  lambda t: 3.2 * (1 - 0.75 * t ** 3), thick=0.7, part="sword", root=i == 2, fill=0.94)
    for q, (a, tall, size) in enumerate(((0.9, 72.0, 1.0), (3.0, 58.0, 0.88), (5.0, 65.0, 0.94))):
        o = polar(1, a)
        n = round(tall / 6.4)
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP + o * 0.10 * (1 + t), n, tall / n)
        stalk(f, path, o, 1.7, 1.3)
        p, g = tip(path)
        x, z = around(g, o)
        for i in range(3):
            b = i * TAU / 3
            d = x * math.cos(b) + z * math.sin(b)
            side = W.unit(np.cross(g, d))
            fall = walk(p + d * 1.4 + g * 1.4, lambda t: d * (1.0 - 0.75 * t) + g * (0.62 - 2.1 * t), 6, 4.8 * size)
            strap(f, fall, side, lambda t: size * (4.6 + 12.0 * math.sin(math.pi * min(1.0, 0.04 + 0.86 * t)) ** 1.4), lanes=2, thick=0.7, part="fall", keel=0.18, fill=0.93)
            for j in (0, 1, 2):                            # the beard, a line of light down the throat
                c, h, L, t = fall[j]
                y = square(g if j < 2 else d, h)
                f.plate(c + y * 1.3, y, h, (1.0, 0.9, L * 0.7), "beard")
            b += TAU / 6
            d = x * math.cos(b) + z * math.sin(b)
            side = W.unit(np.cross(g, d))
            stand = walk(p + d * 1.4 + g * 1.4, lambda t: g * (0.8 + 0.5 * t) + d * (0.95 - 2.0 * t), 5, 4.9 * size)
            strap(f, stand, side, lambda t: size * (4.0 + 9.4 * math.sin(math.pi * min(1.0, 0.06 + 0.80 * t))), lanes=2, thick=0.7, part="standard", keel=-0.24, fill=0.92)
        c, h, L, t = path[-3]                              # a bud below the flower
        d = polar(1, a + 2.2)
        e = W.unit(d * 0.5 + UP)
        for i in range(3):
            y = polar(1, a + i * TAU / 3)
            f.plate(c + d * 1.8 + e * 5.0 + square(y, e) * 1.1, square(y, e), e, (2.0, 1.0, 9.0 * size), "bud")
    return f.finish(12.0, heart=ROOM)


def cycad():
    """A cycad: a short scaled barrel, a crown of stiff feathers arching out all round, and one great cone standing in the middle."""
    f = Figure()
    foot = -8.0
    for j in range(5):                                     # the barrel, in diamonds
        r = 11.5 - 0.35 * j + 0.8 * math.sin(math.pi * j / 4)
        for i in range(11):
            d = polar(1, (i + 0.5 * (j % 2)) * TAU / 11)
            g = W.unit(UP - d * 0.12)
            f.plate(d * r + UP * (foot + 2.6 + 4.6 * j), square(d, W.unit(g + d * 0.35)), W.unit(g + d * 0.35), (5.2, 1.6, 4.8), "scale", j == 0)
    top = foot + 24.0
    for ring, (count, long, rise) in enumerate(((11, 60.0, 0.55), (9, 52.0, 1.25))):
        for k in range(count):
            a = (k + 0.5 * ring) * TAU / count
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            n = 9
            frond = walk(o * (9.6 - 2.4 * ring) + UP * (top + 1.5 * ring), lambda t: o * (0.8 + 0.3 * t) + UP * (rise + 0.35 - (1.55 + 0.4 * ring) * t), n, long / n)
            for j, (c, g, L, t) in enumerate(frond):
                y = square(UP, g)
                f.plate(c, y, g, (1.5 - 0.7 * t, 1.1, L * 0.94), "rachis")
                R = 15.0 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * t)) ** 0.7
                for m in (-1, 1):
                    for h in (-0.25, 0.25):
                        e = W.unit(side * m + g * 0.62 + y * 0.30)
                        f.plate(c + g * L * h + e * (0.9 + R * 0.5), square(y, e), e, (1.5, 0.7, R * 0.94), "leaflet")
    for j in range(12):                                    # the cone, its scales on two spirals
        t = j / 11
        r = 7.2 * math.sin(math.pi * (0.16 + 0.80 * t)) ** 0.75
        n = 9 if r > 4.4 else 6
        for i in range(n):
            d = polar(1, (i + 0.5 * (j % 2)) * TAU / n)
            e = W.unit(UP * 0.8 + d * (0.9 - 1.0 * t))
            f.plate(d * r + UP * (top + 7.0 + 38.0 * t), square(d, e), e, (r * 0.62, 1.5, 3.4), "cone")
    for j in range(7):
        f.plate(UP * (top + 1.0 + 6.0 * j), polar(1, 0), UP, (3.2, 3.2, 5.6), "core")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Lithops": (lithops, "pairs of flat pebbles, some with a daisy",
        "Pairs of flat pebbles pressed together on dry ground. Then one of them flowers. Each element is its own plant."),
    "MermaidCup": (mermaid_cup, "thin stems with a shallow ribbed cup on each",
        "Thin stems in still water, each with one shallow ribbed cup on it, held up as if to be filled. Each element is its own plant."),
    "Sunflower": (sunflower, "a great wheel of seeds in a double ring of petals",
        "A great wheel of seeds, wound in spirals, inside a double ring of petals. They all face the same way, and it is not at you. Each element is its own plant."),
    "Thistle": (thistle, "scaled balls of spines with a soft brush on top",
        "Balls of scales and spines, and out of the top of each one a brush as soft as down. Go for the brush. Each element is its own plant."),
    "Iris": (iris, "three petals up, three down, over fans of swords",
        "Three petals that stand and lean together, three that fall like tongues, and a line of light to show the way in. Each element is its own plant."),
    "Cycad": (cycad, "a scaled barrel, a crown of feathers and one great cone",
        "A short scaled barrel, a crown of stiff feathers and one great cone standing in the middle. It has not changed because it has not needed to. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
