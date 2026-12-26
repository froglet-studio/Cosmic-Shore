#!/usr/bin/env python3
"""From the croft: a sheaf of wheat, a ponytail palm, penny buns and an old stump (FigureFlora).

    python3 Tools/Build/croft_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def wheat_sheaf():
    """A sheaf of wheat: a thick bundle of straws tied tight round the waist with a twisted band, fanning out below, and above it bursting into a crown of plump bristled ears that nod outward."""
    f = Figure()
    for i in range(18):          # the band, twisted from straw
        a0, a1 = i * TAU / 18, (i + 1) * TAU / 18
        for h, e in ((-52.0, 1.0), (-45.0, -1.0)):
            p = X * math.cos(a0) * 27.0 + FACE * math.sin(a0) * 27.0 + UP * (h - 1.6 * e)
            q = X * math.cos(a1) * 27.0 + FACE * math.sin(a1) * 27.0 + UP * (h + 1.6 * e)
            bar(f, p, q, W.unit(X * math.cos(a0) + FACE * math.sin(a0)), 6.0, 4.0, "band", root=i == 0 and e > 0)
    n = 40
    for k in range(n):
        q = math.sqrt((k + 0.7) / n)
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        waist = o * 22.0 * q - UP * 48.0
        foot = o * (10.0 + 38.0 * q) - UP * (112.0 - 6.0 * math.sin(k * 1.7))
        if q > 0.70:          # only the outer straws go down to the ground
            line, _ = bent([waist, (waist + foot) / 2 - o * 2.0, foot], [1.0, 1.0, 1.0], 9.0)
            for b, c in zip(line[:-1], line[1:]):
                bar(f, b, c, o, 4.0, 3.0, "straw")
        high = 74.0 - 58.0 * q ** 2 + 8.0 * math.sin(k * 2.9)
        out = 12.0 + 58.0 * q
        neck = o * out * 0.80 + UP * high * 0.62
        side = o * max(20.0, 14.0 + 26.0 * q)
        line, _ = bent([waist, side - UP * 18.0, side * 1.05 + UP * 8.0, neck] if high > 26.0 else [waist, side - UP * 22.0, neck], [1.0] * (4 if high > 26.0 else 3), 9.0)
        for b, c in zip(line[:-1], line[1:]):
            bar(f, b, c, o, 2.6, 2.4, "straw")
        d = W.unit(line[-1] - line[-2])
        t = np.cross(d, o) if abs(float(np.dot(d, o))) < 0.95 else X
        t = W.unit(t)
        p = line[-1]
        for i in range(6):          # the ear: grains in two rows with a bristle from each
            d = W.unit(d + o * 0.10 - UP * 0.05)
            for e in (-1.0, 1.0):
                g = W.unit(d + t * e * 0.42)
                c = p + t * e * 3.0
                bar(f, c, c + g * 7.6, W.unit(np.cross(t, d)), 5.4 - 0.4 * abs(i - 2), 5.0, "grain", fill=1.0)
                if i > 1 and i % 2 == (e > 0):
                    bar(f, c + g * 8.0, c + W.unit(g + d) * 19.0, o, 1.2, 1.2, "bristle", fill=1.0)
            p = p + d * 5.8
    return f.finish(12.0, heart=ROOM)


def ponytail():
    """A ponytail palm: a great swollen flask of a foot, cracked like a tortoise, drawn up into one thin bent trunk, and at the top a fountain of long ribbons that hang nearly back to the ground."""
    f = Figure()
    base = -UP * 88.0 - FACE * 26.0
    rind(f, base, UP, [(-26.0, 12.0), (-22.0, 28.0), (-8.0, 42.0), (8.0, 40.0), (22.0, 25.0), (36.0, 15.0), (50.0, 11.0)], 24, "foot", lobes=8, deep=0.10)
    P, r = bent([base + UP * 48.0, base + UP * 76.0 - X * 5.0, base + UP * 112.0 - X * 3.0, base + UP * 150.0 + X * 5.0], [10.0, 8.4, 7.4, 6.4], 8.8)
    lathe(f, P, r, 8, 2.6, "trunk", root=True)
    for k in range(9):          # roots, gripping
        o = X * math.cos(k * TAU / 9) + FACE * math.sin(k * TAU / 9)
        p = base - UP * 25.0 + o * 18.0
        bar(f, p, p + o * 11.0 - UP * 7.0, o, 4.0, 3.4, "root", fill=1.0)
    top = P[-1]
    for k in range(44):          # the ribbons, up a little and then a long way down
        h = (k + 0.5) / 44
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        rise, far = 46.0 - 40.0 * h, 30.0 + 34.0 * math.sqrt(h)
        fall = (46.0 + 52.0 * h) * (0.88 + 0.14 * math.sin(k * 2.7))
        t = np.cross(UP, o)
        line = W.resample(np.array([top + o * 3.0 + UP * (4.0 - 6.0 * h), top + o * far * 0.45 + UP * rise * 0.9, top + o * far * 0.82 + UP * rise * 0.72, top + o * far - UP * (fall * 0.25 - rise * 0.2), top + o * far * 1.04 - UP * fall]), 10.0)
        m = len(line) - 1
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, W.unit(np.cross(t, q - p)), 4.2 * (1.0 - 0.6 * ((i + 0.5) / m) ** 2), 1.8, "ribbon")
    return f.finish(12.0, heart=ROOM)


def porcini():
    """Two penny buns: a fat barrel of a stalk netted with raised threads, and a thick domed bun of a cap with a deep spongy cushion under it instead of gills."""
    f = Figure()
    for c, s, tilt in ((-UP * 16.0, 1.0, X * 0.06), (X * 70.0 - UP * 78.0 + FACE * 18.0, 0.56, X * 0.34 + FACE * 0.1), (-X * 62.0 - UP * 86.0 + FACE * 22.0, 0.44, -X * 0.42 + FACE * 0.1)):
        ax = W.unit(UP + tilt)
        foot = c - ax * 106.0 * s
        for i in range(7):          # what is left of the ground it was pulled from
            o = X * math.cos(i * TAU / 7) + FACE * math.sin(i * TAU / 7)
            bar(f, foot + o * 11.0 * s, foot + o * 13.0 * s - ax * 9.0, o, 5.0 * s, 3.0, "root", root=s == 1.0 and i == 0)
        rind(f, c - ax * 58.0 * s, ax, [(-46.0 * s, 14.0 * s), (-40.0 * s, 28.0 * s), (-22.0 * s, 35.0 * s), (0.0, 31.0 * s), (22.0 * s, 24.0 * s), (45.0 * s, 21.0 * s)], round(20 * s), "stalk")
        rind(f, c, ax, [(-13.0 * s, 24.0 * s), (-17.0 * s, 40.0 * s), (-14.0 * s, 57.0 * s), (-10.0 * s, 65.0 * s)], round(37 * s), "sponge")
        rind(f, c, ax, [(-8.0 * s, 67.0 * s), (-1.0 * s, 73.0 * s), (8.0 * s, 72.0 * s), (24.0 * s, 62.0 * s), (38.0 * s, 42.0 * s), (45.0 * s, 20.0 * s), (46.5 * s, 3.0 * s)], round(42 * s), "cap", door=-FACE if s == 1.0 else None)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(12 if s == 1.0 else 0):          # the net on the stalk: threads leaning both ways
            for e in (-1.0, 1.0):
                for j in range(3):
                    a = i * TAU / 12 + e * j * 0.26
                    h0, h1 = -14.0 - 13.0 * j, -26.0 - 13.0 * j
                    w0, w1 = 25.0 + 3.6 * j, 28.0 + 3.6 * j
                    p = c + ax * h0 + (u * math.cos(a) + v * math.sin(a)) * w0
                    q = c + ax * h1 + (u * math.cos(a + e * 0.26) + v * math.sin(a + e * 0.26)) * w1
                    bar(f, p, q, u * math.cos(a) + v * math.sin(a), 1.8, 1.8, "net")
    return f.finish(12.0, heart=ROOM)


def stump():
    """The stump of an old tree: a flat cut top with ring inside ring round the crystal, split by one long crack, bark in thick upright plates, roots running out, and one new twig with leaves."""
    f = Figure()
    sway = lambda a: 1.0 + 0.09 * math.cos(3 * a + 0.4) + 0.05 * math.cos(5 * a + 1.9)
    way = lambda a: X * math.cos(a) + FACE * math.sin(a)
    for k, a in enumerate((0.94, 2.19, 3.45, 4.71, 5.96)):          # roots down the flank and running out
        o = way(a)
        t = np.cross(UP, o)
        far = 128.0 + 14.0 * math.sin(k * 2.2)
        line, w = bent([o * 66.0 * sway(a) - UP * 27.0, o * (70.0 * sway(a) + 4.0) - UP * 42.0, o * (74.0 * sway(a) + 18.0) - UP * 58.0, o * 112.0 - UP * 65.0 + t * 5.0, o * far - UP * 70.0 - t * 8.0 * (-1) ** k], [8.0, 10.0, 12.0, 8.0, 3.4], 8.4)
        for p, q, b in zip(line[:-1], line[1:], w):
            s = W.unit(np.cross(q - p, UP))
            up = np.cross(s, W.unit(q - p))
            for e in (-1.0, 1.0):
                bar(f, p + s * e * b * 0.52, q + s * e * b * 0.52, W.unit(up + s * e * 0.8), b * 1.15, 3.0, "root")
    n = 34
    for i in range(n):          # the bark, flaring to the roots
        a = i * TAU / n
        o = way(a)
        flare = max(0.0, math.cos(2.5 * a + 0.8)) ** 2
        line = [o * 66.0 * sway(a) - UP * 17.0, o * (66.5 * sway(a)) - UP * 27.5, o * (67.5 * sway(a) + 2.0 * flare) - UP * 38.0, o * (70.0 * sway(a) + 7.0 * flare) - UP * 48.5, o * (74.0 * sway(a) + 17.0 * flare) - UP * 59.0]
        line = W.resample(np.array(line), 9.0)
        for j, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, W.unit(np.cross(np.cross(q - p, o), q - p)) * 1.0, 11.4 + 0.9 * j, 5.0 + 1.6 * (i % 2), "bark", root=i == 0 and j == 0)
    for r in (21.0, 31.0, 41.0, 51.0, 60.0):          # the rings
        m = max(8, round(TAU * r / 11.0))
        for i in range(m):
            a0, a1 = i * TAU / m, (i + 1) * TAU / m
            mid = (a0 + a1) / 2
            if r > 25.0 and abs((mid - 0.85 + math.pi) % TAU - math.pi) < 5.5 / r:          # the crack
                continue
            p, q = way(a0) * r * sway(a0) - UP * 19.0, way(a1) * r * sway(a1) - UP * 19.0
            bar(f, p, q, UP, 6.6, 3.0, "ring")
    foot = way(2.2) * 60.0 - UP * 18.0          # the new twig
    line, w = bent([foot, foot + UP * 24.0 - X * 3.0, foot + UP * 52.0 + X * 4.0, foot + UP * 74.0 + X * 14.0], [3.0, 2.8, 2.4, 1.8], 8.5)
    lathe(f, line, w, 5, 1.8, "twig")
    for i, e, long in ((3, -1.0, 34.0), (4, 1.0, 36.0), (6, -1.0, 32.0), (7, 1.0, 28.0), (len(line) - 1, 0.0, 34.0)):
        p = line[min(i, len(line) - 1)]
        d = W.unit(X * e + UP * (0.55 if e else 1.0) + X * (0.3 if not e else 0.0))
        g = W.unit(FACE + UP * 0.25)
        g = W.unit(g - d * float(np.dot(g, d)))
        s = np.cross(d, g)
        for j in range(5):
            half = long * (0.13, 0.24, 0.27, 0.21, 0.09)[j]
            c = p + d * (4.0 + long * (j + 0.5) / 5)
            for b in (-1.0, 1.0):
                f.plate(c + s * b * half * 0.52, W.unit(g + s * b * 0.25), d, (half * 0.94, 1.6, long / 5 * 0.92), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "WheatSheaf": (wheat_sheaf, "a bundle of straws tied round the waist, fanning out below and bursting above into plump bristled ears that nod outward",
        "Ten thousand years of planting it, and it still falls over in the rain. Each element is its own plant."),
    "Ponytail": (ponytail, "a swollen cracked flask of a foot drawn up into one thin trunk, under a fountain of long hanging ribbons",
        "It keeps a year of rain in its foot and its hair out of nobody's way. Each element is its own plant."),
    "Porcini": (porcini, "a fat netted barrel of a stalk under a thick domed bun of a cap, with a deep cushion below it instead of gills",
        "It looks baked. Everything in the wood agrees, and most have had a bite. Each element is its own plant."),
    "Stump": (stump, "a flat cut top with ring inside ring round the crystal, one long crack, thick bark, running roots and one new twig",
        "Count the rings if you like. It has started again and is not looking back. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
