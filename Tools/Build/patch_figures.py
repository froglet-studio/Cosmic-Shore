#!/usr/bin/env python3
"""From the hedge, the beach and the spice jar: blueberries, coconuts under their fronds, star anise and rose hips (FigureFlora).

    python3 Tools/Build/patch_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

None of them needs ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def blueberry():
    """Blueberries: a bunch of round berries, each with a sharp little five-pointed crown at the end, on short red stalks among small oval leaves."""
    f = Figure()
    back = -FACE * 34.0
    twig = [back - X * 70.0 + UP * 84.0, back - X * 30.0 + UP * 66.0, back + X * 6.0 + UP * 44.0, back + X * 26.0 + UP * 8.0, back + X * 36.0 - UP * 30.0]
    P, r = bent(twig, [4.6, 4.2, 3.6, 3.0, 2.2])
    lathe(f, P, r, 6, 2.0, "twig", root=True)
    berries = ((X * 0.0 + UP * 0.0, 30.0), (-X * 54.0 + UP * 22.0 - FACE * 8.0, 23.0), (-X * 40.0 - UP * 32.0 - FACE * 6.0, 22.0), (X * 6.0 - UP * 56.0 - FACE * 8.0, 23.0),
               (X * 54.0 - UP * 22.0 - FACE * 8.0, 24.0), (X * 50.0 + UP * 32.0 - FACE * 14.0, 21.0), (X * 48.0 - UP * 70.0 - FACE * 16.0, 19.0))
    for c, big in berries:
        g = min(P, key=lambda p: float(np.linalg.norm(p - c)))
        ax = W.unit(FACE + X * 0.7 - UP * 0.25) if big > 28 else W.unit(W.unit(c - g) + FACE * 0.9 + X * 0.3 - UP * 0.15)          # the crown looks out at you
        top = c - ax * big * 0.92
        lathe(f, *bent([g, (g + top) / 2, top], [1.9, 1.8, 2.4], 7.0), 4, 1.6, "stalk")
        body = ((-0.92, 0.12), (-0.86, 0.44), (-0.52, 0.86), (0.0, 1.0), (0.46, 0.88), (0.78, 0.60), (0.84, 0.36))
        rind(f, c, ax, [(h * big, w * big) for h, w in body], 18 if big > 28 else 15, "berry", door=-FACE if big > 28 else None, row=7.8)
        u = W.unit(np.cross(ax, UP))
        v = np.cross(ax, u)
        for i in range(5):          # the crown
            a = i * TAU / 5
            o = u * math.cos(a) + v * math.sin(a)
            w = -u * math.sin(a) + v * math.cos(a)
            tip = c + ax * big * 1.12 + o * big * 0.66
            for s in (-1.0, 1.0):
                bar(f, c + ax * big * 0.86 + (o * 0.42 + w * s * 0.20) * big, tip + w * s * 0.8, W.unit(o - ax * 0.4), big * 0.17, 2.2, "crown", fill=1.0)
    for x, a, long in ((1, -1.0, 34.0), (3, 0.2, 38.0), (5, -1.2, 34.0), (7, 0.9, 38.0), (9, 0.6, 36.0)):
        p = P[min(x, len(P) - 1)]
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * 0.1)
        bar(f, p + d * 3.0, p + d * 9.0, FACE, 1.8, 1.6, "stalk")
        blade(f, p + d * 9.0, d, W.unit(FACE + UP * 0.2), long, 10.0, 5, 0.2)
    return f.finish(12.0, heart=ROOM)


def coconut():
    """Coconuts: big three-cornered husks crowded on a thick orange stem at the top of the trunk, each with a little cap, under feathered fronds arching off on both sides."""
    f = Figure()
    back = -FACE * 40.0
    trunk = [back - UP * 96.0, back - UP * 30.0, back + UP * 40.0, back + UP * 66.0]
    P, r = bent(trunk, [13.0, 13.0, 15.0, 19.0], 9.0)
    r = [w * (1.06 if k % 2 else 0.95) for k, w in enumerate(r)]
    lathe(f, P, r, 12, 2.6, "trunk", root=True)
    crown = back + UP * 66.0
    for a, long, fall, out in ((-1.15, 118.0, 1.5, 0.3), (-0.62, 124.0, 1.3, -0.2), (-0.10, 100.0, 0.7, -0.4), (0.62, 124.0, 1.3, -0.2), (1.15, 118.0, 1.5, 0.3)):          # fronds
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * out)
        p = crown + d * 6.0
        n = 13
        for k in range(n):
            q = p + d * long / n
            bar(f, p, q, UP, 3.6 - 0.16 * k, 2.6, "rib")
            side = W.unit(np.cross(d, W.unit(FACE + UP * 0.6)))
            if k > 1:
                for s in (-1.0, 1.0):
                    leaf = W.unit(side * s + d * 0.55 - UP * 0.45)
                    size = 27.0 * math.sin(math.pi * (k + 1.0) / (n + 3.0)) ** 0.7
                    m = q + leaf * size * 0.5
                    bar(f, q, m, np.cross(leaf, d), 3.6, 1.4, "leaf")
                    bar(f, m, m + W.unit(leaf - UP * 0.25) * size * 0.5, np.cross(leaf, d), 2.4, 1.2, "leaf")
            p = q
            d = W.unit(d - UP * fall / n)
    for c, s, lean in ((UP * 0.0, 1.0, 0.0), (-X * 60.0 + UP * 4.0 - FACE * 18.0, 0.86, 0.35), (X * 60.0 + UP * 6.0 - FACE * 18.0, 0.86, -0.35), (-X * 32.0 - UP * 52.0 - FACE * 14.0, 0.76, 0.2), (X * 34.0 - UP * 52.0 - FACE * 14.0, 0.78, -0.2)):
        ax = W.unit(UP + X * lean + FACE * 0.10)
        top = c + ax * 34.0 * s
        lathe(f, *bent([top, (top + crown) / 2 + FACE * 4.0, crown - UP * 6.0 + FACE * 12.0], [3.6, 3.2, 3.6], 8.0), 5, 2.0, "stem")
        body = ((33.0, 5.0), (31.0, 14.0), (22.0, 27.0), (6.0, 34.0), (-10.0, 32.0), (-24.0, 23.0), (-33.0, 12.0), (-38.0, 3.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 21 if s == 1.0 else 18, "husk", lobes=3, deep=0.12, turn=0.62 + lean, door=-FACE if s == 1.0 else None)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(6):          # the cap
            o = u * math.cos(i * TAU / 6) + v * math.sin(i * TAU / 6)
            bar(f, c + ax * 36.0 * s + o * 5.0 * s, c + ax * 32.0 * s + o * 18.0 * s, ax, 8.0 * s, 2.2, "cap")
    return f.finish(12.0, heart=ROOM)


def anise():
    """A star of anise: eight woody boats joined at their points in a flat star, each split along the top with one fat shiny seed lying in it, round the crystal."""
    f = Figure()
    n = W.unit(FACE + X * 0.35 + UP * 0.25)          # the way the star looks
    u = W.unit(np.cross(UP, n))
    v = np.cross(n, u)
    lathe(f, *bent([-n * 25.0, -n * 34.0 - UP * 4.0, -n * 46.0 - UP * 14.0], [4.4, 3.6, 4.4], 8.0), 6, 2.4, "stalk", root=True)
    for i in range(8):          # the boats' heels, meeting in a point behind the crystal
        a = i * TAU / 8 + 0.12
        o = u * math.cos(a) + v * math.sin(a)
        for r0, r1, wide in ((3.0, 11.5, 6.4), (11.5, 20.0, 11.5)):
            p, q = o * r0 - n * (25.0 - 0.60 * r0), o * r1 - n * (25.0 - 0.60 * r1)
            bar(f, p, q, W.unit(np.cross(np.cross(n, o), q - p)), wide, 2.6, "heel")
    for k in range(8):
        a = k * TAU / 8 + 0.12
        o = u * math.cos(a) + v * math.sin(a)
        w = -u * math.sin(a) + v * math.cos(a)
        far = (78.0, 60.0, 74.0, 66.0, 80.0, 54.0, 76.0, 68.0)[k]
        cut = np.linspace(20.0, far, 8)
        full = lambda r: math.sin(math.pi * ((r - 14.0) / (far - 10.0)) ** 0.8) ** 0.6          # how wide and deep the boat is there
        for r0, r1 in zip(cut[:-1], cut[1:]):
            for s in (-1.0, 1.0):
                rows = []
                for r in (r0, r1):
                    b = (13.0, 10.0, 14.5, 11.0, 13.5, 9.0, 14.0, 12.0)[k] * full(r)          # no two boats alike
                    lift = 7.0 * ((r - 20.0) / (far - 20.0)) ** 3          # the tip turns up
                    rows.append([o * r - n * (4.0 + 10.0 * full(r) - lift), o * r + w * s * b * 0.86 - n * (3.0 + 4.0 * full(r) - lift), o * r + w * s * b * 0.72 + n * (3.0 + lift)])
                by_seed = int(abs((r0 + r1) / 2 - 0.52 * far - 3.0) < 13.0)          # behind the seed the boat has no floor, so the seed shows on the dark
                for (p0, p1), (q0, q1) in list(zip(zip(rows[0][:-1], rows[0][1:]), zip(rows[1][:-1], rows[1][1:])))[by_seed:]:          # keel to side, side to lip
                    p, q = (p0 + p1) / 2, (q0 + q1) / 2
                    across = (p1 - p0 + q1 - q0) / 2
                    bar(f, p, q, W.unit(np.cross(across, q - p)), float(np.linalg.norm(across)) * 0.92, 2.2, "boat")
        c = o * (0.52 * far + 3.0) + n * 1.0          # the seed
        lathe(f, [c - o * 13.0, c - o * 5.0, c + o * 5.0, c + o * 13.0], [2.0, 6.0, 6.0, 2.0], 6, 2.4, "seed", 0.98)
    return f.finish(12.0, heart=ROOM)


def rosehip():
    """Rose hips: smooth flasks narrowed at the neck, each with five long dry points at its end, hung on an arching stem set with hooked thorns, and leaves of five toothed leaflets."""
    f = Figure()
    back = -FACE * 22.0
    stem = [back - X * 78.0 - UP * 66.0, back - X * 66.0 - UP * 8.0, back - X * 40.0 + UP * 42.0, back + UP * 72.0, back + X * 48.0 + UP * 74.0, back + X * 88.0 + UP * 52.0]
    P, r = bent(stem, [5.4, 5.0, 4.6, 4.0, 3.2, 2.0], 8.5)
    lathe(f, P, r, 6, 2.2, "stem", root=True)
    for k in range(1, len(P) - 2, 2):          # thorns, hooked back down the stem
        d = W.unit(P[k + 1] - P[k])
        o = W.unit(np.cross(d, FACE)) * (1.0 if k % 4 == 1 else -1.0)
        a, b, c = P[k] + o * 4.0, P[k] + o * 10.0 - d * 2.0, P[k] + o * 14.0 - d * 7.0
        bar(f, a, b, d, 2.0, 5.4, "thorn", fill=1.0)
        bar(f, b, c, d, 1.6, 3.0, "thorn", fill=1.0)
    near = lambda c: min(P, key=lambda p: float(np.linalg.norm(p - c - UP * 40.0)))
    for c, s, lean in ((UP * 0.0, 1.0, 0.0), (X * 54.0 - UP * 2.0 - FACE * 10.0, 0.84, -0.25), (X * 88.0 + UP * 2.0 - FACE * 14.0, 0.66, -0.4), (-X * 40.0 - UP * 22.0 - FACE * 8.0, 0.76, 0.2)):
        ax = W.unit(-UP - X * lean + FACE * 0.25)          # the way it hangs
        top = c - ax * 38.0 * s
        g = near(c)
        lathe(f, *bent([g, (g + top) / 2 + X * 3.0, top], [2.0, 1.8, 2.8], 7.5), 5, 1.6, "stalk")
        body = ((-38.0, 5.0), (-34.0, 11.0), (-24.0, 18.5), (-6.0, 25.0), (10.0, 24.0), (24.0, 17.5), (34.0, 10.0), (42.0, 7.5), (48.0, 9.0))
        rind(f, c, ax, [(h * s, w * s) for h, w in body], 18 if s == 1.0 else 14, "hip", door=-FACE if s == 1.0 else None)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        for i in range(5):          # the five dry points
            o = u * math.cos(i * TAU / 5 + 0.3) + v * math.sin(i * TAU / 5 + 0.3)
            line, wide = bent([c + ax * 48.0 * s + o * 8.0 * s, c + ax * 54.0 * s + o * 15.0 * s, c + ax * 64.0 * s + o * 20.0 * s, c + ax * 74.0 * s + o * 20.0 * s], [7.6, 6.4, 4.2, 1.6], 8.0)
            for p, q, w in zip(line[:-1], line[1:], wide):
                bar(f, p, q, o, w * s, 1.8, "point")
    for i, a, long in ((3, -1.35, 70.0), (12, -0.30, 72.0), (22, 0.45, 66.0)):          # leaves of five leaflets
        p = P[min(i, len(P) - 2)]
        d = W.unit(UP * math.cos(a) + X * math.sin(a) + FACE * 0.15)
        side = W.unit(np.cross(d, FACE))
        for k in range(6):
            bar(f, p + d * (4.0 + long * k / 9), p + d * (4.0 + long * (k + 1) / 9), FACE, 1.8, 1.6, "stalk")
        for h, e in ((0.33, 1.0), (0.33, -1.0), (0.62, 1.0), (0.62, -1.0), (0.66, 0.0)):
            q = p + d * (4.0 + long * h)
            g = W.unit(d + side * e * 1.25)
            blade(f, q + g * 2.5, g, W.unit(FACE + UP * 0.1), 34.0, 10.4, 6, 0.15, wave=0.10)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Blueberry": (blueberry, "a bunch of round berries, each with a sharp little five-pointed crown, among small oval leaves",
        "The blue is dust. Rub it off and the berry underneath is nearly black. Each element is its own plant."),
    "Coconut": (coconut, "big three-cornered husks crowded at the top of the trunk under feathered fronds",
        "It falls in the sea, floats for three months, and starts again on somebody else's beach. Each element is its own plant."),
    "StarAnise": (anise, "a flat star of eight woody boats round the crystal, each split along the top with one fat shiny seed in it",
        "Eight is lucky. Nature usually manages seven and a half. Each element is its own plant."),
    "RoseHip": (rosehip, "smooth flasks each ending in five long dry points, on an arching stem of hooked thorns with leaves of five leaflets",
        "What is left when the rose has finished showing off. The birds think this is the good part. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
