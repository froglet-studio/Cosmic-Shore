#!/usr/bin/env python3
"""Three plants of the forest floor, made large: liverwort umbrellas, goblets that grow out of goblets, and moss with nodding capsules (FigureFlora).

    python3 Tools/Build/carpet_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Liverwort, LadderLichen and NoddingMoss all stand on the ground.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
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


def liverwort():
    """A liverwort: flat forking ribbons on the ground, and standing over them on thin stalks a crowd of umbrellas that are nothing but nine drooping fingers."""
    f = Figure()
    for k in range(5):                                      # the ribbons, each forking once into two notched lobes
        a = 0.3 + k * TAU / 5
        o = polar(1, a)
        stem = walk(o * 10.0 - UP * 7.0, lambda t, o=o: o + UP * 0.10 * (1 - 2 * t), 3, 6.4)
        side = W.unit(W.np.cross(UP, o))
        runs = [stem]
        end, _ = tip(stem)
        for m in (-1, 1):
            runs.append(walk(end + side * m * 1.6, lambda t, o=o, side=side, m=m: o + side * m * (0.95 - 0.5 * t) + UP * 0.12, 3, 6.0))
        for r, line in enumerate(runs):
            for j, (c, g, L, t) in enumerate(line):
                b = W.unit(W.np.cross(UP, g))
                w = 8.6 if r == 0 else 7.4 + 1.6 * t
                for m in (-1, 1):
                    f.plate(c + b * m * w * 0.26, W.unit(UP - b * m * 0.22), g, (w * 0.49, 1.2, L * 0.95), "ribbon", r == 0 and j == 0)
    for i, (a, r, tall, R, lean) in enumerate(((0.9, 14.0, 9, 15.0, 0.10), (2.2, 13.0, 6, 12.0, 0.22), (3.4, 14.0, 11, 16.0, 0.06), (4.7, 13.0, 7, 12.5, 0.24), (5.8, 15.0, 5, 11.0, 0.40))):
        o = polar(1, a)
        stem = walk(o * r - UP * 6.0, lambda t, o=o, lean=lean: UP + o * lean * (0.4 + t), tall, 6.2)
        stalk(f, stem, lambda t: 2.5 - 0.6 * t, "stalk")
        c, g = tip(stem)
        ax = W.unit(g + UP * 0.6)
        x, z = frame(ax)
        f.plate(c + ax * 1.2, ax, x, (6.0, 2.4, 6.0), "hub")
        for s in range(9):
            v = ring(ax, x, z, s * TAU / 9)
            finger = walk(c + v * 3.4 + ax * 1.0, lambda t, v=v, ax=ax: v * (1.0 - 0.55 * t) + ax * (0.40 - 1.75 * t), 5, R / 4.2)
            for q, h, L, t in finger:
                f.plate(q, square(ax + v * 0.4, h), h, (3.7 - 0.5 * t, 1.5, L * 0.95), "finger")
    return f.finish(12.0, heart=ROOM)


def ladder_lichen():
    """A ladder lichen: trumpet goblets on scaly stems, and out of the rims of the big ones grow smaller goblets, and out of one of those, smaller still."""
    f = Figure()

    def cup(at, ax, long, r, n, sides, part):
        """A stem that flares into an open goblet. Hands back the points of its rim."""
        n0 = max(2, n - 2)
        stem = walk(at, lambda t: ax, n0, long * 0.55 / n0)
        w = r * 0.40
        for j, (c, g, L, t) in enumerate(stem):
            f.plate(c, square(polar(1, 0.4), g), g, (w * 1.5, w * 1.5, L * 0.94), "stem", part and j == 0)
        c, g = tip(stem)
        x, z = frame(ax)
        rows = 3
        for i in range(rows):
            s0, s1 = i / rows, (i + 1) / rows
            y0, y1 = long * 0.45 * s0, long * 0.45 * s1
            q0, q1 = w * 0.9 + (r - w * 0.9) * s0 ** 1.5, w * 0.9 + (r - w * 0.9) * s1 ** 1.5
            for s in range(sides):
                v = ring(ax, x, z, (s + 0.5 * (i % 2)) * TAU / sides)
                p0, p1 = c + ax * (y0 + 0.6) + v * q0, c + ax * (y1 + 0.6) + v * q1
                go = W.unit(p1 - p0)
                f.plate((p0 + p1) / 2, W.unit(v - go * float(v @ go)), go, (TAU * (q0 + q1) / 2 / sides * 0.88, 1.3, float(W.np.linalg.norm(p1 - p0)) * 0.94), "cup")
        rim = []
        for s in range(sides):                              # knobs round the rim
            v = ring(ax, x, z, (s + 0.25) * TAU / sides)
            p = c + ax * (long * 0.45 + 2.0) + v * (r + 0.6)
            rim.append((p, v))
        return rim

    def knobs(rim, skip, size):
        for s, (p, v) in enumerate(rim):
            if s not in skip:
                f.plate(p, v, UP, (size, size, size), "knob")

    for k, (a, r0, lean, long, r, kids) in enumerate(((0.5, 12.0, 0.10, 44.0, 14.0, (1, 5, 8)), (2.5, 13.0, 0.34, 32.0, 11.5, (2, 6)), (4.4, 13.0, 0.28, 26.0, 10.0, (0, 5)), (5.6, 21.0, 0.55, 18.0, 7.5, ()))):
        o = polar(1, a)
        ax = W.unit(UP + o * lean)
        rim = cup(o * r0 - UP * 8.0, ax, long, r, 5, 10, True)
        knobs(rim, set(kids), 2.6)
        for n, s in enumerate(kids):
            p, v = rim[s]
            bx = W.unit(ax * 0.9 + v * 0.55)
            kid = cup(p - bx * 0.6, bx, 22.0 - 3.0 * k - 2.0 * n, 7.4 - 0.7 * k, 4, 7, False)
            grand = {3} if k == 0 and n == 0 else set()
            knobs(kid, grand, 1.9)
            for g in grand:
                q, u = kid[g]
                cx = W.unit(bx + u * 0.4)
                knobs(cup(q - cx * 0.4, cx, 13.0, 4.6, 4, 6, False), set(), 1.5)
        side = W.unit(W.np.cross(UP, o))
        for j in range(4):                                  # leafy scales at the foot
            d = W.unit(o * (0.7 if j % 2 else 0.2) + side * (1 if j < 2 else -1) + UP * 0.35)
            f.plate(o * (r0 + 1.0) - UP * 5.0 + d * 7.4, square(UP, d), d, (5.6, 1.3, 6.0), "scale")
    return f.finish(12.0, heart=ROOM)


def nodding_moss():
    """A nodding moss: short starry stems like little pine trees, and from the top of each a bare wire that nods over at the end with a boxy capsule under a pointed hood."""
    f = Figure()
    for k, (a, r0, tall, wire, lean) in enumerate(((0.4, 12.0, 6, 12, 0.10), (1.8, 13.0, 4, 9, 0.30), (3.0, 12.0, 5, 13, 0.14), (4.2, 13.5, 4, 8, 0.36), (5.3, 13.0, 5, 10, 0.24))):
        o = polar(1, a)
        stem = walk(o * r0 - UP * 8.0, lambda t, o=o, lean=lean: UP + o * lean, tall, 5.6)
        stalk(f, stem, lambda t: 2.7, "stem")
        for j, (c, g, L, t) in enumerate(stem):             # stars of stiff narrow leaves
            if j == 0:
                continue
            x, z = frame(g)
            long = 12.5 - 3.0 * t
            for s in range(7):
                v = ring(g, x, z, (s + 0.5 * (j % 2)) * TAU / 7)
                d = W.unit(v + g * (0.38 + 0.5 * t))
                f.plate(c + d * (1.8 + long * 0.28), square(g, d), d, (2.7, 1.1, long * 0.54), "leaf")
                f.plate(c + W.unit(d - g * 0.10) * (1.8 + long * 0.80), square(g, d), d, (1.7, 1.0, long * 0.42), "leaf")
        c, g = tip(stem)
        seta = walk(c, lambda t, o=o, g=g: g * 1.0 + o * (0.05 + 2.6 * max(0.0, t - 0.72) / 0.28) - UP * 1.5 * max(0.0, t - 0.80) / 0.20, wire, 4.6)
        stalk(f, seta, lambda t: 1.4, "wire", False)
        e, h = tip(seta)
        ax = W.unit(h + o * 0.4 - UP * 0.1)
        x, z = frame(ax)
        f.plate(e + ax * 1.0, x, ax, (3.4, 3.4, 1.8), "capsule")
        for i, w in enumerate((5.6, 6.6, 6.2)):             # the box of the capsule
            f.plate(e + ax * (4.0 + 3.9 * i), x, ax, (w, w, 3.7), "capsule")
        for i in range(3):                                  # and its pointed hood, open like a tent
            for s in range(4):
                v = ring(ax, x, z, (s + 0.5) * TAU / 4)
                q = 4.6 * (1 - i / 3.0)
                d = W.unit(ax * 1.0 - v * 0.42)
                f.plate(e + ax * (12.6 + 4.2 * i) + v * (q * 0.72 + 0.7), W.unit(v + ax * 0.42), d, (max(1.4, q * 1.35), 1.1, 4.2), "hood")
        f.plate(e + ax * 26.4, x, ax, (1.2, 1.2, 4.0), "hood")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Liverwort": (liverwort, "flat forking ribbons under a crowd of thin-stalked umbrellas made of nine drooping fingers",
        "A crowd of umbrellas that would keep nobody dry. It has been on land longer than nearly anything, and it is still ankle high. Not here. Each element is its own plant."),
    "LadderLichen": (ladder_lichen, "trumpet goblets on scaly stems, with smaller goblets growing out of their rims",
        "A goblet with goblets on its rim, and goblets on those. It is waiting for rain. Each element is its own plant."),
    "NoddingMoss": (nodding_moss, "starry stems, each with a bare wire that nods over at the end under a hooded capsule",
        "A small green star with a lamp on a wire. The hood comes off when it is ready, and not before. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
