#!/usr/bin/env python3
"""Four plants with one odd habit each: flowers that are all bristle, fruit on the bare trunk, a flower with a pouch, and a weed held up by bubbles (FigureFlora).

    python3 Tools/Build/brush_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Bottlebrush, Cannonball, LadySlipper and Bladderwrack all stand on the ground.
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
from wild_figures import ROOM, UP, strap, walk
import world as W


def ball(f, at, ax, r, part, n=8):
    """A round thing: a belt of plates, a narrower belt above and below, and a cap at each end."""
    x, z = frame(ax)
    for h, w in ((-0.62, 0.62), (0.0, 0.70), (0.62, 0.62)):
        s = math.sqrt(1 - h * h)
        for i in range(n):
            v = ring(ax, x, z, (i + (0.5 if h else 0.0)) * TAU / n)
            d = W.unit(v * s + ax * h)
            f.plate(at + d * r, d, square(ax, d), (TAU * r * s / n * 0.98, 1.3, r * w), part)
    for m in (-1, 1):
        f.plate(at + ax * m * r * 0.97, ax * m, x, (r * 0.72, 1.3, r * 0.72), part)


def bottlebrush():
    """A bottlebrush: a loose bush of arching boughs, each ending in a thick round brush of bristles with a tuft of new leaves poking out of the end."""
    f = Figure()
    for k in range(5):
        a = 0.3 + k * TAU / 5
        o = polar(1, a)
        tall = (12, 10, 13, 9, 11)[k]
        bough = walk(o * 11.0 - UP * 7.0, lambda t, o=o: UP * (1.15 - 1.45 * t * t) + o * (0.12 + 1.0 * t), tall, 5.0)
        stalk(f, bough, lambda t: 3.6 - 1.7 * t, "bough")
        first = max(4, tall - 6)
        for j, (c, g, L, t) in enumerate(bough):
            x, z = frame(g)
            if first <= j < tall - 1:                       # the brush: three rings of bristles to a joint, each with a bead at the end
                for s in range(2):
                    at = c + g * L * (s / 2 - 0.25)
                    for i in range(9):
                        v = W.unit(ring(g, x, z, (i + 0.5 * s + 0.25 * (j % 2)) * TAU / 9) + g * 0.18)
                        long = 9.4 * (0.80 + 0.20 * math.sin(math.pi * (j - first + s / 2) / (tall - 1 - first)))
                        f.plate(at + v * (1.6 + long / 2), square(g, v), v, (1.1, 1.1, long), "bristle")
                        if (i + s) % 3 == 0:
                            f.plate(at + v * (2.2 + long), square(g, v), v, (1.8, 1.8, 1.8), "bead")
            elif 1 <= j < first and j % 2:                  # narrow leaves lower down
                for i in range(4):
                    v = ring(g, x, z, i * TAU / 4 + j)
                    leaf = walk(c + v * 1.6, lambda s, v=v, g=g: v + g * (0.9 - 0.4 * s), 3, 3.8)
                    strap(f, leaf, W.unit(W.np.cross(g, v)), lambda s: 3.4 * math.sin(math.pi * (0.20 + 0.72 * s)), lanes=1, thick=0.9, part="leaf", fill=0.96)
        e, g = tip(bough)
        x, z = frame(g)
        for i in range(5):
            v = ring(g, x, z, i * TAU / 5)
            leaf = walk(e - g * 2.0, lambda s, v=v, g=g: g + v * (0.45 + 0.4 * s), 3, 4.0)
            strap(f, leaf, W.unit(W.np.cross(g, v)), lambda s: 3.4 * math.sin(math.pi * (0.22 + 0.70 * s)), lanes=1, thick=0.9, part="leaf", fill=0.96)
    return f.finish(12.0, heart=ROOM)


def cannonball():
    """A cannonball tree: a thick bare trunk with ropes of big round fruit and wide hooded flowers straight out of the bark, and a small crown a long way up."""
    f = Figure()
    o0 = polar(1, 0.5)
    trunk = walk(o0 * 15.0 - UP * 8.0, lambda t: UP + o0 * (0.20 - 0.42 * t), 13, 7.4)
    stalk(f, trunk, lambda t: 10.0 - 4.2 * t, "trunk")
    for c, g, L, t in trunk[:3]:                            # the bark stands out in ribs at the foot
        x, z = frame(g)
        for i in range(4):
            v = ring(g, x, z, i * TAU / 4 + 0.4)
            f.plate(c + v * (6.6 - 1.4 * t), W.unit(W.np.cross(g, v)), g, (4.4, 1.6, L * 0.95), "root")
    for k, (j, a, r, n) in enumerate(((2, 0.6, 7.2, 5), (4, 2.3, 8.6, 4), (3, 4.9, 6.6, 5), (5, 1.4, 8.0, 4), (6, 3.6, 7.0, 4), (7, 5.6, 5.6, 3))):
        c = trunk[j][0]
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rope = walk(c + o * 4.6, lambda t, o=o, side=side, k=k: o * (1.0 - 0.45 * t) + UP * (0.55 - 1.5 * t) + side * (0.35 if k % 2 else -0.35), n, 4.6)
        stalk(f, rope, lambda t: 2.2, "rope")
        e, h = tip(rope)
        ball(f, e + h * (r + 0.6), h, r, "ball")
        if k < 5:                                           # and a flower half way along: five petals and a hood curled over
            c, g, L, t = rope[1]
            ax = W.unit(o * 0.8 + UP * 0.7 - side * (0.5 if k % 2 else -0.5))
            stem = walk(c, lambda t, ax=ax: ax, 2, 3.4)
            stalk(f, stem, lambda t: 1.6, "rope", False)
            at, _ = tip(stem)
            x, z = frame(ax)
            for i in range(6):
                v = ring(ax, x, z, i * TAU / 6)
                petal = walk(at + v * 1.0, lambda s, v=v, ax=ax: v + ax * (0.10 + 0.75 * s), 3, 3.4)
                strap(f, petal, W.unit(W.np.cross(ax, v)), lambda s: 7.0 * math.sin(math.pi * (0.20 + 0.62 * s)), lanes=1, thick=1.1, part="petal", fill=0.97)
            v = ring(ax, x, z, 0.5)
            hood = walk(at, lambda s, v=v, ax=ax: ax * (1.0 - 2.3 * s) + v * (0.55 - 1.6 * s * s), 5, 2.8)
            strap(f, hood, W.unit(W.np.cross(ax, v)), lambda s: 4.2, lanes=1, thick=1.4, part="hood", fill=0.96)
    crown, _ = tip(trunk)
    for k in range(6):
        a = 0.2 + k * TAU / 6
        o = polar(1, a)
        bough = walk(crown, lambda t, o=o, k=k: o * (0.8 + 0.3 * t) + UP * (0.8 - 0.8 * t + 0.25 * (k % 2)), 4, 5.4)
        stalk(f, bough, lambda t: 3.6 - 1.6 * t, "bough")
        for j in (2, 4):
            c, g = (bough[j][0], bough[j][1]) if j < 4 else tip(bough)
            x, z = frame(g)
            for i in range(4):
                v = W.unit(ring(g, x, z, i * TAU / 4 + 0.7 * j) + g * 0.7)
                leaf = walk(c + v, lambda s, v=v: v - UP * 0.7 * s, 4, 4.4)
                strap(f, leaf, W.unit(W.np.cross(UP + o * 0.05, v)), lambda s: 7.6 * math.sin(math.pi * (0.14 + 0.78 * s)), lanes=1, thick=1.0, part="leaf", fill=0.97)
    return f.finish(12.0, heart=ROOM)


def lady_slipper():
    """A lady's slipper: broad pleated leaves at the foot, and bare stems that each hold one flower: a fat round pouch with an open mouth, a tall sail above it and a long twisted ribbon at each side."""
    f = Figure()
    for a0, r0, tall, size in ((0.5, 12.0, 14, 1.15), (2.7, 12.0, 8, 0.90), (4.6, 12.0, 11, 1.0)):
        o, side = polar(1, a0), polar(1, a0 + math.pi / 2)
        stem = walk(o * r0 - UP * 7.0, lambda t, o=o: UP * (1.0 - 0.55 * t ** 6) + o * (0.08 + 0.9 * t ** 5), tall, 5.0)
        stalk(f, stem, lambda t: 3.0 - 1.0 * t, "stem")
        for m in (-1, 1):                                   # a pair of broad leaves, low down and lying outward
            v = polar(1, a0 + m * 0.62)
            leaf = walk(stem[0][0] + UP * 1.5, lambda s, v=v: v * (0.7 + 0.5 * s) + UP * (0.95 - 1.55 * s), 7, 4.4 * size)
            strap(f, leaf, W.unit(W.np.cross(UP, v)), lambda s: 14.0 * size * math.sin(math.pi * (0.14 + 0.80 * s)), lanes=3, thick=1.0, keel=0.25, part="leaf", fill=0.97)
        c, g = tip(stem)
        r = 9.0 * size
        ax = W.unit(-UP * 0.86 + o * 0.50)                  # the way the pouch hangs
        x, z = side, W.unit(W.np.cross(ax, side))
        front = z if float(z @ o) > 0 else -z
        base = c + o * 2.0 + front * r * 0.55
        n, rows = 14, 6
        prof = lambda t: r * (0.42 + 0.60 * math.sin(math.pi * min(1.0, 0.10 + 0.84 * t))) * (1.0 if t < 0.72 else 1.0 - 1.35 * (t - 0.72))
        long = r * 2.1
        for row in range(rows):                             # the slipper: a round bag, open at the top
            t0, t1 = row / rows, (row + 1) / rows
            for i in range(n):
                v = ring(ax, x, front, (i + 0.5) * TAU / n)
                p0, p1 = base + ax * long * t0 + v * prof(t0), base + ax * long * t1 + v * prof(t1)
                e = W.unit(p1 - p0)
                f.plate((p0 + p1) / 2, square(v, e), e, (TAU * (prof(t0) + prof(t1)) / 2 / n * 0.98, 1.3, float(W.np.linalg.norm(p1 - p0)) * 0.98), "pouch")
        f.plate(base + ax * long, ax, x, (prof(1.0) * 1.7, 1.3, prof(1.0) * 1.7), "pouch")
        for i in range(n):                                  # its rolled lip
            v = ring(ax, x, front, (i + 0.5) * TAU / n)
            d = W.unit(v - ax * 0.25)
            f.plate(base - ax * 0.4 + v * (prof(0.0) + 1.3), square(ax, d), d, (TAU * prof(0.0) / n * 1.25, 1.4, 3.4), "lip")
        sail = walk(c, lambda s, o=o: UP * (1.0 - 0.45 * s) + o * (0.05 + 0.65 * s), 7, 3.5 * size)
        strap(f, sail, side, lambda s: 14.0 * size * math.sin(math.pi * (0.16 + 0.80 * s)), lanes=2, thick=1.0, keel=0.15, part="sepal", fill=0.97)
        for m in (-1, 1):                                   # two ribbons that twist as they fall
            rib = walk(c + o * 1.0, lambda s, m=m, side=side, o=o: side * m * (1.15 - 0.7 * s) + o * 0.10 + UP * (0.55 - 1.9 * s), 11, 3.6 * size)
            for i, (p, h, L, t) in enumerate(rib):
                across = W.unit(W.np.cross(h, o))
                q = 0.62 * i * m
                w = W.unit(across * math.cos(q) + W.unit(W.np.cross(h, across)) * math.sin(q))
                f.plate(p, W.unit(W.np.cross(h, w)), h, (5.4 * size * math.sin(math.pi * (0.24 + 0.66 * t)), 1.0, L * 0.98), "ribbon")
        shield = walk(c + o * 1.5, lambda s, o=o, front=front: front * 0.9 - UP * 0.5 * s, 2, 3.0 * size)
        strap(f, shield, side, lambda s: 5.4 * size, lanes=1, thick=1.6, part="shield", fill=0.96)
    return f.finish(12.0, heart=ROOM)


def bladderwrack():
    """Bladderwrack: flat straps that fork and fork again in one plane, a raised rib down each, bubbles in pairs beside the rib, and swollen knobbly tips."""
    f = Figure()

    def strand(at, d, face, depth, long, wide, k):
        side = W.unit(W.np.cross(d, face))
        n = 5 if depth else 4
        line = walk(at, lambda t, d=d, side=side, k=k: d + side * 0.18 * math.sin(2.4 * t + k) + UP * 0.10, n, long / n)
        for c, g, L, t in line:                             # the rib stands proud of the strap on both faces
            f.plate(c, side, g, (3.4, 1.8, L * 0.97), "rib")
            for m in (-1, 1):
                f.plate(c + side * m * (0.95 + wide / 4), face, g, (wide / 2, 1.0, L * 0.98), "strap")
        if depth:                                           # bubbles in pairs, one each side
            for j in ((3,) if depth == 2 else (1, 3)):
                c, g, L, t = line[j]
                for m in (-1, 1):
                    p, q = c + side * m * (wide / 2 + 3.4), W.unit(g + side)
                    f.plate(p, face, q, (4.0, 4.6, 4.0), "bubble")
                    for s in range(4):
                        u = W.unit(g * math.cos(s * math.pi / 2) + side * math.sin(s * math.pi / 2))
                        if float(u @ side) * m > -0.5:
                            f.plate(p + u * 2.9, u, face, (3.0, 1.2, 3.0), "bubble")
        e, g = tip(line)
        if depth == 0:                                      # the tip swells into two warty fingers
            for m in (-1, 1):
                h = W.unit(g + side * m * 0.60)
                pod = walk(e + h * 0.8, lambda t, h=h: h, 4, 3.6)
                for i, (p, q, L, t) in enumerate(pod):
                    w = (3.4, 5.2, 4.8, 2.8)[i]
                    f.plate(p, face, q, (w, w * 0.8, L * 0.98), "pod")
                    if i == 1:
                        for q2 in (side * m, face, -face):
                            f.plate(p + q2 * w * 0.46, q2, q, (1.7, 1.5, 1.7), "wart")
            return
        spread = (0.0, 0.52, 0.72)[depth]
        for m in (-1, 1):
            h = W.unit(g * math.cos(spread) + side * m * math.sin(spread) + UP * 0.12)
            strand(e, h, W.unit(square(face, h)), depth - 1, long * (0.92 if m > 0 else 0.80), wide * 0.86, k + m * 1.3)

    for k in range(3):
        a = 0.4 + k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        foot = o * 11.5 - UP * 7.0
        f.plate(foot, W.unit(UP + o * 0.3), o, (6.0, 3.0, 6.0), "holdfast", True)
        for m in (-1, 0, 1):                                # the holdfast: gripping toes
            d = W.unit(o + side * m * 0.9 - UP * 0.25)
            f.plate(foot + d * 5.0, W.unit(UP + o * 0.3), d, (3.6, 2.2, 6.0), "holdfast")
        strand(foot, W.unit(UP + o * 0.75 + side * 0.10), W.unit(o - UP * 0.75), 2, (40.0, 32.0, 36.0)[k], 9.0, k)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Bottlebrush": (bottlebrush, "arching boughs that each end in a thick round brush of bristles with new leaves poking out of the end",
        "Arching boughs, each ending in a brush. It has never cleaned a bottle and doesn't intend to. Each element is its own plant."),
    "Cannonball": (cannonball, "a thick bare trunk with big round fruit on ropes and hooded flowers straight out of the bark",
        "A bare trunk hung with heavy round fruit, flowers and all, straight out of the bark. Don't linger underneath. Each element is its own plant."),
    "LadySlipper": (lady_slipper, "bare stems that each hold a flower with a fat round pouch, a sepal like a sail and two long twisted ribbons",
        "A flower with a pouch for a lip and a ribbon at each side. Somebody small lost a shoe. Each element is its own plant."),
    "Bladderwrack": (bladderwrack, "flat straps that fork and fork again, with bubbles in pairs and swollen warty tips",
        "Flat straps that fork, and fork again, held up by bubbles in pairs. Every one of them wants to be popped. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
