#!/usr/bin/env python3
"""From the wood and the potato patch: a bean seedling, an oak in winter, a potato plant pulled up whole, a hollow fallen log and a bough of cherry blossom (FigureFlora).

    python3 Tools/Build/hollow_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def oval(f, p, d, n, long, wide, part="leaf", rows=5):
    """A small plain leaf from p along d, facing n: two staves to a row, folded a little down the middle."""
    d = W.unit(d)
    n = W.unit(n - d * float(np.dot(n, d)))
    s = np.cross(d, n)
    for j in range(rows):
        t = (j + 0.5) / rows
        half = wide * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.8
        for e in (-1.0, 1.0):
            f.plate(p + d * long * t + s * e * half * 0.52, W.unit(n + s * e * 0.28), W.unit(d - n * 0.5 * (t - 0.4)), (half * 0.94, 1.7, long / rows * 0.92), part)


def seedling():
    """A bean seedling an hour out of the ground: the split seed still on it, a root with side roots going down, a stem still bent like a crook, and two broad first leaves opening on a small bud."""
    f = Figure()
    P, r = bent([-UP * 40.0 + X * 20.0, -UP * 14.0 + X * 25.0, UP * 14.0 + X * 25.0, UP * 44.0 + X * 14.0, UP * 74.0 - X * 4.0], [6.4, 6.2, 5.8, 5.4, 5.0], 8.6)
    lathe(f, P, r, 8, 2.4, "stem", root=True)
    P2, r2 = bent([-UP * 44.0 + X * 18.0, -UP * 70.0 + X * 6.0, -UP * 104.0 + X * 2.0, -UP * 146.0 + X * 9.0], [5.6, 4.6, 3.4, 1.8], 8.6)
    lathe(f, P2, r2, 6, 2.0, "root")
    for k in range(16):          # side roots, longest above
        i = 1 + k * (len(P2) - 4) // 16
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        long = 34.0 - 1.5 * k
        line, _ = bent([P2[i] + o * 3.0, P2[i] + o * (4.0 + long * 0.5) - UP * 5.0, P2[i] + o * (4.0 + long) - UP * (15.0 + 4.0 * math.sin(k * 2.2))], [1.0] * 3, 8.2)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, W.unit(np.cross(q - p, np.cross(UP, o))), 2.2, 1.8, "root")
    for e in (-1.0, 1.0):          # the two halves of the seed, swung open like a door, the crystal between them
        ax = W.unit(UP * 0.92 + FACE * 0.05 + X * 0.18 * e)
        out = W.unit(X * e * 0.86 + FACE * 0.10)
        c = -X * 6.0 - UP * 2.0 + X * 17.0 * e if e < 0 else X * 44.0 - UP * 4.0
        u = W.unit(np.cross(ax, out))
        for i in range(8):
            h = -34.0 + 68.0 * (i + 0.5) / 8
            w = 25.0 * math.sqrt(max(0.05, 1.0 - (h / 36.0) ** 2))
            for j in range(7):          # the round back
                a = (j - 3) * math.pi / 7.6
                g = out * math.cos(a) + u * math.sin(a)
                n = W.unit(g + ax * h / 40.0)
                f.plate(c + ax * h + (out * math.cos(a) * 0.62 + u * math.sin(a)) * w, n, W.unit(ax - n * float(np.dot(ax, n))), (w * math.pi / 7.6 * 0.94, 2.2, 8.2), "seed")
    for end in (-X * 22.0 - UP * 35.0, X * 40.0 - UP * 37.0):          # what still ties them to the stem
        line, _ = bent([X * 22.0 - UP * 36.0, (X * 22.0 - UP * 36.0 + end) / 2 - UP * 5.0, end], [1.0] * 3, 8.0)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, UP, 6.0, 2.6, "seed")
    top = P[-1]
    for e in (-1.0, 1.0):          # the first two leaves
        d = W.unit(X * e * 0.90 + UP * 0.42 + FACE * 0.10)
        n = W.unit(UP * 0.72 - X * e * 0.35 + FACE * 0.55)
        n = W.unit(n - d * float(np.dot(n, d)))
        s = np.cross(d, n)
        bar(f, top, top + d * 9.0, n, 4.0, 3.0, "stalk", fill=1.0)
        half = ((0.0, 0.10), (0.10, 0.34), (0.32, 0.46), (0.58, 0.40), (0.82, 0.21), (1.0, 0.03))
        long = 82.0
        for j in range(10):
            t = (j + 0.5) / 10
            w = float(np.interp(t, [a for a, _ in half], [b for _, b in half])) * long
            m = max(1, round(w / 11.0))
            back = 26.0 * t * t
            slope = W.unit(d * long - n * 52.0 * t)
            bar(f, top + d * (9.0 + long * j / 10) - n * (26.0 * (j / 10) ** 2 - 2.4), top + d * (9.0 + long * (j + 1) / 10) - n * (26.0 * ((j + 1) / 10) ** 2 - 2.4), n, 3.0 - 0.18 * j, 2.4, "vein")
            for k in range(m):
                for g in (-1.0, 1.0):
                    x = w * (k + 0.5) / m
                    f.plate(top + d * (9.0 + long * t) - n * (back + 0.0032 * x * x) + s * g * (x + 0.8), W.unit(n + s * g * 0.0064 * x * 2 + d * 0.5 * t), slope, (w / m * 0.92, 1.8, 8.0), "leaf")
    for k in range(3):          # the bud
        o = X * math.cos(k * TAU / 3) + FACE * math.sin(k * TAU / 3)
        bar(f, top + o * 3.0 + UP * 2.0, top + UP * 13.0 + o * 1.0, o, 5.0, 2.4, "bud", fill=1.0)
    return f.finish(12.0, heart=ROOM)


def winter_oak():
    """An old oak in winter: a rugged trunk and great elbowed limbs that fork and fork again into a wide dome of bare twigs."""
    f = Figure()
    base = -FACE * 30.0
    P, r = bent([base - UP * 126.0 + X * 5.0, base - UP * 112.0 + X * 3.0, base - UP * 76.0 - X * 3.0, base - UP * 40.0 + X * 1.0], [15.0, 11.5, 9.6, 9.0], 8.6)
    lathe(f, P, r, 9, 3.0, "trunk", root=True)
    for k in range(7):          # roots
        a = k * TAU / 7 + 0.2
        o = X * math.cos(a) + FACE * math.sin(a)
        line, w = bent([base + X * 4.0 - UP * 116.0 + o * 15.0, base + X * 5.0 - UP * 126.0 + o * 24.0, base + X * 5.0 - UP * 131.0 + o * (40.0 + 9.0 * math.sin(k * 2.0))], [5.0, 3.6, 1.6], 8.2)
        for p, q, b in zip(line[:-1], line[1:], w):
            bar(f, p, q, W.unit(np.cross(q - p, np.cross(UP, o))), b * 1.8, b, "root")

    def limb(p, d, long, thick, level, seed):
        """One limb: it bends at an elbow, then forks; each fork is thinner and turns further toward the light."""
        turn = lambda k: math.sin(seed * 12.9898 + k * 78.233)
        side = W.unit(np.cross(d, UP + X * 0.01))
        up = np.cross(side, d)
        d1 = W.unit(d + side * 0.30 * turn(1) + up * 0.22 * turn(2))
        d2 = W.unit(d1 + side * 0.45 * turn(3) + UP * (0.24 if level else 0.42))
        m, e = p + d1 * long * 0.52, p + d1 * long * 0.52 + d2 * long * 0.48
        line, w = bent([p, m, e], [thick, thick * 0.84, thick * 0.70], 8.6)
        if thick > 3.4:
            lathe(f, line, w, max(5, round(thick)), 2.6, "limb")
        else:
            for a, b, c in zip(line[:-1], line[1:], w):
                bar(f, a, b, W.unit(np.cross(b - a, side)), max(1.8, c * 1.7), max(1.6, c * 1.5), "twig")
        if level == 4:
            return
        forks = 3 if level in (1, 2) else 2
        for k in range(forks):
            a = TAU * k / forks + seed * 1.7 + level
            s2 = W.unit(np.cross(d2, UP + X * 0.013))
            u2 = np.cross(s2, d2)
            spread = (0.62, 0.72, 0.80, 0.85)[level]
            g = W.unit(d2 + (s2 * math.cos(a) + u2 * math.sin(a)) * spread + UP * 0.10)
            limb(e, g, long * (0.80 + 0.10 * math.sin(seed + k * 2.0)), thick * 0.66, level + 1, seed * 1.37 + k * 0.91 + 0.3)

    for k, (a, lift, long, thick, low) in enumerate(((0.35, 0.34, 50.0, 6.6, 1), (1.75, 0.55, 44.0, 6.0, 0), (2.85, 0.30, 52.0, 6.6, 2), (4.35, 0.60, 42.0, 5.8, 0), (5.35, 0.45, 46.0, 5.8, 1), (3.6, 2.6, 42.0, 6.8, 0))):          # the great limbs, nearly level, two of them from lower down
        o = X * math.cos(a) + FACE * math.sin(a)
        limb(P[-1 - low] + o * 7.0, W.unit(o + UP * lift), long, thick, 0, k * 1.13 + 0.4)
    return f.finish(12.0, heart=ROOM)


def potato():
    """A potato plant pulled up whole: a bush of leaves in pairs above, and below the ground line pale stolons each ending in a lumpy tuber with shallow eyes, the crystal in the greatest."""
    f = Figure()
    crown = UP * 58.0 - FACE * 22.0
    for k in range(7):          # the stems and their leaves
        a = k * TAU / 7 + 0.3
        o = X * math.cos(a) + FACE * math.sin(a)
        tall = 70.0 + 14.0 * math.sin(k * 2.6)
        line, w = bent([crown + o * 5.0, crown + o * 16.0 + UP * tall * 0.5, crown + o * 40.0 + UP * tall], [3.6, 3.2, 2.2], 8.6)
        lathe(f, line, w, 5, 1.8, "stem", root=k == 0)
        for i in range(3, len(line), 2):
            e = 1.0 if i % 4 == 1 else -1.0
            d = W.unit(o * 0.6 + np.cross(UP, o) * e + UP * 0.25)
            oval(f, line[i] + d * 3.0, d, UP + o * 0.4, 32.0, 10.5, rows=4)
        d = W.unit(o + UP * 0.5)
        oval(f, line[-1], d, UP - o * 0.3, 38.0, 12.5, rows=5)
    lathe(f, [crown + UP * 6.0, crown - UP * 3.0, crown - UP * 12.0], [6.0, 7.5, 5.0], 8, 2.4, "crown")
    tubers = ((UP * 0.0 - FACE * 0.0, 1.0, X * 0.9 + UP * 0.25), (-X * 70.0 - UP * 14.0 - FACE * 10.0, 0.62, -X * 0.7 + UP * 0.6), (X * 74.0 - UP * 22.0 - FACE * 16.0, 0.68, X * 0.6 + UP * 0.7), (-X * 40.0 - UP * 62.0 - FACE * 12.0, 0.66, X * 0.95 + UP * 0.2), (X * 34.0 - UP * 70.0 - FACE * 14.0, 0.56, -X * 0.4 + UP * 0.9), (X * 2.0 - UP * 26.0 - FACE * 78.0, 0.52, X + UP * 0.4))
    for t, (c, s, ax) in enumerate(tubers):
        ax = W.unit(ax)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        prof = W.resample(np.array([(-38.0, 3.0, 0.0), (-35.0, 14.0, 0.0), (-22.0, 26.0, 0.0), (0.0, 29.0, 0.0), (20.0, 27.0, 0.0), (34.0, 16.0, 0.0), (38.0, 3.0, 0.0)]) * s, 8.6)
        m = round(TAU * 29.0 * s / 10.8)
        bump = lambda h, a: 1.0 + 0.09 * math.sin(2 * a + h * 0.05 + t) + 0.05 * math.sin(3 * a - h * 0.09)
        for j, ((h0, w0, _), (h1, w1, _)) in enumerate(zip(prof[:-1], prof[1:])):
            for i in range(m):
                a = (i + 0.5 * (j % 2)) * TAU / m
                g = u * math.cos(a) + v * math.sin(a)
                if t == 0 and float(np.dot(g, -FACE)) > 0.78 and (w0 + w1) / 2 > 20.0:          # the way in, at the back
                    continue
                p, q = c + ax * h0 + g * w0 * bump(h0, a), c + ax * h1 + g * w1 * bump(h1, a)
                k = W.unit(np.cross(np.cross(q - p, g), q - p))
                bar(f, p, q, k if float(np.dot(k, g)) > 0 else -k, max(1.6, TAU * (w0 + w1) / 2 / m * 0.93), 2.4, "tuber")
                if (i * 3 + j * 5 + t) % 11 == 0 and (w0 + w1) / 2 > 14.0 * s:          # an eye, with its little brow
                    e = (p + q) / 2 + g * 3.0
                    bar(f, e - np.cross(ax, g) * 3.6, e + np.cross(ax, g) * 3.6, g, 2.2, 2.4, "eye", fill=1.0)
        end = min((c + ax * 38.0 * s, c - ax * 38.0 * s), key=lambda p: float(np.linalg.norm(p - crown)))          # the stolon it hangs from
        line, w = bent([crown - UP * 12.0, (crown + end) / 2 + (end - crown) * np.array([0.22, 0.0, 0.22]) - UP * 2.0, end], [2.0, 1.8, 2.0], 8.4)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, W.unit(np.cross(q - p, X + UP * 0.01)), 3.4, 3.0, "stolon")
    for k in range(12):          # fine roots
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        line, _ = bent([crown - UP * 10.0 + o * 4.0, crown - UP * 20.0 + o * 24.0, crown - UP * (40.0 + 9.0 * math.sin(k * 1.9)) + o * 48.0], [1.0] * 3, 8.6)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, W.unit(np.cross(q - p, np.cross(UP, o))), 1.6, 1.4, "root")
    return f.finish(12.0, heart=ROOM)


def fallen_log():
    """A hollow log lying on the wood floor: bark in long broken plates round a tunnel, ring marks at the sawn ends, a snapped branch, a stair of bracket fungi along the top and a tuft of fern."""
    f = Figure()
    ax = W.unit(X + UP * 0.08 + FACE * 0.24)
    v = W.unit(UP - ax * float(np.dot(UP, ax)))
    u = np.cross(ax, v)
    way = lambda a: u * math.cos(a) + v * math.sin(a)
    n = 26
    size = lambda h, a: 41.0 - 0.055 * h + 2.4 * math.sin(3 * a + h * 0.02) + 1.6 * math.sin(h * 0.05)
    rows = 24
    for j in range(rows):
        h0, h1 = -108.0 + 216.0 * j / rows, -108.0 + 216.0 * (j + 1) / rows
        for i in range(n):
            a = i * TAU / n + 0.05 * math.sin(j * 1.3)
            up = math.sin(a)
            if -8 < (h0 + h1) / 2 < 40 and up > 0.55 and math.cos(a) > -0.45:          # rotted through on top
                continue
            if (i * 5 + j * 3) % 23 == 0 and up > -0.3:          # a plate of bark gone
                continue
            g = way(a)
            r0, r1 = size(h0, a), size(h1, a)
            thick = 3.4 + 2.4 * ((i + j // 3) % 3 == 0)
            bar(f, ax * h0 + g * r0, ax * h1 + g * r1, g, TAU * r0 / n * 0.92, thick, "bark", root=j == rows // 2 and i == 20)
    for e in (-1.0, 1.0):          # the ends: a ring of pale wood inside the bark
        for r in (34.0 - 5.8 * e,):
            m = round(TAU * r / 10.5)
            for i in range(m):
                a0, a1 = i * TAU / m, (i + 1) * TAU / m
                bar(f, ax * e * 105.0 + way(a0) * r, ax * e * 105.0 + way(a1) * r, ax * e, 6.8, 3.0, "ring")
    b0 = ax * 62.0 + way(2.2) * 40.0          # the snapped branch
    line, w = bent([b0, b0 + way(2.2) * 16.0 + UP * 4.0, b0 + way(2.0) * 40.0 + ax * 12.0], [10.0, 8.0, 7.0], 8.5)
    lathe(f, line, w, 7, 2.6, "branch")
    for k, (h, a, big) in enumerate(((-84.0, 0.85, 26.0), (-62.0, 0.45, 32.0), (-38.0, 0.95, 24.0), (-22.0, 0.30, 29.0), (52.0, 0.55, 27.0), (74.0, 0.15, 22.0))):          # brackets, facing the light
        a = math.pi - a          # the side toward the light
        g = way(a)
        c = ax * h + g * (size(h, a) + 2.0)
        out = W.unit(g * 1.0 + FACE * 0.5 - UP * float(np.dot(g, UP)) * 0.8)
        t = W.unit(np.cross(UP, out))
        for r in (0.36, 0.72, 1.0):
            m = max(2, round(math.pi * big * r / 11.0))
            for i in range(m):
                b = (i + 0.5) * math.pi / m - math.pi / 2
                d = out * math.cos(b) + t * math.sin(b)
                f.plate(c + d * big * (r - 0.16) + UP * (4.0 - 4.5 * r), W.unit(UP + d * 0.35), W.unit(d - UP * 0.35), (math.pi * big * r / m * 0.92, 3.2, big * 0.32), "bracket")
    root = -ax * 6.0 + way(1.9) * 41.0          # ferns at the hole
    for k in range(6):
        a = k * TAU / 6 + 0.4
        o = X * math.cos(a) + FACE * math.sin(a)
        line, _ = bent([root + o * 3.0, root + o * 16.0 + UP * 24.0, root + o * 38.0 + UP * 32.0, root + o * 56.0 + UP * 22.0], [1.0] * 4, 8.0)
        t = np.cross(UP, o)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, W.unit(np.cross(t, q - p)), 2.0, 1.8, "stalk")
            if i:
                long = 15.0 * (1.0 - 0.75 * i / len(line))
                for e in (-1.0, 1.0):
                    bar(f, q + t * e * 1.4, q + W.unit(t * e + (q - p) * 0.05) * long, W.unit(np.cross(t, q - p)), 5.4, 1.5, "leaflet", fill=1.0)
    return f.finish(12.0, heart=ROOM)


def blossom():
    """A bough of cherry in blossom: an angular dark branch that changes its mind at every bud, crowded with open flowers of five notched petals round a brush of stamens, round buds on thin stalks, and no leaves yet."""
    f = Figure()
    back = -FACE * 34.0
    knots = [back - X * 122.0 - UP * 62.0, back - X * 84.0 - UP * 26.0, back - X * 46.0 - UP * 22.0, back - X * 6.0 + UP * 14.0, back + X * 34.0 + UP * 16.0, back + X * 70.0 + UP * 50.0, back + X * 112.0 + UP * 58.0]
    P, r = bent(knots, [8.0, 7.0, 6.0, 5.2, 4.4, 3.4, 2.0], 8.6)
    lathe(f, P, r, 7, 2.4, "branch", root=True)
    side, w = bent([knots[2], knots[2] + UP * 30.0 + X * 6.0, knots[2] + UP * 62.0 - X * 12.0, knots[2] + UP * 88.0 - X * 4.0], [4.4, 3.8, 3.0, 1.8], 8.6)
    lathe(f, side, w, 6, 2.0, "branch")
    low, w = bent([knots[4], knots[4] - UP * 26.0 + X * 14.0, knots[4] - UP * 44.0 + X * 42.0], [3.8, 3.2, 1.8], 8.6)
    lathe(f, low, w, 6, 2.0, "branch")
    twigs = np.vstack([P, side, low])

    def stalk(c, wide=2.0):
        g = min(twigs, key=lambda p: float(np.linalg.norm(p - c)))
        line, _ = bent([g, (g + c) / 2 + UP * 2.0, c], [1.0] * 3, 8.0)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, FACE, wide, wide, "stalk")
        return W.unit(c - g)

    def flower(c, look, s, spin):
        n = W.unit(look)
        u = W.unit(np.cross(UP, n))
        v = np.cross(n, u)
        for k in range(5):
            a = spin + k * TAU / 5
            o = u * math.cos(a) + v * math.sin(a)
            t = np.cross(n, o)
            cup = lambda q: 0.30 * q * q / 30.0          # each petal rises toward its rim
            rows = ((8.0, 7.6, ((0.0, 8.5),)), (16.0, 8.2, ((-4.7, 9.4), (4.7, 9.4))), (24.4, 8.2, ((-6.2, 12.4), (6.2, 12.4))), (32.6, 7.6, ((-7.6, 10.0), (7.6, 10.0))))
            for q, long, cells in rows:
                for x, wide in cells:
                    slope = W.unit(o + n * 0.02 * q)
                    f.plate(c + (o * q + t * x + n * (cup(q) + 0.012 * x * x)) * s, W.unit(n - o * 0.02 * q - t * 0.03 * x), slope, (wide * s * 0.95, 1.8, long * s * 0.95), "petal")
        for k in range(9):          # the stamens, splayed, each with a bead
            a = spin + 0.3 + k * TAU / 9
            o = u * math.cos(a) + v * math.sin(a)
            p, q = c + (o * 3.4 + n * 2.0) * s, c + (o * 11.0 + n * 11.0) * s
            bar(f, p, q, np.cross(n, o), 1.5, 1.5, "stamen", fill=1.0)
            bar(f, q, q + W.unit(q - p) * 3.0 * s, np.cross(n, o), 3.0 * s, 3.0 * s, "bead", fill=1.0)

    eye = W.unit(FACE + X * 0.45)
    flower(-eye * 19.0, eye + UP * 0.10, 1.12, 0.30)          # the greatest, with the crystal before it
    stalk(-eye * 22.0 - UP * 2.0)
    for c, look, s, spin in ((X * 62.0 + UP * 34.0 - FACE * 8.0, eye + X * 0.35 + UP * 0.5, 1.0, 0.9), (-X * 58.0 - UP * 6.0 - FACE * 12.0, eye - X * 0.8 - UP * 0.1, 1.02, 0.1), (-X * 34.0 + UP * 52.0 - FACE * 12.0, eye - X * 0.5 + UP * 0.6, 0.96, 0.5), (X * 28.0 - UP * 52.0 - FACE * 10.0, eye - UP * 0.7, 0.98, 1.1), (X * 92.0 - UP * 22.0 - FACE * 14.0, eye + X * 0.7 - UP * 0.3, 0.94, 0.7), (X * 118.0 + UP * 50.0 - FACE * 22.0, eye + X * 0.6 + UP * 0.4, 0.88, 0.2), (-X * 60.0 + UP * 82.0 - FACE * 26.0, eye - X * 0.3 + UP * 0.3, 0.86, 1.0)):
        flower(c, look, s, spin)
        stalk(c - W.unit(look) * 3.0)
    for c in (X * 20.0 + UP * 48.0 - FACE * 24.0, X * 86.0 + UP * 82.0 - FACE * 30.0, -X * 20.0 + UP * 86.0 - FACE * 30.0, -X * 84.0 - UP * 54.0 - FACE * 22.0, X * 66.0 - UP * 50.0 - FACE * 20.0):          # buds
        d = stalk(c, 2.4)
        lathe(f, [c - d * 1.0, c + d * 5.0, c + d * 12.0, c + d * 17.0], [3.0, 7.0, 6.4, 2.0], 7, 2.2, "bud")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Seedling": (seedling, "a crooked stem out of a seed split open round the crystal, a root with side roots, and two broad first leaves with a bud between",
        "It has been a plant for one hour and has already found up. Each element is its own plant."),
    "WinterOak": (winter_oak, "a rugged trunk and elbowed limbs that fork and fork again into a wide dome of bare twigs",
        "It is not dead. It is thinking about March. Each element is its own plant."),
    "Potato": (potato, "a bush of paired leaves above, and below it pale runners each ending in a lumpy tuber with shallow eyes",
        "All the good part is where nobody looks. Each element is its own plant."),
    "FallenLog": (fallen_log, "a hollow log you can fly through, bark in broken plates, sawn ends with rings, a stair of bracket fungi and a tuft of fern",
        "It is busier now than it was in all the years it stood. Each element is its own plant."),
    "CherryBlossom": (blossom, "an angular bare branch crowded with open flowers of five notched petals, brushes of stamens and round buds on thin stalks",
        "One week a year, and everybody comes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
