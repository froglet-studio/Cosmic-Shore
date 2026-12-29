#!/usr/bin/env python3
"""Four plants with one clear outline each (FigureFlora).

    python3 Tools/Build/open_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Acacia stands on dry open ground, MonkeyPuzzle stands over a cold forest, Poppy fills a meadow, TubeSponge grows on the floor of the sea.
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


def acacia():
    """An umbrella thorn: a leaning trunk that opens like a hand and holds one flat roof of leaves in layers."""
    f = Figure()

    def limb(p, go, bend, steps, step, thick, thin, part="limb", root=False):
        path = walk(p, lambda t: W.unit(go * (1 - t) + bend * t), steps, step)
        for j, (c, g, L, t) in enumerate(path):
            f.plate(c, square(polar(1, 0.4), g), g, (thick + (thin - thick) * t, (thick + (thin - thick) * t) * 0.8, L * 0.93), part, root and j == 0)
        c, g, L, _ = path[-1]
        return c + g * L / 2, g

    for k in range(3):                                     # the trunk: three strands that lean together and twist round the crystal
        a = k * TAU / 3 + 0.4
        o = polar(1, a)
        for j, (c, g, L, t) in enumerate(walk(o * 10.4 - UP * 9.0, lambda t, o=o, a=a: UP - o * (1.05 * max(0.0, t - 0.40) ** 0.8) + polar(0.20, a + math.pi / 2), 7, 4.6)):
            f.plate(c, square(o, g), g, (5.4 - 1.6 * t, 2.4, L * 0.93), "trunk", j == 0)
    fork = UP * 21.0
    roof = 60.0
    for k in range(6):
        a = k * TAU / 6 + 0.22 * math.sin(2.7 * k)
        o = polar(1, a)
        far = 1.0 + 0.16 * math.sin(3.1 * k + 1.0)
        p, g = limb(fork + o * 2.6, W.unit(UP + o * 0.45), W.unit(UP * 0.72 + o), 4, 6.0, 3.0, 2.0)
        for s in (-1, 1):
            b = a + s * 0.30
            q, h = limb(p, g, W.unit(UP * 0.42 + polar(1, b)), 3, 5.4 * far, 1.9, 1.2)
            for u in (-1, 0, 1):                           # twigs that turn up into the roof, and a flat cloud on each
                c = b + u * 0.24 * (1 if s * u >= 0 else 0.8)
                reach = (30.0 + 12.0 * abs(u - 0.4 * s)) * far
                end = polar(reach, c) + UP * (roof - 0.0045 * reach * reach + 1.6 * math.sin(2.0 * k + u))
                way = end - q
                d = float(np.linalg.norm(way))
                way = way / d
                for i in range(2):
                    f.plate(q + way * d * (i + 0.5) / 2, square(polar(1, c), way), way, (0.9, 0.9, d / 2 * 0.92), "twig")
                for i in range(8):
                    z = i * W.GOLDEN + k + u
                    r = 2.9 * math.sqrt(i + 0.4)
                    v = polar(1, z)
                    lay = W.unit(UP + v * 0.10)
                    f.plate(end + v * r + UP * (1.2 + 0.5 * (i % 2)), lay, square(v, lay), (3.3, 0.8, 4.6), "leaf")
    for i in range(14):                                    # the middle of the roof
        z = i * W.GOLDEN
        r = 5.2 * math.sqrt(i + 0.6)
        v = polar(1, z)
        f.plate(v * r + UP * (roof + 1.4 + 0.6 * (i % 2)), UP, v, (4.0, 0.8, 5.4), "leaf")
    return f.finish(12.0, heart=ROOM)


def monkey_puzzle():
    """A monkey puzzle: one straight bare mast, and near its top a dome of long scaly ropes that droop, then turn up at the ends."""
    f = Figure()
    for k in range(5):                                     # the foot: five roots that close into the mast over the crystal
        o = polar(1, k * TAU / 5)
        for j, (c, g, L, t) in enumerate(walk(o * 11.4 - UP * 9.0, lambda t, o=o: UP - o * (0.95 * max(0.0, t - 0.42) ** 0.7), 6, 4.6)):
            f.plate(c, square(o, g), g, (5.0 - 1.2 * t, 1.8, L * 0.93), "root", j == 0)
    y0, y1 = 17.0, 104.0
    n = 15
    for j in range(n):                                     # the mast: a square post, turned a little at every course
        y = y0 + (y1 - y0) * (j + 0.5) / n
        w = 5.4 - 2.8 * j / n
        f.plate(UP * y, polar(1, 0.42 * j), UP, (w, w, (y1 - y0) / n * 0.93), "mast")
    tiers = 8
    for q in range(tiers):                                 # the ropes: long and hanging below, short and lifted above
        u = q / (tiers - 1)
        m = 7 if q < 5 else 5
        for k in range(m):
            a = (k + 0.5 * (q % 2)) * TAU / m + 0.13 * math.sin(2.9 * k + q)
            o = polar(1, a)
            long = (41.0 - 27.0 * u ** 1.5) * (1 + 0.08 * math.sin(3.7 * k + 2 * q))
            steps = max(3, round(long / 5.0))
            fall = 0.75 - 1.75 * u
            path = walk(o * 2.0 + UP * (56.0 + 46.0 * u), lambda t, o=o, fall=fall: o + UP * (0.25 - fall * math.sin(math.pi * min(1.0, 0.95 * t + 0.1)) * 1.1 + 1.25 * max(0.0, t - 0.72) / 0.28), steps, long / steps)
            for j, (c, g, L, t) in enumerate(path):
                w = 3.1 - 0.9 * t
                for s in (0, 1):                           # scales: two crossed plates, the second half a step on
                    x = square(UP, g) if s == 0 else W.unit(np.cross(g, square(UP, g)))
                    f.plate(c + g * L * (0.25 * s), x, g, (w, 0.9, L * 0.86), "rope")
    for k in range(4):                                     # the leader and its last four fingers
        o = polar(1, k * TAU / 4 + 0.3)
        g = W.unit(UP + o * 0.55)
        f.plate(UP * (y1 + 1.0) + g * 4.4, square(o, g), g, (2.4, 1.0, 7.6), "rope")
    return f.finish(12.0, heart=ROOM)


def poppy():
    """Poppies: three open bowls at three heights on wiry stems, a bud hanging its head, a crowned seed pot, feathery leaves."""
    f = Figure()

    def stem(a, tall, sway, n=9, nod=0.0):
        o = polar(1, a)
        path = walk(o * 8.6 - UP * 8.0, lambda t: UP + o * (0.34 * math.sin(math.pi * t) + sway * t) - UP * nod * max(0.0, t - 0.72) / 0.28, n, tall / n)
        for j, (c, g, L, t) in enumerate(path):
            f.plate(c, square(o, g), g, (1.7 - 0.5 * t, 1.7 - 0.5 * t, L * 0.93), "stem", j == 0)
        c, g, L, _ = path[-1]
        return c + g * L / 2, g, o

    for q, (a, tall, sway, size) in enumerate(((0.2, 62.0, 0.10, 17.0), (2.4, 48.0, 0.34, 15.0), (4.3, 37.0, 0.46, 13.0))):
        p, g, o = stem(a, tall, sway)
        x = square(polar(1, a), g)
        z = W.unit(np.cross(g, x))
        for ring, (n, lean0, long, wide) in enumerate(((3, 0.18, 1.0, 1.06), (3, 0.46, 0.92, 0.98))):     # six broad petals, three outside three
            for k in range(n):
                b = (k + 0.5 * ring) * TAU / n + 0.2 * q
                d = x * math.cos(b) + z * math.sin(b)
                across = W.unit(np.cross(g, d))
                for lane in (-1, 0, 1):
                    r = p + g * (0.6 + 0.6 * ring)
                    for j in range(3):                     # a bowl: each course turned up more, the rim crumpled
                        lean = lean0 + 0.46 * j + (0.10 * math.sin(5 * k + 3 * lane) if j == 2 else 0.0)
                        h = W.unit(d * math.cos(lean) + g * math.sin(lean) + across * lane * 0.40 * (1 - 0.3 * j))
                        L = size * long * (0.30, 0.36, 0.26)[j]
                        w = size * wide * (0.22, 0.34, 0.33)[j]
                        s = across * lane * w * (0.7, 0.62, 0.42)[j]
                        f.plate(r + s + h * L / 2, square(g, h), h, (w, 0.7, L * 0.94), "petal")
                        r = r + W.unit(d * math.cos(lean) + g * math.sin(lean)) * L
        f.plate(p + g * 3.4, x, g, (3.4, 3.4, 4.8), "pot")
        for k in range(8):
            b = k * TAU / 8
            h = W.unit(x * math.cos(b) + z * math.sin(b) + g * 1.3)
            f.plate(p + g * 1.6 + h * 5.4, square(g, h), h, (0.6, 0.6, 4.0), "stamen")
    p, g, o = stem(1.35, 44.0, 0.20, nod=2.4)              # the bud
    for k in range(4):
        h = W.unit(g + square(polar(1, k * TAU / 4), g) * 0.28)
        f.plate(p + g * 3.4 + square(polar(1, k * TAU / 4), g) * 1.5, square(polar(1, k * TAU / 4), g), g, (2.8, 1.2, 6.6), "bud")
    p, g, o = stem(5.4, 52.0, 0.14)                        # the seed pot and its lid
    x = square(polar(1, 0.3), g)
    z = W.unit(np.cross(g, x))
    for k in range(6):
        d = x * math.cos(k * TAU / 6) + z * math.sin(k * TAU / 6)
        f.plate(p + g * 4.4 + d * 3.0, d, g, (3.0, 1.2, 7.6), "pot")
        f.plate(p + g * 9.0 + d * 2.8, g, d, (2.6, 0.9, 5.0), "lid")
    for k in range(9):                                     # the leaves: a rib with teeth both sides
        a = k * W.GOLDEN + 0.9
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rib = walk(o * 9.0 - UP * 8.0, lambda t, o=o: UP * (1.15 - 1.5 * t) + o * 0.9, 6, 3.7)
        for j, (c, g, L, t) in enumerate(rib):
            f.plate(c, square(UP, g), g, (1.0, 0.8, L * 0.93), "rib", j == 0)
            if j > 0:
                for s in (-1, 1):
                    h = W.unit(side * s + g * 0.8)
                    M = 5.4 * math.sin(math.pi * (0.25 + 0.6 * t))
                    f.plate(c + h * (M / 2 + 0.4), square(UP, h), h, (1.3, 0.6, M), "tooth")
    return f.finish(12.0, heart=ROOM)


def tube_sponge():
    """A tube sponge: a crowd of tall hollow pipes of every height, ribbed, a little bent, each with a thick open lip."""
    f = Figure()
    pipes = [(0.2, 9.6, 74.0, 5.6), (1.35, 11.0, 52.0, 5.0), (2.5, 10.2, 62.0, 5.4), (3.6, 11.4, 38.0, 4.6), (4.7, 10.4, 56.0, 5.2), (5.7, 12.0, 29.0, 4.2)]
    for q, (a, r, tall, wide) in enumerate(pipes):
        o = polar(1, a)
        n = max(4, round(tall / 7.4))
        path = walk(o * (r + wide * 0.55) - UP * 10.0, lambda t, o=o, a=a: UP + o * (0.30 - 0.22 * t) + polar(0.16 * math.sin(3.0 * t + q), a + math.pi / 2), n, tall / n)
        m = 8
        for j, (c, g, L, t) in enumerate(path):
            x = square(o, g)
            z = W.unit(np.cross(g, x))
            w = wide * (0.74 + 0.30 * t + 0.07 * math.sin(2.4 * j + q))
            if j == n - 1:
                w *= 1.10
            for k in range(m):                             # the staves: every other one proud, so the pipe is ribbed
                b = k * TAU / m + 0.12 * j
                d = x * math.cos(b) + z * math.sin(b)
                f.plate(c + d * (w + (0.7 if k % 2 else 0.0)), d, g, (w * TAU / m * 0.84, 1.3, L * 0.94), "stave", j == 0)
        c, g, L, _ = path[-1]                              # the lip
        x = square(o, g)
        z = W.unit(np.cross(g, x))
        for k in range(m):
            b = (k + 0.5) * TAU / m
            d = x * math.cos(b) + z * math.sin(b)
            h = W.unit(np.cross(g, d))
            f.plate(c + g * (L / 2 + 0.6) + d * (wide * 1.24), g, h, (2.4, 1.5, wide * 1.24 * TAU / m * 0.94), "lip")
    for k in range(7):                                     # the crust they stand on
        a = k * TAU / 7 + 0.5
        o = polar(1, a)
        strap(f, walk(o * 9.0 - UP * 10.0, lambda t, o=o: o - UP * 0.12, 3, 5.0), polar(1, a + math.pi / 2), lambda t: 8.0 - 3.6 * t, lanes=2, thick=1.6, part="crust", root=True, fill=0.92)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Acacia": (acacia, "a leaning trunk that holds up one flat roof of leaves",
        "A trunk that opens like a hand and holds up one flat roof of leaves. The only shade for a long way, and everything knows it. Each element is its own plant."),
    "MonkeyPuzzle": (monkey_puzzle, "a bare mast with a dome of scaly ropes at the top",
        "A bare mast with a dome of scaly ropes at the top, drooping, then turning up at the ends. It was here before there was anything to puzzle. Each element is its own plant."),
    "Poppy": (poppy, "open bowls at three heights, a nodding bud and a crowned pot",
        "Open bowls at three heights, one bud still hanging its head, one seed pot already wearing its crown. A whole summer at once. Each element is its own plant."),
    "TubeSponge": (tube_sponge, "a crowd of tall hollow pipes, each with an open lip",
        "A crowd of tall hollow pipes, each a different height, each with an open lip. If the water moved through them you would hear a chord. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
