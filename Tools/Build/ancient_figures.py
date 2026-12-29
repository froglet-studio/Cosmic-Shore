#!/usr/bin/env python3
"""Three that are gone: a tree of scales, the first plant on land and a stalked cup from the Cambrian sea (FigureFlora).

    python3 Tools/Build/ancient_figures.py [species ...] [--elements]   # pictures, as fungi_figures.py makes them

All three stand on the ground; Dinomischus was an animal rooted like a flower, and lives here as a plant because it cannot leave its spot.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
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


def scale_tree():
    """A scale tree: a straight pole tiled all over in diamonds, that forks in two again and again only at the very top, each end a brush with a cone."""
    f = Figure()
    mid = polar(18.0, 0.8)
    tall, rows, count = 86.0, 16, 7
    for j in range(rows):                                   # diamonds in a spiral, each row set half a scale round
        y = -6.0 + tall * (j + 0.5) / rows
        r = 6.8 - 3.0 * j / rows
        for i in range(count):
            v = polar(1, (i + 0.5 * (j % 2)) * TAU / count)
            f.plate(mid + v * r + UP * y, v, W.unit(UP + polar(1, (i + 0.5 * (j % 2)) * TAU / count + math.pi / 2) * 0.62), (TAU * r / count * 0.72, 1.8, tall / rows * 0.98), "scale", j == 0)
            if j % 2 == 0:
                f.plate(mid + v * (r + 1.3) + UP * y, v, UP, (0.9, 0.9, 1.8), "scar")
    for k in range(4):                                      # roots that fork flat along the ground
        a = 0.8 + (k + 0.5) * TAU / 4
        o = polar(1, a)
        root = walk(mid + o * 6.4 - UP * 4.4, lambda t, o=o: o - UP * (0.34 - 0.30 * t), 3, 4.6)
        stalk(f, root, lambda t: 4.2 - 1.2 * t, "root")
        for m in (-1, 1):
            v = polar(1, a + m * 0.5)
            stalk(f, walk(tip(root)[0], lambda t, v=v: v - UP * 0.06, 3, 4.2), lambda t: 2.6 - 1.2 * t, "root", False)

    def fork(at, heading, long, wide, deep, turn):
        limb = walk(at, lambda t: heading + UP * 0.25 * t, 3, long / 3)
        stalk(f, limb, lambda t: wide * (1.0 - 0.25 * t), "bough", False)
        end, g = tip(limb)
        if deep == 0:                                       # a brush of long thin leaves, and a cone in the middle of it
            x, z = frame(g)
            for i in range(9):
                v = ring(g, x, z, i * TAU / 9)
                blade = walk(end + v * 0.8, lambda t, v=v, g=g: g * (0.9 - 0.5 * t) + v * 0.8 - UP * 0.9 * t, 3, 4.6)
                stalk(f, blade, lambda t: 1.3 - 0.5 * t, "leaf", False)
            for i in range(2):
                f.plate(end + g * 3.4, ring(g, x, z, i * TAU / 4), g, (3.4, 2.4, 8.0), "cone")
            return
        side = polar(1, turn)
        for m in (-1, 1):
            fork(end, W.unit(g + side * m * 0.80 + UP * 0.10), long * 0.78, wide * 0.72, deep - 1, turn + 1.45)

    fork(mid + UP * (tall - 7.0), W.unit(UP + polar(1, 0.8) * 0.05), 17.0, 5.0, 3, 0.8)
    return f.finish(12.0, heart=ROOM)


def cooksonia():
    """Cooksonia: a thicket of bare green forks with no leaf anywhere, every tip a small flared trumpet."""
    f = Figure()

    def grow(at, heading, long, wide, deep, turn):
        limb = walk(at, lambda t: heading + UP * 0.35 * t, 3, long / 3)
        stalk(f, limb, lambda t: wide * (1.0 - 0.2 * t), "fork", deep == 3)
        end, g = tip(limb)
        if deep == 0:
            g = W.unit(g + UP * 0.6)
            x, z = frame(g)
            for (w0, y0), (w1, y1) in (((0.30, 0.0), (0.55, 3.4)), ((0.55, 3.4), (1.0, 5.6))):
                n = 5 if w1 < 0.9 else 8
                for i in range(n):
                    v = ring(g, x, z, i * TAU / n)
                    p, q = end + g * y0 + v * 4.6 * w0, end + g * y1 + v * 4.6 * w1
                    e = W.unit(q - p)
                    f.plate((p + q) / 2, square(v, e), e, (TAU * 4.6 * (w0 + w1) / 2 / n * 0.95, 1.0, float(W.np.linalg.norm(q - p)) * 0.95), "cup")
            for i in range(6):
                v = ring(g, x, z, (i + 0.5) * TAU / 6)
                f.plate(end + g * 5.4 + v * 2.1, g, v, (2.1, 1.2, 3.4), "lid")
            return
        side = polar(1, turn)
        for m in (-1, 1):
            grow(end, W.unit(g + side * m * (0.62 + 0.10 * deep / 3)), long * (0.84 if m > 0 else 0.72), wide * 0.80, deep - 1, turn + 1.25)

    for k, (a, r0, long) in enumerate(((0.2, 9.0, 23.0), (1.6, 11.0, 17.0), (2.9, 9.5, 20.0), (4.2, 11.0, 15.0), (5.3, 9.5, 21.0))):
        o = polar(1, a)
        grow(o * r0 - UP * 7.0, W.unit(UP + o * 0.38), long, 2.7, 3 if k % 2 == 0 else 2, a + 0.8) if k % 2 == 0 else grow_low(f, grow, o, r0, long, a)
    return f.finish(12.0, heart=ROOM)


def grow_low(f, grow, o, r0, long, a):
    """A shorter clump: one bare stem, then two forks. Its stem is a root limb of its own."""
    stem = walk(o * r0 - UP * 7.0, lambda t: UP + o * 0.5, 2, 4.0)
    stalk(f, stem, lambda t: 2.6)
    grow(tip(stem)[0], W.unit(UP + o * 0.5), long, 2.3, 2, a + 0.8)


def dinomischus():
    """Dinomischus: goblets on long thin stems, each cup ringed with stiff blades that stand up like a crown, and a small bulb at the foot."""
    f = Figure()
    for k, (a, r0, tall, size) in enumerate(((0.3, 9.5, 66.0, 1.15), (1.7, 12.0, 38.0, 0.8), (2.9, 9.5, 54.0, 1.0), (4.0, 13.0, 28.0, 0.7), (5.2, 10.0, 46.0, 0.9))):
        o = polar(1, a)
        foot = o * r0 - UP * 7.0
        stem = walk(foot, lambda t, o=o, k=k: UP + o * (0.36 - 0.30 * t) + polar(1, a + 1.6) * 0.16 * math.sin(4.0 * t + k), 9, tall / 9)
        stalk(f, stem, lambda t: 1.7 + 0.5 * t)
        for i in range(5):                                  # the bulb that holds it
            v = polar(1, a + i * TAU / 5)
            f.plate(foot + v * 1.8 + UP * 0.6, v, UP, (2.2, 1.0, 3.6), "bulb")
        c, g = tip(stem)
        x, z = frame(g)
        n = 9
        for (w0, y0), (w1, y1) in (((0.22, 0.0), (0.72, 4.6)), ((0.72, 4.6), (0.92, 10.0))):
            for i in range(n):
                v = ring(g, x, z, i * TAU / n)
                p, q = c + (g * y0 + v * 7.0 * w0) * size, c + (g * y1 + v * 7.0 * w1) * size
                e = W.unit(q - p)
                f.plate((p + q) / 2, square(v, e), e, (TAU * 7.0 * size * (w0 + w1) / 2 / n * 0.92, 1.2, float(W.np.linalg.norm(q - p)) * 0.95), "cup")
        for i in range(n):                                  # two rings of blades: the outer lean out, the inner stand
            for lean, y, long, r in ((0.55, 9.8, 15.0, 6.6), (0.08, 9.6, 11.0, 4.6)):
                v = ring(g, x, z, (i + (0.5 if lean < 0.3 else 0.0)) * TAU / n)
                blade = walk(c + (g * y + v * r) * size, lambda t, v=v, lean=lean: g + v * (lean + 0.35 * t), 3, long * size / 3)
                strap(f, blade, W.unit(W.np.cross(g, v)), lambda t: size * 3.9 * (1.0 - 0.62 * t), lanes=1, thick=0.9, part="blade", fill=0.95)
        for i in range(3):                                  # the mouth
            f.plate(c + g * 8.0 * size, ring(g, x, z, i * TAU / 6), g, (3.4 * size, 1.4, 5.0 * size), "mouth")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "ScaleTree": (scale_tree, "a straight pole tiled in diamonds that forks only at the very top, each end a brush with a cone",
        "A pole tiled all over in diamonds that waits until the very top and then forks, and forks, and forks. Most of the world's coal used to be this. Each element is its own plant."),
    "Cooksonia": (cooksonia, "a thicket of bare forks with no leaves, every tip a small flared cup",
        "Bare forks, no leaves, and a small cup on every tip. It was the first one out of the water and did not know yet what else to bring. Each element is its own plant."),
    "Dinomischus": (dinomischus, "goblets on long thin stems, each ringed with stiff blades",
        "Goblets on long thin stems, each with a crown of blades. It may have been an animal. It stood very still about it. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
