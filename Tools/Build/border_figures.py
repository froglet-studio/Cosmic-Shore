#!/usr/bin/env python3
"""Five plants known by one flower or one seed: trumpets, spurs, panes, a column and a row of bells (FigureFlora).

    python3 Tools/Build/border_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Daffodil and Columbine stand in light woods and on open ground, Honesty in dry corners, Hibiscus in warm open cells, Muguet (lily of the
valley) in deep shade. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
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


def daffodil():
    """A daffodil: six flat petals behind a long frilled trumpet, each flower looking out from the bent neck of its stem, over a sheaf of straight blades."""
    f = Figure()
    for a, tall, r in ((0.3, 52.0, 15.0), (1.7, 40.0, 13.0), (2.9, 58.0, 13.5), (4.2, 36.0, 12.0), (5.4, 47.0, 13.0)):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.32 - 0.20 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 2.6 - 0.5 * t)
        neck = walk(tip(stem)[0], lambda t, o=o: UP * (0.9 - 1.0 * t) + o * (0.5 + t), 3, 2.6)
        stalk(f, neck, lambda t: 2.0 + 1.0 * t, "neck", False)
        at, _ = tip(neck)
        ax = W.unit(o + UP * 0.12)
        x, z = frame(ax)
        for i in range(6):                                  # the petals, three in front and three behind
            v = ring(ax, x, z, i * TAU / 6 + 0.26)
            side = ring(ax, x, z, i * TAU / 6 + 0.26 + TAU / 4)
            path = walk(at + v * 2.4 + ax * (0.8 + 0.9 * (i % 2)), lambda t, v=v: v + ax * (0.18 - 0.30 * t), 4, r * 0.24)
            strap(f, path, side, lambda t: r * 0.62 * math.sin(math.pi * (0.26 + 0.66 * t)), lanes=2, thick=0.8, keel=0.20, part="petal", fill=0.96)
        for j in range(4):                                  # the trumpet, wider toward its mouth
            t = j / 3
            w, n = r * (0.24 + 0.07 * t + 0.10 * t ** 3), 10
            for i in range(n):
                v = ring(ax, x, z, (i + 0.5 * (j % 2)) * TAU / n)
                e = W.unit(ax + v * (0.10 + 0.50 * t ** 3))
                f.plate(at + ax * r * (0.16 + 0.25 * j) + v * w, square(v, e), e, (w * TAU / n * 0.96, 0.9, r * 0.24), "trumpet")
        for i in range(12):                                 # its frill
            v = ring(ax, x, z, i * TAU / 12)
            e = W.unit(ax * (0.55 if i % 2 else 0.25) + v)
            f.plate(at + ax * r * 1.04 + v * r * 0.47, square(ax, e), e, (r * 0.21, 0.8, r * 0.17), "frill")
        f.plate(at + ax * r * 0.55, x, ax, (1.5, 1.5, r * 0.9), "style")
    for k in range(15):                                     # blades, straight and blunt, a few bent over at the end
        a = k * W.GOLDEN + 0.7
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bend = 1.5 if k % 4 == 0 else 0.35
        path = walk(o * (9.6 + 0.8 * (k % 3)) - UP * 7.0, lambda t, o=o, b=bend: UP * (1.0 - b * 0.7 * t ** 3) + o * (0.22 + b * t ** 3), 7, 5.6 + 0.5 * (k % 3))
        strap(f, path, side, lambda t: 4.0 * (1.0 - 0.45 * max(0.0, t - 0.6) / 0.4), thick=1.0, part="blade", root=True, fill=0.97)
    return f.finish(12.0, heart=ROOM)


def columbine():
    """A columbine: nodding flowers of five pointed wings and five scoops, and over each a crown of five long hooked spurs, on thin forking stems over three-lobed leaves."""
    f = Figure()

    def flower(at, ax, r):
        x, z = frame(ax)
        for i in range(5):
            b = i * TAU / 5
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            path = walk(at + v * 1.6, lambda t, v=v: v * (0.8 + 0.4 * t) + ax * (0.35 - 0.45 * t), 4, r * 0.27)
            strap(f, path, side, lambda t: r * 0.62 * math.sin(math.pi * (0.20 + 0.76 * t)), lanes=2, thick=0.8, keel=0.22, part="wing", fill=0.96)
            v, side = ring(ax, x, z, b + TAU / 10), ring(ax, x, z, b + TAU / 10 + TAU / 4)
            for j in (-1, 0, 1):                            # a scoop, open to the front
                e = W.unit(ax + v * 0.30)
                f.plate(at + ax * r * 0.42 + v * r * (0.36 - 0.05 * abs(j)) + side * j * r * 0.17, W.unit(square(v, e) + side * j * 0.6), e, (r * 0.20, 0.8, r * 0.50), "scoop")
            spur = walk(at + v * r * 0.30 + ax * r * 0.10, lambda t, v=v: -ax * (1.0 - 0.9 * max(0.0, t - 0.6)) + v * (0.62 - 3.2 * max(0.0, t - 0.6)), 7, r * 0.27)
            stalk(f, spur, lambda t: r * (0.17 - 0.11 * t), "spur", False)
            f.plate(tip(spur)[0], v, ax, (r * 0.13, r * 0.13, r * 0.13), "bead")
        for i in range(5):                                  # the brush in front
            v = ring(ax, x, z, i * W.GOLDEN)
            e = W.unit(ax + v * 0.16)
            f.plate(at + e * r * 0.85, square(v, e), e, (0.9, 0.9, r * 0.55), "brush")

    for k, (a, tall, r) in enumerate(((0.2, 54.0, 17.0), (2.3, 76.0, 15.0), (4.3, 38.0, 16.0))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.36 - 0.10 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 2.7 - 0.9 * t)
        at, g = tip(stem)
        neck = walk(at, lambda t, o=o: UP * (0.9 - 2.4 * t) + o * 1.1, 4, r * 0.34)
        stalk(f, neck, lambda t: 1.7, "neck", False)
        flower(tip(neck)[0], W.unit(o * 0.75 - UP), r)
        for m in (-1 if k == 1 else 1,):                    # one branch, with a smaller flower
            c = stem[4]
            out = polar(1, a + m * 1.25)
            arm = walk(c[0], lambda t, out=out: out * (1.0 - 0.45 * t) + UP * (0.45 + 0.65 * t), 6, 5.0)
            stalk(f, arm, lambda t: 1.9 - 0.5 * t, "branch", False)
            at, g = tip(arm)
            neck = walk(at, lambda t, out=out: UP * (0.8 - 2.2 * t) + out, 3, 3.6)
            stalk(f, neck, lambda t: 1.4, "neck", False)
            flower(tip(neck)[0], W.unit(out * 0.75 - UP), 11.5)
    for k in range(9):                                      # leaves: three lobes, each cut in three again
        a = k * W.GOLDEN + 0.9
        o = polar(1, a)
        stem = walk(o * 9.6 - UP * 6.6, lambda t, o=o: UP * (1.05 - 0.75 * t) + o * (0.55 + 0.5 * t), 4, 3.8 + 0.5 * (k % 3))
        stalk(f, stem, lambda t: 1.5, "leafstalk")
        at, _ = tip(stem)
        face = W.unit(UP + o * 0.25)
        e0 = square(o, face)
        s0 = W.unit(W.np.cross(face, e0))
        for q in (-1.15, 0.0, 1.15):
            e = W.unit(e0 * math.cos(q) + s0 * math.sin(q))
            f.plate(at + e * 2.6, square(face, e), e, (3.4, 0.8, 4.8), "leaf")
            for p in (-0.55, 0.0, 0.55):
                d = W.unit(e0 * math.cos(q + p) + s0 * math.sin(q + p))
                f.plate(at + e * 4.6 + d * 2.9, square(face, d), d, (2.9, 0.8, 4.6), "leaf")
    return f.finish(12.0, heart=ROOM)


def honesty():
    """Honesty: a dry forked plant hung with flat round panes, each a thin clear disc in a hard rim with three dark seeds in it and a point at its end."""
    f = Figure()

    def pane(at, out, face, r):
        """A disc that hangs from `at` along `out`."""
        side = W.unit(W.np.cross(face, out))
        c = at + out * (r + 1.6)
        for i in range(12):
            b = i * TAU / 12
            v = out * math.cos(b) * 1.12 + side * math.sin(b)
            e = W.unit(-out * math.sin(b) * 1.12 + side * math.cos(b))
            f.plate(c + v * r, face, e, (1.1, 1.3, r * 0.54), "rim")
        for i, w in ((-1, 0.86), (0, 1.24), (1, 0.86)):     # the pane
            f.plate(c + side * i * r * 0.56, face, out, (r * 0.54, 0.35, r * w * 1.42), "pane")
        for b in (0.5, 2.6, 4.4):
            v = out * math.cos(b) + side * math.sin(b)
            f.plate(c + v * r * 0.42 + face * 0.7, face, v, (r * 0.24, 0.8, r * 0.28), "seed")
        f.plate(at + out * 0.8, face, out, (0.9, 0.9, 1.8), "thread")
        f.plate(c + out * (r * 1.12 + 1.5), face, out, (0.8, 0.8, 3.2), "point")

    for k, (a, tall) in enumerate(((0.3, 66.0), (2.4, 52.0), (4.4, 74.0))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.24 - 0.10 * t), 10, tall / 10)
        stalk(f, stem, lambda t: 2.9 - 1.6 * t)
        for j in (3, 5, 7, 8):
            c, g, L, t = stem[j]
            b = a + j * W.GOLDEN
            v = polar(1, b)
            arm = walk(c, lambda s, v=v: v * (1.0 - 0.3 * s) + UP * (0.35 + 0.5 * s), 4, (8.2 - 4.4 * t))
            stalk(f, arm, lambda s: 1.7 - 0.6 * s, "branch", False)
            for i, m in ((1, -1), (3, 0)):
                p, h, _, _ = arm[i]
                w = W.unit(h * 0.75 + polar(1, b + m * TAU / 4) * abs(m) * 1.1 + UP * 0.15)
                face = square(polar(1, b + 0.5 * m) * 0.5 + UP * 0.35 + polar(1, b + TAU / 4) * 0.9, w)
                pane(tip(arm)[0] if m == 0 else p, w, face, 9.0 - 2.4 * t)
        pane(tip(stem)[0], W.unit(UP + o * 0.2), square(polar(1, a + 1.1), UP), 7.0)
    for k in range(7):                                      # heart leaves, toothed, low down
        a = k * W.GOLDEN + 1.5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        path = walk(o * 9.6 - UP * 6.6, lambda t, o=o: UP * (0.75 - 1.25 * t) + o, 5, 3.9)
        strap(f, path, side, lambda t: 9.5 * math.sin(math.pi * (0.24 + 0.70 * t)), lanes=2, thick=0.8, keel=0.25, part="leaf", root=True, fill=0.95)
    return f.finish(12.0, heart=ROOM)


def hibiscus():
    """A hibiscus: five broad petals that overlap like a turning wheel, and out of the middle a long column with a brush of beads and five knobs at its end."""
    f = Figure()
    for k, (a, tall, r) in enumerate(((0.4, 44.0, 21.0), (2.5, 60.0, 17.0), (4.5, 32.0, 18.0))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.55 - 0.30 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 3.4 - 1.2 * t)
        at, g = tip(stem)
        ax = W.unit(o + UP * 0.45)
        x, z = frame(ax)
        at = at + ax * 1.5
        for i in range(5):
            b = i * TAU / 5
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            lean = W.unit(side + ax * 0.24)                 # one edge over its neighbour, the other under
            path = walk(at + v * 1.4, lambda t, v=v: v * (0.75 + 0.35 * t) + ax * (0.62 - 0.85 * t), 5, r * 0.215)
            strap(f, path, lean, lambda t: r * (0.26 + 0.84 * math.sin(math.pi * (0.06 + 0.66 * t))), lanes=3, thick=0.9, keel=0.10, part="petal", fill=0.96)
            f.plate(at - ax * 1.4 + v * 2.4, square(ax, v), W.unit(v - ax * 0.6), (2.6, 0.9, 6.0), "cup")
        rod = walk(at, lambda t: ax + UP * 0.35 * t * t, 7, r * 0.17)
        stalk(f, rod, lambda t: 2.2 - 0.8 * t, "column", False)
        for j, (c, h, L, t) in enumerate(rod[3:]):          # beads on short threads, all round the end of the column
            p, q = frame(h)
            for i in range(6):
                e = W.unit(ring(h, p, q, (i + 0.5 * (j % 2)) * TAU / 6) + h * 0.35)
                f.plate(c + e * 1.9, square(h, e), e, (0.7, 0.7, 2.6), "thread")
                f.plate(c + e * 3.7, square(h, e), e, (1.4, 1.4, 1.4), "bead")
        end, h = tip(rod)
        p, q = frame(h)
        for i in range(5):
            e = W.unit(ring(h, p, q, i * TAU / 5) * 0.75 + h)
            f.plate(end + e * 1.8, square(p if abs(float(W.np.dot(p, e))) < 0.9 else q, e), e, (0.8, 0.8, 3.4), "thread")
            f.plate(end + e * 4.2, square(p if abs(float(W.np.dot(p, e))) < 0.9 else q, e), e, (1.9, 1.9, 1.9), "knob")
        for j in range(1, 7):                               # leaves: egg-shaped, toothed, turned out all round the stem
            c, g, L, t = stem[j]
            b = a + 1.2 + j * W.GOLDEN
            v = polar(1, b)
            path = walk(c + v * 1.5, lambda s, v=v: v + UP * (0.55 - 0.95 * s), 5, 3.7 - 0.9 * t)
            strap(f, path, polar(1, b + math.pi / 2), lambda s: (9.0 - 2.5 * t) * math.sin(math.pi * (0.16 + 0.78 * s)) ** 0.9, lanes=2, thick=0.8, keel=0.25, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def muguet():
    """Lily of the valley: pairs of broad ribbed blades folded round each other, and from each pair an arched thread with a row of round bells along one side."""
    f = Figure()
    for k, (a, tall) in enumerate(((0.4, 60.0), (2.5, 48.0), (4.6, 54.0))):
        o, s = polar(1, a), polar(1, a + math.pi / 2)
        for m in (-1, 1):                                   # the pair of blades, one longer
            long = tall * (0.86 if m > 0 else 0.68)
            out = W.unit(o * 0.45 + s * m)
            path = walk(o * 9.8 + s * m * 1.4 - UP * 7.0, lambda t, out=out: UP * (1.0 - 0.55 * t * t) + out * (0.12 + 0.75 * t), 7, long / 7)
            strap(f, path, square(o * m - s * 0.45, UP), lambda t: 13.0 * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.8, lanes=3, thick=0.8, keel=0.16, part="blade", root=True, fill=0.96)
        line = walk(o * 11.6 - UP * 7.0, lambda t, o=o: UP * (1.05 - 1.25 * t ** 2) + o * (0.16 + 0.95 * t ** 2), 14, tall * 1.6 / 14)
        stalk(f, line, lambda t: 2.4 - 1.0 * t, "thread")
        for j in range(5, 14, 2):                              # bells hang from its outer side, smaller toward the end
            c, g, L, t = line[j]
            m = 1 if j % 4 == 1 else -1
            big = 2.7 - 1.1 * t
            out = W.unit(o * 0.55 + s * m * 0.8)
            hook = walk(c, lambda t, out=out: out * (1.0 - 0.6 * t) + UP * (0.35 - 1.5 * t), 2, 3.6)
            stalk(f, hook, lambda t: 1.1, "hook", False)
            at, _ = tip(hook)
            for i in range(6):
                v = polar(1, i * TAU / 6 + 0.3 * j)
                w = W.unit(W.np.cross(UP, v))
                f.plate(at - UP * 0.5 * big + v * 1.5 * big, W.unit(UP + v * 0.8), W.unit(v - UP * 0.8), (1.9 * big, 0.8, 2.4 * big), "bell")
                f.plate(at - UP * 2.9 * big + v * 2.5 * big, square(v, UP), -UP, (2.5 * big, 0.8, 3.1 * big), "bell")
                f.plate(at - UP * 4.8 * big + v * 3.1 * big, W.unit(UP + v * 0.3), W.unit(v - UP * 0.25), (1.9 * big, 0.7, 1.8 * big), "lip")
            f.plate(at - UP * 3.6 * big, polar(1, 0), -UP, (1.0, 1.0, 3.2 * big), "tongue")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Daffodil": (daffodil, "long frilled trumpets on stars of six petals, over a sheaf of straight blades",
        "Six flat petals and one long trumpet, and every trumpet is pointed at something. Follow one and find out. Each element is its own plant."),
    "Columbine": (columbine, "nodding flowers of five wings, each under a crown of five long hooked spurs",
        "Five wings, five scoops, and a crown of five long hooked spurs over its bowed face. It keeps its sugar at the very ends. Each element is its own plant."),
    "Honesty": (honesty, "a dry forked plant hung with flat clear panes in hard rims",
        "Flat clear panes in hard rims, with the seeds showing. It has nothing to hide and says so in every direction. Each element is its own plant."),
    "Hibiscus": (hibiscus, "wide five-petalled wheels, each with a long beaded column out of the middle",
        "Five broad petals that lie over each other like a turning wheel, and a long beaded column that reaches out to meet you. Each element is its own plant."),
    "Muguet": (muguet, "broad folded blades and arched threads hung with rows of round bells",
        "Broad blades folded round each other, and an arched thread hung with bells along one side. Only the wind has ever heard them. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
