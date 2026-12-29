#!/usr/bin/env python3
"""Four plants known by how they hold themselves: a quiver tree, a spider plant, a maidenhair fern and a Turk's cap lily (FigureFlora).

    python3 Tools/Build/poise_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y
is the way the plant grows.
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


def quiver_tree():
    """A quiver tree: a thick smooth trunk that forks in two, and in two again, and again, with a star of stiff leaves on every end."""
    f = Figure()

    def star(p, g, s):
        x, z = frame(g)
        for tier, (n, up, L, w) in enumerate(((8, 0.05, 11.0, 3.0), (6, 0.75, 9.5, 2.6), (3, 2.2, 7.0, 2.2))):
            for i in range(n):
                b = ring(g, x, z, (i + 0.5 * tier) * TAU / n)
                d = W.unit(b + g * up)
                bend = W.unit(d + UP * 0.45)
                a = p + g * (0.8 + tier) + d * (1.6 * s)
                f.plate(a + d * L * s * 0.27, square(g, d), d, (w * s, 1.5 * s, L * s * 0.52), "leaf")
                f.plate(a + d * L * s * 0.54 + bend * L * s * 0.24, square(g, bend), bend, (w * s * 0.62, 1.1 * s, L * s * 0.46), "leaf")

    def grow(p, g, w, level, turn):
        if level == 3:
            star(p, g, 1.0)
            return
        x, z = frame(g)
        for m in (0, 1):
            b = ring(g, x, z, turn + m * math.pi)
            d = W.unit(g + b * (0.95, 0.80, 0.70)[level])
            arm = walk(p + d * 1.2, lambda t, d=d: d + UP * 0.75 * t, (4, 3, 2)[level], 5.7)
            stalk(f, arm, lambda t, w=w: w * (1.0 - 0.16 * t), "bough", False)
            q, h = tip(arm)
            grow(q, h, w * 0.74, level + 1, turn + 1.45)

    foot = polar(12.6, 0.8) - UP * 13.0
    trunk = walk(foot, lambda t: UP - polar(1, 0.8) * 0.85 * t * t, 8, 5.8)
    for j, (c, g, L, t) in enumerate(trunk):
        w = 4.0 * (1 - t) ** 1.6 + 6.0
        f.plate(c, square(polar(1, 0.8 + 0.25 * j), g), g, (w, w, L * 0.94), "trunk", j == 0)
    p, g = tip(trunk)
    grow(p, g, 5.0, 0, 0.5)
    return f.finish(12.0, heart=ROOM)


def spider_plant():
    """A spider plant: a fountain of long striped leaves, and on thin arching runners its young, each already a small fountain with roots."""
    f = Figure()

    def fountain(at, up, n, size, wide, fall, solo, sectors=TAU):
        x, z = frame(up)
        for i in range(n):
            a = i * 2.39996
            b = ring(up, x, z, a)
            long = (7, 5, 6)[i % 3] if solo else 3
            rise = (1.5, 2.6, 0.9)[i % 3]
            leaf = walk(at + b * (9.6 if solo else 1.2), lambda t, b=b, rise=rise: up * (rise - fall * t * 1.6) + b * (0.55 + 0.7 * t), long, size)
            for j, (c, g, L, t) in enumerate(leaf):
                side = W.unit(W.np.cross(up, b))
                n0 = W.unit(W.np.cross(side, g))
                w = wide * (1.0 - t) ** 0.55 + 0.7
                if solo:                                    # a pale stripe down the middle of each
                    for m in (-1, 1):
                        f.plate(c + side * m * w * 0.36, W.unit(n0 + side * m * 0.35), g, (w * 0.42, 1.1, L * 0.93), "leaf", j == 0)
                    f.plate(c - n0 * 0.5, n0, g, (w * 0.24, 1.0, L * 0.93), "stripe", j == 0)
                else:
                    f.plate(c, n0, g, (w, 1.0, L * 0.93), "stripe" if i % 2 else "leaf")

    fountain(-UP * 12.0, UP, 21, 5.8, 5.4, 1.25, True)
    for k, (turn, reach, high) in enumerate(((0.5, 13, 2.2), (1.9, 11, 3.0), (3.2, 12, 1.7), (4.5, 10, 2.6), (5.5, 13, 3.2))):
        o = polar(1, turn)
        run = walk(o * 9.4 - UP * 10.0, lambda t, o=o, high=high: UP * high * (1 - 1.75 * t) + o * 1.15, reach, 5.7)
        stalk(f, run, lambda t: 1.4, "runner")
        p, g = tip(run)
        fountain(p, W.unit(UP + o * 0.5), 11, 4.4, 2.5, 0.9, False)
        for i in range(4):                                  # its roots, feeling for the ground
            b = polar(1, turn + i * TAU / 4)
            f.plate(p - UP * 3.0 + b * 1.4, square(b, -UP + b * 0.3), W.unit(-UP + b * 0.3), (0.9, 0.9, 5.0), "runner")
    return f.finish(12.0, heart=ROOM)


def maidenhair():
    """A maidenhair fern: a black wire that splits in two at the top, each half curling back on itself, with a hand of long fingers spread flat from them, all hung with small fans."""
    f = Figure()
    for k, (turn, tall, S) in enumerate(((0.4, 9, 1.0), (2.5, 6, 0.86), (4.5, 4, 0.74))):
        o, side = polar(1, turn), polar(1, turn + math.pi / 2)
        post = walk(o * 9.6 - UP * 13.0, lambda t, o=o: UP + o * (0.25 + 0.5 * t * t), tall, 5.8)
        stalk(f, post, lambda t: 1.9, "wire")
        p, g = tip(post)
        up = W.unit(UP - o * 0.18)                          # the hand is held nearly flat
        fwd = W.unit(o - up * float(W.np.dot(o, up)))
        for m in (-1, 1):
            # each half: out sideways, then back round on itself
            arm = walk(p, lambda t, m=m: fwd * math.cos(0.5 + 2.6 * t) + side * m * math.sin(0.5 + 2.6 * t) + up * 0.08, 5, 5.2 * S)
            stalk(f, arm, lambda t: 1.6, "wire", False)
            for j, (c, h, L, t) in enumerate(arm):
                a = (0.16, 0.62, 1.10, 1.62, 2.15)[j]
                d = W.unit(fwd * math.cos(a) + side * m * math.sin(a))
                long = (8, 7, 6, 5, 4)[j]
                rib = walk(c + d * 0.8, lambda t, d=d: d + up * (0.18 - 0.55 * t), long, 5.0 * S)
                stalk(f, rib, lambda t: 1.1, "wire", False)
                for i, (e, v, l, u) in enumerate(rib):
                    s2 = W.unit(W.np.cross(up, v))
                    w = (6.6 - 3.2 * u) * S
                    for q in (-1, 1):                       # a fan on each side: narrow at the wire, wide and scalloped outside
                        out = W.unit(s2 * q + v * 0.35)
                        f.plate(e + out * (0.9 + w * 0.26), up, out, (w * 0.42, 0.9, w * 0.48), "fan")
                        for z in (-1, 1):
                            rim = W.unit(out + W.unit(W.np.cross(up, out)) * z * 0.42)
                            f.plate(e + rim * (0.9 + w * 0.80), W.unit(up - out * 0.2), rim, (w * 0.46, 0.9, w * 0.50), "fan")
                z0, h0 = tip(rib)
                f.plate(z0 + h0 * 1.6 * S, up, h0, (3.0 * S, 0.9, 3.4 * S), "fan")
    return f.finish(12.0, heart=ROOM)


def turks_cap():
    """A Turk's cap lily: a tall stem with collars of leaves, and nodding flowers whose six petals roll right back over the top, the stamens hanging out below."""
    f = Figure()
    foot = polar(12.4, 0.5) - UP * 13.0
    stem = walk(foot, lambda t: UP - polar(1, 0.5) * 0.10, 19, 5.8)
    stalk(f, stem, lambda t: 3.4 - 1.6 * t, "stem")
    for j, n, L in ((4, 8, 23.0), (7, 7, 19.0), (10, 6, 14.0)):  # the collars
        c = stem[j][0]
        for i in range(n):
            o = polar(1, (i + 0.5 * (j % 2)) * TAU / n + 0.4)
            leaf = walk(c + o * 2.0, lambda t, o=o: o + UP * (0.55 - 1.1 * t), 4, L / 4)
            v = W.unit(W.np.cross(UP, o))
            for i2, (e, g, l, t) in enumerate(leaf):
                f.plate(e, W.unit(W.np.cross(v, g)), g, (5.6 * math.sin(math.pi * (0.2 + 0.7 * t)) + 0.6, 1.1, l * 0.94), "leaf")

    def lily(p, s, turn):
        """p is where the flower hangs from; it faces straight down."""
        for i in range(6):
            b = polar(1, turn + i * TAU / 6)
            v = W.unit(W.np.cross(UP, b))
            q = p - UP * 1.0
            for u, w in ((-0.95, 2.6), (-0.30, 4.6), (0.55, 5.4), (1.35, 5.0), (2.25, 3.8), (3.1, 2.0)):      # down, out, up, and back in: the roll
                d = W.unit(b * math.cos(u) + UP * math.sin(u))
                L = 5.0 * s
                f.plate(q + d * L / 2, W.unit(W.np.cross(v, d)), d, (w * s, 1.2, L * 0.96), "petal")
                q = q + d * L
            h = W.unit(-UP + b * 0.42)                      # a stamen, with its bar across the end
            root = p - UP * 2.4 + b * 1.4
            for k in range(3):
                f.plate(root + h * (k + 0.5) * 5.2 * s, v, h, (1.0, 1.0, 5.0 * s), "stamen")
            f.plate(root + h * 16.2 * s, h, v, (1.8 * s, 1.8 * s, 5.0 * s), "anther")
        for k in range(4):
            f.plate(p - UP * (3.0 + (k + 0.5) * 5.0 * s), polar(1, turn), -UP, (1.5, 1.5, 4.8 * s), "stamen")

    for i, (j, reach, s) in enumerate(((13, 8, 1.15), (15, 7, 1.10), (17, 6, 1.0), (18, 4, 0.9))):
        a = 0.9 + i * 2.2
        o = polar(1, a)
        arm = walk(stem[j][0] + o * 1.5, lambda t, o=o: o * (1.0 - 0.5 * t) + UP * (0.95 - 2.0 * t * t), reach, 5.6)
        stalk(f, arm, lambda t: 1.5, "stem", False)
        lily(tip(arm)[0], s, a)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "QuiverTree": (quiver_tree, "a smooth trunk that forks in two again and again, with a star of stiff leaves on every end",
        "It has only ever made one decision, and it has made it over and over. Each element is its own plant."),
    "SpiderPlant": (spider_plant, "a fountain of long striped leaves with young ones on arching runners",
        "The children have all moved out, but not far. Each element is its own plant."),
    "Maidenhair": (maidenhair, "black wires that split and curl back, with flat hands of fingers hung with small fans",
        "It holds its hand out flat, as if checking for rain. Each element is its own plant."),
    "TurksCap": (turks_cap, "a tall stem with collars of leaves and hanging lilies whose petals roll right back",
        "It has taken its hat off to you, five times, and got it stuck. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
