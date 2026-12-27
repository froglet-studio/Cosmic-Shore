#!/usr/bin/env python3
"""Four plants of the wood floor and its edge: bells that melt, cups with eggs in them, a bush of hanging peppers and a tree of burrs (FigureFlora).

    python3 Tools/Build/wood_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

InkCap, NestCup, Chilli and Chestnut all stand on the ground.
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


def ink_cap():
    """Shaggy ink caps: tall closed bells with ragged scales, one young, one open, one melting away at the rim in hanging drips."""
    f = Figure()
    # angle, distance, stem height, bell radius, bell length, how far the rim has flared, drips
    for a, r0, tall, R, long, flare, drips in ((0.4, 15.0, 64.0, 10.5, 42.0, 0.10, 0), (2.2, 19.0, 46.0, 16.0, 24.0, 0.80, 13), (3.7, 15.0, 27.0, 7.6, 25.0, -0.10, 0), (5.2, 18.0, 74.0, 12.5, 34.0, 0.45, 11)):
        o = polar(1, a)
        stem = walk(o * r0 - UP * 7.0, lambda t, o=o: UP + o * (0.30 - 0.38 * t), 9, tall / 9)
        stalk(f, stem, lambda t: 4.2 - 1.0 * t)
        top, g = tip(stem)
        x, z = frame(g)
        apex = top + g * long * 0.16
        rows = round(long / 4.6)
        n = max(10, round(R * 1.25))
        prof = lambda t: R * (math.sin(math.pi * 0.5 * min(1.0, 0.24 + 1.15 * t)) + flare * t ** 3)
        for row in range(rows):
            t0, t1 = row / rows, (row + 1) / rows
            for i in range(n):
                v = ring(g, x, z, (i + 0.5 * (row % 2)) * TAU / n)
                p0 = apex - g * long * t0 + v * prof(t0) * (0.55 if row == 0 else 1.0)
                p1 = apex - g * long * t1 + v * prof(t1)
                e = W.unit(p1 - p0)
                out = square(v, e)
                f.plate((p0 + p1) / 2, out, e, (TAU * (prof(t0) + prof(t1)) / 2 / n * 0.97, 1.5, float(W.np.linalg.norm(p1 - p0)) * 0.98), "bell")
                if 0 < row < rows - 1 and (i + 2 * row) % 3 == 0 and flare < 0.7:      # a scale curling up off the bell
                    s = W.unit(e * 0.92 + out * 0.40)
                    f.plate((p0 + p1) / 2 + out * 1.5 + s * 1.2, square(out, s), s, (2.4, 0.8, 3.8), "scale")
        f.plate(apex + g * 0.6, g, x, (R * 0.62, 1.4, R * 0.62), "bell")
        for i in range(drips):                              # the rim runs down in drips
            v = ring(g, x, z, i * TAU / drips)
            at = apex - g * long + v * prof(1.0)
            line = walk(at, lambda t, v=v: -UP + v * 0.10, 2 + (i * 2) % 3, 3.2)
            for j, (c, h, L, t) in enumerate(line):
                w = 2.2 - 0.45 * j
                f.plate(c, square(v, h), h, (w, w, L * 0.94), "drip")
            e, h = tip(line)
            f.plate(e + h * 1.7, square(v, h), h, (2.3, 2.3, 2.6), "drop")
        if flare > 0.2:                                     # gills under the open ones
            for i in range(12):
                v = ring(g, x, z, (i + 0.5) * TAU / 12)
                f.plate(apex - g * long * 0.80 + v * prof(0.8) * 0.56, ring(g, x, z, (i + 0.5) * TAU / 12 + math.pi / 2), W.unit(v - g * 0.5), (long * 0.26, 0.8, prof(0.8) * 0.62), "gill")
    return f.finish(12.0, heart=ROOM)


def nest_cup():
    """Bird's nest fungi: deep fluted cups standing in a crowd, each with a clutch of round flat eggs in the bottom."""
    f = Figure()
    spots = ((0.3, 17.0, 17.0, 34.0, 0.10), (1.9, 16.0, 13.5, 26.0, 0.22), (3.2, 18.0, 15.5, 42.0, 0.14), (4.5, 16.0, 11.5, 21.0, 0.26), (5.5, 27.0, 9.5, 17.0, 0.40))
    for k, (a, r0, R, H, lean) in enumerate(spots):
        o = polar(1, a)
        ax = W.unit(UP + o * lean)
        x, z = frame(ax)
        foot = o * r0 - UP * 8.0
        if k < 4:
            root = walk(o * 9.6 - UP * 5.0, lambda t, o=o: o - UP * 0.35, 2, max(2.0, (r0 - 9.6) / 2))
            stalk(f, root, lambda t: 3.0, "root")
        n = 12
        prof = lambda t: R * (0.26 + 0.60 * t ** 0.7 + 0.20 * t ** 5)
        for row in range(4):
            t0, t1 = row / 4, (row + 1) / 4
            for i in range(n):
                v = ring(ax, x, z, (i + 0.5) * TAU / n)
                flute = 0.94 if i % 2 else 1.06
                p0, p1 = foot + ax * H * t0 + v * prof(t0) * flute, foot + ax * H * t1 + v * prof(t1) * flute
                e = W.unit(p1 - p0)
                f.plate((p0 + p1) / 2, square(v, e), e, (TAU * (prof(t0) + prof(t1)) / 2 / n * 0.97, 1.4, float(W.np.linalg.norm(p1 - p0)) * 0.98), "cup")
        for i in range(n):                                  # a rolled lip
            v = ring(ax, x, z, (i + 0.5) * TAU / n)
            d = W.unit(v + ax * 0.15)
            f.plate(foot + ax * (H + 0.6) + v * (prof(1.0) + 1.2), square(ax, d), d, (TAU * prof(1.0) / n * 1.02, 1.4, 3.6), "lip")
        bed = foot + ax * H * 0.74                          # the eggs, high enough to see from outside
        r1 = prof(0.74)
        for i in range(5):
            v = ring(ax, x, z, i * TAU / 5 + 0.3)
            for s in range(2):                              # round: two squares laid across one another
                u = ring(ax, x, z, i * 1.3 + s * math.pi / 4)
                f.plate(bed + v * r1 * 0.58 + ax * (0.8 + 0.7 * (i % 2)), W.unit(ax + v * -0.25), square(u, ax), (r1 * 0.50, 3.0, r1 * 0.50), "egg")
        for s in range(2):
            u = ring(ax, x, z, 0.4 + s * math.pi / 4)
            f.plate(bed + ax * 3.8, ax, u, (r1 * 0.50, 3.0, r1 * 0.50), "egg")
    return f.finish(12.0, heart=ROOM)


def chilli():
    """A chilli bush: a small forked bush, pointed leaves above, and long curved peppers hanging under every fork."""
    f = Figure()
    o0 = polar(1, 0.6)
    trunk = walk(o0 * 11.0 - UP * 7.0, lambda t: UP + o0 * (0.25 - 0.5 * t), 5, 5.6)
    stalk(f, trunk, lambda t: 4.2 - 0.9 * t, "trunk")
    fork, _ = tip(trunk)
    for k in range(5):
        a = 0.6 + k * TAU / 5
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bough = walk(fork, lambda t, o=o, k=k: o * (0.85 + 0.2 * t) + UP * (1.0 - 0.6 * t + 0.12 * (k % 2)), 6, 5.6)
        stalk(f, bough, lambda t: 2.8 - 1.1 * t, "bough")
        for j in (2, 4, 5):
            c, g, L, t = bough[j]
            for m in (-1, 1):
                twig = walk(c, lambda s, m=m, side=side, o=o: side * m * 0.9 + o * 0.35 + UP * (0.8 - 0.7 * s), 3, 3.8)
                stalk(f, twig, lambda s: 1.5, "twig", False)
                e, q = tip(twig)
                for w in range(2):                          # leaves sit on top
                    d = W.unit(q + W.np.cross(UP, q) * (0.8 if w else -0.8) + UP * 0.35)
                    leaf = walk(e, lambda s, d=d: d + UP * (0.25 - 0.9 * s), 4, 3.7)
                    strap(f, leaf, W.unit(W.np.cross(UP, d)), lambda s: 7.0 * math.sin(math.pi * (0.16 + 0.80 * s)), lanes=1, thick=0.9, part="leaf", fill=0.95)
                if j == 4 and m == -1:
                    continue
                hang = W.unit(side * m * 0.6 + o * 0.5)      # a pepper: cap, shoulders, then a long curve to a point
                pod = walk(twig[1][0] - UP * 1.0, lambda s, hang=hang: -UP * (1.0 - 0.35 * s) + hang * (0.22 + 0.95 * s * s), 7, 3.5 + 0.35 * (k % 3))
                f.plate(pod[0][0], hang, pod[0][1], (3.4, 3.4, 2.4), "calyx")
                for i, (p, h, l, s) in enumerate(pod[1:]):
                    w = 5.0 * (1.0 - s) ** 0.62 + 0.9
                    f.plate(p, square(hang, h), h, (w, w, l * 0.97), "pepper")
                    if w > 2.6:
                        f.plate(p, W.unit(square(hang, h) + W.unit(W.np.cross(h, hang))), h, (w * 0.94, w * 0.94, l * 0.90), "pepper")
    return f.finish(12.0, heart=ROOM)


def chestnut():
    """A chestnut: a stout little tree with long toothed leaves in fans, and big spiny burrs, the ripe ones split in four with nuts inside."""
    f = Figure()

    def burr(at, ax, r, split):
        x, z = frame(ax)
        turn = math.pi * (3.0 - math.sqrt(5.0))
        N = 40
        for i in range(N):                                  # spines all over, but not where it is open
            h = 1.0 - 2.0 * (i + 0.5) / N
            d = W.unit(ring(ax, x, z, i * turn) * math.sqrt(max(0.0, 1 - h * h)) + ax * h)
            if split and h > 0.30:
                continue
            f.plate(at + d * r * 1.30, square(ax if abs(h) < 0.9 else x, d), d, (1.2, 1.2, r * 0.62), "spine")
        for row, h in enumerate((-0.55, 0.12)):             # the husk
            for i in range(8):
                v = ring(ax, x, z, (i + 0.5 * row) * TAU / 8)
                s = math.sqrt(1 - h * h)
                n = W.unit(v * s + ax * h)
                f.plate(at + n * r * 0.92, n, square(ax, n), (TAU * r * s / 8 * 0.96, 1.2, r * 0.66), "husk")
        if split:                                           # four flaps thrown open, three nuts in the middle
            for i in range(4):
                v = ring(ax, x, z, i * TAU / 4)
                flap = walk(at + v * r * 0.92 + ax * r * 0.42, lambda t, v=v: ax * (0.8 - 0.7 * t) + v * (0.5 + 0.7 * t), 3, r * 0.42)
                strap(f, flap, W.unit(W.np.cross(ax, v)), lambda t: r * (1.05 - 0.75 * t), lanes=1, thick=1.6, part="husk", fill=0.96)
                for c, g, L, t in flap:
                    for m in (-1, 0, 1):
                        d = W.unit(square(-ax + v, g) + W.unit(W.np.cross(ax, v)) * m * 0.5)
                        f.plate(c + d * r * 0.30, square(g, d), d, (0.9, 0.9, r * 0.50), "spine")
            for i in range(3):
                v = ring(ax, x, z, i * TAU / 3 + 0.5)
                for s in range(2):
                    n = ring(ax, x, z, i * TAU / 3 + 0.5 + s * math.pi / 2)
                    f.plate(at + ax * r * 0.42 + v * r * 0.36, n, W.unit(ax + v * 0.2), (r * 0.60, r * 0.40, r * 0.72), "nut")
        else:
            f.plate(at + ax * r * 0.86, ax, x, (r * 0.8, 1.2, r * 0.8), "husk")

    o0 = polar(1, 0.8)
    trunk = walk(o0 * 12.0 - UP * 7.0, lambda t: UP + o0 * (0.35 - 0.75 * t), 7, 5.4)
    stalk(f, trunk, lambda t: 6.4 - 2.2 * t, "trunk")
    fork, _ = tip(trunk)
    for k in range(3):                                      # three boughs: a burr hangs from the bend of each, a fan of leaves ends it
        a = 0.8 + k * TAU / 3 + 0.4
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bough = walk(fork, lambda t, o=o, k=k: o * (0.65 + 0.7 * t) + UP * (1.25 - 1.0 * t + 0.15 * k), 8, 5.8)
        stalk(f, bough, lambda t: 4.0 - 1.7 * t, "bough")
        for j in (4, 8):
            c, g = (bough[j][0], bough[j][1]) if j < 8 else tip(bough)
            up = W.unit(UP + o * (0.15 if j < 8 else 0.55))
            x, z = frame(up)
            size = 0.72 if j < 8 else 1.0
            for i in range(5 if j == 8 else 3):
                v = W.unit(ring(up, x, z, i * TAU / (5 if j == 8 else 3) + k) + up * (0.35 if j == 8 else 0.9))
                leaf = walk(c + v * 1.6, lambda s, v=v, up=up: v + up * (0.35 - 1.0 * s), 6, 4.8 * size)
                strap(f, leaf, W.unit(W.np.cross(up, v)), lambda s: size * 9.6 * math.sin(math.pi * (0.10 + 0.84 * s)) ** 0.9, lanes=2, thick=1.0, keel=0.18, part="leaf", fill=0.94)
        c, g, L, t = bough[6]
        r = (11.5, 9.0, 10.5)[k]
        drop = walk(c - UP * 1.8, lambda t: -UP + o * 0.15, 3, 3.6)
        stalk(f, drop, lambda t: 2.0, "twig", False)
        split = k != 1
        burr(tip(drop)[0] - UP * r * 1.25, W.unit(o - UP * 0.15) if split else -UP, r, split)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "InkCap": (ink_cap, "tall shaggy bells on thin stems, the oldest melting away at the rim in drips",
        "Tall shaggy bells on thin stems. The old ones run away at the edges, a drip at a time, until there is only the stem. Each element is its own plant."),
    "NestCup": (nest_cup, "a crowd of deep fluted cups, each with a clutch of round flat eggs in the bottom",
        "A crowd of deep cups, each with a clutch of small round eggs in it. No bird has ever admitted to this. Each element is its own plant."),
    "Chilli": (chilli, "a small forked bush with long curved peppers hanging under every fork",
        "A small bush hung with long curved peppers. It is quite safe to look. Each element is its own plant."),
    "Chestnut": (chestnut, "a stout little tree with fans of long leaves and big spiny burrs, the ripe ones split open round their nuts",
        "A stout little tree hung with spiny burrs. The ripe ones have split, and there is something good in the middle. Mind your hull. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
