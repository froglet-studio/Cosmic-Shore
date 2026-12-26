#!/usr/bin/env python3
"""Plants built out of one repeated part (FigureFlora).

    python3 Tools/Build/crop_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Pineapple, Maize and TorchLily stand on open ground, Boojum on dry ground, Snowdrop on cold ground.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from bold_figures import square
from flora_figure import TAU, Figure, polar
from wild_figures import ROOM, UP, strap, walk
import world as W


def tip(path):
    """Where a walk ends, and its heading there."""
    c, g, L, _ = path[-1]
    return c + g * L / 2, g


def pineapple():
    """A pineapple: a wide star of toothed swords, a barrel of spiked scales standing in it, and a tuft of leaves on the barrel."""
    f = Figure()
    for k in range(18):                                    # the swords, three rounds of six
        ring, i = divmod(k, 6)
        a = i * TAU / 6 + ring * 0.36
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        long, rise = (40.0, 36.0, 28.0)[ring], (0.35, 0.95, 1.9)[ring]
        blade = walk(o * 9.8 + UP * (-7.0 + 3.6 * ring), lambda t, o=o, rise=rise: o + UP * (rise - 1.15 * t * t), 6, long / 6)
        strap(f, blade, side, lambda t: 5.4 * (1 - 0.86 * t), thick=0.9, part="leaf", root=ring == 0, fill=0.94)
        for j, (c, g, L, t) in enumerate(blade[1:5]):
            for m in (-1, 1):
                e = W.unit(side * m + g * 0.8)
                f.plate(c + side * m * (2.7 * (1 - 0.86 * t)) + e * 1.0, UP, e, (0.8, 0.4, 2.2), "tooth")
    rows, n, base, tall = 8, 9, 13.0, 34.0
    for j in range(rows):                                  # the barrel
        t = (j + 0.5) / rows
        r = 11.0 * math.sin(math.pi * (0.20 + 0.62 * t)) ** 0.7
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * TAU / n
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            slope = W.unit(UP - o * (t - 0.45) * 0.7)
            at = o * r + UP * (base + tall * t)
            nrm = square(o, slope)
            f.plate(at, nrm, slope, (TAU * r / n * 0.62, 2.0, 4.6), "scale")
            g = W.unit(nrm + slope * 0.9)
            f.plate(at + nrm * 1.0 + g * 1.5, square(slope, g), g, (1.0, 0.7, 2.8), "spine")
    f.plate(UP * (base + tall + 0.6), UP, polar(1, 0), (6.0, 1.6, 6.0), "scale")
    top = base + tall + 1.4
    for k in range(13):                                    # the tuft
        ring = 0 if k < 6 else (1 if k < 11 else 2)
        i, m = (k, 6) if ring == 0 else ((k - 6, 5) if ring == 1 else (k - 11, 2))
        a = i * TAU / m + 0.5 * ring
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        up = (0.9, 2.0, 6.0)[ring]
        strap(f, walk(o * (4.6, 2.9, 1.2)[ring] + UP * (top + 1.6 * ring), lambda t, o=o, up=up: o + UP * (up - 1.2 * t), 4, (4.4, 4.8, 4.6)[ring]), side, lambda t: 3.4 * (1 - 0.82 * t), thick=0.8, part="tuft", fill=0.94)
    return f.finish(12.0, heart=ROOM)


def maize():
    """Maize: jointed canes with long leaves arching off left and right by turns, a tassel on top and a fat ear in the crook of a leaf."""
    f = Figure()
    for q in range(4):
        a = q * TAU / 4 + 0.35
        o = polar(1, a)
        fan = polar(1, a + math.pi / 2 + 0.5 * math.sin(2.1 * q))      # each cane's leaves lie in one plane
        face = np.cross(fan, UP)
        n = 9 - (q % 2)
        cane = walk(o * (11.0 + 2.2 * (q % 2)) - UP * 8.0, lambda t, o=o: UP + o * (0.05 + 0.05 * t), n, 7.6)
        for j, (c, g, L, t) in enumerate(cane):
            f.plate(c, square(fan, g), g, (2.8 - 1.2 * t, 2.8 - 1.2 * t, L * 0.90), "cane", j == 0)
            f.plate(c + g * L * 0.48, g, fan, (3.8 - 1.4 * t, 0.7, 3.8 - 1.4 * t), "joint")
        for j in range(1, n - 1):
            c, g, L, t = cane[j]
            s = 1 if j % 2 else -1
            size = math.sin(math.pi * (0.24 + 0.60 * j / n))
            blade = walk(c + g * L * 0.5 + fan * s * 1.8, lambda u, s=s: fan * s * (0.55 + 0.9 * u) + UP * (1.25 - 3.0 * u) + o * 0.10, 7, 5.4 * size)
            strap(f, blade, W.unit(face * s), lambda u, size=size: 5.0 * size * math.sin(math.pi * (0.26 + 0.70 * u)) ** 0.8, lanes=2, thick=0.6, keel=0.35, part="leaf", fill=0.94)
        c, g, L, t = cane[n // 2 - 1]                      # the ear
        s = -1 if (n // 2 - 1) % 2 else 1
        ax = W.unit(UP + fan * s * 0.42)
        x, z = square(face, ax), W.unit(np.cross(ax, face))
        foot = c + g * L * 0.5 + fan * s * 3.6
        for j in range(5):
            r = (2.3, 2.9, 2.9, 2.5, 1.7)[j]
            for i in range(6):
                b = (i + 0.5 * (j % 2)) * TAU / 6
                v = x * math.cos(b) + z * math.sin(b)
                f.plate(foot + ax * (2.0 + 2.9 * j) + v * r, v, ax, (TAU * r / 6 * 0.86, 1.0, 2.6), "ear")
        for i in range(3):                                 # its husk, folded back
            b = i * TAU / 3 + 0.4
            v = x * math.cos(b) + z * math.sin(b)
            strap(f, walk(foot + v * 2.4 - ax * 0.4, lambda u, v=v: ax * (1.1 - 0.7 * u) + v * (0.8 + 0.8 * u), 3, 3.6), W.unit(np.cross(ax, v)), lambda u: 3.6 * (1 - 0.75 * u), thick=0.6, part="husk", fill=0.94)
        top, g = tip(cane)
        f.plate(top + g * 5.0, fan, g, (0.9, 0.9, 9.0), "tassel")
        for i in range(8):
            b = i * TAU / 8
            v = fan * math.cos(b) + face * math.sin(b)
            for j, (c, go, L, u) in enumerate(walk(top + g * (0.8 + 0.7 * (i % 3)) + v * 0.9, lambda u, v=v: v * (0.6 + 0.6 * u) + UP * (1.5 - 1.7 * u), 3, 4.0)):
                f.plate(c, square(v, go), go, (1.3 - 0.5 * u, 0.8, L * 0.9), "tassel")
    return f.finish(12.0, heart=ROOM)


def boojum():
    """A boojum: a pale taper as tall as a mast, bristling with short twigs all the way up, that droops at the thin end as if it had forgotten something."""
    f = Figure()
    for q, (a, tall, droop) in enumerate(((0.5, 108.0, 2.6), (2.7, 76.0, 0.5), (4.5, 50.0, 0.25))):
        o = polar(1, a)
        n = int(tall / 5.2)
        fat = 5.2 * (tall / 108.0) ** 0.45
        pole = walk(o * 13.0 - UP * 8.0, lambda t, o=o, droop=droop: UP * math.cos(droop * max(0.0, t - 0.52) / 0.48) + o * (0.05 + math.sin(droop * max(0.0, t - 0.52) / 0.48)), n, 5.2)
        for j, (c, g, L, t) in enumerate(pole):
            r = fat * (1 - 0.86 * t ** 0.8)
            x = square(polar(1, a + 0.9), g)
            z = W.unit(np.cross(g, x))
            m = 5 if r > 2.6 else (3 if r > 1.5 else 1)
            if m == 1:
                f.plate(c, x, g, (max(1.2, r * 1.5), max(1.2, r * 1.5), L * 0.92), "pole", j == 0)
            for i in range(m if m > 1 else 0):
                b = (i + 0.5 * (j % 2)) * TAU / m
                v = x * math.cos(b) + z * math.sin(b)
                f.plate(c + v * r * 0.80, v, g, (2 * r * 0.80 * math.tan(math.pi / m) * 0.86, 1.1, L * 0.92), "pole", j == 0)
            if j == 0:
                continue
            twigs = 4 if t < 0.8 else 2
            for i in range(twigs):
                b = i * TAU / twigs + j * 1.1
                v = x * math.cos(b) + z * math.sin(b)
                e = W.unit(v + g * 0.30)
                long = (8.6 - 4.6 * t) * (0.85 + 0.25 * math.sin(3.1 * j + 2 * i))
                f.plate(c + v * (r + 0.4) + e * long / 2, square(g, e), e, (0.8, 0.8, long), "twig")
                if (i + j) % 2 == 0:
                    f.plate(c + v * (r + 0.4) + e * (long + 1.0), square(g, e), e, (2.2, 0.5, 2.2), "leaf")
        end, g = tip(pole)
        for i in range(5):                                 # a tassel of flowers at the very end
            v = square(polar(1, i * TAU / 5), g)
            e = W.unit(v + g * 0.8)
            f.plate(end + e * 3.2, square(g, e), e, (1.6, 1.0, 5.0), "flower")
    return f.finish(12.0, heart=ROOM)


def snowdrop():
    """Snowdrops: single white bells on bent threads, three long petals held open over a small green-tipped cup, and a few strap leaves."""
    f = Figure()
    for k in range(6):
        a = k * TAU / 6 + 0.12 * math.sin(3 * k)
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        tall = 58.0 + 15.0 * math.sin(2.4 * k + 0.6)
        out = 0.24 + 0.12 * math.sin(1.7 * k)
        n = 9
        stem = walk(o * (10.4 + 1.6 * (k % 2)) - UP * 8.0, lambda t, o=o, out=out: UP * math.cos(2.7 * max(0.0, t - 0.70) / 0.30) + o * (out + 1.0 * math.sin(2.7 * max(0.0, t - 0.70) / 0.30)), n, tall / 7.4)
        for j, (c, g, L, t) in enumerate(stem):
            f.plate(c, square(side, g), g, (1.5, 1.2, L * 0.92), "stem", j == 0)
        c, g, L, t = stem[-4]
        strap(f, walk(c + g * L * 0.5 + UP * 0.8, lambda t, o=o: UP * (1.2 - t) + o * 0.9, 3, 3.0), side, lambda t: 2.0 - 1.2 * t, thick=0.6, part="spathe", fill=0.92)
        top, g = tip(stem)
        dn = -UP
        f.plate(top + dn * 1.6, o, dn, (3.0, 3.0, 2.6), "knop")
        for i in range(3):
            v = polar(1, a + i * TAU / 3)
            w = np.cross(dn, v)
            petal = walk(top + dn * 3.4 + v * 1.6, lambda t, v=v: dn + v * (0.95 - 1.25 * t), 5, 4.0)
            strap(f, petal, w, lambda t: 9.6 * math.sin(math.pi * (0.16 + 0.72 * t)) ** 0.9, lanes=2, thick=0.8, keel=-0.42, part="petal", fill=0.95)
            u = polar(1, a + (i + 0.5) * TAU / 3)
            f.plate(top + dn * 7.2 + u * 2.1, u, dn, (3.4, 0.8, 6.6), "cup")
            f.plate(top + dn * 11.6 + u * 2.3, u, dn, (3.4, 1.2, 1.2), "green")
    for k in range(6):
        a = (k + 0.5) * TAU / 6
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 9.6 - UP * 8.0, lambda t, o=o: UP * (1.5 - 0.9 * t) + o * (0.30 + 1.0 * t), 5, 5.2 + 0.9 * math.sin(2.2 * k)), side, lambda t: 4.4 * (1 - 0.55 * t), thick=0.9, part="leaf", root=True, fill=0.94)
    return f.finish(12.0, heart=ROOM)


def torch_lily():
    """Torch lilies: straight poles out of a fountain of grass, each with a flame of hanging tubes, open below and still shut at the top."""
    f = Figure()
    for k in range(5):
        a = k * TAU / 5 + 0.2
        o = polar(1, a)
        tall = 50.0 + 12.0 * math.sin(2.3 * k + 1.0)
        stem = walk(o * 11.0 - UP * 8.0, lambda t, o=o: UP + o * (0.20 - 0.10 * t), 8, tall / 8)
        for j, (c, g, L, t) in enumerate(stem):
            f.plate(c, square(o, g), g, (2.2, 2.2, L * 0.92), "stem", j == 0)
        top, ax = tip(stem)
        x = square(o, ax)
        z = W.unit(np.cross(ax, x))
        rows = 9
        for j in range(rows):
            t = j / (rows - 1)
            r = 1.7
            m = 7 if t < 0.8 else 5
            f.plate(top + ax * (0.6 + 2.6 * j), x, ax, (2.4 - 0.9 * t, 2.4 - 0.9 * t, 2.4), "core")
            for i in range(m):
                b = (i + 0.5 * (j % 2)) * TAU / m
                v = x * math.cos(b) + z * math.sin(b)
                e = W.unit(v * (1.0 - 0.45 * t) + ax * (-1.25 + 2.5 * t ** 1.4))      # hanging below, level in the middle, up at the tip
                long = 7.4 - 4.0 * t
                f.plate(top + ax * (0.6 + 2.6 * j) + v * r + e * long / 2, square(ax if abs(float(np.dot(ax, e))) < 0.95 else v, e), e, (1.5 - 0.4 * t, 1.5 - 0.4 * t, long), "tube")
    for k in range(20):
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * (9.8 + 3.0 * ((k * 7) % 5) / 5) - UP * 8.0, lambda t, o=o, k=k: UP * (1.6 - 3.0 * t * t) + o * (0.45 + 0.8 * t), 6, 6.0 + 1.0 * math.sin(1.9 * k)), side, lambda t: 2.6 * (1 - 0.78 * t), thick=0.8, part="grass", root=True, fill=0.94)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Pineapple": (pineapple, "a barrel of spiked scales in a star of swords, with a tuft on top",
        "A barrel of spiked scales in a star of toothed swords, with a tuft on top like a second thought. Everything about it says no. Each element is its own plant."),
    "Maize": (maize, "jointed canes with arching leaves, tassels and ears",
        "Tall jointed canes, leaves arching off left and right by turns, and an ear in the crook of one. Plant a few hundred and you will not find your way out. Each element is its own plant."),
    "Boojum": (boojum, "bristled tapering masts that droop at the tip",
        "A pale mast bristling with twigs, so tall that it forgets what it was doing and droops at the end. Each element is its own plant."),
    "Snowdrop": (snowdrop, "single white bells on bent threads",
        "One white bell to a thread, three long petals over a small green-tipped cup. It did not wait for the snow to finish. Each element is its own plant."),
    "TorchLily": (torch_lily, "poles with flames of hanging tubes",
        "Straight poles out of a fountain of grass, each with a flame of hanging tubes, open below and still shut at the top. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
