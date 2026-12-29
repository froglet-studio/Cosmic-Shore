#!/usr/bin/env python3
"""Old wood: a hollow oak, a bristlecone pine and a coppice stool (FigureFlora).

    python3 Tools/Build/old_wood_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

All of them stand on the ground. The hollow oak and the coppice grow right round the crystal, so it shows from inside them.
Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from crop_figures import tip
from flora_figure import TAU, Figure, polar
from garden_figures import frame, stalk
from pod_figures import lathe
from showy_figures import ring
from wild_figures import ROOM, UP, walk
import world as W

GOLD = 2.39996


def tuft(f, p, g, S, part="leaf", n=6):
    """A clump of leaves: broad plates laid out round the end of a branch, and one over the top."""
    x, z = frame(g)
    for i in range(n):
        b = ring(g, x, z, i * TAU / n)
        e = W.unit(b + g * 0.35 + UP * 0.25)
        m = W.unit(g - e * float(W.np.dot(g, e)))
        f.plate(p + b * 4.6 * S + g * 1.0 * S, m, e, (6.0 * S, 1.3, 7.4 * S), part)
        e2 = W.unit(b * 0.55 + g)
        m2 = W.unit(b - e2 * float(W.np.dot(b, e2)))
        f.plate(p + b * 2.6 * S + g * 6.0 * S, m2, e2, (4.6 * S, 1.3, 6.4 * S), part)


def hollow_oak():
    """A hollow oak: a huge open trunk with a doorway in it, a few stout limbs, and the crystal alight inside."""
    f = Figure()
    n = 13
    door = 4.9
    R = lambda y: 15.6 + 5.4 * max(0.0, (-4.0 - y) / 9.0) ** 1.6 + 1.6 * max(0.0, (y - 26.0) / 10.0)
    rows = 8
    for i in range(n):
        a = door + i * TAU / n
        near = min(i, n - i)                                     # how many staves from the doorway
        high = rows + (1 if i % 3 == 0 else 0) - (1 if i % 4 == 1 else 0)          # a broken rim
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        y0 = -13.0
        for j in range(high):
            y = y0 + 5.6 * j
            if (near == 0 and j < 5) or (near == 1 and j < 4):   # the doorway, and its arch
                continue
            r0, r1 = R(y), R(y + 5.6)
            p0, p1 = b * r0 + UP * y, b * r1 + UP * (y + 5.6)
            d = W.unit(p1 - p0)
            wide = TAU * (r0 + r1) * 0.5 / n
            f.plate((p0 + p1) * 0.5, W.unit(b - d * float(W.np.dot(b, d))), d, (wide * 0.90, 2.6 + (i % 2) * 0.9, 5.4), "bark", j == 0)
    for i in range(n):                                           # roots that run out from between the staves
        if i in (0,) or i % 2:
            continue
        b, v = polar(1, door + i * TAU / n), polar(1, door + i * TAU / n + math.pi / 2)
        root = walk(b * 20.6 - UP * 11.4, lambda t, b=b, v=v, i=i: b - UP * 0.22 * (1 - t) + v * 0.4 * math.sin(3 * t + i), 3, 5.4)
        stalk(f, root, lambda t: 4.0 - 2.2 * t, "root", False)
    for i, long in ((2, 5), (5, 7), (8, 6), (11, 5)):            # limbs off the rim
        a = door + i * TAU / n
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        limb = walk(b * 17.0 + UP * 30.0, lambda t, b=b, v=v, i=i: b * (0.9 - 0.2 * t) + UP * (0.55 + 0.6 * t) + v * 0.5 * math.sin(4 * t + i), long, 5.8)
        stalk(f, limb, lambda t: 6.0 - 3.2 * t, "limb", False)
        tuft(f, tip(limb)[0], tip(limb)[1], 1.25)
        c = limb[long // 2][0]
        for s in (-1, 1):
            twig = walk(c + v * s * 2.6, lambda t, v=v, s=s: v * s + UP * 0.8 * t + b * 0.3, 3, 5.4)
            stalk(f, twig, lambda t: 2.8 - 1.2 * t, "limb", False)
            tuft(f, tip(twig)[0], tip(twig)[1], 0.85, n=5)
    return f.finish(12.0, heart=ROOM)


def bristlecone():
    """A bristlecone pine: a stump of twisted, polished wood, mostly dead, with bare spikes and one living bough of bottle brushes."""
    f = Figure()
    o = polar(1, 0.6)
    core = walk(o * 15.0 - UP * 13.0, lambda t: UP - o * (0.55 * t) + polar(0.18 * math.sin(4 * t), 2.2), 11, 5.6)
    stalk(f, core, lambda t: 4.6 - 2.0 * t, "core")
    for q in range(5):                                           # the grain, wound round the trunk like a wrung cloth
        prev = None
        for j, (c, g, L, t) in enumerate(core):
            x, z = frame(g)
            r = 6.0 - 3.0 * t
            at = c - g * L * 0.5 + ring(g, x, z, q * TAU / 5 + 0.42 * j) * r
            if prev is not None:
                d = W.unit(at - prev[0])
                m = W.unit(prev[1] - d * float(W.np.dot(prev[1], d)))
                f.plate((at + prev[0]) * 0.5, m, d, (4.2 - 1.8 * t, 2.2, float(W.np.linalg.norm(at - prev[0])) * 0.96), "grain")
            prev = (at, W.unit(at - (c - g * L * 0.5)))
    for j, a, long in ((4, 2.2, 3), (6, 5.0, 4), (8, 3.4, 4), (9, 0.6, 3), (10, 4.2, 5)):          # dead spikes
        c = core[j][0]
        d = polar(1, a)
        spike = walk(c + d * 4.0, lambda t, d=d, j=j: d * (1.0 - 0.5 * t) + UP * (0.5 + 1.0 * t) + polar(0.4 * math.sin(3 * t + j), a + 1.57), long, 5.6)
        stalk(f, spike, lambda t: 2.6 - 2.0 * t, "spike", False)
    d, v = polar(1, 1.7), polar(1, 1.7 + math.pi / 2)            # the one that is alive
    bough = walk(core[5][0] + d * 5.0, lambda t: d + UP * (0.1 + 0.9 * t) + v * 0.35 * math.sin(4 * t), 6, 5.8)
    stalk(f, bough, lambda t: 3.6 - 1.4 * t, "bough", False)
    for j, s in ((1, 1), (2, -1), (3, 1), (4, -1), (5, 1), (5, 0)):
        e = W.unit(v * s + d * 0.5 + UP * 0.5) if s else bough[5][1]
        brush = walk((bough[j][0] + v * s * 2.2) if s else tip(bough)[0], lambda t, e=e: e + UP * 0.35 * t, 4, 5.4)
        stalk(f, brush, lambda t: 1.4, "bough", False)
        for c, g, L, t in brush:                                 # needles all round, laid along the twig
            x, z = frame(g)
            for q in range(6):
                b = ring(g, x, z, q * TAU / 6 + 3 * t)
                n = W.unit(b + g * 0.7)
                f.plate(c + b * 2.6 + g * 1.0, W.unit(W.np.cross(g, b)), n, (1.0, 1.0, 5.4 - 1.2 * t), "needle")
    return f.finish(12.0, heart=ROOM)


def coppice():
    """A coppice stool: a ring of stumps cut many times, and out of it a crowd of straight poles, with the crystal in the middle."""
    f = Figure()
    n = 8
    for i in range(n):
        a = 0.3 + i * TAU / n
        b, v = polar(1, a), polar(1, a + math.pi / 2)
        S = (1.0, 0.8, 1.15, 0.9)[i % 4]
        ax = W.unit(UP + b * 0.25)
        foot = b * 18.4 - UP * 13.0
        H = 10.6 * S
        stalk(f, walk(foot, lambda t, ax=ax: ax, 2, H * 0.5), lambda t: 4.4 * S, "stool")
        lathe(f, foot, ax, [(0, 6.6 * S), (H * 0.45, 4.9 * S), (H, 5.6 * S)], 7, "bark", 1.9)          # gnarled, and swollen at the lip
        p = foot + ax * H
        for q in range(2):
            s = 1 if q else -1
            high = 7 + (i * 5 + q * 3) % 5
            at = p + v * s * 2.5 * S + b * (1.0 if q else -1.3) + UP * 0.4
            pole = walk(at, lambda t, b=b, v=v, s=s: UP + b * (0.16 + 0.10 * t) + v * s * 0.10, high, 5.8)
            stalk(f, pole, lambda t: 2.4 - 1.0 * t, "pole", False)
            for j in range(3, high):                             # leaves in pairs up the pole, small ones at the top
                c, g = pole[j][0], pole[j][1]
                e0 = polar(1, a + s * 0.9 + j * 1.57)
                for w in (-1, 1):
                    e = W.unit(e0 * w + UP * 0.55)
                    f.plate(c + e0 * w * 1.0 + e * 4.0, W.unit(UP - e * float(W.np.dot(UP, e))), e, (4.6 - 0.12 * j, 1.1, 6.6), "leaf")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "HollowOak": (hollow_oak, "a huge open trunk with a doorway, and the crystal alight inside it",
        "The door has always been open. Nobody remembers it being a door. Each element is its own plant."),
    "Bristlecone": (bristlecone, "a twist of polished wood, mostly dead, with one bough still green",
        "Older than anyone you know, and all but finished for the last thousand years. Each element is its own plant."),
    "Coppice": (coppice, "a ring of old stumps with a crowd of straight poles growing out of them",
        "Cut to the ground nine times. This is the tenth answer. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
