#!/usr/bin/env python3
"""Plants somebody has been busy with: a carved pumpkin, a hanging basket, beans up a tepee of canes, a tied bunch of daisies, a horn of plenty, a hedge maze and a clipped hare (FigureFlora).

    python3 Tools/Build/arbor_figures.py [Species ...] [--elements]    # draw them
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


def turned(k, n=0, start=0.0):
    a = start + (k * W.GOLDEN if not n else k * TAU / n)
    return X * math.cos(a) + FACE * math.sin(a)


def jack_o_lantern():
    """A carved pumpkin: a ribbed shell with two three-cornered eyes, a nose and a grin with teeth cut right through it, a bent stalk on the lid and a candle inside, whose flame is the crystal."""
    f = Figure()
    A, B = X * 0.75 - FACE * 0.66, X * 0.66 + FACE * 0.75          # the face looks along B
    lathe(f, [UP * -66.0, UP * -54.0, UP * -42.0, UP * -30.0, UP * -19.0], [9.0, 9.0, 9.0, 9.0, 8.0], 8, 2.6, "candle", root=True)
    wide, tall = 86.0, 66.0

    def hole(x, y):
        for e in (-1.0, 1.0):          # the eyes, wide at the foot
            up = (y - 9.0) / 32.0
            if 0.0 <= up <= 1.0 and abs(x - e * 33.0) < 21.0 * (1.0 - up) + 3.0:
                return True
        up = (y + 11.0) / 15.0
        if 0.0 <= up <= 1.0 and abs(x) < 9.0 * (1.0 - up) + 1.0:
            return True
        mid = -37.0 + 0.0078 * x * x          # the grin
        if abs(x) < 52.0 and abs(y - mid) < 12.0 * (1.0 - (abs(x) / 62.0) ** 3):
            tooth = (y > mid - 1.0 and (abs(x - 17.0) < 6.0 or abs(x + 20.0) < 6.0)) or (y < mid + 1.0 and abs(x + 1.0) < 6.0)
            return not tooth
        return False
    rows = 31
    for j in range(rows):
        t0, t1 = (math.pi * (0.055 + 0.90 * (j + e) / rows) for e in (0.0, 1.0))
        t = (t0 + t1) / 2
        n = max(10, round(TAU * wide * math.sin(t) / 6.6 / 10) * 10)

        def at(t, a):
            swell = 1.0 - 0.13 * (1.0 - abs(math.sin(5.0 * a))) ** 2
            r = wide * math.sin(t) ** 0.86 * swell
            return A * math.sin(a) * r + B * math.cos(a) * r + UP * tall * (math.cos(t) - 0.16 * math.exp(-(math.sin(t) / 0.32) ** 2) * (1.0 if t < 1.5 else -1.0))
        for i in range(n):
            a = (i + 0.5) * TAU / n
            m = at(t, a)
            x, y, z = (float(np.dot(m, e)) for e in (A, UP, B))
            if hole(x, y) if z > 0 else (z < -14.0 or y > -50.0) and abs(x) < 62.0 and y < 44.0:          # open at the back, so the face shows the sky and a vessel can come in
                continue
            p, q = at(t0, a), at(t1, a)
            s = at(t, a + 0.05) - at(t, a - 0.05)
            nrm = W.unit(np.cross(s, q - p))
            if float(np.dot(nrm, m)) < 0:
                nrm = -nrm
            bar(f, p, q, nrm, float(np.linalg.norm(at(t, a + math.pi / n) - at(t, a - math.pi / n))) * 0.93, 4.2, "shell")
    P, r = bent([UP * 52.0, UP * 66.0, UP * 82.0 + A * 5.0, UP * 94.0 + A * 18.0, UP * 97.0 + A * 32.0], [15.0, 9.0, 7.6, 7.4, 8.6], 8.0)
    lathe(f, P, r, 6, 3.0, "stalk")
    return f.finish(13.0, heart=ROOM)


def flower(f, c, look, size, petals, part="petal", turn=0.0, cup=0.35):
    u = W.unit(np.cross(look, UP + X * 0.013))
    v = np.cross(look, u)
    f.plate(c + look * 1.5, look, u, (size * 0.62, 3.4, size * 0.62), "eye")
    for i in range(petals):
        b = turn + i * TAU / petals
        o = u * math.cos(b) + v * math.sin(b)
        d = W.unit(o + look * cup)
        w = min(size * 0.62, TAU * size * 0.62 / petals)
        f.plate(c + d * size * 0.78, W.unit(look - o * cup), d, (w, 1.8, size * 0.80), part)


def hanging_basket():
    """A hanging basket: a round wire bowl packed with moss on three chains from one hook, flowers crowding over the rim and long leafy trails falling out all the way round."""
    f = Figure()
    big, rim = 56.0, -30.0
    hook = UP * 104.0
    for k in range(3):          # the chains, link by link, every other one turned
        o = turned(k, 3, math.pi / 2)
        line = W.resample(np.array([o * big + UP * rim, hook]), 8.4)
        d = W.unit(line[1] - line[0])
        s = np.cross(d, o)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, s if i % 2 else np.cross(d, s), 5.4, 2.0, "chain", root=(k == 0 and i == 0))
    a = np.linspace(-0.2, 1.25 * math.pi, 9)
    top = [hook, hook + UP * 9.0] + [hook + UP * (20.0 - 11.0 * math.cos(x)) + X * 11.0 * math.sin(x) for x in a]
    for p, q in zip(top[:-1], top[1:]):
        bar(f, p, q, FACE, 4.6, 4.6, "hook")
    n = 36
    for k in range(n):          # the rim
        a0, a1 = k * TAU / n, (k + 1) * TAU / n
        p, q = ((X * math.cos(b) + FACE * math.sin(b)) * big + UP * rim for b in (a0, a1))
        bar(f, p, q, UP, 5.0, 5.0, "rim")
    rind(f, UP * rim, UP, [(-55.0, 3.0), (-52.0, 18.0), (-42.0, 34.0), (-26.0, 47.0), (-5.0, 53.0)], 26, "moss")
    crowd = []
    for k in range(24):          # the flowers over the rim and on the mound
        out = 0.36 + 0.72 * math.sqrt((k + 0.5) / 24)
        o = turned(k)
        c = o * big * out + UP * (rim + 27.0 - 24.0 * out ** 3)
        if out * big < 24.0:
            continue
        look = W.unit(o * out + UP * 0.75)
        root = o * big * out * 0.75 + UP * (rim + 1.0)
        for p, q in zip(*(lambda w: (w[:-1], w[1:]))(W.resample(np.array([root, c]), 9.0))):
            bar(f, p, q, o, 2.6, 2.6, "stalk")
        flower(f, c, look, 14.0 + 1.6 * math.sin(k * 1.7), 5, turn=k * 0.9)
        crowd.append(c)
    for k in range(13):          # the trails
        o = turned(k, 13, 0.21)
        s = np.cross(UP, o)
        drop = 92.0 + 34.0 * math.sin(k * 2.4)
        pts = [o * (big - 6.0) + UP * (rim + 4.0), o * (big + 12.0) + UP * (rim + 5.0), o * (big + 20.0) + UP * (rim - 16.0)]
        pts += [o * (big + 17.0 + 4.0 * math.sin(j * 1.6 + k)) + s * 6.0 * math.sin(j * 1.1 + k) + UP * (rim - 16.0 - drop * j / 4.0) for j in range(1, 5)]
        line, _ = bent(pts, [1.0] * len(pts), 9.4)
        m = len(line)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            bar(f, p, q, o, 2.8, 2.8, "trail")
            if i < 1:
                continue
            w = 1.0 - 0.45 * i / m
            for e in (-1.0, 1.0):
                d = W.unit(s * e + o * 0.45 - UP * 0.35)
                f.plate((p + q) / 2 + d * 8.0 * w, W.unit(o + UP * 0.5), d, (8.6 * w, 1.6, 11.0 * w), "leaf")
        if k % 2 == 0:
            i = m // 2 + k % 3
            flower(f, line[i] + o * 9.0, W.unit(o + UP * 0.2), 9.6, 5, turn=k)
    return f.finish(12.0, heart=ROOM)


def bean_tepee():
    """Runner beans up a tepee: seven tall canes set in a ring and tied near their tops, a bean winding up each one the same way round, leaves in threes and long pods hanging, and a way in at the front."""
    f = Figure()
    foot, tie = -104.0, 74.0
    lash = UP * tie
    n = 7
    for k in range(n):
        o = turned(k, n, math.pi / n + math.pi / 2)          # the front lies between two canes
        p0 = o * 100.0 + UP * foot
        d = W.unit(lash + np.cross(UP, o) * 7.5 - p0)
        end = p0 + d * (np.linalg.norm(lash - p0) + 48.0)
        cane = W.resample(np.array([p0, end]), 9.2)
        for i, (p, q) in enumerate(zip(cane[:-1], cane[1:])):
            bar(f, p, q, o, 5.6, 5.6, "cane", root=(k == 0 and i == 0))
        u = W.unit(np.cross(d, UP + X * 0.01))
        v = np.cross(d, u)
        long = float(np.linalg.norm(lash - p0)) * (0.80 + 0.12 * math.sin(k * 2.1))
        steps = int(long / 5.0)
        vine = []
        for i in range(steps + 1):
            a = i * 0.46 + k
            vine.append(p0 + d * (3.0 + (long - 3.0) * i / steps) + (u * math.cos(a) + v * math.sin(a)) * 7.4)
        vine = W.resample(np.array(vine), 7.6)
        for p, q in zip(vine[:-1], vine[1:]):
            bar(f, p, q, W.unit((p + q) / 2 - p0 - d * float(np.dot((p + q) / 2 - p0, d))), 2.4, 2.4, "vine")
        m = len(vine)
        for i in range(3, m - 1, 3):          # the leaves in threes, facing out
            c = vine[i]
            side = np.cross(UP, o) * (1.0 if (i // 5 + k) % 2 else -1.0)
            w = 1.05 - 0.30 * i / m
            stem = W.unit(o * 0.7 + side * 0.7 + UP * 0.25)
            j = c + stem * 9.0 * w
            bar(f, c, j, UP, 2.2, 2.2, "stalk")
            for e in (-1.0, 0.0, 1.0):
                g = W.unit(side * 0.55 + np.cross(UP, o) * e * 0.9 - UP * (0.55 - 0.45 * abs(e)) + o * 0.25)
                for z, ww in ((8.4, 18.0), (18.8, 12.0)):
                    f.plate(j + g * z * w + o * 1.5 * (1 - abs(e)), W.unit(o + UP * 0.3), g, (ww * w, 1.8, 10.4 * w), "leaf")
        for i in range(11, m - 8, 17):          # the pods
            c = vine[i]
            side = np.cross(UP, o) * (-1.0 if (i // 9 + k) % 2 else 1.0)
            for e in range(1):
                a0 = c + o * (9.0 + 5.0 * e) + side * (5.0 + 5.0 * e)
                pts = [c, a0, a0 - UP * 15.0 + side * 2.0, a0 - UP * 32.0 + side * 0.5, a0 - UP * 46.0 - side * 4.0]
                line, _ = bent(pts, [1.0] * 5, 7.6)
                for z, (p, q) in enumerate(zip(line[:-1], line[1:])):
                    w = 2.0 if z < 2 else 6.4 if z < len(line) - 2 else 3.4
                    bar(f, p, q, o, w, 3.0 if z > 1 else 2.0, "pod")
    ring = 62
    for i in range(ring):          # the bed they are sown in, a ring of raked earth
        b0, b1 = i * TAU / ring, (i + 1) * TAU / ring
        for r, h in ((92.0, -3.0 + 2.0 * math.sin(i * 1.3)), (103.0, -4.0 + 2.0 * math.sin(i * 1.9 + 1.0))):
            p, q = ((X * math.cos(b) + FACE * math.sin(b)) * r + UP * (foot + h) for b in (b0, b1))
            bar(f, p, q, UP, 11.0, 5.0, "earth")
    for j in range(2):          # the lashing
        for i in range(10):
            a0, a1 = i * TAU / 10, (i + 1) * TAU / 10
            p, q = ((X * math.cos(b) + FACE * math.sin(b)) * 12.5 + UP * (tie - 2.5 + 5.0 * j) for b in (a0, a1))
            bar(f, p, q, UP, 4.2, 3.0, "twine")
    return f.finish(13.5, heart=ROOM)


def posy():
    """A tied bunch of daisies: a sheaf of stalks crossing at a band of ribbon and spreading below it, a dome of open daisies above, every one facing outward, with a frill of leaves under them."""
    f = Figure()
    tie = -UP * 58.0
    heads = 19
    for k in range(heads):
        z = 1.0 - 0.86 * (k + 0.5) / heads
        o = turned(k)
        s = math.sqrt(1.0 - z * z)
        look = W.unit(o * s + UP * z)
        c = UP * 14.0 + (o * s * 1.12 + UP * z * 0.82) * 78.0
        low = tie - UP * (50.0 + 7.0 * math.sin(k * 2.7)) - turned(k, 0, 2.4) * (9.0 + 20.0 * s)
        near = o * (4.0 + 5.0 * s)
        out = o * max(30.0, 58.0 * s)
        way, _ = bent([c - look * 2.0, out + UP * (c[1] * 0.45 - 4.0), tie + near, low], [1.0] * 4, 9.0)
        for i, (p, q) in enumerate(zip(way[:-1], way[1:])):
            bar(f, p, q, o, 3.4, 3.4, "stalk", root=(k == heads - 1 and i == len(way) // 3))
        u = W.unit(np.cross(look, UP + X * 0.013))
        v = np.cross(look, u)
        rind(f, c + look * 1.0, look, [(-2.0, 7.4), (2.0, 7.0), (6.0, 2.4)], 8, "eye", row=4.6)
        for i in range(13):
            b = i * TAU / 13 + k
            g = u * math.cos(b) + v * math.sin(b)
            d = W.unit(g + look * (0.05 + 0.10 * math.sin(i * 2.0 + k)))
            for a, w in ((12.4, 5.2), (20.4, 6.6)):
                f.plate(c + d * a, W.unit(look - g * 0.08), d, (w, 1.7, 7.6), "petal")
    for k in range(11):          # the frill
        o = turned(k, 11, 0.3)
        s = np.cross(UP, o)
        pts = [tie + o * 9.0, tie + o * 34.0 + UP * 24.0, tie + o * 66.0 + UP * 38.0, tie + o * 92.0 + UP * 36.0]
        line, _ = bent(pts, [1.0] * 4, 9.6)
        for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
            w = 4.0 + 15.0 * math.sin(math.pi * min(1.0, (i + 0.4) / (len(line) - 1)) ** 1.3)
            bar(f, p, q, UP, w, 1.8, "leaf")
    for j in range(3):          # the ribbon and its bow
        for i in range(12):
            a0, a1 = i * TAU / 12, (i + 1) * TAU / 12
            p, q = ((X * math.cos(b) + FACE * math.sin(b)) * 15.0 + tie + UP * (6.4 * j - 6.4) for b in (a0, a1))
            bar(f, p, q, W.unit((p + q) / 2 - tie - UP * (6.4 * j - 6.4)), 5.8, 2.2, "ribbon")
    knot = tie + FACE * 21.0
    f.plate(knot - FACE * 1.0, FACE, UP, (8.0, 5.0, 8.0), "ribbon")
    for e in (-1.0, 1.0):
        loop = [knot + X * e * 4.0, knot + X * e * 20.0 + UP * 13.0 + FACE * 4.0, knot + X * e * 36.0 + UP * 8.0, knot + X * e * 34.0 - UP * 7.0 - FACE * 2.0, knot + X * e * 16.0 - UP * 7.0 + FACE * 3.0, knot + X * e * 5.0 - UP * 3.0]
        tail = [knot - UP * 4.0 + X * e * 3.0, knot + X * e * 11.0 - UP * 22.0 + FACE * 4.0, knot + X * e * 24.0 - UP * 50.0 + FACE * 2.0]
        for pts in (loop, tail):
            line, _ = bent(pts, [1.0] * len(pts), 7.4)
            for p, q in zip(line[:-1], line[1:]):
                d = W.unit(q - p)
                f.plate((p + q) / 2, W.unit(np.cross(X * e if pts is loop and False else FACE, d) if pts is loop else FACE - d * float(np.dot(FACE, d))), d, (11.0, 1.8, float(np.linalg.norm(q - p)) * 0.94), "ribbon")
    return f.finish(12.0, heart=ROOM)


def cornucopia():
    """A horn of plenty: a coiled basket horn, wide at the mouth and curling up to a point, with apples, a pear, grapes and an ear of corn tumbling out."""
    f = Figure()
    A = X
    line = [A * 6.0 - UP * 4.0, A * -26.0 - UP * 2.0, A * -58.0 + UP * 6.0, A * -86.0 + UP * 26.0, A * -98.0 + UP * 54.0, A * -88.0 + UP * 76.0, A * -70.0 + UP * 80.0]
    P, r = bent(line, [58.0, 50.0, 38.0, 26.0, 16.0, 9.0, 4.0], 6.8)
    lathe(f, P[1:], r[1:], 28, 3.6, "horn", skip=None)
    n = 38
    for turn, (rr, at) in enumerate(((60.0, 10.0), (62.0, 3.0))):          # the rolled rim
        for i in range(n):
            q = [A * at - UP * 4.0 + (UP * math.cos(b) + FACE * math.sin(b)) * rr for b in (i * TAU / n, (i + 1) * TAU / n)]
            bar(f, q[0], q[1], A, 7.0, 7.0, "rim", root=(turn == 0 and i == 0))
    low = -62.0

    def globe(x, y, z, s, part, stalk=True):
        c = X * x + UP * y + FACE * z
        rind(f, c, UP, [(-0.80 * s, 0.16 * s), (-0.92 * s, 0.42 * s), (-0.55 * s, 0.86 * s), (0.05 * s, 1.02 * s), (0.60 * s, 0.86 * s), (0.86 * s, 0.46 * s), (0.70 * s, 0.14 * s)], max(10, round(TAU * s / 8.4)), part)
        if stalk:
            bar(f, c + UP * s * 0.72, c + UP * s * 1.3 + X * s * 0.12, FACE, 2.8, 2.8, "stalk")
    globe(48.0, low + 24.0, 18.0, 24.0, "apple")
    globe(40.0, low + 22.0, -34.0, 22.0, "apple")
    globe(96.0, low + 20.0, -14.0, 21.0, "apple")
    pear = X * 82.0 + UP * (low + 26.0) + FACE * 38.0          # the pear
    rind(f, pear, W.unit(UP + X * 0.25), [(-25.0, 4.0), (-23.0, 13.0), (-10.0, 22.0), (4.0, 19.0), (18.0, 11.0), (32.0, 8.0), (38.0, 3.0)], 14, "pear")
    for k in range(30):          # the grapes, a bunch spilling over the lip
        q = (k + 0.5) / 30
        o = turned(k)
        c = X * (34.0 + 44.0 * q) + UP * (18.0 - 40.0 * q * q) + (o * 1.0) * (15.0 * (1.0 - q) + 3.0) * 1.3 + UP * 7.0 * math.sin(k * 2.1)
        rind(f, c, UP, [(-6.4, 2.2), (-3.6, 5.6), (0.0, 6.8), (3.6, 5.6), (6.4, 2.2)], 6, "grape")
    ear = [X * 18.0 - UP * 36.0 + FACE * 44.0, X * 52.0 - UP * 46.0 + FACE * 62.0, X * 88.0 - UP * 52.0 + FACE * 74.0]          # the corn
    P, r = bent(ear, [9.0, 12.0, 4.0], 6.4)
    lathe(f, P, r, 9, 4.4, "corn")
    return f.finish(13.0, heart=ROOM)


def hedge_maze():
    """A round hedge maze: four rings of clipped hedge with gaps that never line up, stopping walls between them, and a clear green in the middle where the crystal is."""
    f = Figure()
    rings = (36.0, 58.0, 80.0, 102.0)
    gaps = ((0.6,), (3.9, 1.9), (2.8, 5.6), (0.25,))
    walls = ((2.2, 5.0), (0.9, 3.1, 4.7), (0.9, 2.0, 3.9, 5.1))
    low, rows, step = -24.0, 3, 8.4

    def away(a, b):
        return abs((a - b + math.pi) % TAU - math.pi)
    for j in range(rows):
        y = low + step * j
        for k, r in enumerate(rings):
            n = round(TAU * r / 9.0)
            for i in range(n):
                a = (i + 0.5 * (j % 2)) * TAU / n
                if min(away(a, g) for g in gaps[k]) * r < 11.0:
                    continue
                o = X * math.cos(a) + FACE * math.sin(a)
                puff = 0.4 * math.sin(i * 2.3 + j * 1.7 + k)
                f.plate(o * (r + puff) + UP * (y + puff), UP, np.cross(UP, o), (9.0, 7.6, 8.2), "hedge", root=(k == 0 and i == 0 and j == 2))
        for k, spots in enumerate(walls):          # the walls that stop you
            for a in spots:
                o = X * math.cos(a) + FACE * math.sin(a)
                for r in (rings[k] + 11.0,):
                    f.plate(o * r + UP * y, UP, o, (8.0, 7.6, 11.6), "hedge")
    for e in (-1.0, 1.0):          # two clipped balls at the way in
        a = gaps[3][0] + e * 16.0 / rings[3]
        o = X * math.cos(a) + FACE * math.sin(a)
        c = o * (rings[3] + 1.0) + UP * (low + step * rows + 6.0)
        rind(f, c, UP, [(-9.0, 4.0), (-5.0, 8.6), (1.0, 10.0), (6.0, 8.0), (10.0, 3.0)], 8, "ball")
    return f.finish(13.0, heart=ROOM)


def hedge_hare():
    """A hare clipped out of box in a square wooden tub: round haunches, chest up, long ears laid a little back and a tail like a full stop."""
    f = Figure()
    A, B = X * 0.75 - FACE * 0.66, X * 0.66 + FACE * 0.75          # A is the way it looks, B faces the picture
    low = -66.0
    for j in range(3):          # the tub
        for e in range(4):
            o, s = ((A, B), (B, A), (-A, B), (-B, A))[e]
            for i in range(9):
                f.plate(o * 39.0 + s * (i - 4.0) * 8.6 + UP * (low - 9.0 - 11.0 * j), o, UP, (7.8, 4.4, 10.2), "tub", root=False)
    for i in range(9):          # the earth in it
        for k in range(9):
            f.plate(A * (i - 4.0) * 8.4 + B * (k - 4.0) * 8.4 + UP * (low - 2.0), UP, A, (7.8, 3.6, 7.8), "earth")

    def egg(c, ax, long, wide, part, door=None):
        ts = np.linspace(0.12, math.pi - 0.12, 11)
        shape = [(-long * math.cos(x), wide * math.sin(x)) for x in ts]
        rind(f, c, ax, shape, max(8, round(TAU * wide / 7.8)), part, door=door, row=7.8)
    egg(-A * 6.0 - UP * 14.0, W.unit(UP * 0.80 + A * 0.60), 52.0, 40.0, "body", door=-B)
    head = A * 38.0 + UP * 48.0
    egg(head, W.unit(A - UP * 0.30), 29.0, 20.0, "head")
    lathe(f, *bent([A * 20.0 + UP * 14.0, A * 28.0 + UP * 30.0, head - UP * 8.0], [22.0, 17.0, 14.0], 7.8), 14, 3.0, "neck", root=True)
    for e in (-1.0, 1.0):
        egg(-A * 20.0 - UP * 34.0 + B * e * 28.0, A, 32.0, 23.0, "haunch")
        P, r = bent([-A * 6.0 - UP * 58.0 + B * e * 30.0, A * 22.0 - UP * 60.0 + B * e * 29.0], [7.0, 6.0], 7.8)
        lathe(f, P, r, 6, 3.0, "foot")
        P, r = bent([A * 24.0 - UP * 8.0 + B * e * 13.0, A * 32.0 - UP * 34.0 + B * e * 13.0, A * 35.0 - UP * 60.0 + B * e * 13.0], [10.0, 7.6, 6.6], 7.8)
        lathe(f, P, r, 7, 3.0, "leg")
        P, r = bent([head - A * 10.0 + UP * 14.0 + B * e * 8.0, head - A * 22.0 + UP * 42.0 + B * e * 13.0, head - A * 40.0 + UP * 68.0 + B * e * 17.0, head - A * 50.0 + UP * 80.0 + B * e * 18.0], [5.0, 9.0, 8.0, 3.0], 7.8)
        lathe(f, P, r, 8, 3.0, "ear")
    egg(-A * 58.0 - UP * 34.0, A, 12.0, 11.5, "tail")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "JackOLantern": (jack_o_lantern, "a ribbed pumpkin shell with eyes, nose and a toothy grin cut right through it, a bent stalk on top and a candle inside",
        "Somebody has given it a face, and it seems pleased. Mind the teeth. Each element is its own plant."),
    "HangingBasket": (hanging_basket, "a round wire bowl of moss on three chains, flowers crowding over the rim and leafy trails falling all the way round",
        "It has never touched the ground and does not see the point. Each element is its own plant."),
    "BeanTepee": (bean_tepee, "seven tall canes tied near their tops, a bean winding up each the same way round, leaves in threes and long pods hanging",
        "Give it a pole and it will find the top. There is room inside for one. Each element is its own plant."),
    "Posy": (posy, "a tied bunch of daisies: a dome of open flowers all facing out, a frill of leaves under them and their stalks spreading below a ribbon",
        "Somebody meant to give these to somebody. Each element is its own plant."),
    "Cornucopia": (cornucopia, "a coiled basket horn curling up to a point, with apples, a pear, grapes and an ear of corn tumbling from its mouth",
        "It has never once been empty. Nobody has asked it how. Each element is its own plant."),
    "HedgeMaze": (hedge_maze, "a round maze of clipped hedge, four rings whose gaps never line up, with a clear green in the middle",
        "You could fly over the top. It would rather you did not. Each element is its own plant."),
    "HedgeHare": (hedge_hare, "a hare clipped out of box in a square wooden tub, chest up, long ears laid back and a round tail",
        "It has not moved all year. Look away and back again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
