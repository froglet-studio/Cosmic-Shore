#!/usr/bin/env python3
"""Weather that stayed: a rainbow between two clouds, a twister, an iceberg with most of it below, a whirlpool and a crescent moon on a cloud (FigureFlora).

    python3 Tools/Build/weather_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string, turned
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def billows(f, balls, part, size=9.6, flat=None, root=False):
    """Balls of cloud run together: only the outside of the heap is laid."""
    first = root
    for j, (c, s) in enumerate(balls):
        n = round(4 * math.pi * s * s / (size * size * 0.98))
        for i in range(n):
            z = 1.0 - 2.0 * (i + 0.5) / n
            g = UP * z + (A * math.cos(i * W.GOLDEN + j) + B * math.sin(i * W.GOLDEN + j)) * math.sqrt(1.0 - z * z)
            p = c + g * s
            if any(float(np.linalg.norm(p - c2)) < s2 * 0.93 for k, (c2, s2) in enumerate(balls) if k != j):
                continue
            if flat is not None and float(p @ UP) < flat:
                p, g = p + UP * (flat - float(p @ UP)), W.unit(g * 0.3 - UP)
            f.plate(p, g, W.unit(np.cross(g, UP + A * 0.013)), (size, 3.4, size), part, root=first)
            first = False


def rainbow():
    """A rainbow: five clean bands in one high arch, its feet in two heaped clouds, and rain falling out of the smaller one."""
    f = Figure()
    low = -62.0
    left = [(A * -98.0 + UP * low, 26.0), (A * -74.0 + UP * (low - 6.0) + B * 12.0, 20.0), (A * -122.0 + UP * (low - 7.0) + B * 6.0, 19.0), (A * -104.0 + UP * (low + 4.0) - B * 22.0, 20.0), (A * -142.0 + UP * (low - 12.0), 13.0), (A * -56.0 + UP * (low - 12.0) + B * 2.0, 13.0), (A * -92.0 + UP * (low - 8.0) + B * 28.0, 16.0)]
    right = [(A * 98.0 + UP * low, 24.0), (A * 122.0 + UP * (low - 5.0) + B * 6.0, 19.0), (A * 76.0 + UP * (low - 7.0) + B * 10.0, 18.0), (A * 104.0 + UP * (low + 2.0) - B * 20.0, 18.0), (A * 141.0 + UP * (low - 12.0), 12.0), (A * 98.0 + UP * (low - 9.0) + B * 24.0, 14.0)]
    billows(f, left, "cloud", flat=low - 20.0, root=True)
    billows(f, right, "cloud", flat=low - 20.0)
    for q in range(5):
        r = 72.0 + q * 11.2
        m = round(math.pi * r / 9.6)
        for i in range(m):
            a0, a1 = math.pi * i / m, math.pi * (i + 1) / m
            p, e = (A * r * math.cos(a) * 1.02 + UP * (low + 4.0 + r * 1.16 * math.sin(a)) + B * (2.0 if q % 2 else -2.0) for a in (a0, a1))
            bar(f, p, e, B, 9.4, 8.0 if q % 2 else 4.6, "bow")
    for i in range(15):          # the rain
        x, z = 82.0 + 10.2 * (i % 5), -12.0 + 14.0 * (i // 5) + 3.0 * math.sin(i * 2.0)
        for s in range(3 + (i * 7) % 3):
            f.plate(A * (x - 2.6 * s) + B * z + UP * (low - 29.0 - 12.2 * s), B, W.unit(UP + A * 0.2), (2.8, 2.2, 9.4), "rain")
    f.c = [c + UP * 6.0 for c in f.c]
    return f.finish(13.0, heart=ROOM)


def twister():
    """A twister: a storm cloud turning overhead, a leaning funnel wound out of three ribbons that narrows to the ground, a skirt of dust at its foot and torn leaves going round it."""
    f = Figure()
    low, high = -118.0, 74.0

    def axis(v):
        return UP * (low + (high - low) * v) + A * (62.0 * max(0.0, 1.0 - v) ** 1.3 * math.cos(v * 4.4) - 6.0) + B * 8.0 * math.sin(v * 5.0) * (1.0 - v)

    def wide(v):
        return 6.0 + 20.0 * v + 46.0 * v ** 3.2
    first = True
    for q in range(3):          # three ribbons, wound the same way, with sky between them
        a, v = q * TAU / 3, 0.0
        while v < 1.0:
            r = wide(v)
            da = 8.8 / r
            rise = 0.0165 + 0.006 * v
            dv = da / TAU * 3 * (rise * 4.4)
            p = axis(v) + (A * math.cos(a) + B * math.sin(a)) * r
            a2, v2 = a + da, v + dv
            e = axis(v2) + (A * math.cos(a2) + B * math.sin(a2)) * wide(v2)
            o = A * math.cos(a) + B * math.sin(a)
            bar(f, p, e, W.unit(o - UP * (0.2 + 0.9 * v ** 2)), 8.0 + 4.6 * v, 2.6, "wind", root=first and v > 0.78)          # it grows from above the crystal, up and down at once: from the ground it took a quarter of an hour
            first = first and v <= 0.78
            a, v = a2, v2
    top = []          # the storm it hangs from: one long heap, dark and level underneath
    for i in range(26):
        a = i * W.GOLDEN
        q = math.sqrt((i + 1.5) / 27.5)
        x, z = 142.0 * q * math.cos(a), 76.0 * q * math.sin(a)
        if math.hypot(x, z) < 34.0:
            continue
        s = 31.0 - 13.0 * q + 5.0 * math.sin(i * 2.3)
        top.append((A * (x - 6.0) + B * z + UP * (high + 10.0 + 15.0 * (1.0 - q)), s))
    billows(f, top, "cloud", size=12.0, flat=high + 3.0)
    dust = []          # the dust at its foot: low, lopsided and torn
    for i in range(11):
        a = i * 2.2
        q = 8.0 + 5.4 * i
        dust.append((axis(0.0) + A * q * 1.25 * math.cos(a) + B * q * 0.7 * math.sin(a) + UP * (1.0 + 5.0 * abs(math.sin(i * 1.9))), 13.0 - 0.45 * i + 2.0 * math.sin(i * 2.7)))
    billows(f, dust, "dust", size=8.4, flat=low - 3.0)
    for i in range(18):          # what it has picked up
        v = 0.16 + 0.70 * i / 17
        a = i * 2.1
        o = A * math.cos(a) + B * math.sin(a)
        f.plate(axis(v) + o * (wide(v) + 4.6), W.unit(o + turned(i) * 0.8), W.unit(B * math.cos(a) - A * math.sin(a) + UP * 0.4), (7.0, 1.8, 11.0), "leaf")
    return f.finish(13.0, heart=ROOM)


def iceberg():
    """An iceberg: one jagged block of ice with a tall leaning peak and a lower one above a square of open sea, and far more of the same block below the water, all flat faces and hard edges, coming to a crooked point; a cave goes in under the water line."""
    f = Figure()
    sea = 30.0
    sides = 7
    turn = [0.0, 0.95, 1.70, 2.75, 3.60, 4.35, 5.40]          # where the edges stand; no two faces are the same width
    #        height, how far out each edge is
    ring = [(118.0, (3, 3, 3, 3, 3, 3, 3), -26.0), (84.0, (19, 15, 17, 24, 20, 13, 16), -24.0), (56.0, (30, 34, 28, 44, 36, 24, 30), -18.0), (30.0, (74, 62, 58, 66, 78, 54, 62), 0.0),
            (4.0, (92, 80, 66, 86, 98, 62, 82), 2.0), (-30.0, (84, 92, 58, 70, 104, 66, 72), 4.0), (-64.0, (60, 70, 62, 48, 74, 58, 50), 10.0), (-96.0, (34, 40, 30, 26, 44, 34, 24), 16.0), (-124.0, (4, 4, 4, 4, 4, 4, 4), 24.0)]

    def corner(g, e):
        y, out, lean = ring[g]
        a = turn[e % sides] + 0.10 * math.sin(g * 2.1 + e)
        return A * (lean + out[e % sides] * math.cos(a)) + B * out[e % sides] * 0.84 * math.sin(a) + UP * y

    def facet(p, q, r, s, first=False):          # one flat face, laid in tiles: p q along the top, r s along the bottom
        h = (np.linalg.norm(p - r) + np.linalg.norm(q - s)) / 2
        rows = max(1, round(h / 10.0))
        for g in range(rows):
            v = (g + 0.5) / rows
            a, b = p + (r - p) * v, q + (s - q) * v
            m = max(1, round(np.linalg.norm(b - a) / 10.4))
            up = W.unit((p + q) / 2 - (r + s) / 2)
            along = W.unit(b - a + 1e-6)
            n = W.unit(np.cross(along, up))
            c0 = (p + q + r + s) / 4
            if float(n @ (c0 - UP * float(c0 @ UP) - A * 4.0)) < 0:
                n = -n
            for i in range(m):
                c = a + (b - a) * (i + 0.5) / m
                if float(c @ B) > 0 and (float(c @ A) - 6.0) ** 2 / 30.0 ** 2 + (float(c @ UP) + 4.0) ** 2 / 25.0 ** 2 < 1.0:
                    continue          # the cave
                f.plate(c, n, W.unit(up - n * float(up @ n)), (min(11.0, np.linalg.norm(b - a) / m * 0.95), 5.0, h / rows * 0.95), "ice", root=(first and g == 0 and i == 0))
    for g in range(len(ring) - 1):
        for e in range(sides):
            facet(corner(g, e), corner(g, e + 1), corner(g + 1, e), corner(g + 1, e + 1), first=(g == 3 and e == 0))
    tip = A * 46.0 + UP * 84.0 - B * 4.0          # the lower peak, standing on the shoulder
    foot = [A * (44.0 + 27.0 * math.cos(a)) + B * (-4.0 + 25.0 * math.sin(a)) + UP * 34.0 for a in (0.3, 1.6, 2.7, 4.0, 5.2)]
    for e in range(5):
        p, q = foot[e], foot[(e + 1) % 5]
        facet(tip + (p - tip) * 0.06, tip + (q - tip) * 0.06, p, q)
    for i in range(-13, 14):          # a square of open sea, in short steep waves
        for k in range(-10, 11):
            x, z = i * 10.6, k * 10.6
            a = math.atan2(z / 0.84, x) % TAU
            e = max((n for n in range(sides) if turn[n] <= a), default=sides - 1)
            w = ((a - turn[e]) % TAU) / ((turn[(e + 1) % sides] - turn[e]) % TAU)
            out = ring[3][1][e] * (1 - w) + ring[3][1][(e + 1) % sides] * w
            if math.hypot(x, z / 0.84) < out + 5.0:
                continue
            h = 4.2 * math.sin(x * 0.075 + z * 0.16) + 2.0 * math.sin(x * 0.17 - z * 0.05)
            f.plate(A * x + B * z + UP * (sea + h), W.unit(UP - (A * 0.075 + B * 0.16) * 4.2 * math.cos(x * 0.075 + z * 0.16)), A, (9.8, 1.8, 9.8), "water")
    return f.finish(13.0, heart=ROOM)


def whirlpool():
    """A whirlpool: a square of sea that dips toward the middle and goes down in a long spiral throat, the water laid in bands that wind the way it turns, and a few sticks and leaves on their way round."""
    f = Figure()
    top = 58.0

    def dip(r):
        return top - 176.0 * math.exp(-(r / 30.0) ** 0.92) if r > 6.0 else top - 140.0
    first = True
    for q in range(8):          # eight bands wind down into it
        a, r = q * TAU / 8, 142.0
        s = 0
        while r > 11.0 and s < 130:
            c = A * r * math.cos(a) + B * r * math.sin(a) + UP * dip(r)
            o = A * math.cos(a) + B * math.sin(a)
            step = 9.6
            fall = (dip(r + 1.0) - dip(r - 1.0)) / 2.0
            pitch = 0.44
            dr = -step * math.sin(pitch) / math.sqrt(1.0 + (fall * math.sin(pitch)) ** 2)
            da = step * math.cos(pitch) / r / math.sqrt(1.0 + (fall * math.sin(pitch)) ** 2)
            r2, a2 = r + dr, a + da
            e = A * r2 * math.cos(a2) + B * r2 * math.sin(a2) + UP * dip(r2)
            wide = TAU * r / 8 * math.sin(pitch)
            n = W.unit(UP - o * fall)
            m = max(1, round(wide / 13.0))
            for g in range(m):          # strands side by side, each a step above or below the next
                w = W.unit(np.cross(n, e - c)) * wide * ((g + 0.5) / m - 0.5)
                h = n * (3.4 * math.sin((g + 0.5) / m * math.pi * 2.0))
                if (s * 5 + g * 3 + q * 2) % 13 == 0 and r > 60.0:
                    continue
                bar(f, c + w + h, e + w + h, W.unit(n + w / wide * 0.9), min(10.4, wide / m * 0.84), 2.6, "water", root=first)
                first = False
            r, a = r2, a2
            s += 1
    for i in range(12):          # foam on the shoulder of it
        a = i * W.GOLDEN
        r = 38.0 + 7.5 * i
        o = A * math.cos(a) + B * math.sin(a)
        f.plate(o * r + UP * (dip(r) + 6.0), W.unit(UP + turned(i) * 0.3), turned(i + 1), (6.0, 5.0, 6.0), "foam")
    return f.finish(13.0, heart=ROOM)


def crescent_moon():
    """A crescent moon sitting on a bank of cloud: a thick curved horn of pale rock pitted with craters, thin at both points, the hollow of it open, and three stars hung from its upper tip on threads."""
    f = Figure()
    mid = UP * 8.0 - A * 6.0
    R = 92.0
    first = True
    pits = [(math.pi * 0.98, 0.35, 15.0), (math.pi * 1.20, -0.45, 12.0), (math.pi * 0.76, -0.25, 11.0), (math.pi * 1.36, 0.45, 9.0), (math.pi * 0.66, 0.55, 8.0), (math.pi * 1.06, -0.75, 9.0)]

    def spot(a, b):          # a round body bent along the bow: a along it, b round it
        v = (a - math.pi * 0.42) / (math.pi * 1.16)
        fat = 27.0 * max(0.0, math.sin(math.pi * v)) ** 0.8
        o = A * math.cos(a) + UP * math.sin(a)
        c = mid + o * (R - fat * 0.92)
        g = o * math.cos(b) + B * math.sin(b)
        return c, fat, g
    m = 46
    for i in range(m):
        a = math.pi * (0.42 + 1.16 * (i + 0.5) / m)
        c, fat, _ = spot(a, 0.0)
        k = max(4, round(TAU * fat / 9.2))
        for j in range(k):
            b = (j + 0.5 * (i % 2)) * TAU / k
            _, _, g = spot(a, b)
            p = c + g * max(1.6, fat)
            sunk = 0.0
            for pa, pb, pr in pits:
                pc, pf_, pg = spot(pa, pb)
                d = float(np.linalg.norm(p - (pc + pg * pf_)))
                if d < pr:
                    sunk = 5.0
                elif d < pr + 5.0:
                    sunk = -2.4
            t = UP * math.cos(a) - A * math.sin(a)
            f.plate(p - g * sunk, g, t, (min(9.0, max(3.6, TAU * fat / k * 0.94)), 3.8, 7.6), "moon", root=first)
            first = False
    low = -92.0
    heap = [(A * x + B * z + UP * (low + y), s) for x, z, y, s in ((-70, 4, 4, 23), (-38, 14, 0, 21), (-100, 0, -3, 17), (-6, 2, -2, 22), (28, 10, -5, 18), (56, 0, -8, 14), (-54, -18, 2, 19), (-20, -18, 0, 18), (14, -16, -4, 16), (-126, 4, -9, 12), (-84, 20, -4, 15), (80, 4, -11, 10))]
    billows(f, heap, "cloud", flat=low - 15.0)
    tip = spot(math.pi * 0.42, 0.0)[0]
    for i, (x, long, s) in enumerate(((0.0, 44.0, 11.0), (26.0, 74.0, 13.0), (52.0, 34.0, 9.0))):          # the stars
        b = tip + A * x
        if i:
            string(f, [tip + A * (x - 26.0), b - UP * 3.0], [2.4, 2.4], 1.0, "thread", step=8.8)
        string(f, [b, b - UP * long], [2.2, 2.2], 1.0, "thread", step=8.8)
        c = b - UP * (long + s * 0.9)
        f.plate(c, B, UP, (s * 0.62, 4.4, s * 0.62), "star")
        for e in range(5):
            o = UP * math.cos(e * TAU / 5) + A * math.sin(e * TAU / 5)
            f.plate(c + o * s * 0.62, B, o, (s * 0.46, 4.0, s * 0.62), "star")
            f.plate(c + o * s * 1.12, B, o, (s * 0.22, 3.6, s * 0.44), "star")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Whirlpool": (whirlpool, "a sheet of sea that dips toward the middle and goes down in a long throat, laid in bands that wind the way it turns",
        "Everything comes round again, a little lower. Each element is its own plant."),
    "CrescentMoon": (crescent_moon, "a thick crescent of pitted pale rock sitting on a bank of cloud, with three stars hung from its upper tip",
        "It is all there. It is only turned a little away. Each element is its own plant."),
    "Rainbow": (rainbow, "five clean bands in one high arch with its feet in two heaped clouds and rain falling out of the smaller one",
        "Every colour it has is the same colour. It is not bothered. Each element is its own plant."),
    "Twister": (twister, "a turning storm cloud, a leaning funnel wound out of ribbons that narrows to the ground, a skirt of dust and torn leaves going round it",
        "Quite calm in the middle. It says so to everybody. Each element is its own plant."),
    "Iceberg": (iceberg, "one jagged block of ice with a tall leaning peak and a lower one above a square of open sea, and far more of it below, flat faces coming to a crooked point, a cave under the water line",
        "You were told about the rest of it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
