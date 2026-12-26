#!/usr/bin/env python3
"""An orchard: star fruit, durian, rambutan and carrots (FigureFlora).

    python3 Tools/Build/orchard_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y
is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from kitchen_figures import blade
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def bough_over(f, turn, back, n, reach, thick):
    """A bough that rises beside the crystal and leans over it. Returns its steps, the way it leans and the way across."""
    side, wob = polar(1, turn), polar(1, turn + math.pi / 2)
    lean = lambda t: reach * max(0.0, (t - 0.18) / 0.82)
    bough = walk(side * -back - UP * 13.0, lambda t: UP * math.cos(lean(t)) + side * math.sin(lean(t)) + wob * 0.15 * math.sin(6 * t), n, 5.8)
    stalk(f, bough, lambda t: thick * (1.0 - 0.5 * t), "bough")
    return bough, side, wob


def hung(f, c, out, long, thick=1.6):
    """A stem that leaves c along `out` and falls straight. Returns the end of it and the way it points."""
    stem = walk(c + out * 1.8, lambda t: out * (1.3 - 1.5 * t) - UP * (0.2 + 1.5 * t), long, 5.0)
    stalk(f, stem, lambda t: thick, "stem", False)
    return tip(stem)


def star_fruit():
    """Star fruit: waxy fruit with five deep wings hung under a bough, and one of them cut across to show the star."""
    f = Figure()
    bough, side, wob = bough_over(f, 0.5, 15.0, 21, 1.6, 4.8)
    for j, a, S, long in ((10, 1.0, 1.0, 2), (15, -1.0, 1.25, 3), (19, 1.0, 1.1, 4)):
        c, g = bough[j][0], bough[j][1]
        p, h = hung(f, c, W.unit(wob * a + g * 0.2), long)
        x, z = frame(h)
        prof = ((0.0, 3.0), (4.4, 9.4), (11.0, 13.0), (18.6, 13.0), (25.4, 9.6), (31.0, 3.6))
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
            L = math.hypot(h1 - h0, r1 - r0) * S * 0.96
            for i in range(5):                                   # a wing: a ridge that follows the outline, and one thin web behind it
                b = ring(h, x, z, i * TAU / 5)
                t = W.unit(W.np.cross(h, b))
                d = W.unit(h * (h1 - h0) + b * (r1 - r0))
                at = p + h * (h0 + h1) * 0.5 * S
                r = (r0 + r1) * 0.5 * S
                f.plate(at + b * r, t, d, (2.6 * S, 2.6 * S, L), "wing")
                deep = r - 1.6 * S - 1.6 * S
                if deep > 1.5:
                    f.plate(at + b * (1.6 * S + deep * 0.5), t, h, (1.3, deep * 0.96, (h1 - h0) * 0.96 * S), "web")
        f.plate(p + h * 15.6 * S, x, h, (2.2 * S, 2.2 * S, 29.0 * S), "core", False)
        for s in (-1, 1):
            blade(f, c + wob * s * 1.8, W.unit(wob * s + g * 0.7 + UP * 0.5), W.unit(UP), 20.0, 6.0)
    blade(f, tip(bough)[0], tip(bough)[1], W.unit(UP + side * 0.3), 20.0, 6.0)
    return f.finish(12.0, heart=ROOM)


def durian():
    """Durian: a stout trunk, and big husks hung straight off it, every one covered in fat pyramids of thorn."""
    f = Figure()
    bough, side, wob = bough_over(f, 0.4, 15.0, 19, 1.35, 6.2)
    for j, a, S, long in ((10, 1.0, 1.05, 1), (17, -1.0, 1.35, 4)):
        c, g = bough[j][0], bough[j][1]
        p, h = hung(f, c, W.unit(wob * a + g * 0.2), long, 2.4)
        x, z = frame(h)
        prof = [(0, 2.4), (4.0, 7.6), (11.0, 10.4), (19.0, 9.6), (25.0, 5.6), (27.6, 1.6)]
        lathe(f, p, h, [(u * S, r * S) for u, r in prof], 8, "husk", 1.4)
        for q, (u, r, n) in enumerate(((3.0, 7.4, 6), (8.0, 10.2, 8), (13.6, 10.9, 8), (19.2, 10.0, 8), (24.2, 6.6, 6))):
            for i in range(n):                                   # thorns, each a broad foot with a narrow point on it
                b = ring(h, x, z, (i + 0.5 * (q % 2)) * TAU / n)
                d = W.unit(b + h * (0.075 * (u - 13.0)))
                at = p + (h * u + b * r) * S
                t = W.unit(W.np.cross(h, d))
                f.plate(at + d * 1.9 * S, t, d, (3.6 * S, 3.6 * S, 2.6 * S), "thorn")
                f.plate(at + d * 5.2 * S, t, d, (1.8 * S, 1.8 * S, 3.8 * S), "thorn")
        for s in (-1, 1):
            blade(f, c + wob * s * 2.6, W.unit(wob * s + g * 0.6 + UP * 0.7), W.unit(UP), 25.0, 6.4)
    for s in (-1, 0, 1):
        blade(f, tip(bough)[0], W.unit(tip(bough)[1] + wob * 0.8 * s), W.unit(UP + side * 0.3), 24.0, 6.4)
    return f.finish(12.0, heart=ROOM)


def rambutan():
    """Rambutan: a loose bunch of round fruit, each in a mop of soft curling hairs."""
    f = Figure()
    bough, side, wob = bough_over(f, 0.6, 14.0, 18, 1.5, 4.6)
    for j, a, S, long in ((9, 1.0, 1.5, 2), (13, -1.0, 1.7, 4), (17, 0.8, 1.6, 4)):
        c, g = bough[j][0], bough[j][1]
        p, h = hung(f, c, W.unit(wob * a + g * 0.25), long)
        R = 6.8 * S
        lathe(f, p, h, [(0, 0.22 * R), (0.24 * R, 0.68 * R), (0.68 * R, 0.96 * R), (1.24 * R, 0.96 * R), (1.70 * R, 0.68 * R), (1.94 * R, 0.22 * R)], 8, "fruit", 1.4)
        m = p + h * 0.95 * R
        for i in range(22):                                      # hairs, evenly over the ball, each bent over at the end
            y = 1.0 - (i + 0.5) / 11.0
            rr = math.sqrt(1.0 - y * y)
            x, z = frame(h)
            d = W.unit(ring(h, x, z, i * GOLD) * rr + h * y)
            f.plate(m + d * (R + 2.4 * S), W.unit(W.np.cross(d, UP + side * 0.31)), d, (1.5, 1.5, 4.0 * S), "hair")
            e = W.unit(d - UP * 0.9 + W.np.cross(h, d) * 0.5)
            f.plate(m + d * (R + 4.4 * S) + e * 1.9 * S, W.unit(W.np.cross(e, UP + side * 0.31)), e, (1.2, 1.2, 3.4 * S), "hair")
        if j != 17:
            for s in (-1, 1):
                blade(f, c + wob * s * 1.8, W.unit(wob * s + g * 0.7 + UP * 0.7), W.unit(UP), 23.0, 6.6)
    for s in (-1, 1):
        blade(f, tip(bough)[0], W.unit(tip(bough)[1] + wob * 0.7 * s + UP * 0.3), W.unit(UP + side * 0.3), 22.0, 6.4)
    return f.finish(12.0, heart=ROOM)


def carrot():
    """Carrots half pulled: long tapered roots with rings round them, leaning out of the ground, and a plume of ferny leaves."""
    f = Figure()
    for k, (turn, far, S, tilt) in enumerate(((0.4, 20.0, 1.1, 0.35), (2.5, 21.0, 0.9, 0.7), (4.4, 19.0, 1.0, 0.15))):
        o = polar(1, turn)
        ax = W.unit(UP + o * tilt)
        p = o * far - UP * 13.0
        x, z = frame(ax)
        prof = [(0, 1.0), (7, 2.8), (14, 4.6), (21, 6.2), (28, 7.4), (33, 7.6), (36, 4.6)]
        for (h0, r0), (h1, r1) in zip(prof, prof[1:]):
            f.plate(p + ax * (h0 + h1) * 0.5 * S, x, ax, (1.4 * S, 1.4 * S, (h1 - h0) * 0.96 * S), "core", h0 == 0)
        lathe(f, p, ax, [(h * S, r * S) for h, r in prof], 8, "root", 1.4, 0.92)
        for q, (u, r) in enumerate(((10.0, 4.4), (18.0, 6.2), (25.0, 7.6), (30.0, 8.2))):          # the creases, a few short bars round it
            for i in range(4):
                b = ring(ax, x, z, (i + 0.37 * q) * TAU / 4)
                f.plate(p + (ax * u + b * (r + 0.4)) * S, b, W.unit(W.np.cross(ax, b)), (0.9, 1.1, 4.6 * S), "crease")
        c = p + ax * 36.4 * S
        for i in range(6):                                       # the top: stems that part, with leaflets in pairs, smaller to the end
            b = ring(ax, x, z, i * GOLD)
            rib = walk(c + b * 1.8 * S, lambda t, b=b, i=i: ax * (2.4 - 0.25 * i - 1.0 * t) + b * (0.5 + 0.9 * t), 6, 5.6 * S)
            v = W.unit(W.np.cross(ax, b))
            for j, (q, d, L, t) in enumerate(rib):
                f.plate(q, v, d, (1.5 * S, 1.5 * S, L * 0.96), "rib", False)
                if j > 1:
                    w = (0, 0, 8.6, 8.0, 6.0, 4.0)[j] * S
                    for s in (-1, 1):
                        e = W.unit(v * s + d * 0.75)
                        f.plate(q + e * (w * 0.5 + 0.9), W.unit(W.np.cross(d, v)), e, (1.0, 1.7 * S, w), "leaf", False)
                        for u in (0.45, 0.85):
                            e2 = W.unit(d * 1.0 - v * s * 0.15)
                            f.plate(q + e * (w * u + 0.9) + e2 * 2.2 * S, W.unit(W.np.cross(d, v)), e2, (0.9, 1.4 * S, 3.0 * S), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "StarFruit": (star_fruit, "a bough hung with waxy fruit that have five deep wings",
        "Cut it anywhere and it is a star. It would rather you did not. Each element is its own plant."),
    "Durian": (durian, "heavy husks covered in thorns, hung from a stout bough",
        "Do not stand underneath. Do not stand downwind. Each element is its own plant."),
    "Rambutan": (rambutan, "a loose bunch of round fruit in mops of curling hair",
        "Every one of them has just woken up. Each element is its own plant."),
    "Carrot": (carrot, "long tapered roots leaning out of the ground under plumes of ferny leaves",
        "Half pulled. Somebody was called away. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
