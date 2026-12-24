#!/usr/bin/env python3
"""Plants with one stark shape (FigureFlora).

    python3 Tools/Build/stark_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

PricklyPear and JoshuaTree stand on dry ground, TitanArum in deep shade, SeaLily on the floor of deep water. Each is known from its outline alone.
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


def prickly_pear():
    """A prickly pear: flat oval pads standing on each other's rims, thorned all over, with fruit along the top edges."""
    f = Figure()
    fruit = []

    def pad(foot, up, face, long, depth, turn, root):
        """One pad: courses of plates making an oval, two pads on its rim, thorns off its faces."""
        side = W.unit(np.cross(up, face))
        rows = 5 if long > 15 else 4
        for j in range(rows):
            u = (j + 0.5) / rows
            half = long * 0.42 * math.sin(math.pi * (0.10 + 0.82 * u)) ** 0.62
            n = 3 if half > 4.6 else 2
            for i in range(n):
                m = (i - (n - 1) / 2) * 2 * half / n
                f.plate(foot + up * long * u + side * m, face, up, (2 * half / n * 0.93, 2.0, long / rows * 0.93), "pad", root and j == 0)
                if (i + j) % 2 == 0:                       # a pair of thorns, one a face
                    for s in (-1, 1):
                        g = W.unit(face * s + up * 0.35)
                        f.plate(foot + up * long * u + side * m + g * 3.4, square(up, g), g, (0.6, 0.6, 4.0), "thorn")
        tip = foot + up * long
        if depth == 0:
            for q in (-0.5, 0.0, 0.5):
                fruit.append((tip + side * q * long * 0.5 - up * abs(q) * long * 0.24, W.unit(up + side * q * 1.3), face))
            return
        for s in (-1, 1):
            lean = 0.62 if s > 0 else 0.50
            g = W.unit(up * math.cos(lean) + side * s * math.sin(lean))
            yaw = turn * s
            nf = W.unit(square(face, g) * math.cos(yaw) + np.cross(g, square(face, g)) * math.sin(yaw))
            pad(tip + side * s * long * 0.24 - up * long * 0.10 + g * 1.4, g, nf, long * (0.84 if s > 0 else 0.76), depth - 1, turn * 0.8, False)

    for k in range(3):
        a = k * TAU / 3 + 0.4
        o = polar(1, a)
        pad(o * 8.6 - UP * 6.0, W.unit(UP + o * 0.42), polar(1, a + 0.35 * (k - 1)), 18.0 - 1.4 * k, 2 if k < 2 else 1, 0.75, True)
    for at, go, face in fruit:
        f.plate(at + go * 2.6, square(face, go), go, (2.8, 2.6, 3.8), "fruit")
        f.plate(at + go * 5.2, square(face, go), go, (3.6, 3.4, 0.9), "crown")
    return f.finish(12.0, heart=ROOM)


def titan_arum():
    """A titan arum: one great pleated skirt, folded out at the rim, and a spike twice its height standing in it."""
    f = Figure()
    n = 14
    rings = ((9.4, 10.0, 7.0), (10.0, 13.2, 7.4), (13.2, 18.6, 7.8), (18.6, 25.8, 7.4))
    y = -5.0
    for row, (r1, r2, L) in enumerate(rings):              # the skirt: pleats, each a stave of its own
        rise = math.sqrt(max(1.0, L * L - (r2 - r1) ** 2))
        for i in range(n):
            a = (i + 0.0) * TAU / n
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            g = W.unit(o * (r2 - r1) + UP * rise)
            fold = 0.30 if i % 2 else -0.30                # every other stave turned the other way: a pleat
            r = (r1 + r2) / 2 + (0.5 if i % 2 else -0.5)
            f.plate(o * r + UP * (y + rise / 2), W.unit(square(o, g) + side * fold), g, (TAU * r / n * 0.90, 0.9, L * 0.90), "skirt", row == 0 and i % 2 == 0)
        y += rise
    for i in range(n):                                     # the rim: points that turn out and down
        a = i * TAU / n
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 26.8 + UP * (y + 0.2), lambda t, o=o: o - UP * (0.1 + 1.1 * t), 3, 3.4), side, lambda t: 10.0 * (1 - 0.75 * t), thick=0.9, part="rim", fill=0.93)
    h = 11.0
    for j in range(10):                                    # the spike: rings of slabs, fat in the middle, blunt at the tip
        t = (j + 0.5) / 10
        r = 5.0 * math.sin(math.pi * (0.24 + 0.68 * t)) ** 0.8
        m = 5
        for i in range(m):
            v = polar(1, (i + 0.5 * (j % 2)) * TAU / m)
            f.plate(UP * (h + 3.0) + v * r * 0.92, v, UP, (TAU * r / m * 0.90, 1.4, 5.7), "spike")
        h += 6.1
    f.plate(UP * (h + 1.0), UP, polar(1, 0.0), (4.0, 1.8, 4.0), "spike")
    for k in range(5):                                     # the sheath leaves at its foot
        a = k * W.GOLDEN + 0.7
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        strap(f, walk(o * 9.0 - UP * 9.0, lambda t, o=o: UP * (0.75 - 0.9 * t) + o * 0.9, 4, 4.6), side, lambda t: 7.6 * (1 - 0.72 * t), lanes=2, thick=1.0, keel=0.3, part="leaf", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def sea_lily():
    """A sea lily: a jointed stalk with whorls of short hooks, and a crown of ten feathered arms opening like a hand."""
    f = Figure()
    bend = polar(1, 0.6)
    stalk = walk(polar(7.6, 0.6) - UP * 8.0, lambda t: UP + bend * (0.34 * math.sin(3.6 * t)), 15, 4.6)
    for j, (c, go, L, t) in enumerate(stalk):
        x = square(polar(1, 0.8 * j), go)
        f.plate(c, x, go, (2.0, 2.0, L * 0.80), "stalk", j == 0)
        f.plate(c + go * L * 0.46, go, x, (3.6, 0.9, 3.6), "joint")
        if j % 4 == 2 and j < 12:                          # a whorl of hooks
            for i in range(5):
                v = W.unit(square(polar(1, i * TAU / 5 + j), go))
                strap(f, walk(c + v * 2.4, lambda t, v=v: v + UP * (0.55 - 1.7 * t), 3, 3.2), W.unit(np.cross(v, UP)), lambda t: 1.2 - 0.6 * t, thick=0.8, part="hook", fill=0.93)
    c, go, L, _ = stalk[-1]
    top = c + go * L * 0.5
    ax = W.unit(go + UP)
    x = square(polar(1, 0.6), ax)
    z = W.unit(np.cross(ax, x))
    for i in range(5):                                     # the cup
        v = x * math.cos(i * TAU / 5) + z * math.sin(i * TAU / 5)
        g = W.unit(ax + v * 0.6)
        f.plate(top + ax * 3.2 + v * 3.2, square(v, g), g, (3.6, 1.4, 5.6), "cup")
    for i in range(10):                                    # the arms: out, up and curling in at the tip, a comb down each side
        b = i * TAU / 10
        v = x * math.cos(b) + z * math.sin(b)
        w = W.unit(np.cross(ax, v))
        out = 1.05 if i % 2 else 0.62
        arm = walk(top + ax * 5.6 + v * 5.4, lambda t, v=v, out=out: ax * (0.55 + 1.0 * t) + v * out * math.cos(2.5 * t ** 1.2), 10, 4.7)
        for j, (c, g, L, t) in enumerate(arm):
            nrm = square(v, g)
            f.plate(c, nrm, g, (1.7 - 0.8 * t, 1.5 - 0.6 * t, L * 0.93), "arm")
            if j == 0:
                continue
            long = 7.2 * math.sin(math.pi * min(1.0, 0.22 + 0.72 * t)) ** 0.8
            for s in (-1, 1):
                p = W.unit(w * s + g * 0.75 + nrm * -0.25)
                f.plate(c + p * (long / 2 + 1.0), square(nrm, p), p, (1.5, 0.6, long * 0.94), "comb")
    for k in range(5):                                     # the holdfast
        a = k * TAU / 5 + 0.2
        o = polar(1, a)
        strap(f, walk(o * 7.0 - UP * 9.4, lambda t, o=o: o - UP * (0.25 + 0.5 * t), 3, 4.0), polar(1, a + math.pi / 2), lambda t: 2.4 - 1.4 * t, thick=1.4, part="root", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


def joshua_tree():
    """A Joshua tree: shaggy crooked limbs that fork at odd angles, each ending in a round burst of daggers."""
    f = Figure()

    def limb(p, go, thick, long, depth, k, root):
        """A crooked length of trunk, shingled with dead leaves, then a fork or a burst."""
        n = max(2, round(long / 5.2))
        for j in range(n):
            bent = W.unit(go + polar(0.20, 2.4 * k + 1.9 * j) + UP * 0.10)
            c = p + bent * 2.6
            x = square(polar(1, 0.9 * j + k), bent)
            z = W.unit(np.cross(bent, x))
            for i in range(3):
                v = x * math.cos(i * TAU / 3) + z * math.sin(i * TAU / 3)
                f.plate(c + v * thick * 0.42, v, bent, (thick * 0.98, 1.1, 4.8), "bark", root and j == 0 and i == 0)
            p = p + bent * 5.2
            go = bent
        if depth == 0:
            for ring, (m, tilt, L) in enumerate(((5, 0.45, 10.0), (8, 1.05, 10.6), (9, 1.62, 10.0), (7, 2.15, 8.0))):
                x = square(polar(1, k), go)
                z = W.unit(np.cross(go, x))
                for i in range(m):
                    b = (i + 0.5 * (ring % 2)) * TAU / m
                    v = x * math.cos(b) + z * math.sin(b)
                    d = W.unit(go * math.cos(tilt) + v * math.sin(tilt))
                    at = p + go * (1.2 - 0.6 * ring)
                    f.plate(at + d * (2.8 + L * 0.31), square(go, d), d, (1.8, 0.8, L * 0.60), "dagger")
                    f.plate(at + d * (2.8 + L * 0.78), square(go, d), d, (1.0, 0.7, L * 0.33), "dagger")
            return
        a = 2.4 * k + 0.7
        for s in range(2 if depth < 2 else 3):
            v = polar(1, a + s * TAU / (2 if depth < 2 else 3) + 0.5 * math.sin(3.0 * k + s))
            up = 0.55 + 0.45 * ((s + k) % 2)
            limb(p + v * 1.4, W.unit(go * 0.35 + UP * up + v * 0.95), thick * 0.78, long * (0.62 + 0.14 * ((s * 2 + k) % 3)), depth - 1, k * 2 + s + 1, False)

    limb(polar(7.8, 0.3) - UP * 9.0, W.unit(UP + polar(1, 3.4) * 0.16), 5.6, 27.0, 2, 0, True)
    for k in range(9):                                     # a skirt of dry grass
        a = k * W.GOLDEN + 1.0
        o = polar(1, a)
        strap(f, walk(o * (9.4 + 0.5 * k) - UP * 10.0, lambda t, o=o: UP * (1 - 1.1 * t) + o * 0.55, 3, 3.6), polar(1, a + math.pi / 2), lambda t: 1.7 * (1 - 0.7 * t), thick=0.7, part="grass", root=True, fill=0.93)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "PricklyPear": (prickly_pear, "flat oval pads standing on each other's rims, thorned, with fruit along the top",
        "Flat oval pads standing on each other's rims, thorned on both faces, with fruit along the top. The fruit is not a trap. The rest is. Each element is its own plant."),
    "TitanArum": (titan_arum, "one great pleated skirt with a spike twice its height standing in it",
        "One great pleated skirt and a spike standing up in it. It opens once in a very long while, and everything within a hundred units knows. Each element is its own plant."),
    "SeaLily": (sea_lily, "a jointed stalk and a crown of ten feathered arms",
        "A jointed stalk and a crown of ten feathered arms, open like a hand that is waiting to be given something. Each element is its own plant."),
    "JoshuaTree": (joshua_tree, "shaggy crooked limbs that fork at odd angles, each ending in a burst of daggers",
        "Shaggy crooked limbs that fork as if each had argued with the last, every one ending in a burst of daggers. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
