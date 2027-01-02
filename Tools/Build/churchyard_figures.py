#!/usr/bin/env python3
"""A twig of yew, a spray of wattle and a date palm in fruit (FigureFlora).

    python3 Tools/Build/churchyard_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string, turned
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def along(pts, q):
    u = q * (len(pts) - 1)
    j = min(len(pts) - 2, int(u))
    return pts[j] * (1 - (u - j)) + pts[j + 1] * (u - j), W.unit(pts[j + 1] - pts[j])


def yew():
    """A twig of yew: flat dark needles in two rows like the teeth of a comb, and under them berries that are open cups, each with its one seed showing."""
    f = Figure()
    main = [RIGHT * -150.0 + UP * 66.0, RIGHT * -84.0 + UP * 54.0, RIGHT * -16.0 + UP * 34.0, RIGHT * 54.0 + UP * 8.0, RIGHT * 124.0 - UP * 34.0]
    main = [p - NEAR * 12.0 for p in main]
    low = [main[1], main[1] + RIGHT * 24.0 - UP * 46.0 + NEAR * 2.0, main[1] + RIGHT * 62.0 - UP * 104.0 + NEAR * 4.0]
    high = [main[2], main[2] + RIGHT * 48.0 + UP * 34.0, main[2] + RIGHT * 118.0 + UP * 50.0]
    string(f, main, [8.4, 7.4, 6.4, 5.2, 3.8], 0.95, "twig", root=True)
    for line, n, q0 in ((main, 23, 0.10), (low, 13, 0.24), (high, 14, 0.24)):
        if line is not main:
            string(f, line, [5.6, 4.8, 3.4], 0.95, "twig")
        for i in range(n):
            q = q0 + (1.0 - q0) * i / (n - 1)
            p, g = along(line, q)
            s = np.cross(NEAR, g)
            size = 31.0 * (1.0 - 0.42 * abs(2 * q - 0.9) ** 3)
            for e in (-1.0, 1.0):
                d = W.unit(s * e + g * 0.42)
                n0 = W.unit(NEAR - d * 0.12)
                for k, w in ((0.32, 5.4), (0.80, 4.2)):
                    f.plate(p + d * (3.0 + size * k), n0, d, (w, 1.8, size * 0.47), "needle")
    for line, q in ((main, 0.20), (main, 0.60), (main, 0.84), (low, 0.52), (low, 0.90), (high, 0.62)):
        p, g = along(line, q)
        top = p - UP * 10.0 + NEAR * 13.0
        string(f, [p, top], [3.6, 4.6], 0.95, "stalk", step=8.0)
        a = W.unit(-UP * 0.62 + NEAR * 0.78)          # the way the cup looks: down and out, so the seed shows
        b1 = RIGHT
        b2 = np.cross(a, b1)
        for h, r, m in ((3.0, 7.0, 5), (10.0, 11.0, 7), (18.0, 12.0, 8)):
            for k in range(m):
                d = b1 * math.cos(TAU * k / m) + b2 * math.sin(TAU * k / m)
                n0 = W.unit(d - a * (0.7 if h < 5 else 0.12))
                f.plate(top + a * h + d * r, n0, flat(a, n0), (TAU * r / m * 0.95, 2.8, 7.8), "berry")
        string(f, [top, top + a * 19.0], [5.0, 8.4], 0.95, "seed", step=8.0)
    return f.finish(18.0, heart=ROOM)


def wattle():
    """A spray of wattle, or mimosa: leaves as fine as feathers, cut twice over, and strings of round blossoms like tiny powder puffs."""
    f = Figure()
    main = [UP * -168.0 - RIGHT * 30.0, UP * -104.0 - RIGHT * 14.0, UP * -40.0 - RIGHT * 10.0, UP * 22.0 - RIGHT * 14.0, UP * 74.0 - RIGHT * 2.0]
    main = [p - NEAR * 14.0 for p in main]
    string(f, main, [8.6, 7.6, 6.4, 5.4, 4.6], 0.95, "twig", root=True)
    for q, v, long, a in ((0.24, 1.0, 138.0, 1.12), (0.36, -1.0, 142.0, 1.12), (0.52, 1.0, 118.0, 0.98)):          # feathers
        p, g = along(main, q)
        d = RIGHT * v * math.sin(a) + UP * math.cos(a)
        pts = [p + d * long * t - UP * 34.0 * t * t for t in np.linspace(0.0, 1.0, 8)]
        string(f, pts, [3.8] * 4 + [2.6] * 4, 0.95, "rib", step=9.0)
        for i in range(10):
            t = 0.17 + 0.83 * i / 9
            o, h = along(pts, t)
            s = np.cross(NEAR, h)
            ln = 38.0 * math.sin(math.pi * (0.20 + 0.66 * t)) + 4.0
            for e in (-1.0, 1.0):
                k = W.unit(s * e + h * 0.35)
                string(f, [o, o + k * ln], [1.8, 1.4], 1.0, "rib", step=11.0)
                w = np.cross(NEAR, k)
                for j in range(4):
                    b = o + k * ln * (0.22 + 0.24 * j)
                    f.plate(b, NEAR, w, (6.4, 1.6, 14.5 - 1.4 * j), "leaf")
    for q, v, n, a, long in ((0.60, -1.0, 7, 0.72, 124.0), (0.74, 1.0, 7, 0.62, 122.0), (0.92, -1.0, 6, 0.30, 100.0), (1.0, 1.0, 5, 0.12, 78.0)):          # blossom
        p, g = along(main, q)
        d = RIGHT * v * math.sin(a) + UP * math.cos(a)
        pts = [p + d * long * t + NEAR * 10.0 * t - UP * 16.0 * t * t for t in np.linspace(0.0, 1.0, 6)]
        string(f, pts, [3.8, 3.4, 3.0, 2.8, 2.6, 2.4], 0.95, "stalk", step=9.0)
        for i in range(n):
            t = 0.24 + 0.76 * i / (n - 1)
            o, h = along(pts, t)
            s = np.cross(NEAR, h) * (-1.0) ** i
            r = 9.6 - 2.6 * t
            c = o + (s * (r + 5.0) if i < n - 1 else h * r)
            if i < n - 1:
                string(f, [o, c], [1.8, 1.8], 1.0, "stalk", step=8.0)
            for z, m in ((0.80, 4), (0.05, 7), (-0.72, 4)):
                x = math.sqrt(1 - z * z)
                for k in range(m):
                    u = turned(k, m, z)
                    n0 = u * x + UP * z
                    f.plate(c + n0 * r, n0, flat(UP, n0), (TAU * r * x / m * 0.80, 3.0, r * 0.78), "puff")
    return f.finish(19.0, heart=ROOM)


def date_palm():
    """A date palm in fruit: a tall trunk rough with old leaf stubs, a round head of stiff feathers standing up and out, and under it heavy bunches of dates hanging on long yellow stalks."""
    f = Figure()
    foot, top = UP * -196.0, UP * -14.0
    rows = 14
    for i in range(rows):          # the trunk: rings of stubs, each leaning out
        q = i / (rows - 1)
        r = 15.0 - 3.6 * q + (4.0 if i == 0 else 0.0)
        for k in range(6):
            d = turned(k, 6, (i % 2) * TAU / 12)
            n = W.unit(d - UP * 0.34)
            f.plate(foot + UP * 182.0 * q + d * r, n, flat(UP, n), (TAU * r / 6 * 0.90, 3.4, 13.0), "trunk")
    string(f, [foot - UP * 4.0, foot + UP * 90.0, top + UP * 4.0], [9.0, 8.0, 8.0], 0.95, "core", root=True)
    for i in range(19):          # feathers
        ring = 0 if i < 7 else 1 if i < 14 else 2
        k, m, a, long = ((i, 7, 1.62, 124.0), (i - 7, 7, 1.08, 128.0), (i - 14, 5, 0.52, 118.0))[ring]
        d = turned(k, m, 0.24 + ring * 0.42)
        g = d * math.sin(a) + UP * math.cos(a)
        b = top + UP * (2.0 + 6.0 * ring) + d * 5.0
        pts = [b + g * long * t - UP * (30.0 + 8.0 * ring) * t ** 2.2 for t in np.linspace(0.0, 1.0, 7)]
        string(f, pts, [5.0, 4.4, 4.0, 3.4, 3.0, 2.4, 1.8], 0.8, "rib", step=11.0)
        for j in range(11):
            t = 0.22 + 0.78 * j / 10
            o, h = along(pts, t)
            s = W.unit(np.cross(UP, d))
            u = W.unit(np.cross(h, s))
            ln = 31.0 * math.sin(math.pi * (0.24 + 0.62 * t))
            for e in (-1.0, 1.0):
                w = W.unit(s * e + h * 0.75 + u * 0.35)
                f.plate(o + w * (ln * 0.5 + 2.0), W.unit(np.cross(w, h)), w, (3.8, 1.6, ln), "leaflet")
    for k in range(5):          # the dates
        d = turned(k, 5, 0.1)
        b = top + d * 8.0
        e = top + d * 56.0 - UP * 26.0
        string(f, [b, top + d * 38.0 - UP * 3.0, e], [4.6, 4.2, 4.2], 0.9, "stalk", step=9.0)
        for i in range(5):
            r = (8.0, 12.5, 13.0, 10.0, 4.6)[i]
            m = (5, 7, 7, 6, 3)[i]
            for j in range(m):
                u = turned(j, m, 0.4 * i)
                f.plate(e - UP * (6.0 + 10.6 * i) + u * r, u, W.unit(UP - u * 0.1 + d * 0.01), (6.4, 5.6, 9.4), "date")
        string(f, [e, e - UP * 50.0], [3.4, 2.6], 0.95, "stalk", step=9.0)
    return f.finish(18.0, heart=ROOM)


SPECIES = {
    "Yew": (yew, "flat needles in two rows like the teeth of a comb, and berries that are open cups with the seed showing",
        "Everything about it is poison but the red, and the red is only a cup. Each element is its own plant."),
    "Wattle": (wattle, "leaves as fine as feathers, cut twice over, and strings of round blossoms like powder puffs",
        "It flowers in the cold because somebody has to go first. Each element is its own plant."),
    "DatePalm": (date_palm, "a trunk rough with old stubs, a head of stiff feathers and heavy bunches of dates on long stalks",
        "Feet in the water, head in the fire: it wouldn't have it any other way. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
