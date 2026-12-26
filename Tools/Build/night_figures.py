#!/usr/bin/env python3
"""Four plants with an outline of their own: a flower with wings and whiskers, a curtain of claws, a split fruit and a ribbed ball (FigureFlora).

    python3 Tools/Build/night_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

BatFlower, Pomegranate and BarrelCactus stand on the ground. JadeVine hangs: sow it with up pointing down, off a bough or a cave roof.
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


def bat_flower():
    """A bat flower: two wide dark wings held straight up behind a bunch of small nodding bells, and whiskers as long as the stem that fall to the ground."""
    f = Figure()
    for k, (a, tall, size) in enumerate(((0.5, 60.0, 1.0), (2.7, 44.0, 0.86))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        stem = walk(o * 10.5 - UP * 7.0, lambda t, o=o: UP + o * (0.42 - 0.40 * t), 8, tall / 8)
        stalk(f, stem, lambda t: 3.2 - 0.9 * t)
        at, g = tip(stem)
        for m in (-1, 1):                                   # the wings
            wing = walk(at + side * m * 1.6 - o * 1.0, lambda t, m=m: side * m * (1.0 - 0.15 * t) + UP * (0.95 - 0.75 * t), 7, 4.7 * size)
            strap(f, wing, W.unit(UP - side * m * 0.8), lambda t: size * 21.0 * math.sin(math.pi * (0.14 + 0.80 * t)) ** 0.9, lanes=3, thick=1.0, keel=0.10, part="wing", fill=0.96)
            small = walk(at + side * m * 1.2 + o * 1.0, lambda t, m=m: side * m * 0.8 + o * 0.5 - UP * (0.3 + 0.5 * t), 4, 3.4 * size)
            strap(f, small, W.unit(UP + side * m * 0.3), lambda t: size * 7.0 * math.sin(math.pi * (0.2 + 0.7 * t)), lanes=1, thick=0.9, part="lip", fill=0.95)
        for j in range(9):                                  # the bells
            v = W.unit(o * 0.9 + side * 0.62 * ((j % 3) - 1) + UP * (0.35 - 0.38 * (j // 3)))
            arm = walk(at + v * 1.6, lambda t, v=v: v - UP * 0.9 * t, 2, (3.0 + 0.7 * (j % 2)) * size)
            stalk(f, arm, lambda t: 1.0, "arm", False)
            e, _ = tip(arm)
            for i in range(4):
                u = polar(1, a + i * TAU / 4 + 0.4)
                f.plate(e - UP * 1.9 * size + u * 1.2, u, W.unit(-UP + u * 0.35), (2.0 * size, 0.9, 3.6 * size), "bell")
        for j in range(10):                                 # the whiskers
            q = (j - 4.5) / 4.5
            v = W.unit(o * (1.0 - 0.5 * abs(q)) + side * q * 1.25)
            long = (54.0 + 9.0 * (j % 3)) * size
            line = walk(at + v * 1.8, lambda t, v=v: v * (1.0 - 0.72 * t) + UP * (0.42 - 2.3 * t), 12, long / 12)
            stalk(f, line, lambda t: 1.1 - 0.4 * t, "whisker", False)
    for k in range(5):                                      # broad leaves low down
        a = 0.5 + (k + 0.5) * TAU / 5
        o = polar(1, a)
        leaf = walk(o * 9.6 - UP * 7.0, lambda t, o=o: o * (0.45 + 0.8 * t) + UP * (1.15 - 1.5 * t), 8, 4.9)
        strap(f, leaf, polar(1, a + math.pi / 2), lambda t: 12.0 * math.sin(math.pi * min(1.0, 0.08 + 0.84 * t)) ** 1.1 + 1.2, lanes=2, thick=1.0, keel=0.22, part="leaf", fill=0.96)
    return f.finish(12.0, heart=ROOM)


def jade_vine():
    """A jade vine: long hanging ropes, each one packed with curved claws that all turn up at the tip."""
    f = Figure()
    for k, (a, long, r0) in enumerate(((0.3, 96.0, 13.0), (2.4, 70.0, 15.0), (4.4, 84.0, 14.0))):
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        rope = walk(o * r0 - UP * 7.0, lambda t, o=o, k=k: UP + o * (0.30 - 0.36 * t) + polar(1, a + 1.6) * 0.06 * math.sin(6.0 * t + k), 15, long / 15)
        stalk(f, rope, lambda t: 2.0 - 0.9 * t, "rope")
        for j in range(3, 15, 1):                           # tiers of claws: big at the top of the hanging rope, buds at its end
            c, g, L, t = rope[j]
            size = 1.0 - 0.62 * max(0.0, (t - 0.45) / 0.55)
            for i in range(3):
                v = polar(1, a + j * 1.05 + i * TAU / 3)
                claw = walk(c + v * 1.4, lambda s, v=v: v * (1.0 - 0.35 * s) + UP * (0.75 - 2.1 * s), 4, 4.0 * size)      # out, along, and back up at the tip
                strap(f, claw, W.unit(W.np.cross(v, UP)), lambda s: size * 5.4 * (1.0 - 0.80 * s), lanes=1, thick=1.5 * size, part="claw", fill=0.95)
                f.plate(c + v * 2.0 * size - UP * 1.4 * size, v, UP, (2.2 * size, 0.9, 2.2 * size), "cap")
        for m in (-1, 1):                                   # leaves in threes near the top
            c, g, L, t = rope[2]
            v = W.unit(o * 0.6 + side * m)
            twig = walk(c + v, lambda s, v=v: v + UP * 0.4 * s, 2, 3.4)
            stalk(f, twig, lambda s: 1.2, "stem", False)
            e, q = tip(twig)
            for i in (-1, 0, 1):
                d = W.unit(v + W.np.cross(UP, v) * i * 0.95 + UP * 0.3)
                leaf = walk(e, lambda s, d=d: d + UP * 0.5 * s, 3, 4.0)
                strap(f, leaf, W.unit(W.np.cross(UP, d)), lambda s: 5.6 * math.sin(math.pi * (0.18 + 0.74 * s)), lanes=1, thick=0.9, part="leaf", fill=0.95)
    return f.finish(12.0, heart=ROOM)


def pomegranate():
    """A pomegranate: a small crooked tree with round fruit, each with a crown, one of them split open and packed with seeds."""
    f = Figure()

    def fruit(at, ax, r, split, face):
        x = square(face, ax)                                # the split looks this way
        z = W.unit(W.np.cross(ax, x))
        for row in range(6):
            p = (row + 0.5) / 6 * math.pi
            count = max(4, int(round(TAU * math.sin(p) * r / (r * 0.62))))
            for i in range(count):
                q = (i + 0.5 * (row % 2)) * TAU / count
                if split and row in (1, 2, 3, 4) and math.cos(q) > 0.30:
                    continue
                d = W.unit(ring(ax, x, z, q) * math.sin(p) + ax * math.cos(p))
                e = square(ax if 0.4 < p < 2.7 else x, d)
                f.plate(at + d * r, d, e, (TAU * math.sin(p) * r / count * 0.96, 1.5, r * 0.52 * 0.96), "rind")
        for i in range(5):                                  # the crown
            v = ring(ax, x, z, i * TAU / 5)
            f.plate(at + ax * (r + 2.2) + v * r * 0.26, v, W.unit(ax + v * 0.45), (r * 0.30, 1.0, r * 0.52), "crown")
        if split:                                           # rows of seeds in the gap
            for row in range(5):
                for i in range(6):
                    p = (row + 1.4) / 6.8 * math.pi
                    q = (i - 2.5) * 0.42
                    d = W.unit(ring(ax, x, z, q) * math.sin(p) + ax * math.cos(p))
                    f.plate(at + d * r * (0.66 + 0.10 * ((row + i) % 2)), d, square(ax, d), (r * 0.21, r * 0.24, r * 0.21), "seed")

    o0 = polar(1, 0.7)
    trunk = walk(o0 * 12.0 - UP * 7.0, lambda t: UP + o0 * (0.55 - 1.1 * t) + polar(1, 2.3) * 0.35 * math.sin(5.0 * t), 7, 5.2)
    stalk(f, trunk, lambda t: 5.4 - 1.8 * t, "trunk")
    fork, _ = tip(trunk)
    for k in range(6):
        a = 0.7 + k * TAU / 6
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        low = k % 2
        bough = walk(fork - UP * 3.0 * low, lambda t, o=o, s=side: o * (0.9 + 0.3 * t) + UP * (1.05 - (1.7 if low else 0.8) * t) + s * 0.3 * math.sin(4.0 * t), 6, 5.6)
        stalk(f, bough, lambda t: 3.0 - 1.4 * t, "bough", False)
        for j in range(1, 6):                               # narrow glossy leaves in pairs
            c, g, L, t = bough[j]
            for m in (-1, 1):
                twig = walk(c, lambda t, m=m, side=side, g=g: side * m + g * 0.25 + UP * (0.9 - 1.3 * t), 2, 3.6)
                stalk(f, twig, lambda t: 1.0, "stem", False)
                for q in range(1, 3):
                    b = tip(twig)[0] if q > 1 else twig[1][0]
                    for n in (-1, 1):
                        d = W.unit(side * m * (0.75 if q > 1 else 0.1) + g * n * 0.8 + UP * (0.5 if q > 1 else -0.35))
                        f.plate(b + d * 3.4, square(UP, d), d, (3.2, 0.9, 5.4), "leaf")
        end, g = tip(bough)
        if low:                                             # fruit hang from the drooping boughs
            r = (10.5, 8.0, 9.0)[k // 2]
            drop = walk(end, lambda t: -UP + o * 0.1, 1, 2.6)
            stalk(f, drop, lambda t: 1.6, "stem", False)
            fruit(tip(drop)[0] - UP * r, W.unit(-UP + o * 0.35), r, k == 1, o * 0.8 + side * 0.6)
        else:                                               # and a waxy flower ends the others
            x, z = frame(g)
            for i in range(6):
                v = ring(g, x, z, i * TAU / 6)
                f.plate(end + g * 2.4 + v * 1.6, v, W.unit(g + v * 0.7), (2.4, 1.0, 4.8), "flower")
    return f.finish(12.0, heart=ROOM)


def barrel_cactus():
    """A barrel cactus: a great ribbed ball, every rib a wall of hooked spines, with a ring of flowers and small fruit on its crown."""
    f = Figure()

    def ball(c, r, tall, ribs, crown, bloom):
        for i in range(ribs):
            a = i * TAU / ribs
            for j in range(8):
                p0, p1 = 0.16 + 2.55 * j / 8, 0.16 + 2.55 * (j + 1) / 8
                q = [c + polar(1, a + 0.16 * p) * r * math.sin(p) ** 0.8 + UP * tall * math.cos(p) for p in (p0, p1)]
                e = W.unit(q[1] - q[0])
                side = polar(1, a + math.pi / 2)
                f.plate((q[0] + q[1]) / 2 - polar(1, a) * 1.4, side, e, (0.22 * r, 1.8, float(W.np.linalg.norm(q[1] - q[0])) * 0.96), "rib")
                if 1 < j < 7:                               # a star of three spines on the rib's edge, the middle one hooked down
                    out = W.unit(polar(1, a) * math.sin(p0) + UP * math.cos(p0))
                    b = q[0] + out * 1.4
                    for m in (-1, 1):
                        d = W.unit(out + side * m * 0.9 + UP * 0.3)
                        f.plate(b + d * 2.4, square(UP, d), d, (0.7, 0.7, 0.21 * r), "spine")
                    if j % 2:
                        hook = walk(b, lambda t, out=out: out * (1.0 - 0.6 * t) - UP * (0.1 + 1.2 * t), 2, 0.15 * r)
                        stalk(f, hook, lambda t: 1.0, "hook", False)
            v = polar(1, a + 0.22)                          # the skin in the furrow between two ribs
            for j in range(5):
                p = 0.5 + 0.44 * j
                n = W.unit(v * math.sin(p) + UP * math.cos(p) * r / tall)
                f.plate(c + v * r * 0.66 * math.sin(p) ** 0.8 + UP * tall * 0.94 * math.cos(p), n, square(UP, n), (TAU * r * 0.66 * math.sin(p) / ribs * 0.80, 1.0, tall * 0.36), "skin")
        top = c + UP * tall
        for i in range(crown):
            v = polar(1, i * TAU / crown + 0.2)
            at = top + v * r * 0.42 - UP * 0.4
            if i % 3 == 2:                                  # a fruit
                for s in range(2):
                    f.plate(at + UP * 2.8 * bloom, polar(1, i + s * 1.57), UP, (3.6 * bloom, 2.6 * bloom, 6.0 * bloom), "fruit")
                continue
            d = W.unit(UP + v * 0.55)
            x, z = frame(d)
            for s in range(7):
                u = ring(d, x, z, s * TAU / 7)
                f.plate(at + (d * 3.4 + u * 2.2) * bloom, W.unit(u - d * 0.35), W.unit(d + u * 0.40), (2.6 * bloom, 0.9, 6.0 * bloom), "petal")
                f.plate(at + (d * 7.4 + u * 5.6) * bloom, W.unit(u * 0.5 - d), W.unit(d * 0.5 + u), (3.2 * bloom, 0.9, 5.0 * bloom), "petal")

    for a, far in ((0.4, 27.0), (2.9, 18.0)):               # a root from the crystal's side to under each ball
        root = walk(polar(9.5, a) - UP * 4.0, lambda t, a=a: polar(1, a) - UP * 0.35 * t, 4, (far - 9.5) / 4)
        stalk(f, root, lambda t: 3.0 + 1.5 * t, "root")
    ball(polar(27.0, 0.4) + UP * 14.0, 21.0, 22.0, 13, 6, 1.0)
    ball(polar(20.0, 2.9) + UP * 3.0, 11.0, 11.0, 9, 3, 0.7)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "BatFlower": (bat_flower, "a flower with two wide wings held up behind it and long whiskers that fall to the ground",
        "A flower with two wide wings and whiskers as long as its stem. It is not a bat, and it would like that understood. Each element is its own plant."),
    "JadeVine": (jade_vine, "long hanging ropes packed with claws that all turn up at the tip",
        "Long ropes that hang from high up, packed with curved claws. They hold nothing and have never scratched anyone. Each element is its own plant."),
    "Pomegranate": (pomegranate, "a crooked little tree with crowned round fruit, one of them split and full of seeds",
        "A crooked tree with crowned round fruit, one of them split and packed with seeds. How many you take is up to you. Each element is its own plant."),
    "BarrelCactus": (barrel_cactus, "a great ribbed ball of hooked spines with a ring of flowers on its crown",
        "A great ribbed ball, armed on every edge, that puts all its flowers on top where only the polite can reach. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
