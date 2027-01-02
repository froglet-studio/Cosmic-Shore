#!/usr/bin/env python3
"""Two things built one layer at a time: a cluster of quartz and a paper wasps' nest (FigureFlora).

    python3 Tools/Build/keeping_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, lathe
from market_figures import bent
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def around(a):
    return A * math.cos(a) + B * math.sin(a)


def quartz():
    """A cluster of quartz: long six-sided points standing out of one rough bed at every lean, one great one in the middle and the rest shorter toward the edge, each with flat clean faces and a tip cut to a six-sided spire."""
    f = Figure()
    low = -88.0
    first = True
    spikes = [(0.0, 0.0, 0.05, 0.3, 196.0, 23.0), (0.4, 40.0, 0.36, 0.0, 128.0, 15.5), (2.1, 42.0, 0.40, 0.0, 142.0, 17.0), (3.5, 38.0, 0.46, 0.0, 112.0, 14.0), (4.9, 42.0, 0.36, 0.0, 104.0, 15.0),
              (1.25, 62.0, 0.66, 0.0, 78.0, 11.5), (2.9, 66.0, 0.78, 0.0, 84.0, 11.5), (4.2, 66.0, 0.80, 0.0, 66.0, 11.0), (5.6, 64.0, 0.76, 0.0, 88.0, 12.0), (0.0, 74.0, 0.98, 0.0, 58.0, 9.5)]
    for k, (a, r, lean, _, tall, wide) in enumerate(spikes):
        o = around(a)
        d = W.unit(UP * math.cos(lean) + o * math.sin(lean))
        foot = o * r * 0.62 + UP * (low + 2.0)
        s = W.unit(np.cross(d, around(a + 1.3)))
        t = np.cross(d, s)
        body = tall * 0.76
        rows = max(3, round(body / 9.6))
        for e in range(6):          # six flat faces
            ang = e * TAU / 6
            n = s * math.cos(ang) + t * math.sin(ang)
            u = np.cross(d, n)
            cols = max(1, round(wide * 1.1547 / 9.0))
            w = wide * 1.1547 / cols
            for g in range(rows):
                for c in range(cols):
                    f.plate(foot + d * (body * (g + 0.5) / rows) + n * wide + u * (c - (cols - 1) / 2) * w, n, d, (w * 0.94, 3.4, body / rows * 0.96), "face", root=first)
                    first = False
            tip = tall - body + wide * 0.35          # the spire
            nt = W.unit(n * tip + d * wide)
            up = W.unit(d * tip - n * wide)
            slant = math.hypot(tip, wide)
            tr = max(2, round(slant / 9.0))
            for g in range(tr):
                v = (g + 0.5) / tr
                cw = wide * 1.1547 * (1 - v)
                cc = max(1, round(cw / 9.4))
                for c in range(cc):
                    f.plate(foot + d * body + n * wide * (1 - v) + d * tip * v + u * (c - (cc - 1) / 2) * cw / cc, nt, up, (max(3.0, cw / cc * 0.94), 3.2, slant / tr * 0.96), "tip")
    for i in range(-9, 10):          # the bed
        for k in range(-8, 9):
            x, z = i * 9.0 + 1.6 * math.sin(k * 2.3), k * 9.0 + 1.6 * math.sin(i * 1.9)
            q = math.hypot(x / 78.0, z / 66.0) + 0.07 * math.sin(5 * math.atan2(z, x))
            if q < 1.0:
                f.plate(A * x + B * z + UP * (low + 8.0 * (1 - q * q) + 3.0 * math.sin(i * 2.1 + k * 1.3)), W.unit(UP + around(i * 3.0 + k) * 0.35), around(i + k * 2.0), (9.4, 6.5, 9.4), "bed")
    return f.finish(13.0, heart=ROOM)


def wasp_nest():
    """A paper wasps' nest hung in a leafy bough: a great lantern of grey paper in overlapping scalloped bands, widest above the middle, one round door with a rolled lip low on the near side, a torn patch higher up where the tiers of comb show, and three wasps on the way home."""
    f = Figure()
    top = 82.0
    twig = [A * -112.0 + UP * (top + 8.0), A * -60.0 + UP * (top + 20.0), A * 0.0 + UP * (top + 18.0), A * 56.0 + UP * (top + 26.0) + B * 6.0, A * 108.0 + UP * (top + 20.0) + B * 10.0]
    P, R = bent(twig, [6.8, 6.0, 5.6, 4.6, 2.8], 8.8)
    lathe(f, P, R, 6, 2.8, "twig", root=True)
    n = 0
    for k, (x, s, droop) in enumerate(((-88.0, 1, 0.5), (-66.0, -1, 0.8), (-34.0, 1, 0.2), (36.0, -1, 0.3), (62.0, 1, 0.7), (92.0, -1, 0.5), (107.0, 1, 0.2))):          # leaves
        i = min(range(len(P)), key=lambda q: abs(float(P[q] @ A) - x))
        p = P[i]
        d = W.unit(A * 0.55 + B * s * 0.75 + UP * (0.75 - droop))
        side = W.unit(np.cross(UP, d))
        up = W.unit(np.cross(d, side))
        long = 50.0
        for g in range(6):
            v = (g + 0.5) / 6
            c = p + d * (5.0 + long * v) - UP * 9.0 * v * v
            w = 17.0 * math.sin(math.pi * min(1.0, 0.12 + 0.88 * v)) ** 0.8 + 1.5
            f.plate(c, up, d, (3.4, 3.4, 8.2), "leaf")
            for e in (-1, 1):
                m = max(1, round(w / 8.6))
                for h in range(m):
                    f.plate(c + side * e * (2.0 + w * (h + 0.5) / m) + d * 3.0 * (h + 0.5) / m, W.unit(up - side * e * 0.3), d, (w / m * 0.94, 1.8, 8.0), "leaf")
    def hull(v):
        return 62.0 * max(0.0, math.sin(math.pi * min(1.0, 0.10 + 0.90 * v)) ** 0.62) * (1.10 - 0.26 * v)
    tall = 164.0
    rows = 21
    door = W.unit(NEAR - RIGHT * 0.45)

    def at(v, a):
        r = hull(v) * (1.0 + 0.03 * math.sin(3 * a + v * 9.0))
        return UP * (top + 12.0 - tall * v) + around(a) * r
    mouth = UP * (top + 12.0 - tall * 0.74) + door * hull(0.74)
    tear = UP * (top + 12.0 - tall * 0.36) + W.unit(NEAR * 0.9 + RIGHT * 0.35) * hull(0.36)
    for g in range(rows):          # the paper, each band lapped over the one below in scallops
        v = (g + 0.5) / rows
        r = hull(v)
        n = max(5, round(TAU * r / 9.0))
        dr = (hull(min(1.0, v + 0.03)) - hull(max(0.0, v - 0.03))) / (0.06 * tall)
        for i in range(n):
            a = (i + 0.5 * (g % 2)) * TAU / n
            o = around(a)
            scallop = 0.5 + 0.5 * math.cos(a * 7.0 + (g // 3) * 1.9)
            lift = (0.0, 2.2, 4.8)[g % 3] * (0.5 + 0.5 * scallop)
            c = at(v, a)
            if np.linalg.norm(c - mouth) < 15.5 or np.linalg.norm(c - tear) < 20.0:
                continue
            f.plate(c + o * lift, W.unit(o + UP * (dr + 0.10 * (g % 3))), W.unit(UP - o * dr), (TAU * r / n * 0.95, 2.6, tall / rows * 1.02), "paper")
    for i in range(12):          # the door's lip
        a = i * TAU / 12
        s = W.unit(np.cross(UP, door))
        e = s * math.cos(a) + UP * math.sin(a)
        f.plate(mouth + e * 15.0 + door * 3.5, W.unit(e + door * 0.8), W.unit(np.cross(e, door)), (7.6, 4.4, 5.4), "lip")
    for g, (v, r) in enumerate(((0.24, 53.0), (0.36, 55.0), (0.64, 45.0))):          # tiers of comb inside
        for q in range(3):
            rr = r - 8.8 * q
            n = round(TAU * rr / 9.0)
            for i in range(n):
                f.plate(UP * (top + 12.0 - tall * v) + around(i * TAU / n) * rr, UP, around(i * TAU / n), (7.8, 5.6, 7.8), "comb")
    for k, (x, y, z) in enumerate(((92.0, 22.0, 40.0), (-90.0, -8.0, 30.0), (22.0, -104.0, 70.0))):          # wasps, each on its thread
        c = A * x + UP * y + B * z
        d = W.unit((at(0.42, 0.4), at(0.55, 2.8), mouth)[k] - c)
        s = W.unit(np.cross(UP, d))
        up = np.cross(d, s)
        for q, (off, w) in enumerate(((11.0, 5.4), (5.0, 6.4), (-3.4, 6.2), (-9.6, 5.4), (-15.0, 3.2))):
            f.plate(c + d * off - up * 0.5 * max(0, q - 1), up, d, (w, w, 5.4), "wasp")
        for e in (-1, 1):
            f.plate(c + d * 1.0 + s * e * 10.0 + up * 4.4, W.unit(up - s * e * 0.3), W.unit(s * e - d * 0.45), (5.4, 1.5, 14.0), "wasp")
        near = (at(0.42, 0.4), at(0.55, 2.8), mouth)[k]
        m = max(2, round(float(np.linalg.norm(near - c)) / 9.0))
        for q in range(1, m):
            f.plate(c + (near - c) * q / m + UP * 7.0 * math.sin(math.pi * q / m), up, d, (1.8, 1.8, 4.4), "path")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "QuartzCluster": (quartz, "long six-sided points of clear stone standing out of one rough bed at every lean, one great one in the middle, each tip cut to a six-sided spire",
        "It grew one layer at a time and it did not once hurry. Each element is its own plant."),
    "WaspNest": (wasp_nest, "a great paper lantern in overlapping scalloped bands hung in a leafy bough, one round door low on the near side, a torn patch where the tiers of comb show and three wasps on the way home",
        "Knock first. Then do not wait for an answer. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
