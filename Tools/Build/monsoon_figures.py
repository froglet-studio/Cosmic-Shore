#!/usr/bin/env python3
"""Rowan, rice, larch and a sprig of gum (FigureFlora).

    python3 Tools/Build/monsoon_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from hedgerow_figures import around, leaflet
from holdfast_figures import NEAR, RIGHT, string, turned
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def ball(f, c, r, part):
    for z, m in ((0.55, 5), (-0.35, 6)):
        h = math.sqrt(1.0 - z * z)
        for i in range(m):
            d = turned(i, m, z)
            n = d * h + UP * z
            f.plate(c + n * r, n, flat(UP, n), (TAU * r * h / m * 0.88, 2.4, r * 1.0), part)


def rowan():
    """A spray of rowan: feathers of toothed leaflets in pairs, fanned out from the end of a twig, and under them a heavy flat-topped bunch of berries."""
    f = Figure()
    b = UP * 34.0 - NEAR * 16.0
    twig = [UP * 158.0 + RIGHT * 66.0 - NEAR * 16.0, UP * 112.0 + RIGHT * 46.0 - NEAR * 18.0, UP * 70.0 + RIGHT * 18.0 - NEAR * 18.0, b]
    string(f, twig, [9.0, 8.0, 7.0, 7.0], 0.95, "twig", root=True)
    for i, (t, long) in enumerate(((-2.02, 132.0), (2.02, 132.0), (-1.38, 124.0), (1.58, 118.0))):
        d0 = W.unit(UP * math.cos(t) + RIGHT * math.sin(t))
        e = 1.0 if t > 0 else -1.0
        pts = [b + d0 * long * q - UP * 26.0 * q * q + NEAR * (6.0 * q - 6.0 * (i // 2)) for q in np.linspace(0.0, 1.0, 9)]
        string(f, pts, [3.8] * 5 + [2.8] * 4, 0.9, "rib", step=8.5)
        for k in range(2, 9):
            p = pts[k]
            g = W.unit(pts[k] - pts[k - 1])
            if k == 8:
                leaflet(f, p, g, NEAR, 32.0, 14.0, 4)
                continue
            s = np.cross(NEAR, g)
            for v in (-1.0, 1.0):
                leaflet(f, p + s * v * 2.4, W.unit(s * v + g * 0.42), NEAR, 33.0 - 1.4 * abs(k - 4), 12.0, 4)
    hub = UP * -4.0 - NEAR * 16.0          # the bunch
    string(f, [b, hub], [6.0, 5.4], 0.9, "stalk")
    for i in range(6):
        d = turned(i, 6, 0.2)
        m = hub + d * 38.0 - UP * 24.0 + NEAR * 14.0
        string(f, [hub, hub + d * 14.0 - UP * 8.0 + NEAR * 5.0, m], [4.0, 3.4, 3.0], 0.9, "stalk")
        for j in range(3):
            o = turned(j, 3, i) * 14.0
            c = m + o - UP * (19.0 + 7.0 * (j % 2))
            string(f, [m, m + o * 0.6 - UP * 8.0], [2.0, 2.0], 1.0, "stalk", step=9.0)
            ball(f, c, 8.2, "berry")
    for j in range(4):          # and the ones that hang below
        o = turned(j, 4, 0.6) * 15.0
        c = hub - UP * 66.0 + o + NEAR * 14.0
        string(f, [hub - UP * 26.0 + o * 0.4 + NEAR * 10.0, c + UP * 12.0], [2.2, 2.0], 1.0, "stalk", step=9.0)
        ball(f, c, 8.2, "berry")
    string(f, [hub, hub - UP * 28.0 + NEAR * 10.0], [4.0, 3.0], 0.9, "stalk")
    return f.finish(18.0, heart=ROOM)


def rice():
    """Ears of rice, ripe: three thin stems, each bowed right over by a long loose ear, the fat grains hanging in pairs on short threads, with a long narrow leaf standing past each."""
    f = Figure()
    foot = UP * -168.0
    for i, (lean, high, far, z) in enumerate(((0.0, 268.0, 1.0, 0.0), (-26.0, 214.0, -1.0, 12.0), (20.0, 168.0, 1.0, -14.0))):
        b = foot + RIGHT * lean * 0.16 + NEAR * z * 0.3
        top = foot + RIGHT * (lean * 1.5) + UP * high + NEAR * z
        string(f, [b, b * 0.42 + top * 0.58 + RIGHT * far * (-24.0 if i == 0 else -5.0), top], [4.6, 4.2, 3.4], 0.95, "stem", root=(i == 0), step=10.5)
        s = RIGHT * far
        bow = [top, top + s * 20.0 + UP * 19.0, top + s * 48.0 + UP * 20.0, top + s * 76.0 - UP * 2.0, top + s * 92.0 - UP * 40.0, top + s * 98.0 - UP * 82.0]
        string(f, bow, [3.2, 3.0, 2.8, 2.6, 2.2, 2.0], 0.9, "stem", step=9.0)
        for k in range(17):
            u = (0.16 + 0.84 * k / 16) * 5.0
            j = min(4, int(u))
            p = bow[j] * (1 - (u - j)) + bow[j + 1] * (u - j)
            g = W.unit(bow[j + 1] - bow[j])
            a = np.cross(NEAR, g)
            for e in (-1.0, 1.0):
                q = p + a * e * 8.5 + g * 5.0 - UP * 5.0 + NEAR * 3.0 * (-1) ** k
                string(f, [p, q], [1.4, 1.4], 1.0, "thread", step=9.0)
                h = W.unit(g * 0.9 - UP * 0.8 + a * e * 0.35)
                n = flat(NEAR, h)
                f.plate(q + h * 5.6, n, h, (6.6, 4.6, 6.2), "grain")
                f.plate(q + h * 11.4, n, h, (3.4, 3.0, 4.6), "grain")
        q = b * 0.52 + top * 0.48 + RIGHT * far * (-20.0 if i == 0 else -5.0)          # its one long leaf, on the other side
        string(f, [q, q - s * 24.0 + UP * 54.0, q - s * 58.0 + UP * 84.0, q - s * 96.0 + UP * 74.0], [4.0, 8.0, 7.0, 2.2], 0.32, "leaf", step=11.5)
    for x in (-1.0, 1.0):
        string(f, [foot + UP * 8.0, foot + RIGHT * x * 26.0 + UP * 66.0, foot + RIGHT * x * 66.0 + UP * 96.0, foot + RIGHT * x * 104.0 + UP * 78.0], [4.0, 7.0, 6.0, 2.0], 0.32, "leaf", step=11.5)
    return f.finish(19.0, heart=ROOM)


def larch():
    """A larch twig in spring: soft needles in round tufts, each on its own knob along the bare drooping twig, and small upright cones like wooden roses between them."""
    f = Figure()
    twig = [RIGHT * -158.0 + UP * 52.0, RIGHT * -96.0 + UP * 34.0, RIGHT * -34.0 + UP * 20.0, RIGHT * 34.0 + UP * 2.0, RIGHT * 94.0 - UP * 26.0, RIGHT * 146.0 - UP * 66.0]
    twig = [p - NEAR * 12.0 - UP * 22.0 for p in twig]
    string(f, twig, [9.0, 8.0, 7.4, 6.6, 5.6, 4.6], 0.95, "twig", root=True)
    side = [twig[2], twig[2] + RIGHT * 14.0 - UP * 46.0 + NEAR * 6.0, twig[2] + RIGHT * 42.0 - UP * 96.0 + NEAR * 10.0]
    string(f, side, [6.0, 5.0, 4.0], 0.95, "twig")

    def at(line, u):
        j = min(len(line) - 2, int(u))
        g = W.unit(line[j + 1] - line[j])
        return line[j] * (1 - (u - j)) + line[j + 1] * (u - j), g

    def tuft(line, u, v, size=1.0):
        p, g = at(line, u)
        a = np.cross(NEAR, g) * v
        string(f, [p, p + a * 11.0], [6.4, 7.0], 0.95, "knob", step=6.0)
        c = p + a * 12.0
        b = np.cross(a, g)
        for r, m, o in ((0.62, 7, 0.0), (1.28, 10, 0.3)):
            for k in range(m):
                t = TAU * k / m + o
                d = W.unit(a * math.cos(r) + (g * math.cos(t) + b * math.sin(t)) * math.sin(r))
                string(f, [c, c + d * 34.0 * size], [2.4, 1.6], 1.0, "needle", step=11.5)

    def cone(line, u, size=1.0):
        p, g = at(line, u)
        string(f, [p, p + UP * 12.0], [6.0, 5.0], 0.95, "knob", step=6.0)
        c = p + UP * 12.0
        for i in range(5):
            r = (10.0, 15.5, 16.0, 12.5, 7.0)[i] * size
            m = (6, 8, 8, 7, 5)[i]
            for k in range(m):
                d = turned(k, m, i * 0.5 * TAU / m)
                n = W.unit(d - UP * 0.35)
                f.plate(c + d * r + UP * (6.0 + 9.6 * i) * size, n, flat(UP + d * 0.35, n), (TAU * r / m * 0.94, 2.4, 13.0 * size), "scale")
        string(f, [c, c + UP * 46.0 * size], [4.0, 3.0], 0.95, "core")

    for u, v in ((0.35, -1.0), (0.62, 1.0), (1.35, -1.0), (2.45, -1.0), (2.72, 1.0), (3.45, -1.0), (4.0, 1.0), (4.5, -1.0), (4.95, 1.0)):
        tuft(twig, u, v)
    for u, v in ((0.75, -1.0), (1.2, 1.0), (1.7, -1.0), (1.95, 1.0)):
        tuft(side, u, v, 0.85)
    cone(twig, 1.12)
    cone(twig, 1.75, 0.9)
    cone(twig, 3.35)
    return f.finish(18.0, heart=ROOM)


def gum():
    """A sprig of gum tree: long leaves curved like sickles, all hanging edge down, with a bunch of blossom like powder puffs and a bunch of gum nuts like little bells."""
    f = Figure()
    twig = [UP * 164.0 - RIGHT * 48.0 - NEAR * 12.0, UP * 112.0 - RIGHT * 20.0 - NEAR * 14.0, UP * 60.0 - NEAR * 14.0, UP * 22.0 + RIGHT * 4.0 - NEAR * 14.0]
    string(f, twig, [8.4, 7.6, 6.4, 5.0], 0.95, "twig", root=True)
    for p, v, a, long in ((twig[1] + UP * 18.0, -1.0, 0.95, 150.0), (twig[1], 1.0, 1.10, 158.0), (twig[2], -1.0, 0.80, 162.0), (twig[2] - UP * 6.0, 1.0, 0.72, 156.0), (twig[3], 0.6, 0.10, 150.0)):
        out = RIGHT * v
        n0 = NEAR
        rows = 13
        q0 = p
        d = W.unit(out * math.sin(a) * 1.4 - UP * 0.25)
        string(f, [p, p + d * 14.0], [3.4, 3.4], 0.9, "stalk", step=8.0)
        c = p + d * 14.0
        for i in range(rows):          # bends down, then hooks back in at the tip
            q = (i + 0.5) / rows
            t = a * 1.35 * (1.0 - q) ** 1.5 - 0.42 * max(0.0, q - 0.55) / 0.45
            g = W.unit(out * math.sin(t) - UP * math.cos(t))
            st = long / rows
            c = c + g * st
            w = 24.0 * math.sin(math.pi * (0.10 + 0.86 * q)) ** 0.8
            m = 2 if w > 11.0 else 1
            s = np.cross(n0, g)
            for k in range(m):
                x = ((k + 0.5) / m - 0.5) * w
                f.plate(c + s * x + NEAR * abs(x) * 0.3, W.unit(n0 - s * 0.25 * (1 if x > 0 else -1 if x < 0 else 0)), g, (w / m * 0.93, 1.9, st * 0.95), "leaf")
    hub = twig[2] + NEAR * 8.0          # the blossom: powder puffs
    for x, y, z in ((-34.0, 26.0, 16.0), (30.0, 30.0, 14.0), (-2.0, 4.0, 34.0)):
        c = hub + RIGHT * x + UP * y + NEAR * z
        string(f, [twig[2], c], [3.4, 5.4], 0.9, "stalk")
        a = W.unit(c - hub + NEAR * 16.0)
        b1 = W.unit(np.cross(a, UP + RIGHT * 0.2))
        b2 = np.cross(a, b1)
        for r, m in ((0.5, 7), (1.05, 12), (1.6, 13)):
            for k in range(m):
                t = TAU * (k + r) / m
                d = W.unit(a * math.cos(r) + (b1 * math.cos(t) + b2 * math.sin(t)) * math.sin(r))
                string(f, [c, c + d * 21.0], [1.6, 1.5], 1.0, "thread", step=10.5)
                f.plate(c + d * 23.5, d, flat(UP, d) if abs(d[1]) < 0.9 else flat(RIGHT, d), (3.4, 3.4, 3.4), "tip")
    n0 = twig[3] + RIGHT * 0.0          # the nuts: open bells with a rim
    for k in range(5):
        d = turned(k, 5, 0.4)
        e = n0 + d * 24.0 - UP * 20.0 + NEAR * 6.0
        string(f, [n0, n0 + d * 12.0 - UP * 5.0, e], [3.2, 3.2, 4.0], 0.9, "stalk", step=8.0)
        for h, r in ((4.0, 6.0), (12.0, 9.0), (20.0, 9.4), (25.0, 12.0)):
            for i in range(6):
                o = turned(i, 6, k)
                f.plate(e - UP * h + o * r, o, UP, (TAU * r / 6 * 0.93, 2.4, 7.4 if h < 24 else 3.4), "nut")
    return f.finish(18.0, heart=ROOM)


SPECIES = {
    "Rowan": (rowan, "feathers of leaflets in pairs, fanned from the end of a twig, over a heavy bunch of berries",
        "Planted by the door to keep something out. Nobody has seen what, so it works. Each element is its own plant."),
    "Rice": (rice, "three thin stems, each bowed right over by a long loose ear with fat grains hanging in pairs",
        "The fuller it gets the lower it bows. Each element is its own plant."),
    "Larch": (larch, "soft needles in round tufts along a bare drooping twig, with small upright cones like wooden roses",
        "The only one of the firs that undresses. It is not sorry in April. Each element is its own plant."),
    "GumSprig": (gum, "long sickle leaves hanging edge down, with blossom like powder puffs and nuts like little bells",
        "It turns its leaves edge on to the sun and offers you no shade at all. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
