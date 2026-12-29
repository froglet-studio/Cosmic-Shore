#!/usr/bin/env python3
"""Hedge and border plants: Solomon's seal, asparagus, garlic scapes and spindle fruit (FigureFlora).

    python3 Tools/Build/hedge_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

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


def solomons_seal():
    """Solomon's seal: one stem arched right over, leaves held up along its top like oars, white bells in pairs below."""
    f = Figure()
    for turn, far, n, S in ((0.4, 30.0, 20, 1.0),):
        o, v = polar(1, turn), polar(1, turn + math.pi / 2)
        lean = lambda t: 0.10 + 1.75 * t ** 1.1
        stem = walk(o * -far - UP * 13.0, lambda t: UP * math.cos(lean(t)) + o * math.sin(lean(t)), n, 5.8)
        stalk(f, stem, lambda t: (4.0 - 2.0 * t) * S, "stem")
        for j in range(5, n, 2):
            c, g = stem[j][0], stem[j][1]
            up = W.unit(W.np.cross(v, g)) if float(W.np.dot(W.np.cross(v, g), UP)) > 0 else W.unit(W.np.cross(g, v))
            s = 1 if (j // 2) % 2 else -1
            t = max(0.0, (j - 5) / (n - 6))
            blade(f, c + v * s * 1.4 + up * 1.2, W.unit(v * s + g * 0.55 + up * 0.55), up, (30.0 - 8.0 * t) * S, (9.6 - 2.6 * t) * S)
            if j < n - 1:
                for q in (-1, 1):
                    e = W.unit(v * q * 0.75 - UP)
                    hang = walk(c - up * 1.6 + g * q * 0.8, lambda t, e=e: e - UP * t, 2, 3.8 * S)
                    stalk(f, hang, lambda t: 0.9, "thread", False)
                    p, h = tip(hang)
                    lathe(f, p, h, [(0, 1.0 * S), (2.0 * S, 3.0 * S), (10.0 * S, 3.0 * S), (13.0 * S, 5.0 * S)], 6, "bell", 1.0)
    return f.finish(12.0, heart=ROOM)


def garlic_scape():
    """Garlic scapes: smooth green stems that throw a full loop in the air before the pointed bud, over strap leaves."""
    f = Figure()
    for turn, high, R, S in ((0.4, 8, 12.5, 1.0), (2.5, 5, 10.5, 0.85), (4.5, 11, 11.0, 0.92)):
        o, v = polar(1, turn), polar(1, turn + math.pi / 2)
        base = o * 17.0 - UP * 13.0
        lathe(f, base, UP, [(0, 3.6 * S), (4.0 * S, 7.4 * S), (9.0 * S, 6.4 * S), (13.5 * S, 2.6 * S)], 8, "bulb", 1.5)
        stem = walk(base + UP * 9.0 * S, lambda t: UP + o * 0.12 * t, high, 5.8)
        stalk(f, stem, lambda t: 3.6 * S, "stem")
        p, g = tip(stem)
        n = 16                                                   # one whole turn and a quarter, drifting sideways so it clears itself
        loop = walk(p, lambda t, o=o, v=v: UP * math.cos(1.32 * TAU * t) + o * math.sin(1.32 * TAU * t) + v * 0.24, n, 1.32 * TAU * R / n)
        stalk(f, loop, lambda t: (3.4 - 0.9 * t) * S, "stem")
        q, d = tip(loop)
        lathe(f, q, d, [(0, 1.4 * S), (2.6 * S, 4.4 * S), (7.0 * S, 4.6 * S), (12.0 * S, 1.9 * S)], 7, "bud", 1.3)
        beak = walk(q + d * 11.8 * S, lambda t, d=d: d + UP * 0.7 * t, 4, 5.4 * S)
        stalk(f, beak, lambda t: (2.2 - 1.6 * t) * S, "beak", False)
        for i in range(4):                                       # strap leaves folded down the middle
            b = polar(1, turn + 0.8 + i * TAU / 4)
            c = stem[min(i, len(stem) - 1)][0]
            strap = walk(c + b * 2.2, lambda t, b=b: b * (0.5 + 1.0 * t) + UP * (1.3 - 2.5 * t), 6, 5.8 * S)
            w = W.unit(W.np.cross(UP, b))
            for c2, g2, L, t in strap:
                m = W.unit(W.np.cross(g2, w))
                for s in (-1, 1):
                    a = W.unit(w * s + m * (0.5 if float(W.np.dot(m, UP)) > 0 else -0.5))
                    f.plate(c2 + a * 1.9 * S, W.unit(W.np.cross(g2, a)), g2, (0.9, (3.6 - 2.4 * t) * S, L * 0.96), "leaf")
    return f.finish(12.0, heart=ROOM)


def spindle_berry():
    """Spindle fruit: pink caps of four plump lobes, split open underneath, an orange seed let down out of each one."""
    f = Figure()
    side, wob = polar(1, 0.5), polar(1, 0.5 + math.pi / 2)
    lean = lambda t: 1.65 * max(0.0, (t - 0.15) / 0.85)
    bough = walk(side * -15.0 - UP * 13.0, lambda t: UP * math.cos(lean(t)) + side * math.sin(lean(t)) + wob * 0.15 * math.sin(6 * t), 22, 5.8)
    stalk(f, bough, lambda t: 4.6 - 2.2 * t, "bough")
    for j, a, S, long in ((9, 1.0, 1.1, 3), (13, -1.0, 1.3, 4), (17, 1.0, 1.25, 4), (20, -1.0, 1.05, 3)):
        c, g = bough[j][0], bough[j][1]
        e = W.unit(wob * a + g * 0.3)
        hang = walk(c + e * 1.6, lambda t, e=e: e * (1.5 - 1.6 * t) - UP * (0.2 + 1.4 * t), long, 5.4)
        stalk(f, hang, lambda t: 1.3, "stem", False)
        p, h = tip(hang)
        x, z = frame(h)
        for i in range(4):                                       # a lobe: an outer face and two sides meeting in a ridge
            b = ring(h, x, z, i * TAU / 4)
            t = W.unit(W.np.cross(h, b))
            for (h0, r0), (h1, r1), w in (((0.0, 2.0), (3.2, 8.6), 5.4), ((3.2, 8.6), (10.6, 10.4), 8.8), ((10.6, 10.4), (14.4, 7.6), 6.6)):
                m = p + (h * (h0 + h1) * 0.5 + b * (r0 + r1) * 0.5) * S
                d = W.unit(h * (h1 - h0) + b * (r1 - r0))
                L = math.hypot(h1 - h0, r1 - r0) * 0.95 * S
                for s in (-1, 1):
                    q = W.unit(t * s - b * 0.42)
                    q = W.unit(q - d * float(W.np.dot(q, d)))
                    f.plate(m + q * w * 0.5 * S, W.unit(W.np.cross(d, q)), d, (1.2, w * S, L), "lobe")
        thread = walk(p + h * 4.0 * S, lambda t, h=h: h, 3, 5.0 * S)
        stalk(f, thread, lambda t: 1.0, "thread", False)
        lathe(f, tip(thread)[0], h, [(0, 1.2 * S), (2.2 * S, 4.2 * S), (6.2 * S, 4.2 * S), (8.6 * S, 1.0 * S)], 7, "seed", 1.2)
        for s in (-1, 1):
            blade(f, c + wob * s * 1.8, W.unit(wob * s * 0.9 + g * 0.8 + UP * 0.6), W.unit(UP + side * 0.1), 21.0 * S, 5.6 * S)
    blade(f, tip(bough)[0], tip(bough)[1], W.unit(UP + side * 0.3), 20.0, 5.6)
    return f.finish(12.0, heart=ROOM)


def asparagus():
    """Asparagus: fat spears straight out of the ground, a few scales pressed to the shaft, a tight scaled tip on each."""
    f = Figure()
    for i, (turn, far, high, S, tilt) in enumerate(((0.3, 13.5, 8, 1.15, 0.05), (1.9, 20.0, 5, 1.0, 0.16), (3.2, 15.0, 11, 1.2, 0.06), (4.4, 22.0, 3, 0.95, 0.22), (5.4, 21.0, 7, 0.9, 0.14))):
        o = polar(1, turn)
        ax = W.unit(UP + o * tilt)
        p = o * far - UP * 13.0
        x, z = frame(ax)
        H, R = high * 5.8, 5.0 * S
        walk_ = walk(p, lambda t, ax=ax: ax, high, 5.8)
        stalk(f, walk_, lambda t: 3.0, "core")
        lathe(f, p, ax, [(H * k / high, R * (1.0 - 0.10 * k / high)) for k in range(high + 1)], 8, "shaft", 1.3)
        for k in range(1, high - 1, 2):                          # a scale lies up the shaft every so often
            b = ring(ax, x, z, k * GOLD)
            d = W.unit(ax + b * 0.16)
            f.plate(p + ax * (k * 5.8 + 3.0) + b * (R + 1.6), W.unit(b - d * float(W.np.dot(b, d))), d, (5.4 * S, 1.2, 7.6 * S), "scale")
        c = p + ax * H                                           # the tip: rings of scales, each ring inside the one below
        for k, (h, r, n, w, lift) in enumerate(((1.0, 5.6, 5, 6.2, 0.10), (6.6, 5.4, 5, 5.6, -0.12), (12.0, 4.2, 4, 5.0, -0.30), (17.0, 2.4, 3, 3.8, -0.42))):
            for q in range(n):
                b = ring(ax, x, z, (q + 0.5 * (k % 2)) * TAU / n)
                d = W.unit(ax + b * lift)
                f.plate(c + (ax * (h + 3.4) + b * r) * S, W.unit(b - d * float(W.np.dot(b, d))), d, (w * S, 1.3, 8.0 * S), "scale")
        f.plate(c + ax * 11.0 * S, x, ax, (3.4 * S, 3.4 * S, 20.0 * S), "core", False)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "SolomonsSeal": (solomons_seal, "an arched stem with leaves held up along the top and white bells in pairs beneath",
        "It bows to everyone, and rings the bells itself. Each element is its own plant."),
    "Asparagus": (asparagus, "five fat spears with scales pressed to the shaft and tight pointed tips",
        "Up overnight, all five, and pretending to have been here for years. Each element is its own plant."),
    "GarlicScape": (garlic_scape, "smooth stems that loop the loop before their pointed buds",
        "Every stem does one loop. Nobody has asked it to stop. Each element is its own plant."),
    "SpindleBerry": (spindle_berry, "a bough of four-lobed pink fruit, each letting an orange seed down on a thread",
        "Pink outside, orange inside, and not at all sorry. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
