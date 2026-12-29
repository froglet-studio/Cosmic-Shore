#!/usr/bin/env python3
"""Two plants for a hand lens, made large: a floating fern covered in whisks, and a clubmoss with candelabra cones (FigureFlora).

    python3 Tools/Build/lens_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Clubmoss stands on the ground. Salvinia floats: its leaves lie level round the crystal and its feathery roots hang below.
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
from wild_figures import ROOM, UP, walk
import world as W


def salvinia():
    """A Salvinia: folded floating leaves in pairs, their tops covered in rows of tiny egg-beaters, and a feathery beard of roots hanging under them."""
    f = Figure()
    for k in range(3):                                      # three pairs of leaves, on short runners
        a = 0.3 + k * TAU / 3
        o = polar(1, a)
        side = W.unit(W.np.cross(UP, o))
        runner = walk(o * 9.5 - UP * 3.0, lambda t, o=o: o + UP * 0.10, 2, 4.0)
        stalk(f, runner, lambda t: 2.4, "runner")
        base, _ = tip(runner)
        for m in (-1, 1):                                   # each leaf a keeled oval, lifted along its two edges
            d = W.unit(o * 0.72 + side * m * 0.92)
            b = W.unit(W.np.cross(UP, d))
            rows = 6
            for j in range(rows):
                t = (j + 0.5) / rows
                w = 13.0 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.6
                c = base + d * (3.0 + 5.4 * j)
                for q in (-1, 1):
                    out = W.unit(b * q + UP * 0.50)
                    p = c + out * (w * 0.5 + 0.5)
                    f.plate(p, W.unit(W.np.cross(out, d)), d, (w * 0.94, 1.2, 5.1), "leaf")
                    if j == (1 if q > 0 else 3) or (j == 5 and q > 0):   # an egg-beater: a stalk, four bowed wires, a knob
                        n = W.unit(W.np.cross(d, out) * q)
                        n = W.unit((n if n[1] > 0 else -n) + UP * 0.5)
                        s = p + n * 0.8
                        for y in (2.0, 5.2):
                            f.plate(s + n * y, d, n, (1.6, 1.6, 3.0), "whisk")
                        x, z = frame(n)
                        for i in range(4):
                            v = ring(n, x, z, i * TAU / 4)
                            f.plate(s + n * 8.6 + v * 2.3, W.unit(v - n * 0.8), W.unit(n + v * 0.8), (1.3, 1.1, 4.4), "whisk")
                            f.plate(s + n * 12.6 + v * 3.9, v, n, (1.3, 1.1, 3.4), "whisk")
                            f.plate(s + n * 16.4 + v * 2.3, W.unit(v + n * 0.8), W.unit(n - v * 0.8), (1.3, 1.1, 4.4), "whisk")
                        f.plate(s + n * 19.4, d, n, (2.4, 2.4, 2.0), "whisk")
        for i in range(3):                                  # the beard
            v = W.unit(o + side * (i - 1) * 0.7)
            root = walk(base - UP * 2.4 + v * 1.2 + side * (i - 1) * 2.6, lambda t, v=v: -UP + v * 0.35 * (1 - t), (6, 8, 5)[i], 4.6)
            for j, (c, g, L, t) in enumerate(root):
                f.plate(c, square(v, g), g, (1.5, 1.5, L * 0.93), "root")
                if j:
                    for q in (-1, 1):
                        e = W.unit(W.np.cross(g, v) * q + g * 0.7)
                        f.plate(c + e * 3.0, square(v, e), e, (1.0, 0.9, 4.4 - 2.0 * t), "root")
    return f.finish(12.0, heart=ROOM)


def clubmoss():
    """A clubmoss: long scaly runners snaking over the ground, and rising from them bristly stems that end in pale candelabras of upright cones."""
    f = Figure()
    for k in range(3):
        a = 0.5 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        runner = walk(o * 10.5 - UP * 6.0, lambda t, o=o, side=side: o * 0.8 + side * 1.0 * math.cos(6.5 * t) + UP * 0.10 * math.sin(9 * t), 10, 5.6)
        for j, (c, g, L, t) in enumerate(runner):
            f.plate(c, square(UP, g), g, (3.0, 3.0, L * 0.93), "runner", j == 0)
            b = W.unit(W.np.cross(UP, g))
            for m in (-1, 1):                               # scales lying back along the runner
                d = W.unit(b * m * 0.9 + g * 0.8 + UP * 0.35)
                f.plate(c + d * 3.7, square(UP, d), d, (2.2, 0.9, 4.2), "scale")
        for i, (j, tall) in enumerate(((1, 7), (5, 5), (8, 4))):
            c = runner[j][0]
            lean = side * (0.22 if i % 2 else -0.22) + o * 0.12
            stem = walk(c + UP * 1.8, lambda t, lean=lean: UP + lean * (1 - t), tall, 5.2)
            for q, (p, g, L, t) in enumerate(stem):
                f.plate(p, square(o, g), g, (2.6, 2.6, L * 0.93), "stem")
                x, z = frame(g)
                for s in range(5):                          # bristles, all swept upward
                    v = ring(g, x, z, (s + 0.5 * (q % 2)) * TAU / 5)
                    d = W.unit(v + g * 0.95)
                    f.plate(p + d * 3.7, square(g, d), d, (1.7, 0.9, 4.6), "scale")
            e, g = tip(stem)
            wand = walk(e, lambda t: UP, 2, 4.4)
            stalk(f, wand, lambda t: 1.5, "wand", False)
            e, g = tip(wand)
            arms = (4, 3, 2)[i]
            for s in range(arms):                           # the candelabra
                v = polar(1, a + s * TAU / arms)
                arm = walk(e, lambda t, v=v: v * (1.35 - 1.25 * t) + UP * (0.35 + 0.8 * t), 3, 2.9)
                stalk(f, arm, lambda t: 1.4, "wand", False)
                h, _ = tip(arm)
                for y in range(4):
                    w = (3.0, 3.7, 3.4, 2.2)[y]
                    f.plate(h + UP * (2.0 + 3.6 * y), v, UP, (w, w, 3.3), "cone")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Salvinia": (salvinia, "floating folded leaves covered in rows of egg-beaters, with a feathery beard of roots below",
        "It floats, and every leaf is covered in egg-beaters. Water can't get a grip on it. Neither will you. Each element is its own plant."),
    "Clubmoss": (clubmoss, "scaly runners snaking along the ground, with bristly stems that end in candelabras of cones",
        "It was a tree once, a hundred feet high. It is keeping the candlesticks. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
