#!/usr/bin/env python3
"""Two giants: a palm that walks on stilts, and a weed with umbrellas made of umbrellas (FigureFlora).

    python3 Tools/Build/stride_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

StiltPalm and Hogweed stand on the ground.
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


def stilt_palm():
    """A walking palm: a slim trunk that never reaches the ground, held up in the air by a tent of leaning stilts, with a crown of ragged feather leaves."""
    f = Figure()
    top_y = 34.0
    for k in range(9):                                      # the stilts, from a wide ring on the ground up to the trunk
        a = 0.2 + k * TAU / 9
        o = polar(1, a)
        r0 = 25.0 + 4.0 * (k % 3)
        foot = o * r0 - UP * 9.0
        head = o * 3.6 + UP * (top_y - 3.2 * (k % 3))
        n = 8
        span = head - foot
        stilt = walk(foot, lambda t, span=span, o=o: W.unit(span) + UP * 0.38 * (0.5 - t) * -1 + o * 0.24 * (0.5 - t) * -1, n, float(W.np.linalg.norm(span)) / n)
        for j, (c, g, L, t) in enumerate(stilt):
            f.plate(c, square(o, g), g, (3.0 - 0.5 * t, 3.0 - 0.5 * t, L * 0.95), "stilt", j == n // 3)
            if j in (1, 2, 3) and k % 2 == 0:               # blunt spikes on the stilts
                d = W.unit(square(o, g))
                f.plate(c + d * 2.7, g, d, (1.2, 1.2, 2.4), "spike")
    trunk = walk(UP * (top_y - 1.0), lambda t: UP + polar(1, 0.9) * 0.28 * math.sin(2.2 * t), 9, 5.4)
    for j, (c, g, L, t) in enumerate(trunk):
        f.plate(c, square(polar(1, 0.3), g), g, (6.0 - 1.6 * t, 6.0 - 1.6 * t, L * 0.90), "trunk")
    c, g = tip(trunk)
    shaft = walk(c, lambda t: g, 2, 5.0)                    # the smooth green neck below the crown
    stalk(f, shaft, lambda t: 5.6 - 1.4 * t, "neck", False)
    crown, _ = tip(shaft)
    for k in range(8):
        a = 0.5 + k * TAU / 8
        o = polar(1, a)
        long = 9 if k % 2 else 8
        rib = walk(crown, lambda t, o=o, k=k: o * (0.65 + 0.7 * t) + UP * (1.05 - 0.25 * (k % 2) - 2.0 * t), long, 4.8)
        stalk(f, rib, lambda t: 2.2 - 1.0 * t, "rib", False)
        for j in range(1, long):                            # wide torn leaflets, like fish tails
            c, g, L, t = rib[j]
            b = W.unit(W.np.cross(g, UP))
            w = 9.6 * math.sin(math.pi * (0.20 + 0.66 * t))
            for m in (-1, 1):
                d = W.unit(b * m + g * 0.45 - UP * 0.28)
                f.plate(c + d * (1.2 + w / 2), square(UP, d), d, (4.0, 0.9, w), "leaflet")
    for k in range(3):                                      # and under it, strings of small fruit
        o = polar(1, 0.9 + k * TAU / 3)
        arm = walk(trunk[-1][0], lambda t, o=o: o * 1.0 + UP * (0.5 - 1.9 * t), 5, 3.6)
        stalk(f, arm, lambda t: 1.6, "rib", False)
        for c, g, L, t in arm[1:]:
            for m in (-1, 1):
                f.plate(c + W.unit(W.np.cross(g, UP)) * m * 2.4 - UP * 0.6, o, UP, (2.7, 2.7, 2.7), "fruit")
    return f.finish(12.0, heart=ROOM)


def hogweed():
    """A giant hogweed: a thick ribbed stem, huge jagged leaves low down, and at the top a wide umbrella whose every spoke ends in a smaller umbrella of flowers."""
    f = Figure()

    def umbrella(c, ax, R, spokes, small):
        x, z = frame(ax)
        for i in range(spokes):
            for layer in (0, 1):
                if layer and i % 2:
                    continue
                v = ring(ax, x, z, (i + 0.5 * layer) * TAU / spokes)
                reach = R * (1.0 if layer == 0 else 0.48)
                spoke = walk(c, lambda t, v=v, layer=layer, ax=ax: v * (1.0 if layer == 0 else 0.5) + ax * (0.95 - 0.75 * t), 4, reach * (1.18 if layer == 0 else 1.45) / 4)
                stalk(f, spoke, lambda t: 1.5, "spoke", False)
                e, g = tip(spoke)
                n = W.unit(ax + v * (0.35 if layer == 0 else 0.10))
                p, q = frame(n)
                f.plate(e + n * 0.9, n, p, (small * 0.8, 1.2, small * 0.8), "flower")
                for s in range(6):                          # a flat dome of flowers
                    d = ring(n, p, q, s * TAU / 6)
                    f.plate(e + d * small * 0.86 + n * 0.3, W.unit(n + d * 0.35), d, (small * 0.72, 1.2, small * 0.72), "flower")

    for k, (a, r0, tall, R, spokes) in enumerate(((0.5, 11.0, 14, 25.0, 11), (2.7, 11.5, 8, 17.0, 9), (4.6, 11.5, 10, 19.0, 9))):
        o = polar(1, a)
        stem = walk(o * r0 - UP * 8.0, lambda t, o=o, k=k: UP + o * (0.04 + (0.16 if k == 0 else 0.55) * t), tall, 6.0)
        w0 = 5.2 if k == 0 else 4.0
        for j, (c, g, L, t) in enumerate(stem):
            f.plate(c, square(o, g), g, (w0 - 1.6 * t, w0 - 1.6 * t, L * 0.93), "stem", j == 0)
        c, g = tip(stem)
        umbrella(c, W.unit(g + UP * 0.4), R, spokes, 5.0 if k == 0 else 4.2)
        for i in range(2):                                  # the leaves: a midrib with jagged blades each side
            v = W.unit(o + polar(1, a + (i - 0.5) * 2.0) * 1.1)
            rib = walk(stem[1 + i][0], lambda s, v=v: v + UP * (0.75 - 1.15 * s), 6, 5.0)
            stalk(f, rib, lambda s: 2.2 - 1.0 * s, "rib", False)
            for j in range(2, 6):
                p, h, L, s = rib[j]
                b = W.unit(W.np.cross(UP, h))
                for m in (-1, 1):
                    d = W.unit(b * m + h * 0.55)
                    long = (0, 0, 11.0, 13.0, 10.0, 7.0)[j]
                    f.plate(p + d * (1.0 + long * 0.32), square(UP, d), d, (5.0, 1.0, long * 0.62), "leaf")
                    f.plate(p + d * (1.0 + long * 0.82), square(UP, d), d, (2.7, 1.0, long * 0.36), "leaf")
            e, h = tip(rib)
            f.plate(e + h * 3.0, square(UP, h), h, (4.0, 1.0, 6.0), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "StiltPalm": (stilt_palm, "a slim palm held off the ground by a tent of leaning stilts, with a crown of ragged feather leaves",
        "A palm on a tent of stilts. They say it walks. Look away and look back. Each element is its own plant."),
    "Hogweed": (hogweed, "thick stems with huge jagged leaves, each holding up an umbrella made of smaller umbrellas",
        "An umbrella made of umbrellas, twice as tall as it needs to be. Don't touch the sap. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
