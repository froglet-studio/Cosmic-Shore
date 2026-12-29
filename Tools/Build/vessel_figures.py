#!/usr/bin/env python3
"""Four plants that hold something: a bird's nest fern, a candelabra tree, a hooded lily and sea grapes (FigureFlora).

    python3 Tools/Build/vessel_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground; SeaGrapes suits water. Written into the game by author_figure_flora_assets.py. The crystal
is at the origin and +y is the way the plant grows.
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


def nest_fern():
    """A bird's nest fern: a wide open vase of long undivided fronds, each with a dark rib and a rippled edge, round a nest at the bottom."""
    f = Figure()
    for lay, (count, turn, lift, n) in enumerate(((9, 0.0, 0.55, 9), (7, 0.5, 1.15, 8))):
        for k in range(count):
            a = (k + turn) * TAU / count
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            mid = walk(o * (11.0 + 1.0 * lay) - UP * (9.0 - 5.0 * lay), lambda t, o=o, lift=lift: o * (0.55 + 0.75 * t) / (0.6 + 0.6 * lift) + UP * (lift + 0.75 - 1.25 * t * t), n, 6.2)
            for j, (c, g, L, t) in enumerate(mid):
                face = W.unit(W.np.cross(side, g))
                w = 13.0 * math.sin(math.pi * (0.12 + 0.82 * (j + 0.5) / n)) ** 0.8
                f.plate(c, face, g, (1.9, 2.6, L * 0.93), "rib", j == 0)
                for m in (-1, 1):                           # the blade, its edge lifted and dropped by turns
                    e = W.unit(side * m + face * (0.42 if (j + (m > 0)) % 2 else -0.10))
                    f.plate(c + e * (1.4 + w * 0.25), W.unit(W.np.cross(g, e)), g, (w * 0.48, 1.2, L * 0.88), "blade")
            p, g = tip(mid)
            f.plate(p + g * 2.0, W.unit(W.np.cross(side, g)), g, (3.0, 1.2, 4.6), "blade")
    for k in range(8):                                      # the nest: a ring of short curled scales under the crystal
        o = polar(1, k * TAU / 8)
        f.plate(o * 9.4 - UP * 13.0, W.unit(o + UP * 0.5), W.unit(UP - o * 0.4), (4.6, 2.0, 6.0), "nest")
    return f.finish(12.0, heart=ROOM)


def candelabra_tree():
    """A candelabra tree: one thick short trunk, and above it a great bowl of ribbed arms that all bend up and stop at one height."""
    f = Figure()
    foot = walk(UP * 11.0, lambda t: UP, 5, 6.0)
    for j, (c, g, L, t) in enumerate(foot):
        for s in range(6):
            v = polar(1, s * TAU / 6 + 0.26 * j)
            f.plate(c + v * (5.4 - 0.7 * t), v, UP, (5.4, 2.6, L * 0.92), "trunk", j == 0)
    for s in range(6):                                      # the trunk runs down past the crystal as six buttresses
        v = polar(1, s * TAU / 6)
        root = walk(v * 7.6 + UP * 7.0, lambda t, v=v: -UP + v * (0.20 + 0.75 * t * t), 4, 5.6)
        for j, (c, g, L, t) in enumerate(root):
            f.plate(c, v, g, (4.2, 2.8, L * 0.92), "trunk", j == 0)
    top = tip(foot)[0]
    for ring_, (count, turn, out, n, start) in enumerate(((8, 0.0, 1.7, 9, -4.0), (6, 0.5, 1.0, 7, 0.5), (3, 0.2, 0.45, 5, 2.0))):
        for k in range(count):
            a = (k + turn) * TAU / count
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            arm = walk(top + o * 5.0 + UP * start, lambda t, o=o, out=out: o * out * max(0.0, 1.0 - 1.9 * t) + UP * (0.25 + 1.6 * t), n, 5.6)
            for j, (c, g, L, t) in enumerate(arm):
                b = W.unit(W.np.cross(side, g))
                w = 4.6 if j % 2 else 5.6                   # pinched and swollen by turns
                f.plate(c, b, g, (w, 1.6, L * 0.92), "arm")
                for m in (-1, 1):
                    f.plate(c + b * m * (w * 0.25 + 1.0), side, g, (w * 0.5, 1.6, L * 0.92), "arm")
            p, g = tip(arm)
            for m in (-1, 1):                               # a pair of buds on every arm
                d = W.unit(UP + side * m * 0.8)
                f.plate(p + d * 2.0 + side * m * 0.6, o, d, (1.8, 1.8, 3.0), "bud")
    return f.finish(12.0, heart=ROOM)


def hood_lily():
    """A hooded lily: a striped cup rolled into a pulpit, its back drawn up and over into a hood with a long whip, a club standing inside, and one leaf of three parts held like a parasol."""
    f = Figure()

    def pulpit(at, o, s):
        side = W.unit(W.np.cross(UP, o))
        prof = ((3.4, 0.0), (5.4, 7.0), (6.4, 14.0), (7.0, 21.0), (8.8, 27.0))
        for j in range(4):
            (r0, y0), (r1, y1) = prof[j], prof[j + 1]
            for k in range(9):
                v = o * math.cos(k * TAU / 9 + math.pi) + side * math.sin(k * TAU / 9 + math.pi)
                if j == 3 and k in (4, 5):                  # open at the front
                    continue
                g = W.unit(v * (r1 - r0) + UP * (y1 - y0))
                r = (r0 + r1) / 2
                f.plate(at + (v * r + UP * (y0 + y1) / 2) * s, W.unit(W.np.cross(g, W.np.cross(UP, v))), g, ((r * 0.62 if k % 2 else r * 0.40) * s, (1.2 if k % 2 else 2.0) * s, (y1 - y0) * 0.92 * s), "cup" if k % 2 else "stripe")
        pts = [(-8.6, 28.0), (-8.0, 35.0), (-3.4, 40.6), (3.6, 42.0), (10.4, 38.6), (15.4, 32.0), (18.2, 24.0), (20.0, 15.0)]          # the hood
        wide = (13.0, 16.0, 17.6, 14.0, 8.0, 3.0, 1.6)
        for j in range(len(pts) - 1):
            p, q = [o * u + UP * y for u, y in pts[j:j + 2]]
            g = W.unit(q - p)
            n = W.unit(W.np.cross(side, g))
            L = float(W.np.linalg.norm(q - p)) * s
            m = at + (p + q) / 2 * s
            w = wide[j] * s
            if w < 7 * s:
                f.plate(m, n, g, (w, 1.3 * s, L * 0.92), "stripe")
                continue
            f.plate(m, n, g, (w * 0.26, 1.9 * s, L * 0.92), "stripe")
            for b in (-1, 1):
                e = W.unit(side * b - n * 0.35 * (1 if float(W.np.dot(n, UP)) > 0 else -1))
                f.plate(m + e * w * 0.34, W.unit(W.np.cross(e, g)), g, (w * 0.34, 1.2 * s, L * 0.88), "cup")
        for j in range(5):                                  # the club
            f.plate(at + UP * (9.0 + 5.0 * j) * s, o, UP, ((1.8, 1.8, 2.2, 3.2, 2.8)[j] * s,) * 2 + (4.7 * s,), "club")

    for k, (size, tall, turn) in enumerate(((1.15, 4, 1.35), (0.80, 6, 3.6))):
        o, side = polar(1, turn), polar(1, turn + math.pi / 2)
        stem = walk(o * 9.8 - UP * 13.0, lambda t, o=o: UP + o * 0.30 * (1 - t), tall, 5.8)
        stalk(f, stem, lambda t: 3.6, "stem")
        pulpit(tip(stem)[0] + UP * 1.0, W.unit(o * 0.4 + side), size)
    turn = 5.55                                             # the leaf stands on its own tall stem, clear of both
    b = polar(1, turn)
    post = walk(b * 10.2 - UP * 13.0, lambda t: UP + b * 0.30 * math.sin(2.6 * t), 14, 5.8)
    stalk(f, post, lambda t: 3.2 - 1.0 * t, "stem")
    e, _ = tip(post)
    for i in range(3):
        d = W.unit(polar(1, turn + (i - 1) * 1.75) - UP * 0.20)
        v = W.unit(W.np.cross(UP, d))
        R = 26.0 if i == 1 else 23.0
        for y, w in ((0.16, 0.24), (0.36, 0.46), (0.57, 0.50), (0.77, 0.34), (0.94, 0.14)):
            for m in (-1, 1):
                h = W.unit(v * m + UP * 0.28)
                f.plate(e + d * R * y + h * R * w * 0.27, W.unit(W.np.cross(d, h)), d, (R * w * 0.50, 1.2, R * 0.185), "leaf")
    return f.finish(12.0, heart=ROOM)


def sea_grapes():
    """Sea grapes: creeping runners with small roots, and standing on them plump bunches of round beads, like green caviar."""
    f = Figure()
    for k in range(3):
        a = 0.4 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        runner = walk(o * 10.0 - UP * 9.0, lambda t, o=o, side=side: o + side * 0.7 * math.sin(5.0 * t) + UP * 0.22 * math.sin(11.0 * t), 9, 5.6)
        for j, (c, g, L, t) in enumerate(runner):
            f.plate(c, square(UP, g), g, (3.4, 3.4, L * 0.93), "runner", j == 0)
            if j % 3 == 1:                                  # little holdfasts
                for m in (-1, 0, 1):
                    d = W.unit(-UP + side * m * 0.8 + g * 0.2 * m)
                    f.plate(c + d * 4.4, square(o, d), d, (1.1, 1.1, 5.2), "root")
        for i, (j, tall) in enumerate(((1, 8), (4, 6), (7, 7))):
            c = runner[j][0]
            lean = side * (0.30 if i % 2 else -0.26) + o * 0.10
            stem = walk(c + UP * 1.9, lambda t, lean=lean: UP + lean * (1 - 0.5 * t), tall, 5.4)
            stalk(f, stem, lambda t: 1.6, "wand", False)
            for q, (p, g, L, t) in enumerate(stem):
                if q == 0:
                    continue
                x, z = frame(g)
                for s in range(5):                          # beads on short pegs, plumper in the middle of the bunch
                    v = ring(g, x, z, (s + 0.5 * (q % 2)) * TAU / 5)
                    b = 4.5 - 1.1 * t
                    f.plate(p + v * (1.6 + b * 0.62), W.unit(v + g * 0.5), W.unit(g - v * 0.5), (b * 0.80, b * 0.80, b * 0.80), "bead")
            e, g = tip(stem)
            f.plate(e + g * 1.8, square(o, g), g, (3.2, 3.2, 3.2), "bead")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "NestFern": (nest_fern, "an open vase of long undivided fronds with rippled edges round a nest of scales",
        "It leaves the middle open and catches whatever falls. Today that is you. Each element is its own plant."),
    "CandelabraTree": (candelabra_tree, "a short thick trunk with a great bowl of ribbed arms that all stop at one height",
        "Seventeen arms, all raised, all the same height. Somebody asked who wanted to go first. Each element is its own plant."),
    "HoodLily": (hood_lily, "a striped cup with a hood drawn over it, a club inside and a leaf of three parts held like a parasol",
        "There is somebody standing in it, about to say something. He has been about to since spring. Each element is its own plant."),
    "SeaGrapes": (sea_grapes, "creeping runners with plump upright bunches of round beads",
        "It looks like fruit, and it is one single cell. Best not to think about that. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
