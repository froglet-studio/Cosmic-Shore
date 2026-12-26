#!/usr/bin/env python3
"""Four plants for heights and ledges: a buttressed giant, hanging trumpets, strings of beads and a bush of white bolls (FigureFlora).

    python3 Tools/Build/high_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Kapok, AngelTrumpet and Cotton stand on the ground. BeadString hangs: sow it with up pointing down, off a ledge, a bough or a cave roof.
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


def kapok():
    """A kapok: a tall bare column that stands on five great thin walls of root, thorns up the bark, and flat layers of boughs only at the very top."""
    f = Figure()
    mid = polar(24.0, 0.6)                                  # the tree stands beside the crystal, which sits in the bay between two walls
    tall, n = 118.0, 10
    for j in range(16):
        y0, y1 = -7.0 + tall * j / 16, -7.0 + tall * (j + 1) / 16
        r = 6.6 - 2.6 * j / 15
        for i in range(6):
            v = polar(1, i * TAU / 6 + 0.1 * j)
            f.plate(mid + v * r * 0.86 + UP * (y0 + y1) / 2, v, UP, (r * 1.02, 2.0, (y1 - y0) * 0.97), "trunk", j == 0)
            if j > 3 and (i + j) % 3 == 0:
                f.plate(mid + v * (r + 1.6) + UP * (y0 + y1) / 2, UP, W.unit(v + UP * 0.2), (1.3, 1.3, 2.8), "thorn")
    for k in range(5):                                      # the walls: each a thin fin that climbs the trunk in steps
        a = 0.6 + (k + 0.5) * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        for j in range(6):
            r0 = 7.4 + 5.0 * j
            high = 44.0 * (1.0 - j / 6.0) ** 1.7 + 3.0
            rows = max(1, int(round(high / 9.0)))
            for q in range(rows):
                bend = side * 1.4 * math.sin(0.55 * j + k)
                f.plate(mid + o * (r0 + 2.4) + bend + UP * (-7.0 + high * (q + 0.5) / rows), side, UP, (4.8, 1.6, high / rows * 0.96), "wall", q == 0)
    top = mid + UP * (tall - 9.0)

    def hand(c, a, size=6.0):                               # one flat hand of leaves
        for q in range(5):
            d = polar(1, a + (q - 2) * 0.80)
            f.plate(c + d * size * 0.62, UP, W.unit(d - UP * 0.10), (size * 0.46, 0.8, size * 0.92), "leaf")

    for k in range(7):                                      # boughs climb, fork twice and end level: an umbrella, not a palm
        a = 0.6 + k * W.GOLDEN
        layer = k % 2
        o = polar(1, a)
        at = top - UP * (13.0 - 12.0 * layer) + o * 3.4
        bough = walk(at, lambda t, o=o: o + UP * (0.85 - 0.95 * t), 5, 4.8 - 0.7 * layer)
        stalk(f, bough, lambda t: 3.6 - 1.2 * t, "bough", False)
        end, _ = tip(bough)
        for m in (-1, 1):
            v = polar(1, a + m * 0.52)
            fork = walk(end, lambda t, v=v: v + UP * (0.30 - 0.40 * t), 4, 4.6)
            stalk(f, fork, lambda t: 2.3 - 0.8 * t, "bough", False)
            for r in (1, 3):
                s = polar(1, a + m * 0.52 + m * (1.1 if r == 1 else -1.1))
                c = fork[r][0]
                f.plate(c + s * 2.6 + UP * 0.5, UP, W.unit(s + UP * 0.2), (1.1, 1.0, 4.4), "stem")
                hand(c + s * 5.0 + UP * 0.9, a + m * 0.52 + m * (1.1 if r == 1 else -1.1))
            hand(tip(fork)[0] + UP * 0.6, a + m * 0.52, 6.6)
    return f.finish(12.0, heart=ROOM)


def angel_trumpet():
    """An angel's trumpet: a small forked tree hung all round with long trumpets that point straight down, each lip drawn out into five curled tails."""
    f = Figure()

    def trumpet(at, long, r):
        ax = -UP
        x, z = frame(ax)
        prof = ((0.16, 0.0), (0.19, 0.22), (0.24, 0.44), (0.36, 0.66), (0.62, 0.86), (1.0, 1.0))
        n = 10
        for i in range(5):                                  # the calyx
            v = ring(ax, x, z, i * TAU / 5)
            f.plate(at + ax * long * 0.12 + v * r * 0.26, v, ax, (r * 0.26, 0.9, long * 0.26), "calyx")
        for (w0, y0), (w1, y1) in zip(prof, prof[1:]):
            count = 5 if w1 < 0.4 else n
            for i in range(count):
                v = ring(ax, x, z, (i + 0.5) * TAU / count)
                p, q = at + ax * long * y0 + v * r * w0, at + ax * long * y1 + v * r * w1
                e = W.unit(q - p)
                f.plate((p + q) / 2, square(v, e), e, (TAU * r * (w0 + w1) / 2 / count * 0.96, 1.0, float(W.np.linalg.norm(q - p)) * 0.96), "trumpet")
        for i in range(5):                                  # the tails
            v = ring(ax, x, z, (i + 0.5) * TAU / 5)
            curl = walk(at + ax * long + v * r * 1.0, lambda t, v=v: v * (1.0 - 0.9 * t) + ax * (0.35 - 1.7 * t), 4, r * 0.26)
            stalk(f, curl, lambda t: 1.7 - 0.9 * t, "tail", False)

    o0 = polar(1, 0.5)
    trunk = walk(o0 * 11.0 - UP * 7.0, lambda t: UP + o0 * (0.16 - 0.40 * t), 7, 7.0)
    stalk(f, trunk, lambda t: 5.6 - 1.6 * t, "trunk")
    fork, _ = tip(trunk)
    for k in range(5):
        a = 0.5 + k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bough = walk(fork, lambda t, o=o: o * (0.75 + 0.6 * t) + UP * (1.0 - 1.15 * t), 7, 5.6)
        stalk(f, bough, lambda t: 3.6 - 1.8 * t, "bough", False)
        end, _ = tip(bough)
        neck = walk(end, lambda t, o=o: o * (1.0 - 1.0 * t) - UP * (0.2 + 1.2 * t), 2, 3.0)
        stalk(f, neck, lambda t: 1.8, "stem", False)
        trumpet(tip(neck)[0], (32.0, 28.0)[k % 2], (10.5, 9.5)[k % 2])
        for j in range(2, 7):                               # broad leaves lifted over the flowers
            c, g, L, t = bough[j]
            m = 1 if j % 2 else -1
            leaf = walk(c, lambda s, m=m, side=side, g=g: side * m + g * 0.35 + UP * (0.75 - 1.15 * s), 5, 3.8)
            strap(f, leaf, W.unit(g - side * m * 0.4), lambda s: 8.8 * math.sin(math.pi * (0.13 + 0.76 * s)), lanes=2, thick=0.8, keel=0.20, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def bead_string():
    """String of beads: a mat of thin threads that pour over an edge and hang, each strung with round green beads that hang closer and larger toward the end."""
    f = Figure()
    n = 17
    for k in range(n):
        a = k * TAU / n + 0.12 * math.sin(3.0 * k)
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        long = 52.0 + 34.0 * (0.5 + 0.5 * math.sin(2.4 * k)) 
        steps = int(long / 5.2)
        r0 = 10.4 + 5.2 * (k % 3)
        path = walk(o * r0 - UP * 6.0, lambda t, o=o, s=side, k=k: UP + o * 0.10 * math.cos(4.0 * t + k) + s * 0.16 * math.sin(5.0 * t + 1.7 * k), steps, long / steps)
        stalk(f, path, lambda t: 1.0, "thread")
        for j, (c, g, L, t) in enumerate(path):
            b = j * W.GOLDEN + k
            v = polar(1, b)
            w = 3.0 + 1.7 * t
            at = c + v * (w * 0.5 + 0.5)
            for i in range(3):                              # a bead: three plates turned about one line, as round as plates get
                u = polar(1, b + i * TAU / 6)
                f.plate(at, u, UP, (w * 0.98, w * 0.62, w * 0.80), "bead")
            f.plate(at + v * (w * 0.5 + 0.4), v, UP, (0.7, 0.8, w * 0.7), "slit")
        end, g = tip(path)
        f.plate(end + g * 2.0, side, g, (3.0, 3.0, 4.4), "tip")
        if k % 4 == 0:                                      # a small brush of a flower on a thread of its own
            c, h, L, t = path[steps // 2]
            arm = walk(c + o * 0.8, lambda s, o=o: o + UP * (0.3 + 0.7 * s), 3, 3.6)
            stalk(f, arm, lambda s: 0.9, "stem", False)
            e, q = tip(arm)
            x, z = frame(q)
            for i in range(7):
                d = W.unit(q + ring(q, x, z, i * TAU / 7) * 0.75)
                f.plate(e + d * 2.4, square(q, d), d, (1.1, 0.8, 4.6), "brush")
    return f.finish(12.0, heart=ROOM)


def cotton():
    """Cotton: an open bush whose pods have split in four or five and let out round white bolls, each still sitting in its dry star."""
    f = Figure()

    def boll(at, ax, r):
        x, z = frame(ax)
        for i in range(5):                                  # the dry star it sits in
            v = ring(ax, x, z, i * TAU / 5)
            pet = walk(at + v * r * 0.18, lambda t, v=v: v + ax * (0.10 + 0.55 * t), 3, r * 0.46)
            strap(f, pet, ring(ax, x, z, i * TAU / 5 + TAU / 4), lambda t: r * 0.55 * (1.1 - t), thick=1.0, part="husk", fill=0.95)
        c = at + ax * r * 0.95                              # the wool: small tufts all over a ball, thickest where it bulges out
        for row, (lift, wide, count) in enumerate(((-0.35, 0.60, 6), (0.18, 0.66, 7), (0.62, 0.42, 5), (0.92, 0.0, 1))):
            for i in range(count):
                v = ring(ax, x, z, (i + 0.5 * (row % 2)) * TAU / count)
                d = W.unit(v * wide + ax * lift) if wide else ax
                f.plate(c + d * r * 0.62, d, square(ax if wide else x, d), (r * 0.50, r * 0.42, r * 0.46), "wool")

    def leaf(at, o, size):
        face = W.unit(UP + o * 0.5)
        e0 = square(o, face)
        s0 = W.unit(W.np.cross(face, e0))
        for q, long in ((-1.0, 0.8), (0.0, 1.1), (1.0, 0.8)):
            e = W.unit(e0 * math.cos(q) + s0 * math.sin(q))
            f.plate(at + e * size * 0.36 * long, face, e, (size * 0.44, 0.9, size * 0.62 * long), "leaf")
            f.plate(at + e * size * 0.84 * long, face, e, (size * 0.24, 0.8, size * 0.36 * long), "leaf")

    for k, (a, tall) in enumerate(((0.4, 62.0), (2.5, 50.0), (4.6, 56.0))):
        o = polar(1, a)
        stem = walk(o * 10.0 - UP * 7.0, lambda t, o=o: UP + o * (0.70 - 0.50 * t), 9, tall / 9)
        stalk(f, stem, lambda t: 3.6 - 1.6 * t)
        at, g = tip(stem)
        boll(at + g * 0.8, W.unit(g + UP * 0.6), 9.0)
        for j in (3, 5, 7):
            c, h, L, t = stem[j]
            v = polar(1, a + (j - 5) * 0.62)
            arm = walk(c + v * 1.4, lambda s, v=v: v + UP * (0.25 + 0.55 * s), 4, 4.4 - 0.25 * j)
            stalk(f, arm, lambda s: 2.0, "arm", False)
            e, q = tip(arm)
            boll(e + q * 0.6, W.unit(q + UP * 0.3), 8.6 - 0.25 * j)
            w = polar(1, a + (j - 5) * 0.62 + 1.9)
            if float(W.np.dot(w, o)) > -0.4:
                twig = walk(c + w * 1.4, lambda s, w=w: w + UP * 0.5, 2, 3.4)
                stalk(f, twig, lambda s: 1.4, "stem", False)
                leaf(tip(twig)[0], w, 13.0)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Kapok": (kapok, "a tall thorned column on five great thin walls of root, with flat layers of boughs at the top",
        "A bare thorned column standing on five thin walls of root, with nothing to say until the very top. The bays between the walls are big enough to hide in. Each element is its own plant."),
    "AngelTrumpet": (angel_trumpet, "a small tree hung all round with long trumpets that point straight down",
        "A small tree hung with long trumpets that all point straight down, as if the music were for somebody underneath. Each element is its own plant."),
    "BeadString": (bead_string, "thin threads strung with round beads that pour over an edge and hang",
        "Threads strung with round beads, pouring over an edge. Each bead has one thin window in it to let the light in. Each element is its own plant."),
    "Cotton": (cotton, "an open bush of split pods, each holding a round white boll",
        "Pods that have split and let out the softest thing in the cell, each still sitting in its dry star. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
