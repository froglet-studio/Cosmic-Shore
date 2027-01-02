#!/usr/bin/env python3
"""Lychees, a peach cut to the stone and okra with a slice off it (FigureFlora).

    python3 Tools/Build/fruitbowl_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from hedgerow_figures import around, leaflet
from holdfast_figures import NEAR, RIGHT, string, turned
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def skin(f, c, r, part, tile=15.0, keep=lambda n: True, bump=None, tall=1.0):
    """A ball of tiles; with `bump`, a little knob on every tile."""
    rows = max(4, round(math.pi * r / tile))
    for i in range(rows):
        a = math.pi * (i + 0.5) / rows
        m = max(3, round(TAU * r * math.sin(a) / tile))
        for k in range(m):
            n = turned(k, m, (i % 2) * math.pi / m) * math.sin(a) + UP * math.cos(a)
            if not keep(n):
                continue
            p = c + n * r + UP * n[1] * r * (tall - 1.0)
            up = flat(UP, n) if abs(n[1]) < 0.98 else RIGHT
            f.plate(p, n, up, (TAU * r * math.sin(a) / m * 0.93, 2.4, math.pi * r / rows * 0.93), part)
            if bump:
                f.plate(p + n * 6.0, n, up, (6.0, 9.4, 6.0), bump)


def lychee():
    """Lychees on their twig: round fruit in knobbly shells, and one with the front of its shell peeled away, the smooth flesh inside and a long glossy stone at the heart of it."""
    f = Figure()
    twig = [UP * 158.0 + RIGHT * 46.0 - NEAR * 12.0, UP * 122.0 + RIGHT * 22.0 - NEAR * 14.0, UP * 84.0 - NEAR * 14.0]
    string(f, twig, [8.4, 7.4, 6.4], 0.95, "twig", root=True)
    hub = twig[2]
    for x, y, r in ((-46.0, 44.0, 34.0), (45.0, 40.0, 35.0), (-94.0, -14.0, 34.0), (94.0, -20.0, 34.0)):
        c = RIGHT * x + UP * y - NEAR * 6.0
        g = W.unit(hub - c)
        string(f, [hub, c + g * (r + 2.0)], [5.0, 5.0], 0.95, "twig")
        skin(f, c, r, "shell", 14.0, bump="knob")
    c = UP * -58.0          # the opened one, larger
    string(f, [hub, UP * 40.0 - NEAR * 20.0, c + UP * 58.0 - NEAR * 14.0], [5.0, 4.6, 5.0], 0.95, "twig")
    skin(f, c, 58.0, "shell", 16.0, keep=lambda n: -0.50 < float(np.dot(n, NEAR)) < 0.12, bump="knob")
    for r, w in ((55.0, 6.0), (43.0, 11.0)):          # the cut: shell edge, a gap, white flesh
        m = 26 if r > 50.0 else 20
        for k in range(m):
            d = around(TAU * k / m)
            f.plate(c + d * r + NEAR * 8.0, NEAR, d, (TAU * r / m * 0.92, 2.4, w), "rim" if r > 50.0 else "flesh")
    for i in range(6):          # the stone
        z = 1.0 - (i + 0.5) / 3.0
        h = math.sqrt(1.0 - z * z)
        for k in range(7):
            d = turned(k, 7, i * 0.45)
            n = W.unit(d * h + UP * z * 0.7)
            f.plate(c + d * h * 19.0 + UP * z * 29.0 + NEAR * 6.0, n, flat(UP, n), (TAU * 19.0 * h / 7 * 0.94, 3.0, 11.0), "stone")
    for x in (-1.0, 1.0):          # flesh holds the stone, top and bottom
        string(f, [c + UP * x * 38.0 + NEAR * 6.0, c + UP * x * 29.0 + NEAR * 6.0], [4.0, 4.0], 0.9, "flesh", step=8.0)
    for v, a in ((-1.0, 0.80), (1.0, 0.95)):
        d = RIGHT * v * math.sin(a) + UP * math.cos(a)
        b = twig[1] if v > 0 else hub
        string(f, [b, b + d * 14.0], [4.0, 3.6], 0.9, "twig", step=8.0)
        leaflet(f, b + d * 13.0, d, NEAR, 84.0, 25.0, 8)
    return f.finish(19.0, heart=ROOM)


def peach():
    """Half a peach, cut side to you: the cleft at the top and the point at the bottom, a band of flesh, and in the middle the pitted stone with rays round it; a stalk and two long narrow leaves."""
    f = Figure()

    def edge(t):          # the outline: a cleft above, a small point below
        x, y = math.sin(t), math.cos(t)
        r = 96.0 * (1.0 - 0.24 * math.exp(-(t / 0.30) ** 2) + 0.09 * math.exp(-((abs(t) - math.pi) / 0.24) ** 2))
        return (RIGHT * x * 1.03 + UP * y) * r

    ts = [TAU * (k + 0.5) / 44 - math.pi for k in range(44)]
    for t in ts:
        p, q = edge(t), edge(t + 0.02)
        g = W.unit(q - p)
        n = W.unit(p)
        f.plate(p + NEAR * 2.0, NEAR, g, (7.0, 3.0, 13.4), "skin")          # skin edge
        for s, w in ((0.84, 11.0), (0.70, 11.0)):          # flesh, two courses
            if (ts.index(t) % 2 == 0) or s > 0.8:
                long = 13.0 * s * (1.0 if s > 0.8 else 2.0)
                f.plate(edge(t + (0.0 if s > 0.8 else 0.07)) * s, NEAR, g, (w, 2.6, long * 0.94), "flesh")
    for i in range(1, 5):          # the round side, open behind so the cut stands on dark sky
        a = math.pi / 2 * i / 10
        r = 96.0 * math.cos(a)
        m = max(8, round(TAU * r / 21.0))
        for k in range(m):
            d = around(TAU * (k + 0.5 * (i % 2)) / m)
            n = W.unit(d * math.cos(a) - NEAR * math.sin(a))
            f.plate(d * r * 0.97 - NEAR * 82.0 * math.sin(a), n, flat(-NEAR if a < 1.2 else UP, n), (TAU * r / m * 0.93, 2.4, 14.0), "skin")
    for k in range(18):          # rays out of the stone
        d = around(TAU * (k + 0.5) / 18)
        x, y = float(np.dot(d, RIGHT)), float(np.dot(d, UP))
        string(f, [RIGHT * x * 38.0 + UP * y * 46.0, edge(math.atan2(x, y)) * 0.62], [2.2, 2.0], 1.0, "ray", step=9.0)
    for k in range(20):          # the stone: a pointed oval, wrinkled, hollow where the crystal is
        t = TAU * k / 20
        for s, z, w in ((1.0, 2.0, 8.4), (0.70, 8.0, 7.4)):
            if s < 1.0 and k % 2:
                continue
            pt = lambda u: RIGHT * math.sin(u) * 29.0 * s + UP * math.cos(u) * (37.0 + 8.0 * abs(math.cos(u)) ** 6) * s
            p, q = pt(t), pt(t + 0.05)
            f.plate(p + NEAR * (z + (2.5 if k % 2 else 0.0)), NEAR, W.unit(q - p), (w, 4.0, 10.4 * s * (1.0 if s == 1.0 else 1.6)), "stone")
    top = edge(0.0)
    string(f, [top - NEAR * 6.0 - UP * 4.0, top + UP * 34.0 - NEAR * 6.0, top + UP * 60.0 + RIGHT * 12.0 - NEAR * 6.0], [6.4, 6.0, 7.4], 0.95, "stalk", root=True)
    for v, a, long in ((1.0, 1.12, 112.0), (-1.0, 0.86, 96.0)):
        d = RIGHT * v * math.sin(a) + UP * math.cos(a)
        b = top + UP * 30.0 - NEAR * 6.0
        string(f, [b, b + d * 12.0], [4.0, 3.6], 0.9, "stalk", step=8.0)
        leaflet(f, b + d * 11.0, d, NEAR, long, 23.0, 10)
    return f.finish(19.0, heart=ROOM)


def okra():
    """Okra: long ribbed pods that taper to a hooked tip under a round cap, and in front of them one slice, a five-pointed wheel with a round seed in every chamber."""
    f = Figure()
    for k in range(5):          # the slice, face on
        a0 = TAU * k / 5 + math.pi / 2
        d, l, r = around(a0), around(a0 - TAU / 10), around(a0 + TAU / 10)
        for v in (l, r):          # outer wall: ridge to valley
            p, q = d * 74.0, v * 58.0
            for i in range(4):
                u = (i + 0.5) / 4
                n = W.unit(np.cross(q - p, NEAR))
                f.plate(p * (1 - u) + q * u, NEAR, W.unit(q - p), (8.6, 11.0, float(np.linalg.norm(q - p)) / 4 * 0.95), "wall")
        string(f, [l * 20.0, l * 38.0, l * 55.0], [5.4, 4.4, 5.4], 1.0, "wall", root=(k == 0), step=9.0)          # the partition
        c = d * 45.0
        for i in range(7):          # the seed
            o = around(TAU * i / 7)
            f.plate(c + o * 9.6 + NEAR * 2.0, NEAR, np.cross(NEAR, o), (5.4, 5.0, 8.0), "seed")
        string(f, [c - d * 13.0, c - d * 22.0], [2.2, 2.2], 1.0, "thread", step=8.0)
        for i in range(3):          # the hub
            o = around(a0 + (i - 1) * TAU / 15)
            f.plate(o * 20.0, NEAR, np.cross(NEAR, o), (5.4, 6.0, 8.0), "wall")
    for x, lean, long, z in ((-88.0, -0.16, 250.0, -26.0), (92.0, 0.14, 232.0, -30.0)):          # pods standing behind, caps down
        foot = RIGHT * x - UP * 118.0 + NEAR * z
        d = W.unit(UP + RIGHT * lean)
        s = np.cross(NEAR, d)
        rows = 15
        for i in range(rows):
            q = (i + 0.5) / rows
            rr = 23.0 * (math.sin(math.pi * min(1.0, 0.30 + 0.78 * q)) ** 0.8 if q < 0.9 else 0.22)
            c = foot + d * long * q + s * (-22.0 * max(0.0, q - 0.62) ** 1.6)
            for k in range(5):          # five ridges, each a pair of faces
                for e in (-1.0, 1.0):
                    t = TAU * (k + e * 0.25) / 5 + 0.3
                    o = NEAR * math.cos(t) + s * math.sin(t)
                    n = W.unit(o + (np.cross(d, o)) * e * 0.38)
                    if rr < 7.0 and e > 0:
                        continue
                    f.plate(c + o * rr * 0.93, n, flat(d, n), (TAU * rr / 10 * 0.95, 2.6, long / rows * 0.95), "pod")
        for i in range(8):          # the cap
            t = TAU * i / 8
            o = NEAR * math.cos(t) + s * math.sin(t)
            n = W.unit(o - d * 0.4)
            f.plate(foot - d * 6.0 + o * 17.0, n, flat(d, n), (13.0, 3.0, 11.0), "cap")
        string(f, [foot, foot - d * 18.0, foot - d * 40.0], [12.0, 10.0, 11.0], 0.95, "stalk")
        w = W.unit(RIGHT * x)
        string(f, [w * 62.0 - NEAR * 2.0, foot + d * 118.0 + NEAR * 18.0], [2.4, 2.4], 1.0, "thread", step=9.0)
    return f.finish(19.0, heart=ROOM)


SPECIES = {
    "Lychee": (lychee, "round fruit in knobbly shells on a twig, one with its shell peeled back from the flesh and the long stone",
        "Rough coat, wet heart. It opens for a thumbnail. Each element is its own plant."),
    "PeachHalf": (peach, "a cut half with its cleft and its point, rays round a wrinkled stone, and two long narrow leaves",
        "One of the two halves always keeps the stone. This is that one. Each element is its own plant."),
    "Okra": (okra, "two long ribbed pods with hooked tips, and one slice, a five-pointed wheel with a seed in every chamber",
        "It looks like a finger until you cut it, and then it looks like a star. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
