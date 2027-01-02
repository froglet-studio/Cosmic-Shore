#!/usr/bin/env python3
"""From the orangery and its garden: an orange tree, a pine bough, topiary, a fairy ring, a rose arch and a holly wreath (FigureFlora).

    python3 Tools/Build/orangery_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X, rind
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def orange_tree():
    """An orange tree as a child draws it: a straight little trunk, one round head of glossy leaves standing out from the boughs inside, and fruit set all over it like lamps."""
    f = Figure()
    c = UP * 0.0
    P, r = bent([c - UP * 150.0, c - UP * 138.0, c - UP * 90.0, c - UP * 40.0], [13.0, 9.0, 7.4, 7.0], 8.6)
    lathe(f, P, r, 8, 2.8, "trunk", root=True)
    for k in range(6):
        o = X * math.cos(k * TAU / 6 + 0.2) + FACE * math.sin(k * TAU / 6 + 0.2)
        bar(f, P[0] + o * 11.0 + UP * 3.0, P[0] + o * 21.0 - UP * 4.0, o, 5.0, 3.0, "root", fill=1.0)
        bar(f, P[0] + o * 21.0 - UP * 4.0, P[0] + o * 31.0 - UP * 7.0, o, 3.6, 2.4, "root", fill=1.0)
    big = 64.0
    tips = []
    for k in range(13):          # the boughs inside, out to the leaves
        up = -0.35 + 1.30 * (k + 0.5) / 13
        a = k * W.GOLDEN
        o = X * math.cos(a) + FACE * math.sin(a)
        d = W.unit(o * math.sqrt(max(0.02, 1.0 - min(0.98, up) ** 2)) + UP * up)
        clear = o * 26.0 - UP * 4.0 if up > 0.0 else o * 24.0 - UP * 26.0
        line, w = bent([P[-1], P[-1] * 0.45 + clear * 0.55 + UP * -8.0, clear + UP * 6.0 * (up > 0), d * big * 0.86], [4.4, 3.6, 3.0, 1.8], 8.6)
        for p, q, b in zip(line[:-1], line[1:], w):
            bar(f, p, q, W.unit(np.cross(q - p, X + UP * 0.013)), b * 1.7, b * 1.5, "bough")
        tips.append(d * big * 0.86)
    fruit = []
    for k in range(17):          # the oranges
        z = 0.93 - 1.62 * (k + 0.5) / 17
        a = k * W.GOLDEN * 1.0 + 0.8
        d = (X * math.cos(a) + FACE * math.sin(a)) * math.sqrt(1.0 - z * z) + UP * z
        m = d * (big + 6.0)
        fruit.append(m)
        rind(f, m, UP, [(-11.4, 3.0), (-8.4, 8.4), (0.0, 11.8), (8.4, 8.4), (11.4, 3.0)], 8, "orange")
    n = 330
    for k in range(n):          # the leaves, a loose shell of them, each standing a little off
        z = 1.0 - 1.80 * (k + 0.5) / n
        a = k * W.GOLDEN
        d = (X * math.cos(a) + FACE * math.sin(a)) * math.sqrt(max(0.0, 1.0 - z * z)) + UP * z
        m = d * (big * (0.955 + 0.045 * math.sin(k * 2.1)))
        if min(float(np.linalg.norm(m - q)) for q in fruit) < 13.0:
            continue
        t = W.unit(np.cross(d, UP + X * 0.01))
        g = W.unit(t * math.sin(k * 1.9) + np.cross(t, d) * math.cos(k * 1.9) + d * 0.55)
        face = W.unit(d - g * float(np.dot(d, g)))
        f.plate(m - g * 4.6, face, g, (9.4, 1.7, 9.2), "leaf")
        f.plate(m + g * 4.4, W.unit(face + g * 0.15), g, (6.0, 1.7, 8.2), "leaf")
    return f.finish(12.0, heart=ROOM)


def pine_bough():
    """A bough of pine: a rough branch that forks twice, at every end a great brush of long needles in pairs, and three open cones hanging from it, scales in spirals."""
    f = Figure()
    back = -FACE * 28.0
    knots = [back - X * 128.0 + UP * 48.0, back - X * 84.0 + UP * 40.0, back - X * 40.0 + UP * 22.0, back + X * 4.0 + UP * 22.0, back + X * 48.0 + UP * 34.0, back + X * 84.0 + UP * 26.0]
    P, r = bent(knots, [8.6, 7.4, 6.4, 5.4, 4.4, 3.4], 8.6)
    lathe(f, P, r, 8, 2.8, "branch", root=True)
    one, w = bent([knots[2], knots[2] + UP * 30.0 - X * 8.0 + FACE * 6.0, knots[2] + UP * 58.0 + X * 4.0 + FACE * 10.0], [5.0, 4.2, 3.2], 8.6)
    lathe(f, one, w, 6, 2.2, "branch")
    two, w = bent([knots[4], knots[4] + UP * 26.0 - X * 2.0 + FACE * 6.0, knots[4] + UP * 46.0 + X * 14.0 + FACE * 10.0], [4.2, 3.6, 3.0], 8.6)
    lathe(f, two, w, 6, 2.2, "branch")
    for end, way, many in ((P[-1], X + UP * 0.05, 34), (one[-1], UP + X * 0.15, 30), (two[-1], UP * 0.8 + X * 0.6, 30)):          # the brushes
        way = W.unit(way)
        u = W.unit(np.cross(way, FACE))
        v = np.cross(way, u)
        for k in range(many):
            q = (k + 0.5) / many
            a = k * W.GOLDEN
            o = u * math.cos(a) + v * math.sin(a)
            foot = end - way * (1.0 - q) * 15.0 + o * 4.6
            d = W.unit(way * (0.35 + 0.95 * q) + o * (1.25 - 0.8 * q) - UP * 0.10)
            line, _ = bent([foot, foot + d * 22.0, foot + d * 48.0 - UP * 5.0], [1.0] * 3, 9.4)
            for b, c in zip(line[:-1], line[1:]):
                bar(f, b, c, o, 1.9, 1.6, "needle", fill=0.97)
        lathe(f, [end, end + way * 7.0, end + way * 14.0], [3.4, 3.8, 1.8], 5, 2.0, "bud")
    for c, s, at in ((-UP * 0.0, 1.0, 2.9), (-X * 74.0 - UP * 16.0 - FACE * 8.0, 0.72, 1.3), (X * 66.0 - UP * 24.0 - FACE * 10.0, 0.66, 4.4)):          # the cones, the crystal in the heart of the greatest
        ax = W.unit(-UP + X * 0.10 * (1 if c[0] >= 0 else -1) + FACE * 0.05)
        u = W.unit(np.cross(ax, FACE))
        v = np.cross(ax, u)
        n = round(78 * s)
        for k in range(n):
            h = (k + 0.5) / n
            wide = 30.0 * math.sin(math.pi * (0.10 + 0.86 * h) ** 0.72) ** 0.8 * s
            a = k * W.GOLDEN
            o = u * math.cos(a) + v * math.sin(a)
            y = (-34.0 + 82.0 * h) * s
            if s == 1.0 and float(np.dot(o, -FACE)) > 0.80 and -18.0 < y < 18.0:          # the way in, at the back
                continue
            d = W.unit(o * 1.0 - ax * (0.75 - 0.35 * h))          # the scales open upward, toward the stalk
            p = c + ax * y + o * max(wide * 0.74, 3.0)
            f.plate(p, W.unit(np.cross(np.cross(d, ax), d)), d, (11.6 * s * (0.65 + 0.35 * math.sin(math.pi * h)), 2.4, 11.0 * s), "scale")
            t = p + d * 6.6 * s
            f.plate(t, d, W.unit(np.cross(d, np.cross(ax, o))), (8.2 * s * (0.65 + 0.35 * math.sin(math.pi * h)), 2.4, 5.0 * s), "tip")
        g = P[min(range(len(P)), key=lambda i: float(np.linalg.norm(P[i] - (c - ax * 40.0 * s))))]
        line, w = bent([g, (g + c - ax * 34.0 * s) / 2 - UP * 1.0, c - ax * 25.0 * s], [3.0, 3.0, 4.0], 8.0)
        lathe(f, line, w, 5, 2.0, "stalk")
    return f.finish(12.0, heart=ROOM)


def topiary():
    """A clipped spiral: a bare trunk and one unbroken bolster of close green winding up it in four turns, thick at the foot and coming to a point, with the shears' flat facets still on it."""
    f = Figure()
    foot = -UP * 122.0
    P, r = bent([foot, foot + UP * 12.0, foot + UP * 60.0, UP * 60.0, UP * 118.0], [11.0, 7.4, 6.4, 5.0, 3.0], 8.6)
    lathe(f, P, r, 7, 2.6, "trunk", root=True)
    turns, line, w = 4.2, [], []
    for k in range(round(turns * 22) + 1):
        q = k / round(turns * 22)
        a = q * turns * TAU
        lead = 47.0 * (1.0 - q) ** 0.9 + 1.5
        line.append(X * math.cos(a) * lead + FACE * math.sin(a) * lead + UP * (-78.0 + 214.0 * (1.0 - (1.0 - q) ** 1.35)))
        w.append(21.0 * (1.0 - q) ** 0.8 + 4.5)
    arc = [0.0] + list(np.cumsum([float(np.linalg.norm(b - a)) for a, b in zip(line[:-1], line[1:])]))
    Q = W.resample(np.array(line), 9.4)
    R = np.interp(np.linspace(0.0, arc[-1], len(Q)), arc, w)
    lathe(f, [Q[0] - W.unit(Q[1] - Q[0]) * h for h in (17.0, 14.0, 7.0)] + list(Q) + [Q[-1] + UP * 9.0], [3.0, 10.5, 18.0] + list(R) + [1.6], 14, 3.0, "hedge")
    for k in range(5):
        o = X * math.cos(k * TAU / 5) + FACE * math.sin(k * TAU / 5)
        bar(f, foot + o * 10.0 + UP * 2.0, foot + o * 21.0 - UP * 4.0, o, 5.0, 3.0, "root", fill=1.0)
        bar(f, foot + o * 21.0 - UP * 4.0, foot + o * 32.0 - UP * 7.0, o, 3.6, 2.4, "root", fill=1.0)
    for k in range(5):          # stays from the trunk out to the bolster
        q = (k + 0.6) / 5
        i = round(q * (len(Q) - 1))
        g = min(P, key=lambda p: float(np.linalg.norm(p - Q[i])))
        way, _ = bent([g, (g + Q[i]) / 2, Q[i]], [1.0] * 3, 8.4)
        for a, b in zip(way[:-1], way[1:]):
            bar(f, a, b, W.unit(np.cross(b - a, UP + X * 0.01)), 3.0, 2.6, "stay")
    return f.finish(12.0, heart=ROOM)


def fairy_ring():
    """A fairy ring: nine toadstools of every age standing in a circle on a hoop of turf, and beneath them the white threads of the one creature they all are, running in to its heart."""
    f = Figure()
    big, y = 92.0, -26.0
    n = 66
    hoop = [X * math.cos(TAU * k / n) * big + FACE * math.sin(TAU * k / n) * big + UP * (y + 2.0 * math.sin(5 * TAU * k / n)) for k in range(n + 1)]
    for k in range(9):          # the threads, forking as they go out
        a = TAU * (k + 0.5) / 9
        o = X * math.cos(a) + FACE * math.sin(a)
        t = np.cross(UP, o)
        line, _ = bent([o * 9.0 - UP * 5.0, o * 32.0 - UP * 20.0 + t * 4.0, o * 56.0 + UP * (y - 4.0) - t * 3.0], [1.0] * 3, 8.6)
        for p, q in zip(line[:-1], line[1:]):
            bar(f, p, q, UP, 3.0, 2.4, "thread", root=(k == 0))
        for e in (-1.0, 1.0):
            fork, _ = bent([line[-1], line[-1] + o * 16.0 + t * e * 9.0, o * (big - 4.0) + t * e * 19.0 + UP * (y - 3.0)], [1.0] * 3, 8.6)
            for p, q in zip(fork[:-1], fork[1:]):
                bar(f, p, q, UP, 2.4, 2.0, "thread")
    lathe(f, hoop, [8.0] * len(hoop), 7, 2.6, "turf")
    for k in range(96):          # the grass, darker and longer on the ring
        a = k * TAU / 96 + 0.02
        o = X * math.cos(a) + FACE * math.sin(a)
        t = np.cross(UP, o)
        j = math.sin(k * 7.3)
        b = o * (big + 5.5 * j) + UP * (y + 9.0)
        d = W.unit(UP + o * 0.35 * j + t * 0.3 * math.cos(k * 3.1))
        tall = 9.0 + 3.0 * math.sin(k * 2.7)
        f.plate(b + d * tall / 2, W.unit(np.cross(t, d)), d, (2.6, 1.4, tall), "grass")
    for k in range(9):          # the toadstools
        a = TAU * k / 9 + 0.10 * math.sin(k * 2.0)
        o = X * math.cos(a) + FACE * math.sin(a)
        s = (1.0, 0.62, 0.86, 1.08, 0.5, 0.94, 0.72, 1.12, 0.58)[k]
        b = o * (big + 3.0 * math.sin(k * 3.3)) + UP * (y + 6.0)
        up = W.unit(UP + o * 0.10)
        tall = 44.0 * s
        stem, w = bent([b, b + up * tall * 0.5, b + up * tall], [5.6 * s + 1.0, 4.4 * s + 0.6, 4.0 * s + 0.6], 8.4)
        lathe(f, stem, w, 6, 2.2, "stem")
        ajar = 0.55 if s < 0.65 else 1.0          # the young ones are still buttons
        wide = 27.0 * s * (0.75 if s < 0.65 else 1.0)
        c = b + up * tall
        shape = [(1.0, 0.0), (0.96, 0.24), (0.80, 0.50), (0.52, 0.70), (0.20, 0.80)]
        lathe(f, [c + up * (h / ajar) * wide * 0.86 for _, h in shape], [wide * g for g, _ in shape], max(8, round(TAU * wide / 10.5)), 2.4, "cap")
        m = max(8, round(TAU * wide * 0.7 / 10.0))
        u = W.unit(np.cross(up, X + UP * 0.01))
        v = np.cross(up, u)
        for i in range(m):          # the gills
            e = u * math.cos(i * TAU / m) + v * math.sin(i * TAU / m)
            r0, r1 = 5.0 * s + 1.0, wide * 0.94
            cells = max(1, round((r1 - r0) / 9.0))
            for h in range(cells):
                p, q = c + e * (r0 + (r1 - r0) * h / cells), c + e * (r0 + (r1 - r0) * (h + 1) / cells)
                bar(f, p, q, np.cross(e, up), 1.4, 5.0 * s, "gill")
    return f.finish(12.0, heart=ROOM)


def rose_arch():
    """Climbing roses on a garden arch: two thorny stems from the ground, winding up a hoop of laths and meeting over the way through, leaves all along and full round roses crowding the top."""
    f = Figure()
    wide, low, rise = 62.0, -104.0, 24.0

    def arch(z, r=wide):
        pts = [X * -r + UP * h for h in np.linspace(low, rise, 14)]
        pts += [X * -math.cos(a) * r + UP * (rise + math.sin(a) * r) for a in np.linspace(0.0, math.pi, 22)[1:-1]]
        pts += [X * r + UP * h for h in np.linspace(rise, low, 14)]
        return W.resample(np.array([q + FACE * z for q in pts]), 9.0)
    front, rear = arch(17.0), arch(-17.0)
    for line in (front, rear):          # the hoops
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, FACE, 4.2, 4.2, "hoop", root=(line is front and i == 0))
    for i in range(1, len(front) - 1, 3):          # the laths across
        n = W.unit(np.array([front[i][0], max(0.0, front[i][1] - rise), 0.0]))
        way = W.resample(np.array([front[i], (front[i] + rear[i]) / 2, rear[i]]), 9.0)
        for p, q in zip(way[:-1], way[1:]):
            bar(f, p, q, n, 3.4, 2.4, "lath")
    line = arch(0.0, wide + 5.0)
    m = len(line)
    vines = []
    for turn in (0.0, math.pi):          # the two stems, one up each side and both over the top
        v = []
        for i in range(m):
            q = i / (m - 1)
            a = turn + q * 5.0 * TAU
            n = W.unit(np.array([line[i][0], max(0.0, line[i][1] - rise), 0.0]))
            v.append(line[i] + FACE * math.cos(a) * 19.0 + n * (3.0 + 5.0 * math.sin(a)))
        v = W.resample(np.array(v), 8.6)
        vines.append(v)
        lathe(f, v, [3.6 - 1.2 * abs(1.0 - 2.0 * (1.0 - k / (len(v) - 1)) * 0.5) for k in range(len(v))], 5, 1.8, "stem")
    allv = np.vstack(vines)
    c0 = UP * rise
    blooms = []
    for k in range(17):          # the roses, crowding the top and thinning down the sides
        q = (k + 0.5) / 17
        a = math.pi * (0.5 + (q - 0.5) * 1.25 * (1.0 + 0.4 * abs(q - 0.5)))
        side = (-1.0, 1.0, 0.15)[k % 3]
        n = X * -math.cos(a) + UP * max(0.0, math.sin(a))
        n = W.unit(n)
        base = c0 + X * -math.cos(a) * wide + UP * math.sin(a) * (wide if math.sin(a) > 0 else 150.0)
        look = W.unit(n * 0.8 + FACE * side * 0.8)
        c = base + n * 13.0 + FACE * side * 20.0
        s = 1.0 + 0.18 * math.sin(k * 2.3)
        blooms.append(c)
        u = W.unit(np.cross(look, UP + X * 0.013))
        v = np.cross(look, u)
        g = min(allv, key=lambda p: float(np.linalg.norm(p - c)))
        way, _ = bent([g, (g + c) / 2, c], [1.0] * 3, 8.0)
        for p, r in zip(way[:-1], way[1:]):
            bar(f, p, r, UP, 2.6, 2.6, "stalk")
        for ring, (many, out, up, lean, size) in enumerate(((3, 3.2, 7.0, 0.15, 6.4), (5, 7.6, 5.6, 0.45, 8.0), (7, 12.4, 2.6, 0.95, 9.0))):          # petals in three turns
            for i in range(many):
                b = i * TAU / many + ring * 0.7
                o = u * math.cos(b) + v * math.sin(b)
                d = W.unit(look + o * lean)
                f.plate(c + (o * out + look * up) * s, W.unit(o - look * lean), d, (size * s, 2.0, 8.6 * s), "petal")
    for k, v in enumerate(vines):          # the leaves
        for i in range(2, len(v) - 2, 1):
            for e in range(2):
                a = (i * 2 + e) * W.GOLDEN + k
                d = W.unit(v[i + 1] - v[i - 1])
                u = W.unit(np.cross(d, FACE + UP * 0.01))
                o = u * math.cos(a) + np.cross(d, u) * math.sin(a)
                n = W.unit(np.array([v[i][0], max(0.0, v[i][1] - rise), 0.0]))
                if float(np.dot(o, n)) < -0.45:          # none hangs in the way through
                    continue
                c = v[i] + o * 9.0
                if min(float(np.linalg.norm(c - b)) for b in blooms) < 17.0:
                    continue
                f.plate(c, W.unit(d + n * 0.8), W.unit(o + d * 0.3), (7.0, 1.6, 9.6), "leaf")
    return f.finish(12.0, heart=ROOM)


def holly_wreath():
    """A holly wreath: a hoop of twisted withies thick with stiff scalloped leaves, every tooth a spine, berries in threes, and a ribbon tied at the foot with its two tails hanging."""
    f = Figure()
    big = 74.0
    n = 54
    for turn in range(3):          # the withies
        line = []
        for k in range(n + 1):
            a = TAU * k / n - math.pi / 2
            b = a * 5 + turn * TAU / 3
            o = X * math.cos(a) + UP * math.sin(a)
            line.append(o * (big + 5.0 * math.cos(b)) + FACE * 5.0 * math.sin(b))
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, FACE, 4.4, 3.6, "withy", root=(turn == 0 and i == 0))
    berries = []
    for k in range(9):          # berries in threes
        a = TAU * (k + 0.5) / 9 - math.pi / 2
        o = X * math.cos(a) + UP * math.sin(a)
        t = np.cross(FACE, o)
        for j in range(3):
            c = o * (big + 9.0 * math.cos(j * TAU / 3 + k)) + t * 9.0 * math.sin(j * TAU / 3 + k) - FACE * -17.0 * (1 if k % 1 == 0 else 1)
            berries.append(c)
            rind(f, c, FACE, [(-6.4, 2.0), (-4.2, 5.2), (0.0, 6.8), (4.2, 5.2), (6.4, 2.0)], 6, "berry")
    for k in range(66):          # the leaves, laid one way round like scales
        a = TAU * k / 66 - math.pi / 2
        o = X * math.cos(a) + UP * math.sin(a)
        t = np.cross(FACE, o) * -1.0
        t = W.unit(-X * math.sin(a) + UP * math.cos(a))
        e = (-1.0, 0.0, 1.0)[k % 3]
        d = W.unit(t * 0.75 + o * e * 0.85 + FACE * (0.35 if e == 0 else 0.12))
        nrm = W.unit(FACE - d * float(np.dot(FACE, d)) + o * e * 0.3)
        s = np.cross(nrm, d)
        root = o * (big + 6.0 * e) + FACE * (9.0 if e == 0 else 5.0)
        for i, w in enumerate((8.0, 12.0, 10.0, 5.0)):
            c = root + d * (4.0 + 8.4 * i) + nrm * 1.6 * math.sin(i * 1.4)
            f.plate(c, nrm, d, (w, 1.8, 8.0), "leaf")
            if i in (1, 2):          # the spines
                for z in (-1.0, 1.0):
                    f.plate(c + s * z * (w / 2 + 3.0) + d * 2.6 + nrm * 1.4, nrm, W.unit(s * z + d * 0.6), (2.6, 1.6, 6.4), "spine")
        f.plate(root + d * 38.0, nrm, d, (2.2, 1.6, 6.0), "spine")
    knot = -UP * big + FACE * 24.0
    for i in range(3):
        f.plate(-UP * big + FACE * (10.0 + 6.0 * i), FACE, UP, (9.0, 5.0, 9.0), "knot")
    for e in (-1.0, 1.0):          # the bow: two loops and two tails
        loop = [knot, knot + X * e * 18.0 + UP * 13.0 + FACE * 4.0, knot + X * e * 38.0 + UP * 15.0 + FACE * 3.0, knot + X * e * 43.0 + UP * 2.0, knot + X * e * 32.0 - UP * 7.0 - FACE * 2.0, knot + X * e * 10.0 - UP * 2.0]
        tail = [knot, knot + X * e * 12.0 - UP * 22.0 + FACE * 4.0, knot + X * e * 17.0 - UP * 48.0, knot + X * e * 28.0 - UP * 72.0 + FACE * 4.0]
        for pts in (loop, tail):
            line, _ = bent(pts, [1.0] * len(pts), 7.6)
            for p, q in zip(line[:-1], line[1:]):
                d = W.unit(q - p)
                f.plate((p + q) / 2, W.unit(np.cross(FACE, d)), d, (15.0, 1.8, float(np.linalg.norm(q - p)) * 0.95), "ribbon")
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "OrangeTree": (orange_tree, "a straight little trunk and one round head of glossy leaves, with fruit set all over it like lamps",
        "It flowers and fruits at the same time, because it never learned to wait. Each element is its own plant."),
    "PineBough": (pine_bough, "a rough branch that forks twice, a great brush of long needles at every end, and three open cones hanging below",
        "The cones shut when it is going to rain. Nobody has thanked them. Each element is its own plant."),
    "Topiary": (topiary, "a clipped spiral: one unbroken bolster of close green winding up a bare trunk, thick at the foot and coming to a point",
        "Somebody has been up here with shears. Nobody has ever seen who. Each element is its own plant."),
    "FairyRing": (fairy_ring, "nine toadstools of every age in a circle on a hoop of turf, with the white threads of the one creature they all are running in to its heart",
        "Nine toadstools, one creature. Do not dance in the middle. Everybody dances in the middle. Each element is its own plant."),
    "RoseArch": (rose_arch, "climbing roses on a garden arch: two stems winding up a hoop of laths, leafy all along, full round roses crowding the top",
        "Through here, please. Mind the thorns on the way out. Each element is its own plant."),
    "HollyWreath": (holly_wreath, "a hoop of twisted withies thick with stiff spined leaves, berries in threes and a ribbon tied at the foot",
        "A door with no house behind it. Fly through and be welcome. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
