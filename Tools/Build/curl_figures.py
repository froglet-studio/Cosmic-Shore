#!/usr/bin/env python3
"""Four plants of hearts, pods, sheaves and floats (FigureFlora).

    python3 Tools/Build/curl_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Anthurium and Cocoa stand in forest shade, Lavender on open dry ground, WaterHyacinth on a pool or any flat floor. Written into
the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from showy_figures import ring
from wild_figures import ROOM, UP, strap, walk
import world as W


def heart_leaf(f, at, e, face, size, part):
    """A heart: two round shoulders behind the stalk and one point in front, in seven lanes."""
    s = W.unit(W.np.cross(face, e))
    for i in range(-3, 4):
        u = i / 3.0
        front = 1.25 - 1.05 * abs(u) ** 1.25
        back = (-0.02, -0.42, -0.50, -0.30)[abs(i)]
        cup = 0.16 * u * u - 0.04
        long = front - back
        for q in range(3):
            y = back + long * (q + 0.5) / 3
            f.plate(at + s * u * size * 0.80 + e * y * size + face * (cup - 0.14 * max(0.0, y) ** 2) * size, W.unit(face - s * 0.34 * u), W.unit(e - face * 0.26 * max(0.0, y)),
                    (size * 0.255, 1.0, size * long / 3 * 0.96), part)


def anthurium():
    """An anthurium: one flat glossy heart to a stem, tipped to look at you, and out of the notch of it a single leaning spike."""
    f = Figure()
    for k, (a, tall, size) in enumerate(((0.5, 62.0, 21.0), (2.6, 46.0, 18.0), (4.7, 54.0, 19.5))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.55 - 0.30 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 2.6 - 0.5 * t)
        at, g = tip(stem)
        face = W.unit(o * 0.95 + UP * 0.30)
        e = square(o * 0.5 - UP, face)
        heart_leaf(f, at + face * 2.6, e, face, size, "spathe")
        spike = walk(at + face * 1.2, lambda t, fc=face, e=e: fc * (1.0 - 0.3 * t) - e * (0.15 + 0.7 * t), 8, size * 1.15 / 8)
        for j, (c, h, L, t) in enumerate(spike):            # the spike: beads in rings round it
            x, z = frame(h)
            w = size * (0.115 - 0.05 * t)
            f.plate(c, x, h, (w * 1.3, w * 1.3, L), "spike")
            for i in range(5):
                v = ring(h, x, z, (i + 0.5 * (j % 2)) * TAU / 5)
                f.plate(c + v * w * 1.1, square(h, v), v, (1.7, 1.7, 1.5), "bead")
    for k in range(3):                                      # long dark hearts for leaves, lower and hanging, one in each gap
        a = 1.55 + k * TAU / 3
        o = polar(1, a)
        long = 28.0 + 5.0 * (k % 2)
        stem = walk(o * 9.6 - UP * 7.0, lambda t, o=o: UP * (1.0 - 0.45 * t) + o * (0.6 + 0.4 * t), 5, long / 5)
        stalk(f, stem, lambda t: 2.0)
        at, g = tip(stem)
        face = W.unit(UP + o * 0.60)
        heart_leaf(f, at + face * 2.0, square(o - UP * 0.4, face), face, 18.0 + 2.0 * (k % 2), "leaf")
    return f.finish(12.0, heart=ROOM)


def cocoa():
    """A cocoa tree: ridged pods as long as a forearm that hang straight off the bare trunk, under a few boughs of long drooping leaves."""
    f = Figure()

    def pod(at, out, long, r):
        ax = W.unit(out * 0.34 - UP)
        x, z = frame(ax)
        f.plate(at + out * 1.6, square(UP, out), out, (1.6, 1.6, 3.6), "stem")
        top = at + out * 3.6
        n, rows = 8, 6
        for i in range(n):
            b = i * TAU / n
            v = ring(ax, x, z, b)
            prof = [r * (0.34 + 0.72 * math.sin(math.pi * (0.10 + 0.86 * j / rows)) ** 0.8) * (1.0 if j < rows else 0.4) for j in range(rows + 1)]
            for j in range(rows):
                p, q = top + ax * long * j / rows + v * prof[j], top + ax * long * (j + 1) / rows + v * prof[j + 1]
                e = W.unit(q - p)
                f.plate((p + q) / 2, square(v, e), e, (TAU * (prof[j] + prof[j + 1]) / 2 / n * 0.80, 1.8 if i % 2 else 3.0, float(W.np.linalg.norm(q - p)) * 0.97), "pod")
        f.plate(top + ax * (long + 1.0), x, ax, (1.8, 1.8, 3.2), "tip")

    o0 = polar(1, 0.5)
    trunk = walk(o0 * 12.5 - UP * 7.0, lambda t: UP + o0 * (0.10 - 0.42 * t) + polar(1, 2.1) * 0.24 * math.sin(5.0 * t), 11, 7.6)
    stalk(f, trunk, lambda t: 7.6 - 2.6 * t, "trunk")
    for j, turn, long, r in ((2, 0.2, 17.0, 5.0), (4, 2.6, 19.0, 5.6), (5, -1.0, 16.0, 4.8), (7, 1.1, 18.0, 5.2), (8, 3.7, 15.0, 4.6)):
        c, g, L, t = trunk[j]
        pod(c + polar(3.0 - t, 0.5 + turn), polar(1, 0.5 + turn), long, r)
    for j, turn in ((3, 1.9), (6, -2.2), (6, 0.4), (7, 2.7)):         # small flowers straight off the bark
        c, g, L, t = trunk[j]
        v = polar(1, 0.5 + turn)
        at = c + v * (4.6 - t)
        x, z = frame(v)
        f.plate(at, x, v, (1.2, 1.2, 2.4), "stem")
        for i in range(5):
            d = W.unit(ring(v, x, z, i * TAU / 5) + v * 0.4)
            f.plate(at + v * 1.4 + d * 1.9, square(v, d), d, (1.6, 0.7, 2.8), "flower")
    top, _ = tip(trunk)
    for k in range(5):                                      # the crown: a fan of boughs, long leaves hanging off each in two rows
        a = 0.3 + k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bough = walk(top, lambda t, o=o: o + UP * (0.75 - 0.75 * t), 6, 5.6)
        stalk(f, bough, lambda t: 3.6 - 1.8 * t, "bough", False)
        for j, (c, g, L, t) in enumerate(bough):
            if j == 0:
                continue
            m = 1 if j % 2 else -1
            leaf = walk(c, lambda s, m=m, side=side, g=g: side * m * (1.0 - 0.35 * s) + g * 0.55 + UP * (0.15 - 1.35 * s), 5, 4.2)
            strap(f, leaf, W.unit(g - side * m * 0.5), lambda s: 8.2 * math.sin(math.pi * (0.12 + 0.78 * s)), lanes=2, thick=0.8, keel=0.22, part="leaf", fill=0.95)
        end, g = tip(bough)
        leaf = walk(end, lambda s, o=o: o + UP * (0.1 - 1.4 * s), 5, 4.4)
        strap(f, leaf, side, lambda s: 8.4 * math.sin(math.pi * (0.12 + 0.78 * s)), lanes=2, thick=0.8, keel=0.22, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def lavender():
    """Lavender: a round sheaf of thin straight stems, each ending in a spike of separate whorls with a gap below the last, over a cushion of narrow grey leaves."""
    f = Figure()
    n = 19
    for k in range(n):
        s = math.sqrt((k + 0.5) / n)
        a = k * W.GOLDEN
        o = polar(1, a)
        lean = 0.10 + 0.72 * s
        tall = 52.0 - 10.0 * s + 4.0 * math.sin(2.3 * k)
        stem = walk(o * (9.6 + 1.5 * s) - UP * 6.0, lambda t, o=o, q=lean: UP + o * q * (0.75 + 0.35 * t), 5, tall / 5)
        stalk(f, stem, lambda t: 1.5 - 0.3 * t, "stem", k % 2 == 0)
        at, g = tip(stem)
        x, z = frame(g)
        for j, d in enumerate((-7.0, 0.0, 3.0, 6.0, 9.0, 12.0)):          # one whorl alone below, then the spike
            w = (3.0, 3.6, 3.9, 3.7, 3.2, 2.4)[j]
            f.plate(at + g * d, x, g, (1.5, 1.5, 3.2), "spike")
            for i in range(5):
                v = ring(g, x, z, (i + 0.5 * (j % 2)) * TAU / 5)
                e = W.unit(v + g * 0.75)
                f.plate(at + g * d + e * w * 0.60, square(g, e), e, (2.2, 1.5, w), "bud")
        for m in (-1, 1):                                   # two little flags at the very top
            e = W.unit(g + x * 0.45 * m)
            f.plate(at + g * 14.6 + x * m * 0.9, z, e, (1.6, 0.7, 3.8), "flag")
    for k in range(34):                                     # the cushion
        a = k * W.GOLDEN + 0.7
        o = polar(1, a)
        up = 0.35 + 1.1 * ((k * 0.37) % 1.0)
        leaf = walk(o * 9.8 - UP * 6.0, lambda t, o=o, u=up: o * (1.0 + 0.3 * t) + UP * (u - 0.35 * t), 3, 5.6)
        strap(f, leaf, polar(1, a + math.pi / 2), lambda t: 2.6 - 1.2 * t, thick=0.9, part="leaf", root=k % 3 == 0, fill=0.95)
    return f.finish(12.0, heart=ROOM)


def water_hyacinth():
    """Water hyacinth: a raft of rosettes whose leaf stalks are blown up into floats, round spoon leaves above them, feathery roots below, and a loose tower of flowers in the middle."""
    f = Figure()

    def rosette(mid, r, count, turn):
        for i in range(count):
            a = turn + i * TAU / count
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            base = mid + o * r
            ax = W.unit(o * 0.55 + UP)
            x, z = frame(ax)
            for j, w in enumerate((2.2, 5.0, 6.4, 5.2, 2.4)):            # the float, a turned bulb
                f.plate(base + ax * (1.2 + 2.6 * j), x, ax, (w, w, 2.7), "float", j == 0)
            neck = walk(base + ax * 13.4, lambda t, o=o: UP + o * (0.45 + 0.2 * t), 2, 3.0)
            stalk(f, neck, lambda t: 1.9, "stem", False)
            at, g = tip(neck)
            leaf = walk(at, lambda t, o=o: UP * (1.0 - 0.75 * t) + o * (0.55 + 0.6 * t), 4, 4.1)
            strap(f, leaf, side, lambda t: 15.0 * math.sin(math.pi * (0.17 + 0.68 * t)) ** 0.75, lanes=3, thick=0.9, keel=0.24, part="leaf", fill=0.96)
            for m in (-1, 0, 1):                            # roots that hang, feathered
                d = W.unit(o * 0.25 + side * 0.35 * m - UP)
                root = walk(base - UP * 0.8, lambda t, d=d: d, 2, 4.4)
                for q, (c, h, L, t) in enumerate(root):
                    f.plate(c, side, h, (0.9, 0.9, L), "root")
                    for u in (-1, 1):
                        e = W.unit(side * u + h * 0.8)
                        f.plate(c + e * 1.5, square(o, e), e, (0.8, 0.6, 2.6), "feather")

    rosette(UP * -4.0, 10.6, 6, 0.1)
    for k in range(2):                                      # daughter plants on runners
        a = 1.15 + k * TAU / 2
        o = polar(1, a)
        run = walk(o * 15.0 - UP * 4.0, lambda t: o, 4, 3.6)
        stalk(f, run, lambda t: 1.8, "runner")
        rosette(o * 34.0 - UP * 4.0, 3.6, 4, a + 0.4)
    o = polar(1, 0.65)
    stem = walk(o * 9.8 - UP * 4.0, lambda t: UP + o * (0.05 - 0.45 * t), 7, 6.6)
    stalk(f, stem, lambda t: 3.0 - 0.6 * t)
    at, g = tip(stem)
    x, z = frame(g)
    f.plate(at + g * 15.0, x, g, (1.7, 1.7, 30.0), "spike")
    for j in range(9):                                     # the flowers: six wide petals, the top one with an eye on it
        t = j / 8
        v = ring(g, x, z, j * W.GOLDEN)
        c = at + g * (0.5 + 29.0 * t) + v * (6.4 - 3.4 * t)
        ax = W.unit(v + g * (0.15 + 0.9 * t ** 2))
        r = 11.4 - 3.4 * t
        f.plate(c - ax * 2.6, square(g, ax), ax, (1.4, 1.4, 5.0), "tube")
        y0 = square(g, ax)
        x0 = W.unit(W.np.cross(y0, ax))
        for i in range(6):
            b = i * TAU / 6
            d = W.unit(y0 * math.cos(b) + x0 * math.sin(b) + ax * 0.38)
            f.plate(c + d * r * 0.50, square(ax, d), d, (r * 0.52, 0.8, r * 0.84), "petal")
        eye = W.unit(y0 + ax * 0.38)
        f.plate(c + eye * r * 0.50 + ax * 0.9, square(ax, eye), eye, (r * 0.20, 0.9, r * 0.34), "eye")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Anthurium": (anthurium, "flat glossy hearts with one leaning spike out of each",
        "One flat glossy heart to a stem, tipped to look at you, and one spike that leans out of it. Each element is its own plant."),
    "Cocoa": (cocoa, "ridged pods that hang straight off a bare trunk, under long drooping leaves",
        "Its pods hang straight off the trunk, with no branch to hold them, and its flowers open on the bark. Each element is its own plant."),
    "Lavender": (lavender, "a round sheaf of thin stems, each ending in a spike of separate whorls",
        "A round sheaf of thin straight stems, and one whorl on each that stopped halfway up. Bees come a long way for it. Each element is its own plant."),
    "WaterHyacinth": (water_hyacinth, "a raft of rosettes on blown-up floats, with a loose tower of flowers",
        "It blows up its own stalks and floats on them, and in a fortnight there are two of it. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
