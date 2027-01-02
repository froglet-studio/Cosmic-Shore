#!/usr/bin/env python3
"""A crater with its central peak, a crescent sand dune and two sets of ripples crossing (FigureFlora).

    python3 Tools/Build/terrain_figures.py [Species ...] [--elements]    # draw them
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


def tipped(lean):
    """Three square directions for a thing that lies flat, tipped toward the one looking at it."""
    n = W.unit(UP + B * lean)
    x = W.unit(A - n * float(A @ n))
    z = np.cross(x, n)
    return x, z if float(z @ B) > 0 else -z, n


def crater():
    """A crater: a flat round floor with a small peak standing in the middle of it and the crystal over the peak, a steep wall in two steps, a sharp raised rim, and a long slope outside strewn with thrown rock."""
    f = Figure()
    x, z, n = tipped(0.62)
    prof = [(0.0, -16.0), (6.0, -20.0), (15.0, -42.0), (22.0, -48.0), (46.0, -48.0), (52.0, -34.0), (57.0, -32.0), (64.0, -4.0), (68.0, -2.0), (76.0, -14.0), (96.0, -25.0)]
    rr, hh = [p[0] for p in prof], [p[1] for p in prof]

    def h(r):
        return float(np.interp(r, rr, hh))
    walk = [(r, h(r)) for r in np.linspace(0.0, 96.0, 900)]
    ends = np.concatenate([[0.0], np.cumsum([math.dist(walk[i], walk[i + 1]) for i in range(899)])])
    rings = round(ends[-1] / 9.0)
    rng = np.random.default_rng(4)
    for i in range(rings):
        k0, k, k1 = (min(899, int(np.searchsorted(ends, ends[-1] * (i + e) / rings))) for e in (0.05, 0.5, 0.95))
        r, y = walk[k]
        slope = W.unit(np.array([walk[k1][0] - walk[k0][0], walk[k1][1] - walk[k0][1], 0.0]))
        m = max(5, round(TAU * r / 9.4))
        rim = 61.0 < r < 72.0
        for q in range(m):
            a = (q + 0.5 * (i % 2)) * TAU / m
            o = x * math.cos(a) + z * math.sin(a)
            along = np.cross(n, o)
            nrm = W.unit(n * slope[0] - o * slope[1])
            jag = rng.uniform(-1.0, 3.4) if rim else rng.uniform(-0.5, 0.5)
            f.plate(o * r + n * (y + jag), nrm, along, (8.4, 7.4 if rim else 3.4, TAU * r / m * 0.93), "rim" if rim else "peak" if r < 24 else "ground", root=(i == 0 and q == 0))
    for q in range(58):          # the thrown rock, lying thicker near the rim
        a = q * W.GOLDEN
        r = 74.0 + 24.0 * rng.uniform(0, 1) ** 1.3
        o = x * math.cos(a) + z * math.sin(a)
        s = rng.uniform(4.0, 7.4)
        f.plate(o * r + n * (h(r) + 3.0 + s / 2), W.unit(n + o * rng.uniform(-0.6, 0.6)), W.unit(np.cross(n, o) + o * rng.uniform(-0.8, 0.8)), (s, s * 0.8, s), "thrown")
    return f.finish(13.0, heart=ROOM)


def crescent_dune():
    """A crescent dune: one heap of sand bent round by the wind, long and gentle on the windward side with fine ripples across it, sharp along its crest, steep on the sheltered side, its two horns running out ahead of it and the crystal in the shelter between them."""
    f = Figure()
    x, z, n = tipped(0.55)
    first = True
    base = -26.0

    def crest(s):          # s from -1 (one horn) to 1 (the other)
        a = s * math.radians(112)
        r = 47.0 + 36.0 * abs(s) ** 2.2
        o = -z * math.cos(a) + x * math.sin(a)          # the back of the dune is away from you
        return o * r * np.float64(1.0), o
    m = 31
    for i in range(m):
        s = -1 + 2 * (i + 0.5) / m
        c, o = crest(s)
        p0, _ = crest(s - 1.0 / m)
        p1, _ = crest(s + 1.0 / m)
        along = W.unit(p1 - p0)
        long = float(np.linalg.norm(p1 - p0))
        out = W.unit(o - along * float(o @ along))
        tall = 50.0 * (1 - abs(s) ** 1.5) + 2.0
        back, face = tall * 1.45 + 2.0, tall * 0.62 + 2.0
        # the windward back
        k = max(1, round(math.hypot(back, tall) / 9.0))
        for q in range(k):
            t = (q + 0.5) / k
            y = tall * (1 - t) ** 1.25
            t0, t1 = q / k, (q + 1) / k
            d = W.unit(out * back / k + n * (tall * ((1 - t1) ** 1.25 - (1 - t0) ** 1.25)))
            wide = long * (1 + (float(np.linalg.norm(c)) + back * t) / float(np.linalg.norm(c)) - 1) * 0.94
            wide = min(wide, long * 1.7)
            parts = max(1, round(wide / 10.5))
            for e in range(parts):
                f.plate(c + out * back * t + n * (base + y) + along * wide * ((e + 0.5) / parts - 0.5), np.cross(along, d) if float(np.cross(along, d) @ n) > 0 else -np.cross(along, d), d, (wide / parts * 0.95, 3.4, math.hypot(back, tall) / k * (0.90 if q % 2 else 0.78)), "ripple" if q % 2 else "sand")
        # the steep sheltered side
        k = max(1, round(math.hypot(face, tall) / 9.0))
        for q in range(k):
            t = (q + 0.5) / k
            d = W.unit(-out * face - n * tall)
            nrm = np.cross(along, d)
            nrm = nrm if float(nrm @ n) > 0 else -nrm
            p = c - out * (face * t + 3.0) + n * (base + tall * (1 - t))
            near = first and float(np.linalg.norm(p)) < 55.0
            f.plate(p, nrm, d, (long * (1 - 0.34 * t) * 0.94, 3.4, math.hypot(face, tall) / k * 0.93), "face", root=near)
            first = first and not near
        f.plate(c + n * (base + tall + 2.0), n, along, (4.4, 4.0, long * 0.96), "crest")
    return f.finish(13.0, heart=ROOM)


def two_ripples():
    """Two stones dropped in still water: two sets of rings spreading from two places, passing straight through each other, thick and close where the stones went in and thinner all the way out, the crystal over the middle."""
    f = Figure()
    x, z, n = tipped(0.75)
    far, step, big = 44.0, 17.0, 96.0
    first = True
    for side in (-1.0, 1.0):
        c = x * far * side
        for k in range(8):
            r = 8.0 + step * k
            m = max(6, round(TAU * r / 8.8))
            for i in range(m):
                a = (i + 0.5) * TAU / m
                o = x * math.cos(a) + z * math.sin(a)
                p = c + o * r
                if float(np.linalg.norm(p)) > big:
                    continue
                w = 6.6 - 0.50 * k
                near = first and float(np.linalg.norm(p)) < 40
                f.plate(p + n * (-20.0 + 2.2 * side), n, np.cross(n, o), (w, 3.0, TAU * r / m * 0.94), "near ring" if side < 0 else "far ring", root=near)
                first = first and not near
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Crater": (crater, "a flat round floor with a small peak in the middle of it, a stepped wall, a sharp rough rim and thrown rock lying all round it",
        "Something arrived here in a hurry and has not been seen since. Each element is its own plant."),
    "CrescentDune": (crescent_dune, "one heap of sand bent round by the wind, gentle and rippled behind, steep in front, with two horns running out ahead",
        "It walks about a house's length a year and has never once been late. Each element is its own plant."),
    "TwoRipples": (two_ripples, "two sets of rings on still water spreading from two places and passing straight through each other",
        "They pass straight through and neither is changed. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
