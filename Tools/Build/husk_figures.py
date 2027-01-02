#!/usr/bin/env python3
"""A conker in its husk and a jackfruit tree (FigureFlora).

    python3 Tools/Build/husk_figures.py [Species ...] [--elements]    # draw them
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


def conker():
    """A horse chestnut: a round husk set with spikes, split open in front so the glossy conker shows with its pale round eye, under a leaf like an open hand of seven fingers."""
    f = Figure()
    c = UP * -74.0
    R = 66.0
    for i in range(13):          # the husk, with a mouth cut in the front
        a = math.pi * (i + 0.5) / 13
        m = max(4, round(TAU * R * math.sin(a) / 17.0))
        for k in range(m):
            n = turned(k, m, (i % 2) * math.pi / m) * math.sin(a) + UP * math.cos(a)
            z = float(np.dot(n, NEAR))
            if z > 0.40 or z < -0.72:
                continue
            up = flat(UP, n) if abs(n[1]) < 0.98 else RIGHT
            f.plate(c + n * R, n, up, (TAU * R * math.sin(a) / m * 0.93, 3.0, math.pi * R / 13 * 0.93), "husk")
            if (i + k) % 2 == 0:
                string(f, [c + n * (R + 2.0), c + n * (R + 21.0)], [4.6, 1.8], 0.95, "spike", step=9.5)
    r0 = R * math.sqrt(1 - 0.40 ** 2)
    for k in range(22):          # the thick white lip of the split
        d = around(TAU * k / 22)
        f.plate(c + d * r0 + NEAR * R * 0.42, NEAR, d, (TAU * r0 / 22 * 0.92, 4.0, 8.0), "lip")
    r = 37.0
    q = c + NEAR * 20.0          # the conker
    for i in range(7):
        a = math.pi * (i + 0.5) / 7
        m = max(4, round(TAU * r * math.sin(a) / 14.0))
        for k in range(m):
            t = TAU * (k + 0.5 * (i % 2)) / m
            n = around(t) * math.sin(a) + NEAR * math.cos(a)          # rings round the axis that looks at you
            if a > 1.7:          # its back is open, dark behind
                continue
            f.plate(q + n * r, n, flat(NEAR, n) if abs(math.cos(a)) < 0.98 else UP, (TAU * r * math.sin(a) / m * 0.94, 2.6, math.pi * r / 7 * 0.94), "nut")
    for k in range(6):          # its eye: one pale patch, a little proud, dark all round it
        d = around(TAU * k / 6)
        f.plate(q + d * 7.4 + NEAR * (r + 3.0), NEAR, d, (8.0, 3.0, 7.0), "eye")
        if k % 2:
            f.plate(q + d * 15.0 + NEAR * (r - 1.0), W.unit(NEAR + d * 0.5), d, (2.0, 1.8, 7.0), "thread")
    for k in range(6):          # held in the husk
        d = around(TAU * (k + 0.5) / 6)
        string(f, [q + d * (r + 1.0), c + d * (r0 - 4.0) + NEAR * R * 0.36], [2.0, 2.0], 1.0, "thread", step=9.0)
    hub = UP * 34.0 - NEAR * 16.0
    string(f, [c + UP * (R + 2.0) - NEAR * 6.0, UP * 14.0 - NEAR * 18.0, hub], [9.0, 7.0, 7.0], 0.95, "stalk")
    string(f, [hub, UP * 56.0 - NEAR * 34.0 - RIGHT * 14.0, UP * 84.0 - NEAR * 44.0 - RIGHT * 44.0], [7.0, 8.0, 10.0], 0.95, "twig", root=True)
    for k, a in enumerate((0.0, 0.62, -0.62, 1.20, -1.20, 1.74, -1.74)):          # the hand
        g = UP * math.cos(a) + RIGHT * math.sin(a)
        long = (128.0, 122.0, 122.0, 104.0, 104.0, 76.0, 76.0)[k]
        s = np.cross(NEAR, g)
        rows = 9
        string(f, [hub, hub + g * long * 0.5, hub + g * long * 0.94], [4.4, 3.4, 2.4], 0.9, "rib")
        for i in range(rows):          # each finger widest near its tip
            u = (i + 0.7) / rows
            w = long * 0.30 * (0.10 + 0.90 * math.sin(math.pi * min(1.0, 0.92 * u ** 1.55 + 0.02)))
            if w < 5.0:
                continue
            for e in (-1.0, 1.0):
                n = W.unit(NEAR - s * e * 0.30)
                f.plate(hub + g * long * (0.12 + 0.88 * u) + s * e * (w / 4 + 1.6) + NEAR * w * 0.05, n, flat(W.unit(g + s * e * 0.3), n), (w / 2 * 0.95, 1.9, long * 0.88 / rows * 0.92), "leaf")
    return f.finish(19.0, heart=ROOM)


def jackfruit():
    """A jackfruit tree: a straight trunk and a round dark crown, and the enormous fruit, blunt and set all over with points, hanging on stalks straight out of the trunk itself."""
    f = Figure()
    foot = UP * -176.0
    for i in range(13):
        for k in range(6):
            d = turned(k, 6, (i % 2) * TAU / 12)
            r = 13.0 + (5.0 if i == 0 else 2.0 if i == 1 else 0.0)
            f.plate(foot + UP * (9.0 + 18.4 * i) + d * r, d, UP, (TAU * r / 6 * 0.92, 3.0, 17.4), "bark")
    string(f, [foot, foot + UP * 100.0, foot + UP * 214.0, foot + UP * 262.0], [7.0, 7.0, 7.0, 6.0], 0.95, "core", root=True)
    for i, (a, y, size) in enumerate(((0.15, 152.0, 1.0), (3.25, 128.0, 1.08), (6.1, 72.0, 0.92), (4.7, 140.0, 0.8))):          # the fruit
        d = RIGHT * math.cos(a) + NEAR * math.sin(a)
        b = foot + UP * y + d * 14.0
        wide, long = 24.0 * size, 76.0 * size
        head = b + d * (wide + 6.0) - UP * 6.0
        string(f, [b, b + d * wide * 0.7 + UP * 4.0, head], [6.0, 5.4, 5.4], 0.95, "stalk", step=8.0)
        for j in range(7):
            q = (j + 0.5) / 7
            r = wide * math.sin(math.pi * (0.10 + 0.80 * q)) ** 0.6
            m = max(5, round(TAU * r / 14.0))
            for k in range(m):
                o = turned(k, m, (j % 2) * math.pi / m)
                n = W.unit(o + UP * (0.5 - q) * 0.9)
                p = head - UP * long * q + o * r
                f.plate(p, n, flat(UP, n), (TAU * r / m * 0.94, 2.6, long / 7 * 0.95), "fruit")
                f.plate(p + n * 4.6, n, flat(UP, n), (4.6, 5.6, 4.6), "point")
        string(f, [head, head - UP * long * 0.5], [4.0, 4.0], 0.95, "stalk", step=9.0)
    top = foot + UP * 232.0
    mid = top + UP * 40.0          # the crown: a full round head of blunt leaves, thick on boughs
    for i in range(9):
        a = 0.20 + i * 0.262
        m = max(4, round(TAU * 88.0 * math.sin(a) / 25.0))
        for k in range(m):
            d = turned(k, m, i * 0.9)
            n0 = d * math.sin(a) + UP * math.cos(a)
            j = ((i * 7 + k * 5) % 4) - 1.5          # nearer and farther, so it is leaves and not a lid
            p = mid + RIGHT * float(np.dot(n0, RIGHT)) * 100.0 + NEAR * float(np.dot(n0, NEAR)) * 100.0 + UP * n0[1] * 68.0 + n0 * j * 3.0
            n = W.unit(n0 + np.cross(n0, UP) * 0.18 * j)
            g = flat(d * 0.5 - UP, n) if a > 0.3 else flat(RIGHT, n)
            f.plate(p - g * 6.0, n, g, (17.0, 2.0, 11.4), "leaf")
            f.plate(p + g * 5.6, n, g, (11.0, 2.0, 10.4), "leaf")
    for k in range(13):          # boughs
        d = turned(k, 12, 0.2)
        z = (0.55, -0.35)[k % 2] if k < 12 else 0.98
        e = mid + d * 92.0 * math.sqrt(1 - z * z) + UP * 62.0 * z
        string(f, [top - UP * 14.0, (top + e) / 2 + UP * 4.0, e], [6.0, 4.4, 3.0], 0.95, "bough", step=11.0)
    return f.finish(22.0, heart=ROOM)


SPECIES = {
    "Conker": (conker, "a round husk set with spikes, split so the glossy nut shows with its pale eye, under a leaf like an open hand",
        "It has waited all summer to be thrown. Each element is its own plant."),
    "Jackfruit": (jackfruit, "a round dark crown over a straight trunk, and enormous pointed fruit hanging out of the trunk itself",
        "No branch would agree to carry it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
