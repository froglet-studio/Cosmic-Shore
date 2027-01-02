#!/usr/bin/env python3
"""Lessons on a wall: DNA or RNA, a wave shaken or squeezed, a crater or a volcano."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def two_strands_or_one():
    """DNA and RNA side by side: DNA two ribbons wound round each other and joined all the way up by rungs, each rung made of two halves that meet, RNA one ribbon alone, wound the same way, its half rungs sticking out with nothing to hold."""
    f = Figure()
    H, turns = 190.0, 2.1

    def ribbon(x0, R, phase, part, n=52):
        for i in range(n):
            q = (i + 0.5) / n
            a = phase + TAU * turns * q
            t = W.unit(at(-R * math.sin(a) * TAU * turns, H, R * math.cos(a) * TAU * turns))
            u = at(math.cos(a), 0.0, math.sin(a))
            L = math.hypot(R * TAU * turns, H) / n
            for k in (-0.5, 0.5):                                # two plates broad
                f.plate(at(x0 + R * math.cos(a), H * (q - 0.5), R * math.sin(a)) + W.unit(np.cross(t, u)) * 5.4 * k, u, t, (4.9, 3.4, L * 0.92), part)
    # two
    x0, R = -46.0, 29.0
    ribbon(x0, R, 0.0, "strand")
    ribbon(x0, R, 2.45, "strand")
    for i in range(22):
        q = (i + 0.5) / 22
        a = TAU * turns * q
        y = H * (q - 0.5)
        p, r = at(x0 + R * math.cos(a), y, R * math.sin(a)), at(x0 + R * math.cos(a + 2.45), y, R * math.sin(a + 2.45))
        d = W.unit(r - p)
        L = float(np.linalg.norm(r - p)) - 9.0
        cut = 0.58 if i % 3 else 0.42                            # a long base and a short one
        for lo, hi in ((0.0, cut), (cut, 1.0)):
            n = 2
            for j in range(n):
                c = p + d * (4.5 + L * (lo + (hi - lo) * (j + 0.5) / n))
                f.plate(c, UP, d, (6.4, 3.4, L * (hi - lo) / n * (0.90 if j != (n - 1 if lo == 0.0 else 0) else 0.80)), "rung")
    # one
    x0, R = 52.0, 24.0
    ribbon(x0, R, 0.0, "single")
    for i in range(22):
        q = (i + 0.5) / 22
        a = TAU * turns * q
        y = H * (q - 0.5)
        u = at(math.cos(a), 0.0, math.sin(a))
        n = 3 if i % 3 else 2
        for j in range(n):
            f.plate(at(x0, y, 0.0) + u * (R - 7.6 - 6.4 * j), UP, u, (6.4 + (2.0 if j == n - 1 else 0.0), 3.4, 5.9), "half")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def shake_or_squeeze():
    """The two ways a wave goes along, each in one long spring: above, the spring shaken from side to side so that it runs in hills and valleys, below, the spring pushed from its end so that it lies straight and its coils crowd together, spread out and crowd together again."""
    f = Figure()

    def coil(c, t, r, part, m=13, w=4.6):
        e = W.unit(np.cross(t, NEAR))
        g = np.cross(t, e)
        for k in range(m):
            a = TAU * k / m
            u = e * math.cos(a) + g * math.sin(a)
            v = -e * math.sin(a) + g * math.cos(a)
            f.plate(c + u * r, u, v, (w, 3.0, TAU * r / m * 0.92), part)
    # shaken
    n = 33
    for i in range(n):
        x = -98.0 + 196.0 * (i + 0.5) / n
        y = 44.0 + 25.0 * math.sin(TAU * x / 98.0)
        t = W.unit(at(1.0, 25.0 * TAU / 98.0 * math.cos(TAU * x / 98.0)))
        coil(at(x, y), t, 11.5, "shaken", 11, 3.6)
    # squeezed
    x, i = -98.0, 0
    while x < 98.0:
        coil(at(x, -48.0), RIGHT, 21.0, "squeezed", 19, 4.0)
        x += 9.2 - 4.3 * math.cos(TAU * x / 65.0)
        i += 1
    for s in (-1.0, 1.0):                                        # what holds each end
        for y, r in ((44.0, 12.0), (-48.0, 18.0)):
            m = max(2, round(2.0 * r / 8.0))
            for j in range(m):
                for k in range(m):
                    f.plate(at(s * 106.0, y - r + 2.0 * r * (j + 0.5) / m, -r + 2.0 * r * (k + 0.5) / m), RIGHT, UP, (2.0 * r / m * 0.92, 4.0, 2.0 * r / m * 0.92), "end")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def from_above_or_below():
    """Two holes in the ground, one over the other, each cut in half to be looked into: above, a crater dug by something that fell, a wide shallow bowl with a raised rim, a small peak in the middle and stones thrown out all round, below, a volcano, a tall cone with a hole at its top, a pipe up its middle from a chamber underneath, fire thrown up and a stream running down its side."""
    f = Figure()

    def skin(x0, y0, prof, part, rows, a0, a1):
        """A profile (r, y) turned about the upright."""
        way = [0.0]
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]):
            way.append(way[-1] + math.hypot(r1 - r0, z1 - z0))
        n = max(2, round(way[-1] / rows))
        for i in range(n):
            s = (i + 0.5) / n * way[-1]
            j = max(k for k in range(len(prof) - 1) if way[k] <= s)
            q = (s - way[j]) / (way[j + 1] - way[j])
            r, y = prof[j][0] + (prof[j + 1][0] - prof[j][0]) * q, prof[j][1] + (prof[j + 1][1] - prof[j][1]) * q
            tr, ty = (prof[j + 1][0] - prof[j][0]), (prof[j + 1][1] - prof[j][1])
            m = max(3, round((a1 - a0) * r / 9.0))
            for k in range(m):
                a = a0 + (a1 - a0) * (k + 0.5) / m
                u = at(math.cos(a), 0.0, -math.sin(a))
                t = W.unit(u * tr + UP * ty)
                f.plate(at(x0, y0 + y) + u * r, W.unit(np.cross(t, at(-math.sin(a), 0.0, -math.cos(a)))), t, ((a1 - a0) * r / m * 0.92, 4.0, way[-1] / n * 0.93), part)
    back = (-0.30, math.pi + 0.30)                               # the front is left open
    # fallen from above
    oy = 44.0
    skin(0.0, oy, [(3.0, 9.0), (8.0, 3.0), (15.0, -16.0), (34.0, -18.0), (52.0, -8.0), (63.0, 13.0), (72.0, 17.0), (82.0, 8.0), (98.0, 3.0)], "crater", 8.4, *back)
    for k in range(17):                                          # thrown out
        a = 0.15 + 2.84 * k / 16
        r = 82.0 + 9.0 * math.sin(3.7 * k)
        shell(f, at(r * math.cos(a), oy + 34.0 + 13.0 * math.sin(2.3 * k) + 12.0 * math.sin(a), -0.55 * r * math.sin(a)), UP, RIGHT, NEAR, 3.6 + 1.4 * math.sin(k), 4.4, 4.0, 3, 6, "stone", thick=2.4)
    # risen from below
    oy = -98.0
    skin(0.0, oy, [(9.0, 60.0), (13.0, 66.0), (17.0, 62.0), (27.0, 44.0), (41.0, 24.0), (60.0, 9.0), (90.0, 0.0)], "cone", 8.4, *back)
    for s in (-1.0, 1.0):                                        # its pipe
        for i in range(8):
            f.plate(at(5.0 * s, oy + 4.0 + 7.4 * i, 4.0), RIGHT * s, UP, (9.0, 3.2, 6.9), "pipe")
    shell(f, at(0.0, oy - 14.0, 0.0), UP, RIGHT, NEAR, 13.0, 38.0, 16.0, 7, 22, "chamber", thick=3.2)
    for k in range(9):                                           # fire
        a = math.radians(38.0 + 13.0 * k)
        d = at(math.cos(a), math.sin(a), 0.24 * math.sin(2.0 * k))
        c = at(0.0, oy + 62.0, 0.0)
        L = 27.0 + 7.0 * math.sin(2.1 * k)
        string(f, [c + d * 8.0, c + d * L * 0.6, c + d * L + at(5.0 * math.cos(a), -3.0)], [3.0, 3.8, 2.6], 0.9, "fire", step=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoStrandsOrOne": (two_strands_or_one, "DNA beside RNA: two ribbons joined by rungs all the way up, and one ribbon alone with half rungs sticking out", "One keeps the book. The other is a page torn out and sent. Each element is its own plant."),
    "ShakeOrSqueeze": (shake_or_squeeze, "The two kinds of wave, each in a long spring: one shaken into hills and valleys, one pushed so that its coils crowd and spread", "Light goes the first way and your voice goes the second. Each element is its own plant."),
    "AboveOrBelow": (from_above_or_below, "An impact crater over a volcano, both cut in half: a wide bowl with a small peak in it, a tall cone with a pipe and a chamber", "Two holes in the ground, and they are both somebody else's fault. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
