#!/usr/bin/env python3
"""The golden spiral in its squares, two pyramids passed through each other and a saddle (FigureFlora).

    python3 Tools/Build/measure_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def golden_spiral():
    """The golden spiral: a long rectangle cut into a square and a smaller rectangle, that one cut the same way, and again, and again, with one curling line drawn through all the squares toward the corner where they would end. The crystal is in the first square."""
    f = Figure()
    F = W.unit(NEAR * 0.98 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    if float(Y @ UP) < 0:
        Y = -Y
    g = (1 + math.sqrt(5)) / 2
    wide, tall = 178.0, 178.0 / g
    x0, y0, x1, y1 = 0.0, 0.0, wide, tall
    corners, lines, arcs = [], [((0, 0), (wide, 0)), ((wide, 0), (wide, tall)), ((wide, tall), (0, tall)), ((0, tall), (0, 0))], []
    for k in range(6):
        w, h = x1 - x0, y1 - y0
        q = k % 4
        if q == 0:
            arcs.append(((x0 + h, y0), h, math.pi, math.pi / 2)); x0 += h; lines.append(((x0, y0), (x0, y1)))
        elif q == 1:
            arcs.append(((x0, y1 - w), w, math.pi / 2, 0.0)); y1 -= w; lines.append(((x0, y1), (x1, y1)))
        elif q == 2:
            arcs.append(((x1 - h, y1), h, 0.0, -math.pi / 2)); x1 -= h; lines.append(((x1, y0), (x1, y1)))
        else:
            arcs.append(((x1, y0 + w), w, -math.pi / 2, -math.pi)); y0 += w; lines.append(((x0, y0), (x1, y0)))
    eye = np.array([wide / 2, tall / 2])

    def at(p, h=0.0):
        return X * (p[0] - eye[0]) + Y * (p[1] - eye[1]) + F * h
    fine = []
    for c, r, a, b in arcs:
        fine += [at((c[0] + r * math.cos(v), c[1] + r * math.sin(v)), 7.0) for v in np.linspace(a, b, 120)]
    n = len(fine)
    first = True
    run, last = 0.0, fine[0]
    total = sum(float(np.linalg.norm(fine[i + 1] - fine[i])) for i in range(n - 1))
    m = round(total / 8.6)
    ends = np.concatenate([[0.0], np.cumsum([float(np.linalg.norm(fine[i + 1] - fine[i])) for i in range(n - 1)])])
    for i in range(m):          # the curl, thick at the open end
        p, q = (fine[min(n - 1, int(np.searchsorted(ends, total * (i + e) / m)))] for e in (0.06, 0.94))
        if float(np.linalg.norm(q - p)) < 1.0:
            continue
        f.plate((p + q) / 2, F, W.unit(q - p), (8.4 - 4.0 * i / m, 6.0, float(np.linalg.norm(q - p))), "curl")
    for j, (a, b) in enumerate(lines[:7]):          # and the squares behind it
        p, q = at(a, -1.5), at(b, -1.5)
        long = float(np.linalg.norm(q - p))
        e = (q - p) / long
        k = max(1, round(long / 8.8))
        for i in range(k):
            f.plate(p + e * long * (i + 0.5) / k, F, e, (3.4, 3.4, long / k * 0.95), "square", root=(j == 4 and i == k // 2))
    return f.finish(13.0, heart=ROOM)


def star_of_two():
    """Two three-sided pyramids the same size, one standing and one on its head, passed right through each other so that eight points stick out, one with its points hatched across and the other drawn only in its edges, the crystal in the middle."""
    f = Figure()
    # stand it on one point with a face toward you
    up = W.unit(UP * 0.97 + B * 0.24)
    x = W.unit(A - up * float(A @ up))
    z = np.cross(x, up)
    r = 92.0
    for sign in (1.0, -1.0):
        top = up * r * sign
        feet = [(-up * r / 3 + (x * math.cos(a) + z * math.sin(a)) * r * math.sqrt(8) / 3) * sign for a in (math.pi / 2 + k * TAU / 3 for k in range(3))]
        pts = [top] + feet
        for i in range(4):
            for j in range(i):
                p, q = pts[i], pts[j]
                e = W.unit(q - p)
                mid = W.unit(p + q)
                long = float(np.linalg.norm(q - p))
                n = 2 * round(long / 9.4 / 2) + 1
                for k in range(n):
                    f.plate(p + (q - p) * (k + 0.5) / n, mid, e, (6.4, 6.4, long / n * 0.95), "standing" if sign > 0 else "turned", root=(i == 1 and j == 0 and k == n // 2 and sign > 0))
    # the standing one has its four points hatched across, the other is left open
    pts = [up * r] + [-up * r / 3 + (x * math.cos(a) + z * math.sin(a)) * r * math.sqrt(8) / 3 for a in (math.pi / 2 + k * TAU / 3 for k in range(3))]
    for i in range(4):
        rest = [(pts[i] + pts[j]) / 2 for j in range(4) if j != i]
        for j in range(3):
            a, b = rest[j], rest[(j + 1) % 3]
            nrm = W.unit(np.cross(a - pts[i], b - pts[i]))
            nrm = nrm if float(nrm @ (a + b + pts[i])) > 0 else -nrm
            e = W.unit(b - a)
            for v in (0.34, 0.52, 0.70, 0.88):
                p, q = pts[i] + (a - pts[i]) * v, pts[i] + (b - pts[i]) * v
                long = float(np.linalg.norm(q - p)) - 11.0
                n = max(1, round(long / 9.4))
                for k in range(n):
                    f.plate((p + q) / 2 + e * long * ((k + 0.5) / n - 0.5) - nrm * 1.0, nrm, e, (4.4, 3.0, long / n * 0.96), "skin")
    return f.finish(13.0, heart=ROOM)


def saddle():
    """A saddle: a round net of lines that curves up before and behind and down on both sides at once, so that its middle is a valley one way and a ridge the other, with the crystal sitting on it."""
    f = Figure()
    big = 88.0
    up = W.unit(UP * 0.95 + B * 0.31)
    x = W.unit(A * 0.86 + B * 0.5 - up * float((A * 0.86 + B * 0.5) @ up))
    z = np.cross(x, up)

    def at(u, v):
        return x * u + z * v + up * ((u * u - v * v) / 150.0 - 17.0)
    m = round(TAU * big / 8.6)
    for i in range(m):          # its round edge
        a = i * TAU / m
        p, q = at(big * math.cos(a - 0.045), big * math.sin(a - 0.045)), at(big * math.cos(a + 0.045), big * math.sin(a + 0.045))
        u, v = big * math.cos(a), big * math.sin(a)
        nrm = W.unit(up - x * u / 75.0 + z * v / 75.0)
        f.plate(at(u, v), nrm, W.unit(q - p), (6.0, 5.4, TAU / m * float(np.linalg.norm(q - p)) / 0.09 * 0.97), "edge")
    first = True
    for k in range(-4, 5):
        c = k * big / 4.5
        half = math.sqrt(big * big - c * c) - 3.6
        for way in (0, 1):
            n = 2 * round(half / 9.0) + (1 if way else 0)
            for i in range(n):
                a, b = -half + 2 * half * (i + 0.04) / n, -half + 2 * half * (i + 0.96) / n
                p, q = (at(a, c), at(b, c)) if way == 0 else (at(c, a), at(c, b))
                m = (a + b) / 2
                u, v = (m, c) if way == 0 else (c, m)
                nrm = W.unit(up - x * u / 75.0 + z * v / 75.0)
                f.plate((p + q) / 2 + nrm * (1.6 if way else -1.6), nrm, W.unit(q - p), (4.0, 3.0, float(np.linalg.norm(q - p))), "along" if way == 0 else "across", root=(first and k == 0))
                first = first and k != 0
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "GoldenSpiral": (golden_spiral, "a long rectangle cut into a square and a smaller rectangle, and that one again and again, with one line curling through them all",
        "It never arrives. It is very beautiful about it. Each element is its own plant."),
    "StarOfTwo": (star_of_two, "two three-sided pyramids passed through each other, one standing with its points hatched across and one on its head in bare edges",
        "Neither of them will move first. Each element is its own plant."),
    "Saddle": (saddle, "a round net bent up before and behind and down on both sides at once",
        "Whichever way you leave, it is the wrong slope. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
