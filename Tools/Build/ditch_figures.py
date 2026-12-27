#!/usr/bin/env python3
"""Foxtail grass and a cut cucumber (FigureFlora).

    python3 Tools/Build/ditch_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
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


def foxtail():
    """Foxtail grass: three thin stems, each bowed over by one fat bristly tail, soft as a cat's, with the long hairs standing out past the seeds, and a few flat blades at the foot."""
    f = Figure()
    foot = -UP * 150.0
    for j, (top, tip, size) in enumerate(((-RIGHT * 34.0 + UP * 74.0, -RIGHT * 138.0 + UP * 26.0, 1.0),
                                          (RIGHT * 14.0 + UP * 122.0, RIGHT * 112.0 + UP * 118.0, 1.1),
                                          (RIGHT * 52.0 + UP * 14.0, RIGHT * 140.0 - UP * 34.0, 0.85))):
        off = NEAR * (-14.0 + 12.0 * j)
        s = foot + RIGHT * (j - 1) * 9.0
        mid = (s + top) / 2 + RIGHT * (-8.0, 0.0, 6.0)[j]
        string(f, [s, mid + off * 0.5, top + off], [4.4, 3.8, 3.2], 0.95, "stem", root=(j == 0))
        bow = W.unit(top - mid)
        n = 15
        spine = along([top + off, top + off + bow * 34.0 * size + (tip - top) * 0.16, tip + off + UP * 26.0 * size, tip + off - UP * 6.0], n)
        for i in range(n):
            p, q = spine[i], spine[i + 1]
            d = W.unit(q - p)
            u = W.unit(np.cross(d, NEAR))
            v = np.cross(d, u)
            w = (3.5 + 10.0 * math.sin(math.pi * (0.10 + 0.86 * i / n)) ** 0.8) * size
            f.plate((p + q) / 2, u, d, (6.0, 6.0, float(np.linalg.norm(q - p)) * 0.95), "core")
            for k in range(8):
                a = TAU * k / 8 + (i % 2) * TAU / 16
                o = u * math.cos(a) + v * math.sin(a)
                c = (p + q) / 2 + o * w
                g = W.unit(d + o * 0.42)
                f.plate(c, W.unit(o - g * float(np.dot(o, g))), g, (4.6 * size, 3.2, 8.4 * size), "seed")
            for k in range(7):          # the long hairs
                a = TAU * k / 7 + i * 0.83
                o = u * math.cos(a) + v * math.sin(a)
                g = W.unit(d * 0.95 + o * 0.8)
                b = (p + q) / 2 + o * (w + 5.0)
                string(f, [b, b + g * 19.0 * size], [1.5, 0.9], 0.95, "hair", step=11.0)
    for x, y, b in ((-96.0, -66.0, -0.5), (-60.0, -20.0, 0.3), (84.0, -78.0, 0.4)):
        e = RIGHT * x + UP * y
        line = along([foot, foot * 0.55 + e * 0.45 + UP * 34.0, e + UP * 6.0, e + (e - foot) * 0.14 - UP * 20.0], 13)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            f.plate((p + q) / 2, flat(W.unit(NEAR + RIGHT * b * 0.4), W.unit(q - p)), W.unit(q - p), (9.5 * math.sin(math.pi * (0.16 + 0.8 * i / 13)) ** 0.7, 1.9, float(np.linalg.norm(q - p)) * 0.95), "blade")
    return f.finish(18.0, heart=ROOM)


def cucumber():
    """A cut cucumber: the long bowed warty fruit with its stalk still on and its near end sliced clean, and the round slice that came off it standing underneath, a thin skin and three wedges of pointed seeds that meet in a star."""
    f = Figure()
    line = along([RIGHT * -124.0 + UP * 70.0, RIGHT * -40.0 + UP * 84.0, RIGHT * 46.0 + UP * 86.0, RIGHT * 130.0 + UP * 72.0], 24)
    N = 14
    for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
        x = (i + 0.5) / 24
        ax = W.unit(q - p)
        e1 = W.unit(np.cross(ax, NEAR)); e2 = np.cross(e1, ax)
        r = 33.0 * (1.0 if x < 0.74 else math.sqrt(max(0.10, 1 - ((x - 0.74) / 0.275) ** 2)))
        for k in range(N):
            o = e1 * math.cos(TAU * k / N) + e2 * math.sin(TAU * k / N)
            tilt = 0.0 if x < 0.74 else 0.9 * (x - 0.74) / 0.26
            g = W.unit(ax - o * tilt)
            f.plate((p + q) / 2 + o * r, flat(o, g), g, (TAU * r / N * (0.93 if k % 2 else 0.70), 3.0, float(np.linalg.norm(q - p)) * 0.95), "skin", root=(i == 0 and k == 0))
            if (i * 5 + k * 3) % 6 == 0 and 0.04 < x < 0.92:
                f.plate((p + q) / 2 + o * (r + 4.5), ax, o, (4.6, 4.6, 8.0), "wart")
    d = W.unit(line[-1] - line[-2])
    string(f, [line[-1] - d * 4.0, line[-1] + d * 16.0, line[-1] + d * 30.0 + UP * 16.0], [10.0, 7.0, 8.0], 0.95, "stalk")

    def cut(c, R, face, u):          # a slice: skin, clear ring, three wedges of seeds
        v = np.cross(face, u)
        def at(a):
            return u * math.cos(a) + v * math.sin(a)
        n = max(18, int(TAU * R / 11.0))
        for k in range(n):
            o = at(TAU * k / n)
            f.plate(c + o * R, o, np.cross(face, o), (11.0, 4.0, TAU * R / n * 0.94), "skin")
        for t in range(3):
            a0 = math.pi / 2 + t * TAU / 3
            string(f, [c + at(a0) * R * 0.10, c + at(a0) * (R - 4.0)], [3.4, 2.4], 0.6, "seam", step=9.0)
            for s in (-1.0, 1.0):
                for rr, a in ((0.40, 0.66), (0.62, 0.30), (0.62, 0.62), (0.64, 0.93)):
                    if s > 0 and a > 0.9:
                        continue
                    o = at(a0 + s * a)
                    for j, w in ((-1, 2.6), (0, 5.4), (1, 4.2)):
                        f.plate(c + o * (R * rr + j * R * 0.066), face, o, (w * R / 60.0, 2.6, R * 0.062), "seed")
    s = RIGHT * -52.0 - UP * 76.0 + NEAR * 10.0
    cut(s, 56.0, NEAR, RIGHT)
    string(f, [s + UP * 56.0, s + UP * 92.0 - NEAR * 2.0, line[7] - UP * 30.0], [2.4, 2.2, 2.2], 0.9, "thread")
    return f.finish(21.0, heart=ROOM)


SPECIES = {
    "Foxtail": (foxtail, "thin stems bowed over by fat bristly tails, soft hairs standing out past the seeds",
        "It nods at everyone who passes and goes home on their socks. Each element is its own plant."),
    "Cucumber": (cucumber, "a long bowed warty fruit cut clean at one end, and under it the round slice with its star of pointed seeds",
        "Cool all the way through, whatever the day is doing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
