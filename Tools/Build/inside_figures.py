#!/usr/bin/env python3
"""A flower cut in half, a heart with its four rooms and a block of skin (FigureFlora).

    python3 Tools/Build/inside_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def curve(points, passes=3):
    return smooth(points, closed=False, passes=passes)


def half_flower():
    """A flower cut in half, as on every classroom wall: a stem, a cup with the petals of the far half standing up round it, a ring of stamens with their loaves of pollen, and up the middle one pillar, sticky at the top, that swells at its foot into a hollow room. The crystal is in the room, where the seed would be."""
    f = Figure()
    # the room, its pillar and its sticky top, cut open
    bulb = [(-3.0, 46.0), (-3.6, 28.0), (-9.0, 20.0), (-20.0, 9.0), (-22.5, -4.0), (-15.0, -18.0), (0.0, -23.0), (15.0, -18.0), (22.5, -4.0), (20.0, 9.0), (9.0, 20.0), (3.6, 28.0), (3.0, 46.0)]
    ribbon(f, curve(bulb, 2), (3.0,), 11.0, 3.6, "room", step=7.0, root=True)
    for s in (-1, 1):
        for k in range(3):
            f.plate(spot(s * (4.0 + 5.4 * k), 49.0 + 1.8 * k - 0.4 * k * k, 2.0), Y, X, (12.0, 4.0, 5.6), "sticky top")
    # the stem, and the cup the petals stand on
    for s in (-1, 1):
        ribbon(f, curve([(s * 5.6, -98.0), (s * 5.0, -60.0), (s * 7.0, -38.0), (s * 17.0, -29.0), (s * 28.0, -21.0)], 2), (0.0,), 10.0, 4.0, "stem", step=8.0)
        ribbon(f, curve([(s * 29.0, -19.0), (s * 43.0, -14.0), (s * 50.0, -22.0), (s * 53.0, -33.0)], 2), (-2.0,), 9.0, 3.0, "leaf of the cup", step=7.4)
    # the far petals: three broad ones behind, one seen edge on at each side
    for q, turn in enumerate((-0.92, 0.0, 0.92)):
        side = X * math.cos(turn) + F * math.sin(turn) * 0.9
        side = W.unit(side)
        away = W.unit(X * math.sin(turn) - F * math.cos(turn))
        for i in range(1, 10):
            v = (i + 0.5) / 10
            base = away * (17.0 + 33.0 * math.sin(v * 1.5) + 9.0 * v * v) + Y * (-17.0 + 88.0 * v)
            half = 24.0 * math.sin(math.pi * (0.13 + 0.80 * v)) ** 0.8
            n = max(1, round(2 * half / 8.6))
            d = W.unit(Y * 88.0 + away * (49.5 * math.cos(v * 1.5) + 18.0 * v))
            for j in range(n):
                if 0 < j < n - 1 and i < 8:          # the edge and the tip only, so that the stamens show in front
                    continue
                u = (j + 0.5) / n * 2 - 1
                o = W.unit(away - d * float(away @ d))
                f.plate(base + side * u * half - away * 5.0 * u * u, W.unit(o + side * 0.25 * u), d, (2 * half / n * 0.94 if i > 7 else 6.0, 3.0, 9.4), "petal")
    for k in range(11):          # the far rim of the cup, which carries them
        a = math.pi * (k + 0.5) / 11
        o = X * math.cos(a) - F * math.sin(a)
        f.plate(o * 28.0 - Y * 17.0, Y, X * math.sin(a) + F * math.cos(a), (6.0, 4.0, 7.6), "cup")
        if k % 2:
            f.plate(o * 28.0 - Y * 9.0, o, Y, (3.0, 3.0, 8.0), "cup")
    for s in (-1, 1):
        ribbon(f, curve([(s * 27.0, -15.0), (s * 47.0, 2.0), (s * 62.0, 34.0), (s * 76.0, 60.0)], 2), (-4.0, 3.0), 7.4, 3.6, "cut petal", step=8.0)
    for u, top, z in ((-34.0, 38.0, -4.0), (-19.0, 45.0, -15.0), (19.0, 45.0, -15.0), (34.0, 38.0, -4.0)):          # stamens
        base = np.array([math.copysign(24.0, u), -9.0])
        line = curve([tuple(base), (u * 0.98, 8.0), (u, top)], 2)
        ribbon(f, line, (z,), 2.8, 2.8, "stamen", step=8.0)
        for g in (-1, 1):
            f.plate(spot(u + g * 2.7, top + 5.0, z), F, W.unit(Y + X * 0.12 * g), (4.8, 5.4, 11.0), "pollen")
    return f.finish(13.0, heart=ROOM)


def four_rooms():
    """A heart, the real one, cut open: a thick wall that comes to a blunt point low on one side, four rooms inside with a wall down the middle and little doors between, a great pipe that arches over the top with three branches standing on it, another that forks beneath the arch, and one more straight down the side. The crystal is in the biggest room."""
    f = Figure()
    outer = [(-46.0, 28.0), (-52.0, 6.0), (-44.0, -20.0), (-22.0, -46.0), (10.0, -68.0), (34.0, -74.0), (45.0, -58.0), (48.0, -30.0), (47.0, 0.0), (42.0, 26.0), (28.0, 40.0), (6.0, 38.0), (-14.0, 41.0), (-32.0, 40.0)]
    big = [(5.0, -8.0), (10.0, 13.0), (26.0, 14.0), (33.0, -6.0), (34.0, -32.0), (30.0, -55.0), (20.0, -50.0), (9.0, -30.0)]
    big_c = np.array([20.0, -16.0])          # the crystal hangs in the big room

    def put(points):
        return [tuple(np.array(p) - big_c) for p in points]
    ribbon(f, smooth(put(big), passes=2), (3.0,), 10.0, 3.4, "left low room", step=7.2, root=True)
    ribbon(f, smooth(put(outer), passes=3), (6.0, -5.0), 10.4, 5.4, "wall", step=8.6)
    ribbon(f, smooth(put([(-35.0, 2.0), (-18.0, 5.0), (-6.0, 0.0), (-3.0, -18.0), (4.0, -46.0), (-14.0, -34.0), (-32.0, -14.0)]), passes=2), (3.0,), 9.0, 3.0, "right low room", step=7.2)
    ribbon(f, smooth(put([(-36.0, 14.0), (-37.0, 28.0), (-24.0, 32.0), (-9.0, 28.0), (-8.0, 15.0), (-22.0, 13.0)]), passes=2), (3.0,), 9.0, 3.0, "right high room", step=7.2)
    ribbon(f, smooth(put([(9.0, 23.0), (11.0, 32.0), (24.0, 33.0), (35.0, 26.0), (35.0, 20.0), (22.0, 20.0)]), passes=2), (3.0,), 9.0, 3.0, "left high room", step=7.0)

    def pipe(points, r, part, z=0.0, bore=8):
        line = curve(put(points), 3)
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        n = max(2, round(run[-1] / 8.4))
        for i in range(n):
            a, m, b = (np.array([np.interp(run[-1] * (i + q) / n, run, line[:, c]) for c in (0, 1)]) for q in (0.05, 0.5, 0.95))
            d = X * (b - a)[0] + Y * (b - a)[1]
            d = W.unit(d)
            e = np.cross(d, F)
            for k in range(bore):
                t = (k + 0.5) * TAU / bore
                o = e * math.cos(t) + F * math.sin(t)
                f.plate(spot(m[0], m[1], z) + o * r, o, d, (TAU * r / bore * 0.92, 3.2, float(np.linalg.norm(b - a)) * 1.03), part)
    pipe([(2.0, 40.0), (0.0, 62.0), (10.0, 79.0), (32.0, 80.0), (46.0, 64.0), (50.0, 44.0)], 10.0, "arch", z=-4.0)
    for u, v in ((4.0, 84.0), (19.0, 90.0), (34.0, 88.0)):
        pipe([(u, v), (u + 0.12 * (u - 19.0), v + 20.0)], 4.4, "branch", z=-4.0, bore=5)
    pipe([(-31.0, 42.0), (-33.0, 62.0), (-32.0, 86.0)], 8.0, "great vein", z=-4.0, bore=7)
    pipe([(20.0, 42.0), (23.0, 56.0), (27.0, 61.0)], 8.0, "forked pipe", z=13.0, bore=7)
    pipe([(27.0, 61.0), (44.0, 64.0), (66.0, 60.0)], 6.0, "forked pipe", z=13.0, bore=6)
    pipe([(20.0, 62.0), (-8.0, 61.0), (-50.0, 58.0)], 6.0, "forked pipe", z=13.0, bore=6)
    pipe([(-34.0, -30.0), (-40.0, -52.0), (-41.0, -70.0)], 8.0, "low vein", z=-6.0, bore=7)
    return f.finish(13.0, heart=ROOM)


def skin_deep():
    """A block of skin, cut out like a slice of cake: a thin tiled top with a wavy underside, a deep middle, a bottom layer of round fat pockets, and three hairs that start in bulbs far down, lean the same way and stand high above the top. The crystal is in the largest bulb."""
    f = Figure()
    ahead = W.unit(F * 0.90 - Y * 0.42)          # tipped so that the top shows
    up = W.unit(Y - ahead * float(Y @ ahead))
    top, deep, half = 50.0, -46.0, 56.0

    def at(u, v, z):
        return X * u + up * v + ahead * z
    first = True
    s = 9.4
    for i in range(12):
        u = -half + s * (i + 0.5)
        for j in range(5):
            z = 14.0 - s * j
            if any(abs(u - hu) < 6.4 and abs(z - hz) < 5.4 for hu, hz in ((10.0, 6.0), (-30.4, 6.0), (42.2, 4.0))):
                continue
            f.plate(at(u, top, z), up, X, (s * 0.94, 4.0, s * 0.94), "top")
    wave = np.array([(u, top - 11.0 + 3.6 * math.sin(u * 0.30)) for u in np.linspace(-half, half, 300)])

    def band(line, z, wide, thick, part, step=8.0):
        run = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        n = max(2, round(run[-1] / step))
        for i in range(n):
            a, m, b = (np.array([np.interp(run[-1] * (i + q) / n, run, line[:, c]) for c in (0, 1)]) for q in (0.04, 0.5, 0.96))
            d = X * (b - a)[0] + up * (b - a)[1]
            f.plate(at(m[0], m[1], z), np.cross(d / np.linalg.norm(d), ahead), d / np.linalg.norm(d), (wide, thick, float(np.linalg.norm(d)) * 1.02), part)
    band(wave, 14.0, 9.0, 4.0, "wavy line")
    for u in (-half, half):          # the cut edges
        band(np.array([(u, top - 4.0), (u, deep)]), 14.0, 9.0, 4.0, "edge")
        band(np.array([(u, top - 4.0), (u, deep)]), -23.0, 4.0, 4.0, "edge")
    for k in range(9):          # the fat, in round pockets
        c = np.array([-half + 7.0 + 12.4 * k, deep + 7.0 + 7.4 * (k % 2)])
        band(np.array([c + 6.6 * np.array([math.cos(a), math.sin(a)]) for a in np.linspace(0, TAU, 40)]), 13.0, 9.0, 3.0, "fat", step=7.0)
    band(np.array([(-half, deep - 3.4), (half, deep - 3.4)]), 14.0, 9.0, 4.0, "floor")
    band(np.array([(-half, deep - 3.4), (half, deep - 3.4)]), -23.0, 4.0, 4.0, "floor")
    for u in (-half, half):
        for k in range(3):
            f.plate(at(u, deep - 3.4, 4.0 - 9.4 * k), up, ahead, (4.0, 4.0, 8.8), "floor")
    lean = 0.20
    for (u, z, foot, tall) in ((0.0, 6.0, 0.0, 78.0), (-42.0, 6.0, -8.0, 62.0), (31.0, 4.0, -6.0, 66.0)):
        big = u == 0.0
        r = 17.0 if big else 8.0
        ring = np.array([(u + r * math.cos(a), foot + r * 1.05 * math.sin(a)) for a in np.linspace(math.pi / 2 - 0.42, math.pi / 2 - TAU + 0.42, 80)])
        band(ring, z, 11.0, 3.6, "bulb", step=7.0)
        run = foot + r
        hair = [np.array([u + lean * (v - foot), v]) for v in np.arange(run - 1.0, top + tall * 0.72, 8.6)]
        for a, b in zip(hair, hair[1:]):
            d = X * (b - a)[0] + up * (b - a)[1]
            thin = max(2.6, 5.4 - 0.030 * (b[1] - foot))
            f.plate(at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z), ahead, W.unit(d), (thin, thin, 8.2), "hair", root=first and big)
            first = False if big else first
            if b[1] < top - 5.0:          # the sleeve it stands in
                for g in (-1.0, 1.0):
                    f.plate(at((a[0] + b[0]) / 2 + g * 6.8, (a[1] + b[1]) / 2, z), X, W.unit(d), (8.0, 2.6, 8.4), "sleeve")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "HalfFlower": (half_flower, "a flower cut in half: broad petals behind, stamens with loaves of pollen, and one pillar that swells at its foot into a hollow room",
        "Every part has a name, and you once knew all of them. Each element is its own plant."),
    "FourRooms": (four_rooms, "a heart cut open: a thick wall that comes to a blunt point, four rooms inside, and great pipes that arch and fork over the top",
        "Four rooms, no windows, and it has never taken a day off. Each element is its own plant."),
    "SkinDeep": (skin_deep, "a square block with a thin tiled top, a wavy line beneath it, round pockets at the bottom and three leaning hairs that start in bulbs",
        "You are wearing about two square metres of this. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
