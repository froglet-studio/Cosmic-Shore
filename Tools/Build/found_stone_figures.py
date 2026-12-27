#!/usr/bin/env python3
"""A footprint gone to stone, a paw print in snow and a fish that became a stone (FigureFlora).

    python3 Tools/Build/found_stone_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, smooth
from wild_figures import ROOM
import world as W

np = W.np


def slab(f, n, u, v, middle, rim, open_at, step=7.6, deep=(-6.0, -15.0)):
    """A broken flat stone facing `n`: its face is left out wherever `open_at(p)` says so."""
    for i in range(-18, 19):
        for j in range(-18, 19):
            p = middle + np.array([i, j]) * step
            w = p - middle
            if np.hypot(*w) < rim(math.atan2(w[1], w[0])) - 2.0 and not open_at(p):
                f.plate(u * p[0] + v * p[1], n, v, (step * 0.95, 3.4, step * 0.95), "stone")
    m = round(TAU * np.mean([rim(a) for a in np.linspace(0, TAU, 60)]) / 9.4)
    for k in range(m):
        a = k * TAU / m
        q = middle + rim(a) * np.array([math.cos(a), math.sin(a)])
        o = W.unit(u * math.cos(a) + v * math.sin(a))
        for h in deep:
            f.plate(u * q[0] + v * q[1] + n * h, o, n, (9.6, 4.0, 9.2), "edge")


def facing(up):
    """The three directions of a stone leaned back to be looked at."""
    n = W.unit(F * 0.88 + Y * up)
    u = W.unit(X - n * float(X @ n))
    v = np.cross(u, n)
    return n, u, v if float(v @ Y) > 0 else -v


def inside(line, p):
    x, y = line[:-1, 0], line[:-1, 1]
    a, b = line[1:, 0], line[1:, 1]
    cut = (y > p[1]) != (b > p[1])
    return bool((cut & (p[0] < (a - x) * (p[1] - y) / np.where(b == y, 1e-9, b - y) + x)).sum() % 2)


def big_feet():
    """A footprint in mud that turned to stone: a broken slab leaning up to be looked at, and sunk right through it the print of a great three-toed foot, long toes spread from one heel and every toe ending in a claw. The crystal is over the heel."""
    f = Figure()
    n, u, v = facing(0.40)
    half = [(0.0, -36.0), (15.0, -31.0), (21.0, -14.0), (32.0, -4.0), (58.0, 10.0), (75.0, 34.0), (82.0, 66.0), (62.0, 56.0), (42.0, 48.0), (23.0, 36.0), (22.0, 66.0), (14.0, 88.0), (0.0, 116.0)]
    line = smooth(half + [(-a, b) for a, b in half[-2:0:-1]], passes=2)
    near = lambda p: float(np.hypot(line[:, 0] - p[0], line[:, 1] - p[1]).min())
    middle = np.array([0.0, 34.0])
    rim = lambda a: 100.0 + 6.0 * math.sin(3 * a + 0.7) + 4.0 * math.sin(7 * a) + 4.0 * math.cos(2 * a)
    slab(f, n, u, v, middle, rim, lambda p: inside(line, p) or near(p) < 2.6, deep=(-6.0, -15.0))
    run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
    m = round(run[-1] / 8.4)
    at = lambda s: np.array([np.interp(s, run, line[:, 0]), np.interp(s, run, line[:, 1])])
    for k in range(m):          # its walls
        a, c, b = (at(run[-1] * (k + q) / m) for q in (0.03, 0.5, 0.97))
        d = W.unit(u * (b - a)[0] + v * (b - a)[1])
        for h in (2.0, -7.0, -16.0):
            f.plate(u * c[0] + v * c[1] + n * h, np.cross(d, n), d, (9.0 if h < 0 else 7.0, 3.2, float(np.hypot(*(b - a))) * 1.03), "wall", root=k == 0 and h == 2.0)
    return f.finish(13.0, heart=ROOM)


def somebody_passed():
    """One paw print in deep snow: a rounded slab of snow leaned up to be looked at, and pressed right through it one broad pad with a dented heel and four round toes in a curve over it. The crystal is in the broad pad."""
    f = Figure()
    n, u, v = facing(0.40)
    pad = smooth([(0.0, 27.0), (17.0, 22.0), (30.0, 4.0), (40.0, -12.0), (37.0, -28.0), (22.0, -31.0), (0.0, -24.0), (-22.0, -31.0), (-37.0, -28.0), (-40.0, -12.0), (-30.0, 4.0), (-17.0, 22.0)], passes=2)

    def toe(x, y, turn, long=20.0, wide=13.0):
        q = np.linspace(0.0, TAU, 80)
        s, r = wide * np.sin(q) * (1.0 - 0.18 * np.cos(q)), long * np.cos(q)
        return np.stack([x + r * math.sin(turn) + s * math.cos(turn), y + r * math.cos(turn) - s * math.sin(turn)], 1)
    holes = [pad, toe(-19.0, 58.0, -0.10), toe(19.0, 58.0, 0.10), toe(-52.0, 31.0, -0.45, 18.0, 12.5), toe(52.0, 31.0, 0.45, 18.0, 12.5)]
    near = lambda p: min(float(np.hypot(h[:, 0] - p[0], h[:, 1] - p[1]).min()) for h in holes)
    middle = np.array([0.0, 18.0])
    rim = lambda a: 92.0 + 4.0 * math.sin(2 * a + 0.5) + 3.0 * math.sin(5 * a)
    slab(f, n, u, v, middle, rim, lambda p: any(inside(h, p) for h in holes) or near(p) < 2.6, deep=(-6.0, -15.0))
    for g, line in enumerate(holes):
        run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(line, axis=0).T))])
        m = round(run[-1] / 8.0)
        at = lambda s: np.array([np.interp(s, run, line[:, 0]), np.interp(s, run, line[:, 1])])
        for k in range(m):
            a, c, b = (at(run[-1] * (k + q) / m) for q in (0.03, 0.5, 0.97))
            d = W.unit(u * (b - a)[0] + v * (b - a)[1])
            for h in (2.0, -7.0, -16.0):
                f.plate(u * c[0] + v * c[1] + n * h, np.cross(d, n), d, (9.0 if h < 0 else 7.0, 3.2, float(np.hypot(*(b - a))) * 1.05), "wall", root=g == 0 and k % 9 == 0 and h == 2.0)
    return f.finish(13.0, heart=ROOM)


def fish_in_stone():
    """A fish that became a stone: a split slab, and in the hollow of it every bone of one fish, a blunt skull with a round eye and an open jaw, a knuckled back, fine ribs slanting away above and below, two fins and a forked tail. The crystal is behind the skull, over the ribs."""
    f = Figure()
    n, u, v = facing(0.30)
    middle = np.array([6.0, 2.0])
    rim = lambda a: 1.0 / math.sqrt((math.cos(a) / 138.0) ** 2 + (math.sin(a) / 92.0) ** 2) * (1.0 + 0.05 * math.sin(3 * a + 1.0) + 0.035 * math.sin(8 * a))
    slab(f, n, u, v, middle, rim, lambda p: float(np.hypot(*(p - middle))) < rim(math.atan2(p[1] - middle[1], p[0] - middle[0])) * 0.80, step=8.0, deep=(-6.0, -15.0))
    top = -19.0
    first = [True]

    def bone(points, w, thick, part, step=8.8):
        p = np.array(points, float)
        run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
        k = max(1, round(run[-1] / step))
        at = lambda s: np.array([np.interp(s, run, p[:, 0]), np.interp(s, run, p[:, 1])])
        for i in range(k):
            a, b = at(run[-1] * i / k), at(run[-1] * (i + 1) / k)
            c = (a + b) / 2
            wide = w(((i + 0.5) / k)) if callable(w) else w
            near = first[0] and float(np.hypot(*c)) < 12.0
            first[0] = first[0] and not near
            f.plate(u * c[0] + v * c[1] + n * (top + thick / 2 - 3.0), n, u * (b - a)[0] + v * (b - a)[1], (wide, thick, float(np.hypot(*(b - a))) * 0.93), part, root=near)
    back = lambda x: 3.0 + 5.0 * math.sin((x + 40.0) / 130.0 * math.pi)          # the line of the back, head to the left
    bone([(x, back(x)) for x in np.linspace(-44.0, 88.0, 40)], 9.5, 11.0, "back", step=9.4)
    for x in np.linspace(-34.0, 78.0, 13):
        t = (x + 34.0) / 112.0
        tall = 47.0 * math.sin(math.pi * (0.24 + 0.68 * t)) ** 0.9
        for s in (-1.0, 1.0):
            y0 = back(x) + s * 6.0
            bone([(x + 2.0, y0), (x + 10.0 + 0.12 * tall, y0 + s * tall * 0.55), (x + 14.0 + 0.36 * tall, y0 + s * tall * 0.95)], 3.0, 7.0, "rib")
    skull = smooth([(-44.0, 30.0), (-66.0, 28.0), (-88.0, 14.0), (-106.0, 0.0), (-84.0, -4.0), (-99.0, -16.0), (-80.0, -28.0), (-58.0, -30.0), (-42.0, -24.0), (-38.0, 4.0)], passes=2)
    bone(skull, 6.0, 9.0, "skull", step=8.0)
    bone([(-74.0 + 9.0 * math.cos(a), 9.0 + 9.0 * math.sin(a)) for a in np.linspace(0, TAU, 25)], 4.0, 9.0, "eye", step=7.0)
    for s in (-1.0, 1.0):          # the forked tail
        for k in range(5):
            bone([(88.0, back(88.0) + s * 2.0 * k), (104.0, back(88.0) + s * (6.0 + 7.0 * k)), (112.0 + 3.0 * k, back(88.0) + s * (8.0 + 11.0 * k))], 3.4, 7.0, "tail")
    for k in range(6):          # the fin on the back and the one below
        bone([(2.0 + 8.0 * k, 50.0 - 1.4 * k), (12.0 + 9.0 * k, 68.0 - 4.5 * k)], 3.0, 6.0, "fin")
    for k in range(4):
        bone([(-26.0 + 7.0 * k, -44.0), (-14.0 + 8.0 * k, -62.0 + 3.0 * k)], 3.0, 6.0, "fin")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "BigFeet": (big_feet, "a broken slab of stone with a deep three-toed footprint in it, a claw at the end of each toe",
        "It was late for something. That was a very long time ago. Each element is its own plant."),
    "SomebodyPassed": (somebody_passed, "a rounded slab with a paw print pressed right through it, one broad pad and four round toes",
        "Still warm at the edges. It cannot have gone far. Each element is its own plant."),
    "FishInStone": (fish_in_stone, "a split slab with every bone of one fish lying in the hollow of it, skull, back, ribs, fins and a forked tail",
        "It has been swimming on the spot for fifty million years. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
