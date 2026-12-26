#!/usr/bin/env python3
"""Five plants known by one outline each (FigureFlora).

    python3 Tools/Build/show_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Lupin fills a meadow, PampasGrass stands on dry ground, CobraLily in a bog, Orchid hangs over a wet forest floor, Ginkgo is a small tree.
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


def lupin():
    """Lupins: three spires of keeled flowers in rings, open at the bottom and shut at the top, over leaves like open hands."""
    f = Figure()
    for q, (a, tall, sway, wide) in enumerate(((0.3, 84.0, 0.04, 9.6), (2.5, 62.0, 0.16, 8.4), (4.4, 46.0, 0.24, 7.4))):
        o = polar(1, a)
        path = walk(o * 8.4 - UP * 8.0, lambda t: UP + o * sway * (0.4 + t), 12, tall / 12)
        stalk(f, path, o, 2.2, 0.9)
        rings = (11, 9, 7)[q]
        p0, top = path[4][0], tip(path)[0]
        for r in range(rings):
            t = r / (rings - 1)
            p, g = p0 + (top - p0) * t, W.unit(top - p0)
            x = square(o, g)
            z = W.unit(np.cross(g, x))
            size = wide * (1.0 - 0.72 * t ** 1.4)
            for k in range(6 if t < 0.75 else 4):
                b = (k + 0.5 * (r % 2)) * TAU / (6 if t < 0.75 else 4)
                d = x * math.cos(b) + z * math.sin(b)
                h = W.unit(d + g * (0.15 + 1.1 * t))       # the keel, then the banner standing up behind it
                f.plate(p + h * (0.9 + size / 2), square(g, h), h, (size * 0.46, size * 0.30, size * 0.94), "keel")
                if t < 0.8:
                    s = W.unit(g + d * 0.35)
                    f.plate(p + d * (0.55 * size) + g * size * 0.42, square(d, s), s, (size * 0.72, 0.7, size * 0.62), "banner")
    for k in range(6):                                     # the leaves: nine fingers round one point
        a = k * TAU / 6 + 0.8
        o = polar(1, a)
        high = (0.75, 1.15)[k % 2]
        path = walk(o * 8.6 - UP * 7.0, lambda t: o * (0.55 + 0.4 * t) + UP * high * (1 - 0.35 * t), 5, 5.0)
        stalk(f, path, o, 1.4, 1.0, "petiole")
        p, _ = tip(path)
        n = W.unit(UP + o * 0.45)
        x = square(o, n)
        z = W.unit(np.cross(n, x))
        for i in range(9):
            b = (i - 4) * 0.66
            d = W.unit(x * math.cos(b) + z * math.sin(b) + n * 0.30)
            L = 13.0 - 0.75 * abs(i - 4)
            f.plate(p + d * (0.9 + 0.27 * L), square(n, d), d, (3.0, 0.7, 0.50 * L), "finger")
            f.plate(p + d * (0.9 + 0.76 * L) - n * 0.4, square(n, W.unit(d - n * 0.2)), W.unit(d - n * 0.2), (3.8, 0.7, 0.46 * L), "finger")
    return f.finish(11.0, heart=ROOM)


def pampas_grass():
    """Pampas grass: a fountain of narrow leaves and five plumes, each a soft flame blown to one side."""
    f = Figure()
    for k in range(30):                                    # the fountain
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        q = (k % 5) / 4
        strap(f, walk(o * 8.6 - UP * 8.0, lambda t, o=o, q=q: UP * (1.5 - 0.5 * q - (2.5 + 0.5 * q) * t ** 1.5) + o * (0.32 + 0.35 * q + 0.7 * t), 8, 6.4 + 1.0 * (k % 3)), side,
              lambda t: 2.4 * (1 - 0.72 * t ** 2), thick=0.6, part="leaf", root=k < 6, fill=0.94)
    wind = polar(1, 0.5)
    for q, (a, tall, lean, big) in enumerate(((0.2, 78.0, 0.05, 1.0), (1.6, 68.0, 0.20, 0.92), (2.9, 72.0, 0.16, 0.96), (4.1, 58.0, 0.28, 0.82), (5.3, 63.0, 0.24, 0.86))):
        o = polar(1, a)
        path = walk(o * 8.4 - UP * 7.0, lambda t: UP + o * lean * (0.6 + t) + wind * 0.30 * max(0.0, t - 0.6), 11, tall / 11)
        stalk(f, path, o, 1.3, 0.8, "cane")
        p, g = tip(path)
        spine = walk(p, lambda t: W.unit(g + wind * (0.10 + 0.75 * t) - UP * 0.35 * t), 8, 5.6 * big)
        for j, (c, h, L, t) in enumerate(spine):           # the plume: hairs that lie along it, widest a third of the way up
            r = big * 17.0 * (math.sin(math.pi * min(1.0, 0.16 + 0.84 * t)) ** 0.8) * (1 - 0.30 * t)
            x = square(wind, h)
            z = W.unit(np.cross(h, x))
            for i in range(5):
                b = (i + 0.5 * (j % 2)) * TAU / 5
                d = x * math.cos(b) + z * math.sin(b)
                e = W.unit(h * 0.95 + d * 0.85)
                f.plate(c + e * (r * 0.40 + 0.6), square(d, e), e, (r * 0.36, 0.8, r * 0.76 + 1.0), "plume")
            f.plate(c, x, h, (0.9, 0.9, L * 0.93), "cane")
    return f.finish(11.0, heart=ROOM)


def cobra_lily():
    """Cobra lilies: tubes that widen upward, bend over into a round hood, and let down a forked tongue."""
    f = Figure()
    for q, (a, tall, size) in enumerate(((0.0, 60.0, 1.0), (1.9, 47.0, 0.86), (3.3, 36.0, 0.72), (4.8, 53.0, 0.92))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = 9
        path = walk(o * 9.6 * (1.0 + 0.1 * q) - UP * 9.0, lambda t: UP + o * (0.05 + 0.30 * t * t), n, tall / n)
        m = 7
        for j, (c, g, L, t) in enumerate(path):            # the tube, each course turned a little so its ribs wind
            x = square(o, g)
            z = W.unit(np.cross(g, x))
            w = size * (1.8 + 5.2 * t ** 1.5)
            for k in range(m):
                b = k * TAU / m + 0.16 * j
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * w, d, g, (w * TAU / m * 0.86, 0.9, L * 0.94), "tube", j == 0)
        p, g = tip(path)
        R = 9.4 * size
        x = square(o, UP)
        c = p + UP * R * 0.52 + o * R * 0.42                # the hood: a ball open underneath at the front
        for i, th in enumerate((0.16, 0.56, 0.98, 1.40, 1.82)):
            count = (3, 6, 9, 10, 9)[i]
            for k in range(count):
                b = (k + 0.5 * (i % 2)) * TAU / count
                d = UP * math.cos(th) + (x * math.cos(b) + side * math.sin(b)) * math.sin(th)
                if i == 4 and math.cos(b) > 0.30:
                    continue
                u = W.unit(np.cross(d, W.unit(np.cross(UP, d))))
                f.plate(c + d * R, d, u, (R * math.sin(max(th, 0.36)) * TAU / count * 0.90, 0.9, R * 0.40), "hood")
        lip = c + o * R * 0.96 - UP * R * 0.10              # the tongue: one strap, then two that part and flare
        strap(f, walk(lip, lambda t: o * 0.30 - UP, 3, 3.4 * size), side, 5.6 * size, thick=0.8, part="tongue", fill=0.94)
        for s in (-1, 1):
            strap(f, walk(lip + W.unit(o * 0.30 - UP) * 10.2 * size + side * s * 1.6 * size, lambda t, s=s: side * s * (0.85 + 0.7 * t) - UP * (1.0 - 0.9 * t) + o * 0.12, 5, 3.9 * size), o,
                  lambda t: size * (3.6 + 3.4 * math.sin(math.pi * min(1.0, 0.1 + t)) * (1 - 0.3 * t)), thick=0.8, part="tongue", fill=0.94)
    for k in range(7):                                     # the runners it creeps by
        a = k * TAU / 7 + 0.4
        o = polar(1, a)
        strap(f, walk(o * 8.6 - UP * 10.0, lambda t, o=o: o - UP * 0.06, 4, 4.8), polar(1, a + math.pi / 2), lambda t: 4.4 - 2.4 * t, thick=1.4, part="runner", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def orchid():
    """A moth orchid: two arching sprays of flat faces, each three narrow sepals, two great round petals and a lip."""
    f = Figure()

    def face(p, n, up, size):
        x = W.unit(np.cross(up, n))
        y = W.unit(np.cross(n, x))
        for b in (math.pi / 2, math.pi / 2 + 2.22, math.pi / 2 - 2.22):       # sepals: one up, two down
            d = x * math.cos(b) + y * math.sin(b)
            for i, (at, w) in enumerate(((0.40, 0.34), (0.74, 0.44), (1.06, 0.26))):
                f.plate(p + d * size * at - n * 0.6, n, d, (size * w, 0.7, size * 0.32), "sepal")
        for s in (-1, 1):                                  # petals: fans of five, wider than they are long
            for at, long, n_ribs, spread in ((0.36, 0.34, 3, 0.56), (0.72, 0.36, 4, 0.52), (1.05, 0.28, 5, 0.36)):
                for i in range(n_ribs):                    # courses that keep pace with the width, so the petal is whole
                    b = 0.18 + (i - (n_ribs - 1) / 2) * spread
                    d = x * s * math.cos(b) + y * math.sin(b)
                    e = W.unit(d + n * 0.10)
                    f.plate(p + e * size * at + n * 0.5, square(n, e), e, (size * at * spread * 0.92, 0.8, size * long * 0.93), "petal")
        for s in (-1, 1):                                  # the lip: a cup that comes forward, and two whiskers
            e = W.unit(x * s * 0.8 + n * 0.9 - y * 0.2)
            f.plate(p + e * size * 0.24 + n * 0.8, square(y, e), e, (size * 0.26, 0.8, size * 0.32), "lip")
            e = W.unit(x * s * 0.7 - y * 0.7 + n * 0.25)
            f.plate(p - y * size * 0.52 + n * size * 0.30 + e * size * 0.13, square(n, e), e, (size * 0.10, 0.5, size * 0.26), "lip")
        e = W.unit(n * 0.7 - y)
        f.plate(p + e * size * 0.30 + n * 0.8, square(n, e), e, (size * 0.24, 0.9, size * 0.40), "lip")

    look = polar(1, math.pi / 2)                           # every face turns this way
    for q, (a, tall, count, size) in enumerate(((0.12, 118.0, 3, 21.0), (math.pi - 0.2, 84.0, 2, 18.5))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = 22
        path = walk(o * 8.4 - UP * 7.0, lambda t: UP * math.cos(2.1 * t ** 1.5) + o * (0.10 + math.sin(2.1 * t ** 1.5)), n, tall / n)
        stalk(f, path, side, 2.0, 1.1)
        far, back = np.array([99.0, 99.0, 99.0]), []
        for c, g, L, t in reversed(path[:-2]):             # from the tip down, each a face's width from the last
            if len(back) < count and np.linalg.norm(c - far) > size * 1.80:
                back.append((c, g))
                far = c
        for i, (c, g) in enumerate(back):
            big = size * (0.80 + 0.20 * min(1.0, i / 2))
            d = W.unit(look * 0.8 - UP * 0.6)
            f.plate(c + d * 2.6, square(g, d), d, (1.0, 1.0, 4.0), "pedicel")
            face(c + d * 5.0 + look * 0.8, W.unit(look - UP * 0.10), UP, big)
        p, g = tip(path)
        for i in range(3):                                 # the buds at the end
            f.plate(p + g * (1.6 + 3.0 * i) - UP * 1.0, side, g, (3.0 - 0.7 * i, 2.6 - 0.6 * i, 3.4 - 0.6 * i), "bud")
    for k in range(6):                                     # broad leaves, two by two
        a = 0.9 + (k % 2) * math.pi + (k // 2) * 0.62
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 9.0 - UP * (8.0 - 1.2 * (k // 2)), lambda t, o=o, k=k: o + UP * (0.55 + 0.12 * (k // 2) - 1.15 * t), 5, 6.4), side,
              lambda t: 13.0 * math.sin(math.pi * min(1.0, 0.20 + 0.76 * t)) ** 0.6, lanes=2, thick=1.0, keel=0.22, root=k < 2, fill=0.94)
    for k in range(5):                                     # roots that hold on to the air
        a = k * TAU / 5 + 0.3
        o = polar(1, a)
        stalk(f, walk(o * 8.4 - UP * 9.0, lambda t, o=o, k=k: o * (0.7 - 0.3 * t) - UP * (0.5 + 0.8 * t) + polar(1, a + math.pi / 2) * 0.5 * math.sin(4 * t + k), 5, 4.2), o, 1.6, 0.9, "aerial")
    return f.finish(11.0, heart=ROOM)


def ginkgo():
    """A ginkgo: an upright trunk, short level boughs, and at every end a cluster of fans with a notch in each."""
    f = Figure()

    def fan(p, d, n, size):
        x = W.unit(np.cross(n, d))
        f.plate(p + d * size * 0.22, n, d, (0.7, 0.6, size * 0.42), "petiole")
        q = p + d * size * 0.42
        for at, long, n_ribs, spread in ((0.36, 0.40, 2, 0.78), (0.80, 0.42, 6, 0.33)):
            for i in range(n_ribs):                        # two whole at the neck, six at the rim, the notch in the middle
                m = i - (n_ribs - 1) / 2
                b = m * spread + (math.copysign(0.09, m) if n_ribs > 2 else 0.0)
                e = W.unit(d * math.cos(b) + x * math.sin(b) + n * 0.10 * math.cos(2 * b))
                f.plate(q + e * size * at, square(n, e), e, (size * at * spread * 0.92, 0.7, size * long * 0.93), "fan")

    trunk = walk(polar(8.6, 0.0) - UP * 9.0, lambda t: UP + polar(1, 0.0) * (-0.22 * math.sin(math.pi * t) + 0.04), 15, 6.8)
    for j, (c, g, L, t) in enumerate(trunk):
        for k in range(4):
            d = polar(1, k * TAU / 4 + 0.12 * j)
            w = 3.0 * (1 - 0.78 * t)
            f.plate(c + d * w * 0.7, d, g, (w * 1.25, w * 0.5 + 0.4, L * 0.93), "trunk", j == 0)
    for k in range(4):
        a = k * TAU / 4 + 0.6
        stalk(f, walk(polar(8.6, 0.0) - UP * 8.0 + polar(2.0, a), lambda t, a=a: polar(1, a) - UP * 0.35, 3, 4.4), polar(1, a + math.pi / 2), 3.0, 1.2, "trunk")
    for i in range(11):                                    # boughs, long below and short above
        t = i / 10
        a = i * W.GOLDEN + 0.7
        o = polar(1, a)
        c = trunk[4 + round(9 * t)][0]
        long = 34.0 * (1 - 0.72 * t)
        n = max(2, round(long / 8))
        path = walk(c + o * 1.5, lambda s: o + UP * (0.28 + 0.75 * t + 0.25 * s), n, long / n)
        stalk(f, path, UP, 1.9 * (1 - 0.5 * t), 0.9, "bough", False)
        for j in range(n):
            e, g, L, s = path[j]
            for m in ((1 if j % 2 else -1,) if j else ()):
                d = W.unit(polar(1, a + m * (1.25 - 0.4 * s)) + UP * 0.35)
                fan(e + d * 0.8, d, W.unit(UP - d * 0.35), 12.0)
        p, g = tip(path)
        for m in (-1.0, 0.1, 1.1):
            d = W.unit(polar(1, a + m) + UP * (0.45 + 0.5 * t))
            fan(p, d, W.unit(UP * 1.0 - o * 0.55), 13.5)
    return f.finish(11.0, heart=ROOM)


SPECIES = {
    "Lupin": (lupin, "spires of small flowers over leaves like open hands",
        "Spires of small flowers, open at the bottom and still shut at the top, over leaves like open hands. It fills the bare places first. Each element is its own plant."),
    "PampasGrass": (pampas_grass, "a fountain of thin leaves and tall pale plumes",
        "A fountain of thin leaves with five tall plumes standing in it, all blown the same way. You can read the wind off it from far away. Each element is its own plant."),
    "CobraLily": (cobra_lily, "winding tubes that end in a hood and a forked tongue",
        "Winding tubes that rise, bend over into a hood and let down a forked tongue. The way in is easy to find. Each element is its own plant."),
    "Orchid": (orchid, "two arching sprays of flat round faces",
        "Two arching sprays of flat round faces, and they all look the same way. Whatever they are looking at is behind you. Each element is its own plant."),
    "Ginkgo": (ginkgo, "a small upright tree covered in notched fans",
        "A small upright tree covered in fans, each with a notch in the middle. It drops them all on the same day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
