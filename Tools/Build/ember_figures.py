#!/usr/bin/env python3
"""Two things that come up overnight: a pair of fly agarics and a geyser going off (FigureFlora).

    python3 Tools/Build/ember_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from weather_figures import billows
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def turf(f, x0, z0, rx, rz, y, part="turf", bump=2.0):
    """A round of ground in flat tiles, with a little rise and fall."""
    for i in range(-int(rx / 9.0) - 1, int(rx / 9.0) + 2):
        for k in range(-int(rz / 9.0) - 1, int(rz / 9.0) + 2):
            x, z = i * 9.0, k * 9.0
            if (x / rx) ** 2 + (z / rz) ** 2 < 1.0:
                f.plate(A * (x0 + x) + B * (z0 + z) + UP * (y + bump * math.sin(x * 0.07 + 1.0) * math.cos(z * 0.08)), W.unit(UP + turned(i * 3 + k) * 0.07), A, (8.4, 3.2, 8.4), part)


def fly_agaric():
    """Two fly agarics, the spotted toadstool of every old story: a tall one with a broad domed cap scattered with raised white patches, thin gills under it, a hanging skirt on the stem and a ringed bulb at the foot, and a young one still shut like an egg."""
    f = Figure()
    low = -104.0

    def toadstool(x, z, tall, cap, open_, stem, spots, root):
        foot = A * x + B * z + UP * low
        lean = A * 5.0 * (1 if x < 0 else -1)
        top = foot + UP * tall + lean
        P, R = bent([foot, foot + UP * 12.0, foot + UP * 24.0, foot + UP * tall * 0.55 + lean * 0.4, top], [stem * 1.35, stem * 1.7, stem * 1.1, stem * 0.92, stem * 0.84], 8.6)
        lathe(f, P, R, max(6, round(stem * 0.72)), 3.2, "stem", root=root)
        for g in range(3):          # the rings of scale on the bulb
            y = 8.0 + 8.0 * g
            n = round(TAU * stem * 1.85 / 8.0)
            for i in range(n):
                o = turned(i, n, g * 0.4)
                f.plate(foot + UP * y + o * (stem * (1.85 - 0.22 * g) + 2.0), W.unit(o - UP * 0.7), W.unit(np.cross(o, UP)), (5.0, 2.4, 7.4), "scale")
        if open_:
            y = tall * 0.68          # the skirt
            for g in range(2):
                r = stem * (1.0 + 0.62 * g) + 2.5
                n = round(TAU * r / 7.6)
                for i in range(n):
                    o = turned(i, n, g * 0.3)
                    f.plate(foot + lean * 0.6 + UP * (y - 8.2 * g + 1.8 * math.sin(i * 2.6)) + o * r, W.unit(o + UP * 0.7), W.unit(np.cross(o, UP)), (9.4, 1.8, 7.2), "skirt")
        rows = max(8, round(cap * 1.35 / 9.4))
        deep = 0.62 if open_ else 1.05
        for g in range(rows):          # the cap
            th = (g + 0.5) / rows * (1.62 if open_ else 2.72)
            r = cap * math.sin(th)
            y = cap * deep * math.cos(th)
            n = max(5, round(TAU * r / 9.6))
            for i in range(n):
                a = (i + 0.5 * (g % 2)) * TAU / n
                o = A * math.cos(a) + B * math.sin(a)
                nrm = W.unit(o * math.sin(th) * deep + UP * math.cos(th))
                f.plate(top + UP * (y - 2.0) + o * r, nrm, W.unit(np.cross(nrm, np.cross(o, UP))), (TAU * r / n * 0.95, 3.6, 9.2), "cap")
        for i in range(spots):          # the patches: raised, uneven, thinner toward the rim
            q = (i + 0.6) / spots
            th = math.acos(1.0 - q * 1.02) if open_ else math.acos(1.0 - q * 1.15)
            a = i * W.GOLDEN + 0.4
            o = A * math.cos(a) + B * math.sin(a)
            nrm = W.unit(o * math.sin(th) * deep + UP * math.cos(th))
            s = 7.6 + 2.8 * math.sin(i * 2.3)
            c = top + UP * (cap * deep * math.cos(th) - 2.0) + o * cap * math.sin(th)
            f.plate(c + nrm * 5.4, nrm, W.unit(np.cross(nrm, turned(i))), (s, 6.0, s * 0.92), "spot")
        if open_:
            for i in range(24):          # gills
                o = turned(i, 24)
                for q in range(5):
                    r = cap * (0.27 + 0.158 * q)
                    f.plate(top + o * r + UP * (cap * 0.02 - 2.0 + 2.4 * (1 - q)), np.cross(o, UP), o, (8.0 - 1.1 * q, 1.7, cap * 0.148), "gill")
    toadstool(-30.0, -4.0, 142.0, 74.0, True, 13.0, 30, True)
    toadstool(66.0, 18.0, 46.0, 27.0, False, 9.0, 15, False)
    turf(f, 12.0, 4.0, 100.0, 56.0, low - 3.0)
    for i in range(20):          # grass and fallen leaves
        a = i * W.GOLDEN
        q = math.sqrt((i + 1.0) / 21)
        p = A * (12.0 + 88.0 * q * math.cos(a)) + B * (4.0 + 48.0 * q * math.sin(a)) + UP * low
        for e in range(2):
            o = W.unit(UP + turned(e, 2, i) * 0.4)
            f.plate(p + o * 7.0, W.unit(np.cross(o, turned(i))), o, (3.8, 1.5, 15.0), "grass")
    return f.finish(13.0, heart=ROOM)


def geyser():
    """A geyser: a low cone of crusted stone on bare cracked ground beside a still pool, hot water thrown straight up from the throat of it in a tall ragged jet, and a bank of steam blown to one side."""
    f = Figure()
    low = -104.0
    first = True
    for i in range(-13, 14):          # bare broken ground, crusted white, with cracks across it
        for k in range(-9, 10):
            x, z = i * 9.2 + 2.0 * math.sin(k * 1.9), k * 9.2 + 2.0 * math.sin(i * 1.4)
            q = math.hypot(x / 118.0, z / 80.0) + 0.08 * math.sin(3 * math.atan2(z, x) + 1.0)
            d = math.hypot(x, z)
            if q > 1.0 or d < 24.0 or (abs(math.sin(x * 0.035 + z * 0.05)) < 0.10 and d > 44.0):
                continue
            pool = math.hypot(x - 60.0, (z - 30.0) * 1.3) < 25.0
            h = 22.0 * math.exp(-(d / 46.0) ** 2) + 3.4 * math.sin(i * 2.3 + k * 1.7)
            f.plate(A * x + B * z + UP * (low + (1.0 if pool else 5.0 + h)), UP if pool else W.unit(UP + turned(i * 5 + k * 3) * 0.20 + (A * x + B * z) / max(d, 1.0) * 0.4 * math.exp(-(d / 46.0) ** 2)), A, (8.8, 1.8 if pool else 5.0, 8.8), "water" if pool else "stone", root=first)
            first = False
    for g in range(6):          # the cone
        r = 34.0 - 3.9 * g
        n = round(TAU * r / 9.0)
        for i in range(n):
            o = turned(i, n, 0.5 * (g % 2))
            f.plate(o * (r + 1.5 * math.sin(i * 2.3 + g)) + UP * (low + 22.0 + 6.2 * g), W.unit(o + UP * 0.45), W.unit(UP - o * 0.45), (8.4, 4.4, 8.6), "stone")
    mouth = low + 53.0
    for q in range(3):          # the column and the fall
        n = (8, 8, 9)[q]
        for i in range(n):
            o = turned(i, n, 0.35 * q)
            rise = (168.0, 140.0, 104.0)[q] * (0.86 + 0.14 * math.sin(i * 2.2))
            reach = (12.0, 26.0, 38.0)[q] * (1.0 + 0.3 * math.sin(i * 1.7))
            m = 30
            pts = []
            for s in range(m + 1):
                v = s / m * (0.98, 1.22 + 0.10 * math.sin(i * 3.1), 1.36 + 0.14 * math.sin(i * 2.6))[q]
                h = rise * (1.0 - (1.0 - min(v, 2.0)) ** 2)
                pts.append(UP * (mouth - 6.0 + h) + o * (4.0 + 2.6 * q + reach * max(0.0, v - 0.30) ** 1.35))
            P, _ = bent(pts, [1.0] * (m + 1), 8.6)
            for s in range(len(P) - 1):
                v = s / len(P)
                if q and v > 0.62 and (s + i) % 3 == 0:
                    bar(f, P[s], P[s + 1], o, 3.0, 3.0, "water", fill=0.40)
                    continue
                bar(f, P[s], P[s + 1], W.unit(o + UP * 0.02), 5.6 - 2.2 * v, 2.2, "water")
    billows(f, [(UP * (mouth + y) + A * x + B * z, s) for x, y, z, s in ((8, 150, 0, 15), (24, 164, 6, 19), (28, 142, -6, 14), (48, 168, 0, 22), (54, 146, 8, 15), (76, 160, -4, 19), (98, 168, 4, 15), (116, 160, 0, 10), (4, 170, -4, 13))], "steam", size=9.4)
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "FlyAgaric": (fly_agaric, "the spotted toadstool of the old stories, a broad cap scattered with raised patches, thin gills, a skirt on the stem and a ringed bulb, with a young one shut like an egg beside it",
        "Somebody lives in it. Everybody says so. Each element is its own plant."),
    "Geyser": (geyser, "a crusted cone on cracked bare ground, a tall ragged jet of water thrown straight up from its throat and a bank of steam blown to one side",
        "Every sixty-three minutes, give or take the sixty-three minutes. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
