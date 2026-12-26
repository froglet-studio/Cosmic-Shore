#!/usr/bin/env python3
"""A scale tree, a horned drifter and a flame lily (FigureFlora).

    python3 Tools/Build/flame_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Lepidodendron and Gloriosa stand on the ground; Ceratium drifts. Written into the game by author_figure_flora_assets.py.
The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from curious_figures import square_to
from flora_figure import TAU, Figure, polar
from garden_figures import frame
from openwork_figures import bar
from showy_figures import ring
from wild_figures import ROOM, UP
import world as W

GOLD = 2.39996


def lepidodendron():
    """A Lepidodendron, the scale tree of the coal swamps: a bare pole tiled in diamonds, forking in twos at the very top."""
    f = Figure()

    def limb(a, b, r0, r1, around, rows, part, root=False):
        """A tapering pole whose bark is a net of diamonds, each row turned half a step on the last."""
        d = W.unit(b - a)
        x, z = frame(d)
        for j in range(rows):
            t = (j + 0.5) / rows
            r = r0 + (r1 - r0) * t
            wide = TAU * r / around
            for i in range(around):
                u = (i + 0.5 * (j % 2)) * TAU / around
                o, side = ring(d, x, z, u), ring(d, x, z, u + TAU / 4)
                s = wide * 0.60
                f.plate(a + (b - a) * t + o * r, o, W.unit(d + side), (s, 1.5, s), part, root and i == 0 and j == rows // 2)
                if part == "bark":                               # where a leaf has fallen off
                    f.plate(a + (b - a) * t + o * (r + 1.4), o, d, (1.7, 1.3, 2.6), "scar")
    limb(UP * -78.0, UP * 96.0, 18.0, 14.2, 10, 28, "bark", True)

    def crown(base, d, plane, L, r, depth):
        tip = base + d * L
        limb(base, tip, r, r * 0.74, 5 if depth > 1 else 4, max(2, round(L / (r * 1.25))), "bough")
        if depth == 0:
            x, z = frame(d)
            for i in range(9):                                   # a tuft of long grass leaves
                o = W.unit(ring(d, x, z, i * GOLD) * (0.45 + 0.09 * i) + d * 0.9)
                bar(f, tip + o * 1.0, tip + o * 12.0, d, 1.7, 0.9, "blade")
                bar(f, tip + o * 12.0, tip + W.unit(o + UP * -0.35) * 22.0, d, 1.2, 0.8, "blade")
            return
        side = square_to(plane, d)
        for s in (-1, 1):
            nd = W.unit(d + side * (0.62 * s))
            crown(tip + side * (r * 0.42 * s), nd, W.np.cross(d, side) + side * 0.2, L * 0.80, r * 0.66, depth - 1)
    for i in range(3):
        o = polar(1.0, i * TAU / 3 + 0.4)
        crown(UP * 97.0 + o * 7.0, W.unit(UP + o * 0.75), W.np.cross(UP, o) + UP * 0.1, 27.0, 7.4, 2)
    for i in range(4):                                           # the roots fork too, and wear pits instead of scales
        o = polar(1.0, i * TAU / 4 + 0.2)
        d = W.unit(o + UP * -0.42)
        limb(UP * -78.0 + o * 13.0, UP * -78.0 + o * 13.0 + d * 26.0, 7.0, 5.4, 5, 4, "root")
        mid = UP * -78.0 + o * 13.0 + d * 26.0
        for s in (-1, 1):
            e = W.unit(d + polar(1.0, i * TAU / 4 + 0.2 + TAU / 4) * (0.55 * s))
            limb(mid + e * 1.0, mid + e * 22.0, 4.6, 2.6, 4, 4, "root")
    return f.finish(12.0, heart=ROOM)


def ceratium():
    """A Ceratium: an armoured drop with a belt round its waist, one long horn up and two that bend round to follow it."""
    f = Figure()
    H = 24.0

    def skin(y):                                                 # the radius of the body at height y: a belt cut in at the middle
        t = abs(y) / H
        return (27.0 - 13.0 * t ** 2.2) * (0.86 if abs(y) < 3.0 else 1.0)
    rows = (-22.0, -15.0, -9.0, -4.0, 4.0, 9.0, 15.0, 22.0)
    for j, (y0, y1) in enumerate(zip(rows, rows[1:])):
        belt = j == 3
        n = 18 if belt else 12
        for i in range(n):
            u = (i + 0.5 * (j % 2)) * TAU / n
            if y1 <= -4.0 and abs((u - 0.3 + math.pi) % TAU - math.pi) < 0.34:
                continue                                         # the slot down the front of the lower half
            o = polar(1.0, u)
            y0b, y1b = (-2.2, 2.2) if belt else (y0, y1)
            p, q = o * skin((y0b + y1b) / 2 * (0.0 if belt else 1.0) + (0.0 if belt else (y0 - y1) / 2)) + UP * y0b, o * skin(0.0 if belt else y1) + UP * y1b
            bar(f, p, q, o + UP * (0.5 * (y0 + y1) / 2 / H), TAU * 25.0 / n * (0.60 if belt else 0.80), 1.6, "belt" if belt else "armour", belt and i == 0)
    for y in (-3.4, 3.4):                                        # the two lips of the belt
        n = 20
        for i in range(n):
            e, e2 = polar(1.0, (i - 0.5) * TAU / n), polar(1.0, (i + 0.5) * TAU / n)
            bar(f, e * 28.6 + UP * y, e2 * 28.6 + UP * y, UP, 4.4, 1.5, "lip")

    def horn(line, r0, r1, parts, k, teeth):
        for j in range(parts):
            t0, t1 = j / parts, (j + 1) / parts
            a, b = line(t0), line(t1)
            d = W.unit(b - a)
            x, z = frame(d)
            ra, rb = r0 + (r1 - r0) * t0 ** 0.7, r0 + (r1 - r0) * t1 ** 0.7
            for i in range(k):
                o = ring(d, x, z, i * TAU / k)
                bar(f, a + o * ra, b + o * rb, o, 1.0 + (ra + rb) / 2 * 0.92, 1.3, "horn")
            if teeth and j > 0:
                for i in range(2):
                    o = ring(d, x, z, (i + 0.5) * TAU / 2)
                    f.plate(a + o * (ra + 2.4), d, W.unit(o - d * 0.3), (1.6, 1.1, 5.0), "tooth")
    horn(lambda t: UP * (22.0 + 118.0 * t) + polar(7.0 * t * t, 1.0), 12.0, 1.7, 12, 6, False)
    for s, L in ((0.0, 1.0), (math.pi * 0.88, 0.8)):             # the hind horns leave downward, then turn and follow the first
        def line(t, s=s, L=L):
            b = 2.5 * t
            return polar(11.0 + L * (30.0 * (1 - math.cos(b)) + 6.0 * t), 1.0 + s) + UP * (-20.0 - L * (34.0 * math.sin(b)) + L * 46.0 * max(0.0, t - 0.55))
        horn(line, 8.6, 1.6, 11, 5, True)
    return f.finish(12.0, heart=ROOM)


def gloriosa():
    """A Gloriosa, the flame lily: it hangs its flower upside down and throws all six crimped petals back up over it like fire."""
    f = Figure()
    for i in range(6):
        a = i * TAU / 6
        o, side = polar(1.0, a), polar(1.0, a + TAU / 4)
        lean = 1.0 if i % 2 else 0.86
        path = lambda t: o * (13.0 + 21.0 * math.sin(min(1.0, t * 1.5) * math.pi / 2) - 5.0 * math.sin(math.pi * max(0.0, t - 0.4) / 0.6) + 5.0 * max(0.0, t - 0.75) * 4) + UP * (-9.0 * math.sin(min(1.0, t / 0.30) * math.pi) + 96.0 * lean * max(0.0, t - 0.16) ** 1.08)
        n = 14

        def edge(s, t):                                          # the edge of the petal, rippled in and out all the way up
            d = W.unit(path(min(1.0, t + 0.01)) - path(max(0.0, t - 0.01)))
            out = W.unit(W.np.cross(d, side))
            w = 1.2 + 14.0 * math.sin(math.pi * (0.06 + 0.93 * t)) ** 0.75
            return path(t) + W.unit(side * s + out * (0.50 * math.sin(17.0 * t + 1.6 * s))) * w, out
        for j in range(n):
            t0, t1 = j / n, (j + 1) / n
            p, q = path(t0), path(t1)
            d = W.unit(q - p)
            out = W.unit(W.np.cross(d, side))
            bar(f, p, q, out, 2.6, 2.2, "flame", i == 0 and j == 0)
            for s in (-1, 1):
                a, b = edge(s, t0)[0], edge(s, t1)[0]
                m, e = (p + q) / 2, (a + b) / 2
                w = float(W.np.linalg.norm(e - m))
                across = (e - m) / w
                if w > 4.0:
                    f.plate(m + across * (w / 2 + 0.4), W.unit(W.np.cross(d, across)), d, (w - 3.0, 1.2, float(W.np.linalg.norm(q - p)) * 0.95), "petal")
                bar(f, a, b, out, 1.8, 1.8, "rim", fill=0.97)
    for i in range(6):                                           # the stamens go straight out, each with a bar across its end
        o = polar(1.0, (i + 0.5) * TAU / 6)
        line = lambda t: o * (13.0 + 46.0 * t) + UP * (-9.0 - 13.0 * math.sin(t * 2.2))
        for j in range(5):
            bar(f, line(j / 5), line((j + 1) / 5), UP, 1.7, 1.5, "stamen")
        f.plate(line(1.0) + UP * -2.0, o, polar(1.0, (i + 0.5) * TAU / 6 + TAU / 4), (2.8, 2.8, 12.0), "anther")
    for i in range(6):                                           # the green heart below the crystal, and a style that leaves it at a right angle
        o = polar(1.0, i * TAU / 6)
        bar(f, UP * -9.6 + o * 9.4, UP * -17.0 + o * 6.2, o, 6.0, 1.8, "seed")
        bar(f, UP * -17.0 + o * 6.2, UP * -26.0 + o * 3.0, o, 4.4, 1.8, "seed")
    for j in range(5):
        a, b = UP * -26.0 + polar(1.0 + 9.5 * j, 0.25), UP * (-26.0 - 0.8 * (j + 1)) + polar(1.0 + 9.5 * (j + 1), 0.25)
        bar(f, a, b, UP, 2.2, 1.8, "seed")
    # the stalk: up from the ground at one side, over the top and down into the flower
    c = polar(1.0, TAU / 12)
    pts = [c * r + UP * y for r, y in ((58.0, -112.0), (62.0, -92.0), (64.0, -70.0), (66.0, -48.0), (67.0, -26.0), (67.0, -4.0), (66.0, 18.0), (64.0, 40.0), (61.0, 62.0), (56.0, 84.0), (48.0, 104.0), (36.0, 120.0), (20.0, 127.0), (6.0, 118.0), (0.0, 102.0), (0.0, 82.0), (0.0, 62.0), (0.0, 42.0), (0.0, 26.0), (0.0, 14.5))]
    for m, (p, q) in enumerate(zip(pts, pts[1:])):
        parts = max(1, math.ceil(float(W.np.linalg.norm(q - p)) / 11.0))
        d = W.unit(q - p)
        x, z = frame(d)
        for h in range(parts):
            a, b = p + (q - p) * (h / parts), p + (q - p) * ((h + 1) / parts)
            for i in range(3):
                o = ring(d, x, z, i * TAU / 3)
                bar(f, a + o * 1.9, b + o * 1.9, o, 3.0, 1.2, "stalk")
        if m in (1, 3, 5, 7, 9):                                 # leaves that end in a curl, which is how it climbs
            s = 1 if m % 4 == 1 else -1
            lo = W.unit(polar(1.0, TAU / 12 + s * 1.25) + UP * 0.45)
            wide = W.unit(W.np.cross(lo, UP))
            prev = p + lo * 2.4
            for h in range(7):
                nd = W.unit(lo + UP * (-0.16 * h))
                nxt = prev + nd * 8.4
                for e in (-1, 1):
                    w = 7.0 * math.sin(math.pi * (0.16 + 0.80 * h / 7))
                    f.plate((prev + nxt) / 2 + wide * (e * (w / 2 + 0.3)), W.unit(W.np.cross(nd, wide) + wide * (0.35 * e)), nd, (w, 1.2, 7.8), "leaf")
                prev = nxt
            v = W.unit(W.np.cross(wide, nd))
            for h in range(8):                                   # the curl
                r0, r1 = 6.0 - 0.55 * h, 6.0 - 0.55 * (h + 1)
                cen = prev - v * 6.0
                g = lambda k, r: cen + v * (r * math.cos(k * 0.75)) + nd * (r * math.sin(k * 0.75))
                bar(f, g(h, r0), g(h + 1, r1), wide, 1.5, 1.3, "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Lepidodendron": (lepidodendron, "a bare pole tiled in diamonds, forking in twos at the very top, on roots that fork too",
        "A tree that is nearly all pole. Every diamond on it is where a leaf used to be. It is now coal. Each element is its own plant."),
    "Ceratium": (ceratium, "an armoured drop with a belt round its waist and three long horns",
        "It has a belt, a suit of plates and three horns, and it is one cell. Each element is its own plant."),
    "Gloriosa": (gloriosa, "a flower hung upside down with six crimped petals thrown back over it like fire",
        "It hangs its flower the wrong way up and sets it alight. The leaves hold on by their ends. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
