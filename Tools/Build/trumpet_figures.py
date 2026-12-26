#!/usr/bin/env python3
"""A trumpet cell, a pollen grain and an old man's beard (FigureFlora).

    python3 Tools/Build/trumpet_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Clematis stands on the ground; Stentor holds on by its foot; Pollen drifts. Written into the game by
author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from wild_figures import ROOM, UP
import world as W

GOLD = 2.39996


def stentor():
    """A Stentor: a trumpet that is one cell, striped from foot to rim, with a crown of beating hairs that winds down into its throat."""
    f = Figure()
    FOOT, RIM = -92.0, 34.0

    def wide(y):                                                 # the radius of the trumpet at height y
        t = (y - FOOT) / (RIM - FOOT)
        return 3.0 + 15.0 * t ** 1.1 + 27.0 * t ** 6.0
    rows = 15
    ys = [FOOT + (RIM - FOOT) * (1 - (1 - j / rows) ** 1.12) for j in range(rows + 1)]
    for j in range(rows):
        n = 8 if j < 5 else 16
        for i in range(n):                                       # the stripes, each leaning a little on the last
            u0, u1 = (i + 0.0) * TAU / n + 0.05 * j, (i + 0.0) * TAU / n + 0.05 * (j + 1)
            a, b = polar(wide(ys[j]), u0) + UP * ys[j], polar(wide(ys[j + 1]), u1) + UP * ys[j + 1]
            o = polar(1.0, (u0 + u1) / 2)
            w = TAU * (wide(ys[j]) + wide(ys[j + 1])) / 2 / n
            bar(f, a, b, o, w * (0.66 if i % 2 or n == 8 else 0.42), 1.5, "stripe" if i % 2 or n == 8 else "pale", j == 9 and i == 0)
    turns, n = 1.72, 74                                          # the crown: once round the rim, then down into the throat
    def crown(t):
        u = turns * TAU * t
        s = max(0.0, (t - 0.60) / 0.40)
        return polar(wide(RIM) * (1.0 - 0.74 * s ** 0.85) + 0.6, u) + UP * (RIM + 2.0 - 15.0 * s ** 1.6), u
    for i in range(n):
        (a, u0), (b, u1) = crown(i / n), crown((i + 1) / n)
        o = polar(1.0, (u0 + u1) / 2)
        bar(f, a, b, UP, 3.0, 2.2, "lip")
        s = i / n
        h = 13.0 if s < 0.60 else 13.0 - 7.0 * (s - 0.60) / 0.40
        d = W.unit(o * 0.55 + UP * (0.9 + 0.35 * math.sin(6 * TAU * s)) + polar(1.0, u0 + TAU / 4) * 0.30)
        bar(f, (a + b) / 2 + d * 1.6, (a + b) / 2 + d * h, W.unit(W.np.cross(d, o)), 1.7, 0.9, "hair")
    for i in range(6):                                           # a string of beads down the middle: it keeps its plans in every one
        c = UP * (-20.0 - 9.6 * i)
        r = 4.2 - 0.32 * i
        for k in range(4):
            o = polar(1.0, k * TAU / 4 + 0.4 * i)
            f.plate(c + o * r * 0.62, o, UP, (r * 1.25, 1.4, r * 1.7), "bead")
    for i in range(7):                                           # the holdfast
        o = polar(1.0, i * TAU / 7 + 0.3)
        p = UP * (FOOT + 1.0) + o * 3.0
        bar(f, p, p + o * 8.0 + UP * -5.0, UP, 2.4, 1.4, "foot")
        bar(f, p + o * 8.0 + UP * -5.0, p + o * 17.0 + UP * -7.0, UP, 1.7, 1.2, "foot")
    return f.finish(12.0, heart=ROOM)


def pollen():
    """A grain of pollen from a hibiscus: a ball of net with a spike standing on every knot, and round windows to leave by."""
    f = Figure()
    R, n = 44.0, 52
    pts = []
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        r = math.sqrt(1 - y * y)
        pts.append(polar(r, i * GOLD) + UP * y)
    pts = [W.unit(p) for p in pts]
    np = W.np
    port = set()                                                 # the windows, spread out by the same turn
    for i in range(6):
        y = 1 - 2 * (i + 0.5) / 6
        c = polar(math.sqrt(1 - y * y), i * GOLD + 0.7) + UP * y
        port.add(max(range(n), key=lambda m: float(np.dot(pts[m], c))))
    first = True
    for me in range(n):                                          # the net between the knots
        i = me
        near = sorted((float(np.linalg.norm(pts[i] - pts[j])), j) for j in range(n) if j != i)[:6]
        for dist, j in near:
            i = me
            if j < i and i in [m for _, m in sorted((float(np.linalg.norm(pts[j] - pts[q])), q) for q in range(n) if q != j)[:6]]:
                continue
            if dist > 0.66 or (i in port and j in port):
                continue
            a, b = pts[i], pts[j]
            if i in port:
                i, j, a, b = j, i, b, a
            ea, eb = 0.09, 0.42 if j in port else 0.09          # a strand that meets a window stops at its rim
            p, q = W.unit(a + (b - a) * ea) * R, W.unit(b + (a - b) * eb) * R
            bar(f, p, q, W.unit(p + q), 2.6, 2.0, "net", first)
            first = False
    for i, o in enumerate(pts):
        x, z = frame(o)
        if i in port:                                            # a window: a ring with a thin lid inside it
            for k in range(12):
                a, b = ring(o, x, z, k * TAU / 12), ring(o, x, z, (k + 1) * TAU / 12)
                bar(f, o * (R + 0.6) + a * 11.5, o * (R + 0.6) + b * 11.5, o, 2.4, 2.6, "window")
            for k in range(6):
                a = ring(o, x, z, k * TAU / 6 + 0.3)
                f.plate(o * (R - 0.6) + a * 6.0, o, a, (3.0, 1.2, 7.0), "lid")
            continue
        for k in range(3):                                       # a spike: broad where it stands, blunt at the end
            a = ring(o, x, z, k * TAU / 3 + i)
            bar(f, o * (R + 1.6) + a * 3.0, o * (R + 9.0) + a * 1.6, a, 3.6, 1.4, "spike")
        bar(f, o * (R + 9.2), o * (R + 22.0), x, 2.0, 2.0, "tip")
    return f.finish(12.0, heart=ROOM)


def clematis():
    """A clematis gone to seed, the old man's beard: every seed on the ball has a long silk tail, and they all swirl the same way."""
    f = Figure()
    n = 50
    for i in range(n):
        y = 1 - 1.80 * (i + 0.5) / n
        o = W.unit(polar(math.sqrt(max(0.0, 1 - y * y)), i * GOLD) + UP * y)
        side = W.unit(W.np.cross(UP, o)) if abs(y) < 0.985 else polar(1.0, i * GOLD + TAU / 4)
        L = 46.0 + 9.0 * math.sin(i * 1.7)
        def line(t, o=o, side=side, L=L):                        # out from the seed, then round with the others
            return o * (14.5 + L * (t - 0.26 * t * t)) + side * (30.0 * t ** 1.9) + UP * (9.0 * t * t)
        f.plate(o * 15.6, side, o, (3.4, 2.4, 5.2), "seed", i == 0)
        parts = 7
        for j in range(parts):
            a, b = line(0.10 + 0.90 * j / parts), line(0.10 + 0.90 * (j + 1) / parts)
            d = W.unit(b - a)
            out = W.unit(W.np.cross(d, W.np.cross(o, d)))
            bar(f, a, b, out, 1.5 - 0.08 * j, 1.1, "tail")
            if j == 0:
                continue
            across = W.unit(W.np.cross(d, out))
            for s in (-1, 1):                                    # the silk
                h = 8.4 * math.sin(math.pi * (0.22 + 0.62 * j / parts))
                e = W.unit(across * s + d * 0.95 + out * 0.15)
                bar(f, a + e * 0.9, a + e * h, out, 0.9, 0.7, "silk")
    for i in range(5):                                           # the knob the seeds stand on
        o = polar(1.0, i * TAU / 5)
        bar(f, UP * -13.6 + o * 6.0, UP * -19.0 + o * 2.6, o, 4.2, 1.4, "seed")
    pts = [UP * -18.0, UP * -30.0 + polar(1.5, 0.4), UP * -48.0 + polar(4.0, 0.6), UP * -66.0 + polar(8.0, 0.9), UP * -84.0 + polar(9.0, 1.4), UP * -104.0 + polar(6.0, 1.9)]
    for m, (p, q) in enumerate(zip(pts, pts[1:])):
        d = W.unit(q - p)
        x, z = frame(d)
        for h in range(2):
            a, b = p + (q - p) * (h / 2), p + (q - p) * ((h + 1) / 2)
            for i in range(3):
                o = ring(d, x, z, i * TAU / 3)
                bar(f, a + o * 1.9, b + o * 1.9, o, 3.0, 1.2, "stalk")
        if m in (2, 4):                                          # two leaves at a joint, each of three leaflets
            for s in (0.0, math.pi):
                lo = W.unit(polar(1.0, 1.1 * m + s) + UP * 0.35)
                sd = W.unit(W.np.cross(lo, UP))
                bar(f, p + lo * 2.6, p + lo * 14.0, UP, 1.7, 1.2, "stalk")
                for turn in (-0.95, 0.0, 0.95):
                    ld = W.unit(lo * math.cos(turn) + sd * math.sin(turn) + UP * -0.12)
                    ls = W.unit(W.np.cross(ld, UP))
                    base = p + lo * (14.6 if turn == 0.0 else 13.0)
                    for h in range(4):
                        w = 6.4 * math.sin(math.pi * (0.24 + 0.68 * h / 4))
                        c = base + ld * (4.4 + 5.6 * h) + UP * (-0.22 * h * h)
                        for e in (-1, 1):
                            f.plate(c + ls * (e * (w / 2 + 0.2)), W.unit(W.np.cross(ld, ls) + ls * (0.4 * e)), ld, (w, 1.2, 5.3), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Stentor": (stentor, "a striped trumpet on a thin foot, with a crown of hairs that winds down into its throat",
        "A trumpet, and one single cell. Cut it in two and you have two trumpets. Each element is its own plant."),
    "Pollen": (pollen, "a ball of net with a blunt spike on every knot and round windows to leave by",
        "It was meant for one particular flower. It has got into everything else. Each element is its own plant."),
    "Clematis": (clematis, "a ball of seeds, each with a long silk tail, all swirling the same way",
        "The flower was nothing much. This is what it was for. Each seed has packed a feather. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
