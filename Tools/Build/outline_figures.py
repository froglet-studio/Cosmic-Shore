#!/usr/bin/env python3
"""Four plants known by their outline: a fan aloe, a tortoise plant, a ghost orchid and a Dutchman's pipe (FigureFlora).

    python3 Tools/Build/outline_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four can stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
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


def heart_leaf(f, root, d, n, R, part="leaf"):
    """A heart-shaped leaf lying in the plane across n, its point along d."""
    u = W.unit(W.np.cross(n, d))
    for y, w in ((0.42, 0.74), (0.72, 0.52), (0.95, 0.26)):
        f.plate(root + d * R * y, n, d, (R * w, 1.2, R * 0.25), part)
    for m in (-1, 1):
        f.plate(root + d * R * 0.16 + u * m * R * 0.30, n, W.unit(d - u * m * 0.35), (R * 0.40, 1.2, R * 0.26), part)


def fan_aloe():
    """A fan aloe: a forking trunk, and at the end of every branch one flat hand of long blunt leaves, all in a single plane."""
    f = Figure()
    for k in range(3):
        a = 0.35 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        trunk = walk(o * 10.5 - UP * 16.0, lambda t, o=o: UP + o * (0.35 - 0.1 * t), 6 + k, 5.6)
        stalk(f, trunk, lambda t: 6.4 - 1.6 * t, "trunk")
        e, _ = tip(trunk)
        for m in (-1, 1):
            arm = walk(e + side * m * 1.6, lambda t, m=m, o=o, side=side: UP * (0.7 + 0.6 * t) + side * m * (1.1 - 0.7 * t) + o * 0.35, 4 if m > 0 else 3, 5.4)
            stalk(f, arm, lambda t: 4.4 - 0.8 * t, "trunk", False)
            p, g = tip(arm)
            v = W.unit(side * 0.8 + o * 0.6 * m)            # the plane the fan opens in
            v = W.unit(v - g * float(W.np.dot(v, g)))
            n = W.unit(W.np.cross(g, v))
            for i in range(11):
                q = (i - 5) * 0.29
                d = W.unit(g * math.cos(q) + v * math.sin(q))
                L = 22.0 - 0.7 * abs(i - 5)
                for y, w, l in ((0.36, 0.13, 0.24), (0.62, 0.19, 0.24), (0.86, 0.20, 0.21), (1.0, 0.11, 0.06)):
                    f.plate(p + d * L * y, n, d, (L * w, 1.7, L * l), "leaf")
        if k == 0:                                          # one spike of small bells
            wand = walk(e + o * 2.4, lambda t, o=o: UP + o * 0.7 * (1 - t), 7, 5.0)
            stalk(f, wand, lambda t: 1.5, "wand", False)
            for j in range(3, 7):
                c, g, L, t = wand[j]
                x, z = frame(g)
                for s in range(4):
                    v = ring(g, x, z, (s + 0.5 * (j % 2)) * TAU / 4)
                    d = W.unit(v - UP * 0.7)
                    f.plate(c + d * 3.4, square(g, d), d, (1.7, 1.7, 4.0), "bell")
    return f.finish(12.0, heart=ROOM)


def tortoise_plant():
    """A tortoise plant: a cracked wooden dome like a tortoise's shell, open at the top over the crystal, and thin vines with heart leaves climbing out of it."""
    f = Figure()
    c0 = -UP * 13.0
    for e, count, turn, size in ((0.16, 9, 0.0, 15.4), (0.62, 8, 0.5, 13.8), (1.04, 5, 0.0, 12.0)):
        for k in range(count):                              # each plate of the shell is a small stepped pyramid
            o = polar(1, (k + turn) * TAU / count)
            n = o * math.cos(e) + UP * math.sin(e)
            up = W.unit(UP * math.cos(e) - o * math.sin(e))
            for j in range(4):
                w = size * (0.94, 0.72, 0.48, 0.24)[j]
                f.plate(c0 + n * (26.0 + 2.3 * j), n, up, (w, 2.1, w * 0.90), "shell", j == 0)
    for k, (reach, turn) in enumerate(((13, 0.6), (11, 2.7), (9, 4.8))):          # the vines
        a0 = turn
        vine = walk(polar(9.6, a0) + UP * 10.0, lambda t, a0=a0: UP * (1.0 - 0.35 * t) + polar(1, a0 + 5.0 * t) * (0.35 + 0.75 * t), reach, 5.2)
        stalk(f, vine, lambda t: 2.0 - 0.6 * t, "vine")
        for j in range(2, reach, 2):
            c, g, L, t = vine[j]
            x, z = frame(g)
            v = ring(g, x, z, a0 + j * 2.4)
            d = W.unit(v + UP * 0.15)
            f.plate(c + d * 2.8, square(g, d), d, (0.9, 0.9, 3.6), "vine")
            heart_leaf(f, c + d * 5.0, W.unit(d - UP * 0.35), W.unit(UP + d * 0.35), 11.5 - 3.0 * t)
    return f.finish(12.0, heart=ROOM)


def ghost_orchid():
    """A ghost orchid: no leaves at all, a star of flat roots, and pale flowers on wires, each a leaping frog with two long curling legs and a thin spur behind."""
    f = Figure()
    for k in range(8):                                      # the roots, creeping over whatever it sits on
        a = 0.2 + k * TAU / 8
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        s = 1 if k % 2 else -1
        root = walk(o * 9.6 - UP * 6.0, lambda t, o=o, side=side, s=s: o + side * s * 0.75 * math.sin(5.5 * t + 0.4) - UP * 0.12 * (1 - t), 8 if k % 2 else 6, 5.4)
        for j, (c, g, L, t) in enumerate(root):
            f.plate(c, UP, g, (4.2 - 1.8 * t, 1.8, L * 0.93), "root", j == 0)
    for k, (tall, s) in enumerate(((12, 1.45), (8, 1.15))):
        a = 1.75 + k * TAU * 0.42
        o = polar(1, a)
        stem = walk(o * 3.0 + UP * 9.4, lambda t, o=o: UP * (1.0 - 0.75 * t) + o * (0.15 + 0.75 * t * t), tall, 5.4)
        stalk(f, stem, lambda t: 1.6, "wire")
        e, _ = tip(stem)
        n = W.unit(o + UP * 0.10)                           # the way the flower looks
        x = W.unit(W.np.cross(UP, n))
        y = W.unit(W.np.cross(n, x))
        c = e + n * 2.2 * s
        P = lambda u, v, w=0.0: c + (x * u + y * v + n * w) * s
        f.plate(P(0, 0), n, y, (4.6 * s, 3.0 * s, 4.6 * s), "petal")

        def strap(pts, widths, thick=1.2):
            for i in range(len(pts) - 1):
                p, q = P(*pts[i]), P(*pts[i + 1])
                g = W.unit(q - p)
                L = float(W.np.linalg.norm(q - p))
                b = W.unit(W.np.cross(g, n)) if abs(float(W.np.dot(g, n))) < 0.9 else x
                f.plate((p + q) / 2, W.unit(W.np.cross(b, g)), g, (widths[i] * s, thick * s, L * 0.93), "petal")

        for q, L in ((0.0, 17.0), (0.95, 17.0), (-0.95, 17.0), (1.75, 15.0), (-1.75, 15.0)):          # five narrow petals
            d = (math.sin(q), math.cos(q))
            strap([(d[0] * r, d[1] * r, 0.6 - 0.010 * r * r) for r in (3.4, 8.0, 13.0, L)], (3.2, 4.4, 2.4))
        strap([(0, -3.2, 1.0), (0, -8.0, 3.0), (0, -13.0, 3.6)], (9.0, 12.0), 1.6)          # the lip
        for m in (-1, 1):                                   # and its two long legs
            strap([(m * 3.4, -13.6, 3.6), (m * 6.0, -19.0, 3.4), (m * 9.6, -24.6, 2.4), (m * 14.0, -29.0, 1.0), (m * 19.0, -31.6, 0.0), (m * 23.6, -31.0, 1.4), (m * 26.0, -27.4, 3.4), (m * 24.4, -23.8, 5.0)],
                  (5.4, 4.8, 4.2, 3.5, 2.8, 2.2, 1.6))
        strap([(0, -2.6, -3.0), (0, -8.0, -7.0), (0, -15.0, -9.6), (0, -22.0, -9.0), (0, -28.6, -6.0)], (1.6, 1.4, 1.2, 1.0), 1.2)          # the spur
    return f.finish(12.0, heart=ROOM)


def dutchmans_pipe():
    """A Dutchman's pipe: a twining vine of heart leaves, hung with flowers bent like pipes, a fat bowl, a stem that turns up, and a wide rayed face."""
    f = Figure()
    for k in range(3):
        a = 0.3 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        vine = walk(o * 9.8 - UP * 8.0, lambda t, o=o, side=side: UP * (1.15 - 0.95 * t) + o * (0.10 + 0.95 * t) + side * 0.55 * math.sin(7.0 * t), 14, 5.4)
        stalk(f, vine, lambda t: 2.8 - 1.2 * t, "vine")
        for j in (4, 7, 10, 13):
            c, g, L, t = vine[j]
            d = W.unit(side * (1 if j % 2 else -1) + UP * 0.55)
            f.plate(c + d * 3.0, square(g, d), d, (1.0, 1.0, 4.0), "vine")
            heart_leaf(f, c + d * 5.2, W.unit(d + UP * 0.1), W.unit(UP - d * 0.5 + o * 0.3), 14.0 - 4.0 * t)
        c, g, L, t = vine[11]                               # the pipe hangs under the vine and looks outward
        path = [(0.0, -3.0), (0.0, -9.0), (0.6, -15.0), (3.4, -20.6), (9.0, -23.4), (15.0, -21.6), (19.0, -16.6), (21.0, -11.0)]
        radius = (1.0, 2.6, 5.2, 5.8, 4.6, 3.2, 3.0, 4.6)
        pts = [c + o * u + UP * v for u, v in path]
        for i in range(len(pts) - 1):
            p, q = pts[i], pts[i + 1]
            h = W.unit(q - p)
            M = float(W.np.linalg.norm(q - p))
            r = (radius[i] + radius[i + 1]) / 2
            if r < 2.2:
                f.plate((p + q) / 2, square(side, h), h, (2.0, 2.0, M * 0.92), "pipe")
                continue
            z = W.unit(W.np.cross(h, side))
            for s in range(6):
                v = side * math.cos(s * TAU / 6) + z * math.sin(s * TAU / 6)
                f.plate((p + q) / 2 + v * r * 0.86, v, h, (r * 0.86, 1.3, M * 0.86), "pipe")
        n = W.unit(o * 0.85 + UP * 0.55)                    # the face
        y = W.unit(W.np.cross(n, side))
        m0 = pts[-1] + n * 2.4
        for s in range(12):
            q = s * TAU / 12
            v = side * math.cos(q) + y * math.sin(q)
            long = 1.0 + 0.30 * max(0.0, math.cos(2 * q))
            f.plate(m0 + v * 7.4, W.unit(n - v * 0.25), v, (3.6, 1.2, 5.0), "face")
            f.plate(m0 + v * (13.0 + 2.0 * (long - 1)) + n * 1.2, W.unit(n - v * 0.15), v, (5.8, 1.2, 5.6 * long), "face")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "FanAloe": (fan_aloe, "a forking trunk with one flat hand of long blunt leaves at the end of every branch",
        "Six hands, all of them saying stop. You may take it as waving. Each element is its own plant."),
    "TortoisePlant": (tortoise_plant, "a cracked dome like a tortoise's shell with thin vines of heart leaves climbing out of the top",
        "It sat down some time ago and grew a shell. Now and then it remembers it is a vine. Each element is its own plant."),
    "GhostOrchid": (ghost_orchid, "a star of bare roots and pale flowers on wires, each with two long curling legs",
        "No leaves. A few roots, and a small white frog caught halfway through a jump. It has been halfway for weeks. Each element is its own plant."),
    "DutchmansPipe": (dutchmans_pipe, "a vine of heart leaves hung with flowers bent like pipes, each with a wide rayed face",
        "The way in is wide and the way out is round the bend. It lets you go in the morning. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
