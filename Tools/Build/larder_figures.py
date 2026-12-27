#!/usr/bin/env python3
"""Plants off the midwinter table: a holly sprig, a poinsettia and an avocado (FigureFlora).

    python3 Tools/Build/larder_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

The poinsettia and the avocado stand on the ground; the holly is a cut sprig and suits any place. Written into the game by author_figure_flora_assets.py. The crystal is at the origin
and +y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from market_figures import bent, blade
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def ball(f, c, r, part, n=7, axis=UP):
    """A berry: three hoops of plates."""
    lathe(f, [c - axis * r * 0.92, c - axis * r * 0.38, c + axis * r * 0.38, c + axis * r * 0.92], [r * 0.40, r * 0.93, r * 0.93, r * 0.40], n, 1.6, part, 0.94)


def holly_leaf(f, p, d, up, long, wide, teeth, bend):
    """A holly leaf: a broad blade, the edge pulled out into a spine at every tooth and scooped in between."""
    steps = teeth * 3
    step = long / steps
    for j in range(steps):
        t = (j + 0.5) / steps
        d = W.unit(d - UP * bend / steps)
        q = p + d * step
        side = W.unit(np.cross(d, up))
        n = W.unit(np.cross(side, d))
        tooth = j % 3 == 1
        half = wide * math.sin(math.pi * (0.16 + 0.78 * t)) ** 0.7 * (1.0 if tooth else 0.66)
        bar(f, p, q, n, 2.6, 2.4, "vein")
        for s in (-1, 1):
            e = W.unit(side * s + n * (0.34 if tooth else 0.22))
            m = (p + q) / 2
            for w in (0.25, 0.75):
                f.plate(m + e * (1.4 + half * w), W.unit(np.cross(d, e)), d, (half * 0.48, 1.2, step * 0.95), "leaf")
            if tooth:
                a = m + e * (1.0 + half)
                bar(f, a, a + W.unit(e + d * 0.7 + n * 0.4) * 6.0, n, 2.6, 1.6, "spine")
        p = q
    bar(f, p, p + d * 7.0, up, 2.6, 1.6, "spine")


def holly():
    """A holly sprig: broad stiff leaves scooped between their spines, and a bunch of berries where they meet."""
    f = Figure()
    stem = [polar(62.0, 2.4, -86.0), polar(44.0, 2.3, -74.0), polar(26.0, 2.2, -58.0), polar(10.0, 2.0, -43.0), UP * -29.0]
    P, r = bent(stem[::-1], [2.6, 2.6, 2.8, 3.2, 3.8])
    lathe(f, P, r, 5, 1.8, "twig", root=True)
    for i in range(3):          # three leaves where the berries are
        a = i * TAU / 3 + 0.35
        d = W.unit(polar(1.0, a) + UP * 0.36)
        p = UP * -32.0 + polar(2.6, a)
        bar(f, p, p + d * 9.0, UP, 2.8, 2.2, "twig")
        holly_leaf(f, p + d * 9.0, d, UP, 78.0, 23.0, 4, 0.5)
    for k, s in ((4, 1), (6, -1)):          # and two down the twig, one a side
        along = W.unit(P[k + 1] - P[k])
        side = W.unit(np.cross(along, UP)) * s
        d = W.unit(side + along * 0.55 + UP * 0.25)
        p = P[k] + side * 2.6
        bar(f, p, p + d * 8.0, UP, 2.8, 2.2, "twig")
        holly_leaf(f, p + d * 8.0, d, UP, 58.0, 18.0, 3, 0.5)
    for i in range(6):          # the berries, tucked down among them
        a = i * TAU / 6 + 0.35
        c = polar(19.0, a, -17.0 if i % 2 else -10.0)
        bar(f, UP * -29.0 + polar(2.4, a), c - W.unit(c + UP * 29.0) * 7.0, polar(1.0, a), 2.0, 1.8, "stalk")
        ball(f, c, 8.4, "berry", 8)
    return f.finish(12.0, heart=ROOM)


def bract(f, p, d, up, long, wide, steps, bend):
    """A poinsettia bract: narrow at the foot, one shoulder a side, then a long point."""
    step = long / steps
    for j in range(steps):
        t = (j + 0.5) / steps
        d = W.unit(d - UP * bend / steps)
        q = p + d * step
        side = W.unit(np.cross(d, up))
        n = W.unit(np.cross(side, d))
        half = wide * (0.30 + 1.45 * t if t < 0.46 else max(0.10, 1.0 - 1.62 * (t - 0.42)))
        bar(f, p, q, n, 2.0, 2.0, "vein")
        for s in (-1, 1):
            e = W.unit(side * s + n * 0.20)
            f.plate((p + q) / 2 + e * (1.2 + half / 2), W.unit(np.cross(d, e)), d, (half, 1.1, step * 0.95), "bract")
        p = q
    bar(f, p, p + d * 6.0, up, 1.9, 1.5, "vein")


def poinsettia():
    """A poinsettia: three tiers of long pointed bracts laid out like a star, a knot of little cups at the middle, green leaves below."""
    f = Figure()
    lathe(f, *bent([UP * -26.0, polar(2.0, 1.0, -46.0), polar(3.0, 3.0, -72.0), polar(2.0, 5.0, -104.0)], [3.6, 3.4, 3.8, 5.0]), 6, 2.0, "stem", root=True)
    for n, y, lift, long, wide, off, bend in ((5, -22.0, 0.55, 40.0, 11.0, 0.0, 0.5), (6, -28.0, 0.22, 60.0, 15.0, 0.4, 0.5), (7, -35.0, -0.02, 76.0, 17.0, 0.1, 0.4)):
        for i in range(n):
            a = off + i * TAU / n
            d = W.unit(polar(1.0, a) + UP * lift)
            p = UP * y + polar(3.6, a)
            bar(f, p, p + d * 6.0, UP, 2.4, 2.0, "stem")
            bract(f, p + d * 6.0, d, UP, long, wide, 7, bend)
    for i in range(6):          # the true flowers: small cups, each with its one yellow gland
        a = i * TAU / 6 + 0.3
        c = polar(15.0, a, -11.0)
        bar(f, UP * -27.0 + polar(2.0, a), c - UP * 4.0, polar(1.0, a), 1.8, 1.6, "stalk")
        lathe(f, [c - UP * 4.0, c + UP * 1.0, c + UP * 6.0], [2.4, 5.4, 4.0], 7, 1.6, "cup")
    for k in range(6):          # leaves
        a = k * 2.4
        p = polar(3.2, a, -50.0 - 7.0 * k)
        d = W.unit(polar(1.0, a) + UP * 0.25)
        bar(f, p, p + d * 9.0, UP, 2.0, 1.8, "stem")
        blade(f, p + d * 9.0, d, UP, 44.0, 14.0, 5, 0.9)
    return f.finish(12.0, heart=ROOM)


def avocado():
    """An avocado: a pear-shaped fruit cut open on its stalk, thick-fleshed, with the crystal sitting where its stone was."""
    f = Figure()
    X, Z = polar(1.0, 0.0), -polar(1.0, math.pi / 2)
    prof = ((-36.0, 5.0), (-32.0, 16.0), (-24.0, 25.0), (-13.0, 30.5), (-1.0, 32.0), (11.0, 30.0), (22.0, 25.0), (33.0, 18.5), (44.0, 14.0), (53.0, 10.0), (59.0, 4.0))
    N = 11
    for (h0, r0), (h1, r1) in zip(prof, prof[1:]):          # the skin of the back half
        for i in range(N):
            b = (-0.5 + (i + 0.5) / N) * math.pi
            o = X * math.sin(b) - Z * math.cos(b)
            bar(f, UP * h0 + o * r0, UP * h1 + o * r1, o, max(1.8, math.pi * (r0 + r1) / 2 / N * 0.94), 2.2, "skin", h0 == -36.0 and i == N // 2)
    rim = [(X * s * r + UP * h) for s, side in ((1, prof), (-1, prof[::-1])) for h, r in side]          # the cut face, from the skin in to the hollow
    M = 22
    hole = 17.0
    pts = np.array(rim + [rim[0]], float)
    ang = np.unwrap(np.arctan2(pts[:, 1], pts[:, 0]))
    rad = np.linalg.norm(pts, axis=1)
    for i in range(M):
        q = ang[0] + (i + 0.5) * TAU / M * (1 if ang[-1] > ang[0] else -1)
        R = float(np.interp(q, ang, rad)) if ang[-1] > ang[0] else float(np.interp(-q, -ang, rad))
        o = X * math.cos(q) + UP * math.sin(q)
        t = X * -math.sin(q) + UP * math.cos(q)
        r = hole
        while r < R - 1.5:
            e = min(R, r + 9.0)
            bar(f, o * r, o * e, Z, (r + e) / 2 * TAU / M * 0.93, 2.0, "flesh")
            r = e
    for j in range(3):          # the hollow the stone left
        l0, l1 = (j / 3) * 1.35, ((j + 1) / 3) * 1.35
        for i in range(12):
            q = (i + 0.5) * TAU / 12
            o = X * math.cos(q) + UP * math.sin(q)
            bar(f, (o * math.cos(l0) - Z * math.sin(l0)) * hole, (o * math.cos(l1) - Z * math.sin(l1)) * hole, W.unit(o * math.cos((l0 + l1) / 2) - Z * math.sin((l0 + l1) / 2)), hole * math.cos((l0 + l1) / 2) * TAU / 12 * 0.92, 1.8, "hollow")
    bough = [UP * 60.0, UP * 72.0 - X * 3.0, UP * 84.0 - X * 16.0, UP * 82.0 - X * 34.0, UP * 64.0 - X * 48.0, UP * 34.0 - X * 54.0, UP * -10.0 - X * 54.0, UP * -56.0 - X * 50.0, UP * -100.0 - X * 48.0]
    P, r = bent(bough, [2.2, 2.6, 3.0, 3.4, 3.8, 4.2, 4.8, 5.6, 7.0])
    lathe(f, P, r, 6, 2.0, "bough")
    for k, i in enumerate((3, 5, 7, 9, 11, 13, 15)):          # long plain leaves
        a = math.pi + (k % 3 - 1) * 1.15
        d = W.unit(polar(1.0, a) + UP * (0.55 - 0.08 * k))
        p = P[i] + polar(3.4, a)
        bar(f, p, p + d * 8.0, UP, 2.0, 1.8, "stalk")
        blade(f, p + d * 8.0, d, UP, 50.0, 11.0, 6, 1.1)
    # one still whole, on the other side of it
    top = P[1] + X * 4.0
    g = P[1] + X * 58.0 - UP * 20.0
    lathe(f, *bent([top, top + X * 16.0 + UP * 9.0, top + X * 34.0 + UP * 9.0, top + X * 49.0, g], [2.2, 2.0, 2.0, 1.9, 2.0], 8.0), 5, 1.7, "stalk")
    lathe(f, [g - UP * (h + 1.0) for h in (0.0, 6.0, 14.0, 22.0, 30.0, 38.0, 46.0, 54.0, 60.0)], [3.0, 8.0, 11.0, 14.0, 18.0, 21.0, 21.0, 16.0, 6.0], 11, 1.9, "skin", 0.93)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Holly": (holly, "a sprig of broad stiff leaves scooped between their spines, and a bunch of berries where they meet",
        "It arms the leaves a deer can reach, and leaves the high ones smooth. Each element is its own plant."),
    "Poinsettia": (poinsettia, "three tiers of long pointed bracts laid out like a star, with a knot of little cups at the middle",
        "The red part is leaves. The flowers are the crumbs in the middle. Each element is its own plant."),
    "Avocado": (avocado, "a pear-shaped fruit cut open on its stalk, with the crystal sitting where its stone was",
        "The stone was meant for something with a throat like a ground sloth's. It is still waiting. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
