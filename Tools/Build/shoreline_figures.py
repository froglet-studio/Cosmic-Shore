#!/usr/bin/env python3
"""Made without hands: a wild honeycomb under a bough, an arch the sea cut and a mermaid's purse caught in the weed (FigureFlora).

    python3 Tools/Build/shoreline_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe, string, turned
from market_figures import bent
from openwork_figures import bar
from wild_figures import ROOM, UP
from wreck_figures import anemone, tufts
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def wild_comb():
    """Wild honeycomb under a bough: three deep tongues of six-sided cells hanging side by side, the middle one longest, room to fly between them, and leaves on the bough."""
    f = Figure()
    high = 74.0
    P, R = bent([A * -118.0 + UP * (high - 4.0), A * -40.0 + UP * (high + 10.0), A * 40.0 + UP * (high + 8.0), A * 124.0 + UP * (high + 26.0)], [11.0, 10.5, 9.0, 5.0], 9.0)
    lathe(f, P, R, 8, 3.4, "bark", root=True)
    for i in range(2, len(P) - 1, 3):
        for e in (0,):
            d = W.unit(UP * 0.8 + B * 0.3 + A * 0.5 * math.sin(i))
            f.plate(P[i] + d * (R[i] + 9.0), W.unit(np.cross(d, A)), d, (9.5, 1.8, 17.0), "leaf")
            f.plate(P[i] + d * (R[i] + 20.5), W.unit(np.cross(d, A)), d, (5.0, 1.8, 9.0), "leaf")
    for e in (-1, 1):          # two side limbs, one for each outer comb
        Q, S = bent([A * -100.0 + UP * (high - 2.0), A * -72.0 + UP * (high + 6.0) + B * e * 26.0, A * -30.0 + UP * (high + 7.0) + B * e * 37.0, A * 34.0 + UP * (high + 7.0) + B * e * 37.0, A * 84.0 + UP * (high + 16.0) + B * e * 44.0], [8.0, 7.6, 7.0, 6.0, 3.0], 8.6)
        lathe(f, Q, S, 6, 3.0, "bark")
        for i in range(9, len(Q) - 2, 3):
            d = W.unit(UP * 0.7 + B * e + A * 0.4)
            f.plate(Q[i] + d * (S[i] + 9.0), W.unit(np.cross(d, A)), d, (9.5, 1.8, 17.0), "leaf")
    s = 9.6          # a cell's side
    step, row = s * math.sqrt(3.0), s * 1.5
    for z, wide, deep, off in ((36.0, 52.0, 104.0, -12.0), (0.0, 78.0, 152.0, 0.0), (-36.0, 60.0, 118.0, 14.0)):
        done = set()
        for j in range(int(deep / row) + 1):
            y = -j * row
            half = wide * math.sqrt(max(0.0, 1.0 - (j * row / deep) ** 2.2))
            for i in range(-9, 10):
                x = (i + 0.5 * (j % 2)) * step
                if abs(x) > half:
                    continue
                c = A * (x + off) + UP * (high - 8.0 + y) + B * z
                for q in range(6):          # six walls, a shared one laid once
                    a = q * TAU / 6
                    g = A * math.cos(a) + UP * math.sin(a)
                    m = c + g * s * 0.866
                    key = tuple(np.round((float(m @ A), float(m @ UP)), 0))
                    if key in done or any((key[0] + dx, key[1] + dy) in done for dx in (-1, 0, 1) for dy in (-1, 0, 1)):
                        continue
                    done.add(key)
                    t = UP * math.cos(a) - A * math.sin(a)
                    f.plate(m, g, t, (13.0, 1.9, s * 0.90), "comb")
                if (i * 5 + j * 3) % 7 in (0, 1) and j < 6:          # a capped cell
                    f.plate(c + B * 5.6, B, UP, (s * 1.25, 1.8, s * 1.25), "honey")
    return f.finish(13.0, heart=ROOM)


def sea_arch():
    """An arch the sea cut: two legs of layered rock, one thick and one thin, joined overhead, grass on the top, kelp hanging in the way through and anemones round the feet."""
    f = Figure()
    way = [A * -72.0 - UP * 84.0, A * -76.0 - UP * 40.0, A * -66.0 + UP * 8.0, A * -34.0 + UP * 50.0, A * 14.0 + UP * 62.0, A * 58.0 + UP * 40.0, A * 78.0 - UP * 6.0, A * 80.0 - UP * 50.0, A * 86.0 - UP * 84.0]
    P, R = bent(way, [44.0, 36.0, 30.0, 27.0, 22.0, 22.0, 20.0, 20.0, 27.0], 9.0)
    for k in range(len(P)):
        d = W.unit(P[min(k + 1, len(P) - 1)] - P[max(k - 1, 0)])
        g0 = W.unit(np.cross(B, d))
        y = float(P[k] @ UP)
        r = R[k] * (1.0 + 0.10 * math.sin(k * 1.9) + (0.10 if k % 3 == 0 else 0.0))
        n = max(8, round(TAU * r / 10.2))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) * TAU / n
            g = g0 * math.cos(a) + B * math.sin(a)
            q = r * (1.0 + 0.09 * math.sin(i * 2.3 + k * 1.1))
            f.plate(P[k] + g * q, W.unit(g + UP * 0.12 * math.sin(k * 2.0 + i)), d, (TAU * q / n * 0.93, 5.0, 8.4), "rock", root=(k == 0 and i == 0))
    for k in range(5, len(P) - 4):          # grass along the top, kelp under it
        d = W.unit(P[k + 1] - P[k - 1])
        g = W.unit(np.cross(B, d))
        g = g if float(g @ UP) > 0 else -g
        if float(g @ UP) < 0.45:
            continue
        for e in (-1, 0, 1):
            b = P[k] + W.unit(g + B * e * 0.6) * (R[k] + 5.0)
            for s in range(3):
                o = W.unit(UP + turned(s, 3, k + e) * 0.5)
                f.plate(b + o * 8.0, W.unit(np.cross(o, turned(k + s))), o, (4.2, 1.6, 15.0), "grass")
        if k % 2 == 0:
            for e in (-1, 1):
                b = P[k] - g * (R[k] + 4.0) + B * e * 12.0
                long = 34.0 + 22.0 * math.sin(k * 1.7 + e)
                line = string(f, [b, b - UP * long * 0.5 + A * 4.0, b - UP * long + A * 13.0], [4.4, 5.6, 3.6], 0.3, "kelp", step=8.6)
                for s in range(1, len(line) - 1, 2):
                    o = W.unit(A * (1 if s % 4 == 1 else -1) - UP * 0.5)
                    f.plate(line[s] + o * 8.0, B, o, (6.0, 1.6, 12.0), "kelp")
    low = -86.0
    for i in range(-15, 16):          # the sea bed it stands on
        for k in range(-6, 7):
            if (i / 15.4) ** 2 + (k / 6.4) ** 2 < 1.0:
                f.plate(A * i * 9.4 + B * k * 9.4 + UP * (low + 2.2 * math.sin(i * 0.8 + k * 0.6)), W.unit(UP + turned(i * 3 + k) * 0.06), A, (8.8, 3.2, 8.8), "sand")
    for i, (x, z, s) in enumerate(((-18.0, 26.0, 26.0), (28.0, -22.0, 22.0), (46.0, 34.0, 28.0), (-26.0, -34.0, 24.0))):
        anemone(f, A * x + B * z + UP * (low + 3.0), UP, s, i)
    return f.finish(13.0, heart=ROOM)


def mermaids_purse():
    """A mermaid's purse: a skate's egg case, a plump square pillow with a long curling horn at each corner, split open down the middle, caught by its horns on two stems of weed."""
    f = Figure()
    X, Y, Z = 52.0, 66.0, 34.0
    n, m = 14, 17

    def at(s, t, e):          # a pillow: fat in the middle, pinched at the rim, waisted along the sides
        x = s * X * (1.0 - 0.13 * (1.0 - t * t))
        y = t * Y * (1.0 - 0.10 * (1.0 - s * s))
        z = e * Z * ((1.0 - s ** 4) * (1.0 - t ** 4)) ** 0.62
        return A * x + UP * y + B * z
    for e in (-1, 1):
        for i in range(n):
            for j in range(m):
                s, t = -1 + 2 * (i + 0.5) / n, -1 + 2 * (j + 0.5) / m
                if (s * 1.75 - 0.20 * math.sin(t * 7.0)) ** 2 + (t * 1.15) ** 2 < (0.66 if e > 0 else 0.40):
                    continue          # the split it left by
                c = at(s, t, e)
                u, v = at(s + 0.02, t, e) - at(s - 0.02, t, e), at(s, t + 0.02, e) - at(s, t - 0.02, e)
                g = W.unit(np.cross(u, v)) * 1.0
                if float(g @ B) * e < 0:
                    g = -g
                lu, lv = float(np.linalg.norm(at(s + 1 / n, t, e) - at(s - 1 / n, t, e))), float(np.linalg.norm(at(s, t + 1 / m, e) - at(s, t - 1 / m, e)))
                f.plate(c, g, W.unit(v), (min(lu, 11.5) * 0.93, 2.8, min(lv, 11.5) * 0.93), "case", root=(e < 0 and i == 0 and j == 0))
    for q in range(56):          # a hard keel round the rim
        a = (q + 0.5) * TAU / 56
        ca, sa = math.cos(a), math.sin(a)
        k = max(abs(ca), abs(sa))
        s, t = ca / k, sa / k
        a2 = (q + 1.5) * TAU / 56
        k2 = max(abs(math.cos(a2)), abs(math.sin(a2)))
        bar(f, at(s, t, 0) * 1.03, at(math.cos(a2) / k2, math.sin(a2) / k2, 0) * 1.03, B, 7.0, 5.0, "rim")
    for sx in (-1, 1):          # the four horns
        for sy in (-1, 1):
            c = A * sx * X + UP * sy * Y
            if sy > 0:
                run = [c, c + UP * 24.0 + A * sx * 2.0, c + UP * 52.0 - A * sx * 6.0, c + UP * 68.0 - A * sx * 24.0, c + UP * 58.0 - A * sx * 38.0]
            else:
                run = [c, c - UP * 22.0 + A * sx * 6.0, c - UP * 44.0 + A * sx * 20.0, c - UP * 50.0 + A * sx * 42.0, c - UP * 34.0 + A * sx * 52.0, c - UP * 20.0 + A * sx * 42.0]
            P, R = bent(run, [9.0] + [6.8, 5.4, 4.2, 3.0, 2.6][:len(run) - 1], 7.6)
            lathe(f, P, [r * 0.8 for r in R], 5, 2.6, "horn")
    for i in range(12):          # inside: the egg's yolk is gone, a little weed has moved in
        s = turned(i) * 14.0
        f.plate(-UP * 44.0 + s - B * 4.0 + UP * 3.0 * (i % 3), W.unit(turned(i + 3)), UP, (4.6, 1.8, 16.0), "weed")
    for e in (-1, 1):          # two stems of weed that hold it
        b = A * e * 100.0 - UP * 132.0 - B * 10.0
        line = string(f, [b, b + UP * 62.0 + A * e * 6.0, b + UP * 130.0 - A * e * 4.0, b + UP * 206.0 + A * e * 10.0], [7.0, 7.0, 6.0, 3.6], 0.5, "weed", step=8.8)
        for s in range(2, len(line), 2):
            for g in (-1, 1):
                o = W.unit(A * g + UP * 0.8 + B * 0.4 * math.sin(s))
                f.plate(line[s] + o * 10.0, B, o, (7.4, 1.8, 15.0), "weed")
                f.plate(line[s] + o * 21.0, B, o, (4.6, 1.8, 8.0), "weed")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "WildComb": (wild_comb, "three deep tongues of honeycomb hanging side by side under a leafy bough, some cells capped, a way through between them",
        "Nobody measured. It came out even. Each element is its own plant."),
    "SeaArch": (sea_arch, "an arch of layered rock, one leg thick and one thin, grass on top, kelp hanging in the way through and anemones round the feet",
        "The sea has been knocking for a long time, and someone let it in. Each element is its own plant."),
    "MermaidsPurse": (mermaids_purse, "a skate's egg case, a plump square pillow with a curling horn at each corner, split open down the middle and caught between two stems of weed",
        "Four strings, one door, already spent. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
