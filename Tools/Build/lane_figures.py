#!/usr/bin/env python3
"""Plants somebody has been at: a tunnel of living willow, a tree with a swing and a barrow full of flowers (FigureFlora).

    python3 Tools/Build/lane_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def willow_tunnel():
    """A tunnel of living willow: rods planted in two rows, bent over to meet and tied, two sets of slanting rods woven through them, level rods along the sides, a clear way down the middle and leaves lying thick over the roof."""
    f = Figure()
    along = W.unit(NEAR * 0.93 + RIGHT * 0.36)
    across = W.unit(np.cross(UP, along))
    low, wide, high, long = -76.0, 78.0, 150.0, 190.0

    def at(t, q):          # t from foot to foot, q from end to end
        a = math.pi * t
        side = -math.cos(a)
        return across * side * wide * (1.0 + 0.10 * math.sin(a)) + UP * (low + high * math.sin(a) ** 0.72) + along * (q - 0.5) * long
    hoops = 8
    for k in range(hoops):
        q = k / (hoops - 1)
        thick = 7.4 if k in (0, hoops - 1) else 5.6
        for e in ((-3.4, 3.4) if k in (0, hoops - 1) else (0.0,)):
            string(f, [at(t / 12, q) + along * e for t in range(13)], [thick] * 13, 0.9, "rod", step=9.0, root=(k == 0 and e < 0))
    for s in (1.0, -1.0):          # the slanting rods, over and under
        for k in range(-3, 7):
            run = []
            for t in range(25):
                q = (k + (t / 24 if s > 0 else 1.0 - t / 24) * 4.0) / 7.0
                if 0.0 <= q <= 1.0:
                    c = at(t / 24, q)
                    out = W.unit(c - along * float(np.dot(c, along)) - UP * (low + 40.0))
                    run.append(c + out * s * 2.6)
            if len(run) > 3:
                string(f, run, [4.4] * len(run), 0.8, "weave", step=9.0)
    for t in (0.10, 0.20, 0.80, 0.90):          # level rods along the sides
        string(f, [at(t, q / 10) for q in range(11)], [4.4] * 11, 0.8, "weave", step=9.0)
    for i in range(20):          # the leaves, lying thick over the roof and hanging down the sides
        for j in range(15):
            t = 0.17 + 0.66 * (i + 0.5) / 20
            q = min(1.0, max(0.0, (j + 0.5 * (i % 2) + 0.25) / 15))
            if (i in (0, 19) and j % 3) or (i in (1, 18) and j % 3 == 1):
                continue
            c = at(t, q)
            down = W.unit(at(min(1.0, t + 0.02), q) - at(max(0.0, t - 0.02), q)) * (1.0 if t > 0.5 else -1.0)
            out = W.unit(np.cross(along, down))
            out = out if float(np.dot(out, c - UP * low)) > 0 else -out
            g = W.unit(down + along * 0.5 * math.sin(i * 2.7 + j * 1.9) + out * 0.35)
            f.plate(c + out * 7.0, W.unit(out - down * 0.35), g, (7.0, 1.8, 17.0), "leaf")
    for k in range(9):          # a few fresh shoots
        c = at(0.36 + 0.28 * ((k * 0.618) % 1.0), (k + 0.5) / 9)
        way = string(f, [c, c + UP * 14.0, c + UP * 28.0 + turned(k) * 7.0], [3.0, 2.6, 1.8], 0.9, "shoot", step=8.0)
        for e in (-1.0, 1.0):
            d = W.unit(UP * 0.8 + across * e)
            f.plate(way[-1] + d * 6.0, along, d, (4.6, 1.5, 11.0), "leaf")
    return f.finish(13.0, heart=ROOM)


def tree_swing():
    """An old tree with a swing: a leaning trunk, one long level bough, and a plank on two ropes hanging from it with clear air all round."""
    f = Figure()
    low = -118.0
    foot = -RIGHT * 93.0 + UP * low
    P, r = bent([foot, foot + UP * 40.0 + RIGHT * 4.0, foot + UP * 92.0 - RIGHT * 4.0, foot + UP * 140.0 + RIGHT * 2.0, foot + UP * 186.0 + RIGHT * 14.0], [22.0, 14.0, 12.0, 11.0, 8.0], 8.6)
    lathe(f, P, r, 10, 3.0, "trunk", root=True)
    for k in range(6):          # the roots
        o = turned(k, 6, 0.3)
        string(f, [foot + o * 19.0 + UP * 9.0, foot + o * 32.0 + UP * 3.0, foot + o * 47.0 - UP * 2.0], [9.0, 7.0, 4.0], 0.8, "trunk")
    fork = foot + UP * 134.0 + RIGHT * 8.0
    B, r = bent([fork, fork + RIGHT * 34.0 + UP * 13.0, fork + RIGHT * 84.0 + UP * 14.0, fork + RIGHT * 136.0 + UP * 20.0, fork + RIGHT * 168.0 + UP * 30.0], [9.0, 8.4, 7.2, 5.6, 3.6], 8.6)
    lathe(f, B, r, 7, 2.6, "bough")
    tops = [(P[-1] + UP * 24.0, 46.0), (P[-1] - RIGHT * 38.0 + UP * 4.0, 36.0), (P[-1] + RIGHT * 40.0 + UP * 22.0, 38.0), (P[-1] - NEAR * 34.0 + UP * 8.0, 34.0), (B[-1] + UP * 14.0, 28.0), (fork + RIGHT * 118.0 + UP * 38.0, 24.0)]
    for i, (c, rr) in enumerate(tops):
        base = P[-1] if i < 4 else (B[-1] if i == 4 else B[int(len(B) * 0.70)])
        for e in range(3):
            tip = c + turned(e, 3, i) * rr * 0.72 + UP * rr * 0.34
            string(f, [base, base + (tip - base) * 0.5 + UP * 5.0, tip], [5.4, 4.0, 2.8], 0.9, "bough")
        cloud(f, c, rr, 0.80, round(0.064 * rr * rr) + 12)
    hang = [fork + RIGHT * x + UP * 14.0 for x in (62.0, 100.0)]          # the swing
    seat = low + 46.0
    sway = NEAR * 26.0
    ends = []
    for h in hang:
        for i in range(8):          # the loop over the bough
            g0, g1 = (NEAR * math.cos(a) + UP * math.sin(a) for a in (i * TAU / 8, (i + 1) * TAU / 8))
            bar(f, h + g0 * 10.5, h + g1 * 10.5, W.unit(g0 + g1), 5.0, 2.4, "rope")
        e = h * 1.0
        e = e - UP * (float(np.dot(e, UP)) - seat) + sway
        string(f, [h - UP * 9.0, e], [3.8, 3.8], 0.9, "rope", step=8.4)
        ends.append(e)
    a, b = ends
    d = W.unit(b - a)
    for j in range(3):
        for i in range(7):
            x = -9.0 + 56.0 * (i + 0.5) / 7
            f.plate(a + d * x + NEAR * (j - 1) * 8.4 - UP * 1.0, UP, d, (7.8, 4.0, 7.5), "seat")
    return f.finish(13.0, heart=ROOM)


def barrow():
    """A wooden wheelbarrow planted with flowers: one spoked wheel in front, a slatted tray, two legs, two long handles, and daisies crowding out over the sides."""
    f = Figure()
    hub = -RIGHT * 92.0 - UP * 52.0
    rim = 34.0
    for z in (-3.6, 3.6):          # the wheel
        for i in range(22):
            g0, g1 = (RIGHT * math.cos(a) + UP * math.sin(a) for a in (i * TAU / 22, (i + 1) * TAU / 22))
            bar(f, hub + g0 * rim + NEAR * z, hub + g1 * rim + NEAR * z, W.unit(g0 + g1), 6.6, 5.0, "wheel")
    for i in range(8):
        g = RIGHT * math.cos(i * TAU / 8) + UP * math.sin(i * TAU / 8)
        string(f, [hub + g * 5.0, hub + g * (rim - 3.0)], [5.4, 4.4], 0.9, "wheel")
    for z in range(-4, 5):
        bar(f, hub + NEAR * (z - 0.5) * 7.6, hub + NEAR * (z + 0.5) * 7.6, UP, 7.6, 7.6, "axle", root=(z == 0))
    for e in (-1.0, 1.0):          # one shaft each side, wheel to handle
        s = NEAR * e
        string(f, [hub + s * 32.0, -RIGHT * 40.0 - UP * 41.0 + s * 34.0, RIGHT * 44.0 - UP * 28.0 + s * 38.0, RIGHT * 122.0 - UP * 8.0 + s * 42.0], [7.6, 8.0, 8.0, 6.4], 0.9, "shaft")
        string(f, [RIGHT * 40.0 - UP * 30.0 + s * 38.0, RIGHT * 48.0 - UP * 60.0 + s * 40.0, RIGHT * 54.0 - UP * 88.0 + s * 42.0], [8.0, 7.6, 7.0], 0.9, "leg")

    def tray(u, v, h):          # u along, v across, h from floor to lip, flaring
        g = 1.0 + 0.30 * h
        return RIGHT * (-4.0 + u * 52.0 * g) + NEAR * v * 34.0 * g + UP * (-34.0 + 9.0 * u + h * 38.0)
    for i in range(12):          # the floor
        for j in range(8):
            u, v = (i + 0.5) / 6 - 1.0, (j + 0.5) / 4 - 1.0
            f.plate(tray(u, v, 0.0), UP - RIGHT * 0.15, RIGHT + UP * 0.15, (8.0, 3.0, 8.2), "tray")
    for row in range(4):          # the slatted sides
        h0 = (row + 0.5) / 4
        for i in range(13):
            for e in (-1.0, 1.0):
                bar(f, tray(i / 6.5 - 1.0, e, h0), tray((i + 1) / 6.5 - 1.0, e, h0), NEAR * e, 8.6, 3.0, "tray")
        for j in range(9):
            for e in (-1.0, 1.0):
                bar(f, tray(e, j / 4.5 - 1.0, h0), tray(e, (j + 1) / 4.5 - 1.0, h0), RIGHT * e, 8.6, 3.0, "tray")
    k = 0
    for i in range(6):          # the flowers
        for j in range(4):
            u, v = (i + 0.5) / 3 - 1.0, (j + 0.5) / 2 - 1.0
            u += 0.12 * math.sin(k * 2.1)
            b = tray(u * 0.88, v * 0.86, 0.06)
            o = RIGHT * u * 34.0 + NEAR * v * 30.0
            tall = 66.0 + 14.0 * math.sin(k * 1.7) + 16.0 * (1.0 - u * u)
            c = b + o + UP * tall
            way = string(f, [b, b + o * 0.35 + UP * tall * 0.55, c], [3.4, 3.0, 2.8], 0.9, "stem")
            nrm = W.unit(o * 0.02 + UP * 0.8 + NEAR * 0.35)
            x = W.unit(np.cross(nrm, RIGHT + UP * 0.1))
            y = np.cross(nrm, x)
            f.plate(c + nrm * 1.5, nrm, x, (7.6, 5.0, 7.6), "eye")
            for p in range(9):
                g = x * math.cos(p * TAU / 9) + y * math.sin(p * TAU / 9)
                f.plate(c + g * 11.5, W.unit(nrm + g * 0.2), g, (6.2, 1.8, 14.0), "petal")
            for p in range(3):
                g = turned(p, 3, k * 0.9)
                m = way[max(1, len(way) // 2)]
                f.plate(m + g * 7.0 + UP * 3.0, W.unit(UP - g * 0.5), W.unit(g + UP * 0.5), (6.0, 1.8, 14.0), "leaf")
            k += 1
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "WillowTunnel": (willow_tunnel, "rods planted in two rows, bent over to meet, slanting rods woven through them, a clear way down the middle and leaves lying thick over the roof",
        "Somebody wove it and it went on growing. Fly down the middle. Each element is its own plant."),
    "TreeSwing": (tree_swing, "an old leaning tree with one long level bough and a plank on two ropes hanging from it with clear air all round",
        "It is still moving. Each element is its own plant."),
    "FlowerBarrow": (barrow, "a wooden wheelbarrow with one spoked wheel, a slatted tray, two legs and two long handles, planted full of daisies",
        "It was only put down for a minute. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
