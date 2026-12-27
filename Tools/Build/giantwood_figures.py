#!/usr/bin/env python3
"""Giants and small things of the wood: a sequoia, a grass tree, ghost pipes, a nurse log, a puffball, a coral
fungus and honey fungus (FigureFlora).

    python3 Tools/Build/giantwood_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def sequoia():
    """A giant sequoia: a trunk as wide as a house, its bark in deep upright ridges, a tall dark way burnt right through its foot, no branch for more than half its height, then a few thick arms with clumps of green, and two ordinary firs beside it to show the size."""
    f = Figure()
    low, high, m = -52.0, 262.0, 18
    rows = 26

    def rad(y):
        return 23.0 + 23.0 * (high - y) / (high - low) + 20.0 * math.exp(-(y - low) / 30.0)
    for i in range(rows):
        y = low + (high - low) * (i + 0.5) / rows
        dy = (high - low) / rows
        r = rad(y)
        k_here = m if y < 150 else 12
        for k in range(k_here):
            a = TAU * (k + 0.5) / k_here
            o = turn(a)
            if y < 32.0 and abs(float(np.dot(o, RIGHT))) * r < 24.0 * math.sqrt(max(0.05, 1.0 - max(0.0, y) / 34.0)):
                continue
            ridge = r + (3.4 if k % 2 else -1.0)
            g = W.unit(UP - o * (rad(y - 3) - rad(y + 3)) / 6.0)
            f.plate(o * ridge + UP * y, o, g, (TAU * r / k_here * (0.80 if k % 2 else 0.92), 4.4, dy * 0.97), "trunk", root=(i == 0))
    for e in (-1.0, 1.0):                                        # the walls of the way through
        for i in range(7):
            y = low + 11.0 * (i + 0.5)
            for j in range(-2, 3):
                f.plate(RIGHT * e * 27.0 * math.sqrt(max(0.05, 1.0 - max(0.0, y) / 40.0)) + NEAR * j * 12.0 + UP * y, RIGHT * -e, UP, (11.2, 2.4, 10.4), "trunk")
    arms = ((146.0, 0.3, 60.0), (158.0, 3.3, 64.0), (172.0, 1.6, 40.0), (186.0, 0.0, 54.0), (196.0, 2.8, 56.0), (212.0, 4.9, 38.0), (222.0, 0.5, 44.0), (232.0, 3.5, 42.0), (246.0, 5.6, 28.0), (252.0, 2.2, 28.0))
    for y, a, L in arms:
        o = turn(a)
        r = rad(y)
        tip = o * (r + L * 0.72) + UP * (y + L * 0.22)
        string(f, [o * (r - 2.0) + UP * y, o * (r + L * 0.4) + UP * (y - 2.0), tip], [8.0, 6.4, 4.4], 0.9, "arm")
        cloud(f, tip, L * 0.40, 0.72, int(9 + L * 0.42), size=9.6)
    cloud(f, UP * (high + 2.0), 26.0, 0.9, 32, size=9.6)
    for x, z, h in ((-104.0, 12.0, 66.0), (104.0, 22.0, 54.0)):     # two grown firs, for the size of it
        c = RIGHT * x + NEAR * z + UP * low
        string(f, [c, c + UP * h], [4.4, 1.6], 0.9, "stem", root=True)
        tiers = 6
        for i in range(tiers):
            q = (i + 0.6) / tiers
            R = (1.0 - q) * h * 0.32 + 1.5
            for k in range(7):
                o = turn(TAU * (k + 0.5 * (i % 2)) / 7)
                g = W.unit(o - UP * 0.75)
                f.plate(c + UP * h * (0.12 + 0.88 * q) + g * R * 0.55, W.unit(UP + o * 0.75), g, (R * 0.72 + 1.0, 1.8, R * 1.05 + 1.5), "leaf")
    return f.finish(26.0, heart=ROOM)


def grass_tree():
    """A grass tree: a short black trunk of packed leaf stubs, a great round burst of long thin leaves on top of it, the oldest hanging down round the trunk like a skirt, and one tall straight flower spear standing up out of the middle."""
    f = Figure()
    foot = -132.0
    for i in range(11):
        y = foot + 9.4 * i
        r = 17.0 + 2.0 * math.sin(i * 1.3)
        for k in range(9):
            o = turn(TAU * (k + 0.5 * (i % 2)) / 9)
            f.plate(o * r + UP * (y + 4.7), W.unit(o - UP * 0.45), W.unit(UP + o * 0.45), (10.4, 3.4, 10.4), "trunk", root=(i == 0))
    n = 108
    for k in range(n):
        z = 0.96 - 1.62 * (k + 0.5) / n
        a = k * W.GOLDEN
        o = turn(a)
        d = W.unit(o * math.sqrt(1 - z * z) + UP * z)
        L = 104.0 + 9.0 * math.sin(k * 1.7)
        droop = 26.0 + 16.0 * (1.0 - z)
        pts = [d * 25.0, d * (L * 0.5) + UP * 3.0, d * L - UP * droop * math.sqrt(1 - z * z)]
        string(f, pts, [3.6, 3.2, 1.8], 0.8, "blade", step=21.0)
    top = 214.0
    string(f, [UP * 24.0, UP * 92.0], [6.4, 6.4], 0.95, "stalk")
    rows = 13
    for i in range(rows):
        y = 92.0 + (top - 92.0) * (i + 0.5) / rows
        r = 8.6 * min(1.0, 0.55 + (rows - i) / 5.0 * 0.5)
        for k in range(6):
            o = turn(TAU * (k + 0.5 * (i % 2)) / 6)
            f.plate(o * r + UP * y, o, UP, (7.6, 3.0, 8.8), "spear")
    return f.finish(26.0, heart=ROOM)


def ghost_pipe():
    """Ghost pipes: a clump of pale stalks with no green in them, small scales pressed to each stalk, every one bent over at the top like a pipe with one nodding bell looking at the ground."""
    f = Figure()
    foot = -128.0
    rows = ((0.10, 40.0, 96.0, 0.0), (3.05, 42.0, 124.0, 3.1), (1.35, 40.0, 44.0, 0.5), (4.55, 36.0, 150.0, 5.9), (2.45, 66.0, 58.0, 2.8), (5.85, 74.0, 40.0, 6.2), (3.75, 88.0, 6.0, 3.3), (0.75, 86.0, -14.0, 0.2))
    for a, out, h, face in rows:
        o = turn(a)
        d = turn(face)
        c = o * 17.0 + UP * foot
        knee = o * out + UP * (h - 20.0)
        crown = knee + UP * 22.0 + d * 13.0
        neck = crown + d * 15.0 - UP * 10.0
        line = string(f, [c, o * (out * 0.66) + UP * (foot + (h - 20.0 - foot) * 0.5), knee, crown, neck], [12.0, 12.0, 11.0, 11.0, 12.0], 0.95, "stalk", root=True)
        far = len(line) - 4
        for i in range(2, far):                                  # scales, pressed close, each tip standing off a little
            g = W.unit(line[i + 1] - line[i])
            q = turn(i * 2.4 + a)
            q = W.unit(q - g * float(np.dot(q, g)))
            f.plate(line[i] + q * 10.4, W.unit(q - g * 0.34), W.unit(g + q * 0.34), (12.0, 1.8, 19.0), "scale")
        axis = W.unit(d * 0.42 - UP)
        s = W.unit(np.cross(axis, UP + d * 0.1)); t = np.cross(axis, s)
        for k in range(6):                                       # long smooth petals, one over the next, flaring at the mouth
            b = TAU * k / 6
            q = s * math.cos(b) + t * math.sin(b)
            lift = 1.8 * (k % 2)
            L = 23.0
            f.plate(neck + axis * 6.0 + q * (9.0 + lift), W.unit(q - axis * 0.22), W.unit(axis + q * 0.22), (13.6, 2.2, L), "petal")
            f.plate(neck + axis * 28.0 + q * (12.6 + lift), W.unit(q - axis * 0.12), W.unit(axis + q * 0.12), (15.6, 2.2, L), "petal")
            f.plate(neck + axis * 44.0 + q * (16.8 + lift), W.unit(q - axis * 0.62), W.unit(axis + q * 0.62), (14.0, 2.2, 11.0), "petal")
    return f.finish(26.0, heart=ROOM)


def nurse_log():
    """A nurse log: a great tree lying where it fell long ago, both ends broken off short, and growing out of its back in a row five young firs, their bare roots straddling it and running down its sides to the ground."""
    f = Figure()
    axis = RIGHT * 0.80 - NEAR * 0.60
    over = np.cross(axis, UP)
    a0, a1, m = -128.0, 132.0, 12
    low = -74.0
    n = 25
    for i in range(n):                                           # the trunk, on its side
        x = a0 + (a1 - a0) * (i + 0.5) / n
        r = 36.0 - 6.0 * i / n
        for k in range(m):
            a = TAU * (k + 0.5) / m
            o = over * math.cos(a) + UP * math.sin(a)
            if i > n - 5 and math.sin(a * 3.0 + 1.0) * 2.2 + 1.4 < i - (n - 5) or i < 3 and math.sin(a * 4.0) * 1.6 + 1.2 < 2 - i:
                continue                                         # the snapped end
            f.plate(axis * x + UP * low + o * (r + (2.6 if k % 2 else 0.0)), o, axis, (TAU * r / m * 0.93, 4.0, (a1 - a0) / n * 0.96), "trunk", root=(i == 0))
    for x, h, z in ((-96.0, 74.0, 3.0), (-46.0, 112.0, -2.0), (46.0, 134.0, 2.0), (86.0, 86.0, -3.0), (118.0, 52.0, 2.0)):   # young firs in a row
        c = axis * x + over * z + UP * (low + 38.0)
        string(f, [c, c + UP * h], [5.0, 1.8], 0.9, "stem")
        for e in (-1.0, 1.0):                                    # their roots straddle the log and go down to the ground
            for d in (-1.0, 1.0):
                string(f, [c + UP * 8.0, c + over * e * 30.0 + UP * 7.0 + axis * d * 5.0, c + over * e * 51.0 - UP * 26.0 + axis * d * 10.0, c + over * e * 57.0 - UP * 78.0 + axis * d * 17.0], [9.0, 9.0, 8.0, 5.0], 0.9, "root")
        tiers = 4 + int(h / 26.0)
        for i in range(tiers):
            q = (i + 0.4) / tiers
            R = (1.0 - q) * h * 0.40 + 7.0
            for k in range(9):
                o = turn(TAU * (k + 0.5 * (i % 2)) / 9)
                g = W.unit(o - UP * 1.25)
                f.plate(c + UP * h * (0.14 + 0.88 * q) + g * R * 0.56, W.unit(o * 1.25 + UP), g, (R * 0.72 + 1.0, 1.8, R * 1.08 + 1.5), "leaf")
    return f.finish(26.0, heart=ROOM)


def puffball():
    """A puffball going off: a round fungus on a short crumpled foot, its skin set with small warts, a torn hole in the top, and the smoke of its spores standing up out of the hole in a column that opens and curls over."""
    f = Figure()
    m, R = 18, 88.0
    c = UP * -58.0

    def rr(z):
        return R * (1.0 if z > -0.35 else 1.0 - 0.32 * (-0.35 - z))
    lat = 11
    for i in range(lat):
        t = math.pi * (0.10 + 0.78 * (i + 0.5) / lat)             # from the hole down
        z = math.cos(t); s = math.sin(t)
        k_n = max(7, int(m * s ** 0.8))
        for k in range(k_n):
            a = TAU * (k + 0.5 * (i % 2)) / k_n
            o = turn(a) * s + UP * z
            d = turn(a) * z - UP * s
            f.plate(c + o * rr(z), o, d, (TAU * rr(z) * s / k_n * 0.92, 3.0, math.pi * 0.78 * R / lat * 0.92), "skin")
            if i > 0 and (i + k) % 2 == 0:
                f.plate(c + o * (rr(z) + 5.0), W.unit(np.cross(o, d)), o, (7.0, 7.0, 8.0), "wart")
    for k in range(9):                                           # the torn lip
        o = turn(TAU * k / 9)
        f.plate(c + UP * (R + 3.0) + o * 27.0, W.unit(o - UP * 0.4), W.unit(UP + o * 0.45), (13.0, 2.4, 15.0), "lip")
    for i in range(4):                                           # the foot
        r = 40.0 - 3.0 * i
        for k in range(9):
            o = turn(TAU * (k + 0.5 * (i % 2)) / 9)
            f.plate(c - UP * (70.0 + 9.0 * i) + o * r, o, UP, (TAU * r / 9 * 0.8, 3.4, 10.6), "foot", root=(i == 3))
    for k in range(26):                                          # the smoke: a thin neck, then one billow on another
        q = (k + 0.5) / 26
        o = turn(k * W.GOLDEN)
        f.plate(UP * (34.0 + 40.0 * q) + o * (9.0 + 5.0 * q), W.unit(o + UP * 0.4), UP, (5.0, 4.0, 5.0), "spore")
    for x, z, y, r in ((0.0, 0.0, 86.0, 22.0), (-26.0, 6.0, 112.0, 25.0), (22.0, -8.0, 118.0, 29.0), (-8.0, 14.0, 144.0, 30.0), (34.0, 4.0, 156.0, 27.0), (6.0, -10.0, 178.0, 25.0), (-30.0, -4.0, 164.0, 19.0)):
        n = int(r * r / 17.0)
        for k in range(n):
            u = 1.0 - 2.0 * (k + 0.5) / n
            d = turn(k * W.GOLDEN) * math.sqrt(1 - u * u) + UP * u
            f.plate(RIGHT * x + NEAR * z + UP * y + d * r, d, W.unit(np.cross(d, UP + RIGHT * 0.2)), (6.0, 3.6, 6.0), "spore")
    return f.finish(26.0, heart=ROOM)


def coral_fungus():
    """A coral fungus: one thick white foot, and from it a dense round bush of upright branches that fork, and fork, and fork again, every last twig ending in two or three small blunt points, with no leaf anywhere."""
    f = Figure()

    def grow(p, d, L, w, depth, seed):
        end = p + W.unit(d + UP * 0.14) * L
        string(f, [p, (p + end) / 2 + UP * -1.5, end], [w, w * 0.92, w * 0.88], 0.9, "branch", step=9.6, root=(depth == 0))
        if depth == 4:
            for k in range(3):
                o = turn(seed + TAU * k / 3)
                g = W.unit(W.unit(d) + o * 0.42 + UP * 0.3)
                f.plate(end + g * 5.4, W.unit(np.cross(g, o + UP * 0.1)), g, (3.6, 3.4, 9.0), "tip")
            return
        kids = 3 if depth == 2 else 2
        for k in range(kids):
            o = turn(seed + TAU * k / kids + depth * 1.1)
            grow(end, W.unit(W.unit(d) + o * (0.62 if depth < 2 else 0.44) + UP * 0.35), L * 0.84, w * 0.80, depth + 1, seed * 1.7 + k * 2.1)
    for k in range(8):
        o = turn(TAU * k / 8 + 0.4)
        grow(UP * -106.0 + o * 17.0, W.unit(UP + o * (0.26 + 0.62 * (k % 2))), 41.0 - 11.0 * (k % 2), 15.0, 1, 0.6 + k * 1.3)
    for i in range(3):
        for k in range(8):
            o = turn(TAU * (k + 0.5 * (i % 2)) / 8)
            f.plate(UP * (-128.0 + 11.0 * i) + o * (17.0 + 3.0 * i), W.unit(o - UP * 0.25), W.unit(UP + o * 0.25), (13.0 + 2.0 * i, 4.0, 11.6), "foot", root=(i == 0))
    return f.finish(26.0, heart=ROOM)


def honey_fungus():
    """Honey fungus: a crowded tuft of toadstools all rising from one place at the foot of a stump, each with a thin bent stem, a ragged ring under the cap and a rounded cap with a small knob, the tall ones behind and the buttons in front."""
    f = Figure()
    foot = -128.0
    heads = ((0.0, -34.0, 118.0, 46.0), (-62.0, -20.0, 92.0, 44.0), (64.0, -24.0, 84.0, 46.0), (-104.0, 12.0, 34.0, 38.0), (106.0, 10.0, 24.0, 40.0), (-36.0, 34.0, 30.0, 36.0), (40.0, 38.0, 14.0, 34.0),
             (-78.0, 50.0, -32.0, 27.0), (84.0, 52.0, -42.0, 26.0), (2.0, 66.0, -40.0, 27.0), (-34.0, 80.0, -82.0, 17.0), (38.0, 84.0, -84.0, 18.0))
    for x, z, y, R in heads:
        c = RIGHT * x + NEAR * z + UP * y
        base = RIGHT * x * 0.24 + NEAR * (z * 0.36) + UP * foot
        side = W.unit(RIGHT * x + NEAR * z)
        up = W.unit(UP + side * 0.22)
        w = R * 0.27
        string(f, [base, base * 0.5 + c * 0.5 + side * abs(x) * 0.10 - UP * 6.0, c - up * R * 0.30, c - up * R * 0.02], [w * 1.25, w, w * 0.9, w * 0.9], 0.95, "stem", root=True)
        s = W.unit(np.cross(up, NEAR)); t = np.cross(s, up)
        m = max(9, int(R / 3.1))
        for i, (q, h) in enumerate(((0.16, 0.50), (0.42, 0.40), (0.68, 0.25), (0.90, 0.04))):
            n = max(5, int(m * (0.35 + 0.65 * q)))
            slope = (-0.35, -0.45, -0.75, -1.35)[i]
            for k in range(n):
                a = TAU * (k + 0.5 * (i % 2)) / n
                o = s * math.cos(a) + t * math.sin(a)
                g = W.unit(o + up * slope)
                f.plate(c + o * R * q + up * R * h, W.unit(up - o * slope), g, (TAU * R * q / n * 0.94, 3.0, R * 0.30 * math.hypot(1.0, slope) * 0.86), "cap")
        f.plate(c + up * R * 0.60, s, up, (R * 0.2, R * 0.2, R * 0.16), "cap")
        if R > 30.0:
            for k in range(7):                                   # the ring on the stem
                a = TAU * k / 7
                o = s * math.cos(a) + t * math.sin(a)
                f.plate(c - up * R * 0.52 + o * w * 0.95, W.unit(up + o * 0.5), W.unit(o - up * 0.5), (w * 0.82, 2.0, w * 0.95), "ring")
            for k in range(m):                                   # gills
                a = TAU * k / m
                o = s * math.cos(a) + t * math.sin(a)
                f.plate(c + o * R * 0.52 + up * R * 0.02, np.cross(o, up), o, (R * 0.16, 1.8, R * 0.56), "gill")
    return f.finish(26.0, heart=ROOM)


SPECIES = {
    "HoneyFungus": (honey_fungus, "a crowded tuft of ringed toadstools rising from one place, buttons in front",
        "All of them are one of it. Each element is its own plant."),
    "Sequoia": (sequoia, "a trunk as wide as a house with a way burnt right through its foot, two firs beside it for the size",
        "It was here first. Fly through the way in its foot. Each element is its own plant."),
    "GrassTree": (grass_tree, "a short black trunk, a round burst of thin leaves with a skirt, and one tall spear",
        "Fire makes it flower. Each element is its own plant."),
    "NurseLog": (nurse_log, "a great dead log with a row of young firs on its back, their roots straddling it down to the ground",
        "It fell down, and it is still bringing up children. Each element is its own plant."),
    "Puffball": (puffball, "a round warty fungus with a torn hole in the top and a column of spores coming out of it",
        "Do not tap it. Each element is its own plant."),
    "CoralFungus": (coral_fungus, "a dense round bush of forked branches on one thick foot, with no leaf on it",
        "It has never seen the sea. Each element is its own plant."),
    "GhostPipe": (ghost_pipe, "a clump of pale stalks, each bent over like a pipe with one nodding bell",
        "It never made a leaf, and it never needed the sun. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
