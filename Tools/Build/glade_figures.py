#!/usr/bin/env python3
"""Plants of warm wet glades (FigureFlora).

    python3 Tools/Build/glade_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Bamboo stands in a grove, Heliconia and JugVine live in its shade, Flytrap in the open bog between. Each is one bold shape first.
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


def flytrap():
    """A Venus flytrap: a rosette of winged stalks, each holding up a pair of hinged jaws rimmed with long teeth."""
    f = Figure()
    n = 7
    for k in range(n):
        a = k * TAU / n + 0.10 * math.sin(2.7 * k)
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        high = 0.55 + 0.40 * (k % 2)
        path = walk(o * 9.0 - UP * 7.0, lambda t, o=o, high=high: o + UP * high * (0.5 + t), 6, 5.0)
        strap(f, path, side, lambda t: 3.4 + 5.6 * math.sin(math.pi * min(1.0, t * 0.92)) ** 1.2, lanes=2, thick=1.0, keel=0.22, part="stalk", root=True, fill=0.93)
        c, go, L, _ = path[-1]
        hinge = W.unit(o + UP * (0.35 + 0.5 * high))
        up = square(UP, hinge)
        p = c + go * L / 2 + hinge * 1.0
        for j in range(5):                                 # the hinge, a stout midrib
            f.plate(p + hinge * (2.0 + 4.0 * j), up, hinge, (2.4, 2.0, 3.8), "hinge", False)
        open_ = 0.72 - 0.12 * (k % 3)
        for s in (-1, 1):                                  # two jaws, each half an oval, standing off the hinge
            g = W.unit(up * math.cos(open_) + side * s * math.sin(open_))
            nrm = W.unit(np.cross(hinge, g))
            for i in range(5):
                u = (i - 2) / 2.0
                deep = 12.5 * math.sqrt(max(0.0, 1 - (0.86 * u) ** 2))
                m = 3 if deep > 9 else 2
                at = p + hinge * (10.0 + 4.6 * (i - 2))
                for q in range(m):                         # cupped: each row leans a little further in
                    bend = W.unit(g - side * s * 0.20 * q)
                    f.plate(at + g * (1.6 + deep * (q + 0.5) / m) - side * s * 0.5 * q * q, square(nrm, bend), bend, (4.3, 1.1, deep / m * 0.93), "jaw")
                for d in (-1, 1):                          # the teeth: long, fine, leaning across the gap
                    out = W.unit(g + hinge * (0.62 * u + 0.05 * d) - side * s * 0.62)
                    base = at + hinge * 1.15 * d + g * (deep + 1.9) - side * s * (0.5 * (m - 1) ** 2 + 0.5)
                    f.plate(base + out * 3.2, square(nrm, out), out, (0.9, 0.7, 6.0), "tooth")
    for k in range(4):                                     # new traps, still folded, in the middle
        a = k * W.GOLDEN + 0.5
        o = polar(1, a)
        strap(f, walk(o * 4.6 - UP * 11.5, lambda t, o=o: o * 0.5 - UP * 0.1, 2, 3.0), polar(1, a + math.pi / 2), 2.6, thick=1.0, part="bud", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def heliconia():
    """A heliconia: a zigzag stem hung with great boat-shaped bracts, left and right by turns, over upright paddle leaves."""
    f = Figure()
    face = polar(1, 0.0)                                   # the bracts lie in one plane
    turn = polar(1, math.pi / 2)
    for m, (base, tall, lean, size) in enumerate(((polar(8.6, 0.3), 0.0, 0.10, 1.0), (polar(10.5, 2.5), -10.0, -0.34, 0.82))):
        ax = W.unit(face * math.cos(1.1 * m) + turn * math.sin(1.1 * m))
        nr = W.unit(np.cross(UP, ax))
        at = base - UP * 9.0
        stem = walk(at, lambda t, ax=ax, lean=lean: UP + ax * lean * (0.3 + t), round((46.0 + tall) / 5.6), 5.6)
        for j, (c, go, L, t) in enumerate(stem):
            f.plate(c, square(nr, go), go, (2.6, 2.2, L * 0.93), "stem", j == 0)
        c, go, L, _ = stem[-1]
        p = c + go * L / 2
        for b in range(7):                                 # the zigzag, a bract at every corner
            s = 1 if b % 2 == 0 else -1
            step = (9.4 - 0.55 * b) * size
            g = W.unit(go + ax * s * 0.34)
            f.plate(p + g * step / 2, square(nr, g), g, (2.4 * size, 2.0, step * 0.9), "stem")
            p = p + g * step
            long = (26.0 - 2.7 * b) * size
            w = lambda t, size=size, b=b: (7.8 - 0.55 * b) * size * (1 - t) ** 0.55 + 0.8
            boat = walk(p + ax * s * 1.2, lambda t, ax=ax, s=s: ax * s + UP * (0.10 + 0.62 * t * t + 0.05), 6, long / 6)
            for lane in (-1, 1):                           # a boat: two walls meeting along the keel, open above
                for c2, g2, L2, t2 in boat:
                    hull = W.unit(UP * 0.86 + nr * lane * 0.52)
                    wall = square(hull, g2)
                    f.plate(c2 + wall * w(t2) * 0.5, W.unit(np.cross(g2, wall)), g2, (w(t2) * 0.95, 1.0, L2 * 0.93), "bract")
            f.plate(p + ax * s * long * 0.22 + UP * 5.4 * size, nr, W.unit(UP + ax * s * 0.5), (1.4, 1.2, 5.0 * size), "flower")
    for k in range(4):                                     # paddles: a stalk, then one broad blade with a midrib
        a = k * TAU / 4 + 1.15
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        stalk = walk(o * 10.5 - UP * 9.0, lambda t, o=o: UP + o * 0.22, 5, 5.0)
        strap(f, stalk, side, 2.0, thick=1.8, part="petiole", root=True, fill=0.93)
        c, go, L, _ = stalk[-1]
        strap(f, walk(c + go * L / 2, lambda t, o=o: UP * (1 - 0.7 * t) + o * (0.28 + 0.95 * t * t), 9, 5.4), side,
              lambda t: 15.0 * math.sin(math.pi * min(1.0, 0.10 + 0.88 * t)) ** 0.7, lanes=2, thick=1.0, keel=0.24, part="leaf", fill=0.94)
    return f.finish(12.0, heart=ROOM)


def bamboo():
    """Bamboo: a stand of tall jointed canes, a ring at every joint, and flat sprays of narrow leaves near the top."""
    f = Figure()
    canes = 7
    for k in range(canes):
        a = k * W.GOLDEN + 0.4
        o = polar(1, a)
        base = o * (9.5 + 2.7 * k) - UP * 9.0
        n = 7 + (k * 3) % 4
        thick = 4.2 - 0.18 * k
        path = walk(base, lambda t, o=o: UP + o * (0.03 + 0.30 * t ** 3), n, lambda t: 11.5 - 3.0 * abs(t - 0.45))
        for j, (c, go, L, t) in enumerate(path):
            r = thick * (1 - 0.42 * t)
            x = square(o, go)
            z = W.unit(np.cross(go, x))
            for i in range(3):                             # a hollow cane: three walls
                v = x * math.cos(i * TAU / 3 + 0.5 * j) + z * math.sin(i * TAU / 3 + 0.5 * j)
                f.plate(c + v * r * 0.36, v, go, (r * 1.05, 0.9, L * 0.86), "cane", j == 0 and i == 0)
            top = c + go * L / 2
            f.plate(top, go, x, (r * 1.62, 1.0, r * 1.62), "joint")
            if t < 0.42:
                continue
            for s in ((-1, 1) if t > 0.9 else (1 if j % 2 else -1,)):      # at each high joint a twig, two at the top, each a flat hand of leaves
                b = a + 1.9 * j + (math.pi if s > 0 else 0.0)
                d = polar(1, b)
                tw = W.unit(d + UP * 0.55)
                f.plate(top + tw * (r * 0.7 + 3.2), square(UP, tw), tw, (0.9, 0.8, 6.0), "twig")
                tip = top + tw * (r * 0.7 + 6.2)
                w = polar(1, b + math.pi / 2)
                for q, fan in enumerate((-0.8, 0.0, 0.8)):
                    g = W.unit(d * math.cos(fan) + w * math.sin(fan) - UP * 0.25)
                    g2 = W.unit(g - UP * 0.5)
                    long = 7.0 - 1.2 * abs(fan)
                    f.plate(tip + g * (long / 2 + 0.6), square(UP, g), g, (2.8, 0.7, long), "leaf")
                    f.plate(tip + g * (long + 0.7) + g2 * long * 0.36, square(UP, g2), g2, (1.8, 0.7, long * 0.68), "leaf")
    for k in range(4):                                     # new shoots, still in their sheaths
        a = k * W.GOLDEN * 1.7 + 2.0
        at = polar(12.0 + 4.0 * k, a) - UP * 9.0
        for j in range(3):
            f.plate(at + UP * (2.3 + 4.4 * j), polar(1, a + 0.9 * j), UP, (3.4 - 1.0 * j, 2.4 - 0.7 * j, 4.1), "shoot", j == 0)
    return f.finish(12.0, heart=ROOM)


def jug_vine():
    """A tropical pitcher plant: arching leaves whose tips run on as a cord, each cord holding up a hanging jug with a ribbed rim and a lid."""
    f = Figure()
    n = 5
    for k in range(n):
        a = k * TAU / n + 0.16 * math.sin(3.1 * k)
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        big = (1.12, 0.86, 1.0, 0.80, 0.94)[k]
        leaf = walk(o * 8.4 - UP * 4.0, lambda t, o=o: UP * (1.25 - 2.0 * t) + o * (0.45 + 0.9 * t), 7, 6.0 * big ** 0.5)
        strap(f, leaf, side, lambda t: 11.0 * math.sin(math.pi * min(1.0, 0.16 + 0.80 * t)) ** 0.8, lanes=2, thick=1.0, keel=0.26, part="leaf", root=True, fill=0.93)
        c, go, L, _ = leaf[-1]
        cord = walk(c + go * L / 2, lambda t, o=o: -UP * (0.8 + 0.5 * math.sin(math.pi * t)) + o * math.cos(math.pi * t) * 0.95, 6, 5.0 * big)
        for c, go, L, t in cord:                           # the cord goes out, down and back in under the jug
            f.plate(c, square(side, go), go, (1.3, 1.1, L * 0.94), "cord")
        c, go, L, _ = cord[-1]
        foot = c + go * L / 2 + o * 1.0
        ax = W.unit(UP + o * 0.20)
        x = square(o, ax)
        z = W.unit(np.cross(ax, x))
        prof = ((1.7, 3.6), (3.6, 5.6), (5.6, 6.1), (6.1, 5.0), (5.0, 5.2))
        h = 0.0
        for row, (r1, r2) in enumerate(prof):              # the jug: a round belly, a waist, then the mouth
            step = 4.9 * big
            m = 7 if row else 5
            for i in range(m):
                b = (i + 0.5 * (row % 2)) * TAU / m
                v = x * math.cos(b) + z * math.sin(b)
                r1b, r2b = r1 * big, r2 * big
                g = W.unit(ax * step + v * (r2b - r1b))
                f.plate(foot + ax * (h + step / 2) + v * (r1b + r2b) / 2, square(v, g), g, (TAU * (r1b + r2b) / 2 / m * 0.93, 0.9, step * 0.94), "jug")
            h += step
        for i in range(11):                                # the rim: ribs that roll over the lip, higher at the back
            b = i * TAU / 11
            v = x * math.cos(b) + z * math.sin(b)
            back = 0.5 - 0.5 * math.cos(b)
            g = W.unit(v + ax * (0.10 + 0.55 * back))
            f.plate(foot + ax * (h + 0.9 + 3.2 * back * big) + v * 6.3 * big, square(ax, g), g, (2.2 * big, 1.2, 3.6 * big), "rim")
        root = foot + ax * (h + 4.8 * big) - x * 6.8 * big
        lid = W.unit(x + ax * 0.52)
        strap(f, walk(root, lambda t, lid=lid, ax=ax: lid - ax * 0.35 * t, 4, 3.9 * big), z, lambda t, big=big: 10.5 * big * math.sin(math.pi * min(1.0, 0.24 + 0.66 * t)) ** 0.7, lanes=2, thick=0.9, keel=-0.16, part="lid", fill=0.93)
        for e in (-1, 1):                                  # two fringed wings down the front of the belly
            for q in range(4):
                f.plate(foot + ax * (3.4 + 4.0 * q) * big + W.unit(x + z * e * 0.42) * (5.6 + 1.6 * math.sin(math.pi * (q + 0.8) / 4.6)) * big, z, W.unit(x + z * e * 0.42 + ax * 0.3), (1.5, 0.8, 3.0 * big), "fringe")
    for k in range(3):                                     # a new leaf or two, still rolled
        a = k * W.GOLDEN + 0.9
        strap(f, walk(polar(6.4, a) + UP * 9.0, lambda t: UP + polar(1, a) * 0.15, 3, 4.4), polar(1, a + math.pi / 2), lambda t: 2.8 * (1 - 0.6 * t), thick=1.4, part="leaf", root=False, fill=0.93)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Flytrap": (flytrap, "a rosette of winged stalks, each holding hinged jaws rimmed with teeth",
        "A ring of open jaws on winged stalks, every rim set with long teeth. It counts to two, and then it closes. Each element is its own plant."),
    "Heliconia": (heliconia, "a zigzag stem hung with boat-shaped bracts, left and right by turns",
        "A zigzag stem hung with great boats, left and right by turns, each holding its own small pool of light. Each element is its own plant."),
    "Bamboo": (bamboo, "a stand of tall jointed canes with flat sprays of narrow leaves",
        "A stand of tall jointed canes, a ring at every joint and hands of narrow leaves near the top. It knocks softly when it moves. Each element is its own plant."),
    "JugVine": (jug_vine, "arching leaves whose tips run on as cords, each holding up a hanging jug with a lid",
        "Arching leaves whose tips run on as cords, and at the end of each cord a hanging jug with a ribbed lip and a lid held open. Do not look in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
