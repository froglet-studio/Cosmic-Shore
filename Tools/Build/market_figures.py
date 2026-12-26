#!/usr/bin/env python3
"""Plants known from the market stall and strange on the stalk: a cashew and a nutmeg (FigureFlora).

    python3 Tools/Build/market_figures.py [species ...] [--elements]     # pictures, as fungi_figures.py makes them

Both stand on the ground. Written into the game by author_figure_flora_assets.py. The crystal is at the origin and
+y is the way the plant grows.
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure, polar
from openwork_figures import bar
from root_figures import lathe
from wild_figures import ROOM, UP
import world as W

np = W.np


def blade(f, p, d, up, long, wide, steps, bend, part="leaf", ribs=True, wave=0.0):
    """A whole leaf along a midrib: two half blades a step, folded a little up from the vein."""
    for j in range(steps):
        t = (j + 0.5) / steps
        step = long / steps
        d = W.unit(d - UP * bend / steps)
        q = p + d * step
        side = W.unit(np.cross(d, up))
        n = W.unit(np.cross(side, d))
        half = wide * math.sin(math.pi * (0.12 + 0.80 * t)) ** 0.75
        bar(f, p, q, n, 2.2, 2.0, "vein")
        for s in (-1, 1):
            e = W.unit(side * s + n * (0.28 + (wave if (j + (s > 0)) % 2 else -wave)))
            f.plate((p + q) / 2 + e * (1.4 + half / 2), W.unit(np.cross(d, e)), d, (half, 1.1, step * 0.95), part)
        p = q
    return p


def bent(pts, radii, step=8.5):
    """The same bent stem in even short lengths, so every stave reaches the next."""
    pts = np.array(pts, float)
    s = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    q = np.linspace(0.0, s[-1], max(2, int(round(s[-1] / step))) + 1)
    return list(np.column_stack([np.interp(q, s, pts[:, i]) for i in range(3)])), list(np.interp(q, s, radii))


def cashew():
    """A cashew: a small crooked tree with broad round-ended leaves, and under each tuft a swollen apple with its one nut hanging outside it."""
    f = Figure()
    trunk = [polar(6.0, 0.6, -112.0), polar(3.0, 2.0, -98.0), polar(5.0, 3.4, -84.0), polar(3.0, 4.6, -70.0), polar(2.0, 0.0, -57.0), UP * -44.0, UP * -33.0]
    lathe(f, *bent(trunk[::-1], [6.0, 5.4, 5.4, 5.8, 6.2, 7.0, 9.0]), 7, 2.2, "trunk", root=True)
    for i in range(5):          # its feet
        a = i * TAU / 5 + 0.5
        bar(f, trunk[0] + polar(6.0, a, 8.0), trunk[0] + polar(17.0, a, -1.0), polar(1.0, a, 1.0), 4.0, 2.6, "foot")
    for k in range(3):
        a = k * TAU / 3 + 0.4
        o, side = polar(1.0, a), polar(1.0, a + math.pi / 2)
        high = (6.0, -4.0, 14.0)[k]
        tip = o * 54.0 + UP * (22.0 + high)
        pts = [UP * -31.0 + o * 3.0, o * 14.0 + UP * -24.0, o * 27.0 + UP * (-10.0 + high * 0.3), o * 40.0 + UP * (7.0 + high * 0.7), tip]
        lathe(f, *bent(pts, [4.6, 4.0, 3.4, 3.0, 2.6]), 5, 1.8, "bough")
        for i in range(7):          # a tuft of broad leaves, widest near the end
            b = a + i * TAU / 7
            d = W.unit(polar(1.0, b) + UP * (0.85 if i % 2 else 0.35))
            blade(f, tip + polar(3.0, b, 1.0), d, UP, 34.0 if i % 2 else 38.0, 10.0, 5, 0.9)
        # the apple: narrow at the stalk, broad at the foot; the nut under it, outside
        top = tip + o * 6.0 - UP * 7.0
        bar(f, tip - UP * 1.0, top, o, 2.4, 2.0, "stalk")
        lean = W.unit(-UP + o * 0.10)
        prof = ((0.0, 3.0), (5.0, 8.0), (13.0, 11.4), (22.0, 13.8), (31.0, 14.6), (38.0, 12.0), (42.0, 6.0))
        lathe(f, [top + lean * h for h, _ in prof], [r for _, r in prof], 11, 1.8, "apple", 0.93)
        c = top + lean * 53.0
        nut = [c + side * (15.0 * math.cos(q) - 4.0) * 1.0 + lean * (13.0 * math.sin(q) - 3.0) for q in (math.pi * h / 8 for h in range(-1, 10))]
        r = [2.4, 5.4, 7.0, 7.6, 7.2, 6.8, 6.8, 7.0, 6.6, 5.0, 2.0]
        lathe(f, nut, r, 8, 1.9, "nut", 0.95)
        bar(f, top + lean * 41.0, top + lean * 49.0 + side * 1.0, o, 5.0, 4.0, "nut")
    return f.finish(12.0, heart=ROOM)


def nutmeg():
    """A nutmeg: a fruit split in two on its stalk, and in it a dark seed held in a hand of scarlet lace."""
    f = Figure()
    seat = UP * -60.0
    c = UP * -36.0          # the seed
    A, H = 9.6, 15.0
    at = lambda lat, a, g=0.0: c + polar((A + g) * math.cos(lat), a, (H + g) * math.sin(lat))
    rows, n = 8, 10
    lat = [(-0.46 + 0.92 * j / rows) * math.pi for j in range(rows + 1)]
    lathe(f, [c + UP * H * math.sin(q) for q in lat], [A * math.cos(q) for q in lat], n, 1.8, "seed", 0.94)
    for i in range(6):          # the mace: straps from the foot that fork, meet and close at the top
        a = i * TAU / 6
        path = [(-1.35, 0.0), (-0.95, 0.10), (-0.5, -0.06), (-0.12, 0.0)]
        for (u, x), (v, y) in zip(path, path[1:]):
            bar(f, at(u, a + x, 5.4), at(v, a + y, 5.4), polar(1.0, a), 4.6, 2.0, "mace")
        for s in (-1, 1):
            fork = [(-0.12, 0.0), (0.28, 0.40 * s), (0.62, 0.52 * s), (0.95, 0.30 * s), (1.25, 0.1 * s)]
            for (u, x), (v, y) in zip(fork, fork[1:]):
                bar(f, at(u, a + x, 5.4 + (0.8 if s > 0 else 0.0)), at(v, a + y, 5.4 + (0.8 if s > 0 else 0.0)), polar(1.0, a + x), 2.8, 1.8, "mace")
    for s in (-1, 1):          # the two halves, thick as an apricot's, laid open
        X, Z = polar(1.0, 0.0) * s, polar(1.0, math.pi / 2)
        tilt = 0.62
        up = W.unit(UP * math.cos(tilt) + X * math.sin(tilt))
        out = W.unit(X * math.cos(tilt) - UP * math.sin(tilt))
        foot = seat + X * 7.0
        S = lambda la, b, g=0.0: foot + up * (27.0 + (29.0 + g) * math.sin(la)) + (out * math.cos(b) + Z * math.sin(b)) * (25.0 + g) * math.cos(la)
        R, N = 8, 9
        for j in range(R):
            l0, l1 = (-0.46 + 0.92 * j / R) * math.pi, (-0.46 + 0.92 * (j + 1) / R) * math.pi
            for i in range(N):
                b = (-0.5 + (i + 0.5) / N) * math.pi
                p, q = S(l0, b), S(l1, b)
                wide = max(1.6, math.pi * 25.0 * (math.cos(l0) + math.cos(l1)) / 2 / N * 0.94)
                bar(f, p, q, W.unit(out * math.cos(b) + Z * math.sin(b)), wide, 2.2, "husk")
        for e in (-1, 1):          # the cut face of the flesh, a thick pale rim
            for j in range(R):
                l0, l1 = (-0.46 + 0.92 * j / R) * math.pi, (-0.46 + 0.92 * (j + 1) / R) * math.pi
                bar(f, S(l0, e * math.pi / 2, -4.0), S(l1, e * math.pi / 2, -4.0), out, 5.6, 2.0, "rim")
    bar(f, UP * -56.0, UP * -66.0, polar(1.0, 0.0), 5.0, 5.0, "stalk", True)
    stem = [UP * (-64.0 - 9.0 * j) + polar(1.6 * math.sin(j * 0.9), 0.7) for j in range(8)]
    lathe(f, stem, [3.0, 2.8, 2.8, 2.8, 3.0, 3.2, 3.6, 4.4], 6, 1.8, "stalk")
    for k in range(7):          # long glossy leaves on alternate sides
        a = k * 2.2 + math.pi / 2
        p = stem[1 + k * 6 // 7]
        d = W.unit(polar(1.0, a) + UP * 0.35)
        bar(f, p + polar(1.6, a), p + polar(1.6, a) + d * 8.0, UP, 1.9, 1.6, "stalk")
        blade(f, p + polar(1.6, a) + d * 8.0, d, UP, 50.0 - 2.0 * (k % 3), 9.5, 6, 0.95)
    for a in (0.2, 3.5):          # two that have not opened, with their one seam
        p = stem[3] + polar(2.4, a)
        e = p + polar(14.0, a, -3.0)
        bar(f, p, e, UP, 2.0, 1.8, "stalk")
        g = e + polar(3.0, a, -13.0)
        lathe(f, [g + UP * h for h in (13.0, 9.0, 2.0, -5.0, -11.0)], [2.6, 8.4, 11.0, 8.6, 2.6], 9, 1.8, "fruit", 0.93)
    return f.finish(12.0, heart=ROOM)


SPECIES = {
    "Cashew": (cashew, "a small crooked tree with broad leaves, and under each tuft a swollen apple with its one nut hanging outside it",
        "The nut was there first. The apple is what the stalk did afterwards. Each element is its own plant."),
    "Nutmeg": (nutmeg, "a fruit split in two on its stalk, and in it a dark seed held in a hand of scarlet lace",
        "Two spices, one fruit. An island was once swapped for another over it. Each element is its own plant."),
}
if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
