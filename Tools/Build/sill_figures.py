#!/usr/bin/env python3
"""A nasturtium and a mother of thousands (FigureFlora).

    python3 Tools/Build/sill_figures.py [Species ...] [--elements]    # draw them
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


def nasturtium():
    """A nasturtium: round leaves like plates, each held from its middle with pale veins running out to the rim, on long weak stalks, and two flowers of five frilled petals with a spur behind."""
    f = Figure()
    foot = -UP * 142.0 - RIGHT * 10.0
    f.plate(foot, NEAR, UP, (9.0, 9.0, 12.0), "stem", root=True)
    for x, y, z, R, lean in ((-92.0, 44.0, 10.0, 50.0, -0.35), (-60.0, -62.0, 26.0, 42.0, -0.2), (84.0, -52.0, 18.0, 52.0, 0.35), (24.0, 128.0, -26.0, 40.0, 0.1)):
        c = RIGHT * x + UP * y + NEAR * z
        n = W.unit(NEAR + RIGHT * lean + UP * 0.30)
        u = W.unit(np.cross(UP, n)); v = np.cross(n, u)
        string(f, [foot, foot * 0.6 + c * 0.4 - NEAR * 16.0 + RIGHT * x * 0.12, c - n * 12.0, c], [4.0, 3.4, 3.0, 3.4], 0.95, "stalk")
        for k in range(8):          # eight solid wedges; the veins are the dark lines between them
            a0 = TAU * (k + 0.5) / 8 + 0.2
            string(f, [c, c + (u * math.cos(a0) + v * math.sin(a0)) * 11.0], [4.6, 4.6], 0.6, "hub", step=7.0)
            for ring, m in ((0.28, 1), (0.47, 2), (0.66, 3), (0.85, 3)):
                for i in range(m):
                    span = TAU / 8 - 5.0 / (R * ring)          # the dark line keeps one width from hub to rim
                    a = a0 + span * ((i + 0.5) / m - 0.5)
                    o = u * math.cos(a) + v * math.sin(a)
                    rr = R * (ring + (0.03 if ring > 0.8 and i == 1 else 0.0))
                    f.plate(c + o * rr + n * 5.0 * ring ** 2, W.unit(n - o * 0.18), o, (rr * span / m * 0.95, 2.6, R * 0.19 * 0.94), "leaf")
    for x, y, z, size, lean in ((66.0, 66.0, 30.0, 1.1, 0.25), (-34.0, 108.0, 12.0, 0.8, -0.3)):
        c = RIGHT * x + UP * y + NEAR * z
        n = W.unit(NEAR + RIGHT * lean + UP * 0.1)
        u = W.unit(np.cross(UP, n)); v = np.cross(n, u)
        string(f, [foot, foot * 0.45 + c * 0.55 - NEAR * 24.0, c - n * 22.0 * size - UP * 12.0, c - n * 6.0], [3.8, 3.2, 3.0, 4.0], 0.95, "stalk")
        string(f, [c - n * 5.0, c - n * 26.0 * size + UP * 8.0, c - n * 48.0 * size + UP * 2.0], [8.0, 5.0, 2.0], 0.95, "spur")
        for k in range(5):
            a = math.pi / 2 + TAU * k / 5
            o = u * math.cos(a) + v * math.sin(a)
            s = np.cross(n, o)
            claw = 15.0 if k in (0, 1, 4) else 19.0
            string(f, [c + o * 4.0, c + o * claw * size + n * 2.0], [3.6, 4.6], 0.8, "claw", step=8.0)
            for i, (r, w) in enumerate(((18.0, 13.0), (26.0, 25.0), (34.0, 34.0), (42.0, 37.0), (50.0, 31.0))):
                for e in (-1.0, 0.0, 1.0):
                    f.plate(c + (o * (r - (4.0 if e and i > 2 else 0.0)) + s * e * w / 3 + n * (2.0 + 0.10 * r)) * size, W.unit(n - o * 0.2 - s * e * 0.2), o, (w / 3 * 0.97 * size, 2.2, 7.8 * size), "petal")
    return f.finish(20.0, heart=ROOM)


def mother_of_thousands():
    """A mother of thousands: one upright stem with long pointed leaves in crossed pairs, and all along the edge of every leaf a row of tiny finished plants waiting to drop, two of them already standing on the ground below."""
    f = Figure()
    foot, top = -UP * 146.0, UP * 128.0
    x0 = -NEAR * 22.0
    string(f, [foot + x0 * 0.6, x0, top + x0 * 0.6], [9.0, 8.0, 5.0], 0.95, "stem", root=True)
    for j, (y, L, droop) in enumerate(((-66.0, 134.0, 34.0), (14.0, 122.0, 14.0), (88.0, 86.0, -10.0))):
        for e in (-1.0, 1.0):
            b = UP * y + x0 * 0.8
            d = W.unit(RIGHT * e + UP * 0.42 + NEAR * 0.20 * (1 if j % 2 else -0.4))
            line = along([b, b + d * L * 0.5, b + d * L * 0.98 - UP * droop], 12)
            for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
                t = (i + 0.5) / 12
                g = W.unit(q - p)
                n = flat(W.unit(NEAR * 0.92 + UP * 0.40), g)
                s = np.cross(n, g)
                w = 31.0 * (L / 116.0) ** 0.6 * math.sin(math.pi * (0.10 + 0.86 * t) ** 0.8) ** 0.85 + 2.0
                m = (p + q) / 2
                step = float(np.linalg.norm(q - p)) * 0.94
                for h in (-1.0, 1.0):
                    f.plate(m + s * h * (w / 4 + 0.5), W.unit(n - s * h * 0.45), g, (w / 2 * 0.95, 3.2, step), "leaf")
                    if i in (2, 5, 8, 11):          # a baby: a pair of round leaves and one more, on a thread
                        r = m + s * h * (w / 2 + 5.0) + n * 3.0
                        o = W.unit(s * h + g * 0.15)
                        f.plate(r, n, o, (3.0, 3.0, 11.0), "bud")
                        for a in (-1.15, 0.0, 1.15):
                            z = W.unit(o * math.cos(a) + g * math.sin(a))
                            f.plate(r + o * 7.0 + z * 9.0, W.unit(n + z * 0.2), z, (8.6, 2.6, 11.5), "baby")
    for x, h in ((-62.0, 24.0), (52.0, 18.0)):          # two that have already let go
        g = foot + RIGHT * x + NEAR * 14.0
        string(f, [foot, foot * 1.0 + RIGHT * x * 0.5 + NEAR * 7.0 - UP * 6.0, g], [2.6, 2.4, 2.4], 0.9, "root", step=9.0)
        string(f, [g, g + UP * h], [4.0, 3.4], 0.95, "stem", step=8.0)
        for y in (0.55, 1.0):
            for e in (-1.0, 1.0):
                z = W.unit(RIGHT * e + UP * 0.6)
                leaflet(f, g + UP * h * y, z, NEAR, 24.0 * (1.15 - 0.3 * y), 14.0, 3)
    return f.finish(20.0, heart=ROOM)


SPECIES = {
    "Nasturtium": (nasturtium, "round leaves held from the middle like plates, veins running out to the rim, and frilled flowers with a spur behind",
        "Water rolls off it like advice. Each element is its own plant."),
    "MotherOfThousands": (mother_of_thousands, "long pointed leaves in crossed pairs with a row of tiny finished plants along every edge",
        "She never plants anything. She just lets go. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
