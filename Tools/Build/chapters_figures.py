#!/usr/bin/env python3
"""Three more whole lives in a ring of bent arrows: a salmon, a mushroom and a ladybird."""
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


def salmon_ages():
    """The ages of a salmon in a ring: a heap of eggs in gravel with an eye in each, a hatchling with the yolk still slung under it, a slim young fish with bars on its side, and the old one come home with a hump and a hooked jaw, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((56.0, -36.0, -124.0, 144.0), 26.0)

    def fish(o, s, L, high, part, hook=0.0, bars=False):
        """o its middle, s the side it swims to, L its length, high its half height."""
        d = RIGHT * s
        e0 = o + d * L * 0.36 + V * high * 0.24
        def gone(p):
            if math.hypot(float((p - e0) @ d), float((p - e0) @ V)) < max(3.4, high * 0.24):
                return True
            q = float((p - o) @ d) / L
            return bars and -0.30 < q < 0.24 and int((q + 0.30) * 22.0) % 3 == 1 and abs(float((p - o) @ V)) < high * 0.6
        hs = [high * k for k in (0.24, 0.40, 0.80, 1.0, 0.92, 0.66, 0.30)]
        ws = [h * 0.56 for h in hs]
        way = [o + d * L * q + V * (hook * high * 0.34 * math.exp(-((q - 0.14) / 0.14) ** 2)) for q in (-0.44, -0.32, -0.12, 0.06, 0.22, 0.36, 0.47)]
        body(f, way, hs, ws, max(9, int(L / 5.4)), 15, part, skip=gone, thick=2.8)
        for g in (-1.0, 1.0):                                    # its tail
            for k in range(3):
                v = W.unit(-d + V * g * (0.36 + 0.42 * k))
                for i in range(3):
                    f.plate(o - d * L * 0.44 + v * high * (0.26 + 0.44 * i), N, v, (high * (0.20 + 0.11 * i), 2.6, high * 0.42), "tail")
        for q, up, n in ((0.02, 1.0, 4), (-0.22, -1.0, 2), (0.02, -1.0, 2)):      # its fins
            for k in range(n):
                r = o + d * (L * q - 5.4 * k) + V * up * high * (0.98 if up > 0 else 0.86)
                v = W.unit(V * up - d * 0.7)
                f.plate(r + v * high * 0.26, N, v, (5.0, 2.4, high * (0.62 - 0.08 * k)), "fin")
        if hook:                                                 # the hooked jaws
            m = o + d * L * 0.46
            string(f, [m + V * 5.0, m + d * 13.0 + V * 5.0, m + d * 21.0 - V * 1.0, m + d * 20.0 - V * 8.0], [7.0, 6.0, 4.6, 3.0], 0.8, "jaw", step=5.0)
            string(f, [m - V * 7.0, m + d * 9.0 - V * 11.0, m + d * 14.0 - V * 5.0], [6.4, 5.4, 3.0], 0.8, "jaw", step=5.0)
    for k, (x, y, r) in enumerate(((-25.0, 96.0, 12.0), (0.0, 94.0, 12.6), (25.0, 96.0, 12.0), (-12.0, 116.0, 12.0), (13.0, 116.0, 12.0))):
        e = at(x, y, 5.0)                                        # the eggs, an eye in each
        shell(f, e, N, RIGHT, V, r, r, r, 8, 15, "egg", thick=2.6, skip=lambda p, e=e: float((p - e) @ N) > 0 and math.hypot(float((p - e) @ RIGHT) - 3.0, float((p - e) @ V) - 2.0) < 4.4)
    for k in range(13):
        a = k * 2.39996
        x = -48.0 + 8.0 * k
        shell(f, at(x, 78.0 - 4.0 * math.sin(k * 2.1), 8.0 * math.cos(a)), V, RIGHT, N, 4.6, 6.4, 5.4, 3, 7, "gravel", thick=2.4)
    a0 = at(110.0, 6.0)                                          # the hatchling
    fish(a0, -1.0, 78.0, 9.4, "young")
    y0 = a0 - RIGHT * 9.0 - V * 17.0
    shell(f, y0, RIGHT, V, N, 17.0, 11.4, 11.0, 9, 15, "yolk", thick=2.6)
    fish(at(0.0, -100.0), -1.0, 104.0, 14.0, "parr", bars=True)
    fish(at(-96.0, 2.0), 1.0, 98.0, 21.0, "old", hook=1.0)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def mushroom_ages():
    """The ages of a mushroom in a ring: a scatter of spores, one of them sprouting, the threads branching out from it like a river on a map, a clump of round buttons pushing up out of the threads, and the grown mushroom with its gills open and new spores falling, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((52.0, -36.0, -122.0, 142.0), 28.0)
    for x, y, a, r in ((-34.0, 108.0, 20.0, 11.0), (-6.0, 122.0, -30.0, 11.0), (26.0, 116.0, 50.0, 11.0), (8.0, 92.0, 10.0, 12.0)):
        d = RIGHT * math.cos(math.radians(a)) + V * math.sin(math.radians(a))
        shell(f, at(x, y), d, W.unit(np.cross(N, d)), N, r, r * 0.66, r * 0.66, 7, 11, "spore", thick=2.6)
    string(f, [at(20.0, 94.0), at(30.0, 90.0), at(38.0, 95.0), at(48.0, 91.0)], [4.4, 4.0, 3.6, 3.0], 0.9, "thread", step=5.0)
    h0 = at(108.0, 0.0)                                          # the threads
    shell(f, h0, RIGHT, V, N, 8.0, 5.6, 5.6, 5, 9, "spore", thick=2.4)
    for k in range(7):
        a = TAU * k / 7 + 0.2
        v = RIGHT * math.cos(a) + V * math.sin(a)
        w = W.unit(np.cross(N, v))
        s = 1.0 if k % 2 else -1.0
        m = h0 + v * 19.0 + w * 3.0 * s
        string(f, [h0 + v * 7.0, m], [4.4, 4.0], 0.9, "thread", step=5.0)
        for g in (-1.0, 1.0):
            b = m + v * 12.0 + w * 8.0 * g
            string(f, [m, b], [3.8, 3.2], 0.9, "thread", step=5.0)
            for h in (-1.0, 1.0):
                string(f, [b, b + v * 11.0 + w * (4.0 * g + 5.0 * h)], [3.0, 2.0], 0.9, "thread", step=5.0)

    def cap(o, high, stem, rc, dome, part, gills):
        """o the foot; a stem, a domed cap over it."""
        hose(f, [o, o + V * high * 0.5, o + V * high], stem * 1.2, stem, max(5, int(high / 5.0)), "stem", around=11)
        top = o + V * high
        for i in range(7):
            q = (i + 0.5) / 7
            r, y = rc * math.sin(q * math.pi / 2), dome * math.cos(q * math.pi / 2)
            m = max(5, int(TAU * r / 7.0))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = RIGHT * math.cos(a) + N * math.sin(a)
                f.plate(top + V * y + u * r, W.unit(u * r / rc ** 2 + V * y / dome ** 2), u, (TAU * r / m * 0.94, 2.8, rc / 7 * 1.5), part)
        for k in range(gills):
            a = TAU * k / gills
            u = RIGHT * math.cos(a) + N * math.sin(a)
            for i in range(3):
                f.plate(top - V * 2.0 + u * (stem + 4.0 + (rc - stem - 6.0) * (i + 0.5) / 3), W.unit(np.cross(V, u)), u, (6.4 - i, 1.8, (rc - stem - 6.0) / 3 * 0.92), "gill")
    for x, hh, st, rc in ((-32.0, 13.0, 6.0, 12.0), (-6.0, 25.0, 8.0, 17.0), (23.0, 17.0, 7.0, 14.0), (43.0, 7.0, 4.6, 8.4)):
        cap(at(x, -120.0, 4.0 if x > 0 else -2.0), hh, st, rc, rc * 0.92, "button", 0)
    for k in range(9):
        x = -44.0 + 11.4 * k
        string(f, [at(x, -121.0), at(x + 4.0, -131.0, 3.0), at(x - 3.0 + 1.6 * (k - 4), -146.0 - 5.0 * (k % 2))], [3.6, 3.0, 2.0], 0.9, "thread", step=5.4)
    cap(at(-108.0, -40.0), 58.0, 8.4, 41.0, 30.0, "cap", 26)
    for k in range(5):
        x = -124.0 + 8.0 * k
        string(f, [at(x, -42.0), at(x + 1.5 * (k - 2), -52.0), at(x + 6.0 * (k - 2), -64.0)], [3.4, 2.8, 2.0], 0.9, "thread", step=5.4)
    for k in range(18):                                          # new spores, falling
        g = -1.0 if k % 2 else 1.0
        x = -108.0 + g * (17.0 + 18.0 * ((k * 0.618) % 1.0))
        f.plate(at(x, 8.0 - 2.9 * k, 7.0 * math.sin(k * 1.9)), N, RIGHT, (3.8, 3.4, 4.4), "dust")
    lit(f, clear=20.0, far=155.0)
    return f.finish(38.0, heart=8.0)


def ladybird_ages():
    """The ages of a ladybird in a ring: a clutch of eggs stood on end on a leaf, a long low grub with six legs and rows of bristles, a hunched pupa stuck to a leaf by its tail, and the round spotted beetle, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((54.0, -36.0, -122.0, 142.0), 28.0)
    c.leaf(at(-46.0, 84.0), 4.0, 94.0, 34.0, "leaf")             # the eggs
    for k in range(9):
        x, z = -28.0 + 13.0 * (k % 5) + (6.5 if k > 4 else 0.0), 9.0 if k < 5 else -3.0
        shell(f, at(x, 107.0 + 1.6 * math.sin(k * 2.0) + (3.0 if k > 4 else 0.0), z), V, RIGHT, N, 14.0, 5.8, 5.8, 7, 9, "egg", thick=2.4)
    g0 = at(108.0, 0.0)                                          # the grub, from above, head up
    for i in range(10):
        q = i / 9
        r = float(np.interp(q, [0, 0.12, 0.40, 0.70, 1.0], [7.0, 11.0, 14.0, 11.0, 5.0]))
        y = 40.0 - 80.0 * q
        for k in range(9):
            b = math.pi * (k + 0.5) / 9
            f.plate(g0 + V * y + RIGHT * r * math.cos(b) + N * r * 0.66 * math.sin(b), W.unit(RIGHT * math.cos(b) * 0.66 + N * math.sin(b)), V, (math.pi * r / 9 * 0.95, 2.8, 6.4), "grub")
        if 1 < i < 9:
            for g in (-1.0, 1.0):
                string(f, [g0 + V * y + RIGHT * r * g + N * 3.0, g0 + V * (y - 1.0) + RIGHT * (r + 7.0) * g + N * 5.0], [3.6, 2.0], 0.9, "bristle", step=4.0)
    for g in (-1.0, 1.0):
        for y, fwd in ((29.0, 9.0), (20.0, 0.0), (11.0, -9.0)):
            r = g0 + V * y + RIGHT * 10.0 * g
            string(f, [r, r + RIGHT * 13.0 * g + V * fwd * 0.6 + N * 6.0, r + RIGHT * 24.0 * g + V * (fwd * 1.6 - 3.0)], [4.0, 3.4, 2.4], 0.9, "leg", step=5.0)
    c.leaf(at(-52.0, -116.0), 0.0, 104.0, 34.0, "leaf")          # the pupa
    p0 = at(2.0, -94.0, 6.0)
    for i in range(9):
        q = (i + 0.5) / 9
        r = float(np.interp(q, [0, 0.2, 0.5, 0.8, 1.0], [7.0, 15.0, 19.0, 14.0, 6.0]))
        o = p0 + RIGHT * (-27.0 + 54.0 * q)
        for k in range(12):
            b = math.pi * (k + 0.5) / 12
            if i in (3, 5) and k in (3, 4, 8):
                continue                                         # its marks
            u = V * math.sin(b) + N * math.cos(b)
            f.plate(o + V * -14.0 + u * r * (1.0 + 0.24 * math.sin(b)), u, RIGHT, (math.pi * r / 12 * 1.04, 2.8, 5.2), "pupa")
    b0, R = at(-98.0, -4.0), 32.0                               # the ladybird, from above, head up
    spots = ((-14.0, 12.0, 5.2), (14.0, 12.0, 5.2), (-18.0, -7.0, 5.2), (18.0, -7.0, 5.2), (-10.4, -21.0, 4.6), (10.4, -21.0, 4.6), (0.0, 20.0, 4.8))
    for i in range(-7, 8):
        for k in range(-7, 8):
            x, y = 5.2 * i, 5.2 * k
            rr = x * x + y * y
            if rr > R * R or any(math.hypot(x - a, y - b) < s for a, b, s in spots):
                continue
            if i == 0 and y < 16.0:
                continue                                         # the line down its back
            z = math.sqrt(R * R * 1.12 - rr) * 0.62
            f.plate(b0 + RIGHT * x + V * y + N * z, W.unit(RIGHT * x + V * y + N * z * 2.6), V, (5.0, 3.0, 5.0), "back")
    for k in range(26):
        a = TAU * k / 26
        u = RIGHT * math.cos(a) + V * math.sin(a)
        f.plate(b0 + u * R + N * 3.0, u, W.unit(np.cross(N, u)), (8.0, 3.0, TAU * R / 26 * 0.95), "back")
    shell(f, b0 + V * 35.0 + N * 4.0, V, RIGHT, N, 9.0, 17.0, 10.0, 5, 15, "collar", thick=2.8)
    shell(f, b0 + V * 45.0 + N * 3.0, V, RIGHT, N, 6.4, 9.0, 6.0, 4, 10, "head", thick=2.6)
    for g in (-1.0, 1.0):
        string(f, [b0 + V * 49.0 + RIGHT * 5.0 * g, b0 + V * 57.0 + RIGHT * 12.0 * g, b0 + V * 58.0 + RIGHT * 18.0 * g], [2.6, 2.4, 3.6], 0.8, "horn", step=5.0)
        for y, fwd in ((22.0, 9.0), (0.0, 0.0), (-20.0, -11.0)):
            r = b0 + V * y + RIGHT * math.sqrt(R * R - y * y) * g
            string(f, [r, r + RIGHT * 11.0 * g + V * fwd * 0.5, r + RIGHT * 17.0 * g + V * (fwd * 1.5 - 4.0)], [4.6, 4.0, 2.8], 0.9, "leg", step=5.0)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SalmonAges": (salmon_ages, "a ring of bent arrows, and between them eyed eggs in gravel, a hatchling with its lunch slung under it, a barred youngster, and a humped old one with a hook",
        "It came back by the smell of the place. Each element is its own plant."),
    "MushroomAges": (mushroom_ages, "a ring of bent arrows, and between them a scatter of grains, a map of threads, a clump of buttons, and an open umbrella letting dust fall",
        "What you picked was the apple; the tree is under the wood. Each element is its own plant."),
    "LadybirdAges": (ladybird_ages, "a ring of bent arrows, and between them eggs stood on end, a bristled crawler with six legs, a hunched sleeper on a leaf, and a round spotted back",
        "The gardener kills the crocodile and thanks the button. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
