#!/usr/bin/env python3
"""Plants that hold things together: a tree on its own scrap of land, a bridge of living roots, an oak split by lightning, a tree blown over and a tree with a ring in its trunk (FigureFlora).

    python3 Tools/Build/holdfast_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from bowl_figures import FACE, X
from flora_figure import TAU, Figure
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
RIGHT, NEAR = X * 0.75 - FACE * 0.66, X * 0.66 + FACE * 0.75          # across the picture and toward it


def turned(k, n=0, start=0.0):
    a = start + (k * W.GOLDEN if not n else k * TAU / n)
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def lathe(f, pts, radii, n, thick, part, root=False):
    """root_figures.lathe with its frame carried along the axis: that one picks a fresh frame at each step, and turns over
    where the axis passes about 60 degrees from upright, which tears a trunk that lies down or goes round."""
    m = len(pts) - 1
    way = [W.unit(pts[min(k + 1, m)] - pts[max(k - 1, 0)]) for k in range(m + 1)]
    x = W.unit(np.cross(way[0], NEAR if abs(float(np.dot(way[0], NEAR))) < 0.8 else UP))
    frames = []
    for d in way:
        x = W.unit(x - d * float(np.dot(x, d)))
        frames.append((x, np.cross(d, x)))
    for k in range(m):
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * TAU / n
            o0, o1 = (u * math.cos(a) + v * math.sin(a) for u, v in (frames[k], frames[k + 1]))
            wide = max(1.4, TAU * (radii[k] + radii[k + 1]) / 2 / n * 0.92)
            bar(f, pts[k] + o0 * radii[k], pts[k + 1] + o1 * radii[k + 1], W.unit(o0 + o1), wide, thick, part, root and k == 0 and i == 0)


def string(f, pts, wide, thick, part, step=8.6, root=False):
    line, w = bent(pts, wide, step)
    for i, (p, q, b) in enumerate(zip(line[:-1], line[1:], w)):
        bar(f, p, q, W.unit(np.cross(q - p, RIGHT + UP * 0.013)), b, b * thick, part, root=(root and i == 0))
    return line


def cloud(f, c, r, flat, n, part="leaf", size=8.6):
    """A pad of foliage: leaves standing out of a flattened ball, the underside left open."""
    for k in range(n):
        z = 1.0 - 1.35 * (k + 0.5) / n
        a = k * W.GOLDEN
        d = turned(0, 1, a) * math.sqrt(max(0.0, 1.0 - z * z)) + UP * z
        m = c + (d - UP * d[1] * (1.0 - flat)) * r * (0.94 + 0.06 * math.sin(k * 2.1))
        t = W.unit(np.cross(d, UP + RIGHT * 0.1))
        f.plate(m, W.unit(d + t * 0.45), W.unit(np.cross(d, t) + d * 0.35), (size, 1.8, size * 1.15), part)


def sky_isle():
    """A tree on its own scrap of land: a round of turf with nothing under it but the earth its roots hold on to, tapering to a point, root ends hanging out, and one leaning tree on top."""
    f = Figure()
    lawn = -34.0
    big = 82.0

    def edge(a, r):
        return r * (1.0 + 0.07 * math.sin(3.0 * a + 0.6) + 0.05 * math.sin(5.0 * a + 2.0))
    trunk = [RIGHT * -30.0 + UP * (lawn - 4.0), RIGHT * -33.0 + UP * (lawn + 24.0), RIGHT * -20.0 + UP * (lawn + 54.0), RIGHT * 6.0 + UP * (lawn + 78.0), RIGHT * 16.0 + UP * (lawn + 104.0)]
    P, r = bent(trunk, [14.0, 9.0, 7.4, 6.4, 5.0], 8.6)
    lathe(f, P, r, 8, 2.8, "trunk", root=True)
    for j in range(9):          # the turf, in rings
        rr = 6.0 + 9.4 * j
        n = max(5, round(TAU * rr / 9.4))
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * TAU / n
            o = turned(0, 1, a)
            f.plate(o * edge(a, rr) * (big / 82.0) + UP * (lawn - 4.0 + 3.0 * math.sin(a * 2.0 + j * 0.7) - 0.0009 * rr * rr), UP, np.cross(UP, o), (TAU * rr / n * 0.93, 4.6, 8.6), "turf")
    for j in range(11):          # the earth under it
        q0, q1 = j / 11, (j + 1) / 11
        r0, r1 = (big * (1.0 - q) ** 0.72 * (1.0 - 0.10 * math.sin(q * 9.0)) for q in (q0, q1))
        rr = (r0 + r1) / 2
        n = max(5, round(TAU * rr / 10.4))
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * TAU / n
            o = turned(0, 1, a)
            jut = 1.0 + 0.09 * math.sin(i * 2.7 + j * 1.9)
            p = o * edge(a, r0) * jut + UP * (lawn - 12.0 - 88.0 * q0)
            q = o * edge(a, max(3.0, r1)) * jut + UP * (lawn - 12.0 - 88.0 * q1)
            bar(f, p, q, W.unit(o - UP * 0.5), TAU * rr / n * 0.94, 5.0, "earth")
    for k in range(11):          # root ends hanging out
        a = k * W.GOLDEN + 0.4
        q = 0.10 + 0.72 * (k + 0.5) / 11
        o = turned(0, 1, a)
        s = np.cross(UP, o)
        p = o * edge(a, big * (1.0 - q) ** 0.72) + UP * (lawn - 12.0 - 88.0 * q)
        long = 34.0 + 16.0 * math.sin(k * 2.2)
        string(f, [p - o * 4.0, p + o * 9.0 - UP * 5.0, p + o * 10.0 + s * 5.0 - UP * long * 0.55, p + o * 5.0 - s * 4.0 - UP * long], [4.4, 3.8, 2.8, 1.6], 0.9, "root")
    for k, (x, z, y, r) in enumerate(((22.0, 0.0, 116.0, 37.0), (-24.0, 16.0, 100.0, 27.0), (58.0, -10.0, 92.0, 29.0), (18.0, 38.0, 92.0, 26.0), (6.0, -38.0, 96.0, 27.0))):          # the crown
        c = RIGHT * x + NEAR * z + UP * (lawn + y)
        b = P[int(len(P) * (0.86, 0.62, 0.80, 0.74, 0.70)[k])]
        string(f, [b, (b + c) / 2 - UP * 5.0, c + UP * r * 0.30], [5.6, 4.6, 3.0], 0.9, "bough")
        for e in range(5):
            o = turned(e, 5, k)
            string(f, [c + UP * r * 0.05, c + o * r * 0.5 + UP * r * 0.22, c + o * r * 0.88 + UP * r * 0.24], [3.0, 2.6, 1.8], 0.9, "twig")
        cloud(f, c, r, 0.62, round(0.066 * r * r) + 10)
    for k in range(34):          # grass at the lip
        a = k * TAU / 34 + 0.05 * math.sin(k * 3.0)
        o = turned(0, 1, a)
        p = o * edge(a, big - 3.0) + UP * (lawn - 8.0)
        f.plate(p + o * 5.0 + UP * 7.0, o, W.unit(o * 0.55 + UP), (3.0, 1.6, 12.0), "grass")
    return f.finish(13.0, heart=ROOM)


def root_bridge():
    """A bridge of living roots: a fig on each bank, their roots drawn out over the drop, plaited into a sagging deck with a rail each side, and still growing."""
    f = Figure()
    bank = 92.0
    foot = -78.0

    def deck(q, z):
        return RIGHT * (-bank + 2.0 * bank * q) + NEAR * z + UP * (-20.0 - 20.0 * math.sin(math.pi * q))

    def rail(q, z):
        return RIGHT * (-bank + 2.0 * bank * q) + NEAR * z * 1.25 + UP * (24.0 - 32.0 * math.sin(math.pi * q))
    for k, z in enumerate((-17.0, -6.0, 6.0, 17.0)):          # the deck, four roots crossing over and under one another
        pts = [deck(q, z * math.cos(q * TAU * 1.5 + k) + 3.0 * math.sin(q * 7.0 + k)) + UP * 3.4 * math.sin(q * TAU * 3.0 + k * 1.6) for q in np.linspace(0.0, 1.0, 19)]
        string(f, pts, [7.6] * len(pts), 0.8, "deck", root=(k == 0))
    n = 21
    for i in range(1, n):          # the cross roots
        q = i / n
        string(f, [deck(q, -23.0) + UP * 2.0, deck(q, 0.0) - UP * 5.0, deck(q, 23.0) + UP * 2.0], [4.6, 5.0, 4.6], 0.7, "deck")
    for e in (-1.0, 1.0):          # the rails and what holds them
        for m in range(2):
            pts = [rail(q, e * 23.0) + UP * 3.6 * math.sin(q * 11.0 + m * math.pi) + NEAR * 2.6 * math.cos(q * 11.0 + m * math.pi) for q in np.linspace(0.0, 1.0, 21)]
            string(f, pts, [5.6] * len(pts), 0.9, "rail")
        for i in range(1, 11):
            q = i / 11
            string(f, [deck(q, e * 23.0), (deck(q, e * 23.0) + rail(q + 0.018 * (-1) ** i, e * 23.0)) / 2 + NEAR * e * 2.0, rail(q + 0.03 * (-1) ** i, e * 23.0)], [3.6, 3.0, 3.6], 0.9, "stay")
    for e in (-1.0, 1.0):          # the two figs
        c = RIGHT * e * (bank + 12.0)
        P, r = bent([c + UP * foot, c + UP * (foot + 40.0) + RIGHT * e * 2.0, c + UP * 20.0, c + UP * 62.0 + RIGHT * e * 5.0], [23.0, 17.0, 15.0, 12.0], 9.0)
        lathe(f, P, r, 12, 3.4, "trunk")
        for k in range(7):          # buttresses and roots into the bank
            o = turned(k, 7, 0.3 + e)
            string(f, [c + o * 14.0 + UP * (foot + 38.0), c + o * 24.0 + UP * (foot + 14.0), c + o * 40.0 + UP * (foot - 4.0), c + o * 54.0 + UP * (foot - 12.0)], [7.6, 7.6, 5.6, 3.0], 0.9, "root")
        for k in range(6):          # the crown
            o = turned(k, 6, 0.6 * e)
            b = c + RIGHT * e * 5.0 + UP * 58.0
            g = b + o * (30.0 if k % 2 else 38.0) + UP * (20.0 + 9.0 * (k % 3))
            string(f, [b, (b + g) / 2 + UP * 6.0, g], [6.6, 5.0, 3.0], 0.9, "bough")
            cloud(f, g + UP * 3.0, 22.0, 0.62, 42)
        cloud(f, c + RIGHT * e * 5.0 + UP * 98.0, 25.0, 0.62, 50)
        string(f, [c + RIGHT * e * 5.0 + UP * 58.0, c + RIGHT * e * 4.0 + UP * 78.0, c + RIGHT * e * 5.0 + UP * 100.0], [6.6, 5.0, 3.0], 0.9, "bough")
    return f.finish(13.0, heart=ROOM)


def split_oak():
    """An oak split by lightning: one trunk riven from the crown nearly to the ground, the two halves leaning apart, one bare and splintered, the other still in leaf."""
    f = Figure()
    low = -104.0
    fork = UP * -58.0
    P, r = bent([UP * low, UP * (low + 20.0), fork], [36.0, 31.0, 33.0], 8.6)
    lathe(f, P, r, 23, 4.0, "trunk")
    for k in range(8):
        o = turned(k, 8, 0.2)
        string(f, [o * 34.0 + UP * (low + 20.0), o * 42.0 + UP * (low + 6.0), o * 53.0 - UP * (4.0 - low), o * 68.0 + UP * (low - 9.0)], [11.0, 10.0, 7.6, 4.0], 0.9, "root")
    halves = []
    for e in (-1.0, 1.0):          # each half is a long stave, round outside and raw inside
        axis = [fork + RIGHT * e * 10.0 - UP * 4.0, RIGHT * e * 23.0 - UP * 30.0, RIGHT * e * 37.0 + UP * 4.0, RIGHT * e * 50.0 + UP * (38.0 if e < 0 else 30.0)]
        line, w = bent(axis, [26.0, 24.0, 20.0, 15.0], 8.6)
        halves.append(line)
        m = len(line) - 1
        for i in range(m):
            p, q = line[i], line[i + 1]
            d = W.unit(q - p)
            out = W.unit(RIGHT * e - d * float(np.dot(RIGHT * e, d)))
            for j in range(9):          # the bark half round
                a = math.pi * (j + 0.5) / 9 - math.pi / 2
                o = out * math.cos(a) + NEAR * math.sin(a)
                bar(f, p + o * w[i], q + o * w[i + 1], o, math.pi * w[i] / 9 * 0.95, 3.8, "bark", root=(e > 0 and i == 3 and j == 4))
            for j in range(4):          # the raw wood
                x = (j - 1.5) / 2.0
                jag = 2.6 * math.sin(i * 1.9 + j * 2.4)
                bar(f, p + NEAR * x * w[i] - out * jag * 0.5, q + NEAR * x * w[i + 1] - out * jag * 0.5, -out, w[i] * 0.46, 3.0, "raw")
        if e < 0:          # the dead half ends in splinters and two broken limbs
            t, d = line[-1], W.unit(line[-1] - line[-2])
            for j in range(9):
                a = j * TAU / 9
                o = RIGHT * math.cos(a) * 0.6 + NEAR * math.sin(a)
                long = 14.0 + 11.0 * math.sin(j * 2.6 + 1.0)
                string(f, [t + o * 9.0 - d * 3.0, t + o * 8.6 + d * long * 0.6, t + o * 7.6 + d * (long + 9.0)], [4.6, 3.6, 1.8], 0.8, "splinter")
            for (at, x, y, z) in ((0.50, -62.0, 40.0, 20.0), (0.72, -44.0, 66.0, -34.0), (0.86, -30.0, 74.0, 26.0), (0.34, -52.0, 14.0, -30.0)):
                b = line[int(len(line) * at)]
                g = b + RIGHT * x + UP * y + NEAR * z
                elbow = (b + g) / 2 - UP * 7.0
                string(f, [b + RIGHT * e * 15.0, elbow, g], [8.6, 6.6, 3.6], 0.9, "dead")
                string(f, [elbow, elbow + RIGHT * x * 0.10 + UP * 18.0 - NEAR * z * 0.2, elbow + RIGHT * x * 0.36 + UP * 40.0 - NEAR * z * 0.5], [5.0, 4.0, 2.0], 0.9, "dead")
        else:          # the living half
            t = line[-1]
            for k, (x, y, z, rr) in enumerate(((10.0, 46.0, 0.0, 33.0), (42.0, 24.0, 8.0, 28.0), (-14.0, 28.0, 24.0, 23.0), (12.0, 24.0, -34.0, 26.0), (30.0, 8.0, 36.0, 24.0), (46.0, -10.0, -20.0, 21.0))):
                c = t + RIGHT * x + UP * y + NEAR * z
                string(f, [line[-2], (t + c) / 2 - UP * 3.0, c + UP * rr * 0.2], [8.0, 6.0, 3.0], 0.9, "bough")
                for i in range(5):
                    o = turned(i, 5, k)
                    string(f, [c, c + o * rr * 0.55 + UP * rr * 0.2, c + o * rr * 0.9 + UP * rr * 0.26], [3.0, 2.6, 1.8], 0.9, "twig")
                cloud(f, c, rr, 0.78, round(0.062 * rr * rr) + 12)
    return f.finish(13.0, heart=ROOM)


def windthrow():
    """A great tree blown over: the trunk lying down with stubs of limbs, and its whole plate of roots stood on edge at one end, earth still in it."""
    f = Figure()
    ALONG, OVER = RIGHT * 0.79 + NEAR * 0.61, NEAR * 0.79 - RIGHT * 0.61          # turned so the plate shows its face
    c = ALONG * 66.0 - UP * 26.0          # the middle of the root plate
    line = [c, ALONG * 24.0 - UP * 60.0, ALONG * -34.0 - UP * 66.0, ALONG * -96.0 - UP * 68.0, ALONG * -142.0 - UP * 70.0]
    P, r = bent(line, [24.0, 18.0, 15.0, 11.0, 7.0], 8.8)
    lathe(f, P, r, 13, 3.6, "trunk", root=True)
    ax = W.unit(ALONG + UP * 0.10)
    u = W.unit(UP - ax * float(np.dot(UP, ax)))
    v = np.cross(ax, u)
    for k in range(17):          # the roots, out from the butt like spokes, each one kinked and forking
        a = k * TAU / 17 + 0.10 * math.sin(k * 2.9)
        o = u * math.cos(a) + v * math.sin(a)
        s = -u * math.sin(a) + v * math.cos(a)
        long = 74.0 + 13.0 * math.sin(k * 2.3)
        if float(np.dot(o, UP)) < -0.45:
            long *= 0.74
        x = 9.0 * math.sin(k * 1.7)
        pts = [c + o * 14.0 + ax * 2.0, c + o * long * 0.42 + s * x * 0.4 + ax * 8.0, c + o * long * 0.74 + s * x + ax * 4.0, c + o * long * 1.0 + s * x * 0.2 + ax * (12.0 + 5.0 * math.sin(k * 3.1))]
        way = string(f, pts, [12.0, 8.6, 5.4, 2.4], 0.95, "root")
        for e in (-1.0, 1.0):
            b = way[int(len(way) * (0.52 if e < 0 else 0.68))]
            string(f, [b, b + o * 13.0 + s * e * 9.0 + ax * 3.0, b + o * 22.0 + s * e * 19.0 + ax * 9.0], [4.2, 3.2, 1.8], 0.9, "root")
    for j in range(4):          # the earth between them
        rr = 21.0 + 9.6 * j
        n = round(TAU * rr / 9.8)
        for i in range(n):
            a = (i + 0.5 * (j % 2)) * TAU / n
            o = u * math.cos(a) + v * math.sin(a)
            f.plate(c + o * rr + ax * (1.0 + 4.0 * math.sin(i * 2.3 + j)), ax, o, (8.6, 6.6, 9.0), "earth")
    for (q, up, z, long) in ((0.38, 0.9, 0.35, 44.0), (0.52, 0.6, -0.9, 36.0), (0.66, 1.0, 0.1, 58.0), (0.80, 0.8, 0.7, 42.0), (0.90, 0.9, -0.5, 40.0)):          # the limbs that are left
        b = P[int(len(P) * q)]
        d = W.unit(UP * up + OVER * z - ALONG * 0.55)
        e = b + d * long
        way = string(f, [b + d * 8.0, b + d * long * 0.5 + UP * 3.0, e - ALONG * 7.0], [7.6, 5.6, 3.0], 0.95, "limb")
        g = way[len(way) // 2]
        string(f, [g, g + W.unit(d + OVER * 0.7) * 13.0, g + W.unit(d + OVER * 0.5 + UP * 0.6) * 27.0], [4.4, 3.4, 1.8], 0.95, "limb")
    return f.finish(13.6, heart=ROOM)


def loop_tree():
    """A tree that was trained, or trained itself: the trunk rises, opens into a full ring, closes again and carries on up to an ordinary crown."""
    f = Figure()
    big = 47.0
    P, r = bent([UP * -128.0 + RIGHT * 3.0, UP * -104.0, UP * -76.0 - RIGHT * 2.0, UP * (-big - 11.0)], [17.0, 13.0, 12.0, 14.0], 8.4)
    lathe(f, P, r, 11, 3.2, "trunk", root=True)
    n = 36
    for k in range(n):          # the ring, its staves laid by hand so none turns over on the way round
        a0, a1 = (-math.pi / 2 + (k + e) * TAU / n for e in (0.0, 1.0))
        g0, g1 = (10.8 - 1.8 * (math.sin(a) + 1.0) / 2.0 for a in (a0, a1))
        for i in range(10):
            b = (i + 0.5 * (k % 2)) * TAU / 10
            p, q = ((RIGHT * math.cos(a) + UP * math.sin(a)) * (big + math.cos(b) * g) + NEAR * math.sin(b) * g for a, g in ((a0, g0), (a1, g1)))
            am = (a0 + a1) / 2
            bar(f, p, q, (RIGHT * math.cos(am) + UP * math.sin(am)) * math.cos(b) + NEAR * math.sin(b), TAU * g0 / 10 * 0.94, 3.2, "trunk")
    top = UP * big + RIGHT * 0.0 - NEAR * 0.5
    Q, q = bent([top + UP * 11.0, top + UP * 22.0 - RIGHT * 2.0, top + UP * 38.0 + RIGHT * 3.0], [10.0, 8.6, 7.0], 8.4)
    lathe(f, Q, q, 9, 3.0, "trunk")
    for k in range(8):
        o = turned(k, 8, 0.2)
        string(f, [o * 14.0 - UP * 116.0, o * 23.0 - UP * 125.0, o * 35.0 - UP * 131.0, o * 46.0 - UP * 133.0], [8.0, 7.4, 6.0, 4.0], 0.9, "root")
    for k, (x, z, y, rr) in enumerate(((0.0, 0.0, 74.0, 34.0), (-38.0, 8.0, 54.0, 27.0), (38.0, -6.0, 56.0, 28.0), (8.0, 36.0, 52.0, 26.0), (-6.0, -36.0, 54.0, 26.0))):
        c = top + RIGHT * x + NEAR * z + UP * y
        string(f, [Q[-2], (Q[-1] + c) / 2 - UP * 3.0, c + UP * rr * 0.2], [6.6, 5.0, 3.0], 0.9, "bough")
        for i in range(5):
            o = turned(i, 5, k)
            string(f, [c, c + o * rr * 0.55 + UP * rr * 0.2, c + o * rr * 0.9 + UP * rr * 0.26], [3.0, 2.6, 1.8], 0.9, "twig")
        cloud(f, c, rr, 0.74, round(0.062 * rr * rr) + 12)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "SkyIsle": (sky_isle, "a leaning tree on its own round of turf, with nothing beneath but the earth its roots hold, tapering to a point with root ends hanging out",
        "The rest of the land went somewhere else. The tree held on to this. Each element is its own plant."),
    "RootBridge": (root_bridge, "two figs whose roots are drawn out over the drop and plaited into a sagging deck with a rail each side",
        "It took thirty years and is stronger every one. Cross over or fly under. Each element is its own plant."),
    "SplitOak": (split_oak, "an oak riven by lightning nearly to the ground, two halves leaning apart, one bare and splintered, the other still in leaf",
        "It was struck once and decided to be two things. Fly through the middle. Each element is its own plant."),
    "Windthrow": (windthrow, "a great tree blown over: the trunk lying down with stubs of limbs, its whole plate of roots stood on edge at one end",
        "Everybody heard it. Nobody was there. Each element is its own plant."),
    "LoopTree": (loop_tree, "a tree whose trunk rises, opens into a full ring, closes again and carries on up to an ordinary crown",
        "It changed its mind and then changed it back. Fly through the change of mind. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
