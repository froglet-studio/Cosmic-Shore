#!/usr/bin/env python3
"""More whole lives on a wall chart: a butterfly, a dragonfly and a fern, each in a ring of bent arrows."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from lifetimes_figures import Wall
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def butterfly_ages():
    """The ages of a butterfly in a ring: an egg ribbed like a melon on a leaf, a fat ringed caterpillar with stubby legs, a chrysalis hung from a twig, and the butterfly with its four wings open, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((58.0, -34.0, -124.0, 146.0), 28.0)
    c.leaf(at(-40.0, 96.0), 6.0, 84.0, 46.0, "leaf")             # the egg on its leaf
    e0 = at(2.0, 108.0, 9.0)
    for i in range(8):
        t = -1.0 + 2.0 * (i + 0.5) / 8
        r = 15.0 * math.sqrt(1.0 - t * t * 0.86)
        for k in range(16):
            a = math.tau * k / 16
            u = RIGHT * math.cos(a) + N * math.sin(a)
            f.plate(e0 + V * 17.0 * t + u * (r + (2.6 if k % 2 else 0.0)), W.unit(u + V * t), V, (r * 0.36, 3.0, 4.2), "egg")
    way = [at(96.0, 40.0), at(116.0, 26.0), at(108.0, 4.0), at(116.0, -18.0), at(104.0, -36.0)]      # the caterpillar
    for i in range(9):
        q = i / 8 * 4
        j = min(int(q), 3)
        p = way[j] * (1 - q + j) + way[j + 1] * (q - j)
        v = W.unit(way[j + 1] - way[j])
        w = W.unit(np.cross(N, v))
        rr = 12.4 if 0 < i < 8 else 10.4
        shell(f, p, v, w, N, 7.4, rr, rr, 5, 13, "grub", thick=2.8)
        for g in (-1.0, 1.0):
            if i in (1, 2, 4, 5, 6, 8):
                string(f, [p + w * rr * g, p + w * (rr + 8.0) * g], [4.4, 3.4], 0.9, "foot", step=4.6)
        if i == 0:
            for g in (-1.0, 1.0):
                string(f, [p - v * 8.0 + w * 5.0 * g, p - v * 18.0 + w * 11.0 * g], [2.8, 2.0], 0.9, "horn", step=5.0)
    hose(f, [at(-42.0, -66.0), at(0.0, -70.0), at(46.0, -62.0)], 4.4, 3.4, 14, "twig", around=7)      # the chrysalis
    c0 = at(2.0, -106.0)
    for i in range(15):
        q = (i + 0.5) / 15
        r = float(np.interp(q, [0, 0.15, 0.40, 0.62, 0.70, 0.88, 1.0], [3.0, 6.0, 13.0, 17.0, 15.0, 17.0, 8.0]))
        m = max(5, int(math.tau * r / 6.6))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            u = RIGHT * math.cos(a) + N * math.sin(a)
            if i in (4, 6, 8) and k % 2:
                continue                                         # its rings
            f.plate(c0 + V * (34.0 - 68.0 * q) + u * r, u, V, (math.tau * r / m * 0.94, 2.8, 4.2), "case")
    for g in (-1.0, 1.0):
        string(f, [c0 - V * 30.0 + RIGHT * 6.0 * g, c0 - V * 42.0 + RIGHT * 8.0 * g], [4.4, 2.4], 0.8, "case", step=5.0)
    b0 = at(-108.0, 2.0)                                         # the butterfly
    hose(f, [b0 - V * 30.0, b0 - V * 6.0, b0 + V * 16.0], 3.4, 5.4, 11, "body", around=8)
    shell(f, b0 + V * 21.0, V, RIGHT, N, 6.0, 6.0, 6.0, 4, 9, "body", thick=2.6)
    for g in (-1.0, 1.0):
        string(f, [b0 + V * 25.0 + RIGHT * 2.0 * g, b0 + V * 42.0 + RIGHT * 9.0 * g, b0 + V * 53.0 + RIGHT * 16.0 * g], [2.4, 2.2, 4.0], 0.7, "horn", step=5.6)
        for (a0, a1, L, y0) in ((62.0, 4.0, 52.0, 12.0), (-10.0, -66.0, 40.0, -2.0)):
            n = 6
            for k in range(n):
                q = k / (n - 1)
                a = math.radians(a0 + (a1 - a0) * q)
                v = RIGHT * g * math.cos(a) + V * math.sin(a)
                LL = L * (1.0 - 0.18 * math.sin(math.pi * q)) if L > 45.0 else L * (0.86 + 0.14 * math.sin(math.pi * q))
                r = b0 + V * y0 + RIGHT * 5.0 * g
                m = int(LL / 8.0)
                for i in range(m):
                    s = (i + 0.7) / m
                    if m - 2 == i and k in (1, 3):
                        continue                                 # an eye in each wing
                    f.plate(r + v * LL * s + N * 9.0 * s, W.unit(N - v * 0.2), v, (LL * s * math.radians(abs(a1 - a0)) / n * 1.04 + 2.0, 2.6, LL / m * 0.94), "wing")
    lit(f, clear=20.0, far=155.0)
    return f.finish(38.0, heart=8.0)


def dragonfly_ages():
    """The ages of a dragonfly in a ring: eggs in a slit stem under a line of water, a broad six-legged nymph with a hinged jaw, the grown one pulling itself out of the empty skin on a reed, and the dragonfly with its four netted wings out flat, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((58.0, -34.0, -122.0, 146.0), 28.0)
    hose(f, [at(-2.0, 74.0), at(2.0, 102.0), at(0.0, 140.0)], 7.0, 5.0, 15, "stem", around=9)      # the eggs
    for i in range(3):
        for k in range(9):
            f.plate(at(-44.0 + 11.0 * k, 126.0 + 3.0 * math.sin(k * 1.4 + i), -12.0 + 12.0 * i), V, RIGHT, (9.0, 3.0, 9.4), "water")
    for k in range(7):
        y, x = 82.0 + 5.4 * k, 11.0 * (1.0 if k % 2 else -1.0)
        shell(f, at(x, y, 4.0), RIGHT, V, N, 6.4, 3.4, 3.4, 3, 7, "egg", thick=2.2)
    n0, d = at(106.0, 2.0), V                                    # the nymph, from above, head up
    w = RIGHT
    for i in range(16):
        q = (i + 0.5) / 16
        r = float(np.interp(q, [0, 0.16, 0.30, 0.45, 0.68, 0.92, 1.0], [9.0, 13.0, 10.0, 11.0, 16.0, 8.0, 4.0]))
        for k in range(11):
            b = math.pi * (k + 0.5) / 11
            f.plate(n0 + d * (36.0 - 74.0 * q) + w * r * math.cos(b) + N * r * 0.62 * math.sin(b), W.unit(w * math.cos(b) * 0.62 + N * math.sin(b)), d, (math.pi * r / 11 * 0.96, 2.8, 4.2), "nymph")
    for g in (-1.0, 1.0):
        shell(f, n0 + d * 32.0 + w * 10.0 * g + N * 3.0, N, w, d, 5.4, 5.4, 5.4, 3, 8, "eye", thick=2.4)
        string(f, [n0 + d * 38.0 + w * 5.0 * g, n0 + d * 52.0 + w * 9.0 * g, n0 + d * 59.0 + w * 1.6 * g], [4.0, 3.8, 2.6], 0.6, "jaw", step=5.0)
        for y, fwd in ((20.0, 15.0), (10.0, 0.0), (0.0, -18.0)):
            r = n0 + d * y + w * 9.0 * g
            string(f, [r, r + w * 15.0 * g + d * fwd * 0.6 + N * 8.0, r + w * 27.0 * g + d * fwd * 1.5], [4.0, 3.4, 2.4], 0.9, "leg", step=5.4)
        string(f, [n0 - d * 36.0 + w * 2.0 * g, n0 - d * 47.0 + w * 4.0 * g], [3.0, 2.0], 0.9, "nymph", step=5.0)
    hose(f, [at(-14.0, -156.0), at(-10.0, -104.0), at(-14.0, -58.0)], 4.0, 3.0, 19, "reed", around=7)      # coming out
    s0 = at(4.0, -128.0, 6.0)
    for i in range(10):                                          # the skin, open down the back
        q = (i + 0.5) / 10
        r = float(np.interp(q, [0, 0.3, 0.6, 1.0], [5.0, 12.0, 9.0, 9.0]))
        for k in range(12):
            b = math.tau * k / 12
            if k in (0, 1, 11) and q > 0.45:
                continue
            u = RIGHT * math.cos(b) + N * math.sin(b)
            f.plate(s0 + V * (-22.0 + 44.0 * q) + u * r, u, V, (math.tau * r / 12 * 0.9, 2.4, 4.0), "skin")
    for y in (-2.0, 8.0, 18.0):
        string(f, [s0 + V * y - RIGHT * 9.0, s0 + V * (y + 5.0) - RIGHT * 17.0], [3.0, 2.4], 0.9, "skin", step=5.0)
    out = [s0 + V * 6.0 + RIGHT * 5.0, s0 + V * 28.0 + RIGHT * 14.0, s0 + V * 48.0 + RIGHT * 20.0, s0 + V * 60.0 + RIGHT * 17.0]
    hose(f, out, 4.4, 8.4, 13, "newborn", around=9)
    shell(f, out[-1] + V * 7.0, V, RIGHT, N, 7.0, 9.0, 8.0, 5, 11, "newborn", thick=2.6)
    for g in (-1.0, 1.0):                                        # crumpled wings
        r = out[2] + N * 7.0 * g
        for k in range(2):
            string(f, [r - V * 5.0 * k, r + RIGHT * 9.0 - V * (9.0 + 5.0 * k) + N * 4.0 * g, r + RIGHT * 10.0 - V * (24.0 + 5.0 * k) + N * 3.0 * g], [6.0, 7.4, 4.4], 0.4, "wing", step=5.6)
    a0 = at(-108.0, 8.0)                                         # the dragonfly
    hose(f, [a0 - V * 62.0, a0 - V * 30.0, a0 - V * 8.0], 3.4, 3.4, 15, "body", around=7)
    shell(f, a0 + V * 6.0, V, RIGHT, N, 15.0, 9.0, 9.0, 9, 13, "body", thick=2.8)
    for g in (-1.0, 1.0):
        shell(f, a0 + V * 25.0 + RIGHT * 6.0 * g, V, RIGHT, N, 7.4, 7.0, 7.0, 4, 9, "eye", thick=2.4)
        for ang, L in ((17.0, 60.0), (-15.0, 56.0)):
            v = RIGHT * g * math.cos(math.radians(ang)) + V * math.sin(math.radians(ang))
            e = W.unit(np.cross(N, v))
            r = a0 + V * (12.0 if ang > 0 else 1.0) + RIGHT * 8.0 * g
            for row in (-1.0, 0.0, 1.0):
                for k in range(7):
                    q = (k + 0.5) / 7
                    if row == 0.0 and k % 2:
                        continue                                 # a net, with sky in it
                    ww = 6.0 + 2.4 * math.sin(math.pi * q)
                    f.plate(r + v * L * q + e * ww * row, N, v, (5.0, 2.4, L / 7 * 0.94), "wing")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def fern_ages():
    """The ages of a fern in a ring: the back of a frond with its rows of dots, a spore case like a helmet flinging dust, a small heart-shaped green plate with rootlets, and a young fern rising out of such a heart with one frond open and one coiled, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((52.0, -34.0, -124.0, 142.0), 28.0)

    def frond(r, a, L, wide, dots):
        v = RIGHT * math.cos(math.radians(a)) + V * math.sin(math.radians(a))
        n = max(5, int(L / 9.4))
        string(f, [r, r + v * L], [4.0, 2.4], 0.6, "rib", step=6.0)
        for i in range(n):
            q = (i + 0.6) / n
            ln = wide * math.sin(math.pi * (0.16 + 0.82 * q)) ** 0.8
            for g in (-1.0, 1.0):
                u = RIGHT * math.cos(math.radians(a + 66.0 * g)) + V * math.sin(math.radians(a + 66.0 * g))
                p = r + v * L * q
                m = max(1, int(ln / 7.4))
                for k in range(m):
                    f.plate(p + u * (4.0 + ln * (k + 0.5) / m), N, u, (6.4 * (1.0 - 0.4 * (k + 0.5) / m), 2.4, ln / m * 0.93), "leaflet")
                    if dots and k < m - 1:
                        f.plate(p + u * (4.0 + ln * (k + 1.0) / m) + N * 4.0, N, u, (3.8, 3.8, 3.8), "dot")
    frond(at(-52.0, 98.0), 10.0, 104.0, 28.0, True)
    s0 = at(104.0, 6.0)                                          # the spore case
    for k in range(17):                                          # a ring of thick cells, most of the way round
        a = math.radians(-58.0 + 262.0 * k / 16)
        u = RIGHT * math.cos(a) + V * math.sin(a)
        f.plate(s0 + u * 23.0, u, W.unit(np.cross(N, u)), (12.0, 7.4, 6.4), "case")
    for g in (-1.0, 1.0):
        for k in range(16):
            a, r = k * 2.39996, 4.6 * math.sqrt(k + 0.5)
            f.plate(s0 + (RIGHT * math.cos(a) + V * math.sin(a)) * r + N * g * (13.0 - 0.018 * r * r), W.unit(N * g), RIGHT, (6.4, 2.4, 6.4), "case")
    hose(f, [s0 - V * 24.0 - RIGHT * 6.0, s0 - V * 46.0 - RIGHT * 8.0], 4.0, 3.0, 5, "stalk", around=7)
    for k in range(15):
        a = math.radians(-66.0 + 74.0 * ((k * 0.618) % 1.0))
        r = 30.0 + 3.2 * k * 0.8
        shell(f, s0 + (RIGHT * math.cos(a) * 0.72 + V * math.sin(a)) * r + N * 7.0 * math.sin(k * 2.0), N, RIGHT, V, 3.6, 3.6, 3.6, 2, 5, "spore", thick=2.0)

    def heart(o, s):                                             # a heart lying on the wall, notch up
        for i in range(-5, 6):
            for k in range(-5, 7):
                x, y = i * 6.0 * s, k * 6.0 * s
                X, Y = x / (27.0 * s), (y + 2.0 * s) / (27.0 * s)
                if (i == 0 and k >= 1) or (abs(i) == 1 and k >= 3):
                    continue                                     # its notch
                if (X * X + Y * Y - 1.0) ** 3 - X * X * Y ** 3 < 0.0:
                    f.plate(o + RIGHT * x + V * y + N * (0.02 * x * x), W.unit(N - RIGHT * 0.03 * x), V, (5.6 * s, 2.6, 5.6 * s), "heart")
        for k in range(6):
            r = o - V * 14.0 * s + RIGHT * (k - 2.5) * 4.0 * s
            string(f, [r, r - V * 16.0 * s + RIGHT * (k - 2.5) * 2.0, r - V * (28.0 + 4.0 * (k % 2)) * s + RIGHT * (k - 2.5) * 5.0], [2.4, 2.0, 1.6], 0.9, "rootlet", step=5.4)
    heart(at(0.0, -98.0), 1.15)
    y0 = at(-106.0, -40.0)
    heart(y0, 0.72)
    frond(y0 + V * 6.0, 104.0, 84.0, 21.0, False)
    coil = [y0 + V * 6.0 + RIGHT * 4.0]                          # a crozier
    for k in range(5):
        coil.append(y0 + V * (18.0 + 9.0 * k) + RIGHT * (9.0 + 2.6 * k))
    cc = coil[-1] + RIGHT * 11.0
    for k in range(1, 13):
        a = math.pi - math.radians(36.0) * k
        coil.append(cc + (RIGHT * math.cos(a) + V * math.sin(a)) * (11.0 - 0.72 * k))
    hose(f, coil, 3.4, 2.2, 30, "crozier", around=6)
    lit(f, clear=20.0, far=155.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ButterflyAges": (butterfly_ages, "a ring of bent arrows, and between them a ribbed egg, a fat ringed crawler, something hung from a twig, and four open wings",
        "In the third part it was soup. Each element is its own plant."),
    "DragonflyAges": (dragonfly_ages, "a ring of bent arrows, and between them eggs under a line of water, a squat hunter, a skin with someone climbing out, and four netted wings",
        "Three years below, three weeks above. Each element is its own plant."),
    "FernAges": (fern_ages, "a ring of bent arrows, and between them a dotted frond, a helmet flinging dust, a green heart, and a heart with a frond growing out of it",
        "Between one fern and the next there is somebody else. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
