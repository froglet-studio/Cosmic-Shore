#!/usr/bin/env python3
"""Four plants grown for what they carry: love-in-a-mist, a sprig of oak, milkweed and a bottle gourd vine (FigureFlora).

    python3 Tools/Build/pod_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All four stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y
is the way the plant grows.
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


def lathe(f, at, ax, profile, sides, part, thick=1.2, fill=0.96):
    """A round hollow body: `profile` is (height along ax, radius) from the bottom up, laid in `sides` staves a storey."""
    x, z = frame(ax)
    for (h0, r0), (h1, r1) in zip(profile, profile[1:]):
        L = math.hypot(h1 - h0, r1 - r0)
        for i in range(sides):
            b = ring(ax, x, z, i * TAU / sides)
            g = W.unit(ax * (h1 - h0) + b * (r1 - r0))
            out = W.unit(b * (h1 - h0) - ax * (r1 - r0))
            r = (r0 + r1) / 2
            f.plate(at + ax * (h0 + h1) / 2 + b * r, out, g, (2 * r * math.tan(math.pi / sides) * fill + 0.4, thick, L * 0.95), part)


def nigella():
    """Love-in-a-mist: a striped balloon with a crown of long horns, sitting in a ruff of forked threads."""
    f = Figure()
    for k, (turn, tall, S) in enumerate(((0.3, 9, 1.15), (2.4, 6, 0.95), (4.4, 4, 0.80))):
        o = polar(1, turn)
        stem = walk(o * (9.8 + 3 * (k == 0)) - UP * 13.0, lambda t, o=o, k=k: UP + o * (0.10 + 0.32 * k) * (1 - 0.6 * t), tall, 5.8)
        stalk(f, stem, lambda t: 2.4 - 0.5 * t, "stem")
        p, g = tip(stem)
        x, z = frame(g)
        lathe(f, p + g * 1.0, g, [(0, 2.2 * S), (4 * S, 7.4 * S), (9.5 * S, 9.6 * S), (15 * S, 8.6 * S), (19.5 * S, 4.6 * S)], 10, "balloon")
        top = p + g * (1.0 + 19.5 * S)
        for i in range(5):                                  # the horns, thrown out at the tips
            b = ring(g, x, z, i * TAU / 5)
            horn = walk(top + b * 3.2 * S, lambda t, b=b, g=g: g * (1.0 - 0.9 * t) + b * (0.25 + 1.2 * t), 4, 4.6 * S)
            stalk(f, horn, lambda t: 1.9 - 0.9 * t, "horn", False)
        for i in range(9):                                  # the mist: threads that fork, and fork again
            b = ring(g, x, z, (i + 0.5) * TAU / 9)
            v = W.unit(W.np.cross(g, b))
            arm = walk(p + b * 1.8, lambda t, b=b, g=g: b * (1.0 - 0.35 * t) + g * (0.05 + 1.1 * t), 4, 5.0 * S)
            stalk(f, arm, lambda t: 1.2, "thread", False)
            for j in (1, 2):
                c, h = arm[j][0], arm[j][1]
                for m in (-1, 1):
                    d = W.unit(h + v * m * 0.85)
                    f.plate(c + d * 3.6 * S, square(g, d), d, (1.0, 1.0, 6.4 * S), "thread")
    return f.finish(12.0, heart=ROOM)


def oak_sprig():
    """A sprig of oak as large as the tree: a crooked bough, deep-lobed leaves, and three fat acorns in scaly cups."""
    f = Figure()
    side, wob = polar(1, 0.5), polar(1, 0.5 + math.pi / 2)
    bough = walk(side * -9.0 + wob * 8.6 - UP * 13.0, lambda t: UP * math.cos(1.75 * t * t) + side * (0.12 + math.sin(1.75 * t * t)) + wob * 0.16 * math.sin(9 * t), 21, 5.8)
    stalk(f, bough, lambda t: 5.2 - 2.8 * t, "bough")

    def acorn(p, S, lean):
        d = W.unit(-UP + lean)
        cord = walk(p, lambda t: d, 2, 5.2)
        stalk(f, cord, lambda t: 1.8, "bough", False)
        e, _ = tip(cord)
        lathe(f, e, d, [(0, 2.0 * S), (3.6 * S, 8.0 * S), (8.4 * S, 10.6 * S), (12.6 * S, 11.4 * S)], 11, "cup", 3.0 * S, 0.80)
        lathe(f, e, d, [(12.0 * S, 9.0 * S), (18.6 * S, 9.4 * S), (25.0 * S, 7.6 * S), (30.0 * S, 3.6 * S)], 9, "nut")
        f.plate(e + d * 33.0 * S, wob, d, (2.0 * S, 2.0 * S, 5.2 * S), "nut")

    for j, S, lean in ((13, 0.92, side * 0.05 - wob * 0.35), (16, 0.72, side * 0.10 + wob * 0.6), (20, 0.95, side * 0.40 - wob * 0.2)):
        acorn(bough[j][0] - UP * 1.6, S, lean)

    def leaf(p, d, up, S):
        """Lobed: round fingers in pairs with bays between them."""
        s = W.unit(W.np.cross(up, d))
        rib = walk(p, lambda t: d - up * 0.5 * t * t, 8, 5.0 * S)
        stalk(f, rib, lambda t: 1.7, "rib", False)
        for i, (c, g, L, t) in enumerate(rib):
            if i in (2, 4, 6):
                w = (9.0, 11.5, 8.0)[i // 2 - 1] * S
                for m in (-1, 1):
                    a = W.unit(s * m + g * 0.62)
                    n = W.unit(up + s * m * 0.18)
                    f.plate(c + a * (1.0 + w * 0.30), n, a, (8.4 * S, 1.2, w * 0.58), "leaf")
                    f.plate(c + a * (1.0 + w * 0.80), n, a, (8.0 * S, 1.2, w * 0.40), "leaf")
        e, g = tip(rib)
        f.plate(e + g * 3.0 * S, up, g, (7.6 * S, 1.2, 6.4 * S), "leaf")

    for j, d, S in ((7, -side * 0.9 + UP * 0.45 + wob * 0.3, 1.0), (10, UP * 0.8 + wob * 0.9, 1.0), (12, UP * 0.7 - wob * 1.0, 0.95),
                    (15, UP * 0.8 + side * 0.3 + wob * 0.55, 0.95), (18, UP * 0.35 + side * 0.9 - wob * 0.5, 0.9)):
        d = W.unit(d)
        up = W.unit(UP + side * 0.25 - d * float(W.np.dot(UP + side * 0.25, d)))
        leaf(bough[j][0] + d * 2.4, d, up, S)
    return f.finish(12.0, heart=ROOM)


def milkweed():
    """Milkweed in autumn: two warty boats of pods split open, and a stream of seeds leaving one of them, each on its own parachute."""
    f = Figure()

    def pod(at, ax, face, S):
        """A boat: `ax` is its length, `face` the open side."""
        v = W.unit(W.np.cross(ax, face))
        n = 8
        for j in range(n):
            t = (j + 0.5) / n
            r = 8.6 * S * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.8 * (1.12 - 0.35 * t)
            bend = -face * (6.0 * S * (2 * t - 1) ** 2 - 3.0 * S) * -1
            c = at + ax * 36.0 * S * t + bend
            for i in range(6):                              # staves round the back, open toward `face`
                a = (i - 2.5) * 0.74
                b = -face * math.cos(a) + v * math.sin(a)
                f.plate(c + b * r, b, ax, (r * 0.78, 1.4, 36.0 * S / n * 0.95), "shell")
                if (i + j) % 2 and 0 < i < 5:               # warts
                    f.plate(c + b * (r + 1.8 * S), v, b, (1.5, 1.5, 3.0 * S), "wart")
        for j in range(5):                                  # seeds still packed in rows like scales
            t = 0.20 + 0.13 * j
            for m in (-1, 1):
                f.plate(at + ax * 36.0 * S * t - face * 0.6 * S + v * m * 2.5 * S, face, W.unit(ax + v * m * 0.3), (4.2 * S, 1.2, 5.0 * S), "seed")

    def flyer(p, d, S):
        """A seed under its spread of silk."""
        x, z = frame(d)
        f.plate(p, x, d, (3.4 * S, 1.2, 5.2 * S), "seed")
        for i in range(8):
            b = ring(d, x, z, i * TAU / 8)
            g = W.unit(d * 0.75 + b)
            f.plate(p + d * 2.6 * S + g * 5.4 * S, square(d, g), g, (0.9, 0.9, 10.0 * S), "silk")
            h = W.unit(d * 0.1 + b)
            f.plate(p + d * 2.6 * S + g * 10.4 * S + h * 2.4 * S, square(d, h), h, (0.9, 0.9, 4.6 * S), "silk")

    foot = polar(12.4, 0.4) - UP * 13.0
    stem = walk(foot, lambda t: UP + polar(1, 0.4) * 0.12, 11, 5.8)
    stalk(f, stem, lambda t: 3.6 - 1.2 * t, "stem")
    for j in (2, 4):                                        # broad leaves in pairs
        for m in (0, 1):
            o = polar(1, 0.9 + j * 0.8 + m * math.pi)
            v = W.unit(W.np.cross(UP, o))
            for i, (c, g, L, t) in enumerate(walk(stem[j][0] + o * 2.0, lambda t, o=o: o + UP * (0.6 - 0.9 * t), 5, 5.4)):
                f.plate(c, W.unit(W.np.cross(v, g)), g, (9.0 * math.sin(math.pi * (0.14 + 0.78 * t)) + 0.5, 1.2, L * 0.94), "leaf")
    for j, turn, S in ((7, 0.2, 1.0), (10, 3.2, 0.92)):
        o = polar(1, turn)
        arm = walk(stem[j][0] + o * 1.6, lambda t, o=o: o * (1 - 0.4 * t) + UP * (0.2 + 0.6 * t), 3, 5.4)
        stalk(f, arm, lambda t: 2.0, "stem", False)
        p, g = tip(arm)
        ax = W.unit(UP + o * 0.55)
        face = W.unit(W.np.cross(ax, W.np.cross(polar(1, turn + 1.2), ax)))
        pod(p, ax, face, S)
        if j == 10:                                         # the ones that are leaving
            q = p + ax * 20.0 * S + face * 6.0
            for i, s in enumerate((0.8, 0.95, 1.1)):
                line = walk(q, lambda t, i=i, face=face: face + UP * (0.25 + 0.25 * i) + polar(1, turn + 1.2 + (i - 1) * 1.1) * 0.9, 3 + i, 5.2)
                stalk(f, line, lambda t: 0.9, "silk", False)
                e, h = tip(line)
                flyer(e, W.unit(h + UP * 0.8), s)
    return f.finish(12.0, heart=ROOM)


def bottle_gourd():
    """A bottle gourd: a vine over a bent arch of its own making, and hanging from it gourds with a waist, big belly below, small one above."""
    f = Figure()
    side = polar(1, 0.4)
    lean = lambda t: 2.35 * max(0.0, (t - 0.22) / 0.78) ** 1.1
    vine = walk(side * -10.0 + polar(1, 0.4 + math.pi / 2) * 9.0 - UP * 13.0, lambda t: UP * math.cos(lean(t)) + side * (0.10 + math.sin(lean(t))), 30, 5.8)
    wob = polar(1, 0.4 + math.pi / 2)
    stalk(f, vine, lambda t: 3.4 - 1.2 * t, "vine")

    def gourd(p, S, drop):
        cord = walk(p, lambda t: -UP + wob * 0.12, drop, 5.0)
        stalk(f, cord, lambda t: 1.5, "vine", False)
        e, _ = tip(cord)
        d = -UP
        lathe(f, e, d, [(0, 1.2 * S), (3.4 * S, 4.6 * S), (8.0 * S, 5.4 * S), (12.0 * S, 3.4 * S), (15.6 * S, 5.2 * S), (21.0 * S, 9.4 * S), (28.0 * S, 10.2 * S), (34.0 * S, 7.0 * S), (37.0 * S, 1.8 * S)], 9, "gourd")

    for j, S, drop in ((14, 0.92, 1), (19, 0.78, 3), (24, 0.92, 1)):
        gourd(vine[j][0] - UP * 1.6, S, drop)
    for i, j in enumerate((4, 7, 10, 12, 16, 21, 26, 28)):   # round leaves standing on short stalks
        c, g = vine[j][0], vine[j][1]
        o = W.unit(wob * (1 if i % 2 else -1) + UP * 0.75)
        post = walk(c + o * 1.8, lambda t, o=o: o, 2, 4.4)
        stalk(f, post, lambda t: 1.4, "vine", False)
        p, _ = tip(post)
        n = W.unit(UP * 0.9 + wob * (0.5 if i % 2 else -0.5))
        x, z = square(g, n), None
        z = W.unit(W.np.cross(n, x))
        for q in range(7):
            b = x * math.cos(q * TAU / 7) + z * math.sin(q * TAU / 7)
            h = W.unit(b - n * 0.15)
            f.plate(p + n * 0.6 + h * 5.4, W.unit(n + b * 0.15), h, (6.8, 1.2, 9.2), "leaf")
    for j in (8, 16, 26):                                   # tendrils
        c, g = vine[j][0], vine[j][1]
        curl = walk(c + UP * 1.6, lambda t: UP * math.cos(1.0 + 7.0 * t) + side * math.sin(1.0 + 7.0 * t) + wob * 0.35, 7, 3.4)
        stalk(f, curl, lambda t: 0.9, "vine", False)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Nigella": (nigella, "a horned balloon sitting in a ruff of forked threads",
        "It keeps the mist to itself and lets the horns do the talking. Each element is its own plant."),
    "OakSprig": (oak_sprig, "a crooked bough with deep-lobed leaves and three fat acorns in scaly cups",
        "Any one of these could have been a forest. They are thinking it over. Each element is its own plant."),
    "Milkweed": (milkweed, "two warty split pods, and seeds leaving on parachutes",
        "Three have left already. The rest are waiting to hear back from them. Each element is its own plant."),
    "BottleGourd": (bottle_gourd, "an arching vine hung with gourds that have a waist",
        "It has spent all summer making three bottles and has nothing to put in them. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
