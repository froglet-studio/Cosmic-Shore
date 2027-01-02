#!/usr/bin/env python3
"""Somebody is in: an anemone with its clownfish, a woodpecker's hole, frogspawn hatching (FigureFlora).

    python3 Tools/Build/tenant_figures.py [Species ...] [--elements]    # draw them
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


def shell(f, c, x, y, z, a, b, d, rows, m, part, thick=2.6, lo=0.0, hi=1.0, skip=None):
    """A closed skin round an egg: half sizes a along x, b along y, d along z; tiled in rows down the y axis."""
    for i in range(rows):
        t = math.pi * (lo + (hi - lo) * (i + 0.5) / rows)
        s, u = math.sin(t), math.cos(t)
        n = max(4, int(round(m * s ** 0.8)))
        for k in range(n):
            g = TAU * (k + 0.5 * (i % 2)) / n
            e = x * math.cos(g) * s * a + z * math.sin(g) * s * d
            p = c + e + y * u * b
            if skip and skip(p):
                continue
            o = W.unit(x * math.cos(g) * s / a + z * math.sin(g) * s / d + y * u / b)
            w = W.unit(z * math.cos(g) * d - x * math.sin(g) * a)
            wide = TAU / n * s * math.hypot(z.dot(w) * d, x.dot(w) * a)
            f.plate(p, o, np.cross(o, w), (max(2.0, wide * 0.94), thick, math.pi * (hi - lo) / rows * math.hypot(a * u, b * s) * 0.94), part)


def fish(f, at, d, k, bars=True):
    """A small round fish side on: `d` the way it swims, `k` its size."""
    d = W.unit(d)
    n = W.unit(NEAR - d * float(np.dot(NEAR, d)))
    u = np.cross(n, d); u = u if u[1] > 0 else -u
    for i in range(9):                                           # the body, ring by ring, the pale bars left out as gaps
        q = (i + 0.5) / 9
        if bars and i in (6, 3):
            continue
        r = math.sin(math.pi * (0.10 + 0.82 * q)) ** 0.7
        for k_ in range(8):
            a = TAU * (k_ + 0.5) / 8
            o = u * math.cos(a) * 15.0 + n * math.sin(a) * 8.0
            f.plate(at + d * (q - 0.5) * 54.0 * k + o * r * k, W.unit(u * math.cos(a) / 15.0 + n * math.sin(a) / 8.0), d, (11.0 * r * k, 2.6, 5.9 * k), "fish")
    for e in (-1.0, 0.0, 1.0):
        f.plate(at - d * 36.0 * k + u * e * 7.0 * k, n, W.unit(-d + u * e * 0.6), (7.0 * k, 2.8, 16.0 * k), "fin")
    for i in range(4):
        f.plate(at + d * (10.0 - 9.0 * i) * k + u * (19.0 - 1.2 * abs(i - 1)) * k, n, W.unit(u - d * 0.4), (7.6 * k, 2.6, 9.0 * k), "fin")
    f.plate(at - d * 4.0 * k - u * 18.0 * k, n, W.unit(-u - d * 0.5), (9.0 * k, 2.6, 9.0 * k), "fin")


def anemone_fish():
    """A sea anemone and its lodgers: a broad fluted foot, a crowd of fat blunt fingers standing up and swaying all one way, and three barred clownfish, two above the fingers and one looking out from between them."""
    f = Figure()
    for i in range(6):                                           # the foot
        q = (i + 0.5) / 6
        r = 46.0 + 34.0 * q ** 1.6
        m = int(round(TAU * r / 17.0))
        for k in range(m):
            a = TAU * k / m
            o = turn(a)
            f.plate(o * (r + (2.6 if k % 2 else -1.0)) + UP * (-128.0 + 62.0 * q), W.unit(o - UP * 0.5 * q), UP, (15.6, 5.0, 10.6), "foot", root=False)
    n = 60
    for k in range(n):                                           # the fingers
        q = math.sqrt((k + 0.5) / n)
        a = k * W.GOLDEN
        o = turn(a)
        if q < 0.33:
            continue                                             # the middle is kept open for the light
        b = o * 92.0 * q + UP * (-70.0 + 12.0 * (1 - q))
        L = 112.0 + 14.0 * math.sin(k * 1.7) - 14.0 * q
        sway = RIGHT * (14.0 + 9.0 * math.sin(k * 0.9))
        p1 = b + UP * L * 0.45 + o * L * 0.22 * q
        p2 = b + UP * L * (0.95 - 0.35 * q) + o * L * 0.62 * q + sway
        ln = string(f, [b, p1, p2], [8.0, 8.4, 9.0], 1.0, "finger", step=12.0, root=(k == 11))
        f.plate(ln[-1] + W.unit(p2 - p1) * 7.0, NEAR, W.unit(p2 - p1), (11.0, 11.0, 8.0), "tip")
    fish(f, UP * 70.0 - RIGHT * 48.0 + NEAR * 22.0, RIGHT + UP * 0.10, 1.6)
    fish(f, UP * 72.0 + RIGHT * 68.0 + NEAR * 2.0, -RIGHT - UP * 0.16, 1.3)
    return f.finish(34.0, heart=ROOM)


def woodpecker_hole():
    """A woodpecker's hole: a dead trunk with its bark in long plates, a round doorway chopped in it with the light inside, a chick leaning out with its beak open, and the woodpecker propped on its stiff tail below, crest up, neck back to strike."""
    f = Figure()
    T = 50.0
    for i in range(23):
        y = -150.0 + 13.6 * i
        r = T * (1.0 + 0.10 * max(0.0, -y - 90.0) / 60.0) + 1.6 * math.sin(i * 2.0)
        m = 18
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            d = math.atan2(math.sin(a - math.pi / 2), math.cos(a - math.pi / 2)) * r
            if math.hypot(d, y - 6.0) < 30.0 and math.sin(a) > 0 or math.sin(a) < 0 and abs(y - 12.0) < 48.0 and abs(math.cos(a)) * r < 40.0:
                continue                                         # the doorway
            if i >= 20 and y > 116.0 + 22.0 * math.sin(a * 2.0 + 0.6) + 9.0 * math.sin(a * 5.0):
                continue                                         # broken off at the top
            o = turn(a)
            f.plate(o * (r + 1.8 * math.sin(k * 2.3)) + UP * y, W.unit(o + UP * 0.12), UP, (TAU * r / m * (0.92 if (k + i // 4) % 5 else 0.62), 5.4, 13.0), "bark", root=(i == 14 and k == 5))
    for k in range(18):                                          # the chopped rim
        a = TAU * k / 18
        x, y = 31.0 * math.cos(a), 31.0 * math.sin(a) + 6.0
        o = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(RIGHT * x + UP * y + NEAR * (math.sqrt(T * T - x * x) + 5.0), W.unit(NEAR + o * 0.6), W.unit(np.cross(NEAR, o)), (8.0, 6.0, 10.4), "rim")
    for a, y, L in ((0.1, 86.0, 58.0), (3.3, 40.0, 40.0)):          # snapped limbs
        o = turn(a)
        string(f, [o * T + UP * y, o * (T + L * 0.6) + UP * (y + 16.0), o * (T + L) + UP * (y + 40.0)], [17.0, 13.0, 8.0], 0.95, "limb")
    c = RIGHT * 94.0 + NEAR * 26.0 - UP * 40.0                      # the bird, on the right side of the trunk
    d = W.unit(UP + RIGHT * 0.30)
    shell(f, c, np.cross(NEAR, d), d, NEAR, 17.0, 36.0, 15.0, 7, 10, "bird", thick=3.0)
    h = c + d * 48.0 - RIGHT * 3.0
    shell(f, h, RIGHT, UP, NEAR, 14.0, 12.0, 11.0, 5, 9, "bird", thick=2.8)
    string(f, [h - RIGHT * 13.0, h - RIGHT * 38.0 - UP * 5.0], [7.0, 3.6], 0.95, "bill")
    for i in range(5):                                           # the crest
        q = i / 4.0
        o = W.unit(UP * (0.9 - 0.5 * q) + RIGHT * (0.3 + 0.9 * q))
        f.plate(h + o * (15.0 + 4.0 * q) + RIGHT * 2.0 * i, NEAR, W.unit(o + RIGHT * 0.5), (7.0, 3.0, 17.0), "crest")
    for e in (-1.0, 0.0, 1.0):                                    # the stiff tail, propped against the bark
        p = c - d * 34.0 + NEAR * e * 5.0
        string(f, [p, p - UP * 24.0 - RIGHT * 14.0, p - UP * 50.0 - RIGHT * 34.0], [8.0, 7.0, 4.0], 0.95, "tail")
    for e in (0.0, 15.0):
        string(f, [c - RIGHT * 14.0 - UP * (4.0 + e), c - RIGHT * 40.0 - UP * (2.0 + e)], [4.4, 4.0], 0.95, "leg", step=8.0)
    q = RIGHT * -7.0 - UP * 9.0 + NEAR * 50.0                      # the chick
    shell(f, q, RIGHT, UP, NEAR, 12.0, 10.0, 11.0, 4, 8, "chick", thick=2.6)
    for e in (1.0, -1.0):
        b = W.unit(RIGHT * 0.9 + UP * (0.55 + e * 0.42) + NEAR * 0.3)
        f.plate(q + RIGHT * 7.0 + UP * 5.0 + b * 13.0, W.unit(np.cross(b, NEAR)), b, (9.0, 4.4, 17.0), "gape")
    return f.finish(34.0, heart=ROOM)


def frog_spawn():
    """Frogspawn: a floating heap of clear jelly balls pressed together, each with one dark dot of a tadpole curled in the middle, two of them open with the tadpoles just swimming out, tails waving."""
    f = Figure()
    balls = []
    R = 33.0
    rings = [(0.0, 0.0)] + [(1.86 * R, TAU * k / 6 + 0.2) for k in range(6)] + [(3.3 * R, TAU * (k + 0.5) / 11) for k in range(11)]
    for j, (r, a) in enumerate(rings):
        x, y = r * math.cos(a), r * math.sin(a) * 0.86
        balls.append((RIGHT * x + UP * y + NEAR * (16.0 * math.sin(j * 2.4) - r * r / 700.0), R * (1.0 + 0.07 * math.sin(j * 3.1))))
    for j, (c, r) in enumerate(balls):
        if j == 0:
            r = 38.0
        s, g = RIGHT, UP
        for i, (z, wide) in enumerate(((0.0, 6.6), (-0.5, 3.0))):   # the skin of the ball: its edge, and a smaller hoop before and behind
            q = r * math.sqrt(1.0 - z * z)
            m = 15 if i == 0 else 11
            for k in range(m):
                a = TAU * (k + 0.5 * i) / m
                o = s * math.cos(a) + g * math.sin(a)
                if j in (12, 16) and float(np.dot(o, W.unit(c))) > 0.45:
                    continue                                     # open where the tadpole left
                f.plate(c + o * q + NEAR * z * r, W.unit(o * q + NEAR * z * r), np.cross(NEAR, o), (wide, 2.4, TAU * q / m * 0.88), "jelly", root=(j == 0 and i == 0 and k == 0))
        if j == 0:
            continue
        out = j in (12, 16)
        h = c + (W.unit(c) * 62.0 if out else NEAR * 2.0)
        b = W.unit(c) if out else W.unit(RIGHT * math.cos(j * 1.9) + UP * math.sin(j * 1.9))
        u = W.unit(np.cross(NEAR, b))
        shell(f, h, u, b, NEAR, 6.6, 8.4, 6.0, 4, 7, "tadpole", thick=3.0)
        for i in range(6):                                       # the tail
            q = (i + 0.5) / 6
            if out:
                p = h - b * (12.0 + 40.0 * q) + u * 7.0 * math.sin(q * 6.0)
                v = W.unit(-b * 40.0 + u * 42.0 * math.cos(q * 6.0))
            else:
                a = 2.6 * q + 0.5
                p = h - b * 16.0 * math.cos(a) + u * 16.0 * math.sin(a)
                v = W.unit(b * math.sin(a) + u * math.cos(a))
            f.plate(p, NEAR, v, (6.6 * (1.0 - 0.6 * q), 5.0 - 2.0 * q, 8.0), "tail")
    return f.finish(36.0, heart=ROOM)


SPECIES = {
    "AnemoneFish": (anemone_fish, "a crowd of fat swaying fingers on a fluted foot, with barred clownfish above them",
        "The rent is paid in crumbs. Each element is its own plant."),
    "WoodpeckerHole": (woodpecker_hole, "a dead trunk with a round doorway chopped in it, a chick leaning out and the woodpecker propped on its tail",
        "Knock first. Each element is its own plant."),
    "HatchingSpawn": (frog_spawn, "a heap of clear jelly balls, a curled tadpole in each, and two just swimming out",
        "One in fifty will sing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
