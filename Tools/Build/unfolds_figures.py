#!/usr/bin/env python3
"""Unfolding: a snow crystal, a flytrap, a butterfly out of its case."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def six_ways_at_once():
    """How a snow crystal grows as it falls, in four pictures: a small six-sided plate, the plate with a short arm sprung from each corner, the arms longer with a pair of twigs on each, and the whole star with every arm feathered and a plate at every tip."""
    f = Figure()

    def plate(c, r, part):
        """A six-sided plate: a filled one when it is broad, a bare rim when it is small."""
        if r > 8.0:
            ap, w = r * 0.866, 4.6
            while ap > w * 0.7:                                  # rings of six-sided tiles, never a square grid
                side = 1.155 * (ap - w * 0.5)
                n = max(1, round(side / 7.5))
                for k in range(6):
                    a = TAU * k / 6 + TAU / 12 + math.pi / 6
                    d, s = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
                    for i in range(n):
                        f.plate(c + d * (ap - w * 0.5) + s * side * ((i + 0.5) / n - 0.5) + NEAR * 0.8, NEAR, s, (w * 0.88, 3.0, side / n * 0.84), part)
                ap -= w + 0.7
            return
        for k in range(6):
            a, b = TAU * k / 6 + math.pi / 6, TAU * (k + 1) / 6 + math.pi / 6
            for q in range(max(1, round(r / 7.0))):
                rr = r - 6.4 * q
                if rr < 3.0:
                    break
                p, e = at(math.cos(a), math.sin(a)) * rr, at(math.cos(b), math.sin(b)) * rr
                n = max(1, round(rr / 7.0))
                for i in range(n):
                    f.plate(c + (p + (e - p) * (i + 0.5) / n) * 0.93 + NEAR * 1.6 * q, NEAR, W.unit(e - p), (5.8, 3.4, rr / n * 0.88), part)

    def star(cx, cy, hub, arm, twigs, tip, w):
        c = at(cx, cy)
        plate(c, hub, "hub")
        for k in range(6):
            a = TAU * k / 6 + math.pi / 6
            d, s = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
            if arm > 0.0:
                bar(f, c + d * (hub + 0.6), c + d * (hub + arm), w, 5.0, "arm", 6.2)
            for r, L in twigs:
                for g in (-1.0, 1.0):
                    v = W.unit(d * 0.5 + s * 0.866 * g)
                    p = c + d * r + v * (w * 0.5 + 0.8)
                    bar(f, p, p + v * L, w * 0.72, 3.6, "twig", 6.2)
            if tip:
                plate(c + d * (hub + arm + 5.6), 5.6, "tip")
    star(-36.0, 36.0, 19.0, 0.0, (), False, 5.0)
    star(42.0, 40.0, 17.0, 15.0, (), False, 6.0)
    star(-46.0, -40.0, 11.0, 27.0, ((22.0, 11.0), (30.0, 7.0)), False, 4.6)
    star(50.0, -46.0, 9.0, 33.0, ((14.5, 7.0), (21.5, 13.0), (28.5, 10.0), (35.0, 6.0)), True, 4.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def third_touch():
    """How a Venus flytrap shuts, in three pictures: the two lobes wide open with long teeth round their rims and a fly settling between them, the lobes swinging up, and the trap closed with its teeth laced and the fly inside."""
    f = Figure()

    def trap(cx, cy, th, lean, k=1.0):
        """th is how far each lobe stands off the upright."""
        for s in (-1.0, 1.0):
            for i in range(6):                                    # up the lobe from the hinge
                q = (i + 0.5) / 6
                an = th + 0.55 * (1.0 - q) * (1.0 if th > 0.3 else 1.5) - 0.30
                r = 40.0 * k * q
                bow = 9.0 * math.sin(math.pi * q)
                d = at(s * math.sin(th), math.cos(th))
                o = at(s * math.cos(th), -math.sin(th))
                p = at(cx, cy) + d * r + o * bow
                q1, q0 = q + 1 / 12, q - 1 / 12
                t = W.unit(d * 40.0 * k / 6 + o * 9.0 * (math.sin(math.pi * q1) - math.sin(math.pi * q0)))
                n = W.unit(np.cross(NEAR, t))
                wide = 25.0 * k * math.sin(math.pi * (0.24 + 0.52 * q))
                m = max(2, round(2.0 * wide / 7.0))
                for j in range(m):
                    z = -wide + 2.0 * wide * (j + 0.5) / m
                    f.plate(p + NEAR * z - o * 3.4 * (z / wide) ** 2, n, NEAR, (float(40.0 * k / 6) * 1.02, 2.8, 2.0 * wide / m * 0.92), "lobe")
            d = at(s * math.sin(th), math.cos(th))
            o = at(s * math.cos(th), -math.sin(th))
            for j in range(6):                                    # the teeth, leaning in over the gap
                z = -21.0 * k + 42.0 * k * (j + 0.5) / 6 + (1.8 if s > 0 else -1.8)
                e = W.unit(d * 0.75 - o * (1.0 if th > 0.3 else 0.5) + NEAR * 0.034 * z)
                f.plate(at(cx, cy) + d * (43.5 * k - 0.010 * z * z) + o * 1.0 + e * 7.4 + NEAR * z, W.unit(np.cross(e, NEAR)), e, (2.2, 2.2, 14.0), "tooth")
        for i in range(5):                                        # the stalk, a flat winged one
            q = (i + 0.5) / 5
            y = cy - 6.0 - 36.0 * q
            w = 6.0 + 13.0 * math.sin(math.pi * (0.10 + 0.80 * q))
            for g in (-1.0, 1.0):
                f.plate(at(cx + lean * q * q * 8.0 + g * w * 0.25, y, 0.0), W.unit(NEAR + RIGHT * 0.15 * g), UP, (w * 0.48, 3.0, 6.7), "stalk")

    def fly(x, y, z, open_):
        orb(f, x, y, z, 3.9, "fly", 1.8)
        orb(f, x + 6.4, y + 1.0, z, 2.6, "fly", 1.6)
        for g in (-1.0, 1.0):
            d = W.unit(at(-0.75, 0.75, 0.9 * g))
            f.plate(at(x - 1.0, y + 4.4, z) + d * 6.0, W.unit(np.cross(d, RIGHT)), d, (4.6, 1.8, 9.6), "wing")
            for k in range(3):
                e = W.unit(at(0.6 * (k - 1), -1.0, 0.9 * g))
                f.plate(at(x + 2.4 * (k - 1), y - 3.6, z + 1.4 * g) + e * 3.4, NEAR, e, (1.6, 1.6, 5.0), "leg")
    H = -36.0
    trap(-62.0, H, 1.0, 1.0, 0.82)
    fly(-62.0, H + 15.0, 0.0, True)
    trap(0.0, H, 0.52, 0.0)
    fly(0.0, H + 20.0, 0.0, True)
    trap(58.0, H, 0.02, -1.0)
    for i in range(24):
        x = -92.0 + 184.0 * (i + 0.5) / 24
        for g in range(3):
            f.plate(at(x, H - 46.0 + 1.0 * math.sin(1.7 * i + g), 8.0 - 7.4 * g), UP, RIGHT, (6.8, 3.4, 7.1), "ground")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def out_of_the_case():
    """How a butterfly comes out, in four pictures along one twig: a shut chrysalis hung by its tail, the case split and a head with two feelers pushing out below, the butterfly hanging from the empty case with its wings still small and crumpled, and the same butterfly with its wings pumped up and spread."""
    f = Figure()
    Y = 74.0
    for i in range(25):                                          # the twig
        x = -96.0 + 192.0 * (i + 0.5) / 25
        for g in range(4):
            a = TAU * g / 4 + 0.6
            o = at(0.0, math.cos(a), math.sin(a))
            f.plate(at(x, Y + 1.6 * math.sin(0.4 * i)) + o * 2.8, o, RIGHT, (3.8, 2.0, 7.1), "twig")
    for x, s in ((-55.0, 1.0), (40.0, -1.0), (86.0, 1.0)):
        for i in range(3):
            d = W.unit(at(0.6 * s, 1.0))
            f.plate(at(x, Y + 4.0) + d * (3.0 + 5.6 * i), W.unit(NEAR + UP * 0.2), d, ((4.6, 7.6, 4.4)[i], 2.2, 5.2), "leaf")

    def case(x, skip=None, n=8):
        way = [at(x, Y - 6.0), at(x, Y - 12.0), at(x, Y - 21.0), at(x, Y - 31.0), at(x, Y - 40.0), at(x, Y - 46.0)]
        body(f, way, [1.8, 5.0, 8.4, 9.6, 7.0, 3.0], [1.8, 4.6, 7.6, 8.4, 6.4, 3.0], n, 11, "case", thick=2.2, skip=skip)

    def insect(x, y, wing):
        """Seen from its back, head down for the one coming out, head up for the others."""
        for r, yy, w in ((3.8, 9.0, 1.0), (4.4, 2.0, 1.0)):
            orb(f, x, y + yy, 2.0, r, "insect", 1.8)
        for i in range(4):
            f.plate(at(x, y - 5.6 - 5.0 * i, 2.0), NEAR, UP, (5.0 - 0.8 * i, 4.6 - 0.7 * i, 4.7), "insect")
        for s in (-1.0, 1.0):
            d = W.unit(at(0.5 * s, 1.0))
            bar(f, at(x + 1.6 * s, y + 13.0, 2.0), at(x + 1.6 * s, y + 13.0, 2.0) + d * 12.0, 1.7, 1.7, "feeler", 6.0)
            f.plate(at(x + 1.6 * s, y + 13.0, 2.0) + d * 13.4, NEAR, d, (2.8, 2.6, 2.8), "feeler")
        if wing == "small":
            for s in (-1.0, 1.0):
                for i, (dx, dy, w, L) in enumerate(((6.8, 3.0, 4.6, 8.6), (11.6, 0.8, 4.0, 9.6), (6.6, -7.2, 4.4, 8.6), (10.8, -10.0, 3.8, 8.6))):
                    f.plate(at(x + s * dx, y + dy, 2.0), W.unit(NEAR + RIGHT * s * 0.35 * (-1) ** i), W.unit(at(0.3 * s, -1.0)), (w, 2.4, L), "wing")
        else:
            fore = [(2.4, 5.0), (10.0, 20.0), (24.0, 31.0), (34.0, 32.0), (33.0, 20.0), (26.0, 5.0), (4.0, 0.0)]
            hind = [(3.0, -2.0), (25.0, 1.0), (30.0, -10.0), (24.0, -23.0), (13.0, -28.0), (6.0, -18.0)]
            for s in (-1.0, 1.0):
                shape(f, fore, x + 1.0 * s, y, 1.0, "wing", deep=1.0, step=4.6, holes=((23.0, 21.0, 4.0),), flip=s)
                shape(f, hind, x + 1.0 * s, y - 2.0, 1.0, "wing", deep=1.0, step=4.6, holes=((18.0, -12.0, 4.4),), flip=s)
    case(-80.0)
    case(-34.0, skip=lambda p: float(p @ UP) < Y - 33.0)
    hx, hy = -34.0, Y - 45.0                                      # the head pushing out
    orb(f, hx, hy + 5.0, 1.0, 5.0, "insect", 2.0)
    orb(f, hx, hy - 4.0, 1.0, 4.4, "insect", 2.0)
    for s in (-1.0, 1.0):
        d = W.unit(at(0.6 * s, -1.0))
        bar(f, at(hx + 2.4 * s, hy - 8.0, 2.0), at(hx + 2.4 * s, hy - 8.0, 2.0) + d * 13.0, 1.8, 1.8, "feeler", 6.4)
        f.plate(at(hx + 5.6 * s, hy - 3.0, 5.0), W.unit(NEAR + RIGHT * 0.4 * s), RIGHT, (4.0, 2.4, 4.0), "eye")
        e = W.unit(at(s, 0.35))
        bar(f, at(hx + 5.0 * s, hy + 5.0, 3.0), at(hx + 5.0 * s, hy + 5.0, 3.0) + e * 9.0, 1.8, 1.8, "leg", 9.0)
    case(19.0, skip=lambda p: float(p @ NEAR) > 2.0 and abs(float(p @ RIGHT) - 19.0) < 5.4 and float(p @ UP) < Y - 16.0, n=7)
    insect(19.0, 13.0, "small")
    insect(69.0, 16.0, "wide")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SixWaysAtOnce": (six_ways_at_once, "How a snow crystal grows in four pictures: a six-sided plate, short arms at its corners, twigs on the arms, a feathered star with plates at its tips", "No arm knows what the other five are doing, and they agree. Each element is its own plant."),
    "ThirdTouch": (third_touch, "How a Venus flytrap shuts in three pictures: wide open with a fly settling, swinging up, shut with its teeth laced", "It counts to two and then stops being patient. Each element is its own plant."),
    "OutOfTheCase": (out_of_the_case, "How a butterfly comes out in four pictures along a twig: a shut chrysalis, a head pushing out, small crumpled wings, wings spread", "It went in as one thing and has been told nothing about it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
