#!/usr/bin/env python3
"""A tamarind twig, bougainvillea and a chrysanthemum (FigureFlora).

    python3 Tools/Build/veranda_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from hedgerow_figures import leaflet
from holdfast_figures import NEAR, RIGHT, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def flat(v, n):
    return W.unit(v - n * float(np.dot(v, n)))


def along(pts, n):
    """n + 1 even points on the smooth line through pts."""
    p = [2 * pts[0] - pts[1]] + list(pts) + [2 * pts[-1] - pts[-2]]
    out = []
    for i in range(12 * n + 1):
        t = min(i / (12 * n) * (len(pts) - 1), len(pts) - 1 - 1e-6)
        k = int(t); t -= k
        a, b, c, d = p[k:k + 4]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    far = np.concatenate([[0.0], np.cumsum([float(np.linalg.norm(b - a)) for a, b in zip(out[:-1], out[1:])])])
    return [out[int(np.argmin(np.abs(far - far[-1] * i / n)))] for i in range(n + 1)]


def tamarind():
    """Tamarind: a twig with four long brown pods hanging from it, each swollen over every seed and pinched between them like a knuckled finger, one cracked open to show the shiny seeds inside, under small feathery leaves."""
    f = Figure()
    twig = [p - NEAR * 10.0 for p in (RIGHT * -150.0 + UP * 96.0, RIGHT * -60.0 + UP * 116.0, RIGHT * 40.0 + UP * 112.0, RIGHT * 142.0 + UP * 84.0)]
    row = along(twig, 40)
    string(f, row, [8.0 - 3.6 * i / 40 for i in range(41)], 0.95, "twig", root=True)
    for j, (at, L, bend, lumps, z) in enumerate(((4, 124.0, -26.0, 4, 6.0), (13, 186.0, -22.0, 6, 14.0), (26, 156.0, 26.0, 5, 0.0), (36, 104.0, 24.0, 4, 10.0))):
        b = row[at]
        top = b - UP * 17.0 + NEAR * z
        string(f, [b, top], [3.6, 5.0], 0.95, "stalk", step=7.0)
        line = along([top, top - UP * L * 0.33 + RIGHT * bend * 0.8, top - UP * L * 0.7 + RIGHT * bend, top - UP * L + RIGHT * bend * 0.2], lumps * 4)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            ax = W.unit(q - p)
            e1 = W.unit(np.cross(ax, NEAR)); e2 = np.cross(e1, ax)
            x = (i % 4 + 0.5) / 4
            end = min(1.0, 0.72 + 0.28 * min(i, lumps * 4 - 1 - i) / 3)
            w = (5.0 + 12.5 * math.sin(math.pi * x)) * end
            split = j == 1 and lumps * 4 * 0.45 < i
            for k in range(8):
                o = e1 * math.cos(TAU * (k + 0.5) / 8) + e2 * math.sin(TAU * (k + 0.5) / 8)
                if split and float(np.dot(o, NEAR)) > 0.15:
                    continue        # the shell is off here
                f.plate((p + q) / 2 + o * w, o, ax, (TAU * w / 8 * 0.95, 2.8, float(np.linalg.norm(q - p)) * 0.94), "pod")
            if split and i % 4 in (1, 2):
                f.plate((p + q) / 2 + NEAR * 3.0, NEAR, ax, (13.0, 9.0, float(np.linalg.norm(q - p)) * 0.98), "seed")
    for at, a, L in ((1, -0.9, 74.0), (11, -0.25, 82.0), (22, 0.3, 84.0), (34, 0.75, 76.0)):          # feathery leaves
        b = row[at]
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        s = W.unit(np.cross(NEAR, d))
        string(f, [b, b + d * L * 0.5, b + d * L + RIGHT * math.sin(a) * 14.0], [2.8, 2.4, 2.0], 0.9, "stalk", step=9.0)
        for i in range(7):
            q = 0.24 + 0.74 * i / 6
            for e in (-1.0, 1.0):
                g = W.unit(s * e + d * 0.28)
                p = b + d * L * q + RIGHT * math.sin(a) * 14.0 * max(0.0, q * 2 - 1)
                f.plate(p + g * 11.0, NEAR, g, (7.4, 2.0, 17.0), "leaf")
    return f.finish(20.0, heart=ROOM)


def bougainvillea():
    """Bougainvillea: a thorny arching cane, and all along it lanterns of three broad papery leaves with a net of veins, folded together round three thin tubes that are the real flowers."""
    f = Figure()
    cane = [p - NEAR * 20.0 for p in (RIGHT * -118.0 - UP * 138.0, RIGHT * -112.0 + UP * 10.0, RIGHT * -36.0 + UP * 112.0, RIGHT * 66.0 + UP * 116.0, RIGHT * 142.0 + UP * 54.0)]
    row = along(cane, 40)
    string(f, row, [8.0 - 4.4 * i / 40 for i in range(41)], 0.95, "cane", root=True)
    for at in (3, 8, 13, 19, 25, 31):          # hooked thorns
        d = W.unit(row[at + 1] - row[at])
        o = W.unit(np.cross(NEAR, d)) * (1.0 if at % 2 else -1.0)
        string(f, [row[at] + o * 3.0, row[at] + o * 17.0 + d * 3.0], [3.4, 1.4], 0.9, "thorn", step=8.0)
    for at, x, y, z, size, turn in ((10, -46.0, -58.0, 22.0, 1.15, 0.0), (22, 24.0, 44.0, 34.0, 1.2, 1.05), (36, 104.0, -48.0, 16.0, 1.15, 0.0)):
        c = RIGHT * x + UP * y + NEAR * z
        n = W.unit(NEAR + RIGHT * x * 0.002 - UP * 0.12)
        u = W.unit(np.cross(UP, n)); v = np.cross(n, u)
        string(f, [row[at], (row[at] + c) / 2 - NEAR * 8.0 + UP * 6.0, c], [3.0, 2.6, 3.0], 0.95, "stalk")
        for k in range(3):
            a = math.pi / 2 + turn + TAU * k / 3
            o = u * math.cos(a) + v * math.sin(a)
            s = np.cross(n, o)
            L, wide = 60.0 * size, 45.0 * size
            for i in range(6):
                q = (i + 0.5) / 6
                w = wide * math.sin(math.pi * (0.16 + 0.80 * q) ** 0.9) ** 0.75
                p = c + o * (6.0 + L * q) + n * 14.0 * size * math.sin(math.pi * q * 0.6)
                f.plate(p, W.unit(n - o * 0.2), o, (w * 0.50, 2.2, L / 6 * 0.96), "bract")          # one sheet of paper: no line down its middle
                for e in (-1.0, 1.0):
                    f.plate(p + s * e * w * 0.375 + n * 3.0, W.unit(n - s * e * 0.45 - o * 0.2), o, (w * 0.25, 2.2, L / 6 * 0.96), "bract")
            t = c + o * 9.0
            string(f, [t, t + o * 5.0 + n * 26.0 * size], [3.4, 4.2], 0.95, "tube", step=8.0)
            for m in range(5):
                g = u * math.cos(TAU * m / 5) + v * math.sin(TAU * m / 5)
                f.plate(t + o * 5.0 + n * 28.0 * size + g * 4.6, n, g, (3.6, 2.0, 6.0), "star")
    for at, a, L in ((5, 1.3, 44.0), (12, -1.1, 46.0), (21, 0.1, 44.0), (28, 0.5, 42.0), (37, 1.0, 38.0)):
        d = UP * math.cos(a) + RIGHT * math.sin(a)
        string(f, [row[at], row[at] + d * 13.0], [2.8, 2.6], 0.9, "stalk", step=8.0)
        leaflet(f, row[at] + d * 13.0, d, NEAR, L, 25.0, 4)
    return f.finish(20.0, heart=ROOM)


def chrysanthemum():
    """A chrysanthemum: a great globe of long narrow petals in many rings, the outer ones reaching out and curling up at the tips, the inner ones closing over the middle, on a strong stem with two deep-cut leaves."""
    f = Figure()
    c = UP * 56.0 - NEAR * 40.0
    n = W.unit(NEAR * 0.90 + UP * 0.44)
    u = W.unit(np.cross(UP, n)); v = np.cross(n, u)
    foot = -UP * 150.0 - NEAR * 30.0
    string(f, [foot, foot * 0.5 + c * 0.5 + RIGHT * 7.0 - NEAR * 8.0, c - n * 16.0, c], [9.0, 8.0, 8.0, 14.0], 0.95, "stem", root=True)
    for ring, (m, lift, L, r0, start) in enumerate(((17, -0.10, 98.0, 12.0, 0.0), (17, 0.26, 86.0, 12.0, 0.18), (13, 0.62, 66.0, 10.0, 0.0), (9, 1.0, 46.0, 7.0, 0.3))):
        for k in range(m):
            a = TAU * k / m + start
            o = u * math.cos(a) + v * math.sin(a)
            s = np.cross(n, o)
            d0 = W.unit(o * math.cos(lift) + n * math.sin(lift))
            size = L * (1.0 + 0.07 * math.sin(k * 2.3 + ring))
            b = c + o * r0 + n * ring * 7.0
            line = along([b, b + d0 * size * 0.45, b + d0 * size * 0.80 + n * size * 0.07, b + d0 * size * 0.90 + n * size * 0.30 - o * size * 0.05 * ring], 8)
            for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
                g = W.unit(q - p)
                w = 11.0 * (size / 98.0) ** 0.4 * math.sin(math.pi * (0.22 + 0.62 * (i + 0.5) / 8))
                f.plate((p + q) / 2, W.unit(np.cross(g, s)), g, (w, 2.6, float(np.linalg.norm(q - p)) * 0.94), "petal")
    for k in range(14):          # the heart of it, still closed
        a = k * W.GOLDEN
        o = u * math.cos(a) + v * math.sin(a)
        g = W.unit(n + o * 0.25)
        f.plate(c + o * 3.6 * math.sqrt(k + 0.4) + n * (34.0 - 0.5 * k), flat(o, g), g, (7.0, 2.8, 15.0), "petal")
    for e, y in ((-1.0, -92.0), (1.0, -62.0)):          # leaves with deep rounded cuts
        b = UP * y - NEAR * 26.0 + RIGHT * 4.0
        d = W.unit(RIGHT * e + UP * 0.35 + NEAR * 0.2)
        s = W.unit(np.cross(NEAR, d))
        string(f, [b, b + d * 88.0], [4.0, 2.6], 0.9, "stalk", step=9.0)
        for q, L in ((0.40, 27.0), (0.68, 31.0)):
            f.plate(b + d * 88.0 * q, NEAR, d, (19.0, 2.4, 22.0), "leaf")
            for h in (-1.0, 1.0):
                leaflet(f, b + d * 88.0 * q + s * h * 6.0, W.unit(s * h + d * 0.7), NEAR, L * 1.15, 17.0, 3)
        leaflet(f, b + d * 82.0, d, NEAR, 34.0, 22.0, 3)
    return f.finish(20.0, heart=ROOM)


SPECIES = {
    "Tamarind": (tamarind, "long pods swollen over every seed like knuckled fingers, one cracked open, under feathery leaves",
        "So sour it makes your ears move. Each element is its own plant."),
    "Bougainvillea": (bougainvillea, "a thorny cane hung with lanterns of three papery leaves, thin tubes inside that are the real flowers",
        "All the colour is packaging, and nobody has ever minded. Each element is its own plant."),
    "Chrysanthemum": (chrysanthemum, "a globe of long narrow petals in many rings, curling up at the tips, over deep-cut leaves",
        "It waits until everyone else has finished. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
