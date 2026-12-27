#!/usr/bin/env python3
"""Bells on springs, a globe thistle and an oaten pipe (FigureFlora).

    python3 Tools/Build/spring_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All three stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and
+y is the way the plant grows.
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
np = W.np


def tube(f, pts, r, n, wide, thick, part, turn=0.0):
    """A round stalk along pts: n bars side by side round every stretch."""
    fine = [pts[0]]
    for p, q in zip(pts, pts[1:]):          # no stretch longer than ten units: a prism grows from a neighbour it can reach
        k = max(1, math.ceil(float(np.linalg.norm(q - p)) / 10.0))
        fine += [p + (q - p) * ((h + 1) / k) for h in range(k)]
    for m, (p, q) in enumerate(zip(fine, fine[1:])):
        d = W.unit(q - p)
        x, z = frame(d)
        for i in range(n):
            o = ring(d, x, z, i * TAU / n + turn * m)
            bar(f, p + o * r, q + o * r, o, wide, thick, part)


def vorticella():
    """A crowd of Vorticella: glass bells with beating rims, each on a stalk wound like a spring, all from one foot."""
    f = Figure()

    def bell(c, ax, s, root=False):
        x, z = frame(ax)
        prof = ((-30.0, 3.4), (-26.0, 9.0), (-19.0, 15.5), (-10.0, 20.0), (0.0, 21.5), (9.0, 20.2), (17.0, 24.0))
        n = 14 if s > 0.8 else 10
        for m, ((y0, r0), (y1, r1)) in enumerate(zip(prof, prof[1:])):          # the bell, in staves
            k = n if m else n // 2
            for i in range(k):
                o = ring(ax, x, z, i * TAU / k)
                w = TAU * (r0 + r1) / 2 / k * s
                bar(f, c + (ax * y0 + o * r0) * s, c + (ax * y1 + o * r1) * s, o, w * 0.62, 1.4, "bell", root and m == 3 and i == 0)
        k = 20 if s > 0.8 else 14
        for i in range(k):          # the rolled lip, and the hairs on it
            a, b = ring(ax, x, z, i * TAU / k), ring(ax, x, z, (i + 1) * TAU / k)
            bar(f, c + (ax * 18.6 + a * 25.4) * s, c + (ax * 18.6 + b * 25.4) * s, ax, 4.2 * s, 2.6 * s, "lip")
            lean = ring(ax, x, z, i * TAU / k + 0.9)
            t = W.unit(ax * (0.9 + 0.35 * math.sin(3 * i * TAU / k)) + a * 0.45 + lean * 0.35)
            p = c + (ax * 21.0 + a * 25.8) * s
            bar(f, p, p + t * 13.0 * s, a, 1.5 * s + 0.3, 0.9, "hair")
        for i in range(8):          # the raised lid
            a = ring(ax, x, z, i * TAU / 8)
            f.plate(c + (ax * 21.4 + a * 15.6) * s, W.unit(ax + a * 0.25), a, (9.0 * s, 1.4, 10.5 * s), "lid")

    FOOT = UP * -118.0
    crowd = [(UP * 0.0, UP, 1.0, 5.5)]
    for i, (r, y, s) in enumerate(((56.0, -32.0, 0.62), (60.0, -8.0, 0.56), (52.0, -46.0, 0.52), (64.0, -24.0, 0.50))):
        a = i * TAU / 4 + 0.5
        crowd.append((polar(r, a) + UP * y, W.unit(polar(0.55, a) + UP), s, 5.5))
    for b, (c, ax, s, turns) in enumerate(crowd):
        bell(c, ax, s, b == 0)
        top = c - ax * 31.0 * s          # the spring: tight at the top, looser toward the foot
        d = FOOT - top
        long = float(np.linalg.norm(d))
        d = d / long
        x, z = frame(d)
        n = int(turns * 8)
        def coil(t, d=d, x=x, z=z, top=top, long=long, turns=turns, s=s):
            r = (7.6 if s > 0.8 else 5.0) * math.sin(math.pi * min(1.0, 0.06 + t * 1.6) / 2) * min(1.0, (1.02 - t) * 6.0)
            return top + d * (long * t) + ring(d, x, z, turns * TAU * t) * r
        for i in range(n):
            p, q = coil(i / n), coil((i + 1) / n)
            bar(f, p, q, W.unit((p + q) / 2 - (top + d * long * (i + 0.5) / n)) if 0 < i < n - 1 else x, 2.8 if s > 0.8 else 2.2, 2.0, "spring")
    for i in range(9):          # the foot they share
        o = polar(1.0, i * TAU / 9)
        bar(f, FOOT + o * 1.5, FOOT + o * 13.0 + UP * -4.0, UP, 4.0, 2.0, "foot")
    return f.finish(12.0, heart=ROOM)


def globe_thistle():
    """A globe thistle: a perfect ball of steel-blue needles, on a white felted stem with torn, spined leaves."""
    f = Figure()
    n = 84
    for i in range(n):
        y = 1 - 1.93 * (i + 0.5) / n
        o = W.unit(polar(math.sqrt(max(0.0, 1 - y * y)), i * GOLD) + UP * y)
        x, z = frame(o)
        bar(f, o * 14.4, o * 26.0, x, 3.2, 3.2, "bract", i == 0)          # a scaly bud
        for k in range(3):          # its spines
            a = ring(o, x, z, k * TAU / 3 + i)
            bar(f, o * 24.0 + a * 2.0, o * 34.5 + a * 3.2, a, 2.0, 1.0, "spine")
        for k in range(4):          # a star of narrow petals, rolled back
            a = ring(o, x, z, k * TAU / 4 + i + 0.5)
            bar(f, o * 38.0 + a * 0.9, o * 42.5 + a * 5.4, W.unit(o * 0.6 - a * 0.8), 1.6, 0.9, "petal")
        bar(f, o * 27.0, o * 39.0, z, 1.7, 1.7, "bract")
    pts = [UP * -13.5, UP * -27.0, UP * -46.0 + polar(1.5, 0.4), UP * -66.0 + polar(4.0, 0.7), UP * -86.0 + polar(5.0, 1.0), UP * -108.0 + polar(3.0, 1.5), UP * -128.0]
    tube(f, pts, 2.3, 3, 3.6, 1.6, "stem")
    for m in range(6):          # the leaves: a midrib with long torn teeth, each ending in a spine
        base = pts[3 + m // 2] + (pts[4 + m // 2] - pts[3 + m // 2]) * (0.5 * (m % 2))
        o = polar(1.0, m * GOLD + 0.4)
        s = W.unit(np.cross(UP, o))
        L = 44.0 + 4.0 * (m // 2)
        def rib(t, base=base, o=o, L=L):
            return base + o * (2.4 + L * t) + UP * (22.0 * t - 30.0 * t * t)
        parts = 8
        for j in range(parts):
            p, q = rib(j / parts), rib((j + 1) / parts)
            d = W.unit(q - p)
            up = W.unit(np.cross(s, d))
            bar(f, p, q, up, 2.8 - 0.18 * j, 1.4, "rib")
            if j == 0:
                continue
            w = 17.0 * math.sin(math.pi * (0.16 + 0.70 * j / parts))
            for e in (-1, 1):
                t = W.unit(s * e + d * 0.55 + up * 0.18)
                bar(f, p + t * 1.6, p + t * w * 0.72, up, 5.6, 1.1, "leaf")
                bar(f, p + t * w * 0.74, p + t * (w + 5.0), up, 1.6, 0.9, "spine")
    return f.finish(12.0, heart=ROOM)


def tubularia():
    """An oaten pipe, a flower that is an animal: a bare jointed stalk, one skirt of long feelers, a tuft round the mouth and bunches of grapes between."""
    f = Figure()

    def head(c, ax, s, root=False):
        x, z = frame(ax)
        prof = ((-15.0, 5.0), (-10.0, 14.0), (2.0, 15.4), (13.0, 12.6), (22.0, 6.6))
        for m, ((y0, r0), (y1, r1)) in enumerate(zip(prof, prof[1:])):          # a flask of a body
            for i in range(9):
                o = ring(ax, x, z, i * TAU / 9 + 0.35 * m)
                bar(f, c + (ax * y0 + o * r0) * s, c + (ax * y1 + o * r1) * s, o, TAU * (r0 + r1) / 18 * 0.62 * s, 1.5, "flask", root and m == 1 and i == 0)
        n = 18 if s > 0.8 else 13
        for i in range(n):          # the long skirt: out, over and down
            o = ring(ax, x, z, i * TAU / n)
            L = (58.0 + 7.0 * math.sin(i * 2.1)) * s
            def line(t, o=o, L=L):
                return c + (o * 15.0 - ax * 9.0) * s + o * (L * math.sin(1.45 * t) / 1.0) + ax * (L * (0.30 * t - 0.72 * t * t))
            for j in range(8):
                p, q = line(j / 8), line((j + 1) / 8)
                bar(f, p, q, W.unit(np.cross(W.unit(q - p), np.cross(o, W.unit(q - p)))), (2.9 - 0.21 * j) * (0.6 + 0.4 * s), 1.2, "feeler")
        k = 12 if s > 0.8 else 8
        for i in range(k):          # the tuft round the mouth
            o = ring(ax, x, z, i * TAU / k + 0.2)
            p = c + (ax * 22.0 + o * 6.6) * s
            q = p + (ax * 11.0 + o * 5.0) * s
            bar(f, p, q, o, 1.9, 1.1, "tuft")
            bar(f, q, q + (ax * 5.0 + o * 9.0) * s, W.unit(ax - o * 0.4), 1.5, 1.0, "tuft")
        k = 6 if s > 0.8 else 4
        for i in range(k):          # bunches of grapes
            o = ring(ax, x, z, (i + 0.5) * TAU / k)
            p = c + (ax * 1.0 + o * 17.0) * s
            q = p + (o * 11.0 + ax * 1.0) * s
            bar(f, p, q, ax, 1.8, 1.4, "vine")
            for g in range(10):
                lay, a = divmod(g, 3)
                e = polar(1.0, a * TAU / 3 + 1.0 * lay + i)
                r = (4.4, 4.0, 2.8, 0.2)[lay]
                h = q + (e * r + UP * (-3.0 - 5.2 * lay) + o * 2.0) * s
                f.plate(h, e, UP, (4.6 * s, 3.8 * s, 5.0 * s), "grape")

    def stalk(pts):
        for m, (p, q) in enumerate(zip(pts, pts[1:])):
            tube(f, [p, q], 2.4, 3, 3.6, 1.5, "stalk", 0.4)
            d = W.unit(q - p)
            x, z = frame(d)
            for i in range(5):          # a ring at every joint
                a, b = ring(d, x, z, i * TAU / 5), ring(d, x, z, (i + 1) * TAU / 5)
                bar(f, q + a * 4.4, q + b * 4.4, d, 1.6, 1.6, "joint")

    head(UP * 0.0, UP, 1.0, True)
    main = [UP * -16.0, UP * -34.0 + polar(2.0, 0.3), UP * -54.0 + polar(5.0, 0.5), UP * -74.0 + polar(5.0, 0.9), UP * -94.0 + polar(3.0, 1.4), UP * -114.0, UP * -132.0]
    stalk(main)
    for r, y, a, s, m in ((58.0, -48.0, 2.2, 0.62, 5), (50.0, -66.0, 4.9, 0.50, 5)):          # two younger ones from the same root
        ax = W.unit(polar(0.45, a) + UP)
        c = polar(r, a) + UP * y
        low = main[m]
        neck = c - ax * 15.5 * s
        mid = [low + (neck - low) * t + polar(9.0 * math.sin(math.pi * t), a) + UP * (-9.0 * math.sin(math.pi * t)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)]
        stalk(mid)
        head(c, ax, s)
    for i in range(6):          # the root they creep along
        o = polar(1.0, i * TAU / 6 + 0.4)
        bar(f, main[-1] + o * 2.0, main[-1] + o * 13.0 + UP * -3.0, UP, 2.8, 1.8, "root")
        bar(f, main[-1] + o * 13.5 + UP * -3.0, main[-1] + o * 24.0 + UP * -4.0, UP, 2.2, 1.6, "root")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Vorticella": (vorticella, "glass bells with beating rims, each on a stalk wound like a spring, all from one foot",
        "Each bell is one cell, and each stalk is one spring. Touch one and all of them are suddenly somewhere else. Each element is its own plant."),
    "GlobeThistle": (globe_thistle, "a perfect ball of needles with a star on every one, over torn and spined leaves",
        "It is the same from every side, including the one you were hoping for. Each element is its own plant."),
    "Tubularia": (tubularia, "a jointed stalk, one skirt of long feelers, a tuft round the mouth and bunches of grapes between",
        "It looks like a flower and it eats. The grapes are not grapes. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
