#!/usr/bin/env python3
"""Six plants known by one line each: a lean, a funnel, a row, a fork, a nod and a bare bough (FigureFlora).

    python3 Tools/Build/grace_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Palm stands by open sand and water, Calla at a wet edge, BleedingHeart and Staghorn in shade, Barley in open ground, Magnolia at a wood's edge.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from plain_figures import around, stalk, tip
from wild_figures import ROOM, UP, strap, walk
import world as W


def palm():
    """Palms: ringed trunks that lean out and then stand up, a crown of feathers that rise and fall, nuts under it."""
    f = Figure()
    for q, (a, tall, big) in enumerate(((0.5, 92.0, 1.0), (2.9, 64.0, 0.84))):
        o = polar(1, a)
        n = round(tall / 5.6)
        path = walk(o * 11.0 - UP * 8.0, lambda t: UP + o * 1.15 * (1 - t) ** 1.6, n, tall / n)
        for j, (c, g, L, t) in enumerate(path):            # the trunk: four staves a ring, each ring flared at its top
            r = big * (3.3 + 2.0 * (1 - t) ** 6 - 0.9 * t)
            x, z = around(g, o)
            for i in range(4):
                b = (i + 0.5 * (j % 2)) * TAU / 4
                d = x * math.cos(b) + z * math.sin(b)
                e = W.unit(g + d * 0.14)
                f.plate(c + d * r * 0.62, square(d, e), e, (r * 1.18, 1.1, L * 0.92), "trunk", j == 0 and i < 2)
        p, g = tip(path)
        for ring, (count, long, rise, fall) in enumerate(((9, 50.0, 0.55, 1.9), (7, 46.0, 1.35, 2.3))):
            for k in range(count):
                b = a + (k + 0.5 * ring) * TAU / count
                d, side = polar(1, b), polar(1, b + math.pi / 2)
                m = 9
                frond = walk(p + d * 1.6 * big + g * (1.0 + 2.2 * ring), lambda t: d * (0.9 + 0.2 * t) + UP * (rise - fall * t), m, long * big / m)
                for c, h, L, t in frond:
                    y = square(UP, h)
                    f.plate(c, y, h, (1.7 - 0.9 * t, 1.0, L * 0.94), "rachis")
                    R = big * 15.5 * math.sin(math.pi * min(1.0, 0.20 + 0.74 * t)) ** 0.7
                    for s in (-1, 1):
                        e = W.unit(side * s + h * 0.75 - y * (0.25 + 0.55 * t))
                        f.plate(c + e * (0.8 + R * 0.48), square(y, e), e, (3.0 * big, 0.6, R * 0.92), "leaflet")
        for k in range(5):                                 # the nuts
            d = polar(1, a + 0.4 + k * TAU / 5)
            c = p + d * 4.6 * big - g * 2.6
            for i in range(3):
                e = polar(1, a + k + i * TAU / 3)
                f.plate(c + e * 1.2 * big, e, UP, (2.9 * big, 1.6, 5.0 * big), "nut")
    return f.finish(12.0, heart=ROOM)


def calla():
    """Calla lilies: one white sheet wound into a funnel with a single long lip, a lit finger inside, arrowhead leaves below."""
    f = Figure()
    for q, (a, tall, s) in enumerate(((0.3, 64.0, 1.0), (1.75, 46.0, 0.84), (3.1, 57.0, 0.94), (4.4, 38.0, 0.76), (5.4, 50.0, 0.86))):
        o = polar(1, a)
        n = round(tall / 6.2)
        path = walk(o * 9.2 - UP * 8.0, lambda t: UP + o * 0.34 * t * t, n, tall / n)
        stalk(f, path, o, 2.2 * s, 1.7 * s)
        p, g = tip(path)
        x, z = around(g, o)
        m, rows = 12, 6

        def sheet(b, v):
            """A point of the sheet: b round the funnel (0 is the lip), v from the throat to the edge."""
            lip = max(0.0, math.cos(b / 2)) ** 5
            out = 1.6 + 3.4 * v + (4.6 + 7.5 * lip) * v ** 3
            up = 19.0 * v - (1.0 + 5.0 * lip) * v ** 4
            pull = 1.0 - 0.55 * lip * v ** 4                # the lip draws in to its point
            return p + s * (g * up + x * out * math.cos(b) + z * out * math.sin(b) * pull)

        for i in range(m):
            b = (i + 0.5 - m / 2) * TAU / m
            for j in range(rows):
                lo, hi, h = j / rows, (j + 1) / rows, (j + 0.5) / rows
                e = sheet(b, hi) - sheet(b, lo)
                w = sheet(b + TAU / m / 2, h) - sheet(b - TAU / m / 2, h)
                L, wide = float(np.linalg.norm(e)), float(np.linalg.norm(w))
                e = W.unit(e)
                f.plate(sheet(b, h), W.unit(np.cross(e, W.unit(w))), e, (max(1.0, wide * 0.97), 0.8, L * 0.96), "sheet")
        e = W.unit(x * 1.0 - g * 0.55)                     # and one drop of a tip on it
        f.plate(sheet(0.0, 1.0) + e * 1.7 * s, square(g, e), e, (2.4 * s, 0.8, 4.0 * s), "sheet")
        for i in range(5):                                 # the lit finger
            f.plate(p + g * (4.5 + 3.6 * i) * s, x, g, ((2.6 - 0.16 * i) * s, (2.6 - 0.16 * i) * s, 3.4 * s), "finger")
    for k in range(7):                                     # arrowhead leaves on stalks
        a = k * TAU / 7 + 0.8
        d, side = polar(1, a), polar(1, a + math.pi / 2)
        arm = walk(d * 9.0 - UP * 8.0, lambda t: UP + d * (0.25 + 0.55 * t), 4, 5.4 + 0.7 * (k % 3))
        stalk(f, arm, d, 1.4, 1.1, "petiole", k % 2 == 0)
        e, h = tip(arm)
        strap(f, walk(e, lambda t: d + UP * (0.55 - 1.15 * t), 5, 6.0), side, lambda t: 15.5 * (1 - t) ** 0.8, lanes=2, thick=0.7, keel=0.24, fill=0.94)
        for m in (-1, 1):                                  # the two barbs behind
            y = W.unit(side * m * 0.75 - d * 0.75 + UP * 0.1)
            f.plate(e + y * 5.0, square(UP, y), y, (5.0, 0.7, 9.4), "leaf")
    return f.finish(12.0, heart=ROOM)


def bleeding_heart():
    """Bleeding hearts: long arching stems, and under each a row of hanging hearts that shrink toward the end, each with a drop."""
    f = Figure()
    for q, (a, long, s) in enumerate(((0.35, 122.0, 1.0), (1.95, 100.0, 0.84), (3.55, 116.0, 0.95), (5.1, 104.0, 0.88))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = 15
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP * (2.1 * (1 - t) ** 1.5 - 0.55 * t) + o * (0.25 + 0.95 * t), n, long / n)
        stalk(f, path, side, 1.8, 0.8)
        for k in range(5):
            c, g, L, t = path[(6, 8, 10, 12, 14)[k]]
            size = s * (20.0 - 2.7 * k)
            hang = c - UP * (2.4 + 0.1 * size)
            f.plate(c - UP * (1.4 + 0.08 * size), side, UP, (0.7, 0.7, 2.6 + 0.2 * size), "thread")
            g2 = o                                         # the heart faces across the stem, so the row is seen from the side
            rim = ((0.0, 0.20), (0.20, 0.0), (0.42, 0.06), (0.52, 0.28), (0.40, 0.56), (0.0, 0.98))
            for m in (-1, 1):                              # each half is an outline of slanted bars from the cleft round to the point
                for (u0, v0), (u1, v1) in zip(rim, rim[1:]):
                    q0, q1 = hang + g2 * m * size * u0 - UP * size * v0, hang + g2 * m * size * u1 - UP * size * v1
                    e, R = W.unit(q1 - q0), float(np.linalg.norm(q1 - q0))
                    inward = square(hang - UP * size * 0.4 - (q0 + q1) / 2, e)
                    f.plate((q0 + q1) / 2 + inward * size * 0.06, side, e, (size * 0.13, size * 0.24, R * 0.98), "heart")
            for m in (-1, 1):                              # the tips that curl out
                e = W.unit(g2 * m * 0.9 + UP * 0.35)
                f.plate(hang + g2 * m * size * 0.16 - UP * size * 0.96 + e * size * 0.07, side, e, (size * 0.10, 0.9, size * 0.26), "drop")
            f.plate(hang - UP * size * 1.12, side, UP, (size * 0.15, size * 0.15, size * 0.40), "drop")
        for k in range(3):                                 # cut leaves low on the stem, each in three
            c, g, L, t = path[1 + k]
            for m in (-1, 1):
                d = W.unit(side * m + o * (0.3 - 0.2 * k) + UP * 0.35)
                y = W.unit(np.cross(UP, d))
                arm = 5.0
                f.plate(c + d * arm * 0.5, square(UP, d), d, (0.8, 0.6, arm), "petiole")
                for v in (-1, 0, 1):
                    e = W.unit(d + y * v * 0.95 - UP * 0.25)
                    R = 13.0 if v == 0 else 10.0
                    f.plate(c + d * arm + e * R * 0.32, square(UP, e), e, (4.6, 0.6, R * 0.52), "leaf")
                    f.plate(c + d * arm + e * R * 0.76, square(UP, e), e, (2.9, 0.6, R * 0.36), "leaf")
    return f.finish(12.0, heart=ROOM)


def staghorn():
    """A staghorn fern: round shields pressed flat round the heart, and antlers that climb out of them, fork, fork again and droop."""
    f = Figure()
    for k in range(7):                                     # the shields, lapping
        a = k * TAU / 7
        d, side = polar(1, a), polar(1, a + math.pi / 2)
        for i in range(5):
            b = (i - 2) * 0.52
            e = W.unit(UP * math.cos(b) + side * math.sin(b) + d * 0.34)
            c = d * (11.0 + 0.8 * (k % 2)) - UP * 8.0
            f.plate(c + e * 6.6, square(d, e), e, (4.4, 0.9, 12.4), "shield", i == 2)
            f.plate(c + e * 15.0, square(d, W.unit(e + d * 0.4)), W.unit(e + d * 0.4), (7.0, 0.8, 4.0), "shield")

    def horn(p, go, side, wide, long, depth):
        """One tine: a flat strap that bends down as it goes, and splits in two at its end."""
        steps = 4 if depth else 3
        path = walk(p, lambda t: go - UP * (0.10 + 0.42 * (3 - depth) / 3) * t, steps, long / steps)
        strap(f, path, side, lambda t: wide * (0.80 + 0.45 * t * t if depth else 1.0 - 0.72 * t), lanes=2 if depth > 1 else 1, thick=0.9, part="horn", keel=0.10, fill=0.94)
        if depth == 0:
            return
        e, g = tip(path)
        x = W.unit(side - g * float(np.dot(side, g)))
        for m in (-1, 1):
            h = W.unit(g + x * m * (0.42 + 0.10 * (3 - depth)) - UP * 0.05)
            horn(e + x * m * wide * 0.26, h, W.unit(x - g * m * 0.45), wide * 0.66, long * (0.76 if m > 0 else 0.62), depth - 1)

    for k in range(6):
        a = k * TAU / 6 + 0.25
        d, side = polar(1, a), polar(1, a + math.pi / 2)
        high = 1.5 if k % 2 else 0.75
        horn(d * 14.0 + UP * 4.0, W.unit(d + UP * high), side, 7.4, 26.0 if k % 2 else 22.0, 3 if k % 2 else 2)
    return f.finish(12.0, heart=ROOM)


def barley():
    """Barley: thin straws all bowing one way, two rows of grain on each nodding ear, and a comb of long hairs past the end of it."""
    f = Figure()
    wind = polar(1, 0.6)
    across = polar(1, 0.6 + math.pi / 2)
    for q in range(17):
        a, r = q * W.GOLDEN, 9.0 + 1.35 * q
        o = polar(1, a)
        tall = 50.0 + 13.0 * math.sin(2.4 * q)
        n = max(5, round(tall / 7.4))
        path = walk(o * r - UP * 8.0, lambda t: UP + o * 0.10 + wind * (0.10 + 0.75 * t ** 3), n, tall / n)
        stalk(f, path, wind, 0.95, 0.75, "straw", q < 6)
        p, g = tip(path)
        ear = walk(p, lambda t: g + wind * (0.35 + 0.9 * t) - UP * (0.35 + 1.25 * t), 7, 3.0)
        for j, (c, h, L, t) in enumerate(ear):
            x = W.unit(across - h * float(np.dot(across, h)))
            for m in (-1, 1):
                e = W.unit(h + x * m * 0.42)
                f.plate(c + x * m * 1.35, W.unit(np.cross(e, x)), e, (2.0 * (1 - 0.35 * t), 1.7, 3.7), "grain")
                awn = W.unit(h + x * m * (0.42 - 0.22 * t))
                R = 17.0 - 3.0 * t
                f.plate(c + x * m * 2.0 + awn * (1.9 + R / 2), W.unit(np.cross(awn, x)), awn, (0.5, 0.5, R), "awn")
        for k in (1, 3):                                   # one ribbon leaf at each joint
            c, h, L, t = path[k]
            b = a + 2.0 * k + q
            d = polar(1, b)
            strap(f, walk(c, lambda t: d * (0.4 + 0.8 * t) + UP * (1.1 - 2.1 * t), 4, 4.6), polar(1, b + math.pi / 2), lambda t: 2.3 * (1 - 0.65 * t), thick=0.5, fill=0.94)
    return f.finish(12.0, heart=ROOM)


def magnolia():
    """A magnolia before its leaves: bare grey boughs that turn up at the ends, and on every end one great cup of petals."""
    f = Figure()
    ends = []

    def bough(p, go, long, thick, depth, seed):
        n = max(2, round(long / 7.0))
        path = walk(p, lambda t: go + UP * 0.75 * t * t + polar(1, seed * 2.1) * 0.16 * math.sin(4 * t + seed), n, long / n)
        for j, (c, g, L, t) in enumerate(path):
            w = thick * (1 - 0.32 * t)
            x, z = around(g, polar(1, seed))
            for i in range(3 if thick > 2.4 else 1):
                if thick > 2.4:
                    d = x * math.cos(i * TAU / 3) + z * math.sin(i * TAU / 3)
                    f.plate(c + d * w * 0.36, d, g, (w * 0.86, w * 0.42, L * 0.96), "bough", depth == 2 and j == 0)
                else:
                    f.plate(c, x, g, (w, w, L * 0.96), "bough")
        e, g = tip(path)
        if depth == 0:
            ends.append((e, W.unit(g + UP * 0.8), seed))
            return
        x, z = around(g, polar(1, seed))
        for i in range(3 if depth == 2 else 2):
            b = seed * 1.7 + i * TAU / (3 if depth == 2 else 2)
            d = x * math.cos(b) + z * math.sin(b)
            bough(e, W.unit(g + d * (0.95 if depth == 2 else 0.80)), long * 0.70, thick * 0.66, depth - 1, seed * 1.31 + i + 0.7)

    for q, a in enumerate((0.4, 3.3)):
        o = polar(1, a)
        bough(o * 12.0 - UP * 8.0, W.unit(UP + o * 0.28), 40.0 - 8.0 * q, 5.4 - 0.8 * q, 2, 1.0 + q)
    for k, (p, g, seed) in enumerate(ends):
        x, z = around(g, polar(1, seed))
        wide = (0.10, 0.34, 0.60)[k % 3]                   # some still shut, some open
        for ring, count in enumerate((3, 6)):
            for i in range(count):
                b = (i + 0.5 * ring) * TAU / count
                d = x * math.cos(b) + z * math.sin(b)
                side = W.unit(np.cross(g, d))
                flare = wide * (0.45 + 0.75 * ring)
                strap(f, walk(p + d * 1.4 + g * 0.6, lambda t: g * (0.35 + 1.1 * t) + d * (1.25 * (1 - t) ** 1.5 + flare * 0.9 - 0.30 * t), 5, 4.2 + 0.4 * ring), side,
                      lambda t: (9.6 if ring else 8.4) * math.sin(math.pi * (0.26 + 0.69 * t)) ** 0.9, thick=0.9, part="petal", fill=0.97)
        f.plate(p + g * 3.4, x, g, (1.8, 1.8, 5.2), "cone")
        f.plate(p + g * 0.2, x, g, (2.6, 2.6, 1.8), "bud")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Palm": (palm, "ringed trunks that lean, a falling crown and nuts",
        "Two ringed trunks that lean away and then think better of it, each under a falling crown of feathers. Mind the nuts. Each element is its own plant."),
    "Calla": (calla, "single sheets wound into funnels, a lit finger in each",
        "One smooth sheet wound into a funnel, with a single long lip and a lit finger inside. There is nothing else to it. Each element is its own plant."),
    "BleedingHeart": (bleeding_heart, "arching stems hung with rows of hearts",
        "Long arching stems, and under each one a row of hearts, every one smaller than the last, every one letting go of a drop. Each element is its own plant."),
    "Staghorn": (staghorn, "round shields and forked antlers",
        "Round shields pressed close about the heart, and out of them flat antlers that fork, fork again and bow. Each element is its own plant."),
    "Barley": (barley, "bowing ears of grain with long hairs",
        "Thin straws all bowing the one way, two rows of grain on each, and a comb of long hairs. It shows you the wind. Each element is its own plant."),
    "Magnolia": (magnolia, "bare boughs with one great cup on every end",
        "Bare boughs, not a leaf anywhere, and on every end one great cup of petals. It could not wait. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
