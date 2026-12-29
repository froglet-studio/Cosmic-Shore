#!/usr/bin/env python3
"""Four plants known by how they hold what they carry: ropes, a crown, runners and stars (FigureFlora).

    python3 Tools/Build/rope_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Amaranth and CrownImperial stand on open ground, Strawberry creeps over any floor, Stapelia sits on sand and rock. Written into the game by
author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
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
from wild_figures import ROOM, UP, strap, walk
import world as W


def amaranth():
    """Love-lies-bleeding: one stout leafy stem, and from the top of it long soft ropes of tiny flowers that arch out and hang to the ground."""
    f = Figure()
    o0 = polar(1, 0.4)
    stem = walk(o0 * 10.0 - UP * 7.0, lambda t: UP + o0 * (0.10 - 0.34 * t), 10, 7.4)
    stalk(f, stem, lambda t: 5.4 - 1.8 * t)

    def rope(at, o, up, long, w):
        n = max(6, int(long / 4.6))
        path = walk(at, lambda t, o=o, u=up: o * (1.0 - 1.02 * min(1.0, 1.5 * t)) + UP * (u - (u + 1.25) * min(1.0, 1.9 * t)), n, long / n)
        for j, (c, g, L, t) in enumerate(path):
            x, z = frame(g)
            r = w * (0.62 + 0.55 * math.sin(math.pi * (0.10 + 0.72 * t))) * (0.72 if j == n - 1 else 1.0)
            f.plate(c, x, g, (r * 0.9, r * 0.9, L), "rope")
            for i in range(5):                              # tufts round it, lapped like shingles
                v = ring(g, x, z, (i + 0.5 * (j % 2)) * TAU / 5)
                e = W.unit(v * 0.75 + g * 0.9)
                f.plate(c + v * r * 0.72, square(v, e), e, (r * 0.92, 1.4, L * 0.86), "tuft")

    top, _ = tip(stem)
    for k, (turn, up, long, w) in enumerate(((0.0, 1.3, 74.0, 5.2), (1.35, 0.9, 58.0, 4.6), (2.6, 1.2, 68.0, 5.0), (3.8, 0.8, 50.0, 4.4), (5.05, 1.1, 62.0, 4.8))):
        o = polar(1, 0.4 + turn)
        rope(top + o * 1.6, o, up, long, w)
    for j, turn in ((2, 1.1), (4, 3.4), (5, 5.3), (7, 2.2)):         # broad leaves on long stalks
        c, g, L, t = stem[j]
        o = polar(1, 0.4 + turn)
        up = walk(c + o * 2.0, lambda s, o=o: o + UP * 0.55, 2, 4.0)
        stalk(f, up, lambda s: 1.8, "stem", False)
        leaf = walk(tip(up)[0], lambda s, o=o: o + UP * (0.45 - 1.15 * s), 6, 4.0)
        strap(f, leaf, polar(1, 0.4 + turn + math.pi / 2), lambda s: 13.0 * math.sin(math.pi * (0.14 + 0.78 * s)), lanes=2, thick=0.9, keel=0.24, part="leaf", fill=0.96)
    return f.finish(12.0, heart=ROOM)


def crown_imperial():
    """A crown imperial: a tall bare stem with a ring of great bells hanging under it, a tuft of narrow leaves standing up over the ring, and a skirt of leaves at the foot."""
    f = Figure()

    def crown(at, g, size, bells):
        x, z = frame(g)
        for i in range(bells):
            b = i * TAU / bells + 0.2
            v = ring(g, x, z, b)
            arch = walk(at, lambda t, v=v, g=g: v + g * (0.75 - 2.2 * t), 5, size * 0.235)
            stalk(f, arch, lambda t: 1.9, "hook", False)
            top, _ = tip(arch)
            ax = W.unit(v * 0.30 - g)
            p, q = frame(ax)
            f.plate(top + ax * 0.4, p, ax, (3.8, 3.8, 2.0), "cap")
            for m in range(6):                              # the bell: six petals that bulge, then turn out at the lip
                u, side = ring(ax, p, q, m * TAU / 6), ring(ax, p, q, m * TAU / 6 + TAU / 4)
                pet = walk(top + ax * 1.2 + u * 1.4, lambda t, u=u, ax=ax: ax + u * (0.72 - 1.15 * t if t < 0.7 else 0.50), 5, size * 0.22)
                strap(f, pet, side, lambda t: size * 0.29 * math.sin(math.pi * (0.24 + 0.50 * t)) ** 0.7, thick=0.9, part="bell", fill=0.96)
            f.plate(top + ax * size * 0.72, p, ax, (1.3, 1.3, size * 0.98), "clapper")
            f.plate(top + ax * size * 1.27, p, ax, (2.7, 2.7, 2.0), "knob")
        for i in range(11):                                 # the tuft, over the bells
            v = ring(g, x, z, i * W.GOLDEN)
            lean = 0.28 + 0.85 * (i / 10)
            leaf = walk(at + g * 2.0 + v * 1.2, lambda t, v=v, q=lean: g + v * q * (0.5 + 0.9 * t), 5, size * 0.33)
            strap(f, leaf, W.unit(W.np.cross(g, v)), lambda t: 3.7 * math.sin(math.pi * (0.24 + 0.68 * t)), thick=0.9, part="tuft", fill=0.95)

    for k, (a, tall, size, bells) in enumerate(((0.5, 80.0, 19.0, 5), (3.6, 50.0, 16.0, 5))):
        o = polar(1, a)
        stem = walk(o * 10.0 - UP * 7.0, lambda t, o=o: UP + o * (0.62 - 0.55 * t), 9, tall / 9)
        stalk(f, stem, lambda t: 4.0 - 1.0 * t)
        at, g = tip(stem)
        crown(at, g, size, bells)
        for j in range(1, 4):                               # leaves in turns up the lower stem
            c, h, L, t = stem[j]
            for m in range(3):
                v = polar(1, a + m * TAU / 3 + 0.7 * j)
                if float(W.np.dot(v, o)) < -0.55:
                    continue                                # none over the crystal
                leaf = walk(c + v * 1.8, lambda s, v=v: v + UP * (0.9 - 1.5 * s), 5, 4.0)
                strap(f, leaf, W.unit(W.np.cross(UP, v)), lambda s: 4.4 * math.sin(math.pi * (0.22 + 0.70 * s)), thick=0.9, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def strawberry():
    """A wild strawberry: three toothed leaves to a stalk, berries bowed down under their caps with every seed showing, and runners that arch away to start again."""
    f = Figure()

    def trefoil(at, g, o, size):
        face = W.unit(UP + o * 0.45)
        e0 = square(o, face)
        s0 = W.unit(W.np.cross(face, e0))
        for q in (-1.25, 0.0, 1.25):
            e, s = W.unit(e0 * math.cos(q) + s0 * math.sin(q)), W.unit(s0 * math.cos(q) - e0 * math.sin(q))
            leaf = walk(at + e * 1.0, lambda t, e=e: e + face * (0.30 - 0.62 * t), 4, size * 0.25)
            strap(f, leaf, s, lambda t: size * 0.78 * math.sin(math.pi * (0.20 + 0.62 * t)), lanes=2, thick=0.9, keel=0.24, part="leaf", fill=0.95)
            for j, (c, h, L, t) in enumerate(leaf):         # teeth
                for m in (-1, 1):
                    d = W.unit(s * m + h * 0.9)
                    f.plate(c + s * m * size * 0.40 * math.sin(math.pi * (0.20 + 0.62 * t)) + d * 1.0, square(face, d), d, (1.9, 0.8, 2.6), "tooth")

    def berry(at, r):
        ax = -UP
        x, z = frame(ax)
        rows = ((0.62, 0.05), (1.0, 0.42), (0.92, 0.86), (0.62, 1.28), (0.28, 1.62))
        n = 10
        for j, ((w0, y0), (w1, y1)) in enumerate(zip(rows, rows[1:])):
            for i in range(n):
                v = ring(ax, x, z, (i + 0.5 * (j % 2)) * TAU / n)
                p, q = at + ax * r * y0 + v * r * w0, at + ax * r * y1 + v * r * w1
                e = W.unit(q - p)
                f.plate((p + q) / 2, square(v, e), e, (TAU * r * (w0 + w1) / 2 / n * 0.92, 1.6, float(W.np.linalg.norm(q - p)) * 0.94), "berry")
                f.plate((p + q) / 2 + square(v, e) * 1.3, square(v, e), e, (1.3, 1.0, 2.6), "seed")
        f.plate(at + ax * r * 1.66, x, ax, (r * 0.36, r * 0.36, r * 0.22), "berry")
        for i in range(7):                                  # the cap, turned back
            v = ring(ax, x, z, i * TAU / 7)
            d = W.unit(v + UP * 0.35)
            f.plate(at + UP * 0.8 + d * r * 0.52, square(UP, d), d, (r * 0.36, 0.9, r * 0.92), "cap")

    def flower(at, ax, r):
        x, z = frame(ax)
        for i in range(5):
            v = ring(ax, x, z, i * TAU / 5)
            pet = walk(at + v * r * 0.22, lambda t, v=v: v + ax * (0.45 - 0.5 * t), 4, r * 0.24)
            strap(f, pet, ring(ax, x, z, i * TAU / 5 + TAU / 4), lambda t: r * 0.98 * math.sin(math.pi * (0.16 + 0.62 * t)), lanes=2, thick=0.9, keel=0.12, part="petal", fill=0.96)
        f.plate(at + ax * 1.4, x, ax, (r * 0.34, r * 0.34, 2.6), "eye")

    def plant(mid, r, leaves, turn, tall):
        for i in range(leaves):
            a = turn + i * TAU / leaves
            o = polar(1, a)
            t0 = tall * (1.0 if i % 2 else 0.74)
            path = walk(mid + o * r, lambda t, o=o: UP * (1.0 - 0.35 * t) + o * (0.55 + 0.35 * t), 4, t0 / 4)
            stalk(f, path, lambda t: 2.0)
            at, g = tip(path)
            trefoil(at, g, o, tall * 0.46)

    plant(UP * -6.0, 10.4, 3, 0.0, 44.0)
    for k in range(3):                                      # two berries and a flower, on bowed stalks between the leaves
        a = math.pi / 3 + k * TAU / 3
        o = polar(1, a)
        tall = (74.0, 60.0, 40.0)[k]
        path = walk(o * 10.2 - UP * 6.0, lambda t, o=o: UP * (1.35 - 1.75 * t ** 2.2) + o * (0.30 + 0.60 * t), 9, tall / 9)
        stalk(f, path, lambda t: 2.2 - 0.6 * t)
        at, g = tip(path)
        if k == 2:
            flower(at + g * 1.2, W.unit(o + UP * 0.5), 14.0)
        else:
            berry(at - UP * 1.6, (14.0, 12.0)[k])
    for k in range(1):                                      # a runner: two hoops to a daughter plant
        a = 2.09
        o = polar(1, a)
        run = walk(o * 12.0 - UP * 4.0, lambda t, o=o: o + UP * (1.1 * math.cos(TAU * t * 1.0) if t < 0.5 else 1.1 * math.cos(TAU * t)) * 0.9, 10, 4.2)
        stalk(f, run, lambda t: 1.7, "runner")
        at, _ = tip(run)
        plant(W.np.array([at[0], -6.0, at[2]]) + o * 4.0, 2.4, 3, a, 15.0)
    return f.finish(12.0, heart=ROOM)


def stapelia():
    """A starfish flower: a clump of square, toothed, leafless fingers, and lying among them great flat five-pointed stars ruled across with fine ridges."""
    f = Figure()
    for k in range(7):                                      # the fingers: four edges and teeth on each
        a = 0.2 + k * TAU / 7
        o = polar(1, a)
        tall = (34.0, 22.0, 28.0)[k % 3]
        path = walk(o * 10.4 - UP * 7.0, lambda t, o=o: UP * (0.75 + 0.5 * t) + o * (0.50 - 0.45 * t), 6, tall / 6)
        for j, (c, g, L, t) in enumerate(path):
            x, z = frame(g)
            w = 5.4 * math.sin(math.pi * (0.24 + 0.52 * t)) ** 0.5 * (0.7 if j == 5 else 1.0)
            f.plate(c, x, g, (w, w, L * 0.96), "finger", j == 0)
            for i in range(4):
                v = ring(g, x, z, i * TAU / 4 + TAU / 8)
                d = W.unit(v + g * 0.55)
                f.plate(c + v * w * 0.80 + d * 1.2, square(g, d), d, (1.4, 1.2, 3.0), "tooth")

    def star(at, ax, r, turn):
        x, z = frame(ax)
        for i in range(5):
            b = turn + i * TAU / 5
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            arm = walk(at + v * r * 0.16, lambda t, v=v: v + ax * (0.10 - 0.42 * t), 6, r * 0.165)
            strap(f, arm, side, lambda t: r * (0.66 * (1.0 - t) ** 0.85 + 0.05), lanes=2, thick=1.0, keel=0.10, part="star", fill=0.97)
            for j, (c, h, L, t) in enumerate(arm[:5]):      # the ruled ridges
                n = W.unit(W.np.cross(h, W.unit(side - h * float(W.np.dot(side, h)))))
                n = n if float(W.np.dot(n, ax)) > 0 else -n
                f.plate(c + n * 1.3 + h * L * 0.25, n, h, (r * 0.56 * (1.0 - t) ** 0.85 + 0.6, 1.0, 0.9), "ridge")
        for i in range(10):                                 # the raised ring in the middle, and the little crown in it
            v = ring(ax, x, z, turn + (i + 0.5) * TAU / 10)
            f.plate(at + ax * 1.9 + v * r * 0.20, ax, ring(ax, x, z, turn + (i + 0.5) * TAU / 10 + TAU / 4), (r * 0.07, 2.0, r * 0.115), "ring")
        for i in range(5):
            v = ring(ax, x, z, turn + (i + 0.5) * TAU / 5)
            d = W.unit(ax + v * 0.5)
            f.plate(at + ax * 2.6 + v * r * 0.055, square(v, d), d, (1.3, 1.0, 4.0), "horn")

    for k, (a, out, up, r) in enumerate(((0.65, 34.0, 30.0, 31.0), (3.35, 32.0, 17.0, 27.0))):
        o = polar(1, a)
        arm = walk(o * 10.0 - UP * 7.0, lambda t, o=o, u=up, q=out: o * (q - 10.0) + UP * (u + 7.0) * (0.6 + 0.8 * t), 4, math.hypot(out - 10.0, up + 7.0) / 4)
        stalk(f, arm, lambda t: 2.6)
        at, _ = tip(arm)
        star(at + W.unit(UP * 0.45 + o) * 2.4, W.unit(UP * 0.45 + o), r, a)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Amaranth": (amaranth, "long soft ropes of flowers that arch from one stout stem and hang to the ground",
        "Long soft ropes that arch out of one stem and hang to the ground. The flowers on them are too small to count and last for months. Each element is its own plant."),
    "CrownImperial": (crown_imperial, "a ring of great hanging bells under a tuft of leaves, on a tall bare stem",
        "A ring of great bells hung under a tuft of leaves, at the top of a tall bare stem. It always looks at the ground. Each element is its own plant."),
    "Strawberry": (strawberry, "toothed leaves in threes, bowed berries and runners that arch away",
        "Berries bowed under their caps, leaves in threes, and a runner already on its way to somewhere else. Each element is its own plant."),
    "Stapelia": (stapelia, "great flat ruled stars lying among square toothed fingers",
        "Great flat stars lying among square toothed fingers. They look like the sea and smell like something that died in it. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
