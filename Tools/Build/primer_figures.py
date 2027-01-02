#!/usr/bin/env python3
"""A mitochondrion cut open, the place an electron might be, a wave of light and a tooth in section (FigureFlora).

    python3 Tools/Build/primer_figures.py [Species ...] [--elements]    # draw them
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
F = W.unit(NEAR * 0.90 + RIGHT * 0.34 + UP * 0.10)
X = W.unit(RIGHT - F * float(RIGHT @ F))
Y = np.cross(X, F)
Y = Y if float(Y @ UP) > 0 else -Y


def spot(u, v, z=0.0):
    return X * u + Y * v + F * z


def smooth(points, closed=True, passes=3):
    """Round the corners of a run of points in the picture's plane."""
    p = np.array(points, float)
    for _ in range(passes):
        q = np.roll(p, -1, axis=0) if closed else p[1:]
        a = p if closed else p[:-1]
        cut = np.empty((2 * len(a), 2))
        cut[0::2], cut[1::2] = a * 0.75 + q * 0.25, a * 0.25 + q * 0.75
        p = cut if closed else np.concatenate([p[:1], cut, p[-1:]])
    return np.concatenate([p, p[:1]]) if closed else p


def ribbon(f, line, zs, wide, thick, part, step=8.0, root=False):
    """A band standing on edge: it follows `line` in the picture's plane and is as deep as `zs` says."""
    run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    n = max(3, round(run[-1] / step))

    def at(s):
        return np.array([np.interp(s, run, line[:, 0]), np.interp(s, run, line[:, 1])])
    for i in range(n):
        a, m, b = (at(run[-1] * (i + q) / n) for q in (0.05, 0.5, 0.95))
        d = (b - a) / max(1e-6, float(np.linalg.norm(b - a)))
        for z in zs:
            f.plate(spot(m[0], m[1], z), X * -d[1] + Y * d[0], X * d[0] + Y * d[1], (wide, thick, float(np.linalg.norm(b - a)) * 1.03), part, root=root)
            root = False


def power_house():
    """The powerhouse of the cell, cut open the way every schoolbook cuts it: a fat bean of a coat and, just inside, a second skin that keeps folding in from above and below in long fingers. The far half of the coat is a few thin hoops. The crystal floats in the widest gap between the folds."""
    f = Figure()
    half, r = 46.0, 40.0
    coat = [(-half + r * math.cos(a), r * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 24)] + [(half + r * math.cos(a), r * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 24)]
    ribbon(f, np.array(coat + coat[:1]), (6.0, -5.0), 10.4, 5.0, "coat", step=8.8)
    s = r - 9.0
    inner = [(-half - s * 0.92, 0.0), (-half - s * 0.72, s * 0.72)]
    top = ((-60.0, -8.0), (-22.0, -15.0), (22.0, -15.0), (60.0, -8.0))
    low = ((41.0, 15.0), (-41.0, 15.0))
    for u, deep in top:
        inner += [(u - 8.0, s), (u - 6.0, s - 6.0), (u - 5.6, deep), (u + 5.6, deep), (u + 6.0, s - 6.0), (u + 8.0, s)]
    inner += [(half + s * 0.72, s * 0.72), (half + s * 0.92, 0.0), (half + s * 0.72, -s * 0.72)]
    for u, deep in low:
        inner += [(u + 8.0, -s), (u + 6.0, -s + 6.0), (u + 5.6, deep), (u - 5.6, deep), (u - 6.0, -s + 6.0), (u - 8.0, -s)]
    inner += [(-half - s * 0.72, -s * 0.72)]
    ribbon(f, smooth(inner, passes=2), (3.0,), 11.0, 3.6, "folds", step=7.4, root=True)
    for z in (0.42, 0.80):          # the far half
        q = math.sqrt(1 - z * z)
        ring = [(-half + r * q * math.cos(a), r * q * math.sin(a)) for a in np.linspace(math.pi / 2, 3 * math.pi / 2, 20)] + [(half + r * q * math.cos(a), r * q * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 20)]
        ribbon(f, np.array(ring + ring[:1]), (-10.0 - r * z,), 3.0, 3.0, "far coat", step=9.0)
    for u in (-half, 0.0, half):
        rr = r if abs(u) <= half else math.sqrt(max(1.0, r * r - (abs(u) - half) ** 2))
        for k in range(12):
            a = math.pi * (k + 0.5) / 12
            f.plate(spot(u, rr * math.cos(a), -10.0 - rr * math.sin(a)), W.unit(Y * math.cos(a) - F * math.sin(a)), W.unit(-Y * math.sin(a) - F * math.cos(a)), (3.0, 3.0, math.pi * rr / 12 * 0.94), "far coat")
    return f.finish(13.0, heart=ROOM)


def maybe_here():
    """The place an electron might be: two smooth swelling lobes, one above and one below, with their thin ends toward each other, and a ring round the waist between them that touches neither. The crystal is at the middle, the one place it never is."""
    f = Figure()
    T = W.unit(Y + X * 0.10 + F * 0.16)
    e1 = W.unit(X - T * float(X @ T))
    e2 = np.cross(T, e1)
    for s in (1.0, -1.0):
        rows = 13
        for i in range(rows):
            v0, v1 = i / rows, (i + 1) / rows

            def at(v):          # a teardrop, thin end at the middle
                th = math.pi * v
                return 57.0 - 43.0 * math.cos(th), 27.0 * math.sin(th) * (0.62 - 0.38 * math.cos(th)) + 0.4
            (h0, r0), (h1, r1) = at(v0), at(v1)
            h, r = at((v0 + v1) / 2)
            n = max(3, round(TAU * r / 9.4))
            long = math.hypot(h1 - h0, r1 - r0)
            for k in range(n):
                a = (k + 0.5 * (i % 2)) * TAU / n
                o = e1 * math.cos(a) + e2 * math.sin(a)
                along = (T * s * (h1 - h0) + o * (r1 - r0)) / long
                f.plate(T * s * h + o * r, W.unit(o * (h1 - h0) - T * s * (r1 - r0)), along, (TAU * r / n * 0.92, 3.4, long * 0.94), "lobe", root=(i == 0 and k == 0))
    big, small = 47.0, 11.5
    m = 32
    for i in range(m):          # the ring
        a = i * TAU / m
        o = e1 * math.cos(a) + e2 * math.sin(a)
        d = -e1 * math.sin(a) + e2 * math.cos(a)
        for k in range(8):
            b = (k + 0.5 * (i % 2)) * TAU / 8
            q = o * math.cos(b) + T * math.sin(b)
            f.plate(o * big + q * small, q, d, (TAU * small / 8 * 0.90, 3.4, TAU * (big + small * math.cos(b)) / m * 0.92), "ring")
    for k in range(4):          # four threads hold the ring to the middle
        a = (k + 0.5) * TAU / 4
        o = e1 * math.cos(a) + e2 * math.sin(a)
        for j in range(3):
            f.plate(o * (17.0 + 7.4 * j), T, o, (1.8, 1.8, 6.4), "thread", root=(j == 0))
    return f.finish(13.0, heart=ROOM)


def light_wave():
    """A wave of light, drawn as it is always drawn: one long straight line, a wave that rises and falls across it, a second wave of the same length that swings toward you and away, and from the line to each wave a row of thin struts. It ends in an arrow. The crystal sits under one crest."""
    f = Figure()
    ax = W.unit(X * 0.93 + F * 0.36)
    up = W.unit(Y - ax * float(Y @ ax))
    out = np.cross(ax, up)
    long, high, turns = 172.0, 38.0, 2.0
    low = -20.0 * up - ax * 21.5          # set so that the crystal hangs beneath a crest

    def wave(v, o):
        return low + ax * (v - 0.5) * long + o * high * math.sin(TAU * turns * v)
    n = 26
    for i in range(n):          # the line
        f.plate(low + ax * ((i + 0.5) / n - 0.5) * long, up, ax, (4.0, 4.0, long / n * 0.95), "line", root=(i == 15))
    for k in range(3):          # the arrow
        for s in (1.0, -1.0):
            for o in (up, out):
                f.plate(low + ax * (long / 2 + 13.0 - 6.0 * k) + o * s * (2.4 + 3.6 * k), W.unit(o * s + ax * 0.6), W.unit(-ax + o * s * 0.6), (4.0 + 2.0 * k, 3.0, 6.8), "arrow")
    for o, part in ((up, "wave"), (out, "cross wave")):
        fine = np.array([wave(v, o) for v in np.linspace(0, 1, 1600)])
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))])
        m = round(run[-1] / 7.4)
        side = np.cross(ax, o)
        for i in range(m):
            a, c, b = (fine[min(1599, int(np.searchsorted(run, run[-1] * (i + q) / m)))] for q in (0.04, 0.5, 0.96))
            d = W.unit(b - a)
            f.plate(c, W.unit(np.cross(d, side)), d, (9.0, 3.2, float(np.linalg.norm(b - a)) * 1.03), part)
        for i in range(24):          # the struts
            v = (i + 0.5) / 24
            tall = high * math.sin(TAU * turns * v)
            g = int(abs(tall) // 8.0)
            for j in range(g):
                f.plate(low + ax * (v - 0.5) * long + o * math.copysign(4.0 + (abs(tall) - 5.0) * (j + 0.5) / g, tall), ax, o, (1.8, 1.8, (abs(tall) - 5.0) / g * 0.92), "strut")
    return f.finish(13.0, heart=ROOM)


def wise_tooth():
    """A tooth cut down the middle: a broad crown with four low points, a waist and two long roots; inside the hard cap a softer body, and inside that a hollow the shape of the tooth itself, running down into each root, with the crystal in it."""
    f = Figure()

    def mirror(half):
        return half + [(-u, v) for u, v in reversed(half)]
    outline = mirror([(0.0, 40.0), (8.0, 41.0), (20.0, 53.0), (33.0, 52.0), (43.0, 40.0), (46.0, 22.0), (41.0, 4.0), (35.0, -8.0), (36.0, -28.0), (34.0, -52.0), (27.0, -78.0), (21.0, -88.0),
                      (15.0, -82.0), (14.0, -60.0), (10.0, -40.0), (0.0, -29.0)])
    hollow = mirror([(0.0, 13.0), (9.0, 15.0), (18.0, 22.0), (24.0, 18.0), (24.0, 2.0), (22.5, -10.0), (25.0, -30.0), (24.0, -56.0), (20.6, -74.0), (18.4, -60.0), (17.0, -34.0), (10.0, -17.0), (0.0, -13.0)])
    cap = [(-37.0, 3.0), (-38.5, 20.0), (-35.0, 36.0), (-28.0, 43.0), (-20.0, 43.0), (-10.0, 32.0), (0.0, 30.0), (10.0, 32.0), (20.0, 43.0), (28.0, 43.0), (35.0, 36.0), (38.5, 20.0), (37.0, 3.0)]
    ribbon(f, smooth(outline, passes=2), (14.0, 2.0, -10.0), 11.2, 5.0, "tooth", step=8.6)
    ribbon(f, smooth(cap, closed=False, passes=2), (8.0,), 7.0, 3.0, "cap line", step=7.6)
    ribbon(f, smooth(hollow, passes=2), (6.0, -4.0), 8.6, 3.0, "hollow", step=7.4, root=True)
    # the far side closes over, in rows that follow the outline
    line = smooth(outline, passes=2)
    for g, (scale, z) in enumerate(((0.80, -19.0), (0.52, -25.0))):
        inn = np.array([(p[0] - np.sign(p[0]) * min(abs(p[0]), 25.0) * 0 , p[1]) for p in line])
        centre = np.array([(np.sign(p[0]) * (24.0 if p[1] < -30.0 else 0.0), p[1] * (0.86 if g else 0.94) + (2.0 if p[1] < 0 else 0.0)) for p in inn])
        ribbon(f, centre + (inn - np.stack([centre[:, 0], inn[:, 1]], 1)) * scale, (z,), 4.0, 4.0, "far side", step=8.6)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "PowerHouse": (power_house, "a fat bean of a coat cut open, and inside it a second skin that folds in from above and below in long fingers",
        "The powerhouse of the cell. You knew that. It is the one thing everybody knows. Each element is its own plant."),
    "MaybeHere": (maybe_here, "two swelling lobes with their thin ends toward each other, and a ring round the waist between them that touches neither",
        "It is somewhere in here. Asking makes it worse. Each element is its own plant."),
    "LightWave": (light_wave, "one long straight line that ends in an arrow, with two waves of the same length crossing it at right angles on rows of thin struts",
        "Eight minutes from the sun, and it hasn't slowed down once. Each element is its own plant."),
    "WiseTooth": (wise_tooth, "a tooth cut down the middle: a broad crown with low points, two long roots, and a hollow of the same shape inside",
        "Late, sideways, and certain it is needed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
