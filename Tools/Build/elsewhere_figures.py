#!/usr/bin/env python3
"""Places small enough to go round: an island with one palm on it, a wave about to break and a volcano with a fire in its crater (FigureFlora).

    python3 Tools/Build/elsewhere_figures.py [Species ...] [--elements]    # draw them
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
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def desert_isle():
    """A desert island: a low hump of sand in rings of small waves, one tall palm leaning right over it with coconuts under the crown, a smaller one behind, and a few stones and shells at the tide line."""
    f = Figure()
    sea = -72.0

    def sand(x, z):
        q = (x / 84.0) ** 2 + (z / 62.0) ** 2
        return sea - 2.0 + 30.0 * max(0.0, 1.0 - q) ** 0.9
    first = True
    for i in range(-10, 11):
        for k in range(-7, 8):
            x, z = i * 8.8, k * 8.8
            if (x / 88.0) ** 2 + (z / 66.0) ** 2 < 1.0:
                n = W.unit(UP + A * (sand(x - 3, z) - sand(x + 3, z)) / 6.0 + B * (sand(x, z - 3) - sand(x, z + 3)) / 6.0)
                f.plate(A * x + B * z + UP * sand(x, z), n, W.unit(A - n * float(A @ n)), (8.6, 4.0, 9.0), "sand", root=first)
                first = False
    for q in range(5):          # the sea, in rings
        for i in range(400):
            m = round(TAU * (82.0 + q * 11.0) / 10.0)
            if i >= m:
                break
            a = (i + 0.5 * (q % 2)) * TAU / m
            rx, rz = 92.0 + q * 11.0, 70.0 + q * 11.0
            if math.sin(a * 3.0 + q * 1.7) > 0.93 and q > 1:
                continue
            o = W.unit(A * math.cos(a) / rx + B * math.sin(a) / rz)
            f.plate(A * rx * math.cos(a) + B * rz * math.sin(a) + UP * (sea - 1.0 + 2.6 * (q % 2)), W.unit(UP + o * (0.34 if q % 2 else -0.34)), W.unit(-A * math.sin(a) * rx + B * math.cos(a) * rz), (9.4, 1.8, 10.0), "water")

    def palm(foot, run, r, fronds, long, nuts):
        P, R = bent(run, [r * 1.35] + [r] * (len(run) - 2) + [r * 0.8], 8.0)
        lathe(f, P, [q * (1.0 + (0.10 if i % 2 else -0.05)) for i, q in enumerate(R)], 6, 2.8, "bark")
        t, d = P[-1], W.unit(P[-1] - P[-2])
        for i in range(fronds):
            o = turned(i, fronds, foot)
            rise = 0.62 if i % 2 else 0.18
            line = string(f, [t + d * 2.0, t + o * long * 0.34 + UP * long * rise * 0.55, t + o * long * 0.72 + UP * long * (rise * 0.55 - 0.16), t + o * long * 0.98 - UP * long * (0.42 - rise * 0.4)], [3.6, 3.2, 2.6, 2.0], 0.8, "frond", step=8.0)
            w = np.cross(o, UP)
            for s in range(1, len(line)):
                g = W.unit(line[s] - line[s - 1])
                leaf = 19.0 * math.sin(math.pi * (0.16 + 0.78 * s / len(line))) + 3.0
                for e in (-1, 1):
                    h = W.unit(w * e + g * 0.55 - UP * 0.42)
                    f.plate(line[s] + h * (leaf / 2 + 1.5), W.unit(np.cross(h, g)), h, (4.6, 1.5, leaf), "frond")
        for i in range(nuts):
            o = turned(i, nuts, 1.0)
            c = t + o * 7.5 - UP * 8.0
            for g in range(8):
                z = 1.0 - 2.0 * (g + 0.5) / 8
                n = UP * z + (A * math.cos(g * W.GOLDEN) + B * math.sin(g * W.GOLDEN)) * math.sqrt(1 - z * z)
                f.plate(c + n * 4.6, n, W.unit(np.cross(n, UP + A * 0.01)), (5.0, 2.6, 5.0), "nut")
    b = A * -46.0 + B * 4.0
    b = b + UP * (sand(-46.0, 4.0) - 2.0)
    palm(0.3, [b, b + UP * 42.0 - A * 9.0, b + UP * 88.0 + A * 6.0, b + UP * 124.0 + A * 44.0], 6.4, 9, 62.0, 4)
    b = A * 34.0 - B * 26.0
    b = b + UP * (sand(34.0, -26.0) - 2.0)
    palm(1.1, [b, b + UP * 24.0 + A * 6.0, b + UP * 50.0 + A * 22.0], 4.6, 7, 40.0, 0)
    for i, (x, z, s) in enumerate(((62.0, 26.0, 9.0), (-66.0, 26.0, 11.0), (52.0, 38.0, 6.0))):
        c = A * x + B * z + UP * (sand(x, z) + s * 0.4)
        for g in range(round(s * 1.8)):
            z1 = 1.0 - 1.3 * (g + 0.5) / round(s * 1.8)
            n = UP * z1 + (A * math.cos(g * W.GOLDEN) + B * math.sin(g * W.GOLDEN)) * math.sqrt(1 - z1 * z1)
            f.plate(c + n * s, n, W.unit(np.cross(n, UP + A * 0.01)), (7.4, 3.4, 7.4), "rock")
    return f.finish(13.0, heart=ROOM)


def breaking_wave():
    """A wave the moment before it breaks: the sea drawn up into a tall ribbed wall, the crest thrown over and curling down in front, a clear way along inside the curl and claws of foam torn off the lip."""
    f = Figure()
    B, A = W.unit(RIGHT * 0.92 + NEAR * 0.40), W.unit(NEAR * 0.92 - RIGHT * 0.40)          # side on, so the curl is what you see

    def face(x, v):          # the sheet at place x along it; v from the trough in front, back and up the wall, over the crest, to the lip
        k = 0.5 + 0.5 * math.cos(max(-1.0, min(1.0, (x - 10.0) / 150.0)) * math.pi)
        tall = 0.52 + 0.48 * k
        way = ((112.0, -72.0), (72.0, -80.0), (26.0, -76.0), (-22.0, -64.0), (-54.0, -30.0), (-62.0, 14.0), (-42.0, 52.0), (-4.0, 76.0), (46.0, 72.0), (82.0, 44.0), (92.0, 12.0))
        s = v * (len(way) - 1) * (0.72 + 0.20 * k)
        i = min(len(way) - 2, int(s))
        g = s - i
        p = [np.array(way[max(0, min(len(way) - 1, i + e))]) for e in (-1, 0, 1, 2)]
        z, y = 0.5 * (2 * p[1] + (p[2] - p[0]) * g + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * g * g + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * g ** 3)
        return A * x + B * z * (0.8 + 0.2 * tall) + UP * (-76.0 + (y + 76.0) * tall)
    n = 19
    root = True
    for i in range(n):
        x = (i - (n - 1) / 2) * 11.4
        line = [face(x, v / 80) for v in range(81)]
        P, _ = bent(line, [1.0] * 81, 9.4)
        for s in range(len(P) - 1):
            m = (P[s] + P[s + 1]) / 2
            t = W.unit(P[s + 1] - P[s])
            nrm = W.unit(np.cross(A, t))
            f.plate(m + nrm * (1.6 if i % 2 else -0.6), W.unit(nrm + A * (0.22 if i % 2 else -0.22)), t, (10.8, 2.6, float(np.linalg.norm(P[s + 1] - P[s])) * 0.95), "water", root=root)
            root = False
        lip, t = P[-1], W.unit(P[-1] - P[-2])
        if abs(x - 10.0) < 104.0:          # claws of foam
            for e in range(3):
                o = W.unit(t * 0.7 + B * (0.9 - 0.5 * e) + A * 0.8 * math.sin(i * 2.3 + e * 2.1) + UP * 0.3 * (1 - e))
                line = string(f, [lip, lip + o * 11.0, lip + o * 18.0 - UP * 8.0 + B * 3.0], [5.0, 3.8, 2.4], 0.7, "foam", step=7.0)
                if (i + e) % 2:
                    f.plate(line[-1] + W.unit(o - UP) * 7.0, W.unit(o + UP), turned(i + e), (4.2, 4.2, 4.2), "foam")
        if i % 2 == 0 and abs(x - 10.0) < 90.0:          # spray blown back off the top
            top = max(P, key=lambda q: float(q @ UP))
            for e in range(2):
                f.plate(top + UP * (6.0 + 7.0 * e) - B * (3.0 + 7.0 * e) + A * 2.0 * math.sin(i + e), W.unit(UP + turned(i + e)), turned(i), (5.0 - e, 5.0 - e, 5.0 - e), "foam")
    return f.finish(13.0, heart=ROOM)


def volcano():
    """A small volcano: a steep cone of ash cut with gullies, one side of the crater broken down, streams of lava running from the gap, stones thrown up and a leaning column of smoke."""
    f = Figure()
    low, high = -98.0, 26.0
    gap = math.atan2(0.86, -0.30)

    def wide(v, a):
        return (30.0 + 92.0 * max(0.0, 1.0 - v) ** 1.65) * (1.0 + 0.06 * math.sin(9.0 * a) * (1.0 - 0.6 * v))

    def rim(a):
        d = abs((a - gap + math.pi) % TAU - math.pi)
        return 1.0 - 0.34 * math.exp(-(d / 0.42) ** 2) + 0.04 * math.sin(5 * a)
    rows = 17
    for g in range(rows):          # the cone
        v = (g + 0.5) / rows
        n = round(TAU * wide(v, 0.0) / 11.0)
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            if v > rim(a):
                continue
            o = A * math.cos(a) + B * math.sin(a)
            slope = (wide(v - 0.03, a) - wide(v + 0.03, a)) / (0.06 * (high - low))
            t = W.unit(UP - o * slope)
            f.plate(o * wide(v, a) + UP * (low + (high - low) * v), W.unit(o + UP * slope), t, (TAU * wide(v, a) / n * 0.94, 4.4, 8.0 * math.sqrt(1 + slope * slope)), "ash", root=(g == 0 and i == 0))
    for g in range(6):          # the crater's inside wall
        v = 0.96 - 0.075 * g
        r = 25.0 - 1.4 * g
        for i in range(16):
            a = (i + 0.5 * (g % 2)) * TAU / 16
            if v > rim(a) - 0.03:
                continue
            o = A * math.cos(a) + B * math.sin(a)
            f.plate(o * r + UP * (low + (high - low) * v), -o, UP, (9.0, 3.0, 8.8), "ash")
    for q in range(5):          # lava out of the gap, dividing as it goes
        a0 = gap + (-0.62, -0.28, 0.0, 0.30, 0.70)[q]
        run = []
        for s in range(15):
            v = rim(gap) + 0.02 - (0.62 + 0.10 * math.sin(q * 2.4)) * s / 14
            a = gap + (a0 - gap) * min(1.0, s / 8.0) + 0.05 * math.sin(s * 0.9 + q)
            run.append((A * math.cos(a) + B * math.sin(a)) * (wide(v, a) + 5.6) + UP * (low + (high - low) * v))
        P, R = bent(run, [6.0] * 13 + [8.0, 9.0], 8.6)
        for s in range(len(P) - 1):
            o = W.unit(P[s] - UP * float(P[s] @ UP))
            bar(f, P[s], P[s + 1], W.unit(o + UP * 0.8), R[s] * 1.3, 5.0, "lava")
    # the smoke: a row of billows that widens as it leans away
    way = [UP * (high + 26.0), UP * (high + 48.0) + A * 6.0, UP * (high + 70.0) + A * 20.0, UP * (high + 90.0) + A * 42.0, UP * (high + 102.0) + A * 72.0]
    for j, c in enumerate(way):
        s = 13.0 + 4.2 * j
        for l in range(3):
            c2 = c + turned(l, 3, j * 0.9) * s * 0.62
            n = round(4 * math.pi * (s * 0.72) ** 2 / 78.0)
            for i in range(n):
                z = 1.0 - 2.0 * (i + 0.5) / n
                g = UP * z + (A * math.cos(i * W.GOLDEN + l) + B * math.sin(i * W.GOLDEN + l)) * math.sqrt(1 - z * z)
                if float(np.linalg.norm(c2 + g * s * 0.72 - c)) < s * 0.62:
                    continue
                f.plate(c2 + g * s * 0.72, g, W.unit(np.cross(g, UP + A * 0.01)), (8.8, 3.0, 8.8), "smoke")
    for i in range(6):          # from the crater up to the smoke
        o = turned(i, 6)
        string(f, [UP * (high - 8.0) + o * 22.0, UP * (high + 8.0) + o * 18.0, UP * (high + 22.0) + o * 13.0], [5.0, 5.6, 6.4], 0.6, "smoke", step=8.0)
    for i in range(9):          # stones on their way up, on threads of cinder
        o = turned(i, 9, 0.2)
        k = 0.8 + 0.4 * math.sin(i * 2.7)
        line = string(f, [UP * (high - 4.0) + o * 27.0, UP * (high + 22.0 * k) + o * 40.0, UP * (high + 32.0 * k) + o * 58.0], [3.0, 2.6, 2.2], 1.0, "lava", step=8.6)
        f.plate(line[-1] + o * 6.0, W.unit(o + UP), turned(i + 2), (7.0, 7.0, 7.0), "ash")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "DesertIsle": (desert_isle, "a hump of sand in rings of small waves with one tall palm leaning over it, coconuts under the crown, and a smaller palm behind",
        "Take one thing with you. No, not that. Each element is its own plant."),
    "BreakingWave": (breaking_wave, "the sea drawn up into a ribbed wall, its crest thrown over and curling down in front with claws of foam, a clear way along inside the curl",
        "It has been about to for ages. Each element is its own plant."),
    "Volcano": (volcano, "a steep cone of ash with one side of its crater broken down, lava running from the gap, stones thrown up and a leaning column of smoke",
        "It is only clearing its throat. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
