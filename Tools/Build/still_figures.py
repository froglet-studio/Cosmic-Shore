#!/usr/bin/env python3
"""Five plants known by one plain shape: a cup, a bottle, a ball, a brush and a wheel (FigureFlora).

    python3 Tools/Build/still_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Tulip stands on open ground, DesertRose on sand and rock, Mistletoe needs no ground (sow it on boughs and cell walls), Banksia stands on
dry ground, PassionFlower climbs. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way
the plant grows.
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


def tulip():
    """Tulips: one closed cup of six broad petals on each bare stem, one of them past its best and wide open, over a few broad grey blades."""
    f = Figure()
    for k, (a, tall, r, open_) in enumerate(((0.3, 60.0, 11.5, 0.0), (2.0, 46.0, 10.5, 0.0), (3.4, 54.0, 11.0, 1.0), (4.9, 38.0, 10.0, 0.0))):
        o = polar(1, a)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o: UP + o * (0.34 - 0.16 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 2.9 - 0.7 * t)
        at, ax = tip(stem)
        x, z = frame(ax)
        for i in range(6):                                  # three petals inside, three outside
            b = i * TAU / 6 + 0.2
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            out = 0.94 if i % 2 else 1.10
            if open_:
                path = walk(at + v * 1.6, lambda t, v=v, ax=ax: v * (1.1 - 0.2 * t) + ax * (1.0 - 1.3 * t), 6, r * 0.33)
            else:
                path = walk(at + v * 1.6, lambda t, v=v, ax=ax, s=out: v * (1.25 * s - 2.0 * t) + ax * (0.45 + 1.1 * t), 6, r * 0.36)
            strap(f, path, side, lambda t: r * 1.12 * math.sin(math.pi * (0.20 + 0.70 * t)) ** 0.8, lanes=3, thick=0.9, keel=-0.26, part="petal", fill=0.97)
        f.plate(at + ax * r * 0.45, x, ax, (2.0, 2.0, r * 0.7), "style")
        for i in range(6):
            v = ring(ax, x, z, i * TAU / 6 + 0.7)
            e = W.unit(ax + v * 0.35)
            f.plate(at + e * r * 0.50 + v * 0.8, square(v, e), e, (1.1, 1.1, r * 0.55), "anther")
    for k in range(8):                                      # blades: broad, folded, a little waved at the edge
        a = k * W.GOLDEN + 1.1
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        bow = 0.9 if k % 3 == 0 else 0.45
        path = walk(o * 9.6 - UP * 7.0, lambda t, o=o, b=bow: UP * (1.0 - b * t) + o * (0.28 + b * t), 7, 5.4 + 0.5 * (k % 2))
        strap(f, path, W.unit(side + UP * 0.10 * (-1) ** k), lambda t: 9.0 * math.sin(math.pi * (0.18 + 0.76 * t)) ** 0.85, lanes=2, thick=0.9, keel=0.36, part="blade", root=True, fill=0.96)
    return f.finish(12.0, heart=ROOM)


def desert_rose():
    """A desert rose: a swollen bottle of a trunk with a hollow in its side, that narrows into a few bare crooked arms, each with one great open flower at its end."""
    f = Figure()
    rows = 8
    prof = [(12.0, -7.0), (17.0, -2.0), (19.4, 4.0), (18.6, 10.0), (15.4, 16.0), (11.6, 21.6), (8.8, 27.0), (7.4, 32.0), (6.6, 36.0)]
    n = 11
    for j in range(rows):                                   # the bottle: long folds that run from the foot to the neck
        (r0, y0), (r1, y1) = prof[j], prof[j + 1]
        for i in range(n):
            if j < 4 and i in ((0, 1, 2) if j < 3 else (1,)):
                continue                                    # a hollow in one side, so a pilot can see the crystal and reach it
            b = i * TAU / n + 0.05 * j
            v = polar(1, b)
            e = W.unit(v * (r1 - r0) + UP * (y1 - y0))
            w = (r0 + r1) / 2
            bulge = 1.0 + 0.05 * math.sin(3 * b + 0.6 * j)
            f.plate(v * w * bulge + UP * (y0 + y1) / 2, square(v, e), e, (TAU * w / n * 0.92, 2.2, math.hypot(r1 - r0, y1 - y0) * 0.97), "trunk", j == 0)
    for k in range(1, 5):                                   # roots that stand out of the ground, none in the doorway
        a = k * TAU / 5 + 0.4
        o = polar(1, a)
        root = walk(o * 15.0 - UP * 3.0, lambda t, o=o: o + UP * (0.10 - 0.9 * t), 4, 4.4)
        stalk(f, root, lambda t: 4.4 - 2.4 * t, "root")
    def bloom(at, ax, r):
        x, z = frame(ax)
        for i in range(5):
            b = i * TAU / 5
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            path = walk(at + v * 1.4, lambda t, v=v: v * (0.7 + 0.4 * t) + ax * (0.62 - 0.80 * t), 4, r * 0.27)
            strap(f, path, W.unit(side + ax * 0.22), lambda t: r * (0.22 + 0.72 * math.sin(math.pi * (0.06 + 0.70 * t))), lanes=2, thick=0.9, keel=0.10, part="petal", fill=0.96)
        f.plate(at - ax * r * 0.25, x, ax, (r * 0.30, r * 0.30, r * 0.62), "tube")
        f.plate(at + ax * r * 0.22, x, ax, (r * 0.22, r * 0.22, r * 0.30), "eye")
    for k, (a, long, up) in enumerate(((0.3, 40.0, 0.75), (2.4, 32.0, 1.0), (4.5, 26.0, 0.7))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        arm = walk(o * 5.6 + UP * 35.0, lambda t, o=o, s=side, up=up, k=k: o * (1.0 - 0.45 * t) + UP * (up * (0.45 + 0.9 * t)) + s * 0.55 * math.sin(5.0 * t + k), 8, long / 8)
        stalk(f, arm, lambda t: 6.0 - 3.2 * t, "arm", False)
        at, g = tip(arm)
        x, z = frame(g)
        bloom(at + g * 3.0, W.unit(g * 0.6 + o), 16.0)      # one great flower
        twig = walk(arm[4][0], lambda t, s=side * (-1) ** k: s + UP * (0.5 + 0.9 * t), 3, 4.0)      # and a bud on a twig of its own
        stalk(f, twig, lambda t: 2.2, "arm", False)
        end, v = tip(twig)
        f.plate(end + v * 3.4, square(o, v), v, (3.8, 3.8, 7.0), "bud")
        for i in range(5):                                  # and a ruff of leaves behind them
            v = ring(g, x, z, i * TAU / 5 + 0.3)
            path = walk(at - g * 5.0 + v * 1.8, lambda t, v=v, g=g: v - g * (0.10 + 0.7 * t), 3, 3.8)
            strap(f, path, W.unit(W.np.cross(g, v)), lambda t: 5.2 * math.sin(math.pi * (0.2 + 0.65 * t)), thick=0.8, part="leaf", fill=0.94)
    return f.finish(12.0, heart=ROOM)


def mistletoe():
    """Mistletoe: an open ball of twigs that fork in two and in two again, and every last twig with a pair of blunt leaves and white berries in the fork."""
    f = Figure()

    def fork(p, g, bend, depth, long, spread):
        path = walk(p, lambda t, g=g: g, 2, long / 2)
        stalk(f, path, lambda t: (3.0, 2.3, 1.8)[depth] - 0.2 * t, "twig", depth == 0)
        end, _ = tip(path)
        if depth == 2:
            for m in (-1, 1):                               # a pair of leaves like the two blades of a propeller
                e = W.unit(g * 0.75 + bend * m)
                n = W.unit(W.np.cross(e, bend))
                leaf = walk(end + e * 0.6, lambda t, e=e, g=g: e + g * 0.5 * t, 4, 4.4)
                strap(f, leaf, W.unit(W.np.cross(n, e)), lambda t: 6.0 * math.sin(math.pi * (0.16 + 0.66 * t)), thick=1.1, part="leaf", fill=0.95)
            for m in (-1, 1):
                f.plate(end + g * 2.2 + W.unit(W.np.cross(g, bend)) * m * 2.3, bend, g, (3.6, 3.6, 3.6), "berry")
            return
        other = W.unit(W.np.cross(g, bend))
        for m in (-1, 1):                                   # each fork stands across the last
            fork(end, W.unit(g + bend * m * spread), square(other, W.unit(g + bend * m * spread)), depth + 1, long * 0.86, spread)

    for i in range(10):                                     # ten first twigs over the ball, none straight down where it holds on
        c = 1 - 1.62 * (i + 0.5) / 10
        s = math.sqrt(max(0.0, 1 - c * c))
        g = W.unit(polar(s, i * W.GOLDEN) + UP * c)
        x, z = frame(g)
        fork(g * 9.8, g, ring(g, x, z, 1.1 * i), 0, 12.0, 0.66)
    for i in range(4):                                      # the foot that grips the bough
        v = polar(1, i * TAU / 4 + 0.4)
        stalk(f, walk(v * 5.6 - UP * 8.2, lambda t, v=v: v * (0.5 + 0.5 * t) - UP, 2, 4.0), lambda t: 3.2 - 1.0 * t, "foot")
    return f.finish(12.0, heart=ROOM)


def banksia():
    """A banksia: upright cones as thick as an arm, each wrapped in hundreds of stiff hooked threads in rows, on a crooked shrub of saw-edged leaves."""
    f = Figure()

    def brush(at, ax, r, long):
        x, z = frame(ax)
        rows = int(long / 2.7)
        f.plate(at + ax * long / 2, x, ax, (r * 0.9, r * 0.9, long * 0.98), "core")
        for j in range(rows):
            t = j / (rows - 1)
            w = r * (0.80 + 0.35 * math.sin(math.pi * (0.12 + 0.70 * t)))
            n = 12
            for i in range(n):
                v = ring(ax, x, z, (i + 0.5 * (j % 2)) * TAU / n)
                e = W.unit(v + ax * (0.10 + 0.9 * t ** 4))
                f.plate(at + ax * (1.4 + j * long / rows) + v * (r * 0.40 + w * 0.42), square(ax, e), e, (1.3, 1.1, w * 0.84), "thread")
                if (i + j) % 2 == 0:                        # its hook
                    f.plate(at + ax * (2.4 + j * long / rows) + v * (r * 0.40 + w * 0.86), square(v, ax), ax, (1.2, 1.0, 2.5), "hook")

    def ruff(at, g, count, long, turn):
        x, z = frame(g)
        for i in range(count):                              # leaves in a wheel, each cut like a saw
            v = ring(g, x, z, i * TAU / count + turn)
            side = W.unit(W.np.cross(g, v))
            path = walk(at + v * 2.0, lambda t, v=v, g=g: v + g * (0.55 - 0.95 * t), 6, long / 6)
            strap(f, path, side, lambda t: 1.5, thick=1.1, part="rib", fill=0.97)
            for j, (c, h, L, t) in enumerate(path):
                for m in (-1, 1):
                    e = W.unit(side * m + h * 0.55)
                    n = W.unit(W.np.cross(h, side))
                    s = 4.6 * math.sin(math.pi * (0.22 + 0.62 * t))
                    f.plate(c + e * (0.6 + s * 0.5), square(n, e), e, (L * 0.80, 0.8, s), "tooth")

    for k, (a, tall, r, long) in enumerate(((0.3, 46.0, 7.6, 30.0), (2.4, 30.0, 7.0, 26.0), (4.4, 38.0, 6.4, 21.0))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        stem = walk(o * 9.8 - UP * 7.0, lambda t, o=o, s=side, k=k: UP + o * (0.60 - 0.55 * t) + s * 0.30 * math.sin(4.0 * t + k), 7, tall / 7)
        stalk(f, stem, lambda t: 4.6 - 1.2 * t)
        at, g = tip(stem)
        ax = W.unit(g * 0.4 + UP)
        brush(at, ax, r, long)
        ruff(at - g * 1.6, g, 7, 20.0, 0.3 * k)
        c, h, _, _ = stem[3]
        ruff(c + h * 0.5, h, 4, 17.0, 0.5 + 0.8 * k)
    return f.finish(12.0, heart=ROOM)


def passion_flower():
    """A passion flower: a flat wheel of ten petals, a double ring of banded threads on it, and a raised cross of five hammers and three nails, on a curling vine."""
    f = Figure()

    def wheel(at, ax, r):
        x, z = frame(ax)
        for i in range(10):
            b = i * TAU / 10
            v, side = ring(ax, x, z, b), ring(ax, x, z, b + TAU / 4)
            path = walk(at + v * r * 0.16 - ax * 0.9 * (i % 2), lambda t, v=v: v + ax * (0.10 - 0.25 * t), 4, r * 0.215)
            strap(f, path, side, lambda t: r * 0.42 * math.sin(math.pi * (0.26 + 0.62 * t)) ** 0.8, thick=0.8, part="petal", fill=0.97)
        for i in range(30):                                 # the crown of threads, each in two pieces so it is banded
            v = ring(ax, x, z, (i + 0.5) * TAU / 30)
            for q, s, up in ((0.36, 0.22, 0.10), (0.61, 0.22, 0.16)):
                e = W.unit(v + ax * 0.22)
                f.plate(at + v * r * q + ax * r * (0.07 + up * 0.6), square(ax, e), e, (0.9, 0.9, r * s), "thread")
        f.plate(at + ax * r * 0.24, x, ax, (r * 0.13, r * 0.13, r * 0.46), "column")
        for i in range(5):                                  # five hammers held out flat
            v = ring(ax, x, z, i * TAU / 5 + 0.3)
            s = ring(ax, x, z, i * TAU / 5 + 0.3 + TAU / 4)
            c = at + ax * r * 0.40
            f.plate(c + v * r * 0.17, ax, v, (1.0, 0.9, r * 0.22), "arm")
            f.plate(c + v * r * 0.31, ax, s, (r * 0.11, 1.3, r * 0.27), "hammer")
        for i in range(3):                                  # and three nails over them
            v = ring(ax, x, z, i * TAU / 3 + 0.8)
            e = W.unit(v + ax * 0.8)
            c = at + ax * r * 0.50 + e * r * 0.15
            f.plate(c, square(ax, e), e, (0.9, 0.9, r * 0.24), "arm")
            f.plate(c + e * r * 0.17, square(ax, e), e, (r * 0.11, r * 0.11, r * 0.11), "nail")

    n, high = 22, 80.0
    pts = [polar(12.0 - 2.0 * j / n + 2.6 * math.sin(j * 1.05), 0.4 + 3.0 * math.pi * j / n) + UP * (-7.0 + high * j / n) for j in range(n + 1)]
    vine = [((p + q) / 2, W.unit(q - p), float(W.np.linalg.norm(q - p)), (j + 0.5) / n) for j, (p, q) in enumerate(zip(pts, pts[1:]))]
    stalk(f, vine, lambda t: 3.0 - 1.4 * t, "vine")
    for j in range(2, n, 2):
        c, g, L, t = vine[j]
        o = W.unit(W.np.array([c[0], 0.0, c[2]]))
        kind = (j // 2) % 3
        if kind == 1:                                       # a flower, looking out
            arm = walk(c + o * 1.0, lambda s, o=o: o + UP * (0.6 - 0.5 * s), 3, 3.6)
            stalk(f, arm, lambda s: 1.8, "stem", False)
            wheel(tip(arm)[0], W.unit(o + UP * 0.15), 16.5 - 3.5 * t)
        else:                                               # a leaf of three fingers, and a thread that curls
            m = 1 if kind == 0 else -1
            out = W.unit(o + W.np.cross(UP, o) * 0.9 * m)
            up = walk(c + out * 1.0, lambda s, out=out: out + UP * (0.5 - 0.4 * s), 2, 3.6)
            stalk(f, up, lambda s: 1.4, "stem", False)
            at, _ = tip(up)
            face = W.unit(UP + out * 0.45)
            e0 = square(out, face)
            s0 = W.unit(W.np.cross(face, e0))
            size = 11.5 - 3.5 * t
            for q, long in ((-0.95, 0.85), (0.0, 1.15), (0.95, 0.85)):
                e = W.unit(e0 * math.cos(q) + s0 * math.sin(q))
                f.plate(at + e * size * 0.42 * long, square(face, e), e, (size * 0.40, 0.8, size * 0.72 * long), "leaf")
                f.plate(at + e * size * 0.95 * long, square(face, e), e, (size * 0.24, 0.7, size * 0.40 * long), "leaf")
            curl = []
            back = W.unit(o - W.np.cross(UP, o) * 0.8 * m)
            for i in range(12):
                s = i / 11
                rr = 3.2 * (1.0 - 0.75 * s)
                curl.append(c + back * (1.0 + 9.0 * min(1.0, 2.2 * s)) + UP * (rr * math.sin(9.0 * s) + 4.0 * s) + back * rr * math.cos(9.0 * s))
            f.rod(curl, 1.0, 1.0, 2.6, normal=W.unit(W.np.cross(UP, back)), taper=lambda s: 1.0 - 0.4 * s, part="curl")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Tulip": (tulip, "closed cups of six broad petals on bare stems over folded blades",
        "One closed cup on one bare stem, and it opens when it is ready. One of them was ready yesterday. Each element is its own plant."),
    "DesertRose": (desert_rose, "a swollen bottle of a trunk with bare crooked arms that each end in one great open flower",
        "A swollen bottle of a trunk that drinks once a year, and a few crooked arms that spend it all on flowers. Each element is its own plant."),
    "Mistletoe": (mistletoe, "a ball of twigs that fork and fork again, with paired leaves and berries",
        "A ball of twigs that fork in two, and in two again, with a berry in every fork. It needs no ground, only somebody else's. Each element is its own plant."),
    "Banksia": (banksia, "upright cones wrapped in rows of hooked threads over saw-edged leaves",
        "Upright cones wrapped in rows of stiff hooked threads, over leaves cut like saws. It opens its seeds after a fire, not before. Each element is its own plant."),
    "PassionFlower": (passion_flower, "flat wheels of petals and threads with five hammers and three nails, on a curling vine",
        "A wheel of petals, a wheel of threads, five hammers and three nails, all on one curling vine. Somebody was very careful with this. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
