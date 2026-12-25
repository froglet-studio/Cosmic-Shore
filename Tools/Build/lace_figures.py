#!/usr/bin/env python3
"""Plants that are mostly gaps (FigureFlora).

    python3 Tools/Build/lace_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Allium stands in open ground, StranglerFig in deep forest, SeaPen and Elkhorn on the floor of the sea. Each is an outline with air in it.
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


def allium():
    """An allium: a bare stem and a perfect globe of spokes, a six-pointed star on the end of each."""
    f = Figure()
    lean = polar(1, 0.5)
    stem = walk(polar(8.6, 0.5) - UP * 9.0, lambda t: UP + lean * (0.10 - 0.42 * t), 12, 5.2)
    for j, (c, go, L, t) in enumerate(stem):
        f.plate(c, square(polar(1, 0.7 * j), go), go, (2.2 - 0.5 * t, 2.2 - 0.5 * t, L * 0.92), "stem", j == 0)
    c, go, L, _ = stem[-1]
    hub = c + go * (L * 0.5 + 2.0)
    n = 34
    for i in range(n):                                     # the globe: even points on a ball, leaving out the one the stem comes in by
        y = 1 - 2 * (i + 0.5) / n
        d = W.unit(polar(math.sqrt(1 - y * y), i * W.GOLDEN) + UP * y)
        if y < -0.90:
            continue
        x = square(polar(1, 0.3), d) if abs(d[1]) > 0.5 else square(UP, d)
        z = W.unit(np.cross(d, x))
        f.plate(hub + d * 9.0, x, d, (0.9, 0.9, 10.6), "spoke")
        for q in range(3):                                 # a star: three thin blades through one point make six points
            b = q * TAU / 6 + 0.4 * i
            v = x * math.cos(b) + z * math.sin(b)
            for s in (-1, 1):
                g = W.unit(v * s + d * 0.45)
                f.plate(hub + d * 15.4 + g * 2.7, square(d, g), g, (1.5, 0.6, 4.2), "star")
    for k in range(5):                                     # the strap leaves, fallen outward
        a = k * W.GOLDEN + 1.4
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 9.2 - UP * 9.0, lambda t, o=o: UP * (1.0 - 2.1 * t) + o * 0.8, 6, 4.6), side, lambda t: 4.4 * (1 - 0.8 * t), thick=0.8, keel=0.25, part="leaf", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def sea_pen():
    """A sea pen: one bent quill standing in the floor, broad frilled leaves up both sides, each edged with little polyps."""
    f = Figure()
    back = polar(1, 0.0)
    side = polar(1, math.pi / 2)
    quill = walk(back * -8.8 - UP * 9.0, lambda t: UP + back * (-0.10 + 0.75 * t * t), 17, 4.8)
    for j, (c, go, L, t) in enumerate(quill):
        w = 5.2 * math.sin(math.pi * (0.30 + 0.62 * t)) if t < 0.25 else 3.6 * (1 - 0.8 * t) + 0.5
        f.plate(c, square(back, go), go, (w, w * 0.8, L * 0.92), "quill", j == 0)
        if j < 4:
            continue
        u = (j - 4) / 12
        long = 25.0 * math.sin(math.pi * (0.16 + 0.76 * u)) ** 0.8
        for s in (-1, 1):                                  # a leaf: a curved arm, three plates deep, with a fringe on its upper edge
            arm = walk(c + side * s * 2.6, lambda t, s=s, go=go: side * s * (1.0 - 0.30 * t) + go * (0.20 + 0.75 * t) + back * 0.18, 5, long / 5)
            for i, (p, g, M, v) in enumerate(arm):
                nrm = square(go, g)
                face = W.unit(np.cross(g, nrm))
                f.plate(p, face, g, (3.6 * (1 - 0.45 * v), 0.8, M * 0.93), "leaf")
                if i > 0:
                    q = W.unit(nrm + g * 0.5)
                    f.plate(p + q * 3.2, square(face, q), q, (0.8, 0.8, 2.4), "polyp")
    for k in range(5):                                     # the foot, swollen and buried
        a = k * TAU / 5
        o = polar(1, a)
        strap(f, walk(back * -9.4 + o * 3.4 - UP * 10.6, lambda t, o=o: o - UP * (0.5 + 1.0 * t), 2, 4.0), polar(1, a + math.pi / 2), lambda t: 3.0 - 1.4 * t, thick=1.4, part="foot", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def elkhorn():
    """An elkhorn coral: a short thick trunk that spreads into flat, broad, forking antlers, all reaching for the light."""
    f = Figure()

    def blade(p, go, face, wide, long, depth, k):
        """One palm: courses of slats that fan out and widen, then two palms more, or a rim of short blunt tips."""
        n = max(2, round(long / 5.0))
        for j in range(n):
            t = (j + 0.5) / n
            g = W.unit(go + UP * 0.07)
            face = square(face, g)
            across = W.unit(np.cross(g, face))
            w = wide * (0.62 + 0.85 * t)
            m = max(2, round(w / 4.0))
            for i in range(m):
                q = (i - (m - 1) / 2) / m
                d = W.unit(g + across * q * 0.7)
                f.plate(p + g * 2.5 + across * q * w - g * abs(q) * 1.8, square(face, d), d, (w / m * 0.90, 1.7, 4.7), "palm")
            p, go = p + g * 5.0, g
        across = W.unit(np.cross(go, face))
        if depth == 0:
            m = 5
            for i in range(m):                             # the rim: short, blunt, uneven, spread like the edge of a leaf
                q = (i - (m - 1) / 2) / m
                d = W.unit(go + across * q * 1.5)
                L = 4.2 + 1.5 * math.sin(2.7 * i + k)
                f.plate(p + across * q * wide * 1.5 - go * abs(q) * 3.0 + d * (L / 2 + 0.2), square(face, d), d, (1.9, 1.6, L), "tip")
            return
        for s in (-1, 1):
            swing = 0.66 + 0.14 * math.sin(2.1 * k + s)
            g = W.unit(go * math.cos(swing) + across * s * math.sin(swing) + UP * 0.10)
            nf = W.unit(square(face, g) + W.unit(np.cross(g, face)) * 0.35 * s)
            blade(p + across * s * wide * 0.52, g, nf, wide * 0.86, long * (0.95 if s > 0 else 0.70), depth - 1, 2 * k + s)

    for i in range(5):                                     # the trunk: five buttresses that lean together, a palm on each
        o = polar(1, i * TAU / 5 + 0.25 * math.sin(2.3 * i))
        for j, (c, g, L, t) in enumerate(walk(o * 14.0 - UP * 11.0, lambda t, o=o: UP - o * (0.55 - 0.9 * t), 4, 4.8)):
            f.plate(c, square(o, g), g, (8.6 - 2.6 * math.sin(math.pi * t), 2.2, L * 0.93), "trunk", j == 0)
    for k in range(5):
        a = k * TAU / 5 + 0.25 * math.sin(2.3 * k)
        o = polar(1, a)
        go = W.unit(o + UP * (0.22 + 0.42 * (k % 2)))
        blade(o * 12.4 + UP * 8.0, go, square(UP, go), 10.0, 15.0 - 2.4 * (k % 3), 1, k + 1)
    return f.finish(12.0, heart=ROOM)


def strangler_fig():
    """A strangler fig: a net of roots round a tree that is no longer there, a crown on top, and a way in."""
    f = Figure()
    high, n = 78.0, 9

    def wall(t):
        """The radius of the cage a share t of the way up."""
        return 12.4 + 9.0 * (1 - t) ** 3.2 + 3.4 * max(0.0, t - 0.72) / 0.28

    steps = 13
    for s in (-1, 1):                                      # two families of roots winding opposite ways: they cross, and the crossings weld
        for i in range(n if s > 0 else n - 3):
            a0 = i * TAU / (n if s > 0 else n - 3) + (0.0 if s > 0 else 0.35)
            thick = 2.9 + 0.9 * math.sin(2.2 * i + s)
            turn = s * (1.75 + 0.45 * math.sin(1.7 * i))
            pts = []
            for j in range(steps + 1):
                t = j / steps
                a = a0 + turn * t + 0.13 * math.sin(7.0 * t + 1.9 * i)
                pts.append(polar(wall(t) + (0.0 if s > 0 else 2.3), a) + UP * (-10.0 + high * t))
            for j in range(steps):
                g = pts[j + 1] - pts[j]
                L = float(np.linalg.norm(g))
                g = g / L
                c = (pts[j] + pts[j + 1]) / 2
                out = W.unit(c * np.array([1.0, 0.0, 1.0]))
                f.plate(c, square(out, g), g, (thick * (1.25 - 0.4 * j / steps), 1.9, L * 0.92), "root", j == 0)
    top = -10.0 + high
    for k in range(11):                                    # the crown: limbs that leave the rim and carry flat clouds of leaves
        a = k * TAU / 11 + 0.2 * math.sin(3.0 * k)
        o = polar(1, a)
        rise = 0.30 + 1.3 * ((k * 2) % 3) / 2
        arm = walk(o * 16.0 + UP * (top + 1.0), lambda t, o=o, rise=rise: o + UP * (rise - 0.3 * t), 4, 5.6)
        for c, g, L, t in arm:
            f.plate(c, square(UP, g), g, (2.4 - 0.9 * t, 1.8, L * 0.92), "limb")
        c, g, L, _ = arm[-1]
        end = c + g * L * 0.5
        for i in range(9):
            b = i * W.GOLDEN + k
            r = 3.6 * math.sqrt(i + 0.6)
            v = polar(1, b)
            lay = W.unit(UP + v * 0.35)
            d = square(v, lay)
            f.plate(end + v * r + UP * (3.0 - 0.22 * r), lay, d, (4.0, 0.8, 5.8), "leaf")
    for k in range(6):                                     # threads let down from the limbs, on their way to being roots
        a = (k + 0.5) * TAU / 6
        p = polar(24.0, a) + UP * (top + 2.0)
        for c, g, L, t in walk(p, lambda t, a=a: -UP + polar(0.10, a + 5 * t), 4 + k % 3, 6.4):
            f.plate(c, polar(1, a), g, (0.9, 0.9, L * 0.90), "thread")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Allium": (allium, "a bare stem and a perfect globe of stars",
        "A bare stem and a perfect globe of stars, each on its own spoke. From far off it is one thing. From inside it is all of them. Each element is its own plant."),
    "SeaPen": (sea_pen, "one bent quill with broad frilled leaves up both sides",
        "One bent quill with frilled leaves up both sides, standing in the floor as if somebody meant to come back and finish the letter. Each element is its own plant."),
    "Elkhorn": (elkhorn, "a short trunk that spreads into flat, forking antlers",
        "A short trunk that spreads into flat, forking antlers, every palm of them held out to the light. Each element is its own plant."),
    "StranglerFig": (strangler_fig, "a net of roots round a tree that is no longer there",
        "A net of roots round a tree that is no longer there. The gaps are wide enough to look through. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
