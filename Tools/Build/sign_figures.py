#!/usr/bin/env python3
"""Six plants that each carry one sign you can read from far off: a globe, a lantern, a star, a roof, a flame and a chequer (FigureFlora).

    python3 Tools/Build/sign_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Blowball and Fritillary stand in open grass, PaperLantern and SpiderLily at a wood's edge, Gunnera by water, Cypress on a skyline.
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


def ball(n):
    """n directions spread evenly over a sphere."""
    for i in range(n):
        y = 1 - 2 * (i + 0.5) / n
        yield polar(math.sqrt(1 - y * y), i * W.GOLDEN, y)


def blowball():
    """Dandelion clocks: a perfect globe of little parachutes on hair-thin stalks, and one globe half blown away downwind."""
    f = Figure()
    wind = polar(1, 0.9)
    for q, (a, tall, R, count) in enumerate(((0.9, 74.0, 17.0, 54), (2.8, 50.0, 13.5, 40), (4.9, 34.0, 11.0, 30))):
        o = polar(1, a)
        n = round(tall / 6.4)
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP + o * 0.16 * (1 - t) + wind * 0.10 * t, n, tall / n)
        stalk(f, path, o, 1.8, 1.4)
        p, g = tip(path)
        c = p + g * 2.0
        for i, d in enumerate(ball(8)):                    # the button the seeds sit on
            f.plate(c + d * 1.5, d, square(UP, d), (1.9, 0.9, 1.9), "button")
        for i, d in enumerate(ball(count)):
            gone = q == 0 and float(np.dot(d, wind)) > 0.35     # the tall one has lost its lee side
            if float(np.dot(d, g)) < -0.90:
                continue
            if gone:
                continue
            m = c
            x, z = around(d, UP if abs(d[1]) < 0.9 else o)
            f.plate(m + d * (R * 0.52), x, d, (0.55, 0.55, R * 0.72), "seed")
            for k in range(3):                             # the parachute: three crossed hairs, dished
                b = k * TAU / 6
                e = x * math.cos(b) + z * math.sin(b)
                f.plate(m + d * R, d, e, (0.7, 0.7, R * 0.40), "down")
        if q == 0:                                         # its lee side, on the way: each seed within reach of the one before
            for k in range(7):
                m = c + wind * (R * 0.55 + 6.4 * k) + UP * (1.2 * k + 0.16 * k * k) + W.unit(np.cross(UP, wind)) * 4.6 * math.sin(2.1 * k)
                d = W.unit(UP + wind * (0.55 - 0.05 * k))
                x, z = around(d, wind)
                f.plate(m, x, d, (0.55, 0.55, 9.0), "seed")
                for h in range(3):
                    e = x * math.cos(h * TAU / 6) + z * math.sin(h * TAU / 6)
                    f.plate(m + d * 4.8, d, e, (0.7, 0.7, 7.4), "down")
    for k in range(9):                                     # toothed leaves flat on the ground
        b = k * TAU / 9 + 0.3
        d, side = polar(1, b), polar(1, b + math.pi / 2)
        leaf = walk(d * 9.0 - UP * 8.0, lambda t: d + UP * (0.55 - 0.85 * t), 5, 5.0 - 0.5 * (k % 2))
        for j, (c, g, L, t) in enumerate(leaf):
            f.plate(c, square(UP, g), g, (3.0 + 1.6 * t, 0.7, L * 0.93), "leaf", j == 0 and k % 3 == 0)
            for m in (-1, 1):                              # the lion's teeth point back
                e = W.unit(side * m - g * 0.45)
                f.plate(c + e * (2.2 + 0.8 * t + 1.6), square(UP, e), e, (2.4, 0.6, 4.2 + 1.4 * t), "leaf")
    return f.finish(12.0, heart=ROOM)


def paper_lantern():
    """Chinese lanterns: bent canes hung with ribbed paper bags that end in a point, the lowest one worn to a net with its berry showing."""
    f = Figure()
    for q, (a, tall) in enumerate(((0.3, 104.0), (2.3, 84.0), (4.3, 94.0))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = round(tall / 5.6)
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP * (1.0 - 1.05 * t ** 3) + o * (0.16 + 0.95 * t ** 2.2), n, tall / n)
        stalk(f, path, o, 1.7, 1.0)
        spots = [round(n * s) for s in (0.46, 0.63, 0.80, 0.97)]
        for k, j in enumerate(spots):
            c, g, L, t = path[min(n - 1, j)]
            m = 1 if (k + q) % 2 else -1
            arm = W.unit(side * m * 0.9 + o * 0.35 + UP * 0.1)
            if k == 3:
                arm = W.unit(o + UP * 0.1)
            f.plate(c + arm * 2.6, square(UP, arm), arm, (0.8, 0.8, 5.2), "stalk")
            hang = c + arm * 5.4
            f.plate(hang - UP * 1.6, o, UP, (0.7, 0.7, 3.4), "stalk")
            s = 1.05 - 0.16 * k
            net = k == 0
            top = hang - UP * 3.0
            prof = ((0.0, 1.6), (2.4, 6.4), (7.4, 7.8), (13.0, 5.0), (20.0, 0.6))
            for i in range(6):                             # six panels, folded to a ridge between the ribs
                b = i * TAU / 6 + 0.3 * k
                d, d1 = polar(1, b), polar(1, b + TAU / 12)
                for (y0, r0), (y1, r1) in zip(prof, prof[1:]):
                    A, B = top - UP * y0 * s + d * r0 * s, top - UP * y1 * s + d * r1 * s
                    e, R = W.unit(B - A), float(np.linalg.norm(B - A))
                    f.plate((A + B) / 2, square(d, e), e, (1.0, 1.0, R * 0.96), "rib")
                    if net:
                        continue
                    r = (r0 + r1) / 2 * math.cos(TAU / 12) * s
                    A, B = top - UP * y0 * s + d1 * r0 * 0.86 * s, top - UP * y1 * s + d1 * r1 * 0.86 * s
                    e, R = W.unit(B - A), float(np.linalg.norm(B - A))
                    f.plate((A + B) / 2, square(d1, e), e, (max(0.9, r * 0.92), 0.6, R * 0.94), "paper")
            if net:
                for d in ball(8):
                    f.plate(top - UP * 8.6 * s + d * 2.5, d, square(UP, d), (3.0, 1.0, 3.0), "berry")
            for v in (-1, 1):                              # a pair of leaves over each bag
                e = W.unit(-arm * 0.45 + W.unit(np.cross(UP, arm)) * v + UP * 0.35)
                strap(f, walk(c, lambda u: e - UP * 0.7 * u, 3, 4.6), W.unit(np.cross(UP, e)), lambda u: 7.6 * math.sin(math.pi * (0.18 + 0.70 * u)), lanes=1, thick=0.6)
    return f.finish(12.0, heart=ROOM)


def spider_lily():
    """Red spider lilies: bare stalks, each with a ring of flowers whose ribbons roll right back, and long hairs that stand out and up past them all."""
    f = Figure()
    for q, (a, tall, s) in enumerate(((0.6, 66.0, 1.0), (2.7, 50.0, 0.86), (4.7, 58.0, 0.92))):
        o = polar(1, a)
        n = round(tall / 6.6)
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP + o * 0.14 * (0.4 + t), n, tall / n)
        stalk(f, path, o, 2.0, 1.6)
        p, g = tip(path)
        x, z = around(g, o)
        f.plate(p + g * 0.8, x, g, (3.4, 3.4, 2.4), "knot")
        for i in range(4):                                 # four flowers face out all round
            b = i * TAU / 4
            d = W.unit((x * math.cos(b) + z * math.sin(b)) + g * 0.30)
            y = W.unit(np.cross(g, d))
            u = W.unit(np.cross(d, y))
            c = p + g * 1.6 + d * 5.4 * s
            f.plate(p + g * 1.4 + d * 2.6 * s, u, d, (1.4, 1.4, 5.0 * s), "stem")
            for k in range(5):                             # ribbons that go out and roll back on themselves
                h = k * TAU / 5 + 0.26
                e = y * math.cos(h) + u * math.sin(h)
                ribbon = walk(c, lambda t: d * math.cos(0.45 + 3.5 * t * t) + e * (0.45 + math.sin(0.45 + 3.5 * t * t)), 7, 4.4 * s)
                strap(f, ribbon, W.unit(np.cross(d, e)), lambda t: s * 2.6 * (1 - 0.45 * t), thick=0.7, part="petal", fill=0.95)
            for k in range(5):                             # the hairs, each with a grain at the end
                h = (k + 0.5) * TAU / 5 + 0.26
                e = y * math.cos(h) + u * math.sin(h)
                hair = walk(c, lambda t: d * (1.0 - 0.35 * t) + e * 0.42 + g * 1.25 * t, 4, 7.4 * s)
                for w, v, L, t in hair:
                    f.plate(w, square(g, v), v, (0.55, 0.55, L * 0.97), "hair")
                w, v = tip(hair)
                f.plate(w, square(v, y), W.unit(np.cross(v, y)), (1.0, 1.0, 2.4 * s), "grain")
    return f.finish(12.0, heart=ROOM)


def gunnera():
    """A gunnera: a few enormous round leaves on thorny posts, ribbed below and notched all round, a roof with room to stand under."""
    f = Figure()
    for q, (a, tall, R, lean) in enumerate(((0.3, 52.0, 33.0, 0.55), (1.8, 36.0, 26.0, 0.95), (3.1, 60.0, 30.0, 0.40), (4.5, 30.0, 24.0, 1.10), (5.5, 44.0, 25.0, 0.80))):
        o = polar(1, a)
        n = round(tall / 5.6)
        path = walk(o * 9.2 - UP * 8.0, lambda t: UP + o * lean * (0.5 + 0.7 * t), n, tall / n)
        stalk(f, path, o, 3.0, 2.2, "post")
        for j, (c, g, L, t) in enumerate(path[1:]):        # thorns
            b = j * 2.4
            x, z = around(g, o)
            d = W.unit(x * math.cos(b) + z * math.sin(b) + g * 0.3)
            f.plate(c + d * 2.4, square(g, d), d, (0.9, 0.7, 2.8), "thorn")
        p, g = tip(path)
        n0 = W.unit(UP + o * 0.45)                         # the leaf's own up
        x, z = around(n0, o)
        rays = 9
        for i in range(rays):                              # it is open behind, where the post comes in
            b = (i - (rays - 1) / 2) * TAU * 0.90 / rays
            d = x * math.cos(b) + z * math.sin(b)
            long = R * (1.0 - 0.10 * abs(i - 4) / 4)
            rib = walk(p, lambda t: d + n0 * (0.42 - 0.75 * t), 5, long / 5)
            y = W.unit(np.cross(n0, d))
            for j, (c, h, L, t) in enumerate(rib):
                v = square(n0, h)
                f.plate(c - v * 0.9, v, h, (1.7 * (1 - 0.6 * t), 1.5, L * 0.96), "rib")
                w = TAU * 0.90 / rays * R * (t + 0.02)
                for m in (-1, 1):                          # skin either side of the rib, sagging to the seam
                    e = W.unit(y * m - v * 0.20)
                    f.plate(c + e * w * 0.25 + v * 0.3, W.unit(np.cross(h, e)) * m * -1, h, (max(1.0, w * 0.47), 0.7, L * 0.95), "leaf")
            c, h = tip(rib)
            for m in (-1, 0, 1):                           # the notched edge
                e = W.unit(h + y * m * 0.55)
                f.plate(c + y * m * R * 0.21 + e * 1.8, square(n0, e), e, (R * 0.13, 0.7, 4.6), "leaf")
    for k in range(3):                                     # the flower: a fat cone of knobs, low down
        d = polar(1, 1.0 + k * TAU / 3)
        base = d * 9.4 - UP * 6.0
        for j in range(5):
            r = 2.9 * math.sin(math.pi * (0.24 + 0.14 * j))
            for i in range(4):
                e = polar(1, i * TAU / 4 + 0.8 * j)
                f.plate(base + UP * 3.6 * j + d * 0.8 * j + e * r, square(e, UP), UP, (r * 0.95, 1.2, 3.2), "cone", j == 0 and i == 0)
    return f.finish(12.0, heart=ROOM)


def cypress():
    """Cypresses: tall dark flames, every spray laid upward along the one before, with a twist that runs from foot to tip."""
    f = Figure()
    for q, (a, tall, R) in enumerate(((0.8, 118.0, 13.0), (2.9, 82.0, 10.5), (5.0, 96.0, 11.5))):
        o = polar(1, a)
        foot = o * (15.0 + 2.0 * q) - UP * 8.0
        n = 8
        trunk = walk(foot, lambda t: UP + o * 0.05, n, tall * 0.80 / n)
        stalk(f, trunk, o, 3.4, 1.4, "trunk")
        rows = round(tall / 6.2)
        for j in range(rows):
            t = (j + 0.5) / rows
            y = 9.0 + (tall - 10.0) * t
            r = R * min(1.0, (t + 0.05) * 4.2) ** 0.6 * (1 - t ** 2.6) ** 0.9 * (1 + 0.10 * math.sin(9 * t + q))
            count = max(4, round(r * 0.72))
            for i in range(count):
                b = (i + 0.5 * (j % 2)) * TAU / count + 0.13 * j
                d, side = polar(1, b), polar(1, b + math.pi / 2)
                e = W.unit(UP + d * (0.16 - 0.42 * t * t) + side * 0.24)
                c = foot + o * 0.05 * y + UP * y + d * r
                L = 11.0 - 2.5 * t
                f.plate(c, square(d, e), e, (TAU * r / count * 0.86, 1.1, L), "spray")
                f.plate(c + e * L * 0.62 + d * 0.5, square(d, e), e, (TAU * r / count * 0.42, 0.9, L * 0.36), "tip")
        top = foot + o * 0.05 * tall + UP * (tall + 3.0)
        f.plate(top, o, UP, (1.6, 1.6, 9.0), "tip")
    return f.finish(12.0, heart=ROOM)


def fritillary():
    """Snake's head fritillaries: square-shouldered bells that hang from a crook, chequered dark and pale like a board."""
    f = Figure()
    for q, (a, tall, s) in enumerate(((0.2, 82.0, 1.0), (1.6, 58.0, 0.84), (2.9, 72.0, 0.94), (4.2, 50.0, 0.78), (5.3, 64.0, 0.88))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        n = round(tall / 5.6)
        path = walk(o * 9.0 - UP * 8.0, lambda t: UP * (1.0 if t < 0.80 else 1.0 - 10.0 * (t - 0.80)) + o * (0.10 if t < 0.72 else 0.10 + 2.6 * (t - 0.72)), n, tall / n)
        stalk(f, path, side, 1.5, 1.1)
        p, _ = tip(path)
        p = p - UP * 1.0
        prof = ((0.0, 1.0), (0.8, 5.6), (5.0, 6.6), (9.4, 7.2), (13.8, 8.0), (18.0, 9.6))
        for i in range(12):                                # twelve staves in six petals; every other square stands proud
            b = (i + 0.5) * TAU / 12
            d, y = polar(1, b), polar(1, b + math.pi / 2)
            for j, ((h0, r0), (h1, r1)) in enumerate(zip(prof, prof[1:])):
                A, B = p - UP * h0 * s + d * r0 * s, p - UP * h1 * s + d * r1 * s
                e, R = W.unit(B - A), float(np.linalg.norm(B - A))
                w = (r0 + r1) / 2 * s * TAU / 12
                dark = (i + j) % 2
                f.plate((A + B) / 2 + square(d, e) * (0.9 if dark else 0.0), square(d, e), e, (w * (0.94 if dark else 0.62), 1.8 if dark else 0.6, R * (0.92 if dark else 0.62)), "dark" if dark else "pale")
        for i in range(6):                                 # each petal's point
            d = polar(1, i * TAU / 6)
            e = W.unit(-UP + d * 0.55)
            f.plate(p - UP * 19.6 * s + d * 10.4 * s, square(d, e), e, (4.4 * s, 0.9, 3.8 * s), "dark")
        for i in range(3):                                 # the tongue inside
            d = polar(1, i * TAU / 3)
            f.plate(p - UP * 15.0 * s + d * 0.8, d, UP, (1.2, 0.9, 16.0 * s), "tongue")
        for k in range(4):                                 # thin grey leaves, turn about
            c, g, L, t = path[1 + round(k * (n * 0.62) / 4)]
            b = a + 1.0 + 2.4 * k
            d = polar(1, b)
            strap(f, walk(c, lambda u: d * (0.65 + 0.5 * u) + UP * (1.1 - 1.3 * u), 5, 4.8 * (1 - 0.35 * t)), polar(1, b + math.pi / 2), lambda u: 2.6 * (1 - 0.7 * u), thick=0.6, fill=0.94)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Blowball": (blowball, "globes of parachutes, one half blown away",
        "A perfect globe of parachutes, each on a stalk like a hair. One of them has already begun to leave. Go gently, or do not. Each element is its own plant."),
    "PaperLantern": (paper_lantern, "bent canes hung with ribbed paper lanterns",
        "Bent canes hung with ribbed paper lanterns. The lowest has worn to a net, and you can see what it was keeping. Each element is its own plant."),
    "SpiderLily": (spider_lily, "rolled ribbons and long standing hairs on bare stalks",
        "Ribbons that roll right back on themselves, and long hairs that stand out past them. No leaves: those come when the flower has gone. Each element is its own plant."),
    "Gunnera": (gunnera, "a few enormous ribbed leaves on thorny posts",
        "A few enormous leaves on thorny posts, ribbed underneath and notched all round. There is room for you under there. Each element is its own plant."),
    "Cypress": (cypress, "tall narrow flames with a slow twist",
        "Tall narrow flames that do not flicker, with one slow twist from foot to tip. You can find your way home by them. Each element is its own plant."),
    "Fritillary": (fritillary, "hanging bells chequered like a board",
        "Square-shouldered bells that hang their heads, chequered dark and pale like a board. It is your move. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
