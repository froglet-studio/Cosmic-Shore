#!/usr/bin/env python3
"""One plant each for a cave, a dune, open water and a forest: lion's mane, hoodia, sargassum and spiral ginger (FigureFlora).

    python3 Tools/Build/place_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

LionsMane, Hoodia and SpiralGinger stand on the ground; Sargassum floats and may be sown in open space. Written into the
game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bold_figures import square
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W


def lions_mane():
    """A lion's mane fungus: from the broken top of a dead stump hang two great cascades of icicles, long at the front and short behind."""
    f = Figure()
    foot = polar(13.0, 0.6) - UP * 13.0
    trunk = walk(foot, lambda t: UP + polar(1, 0.6 + 3.0 * t) * 0.10, 10, 5.8)
    for j, (c, g, L, t) in enumerate(trunk):
        for i in range(5):                                  # bark in staves round a hollow stump
            b = polar(1, i * TAU / 5 + 0.12 * j)
            f.plate(c + b * 3.7, b, W.unit(g + b * 0.04), (4.7, 1.9, L * 0.94), "bark", j == 0 and i == 0)
    p, g = tip(trunk)
    for i in range(5):                                      # splinters where it broke
        b = polar(1, i * TAU / 5 + 1.5)
        L = (9.0, 5.0, 12.0, 6.0, 8.0)[i]
        f.plate(p + b * 3.6 + UP * L * 0.45, b, UP + b * 0.1, (3.4, 1.7, L), "bark")

    def mane(at, o, S, rows):
        side = W.unit(W.np.cross(UP, o))
        for r in range(rows):
            y = r / max(1, rows - 1)
            R = S * (9.0 + 7.0 * math.sin(math.pi * (0.25 + 0.6 * y)))
            n = 7 + 2 * (r % 2)
            for i in range(n):
                a = (i - (n - 1) / 2) * 2.7 / n
                b = W.unit(o * math.cos(a) + side * math.sin(a))
                c = at + b * R - UP * y * 20.0 * S
                f.plate(c + UP * 2.6 * S - b * 1.6, b, W.unit(UP * 0.7 - b * 0.8), (R * 2.6 / n, 2.0, 6.2 * S), "flesh")
                long = 2 + (r >= 1) + (r >= rows - 2) * (1 + (abs(a) < 0.7))
                for q, (e, h, L, t) in enumerate(walk(c, lambda t, b=b: -UP + b * 0.24 * (1 - t), long, 5.2 * S)):
                    w = 2.7 * S * (1 - 0.72 * (q + 0.5) / long)
                    f.plate(e, b, h, (w, w, L * 0.96), "spine")

    o = polar(1, 0.6)
    mane(trunk[9][0] + o * 2.4, o, 1.25, 5)
    o = polar(1, 0.6 + 2.1)
    mane(trunk[6][0] + o * 2.4, o, 0.75, 3)
    return f.finish(12.0, heart=ROOM)


def hoodia():
    """A hoodia: fat ribbed fingers set with thorns, and on their shoulders flowers like satellite dishes, each with a small star at the middle."""
    f = Figure()

    def dish(p, ax, R):
        x, z = frame(ax)
        f.plate(p + ax * 1.0, x, ax, (2.4, 2.4, 3.0), "star")
        for r0, r1, n, lift in ((1.4, R * 0.36, 6, 0.10), (R * 0.36, R * 0.68, 9, 0.18), (R * 0.68, R, 13, 0.30)):
            for i in range(n):
                b = ring(ax, x, z, (i + 0.5) * TAU / n)
                d = W.unit(b + ax * lift)
                r = (r0 + r1) / 2
                f.plate(p + ax * (1.0 + 0.30 * R * (r / R) ** 2) + b * r, W.unit(ax - b * lift), d, (2 * r * math.tan(math.pi / n) * 1.02, 1.0, (r1 - r0) * 0.96), "dish")
        for i in range(5):                                  # five fine points on the rim
            b = ring(ax, x, z, i * TAU / 5)
            f.plate(p + ax * (1.0 + 0.32 * R) + b * (R + 1.8), W.unit(ax - b * 0.3), W.unit(b + ax * 0.3), (1.2, 1.0, 3.6), "dish")

    fingers = ((0.3, 13, 0.06, 1.0), (2.3, 9, 0.42, 0.92), (4.4, 7, 0.62, 0.85))
    for k, (turn, tall, lean, S) in enumerate(fingers):
        o = polar(1, turn)
        post = walk(o * 13.0 - UP * 13.0, lambda t, o=o, lean=lean: UP + o * lean * (1.2 - t), tall, 5.8)
        for j, (c, g, L, t) in enumerate(post):
            x, z = frame(g)
            w = S * (4.8 if j < tall - 1 else 3.4)
            for i in range(6):
                b = ring(g, x, z, i * TAU / 6)
                f.plate(c + b * w * 0.80, b, g, (w * 0.86, 1.8, L * 0.95), "stem", j == 0 and i == 0)
                if (i + j) % 3 == 0:                        # thorns
                    f.plate(c + b * (w * 0.80 + 2.4), g, b, (0.9, 0.9, 3.6), "thorn")
        p, g = tip(post)
        f.plate(p + g * 0.8, o, g, (4.4 * S, 4.4 * S, 2.6), "stem")
        for n, (j, a, R) in enumerate(((tall - 2, 0.6, 17.0), (tall - 6, 3.0, 13.0))):
            if j < 3:
                continue
            c, g = post[j][0], post[j][1]
            b = W.unit(o * math.cos(a - 1.0) + polar(1, turn + math.pi / 2) * math.sin(a - 1.0))
            ax = W.unit(b + UP * 0.45)
            f.plate(c + b * (4.4 * S + 1.8), g, ax, (1.7, 1.7, 5.0), "stem")
            dish(c + b * (4.4 * S + 2.0) + ax * 2.6, ax, R * S)
    return f.finish(14.0, heart=ROOM)


def sargassum():
    """Sargassum: weed that never touches the ground, forked fronds going every way from the middle, long leaves, and round floats on stalks."""
    f = Figure()
    n = 8
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n
        r = math.sqrt(1 - y * y)
        o = W.unit(polar(1, k * 2.39996) * r + UP * y * 0.75)
        s = W.unit(W.np.cross(o, UP + polar(1, 1.0) * 0.2))
        v = W.unit(W.np.cross(s, o))
        long = (10, 8, 9)[k % 3]
        stem = walk(o * 9.8, lambda t, o=o, v=v, s=s: o + v * 0.45 * math.sin(4.0 * t) + s * 0.5 * t, long, 5.7)
        stalk(f, stem, lambda t: 2.0 - 0.6 * t, "stem")
        for j in range(1, long):
            c, g = stem[j][0], stem[j][1]
            m = 1 if j % 2 else -1
            a = W.unit(W.np.cross(g, v)) * m
            d = W.unit(a + g * 0.8)
            if j % 3 == 1:                                  # a float: a ball with a tiny point
                f.plate(c + d * 2.6, square(v, d), d, (0.9, 0.9, 4.0), "stem")
                R = 5.0
                e = c + d * (4.4 + R)
                x, z = frame(d)
                for i in range(5):
                    b = ring(d, x, z, i * TAU / 5)
                    for u in (-0.55, 0.55):
                        q = W.unit(b * math.cos(u) + d * math.sin(u))
                        f.plate(e + q * R, q, W.unit(d * math.cos(u) - b * math.sin(u)), (5.7, 1.1, 4.8), "float")
                f.plate(e + d * (R + 1.8), x, d, (0.9, 0.9, 3.4), "float")
            elif j % 3 == 2:                                # a leaf, long and plain
                L = 26.0 - 0.8 * j
                for q in range(4):
                    t = (q + 0.5) / 4
                    f.plate(c + d * (1.4 + L * t) - g * 1.6 * t * t, v, W.unit(d - g * 0.4 * t), ((3.6, 5.6, 4.6, 2.4)[q], 1.0, L / 4 * 0.95), "leaf")
        p, g = tip(stem)
        f.plate(p + g * 3.0, v, g, (3.6, 1.0, 6.0), "leaf")
    return f.finish(12.0, heart=ROOM)


def spiral_ginger():
    """A spiral ginger: canes that climb in a corkscrew with one leaf at every step, a staircase, and a red cone of scales at the top."""
    f = Figure()
    for k, (turn, tall, R, S) in enumerate(((0.4, 22, 9.0, 1.0), (3.1, 14, 7.0, 0.80))):
        o = polar(1, turn)
        axis = o * (22.0 if k == 0 else 20.0) - UP * 13.0
        rise, step = 5.3 * S, 5.9
        pts = []
        for j in range(tall + 1):                           # the cane itself is the spiral
            a = turn + math.pi + j * 0.50
            pts.append(axis + polar(1, a) * R * (1 - 0.35 * j / tall) + UP * rise * j)
        for j in range(tall):
            p, q = pts[j], pts[j + 1]
            g = W.unit(q - p)
            f.plate((p + q) / 2, square(UP, g), g, ((3.4 - 0.05 * j) * S, (3.4 - 0.05 * j) * S, float(W.np.linalg.norm(q - p)) * 0.95), "cane", j == 0)
            if j < 2 or j > tall - 2:
                continue
            b = W.unit(pts[j] - axis - UP * rise * j)       # one leaf to a step, straight out, broad and flat
            s = W.unit(W.np.cross(UP, b))
            L = (25.0 - 0.45 * j) * S
            for i in range(4):
                t = (i + 0.5) / 4
                d = W.unit(b + UP * (0.35 - 0.75 * t))
                f.plate(pts[j] + b * (1.8 + L * t) + UP * L * (0.35 * t - 0.40 * t * t), W.unit(W.np.cross(s, d)), d, ((6.0, 9.6, 8.6, 4.4)[i] * S, 1.2, L / 4 * 0.96), "leaf")
        p = pts[-1]
        for r in range(6):                                  # the cone
            y = r / 5
            w = S * (4.0 + 3.6 * math.sin(math.pi * (0.15 + 0.70 * y)))
            for i in range(5):
                b = polar(1, (i + 0.5 * (r % 2)) * TAU / 5)
                f.plate(p + UP * (1.5 + 3.7 * r) * S + b * w * 0.72, W.unit(b + UP * 0.25), W.unit(UP + b * 0.35), (w * 0.98, 1.4, 5.4 * S), "cone")
        for i in range(3):                                  # one flower out at a time, pale and wide
            b = polar(1, turn + (i - 1) * 0.8)
            f.plate(p + UP * 25.0 * S + b * 4.6 * S, W.unit(UP - b * 0.4), W.unit(b + UP * 0.4), (4.6 * S, 1.0, 8.0 * S), "petal")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "LionsMane": (lions_mane, "a dead stump hung with two great cascades of icicles",
        "It has not had a haircut since it was a spore. Each element is its own plant."),
    "Hoodia": (hoodia, "fat thorny fingers that carry flowers like satellite dishes",
        "It is listening for flies, on every channel. Each element is its own plant."),
    "Sargassum": (sargassum, "floating forked weed with long leaves and round floats",
        "It has no roots, no ground and no plans to look for either. Each element is its own plant."),
    "SpiralGinger": (spiral_ginger, "canes that climb in a corkscrew with a leaf at every step and a cone on top",
        "Mind the step. Mind the next one too. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
