#!/usr/bin/env python3
"""Three things to steer by: a sun with its worlds, seven stars joined up and a black hole with its light bent over it (FigureFlora).

    python3 Tools/Build/orbit_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np


def globe(f, c, r, part, up=UP, skip=None, thick=3.4, root=False):
    """A round thing in flat pieces, laid in rows from pole to pole."""
    rows = max(3, round(math.pi * r / 8.8))
    e1 = W.unit(np.cross(up, NEAR + RIGHT * 0.2))
    e2 = np.cross(up, e1)
    first = root
    for g in range(rows):
        th = math.pi * (g + 0.5) / rows
        n = max(3, round(TAU * r * math.sin(th) / 8.8))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            o = e1 * math.cos(a) + e2 * math.sin(a)
            d = o * math.sin(th) + up * math.cos(th)
            if skip and skip(d):
                continue
            f.plate(c + d * r, d, W.unit(np.cross(d, np.cross(o, up))), (TAU * r * math.sin(th) / n * 0.93, thick, math.pi * r / rows * 0.95), part, root=first)
            first = False


def sun_and_worlds():
    """A sun with the crystal inside it and short flames all round, four rings of orbit about it in one tipped plane, a small world, a middling one with a moon, a great banded one and one with a ring of its own, each riding its line."""
    f = Figure()
    up = W.unit(UP * 0.86 + NEAR * 0.50)
    e1 = W.unit(np.cross(up, UP))
    e2 = np.cross(up, e1)

    def at(r, a):
        return e1 * r * math.cos(a) + e2 * r * math.sin(a)
    globe(f, up * 0.0, 25.0, "sun", up, skip=lambda d: float(d @ NEAR) > 0.90, root=True)
    for i in range(26):          # flames
        z = 1.0 - 2.0 * (i + 0.5) / 26
        d = up * z + at(math.sqrt(1 - z * z), i * W.GOLDEN)
        if float(d @ NEAR) > 0.80:
            continue
        f.plate(d * 32.0, W.unit(np.cross(d, up + e1 * 0.1)), d, (5.0, 2.4, 9.0), "flame")
    worlds = ((51.0, 2.5, 6.5), (74.0, 5.35, 10.0), (104.0, 0.55, 18.5), (133.0, 3.55, 13.0))
    for k, (r, a0, size) in enumerate(worlds):
        n = round(TAU * r / 9.4)
        for i in range(n):          # the line it rides
            a = i * TAU / n
            p = at(r, a)
            if np.linalg.norm(p - at(r, a0)) < size + 1.0:
                continue
            f.plate(p, up, at(-math.sin(a), 0.0) + e2 * math.cos(a), (2.4, 2.0, 8.2), "orbit")
        for s in range(4):          # spokes of light, so the rings hang on the sun
            a = a0 + 0.9 + s * TAU / 4
            r0 = 27.0 if k == 0 else worlds[k - 1][0]
            m = max(1, round((r - r0) / 9.5))
            for q in range(1, m):
                f.plate(at(r0 + (r - r0) * q / m, a), up, W.unit(at(1.0, a)), (1.6, 1.6, 3.2), "light")
        globe(f, at(r, a0), size, "world", up if k != 3 else W.unit(up + e1 * 0.5))
    p = at(74.0, 5.35)          # a moon
    for i in range(12):
        a = i * TAU / 12
        f.plate(p + W.unit(e1 + up * 0.4) * 17.0 * math.cos(a) + e2 * 17.0 * math.sin(a), up, W.unit(-W.unit(e1 + up * 0.4) * math.sin(a) + e2 * math.cos(a)), (1.8, 1.8, 6.4), "orbit")
    globe(f, p + e2 * -17.0, 4.6, "world", up)
    c = at(104.0, 0.55)          # bands on the great one
    for y in (-6.0, 5.0):
        rr = math.sqrt(18.5 ** 2 - y * y) + 3.4
        n = round(TAU * rr / 8.4)
        for i in range(n):
            o = at(1.0, i * TAU / n)
            f.plate(c + up * y + o * rr, o, W.unit(np.cross(o, up)), (3.6, 2.4, 7.6), "band")
    c, u = at(133.0, 3.55), W.unit(up + e1 * 0.5)          # and a ring on the last
    x1 = W.unit(np.cross(u, NEAR))
    x2 = np.cross(u, x1)
    for r in (20.0, 27.0):
        n = round(TAU * r / 7.4)
        for i in range(n):
            a = i * TAU / n
            o = x1 * math.cos(a) + x2 * math.sin(a)
            f.plate(c + o * r, u, W.unit(np.cross(o, u)), (6.2, 1.8, 6.9), "ring")
    return f.finish(13.0, heart=ROOM)


def seven_stars():
    """The seven stars of the Plough joined by a thin line: four at the corners of the pan and three along the bent handle, each a sharp eight-pointed star, the brightest open at the middle with the crystal in it."""
    f = Figure()
    X = W.unit(RIGHT * 0.98 + NEAR * 0.2)
    Z = W.unit(np.cross(X, UP))
    raw = {"dubhe": (98.0, 40.0), "merak": (92.0, -14.0), "phecda": (32.0, -30.0), "megrez": (22.0, 6.0), "alioth": (-24.0, 22.0), "mizar": (-62.0, 36.0), "alkaid": (-108.0, 16.0)}
    ox, oy = raw["megrez"]
    stars = {k: X * (x - ox) * 0.96 + UP * (y - oy) * 1.35 + Z * 16.0 * math.sin(i * 1.9) * (k != "megrez") for i, (k, (x, y)) in enumerate(raw.items())}
    size = {"dubhe": 23.0, "merak": 19.0, "phecda": 18.0, "megrez": 27.0, "alioth": 23.0, "mizar": 21.0, "alkaid": 22.0}
    first = True
    for name, c in stars.items():
        s = size[name]
        for i in range(8):          # points: four long, four short
            a = i * TAU / 8
            d = X * math.cos(a) + UP * math.sin(a)
            long = s if i % 2 == 0 else s * 0.56
            m = max(1, round((long - 7.0) / 7.6))
            for q in range(m):
                v = (q + 0.5) / m
                w = 7.6 * (1.0 - v) + 1.8
                r0 = 14.0 if name == "megrez" else 7.0
                f.plate(c + d * (r0 + (long - 7.0) * v), Z, d, (w, w * 0.7, (long - 7.0) / m * 0.96), "star", root=first)
                first = False
        for sgn in (-1, 1):
            f.plate(c + Z * sgn * (10.0 if name == "megrez" else 5.0), Z, UP, (4.0, 9.0, 4.0), "star")
        r = 12.5 if name == "megrez" else 5.8
        n = 12 if name == "megrez" else 6
        for i in range(n):
            o = X * math.cos((i + 0.5) * TAU / n) + UP * math.sin((i + 0.5) * TAU / n)
            f.plate(c + o * r, o, Z, (5.6, 2.6, 7.0), "star")
    order = [("dubhe", "merak"), ("merak", "phecda"), ("phecda", "megrez"), ("megrez", "dubhe"), ("megrez", "alioth"), ("alioth", "mizar"), ("mizar", "alkaid")]
    for a, b in order:          # the line
        p, q = stars[a], stars[b]
        d = W.unit(q - p)
        p, q = p + d * size[a] * 0.62, q - d * size[b] * 0.62
        m = max(1, round(float(np.linalg.norm(q - p)) / 9.6))
        for i in range(m):
            f.plate(p + (q - p) * (i + 0.5) / m, Z, d, (2.4, 2.4, float(np.linalg.norm(q - p)) / m * 0.80), "line")
    return f.finish(13.0, heart=ROOM)


def black_hole():
    """A black hole with the crystal where the dark is: a round empty middle edged with one thin bright ring, a broad flat disc of light round it seen nearly from the side, crossing in front, and the far half of the same disc bent up over the top and under the bottom like a halo."""
    f = Figure()
    X = RIGHT
    up = W.unit(UP * 0.985 + NEAR * 0.17)
    fw = W.unit(np.cross(X, up))
    r = 37.0          # the thin ring at the edge of the dark, facing you
    n = round(TAU * r / 7.4)
    for i in range(n):
        a = i * TAU / n
        o = X * math.cos(a) + UP * math.sin(a)
        f.plate(o * r, NEAR, -X * math.sin(a) + UP * math.cos(a), (4.4, 4.4, 7.0), "edge", root=i == 0)
    for q in range(4):          # the halo: the far side of the disc, bent up over the top and thinner underneath
        r = 47.0 + 8.4 * q
        n = round(TAU * r / 9.0)
        for i in range(n):
            a = i * TAU / n
            s = math.sin(a)
            if q > (3 if s > 0.0 else 0) or (s < -0.15 and q > 0) or abs(s) < 0.12:
                continue
            o = X * math.cos(a) + UP * s
            back = -NEAR * (4.0 + 5.0 * q * max(0.0, s))
            f.plate(o * r + back, W.unit(NEAR + o * 0.25 * q), -X * math.sin(a) + UP * math.cos(a), (7.6 - 0.8 * q, 2.6, 8.4), "halo")
    for q in range(10):          # the disc
        r = 45.0 + 8.8 * q
        n = round(TAU * r / 9.2)
        for i in range(n):
            a = (i + 0.37 * q) * TAU / n
            streak = math.sin(a * 2.0 + q * 0.9) + 0.6 * math.sin(a * 5.0 - q * 1.7)
            if q > 6 and streak < -0.25 * (9 - q):
                continue
            w = 7.9 - 0.42 * q + 0.8 * streak
            o = X * math.cos(a) + fw * math.sin(a)
            f.plate(o * r + up * (0.9 * math.sin(a * 3.0 + q)), up, -X * math.sin(a) + fw * math.cos(a), (max(3.0, w), 2.6, 8.7), "disc")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SunAndWorlds": (sun_and_worlds, "a sun with short flames and four thin rings of orbit tipped toward you, a small world, one with a moon, a great banded one and one with a ring of its own, each riding its line",
        "Not to scale. If it were, you would not be able to find the others. Each element is its own plant."),
    "SevenStars": (seven_stars, "the seven stars of the Plough joined by a thin line, four at the corners of the pan and three along the bent handle, the middle one open with the crystal in it",
        "Follow the two at the end and you will never be lost, only far away. Each element is its own plant."),
    "BlackHole": (black_hole, "a round empty middle edged with one thin ring, a broad flat disc of light crossing in front of it and the far half of the same disc bent up over the top like a halo",
        "It is all right to look. It is not all right to lean. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
