#!/usr/bin/env python3
"""Slow and far: two kinds of tide, four sounds, a glacier."""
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
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def two_pulls():
    """Why some tides are high and some are hardly there, in two rows: above, the sun, the moon and the world all in one line, and the sea round the world pulled out into a long egg along it, below, the moon standing off to the side, square to the sun, and the sea nearly round."""
    f = Figure()

    def ball(x, y, r, part, rows, m, thick=2.8):
        shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r * 0.92, rows, m, part, thick=thick)

    def sea(x, y, a, b):
        """A loop of water round the world, flat to you and three tiles deep."""
        n = round(TAU * math.sqrt((a * a + b * b) / 2.0) / 6.4)
        for i in range(n):
            q = TAU * (i + 0.5) / n
            t = W.unit(at(-a * math.sin(q), b * math.cos(q)))
            L = TAU * math.hypot(a * math.sin(q), b * math.cos(q)) / n * 0.93
            for z in (-6.0, 0.0, 6.0):
                f.plate(at(x + a * math.cos(q), y + b * math.sin(q), z), W.unit(np.cross(t, NEAR)), t, (5.6, 2.8, L), "sea")
    for y in (46.0, -46.0):
        x = -78.0
        ball(x, y, 19.0, "sun", 9, 19, 3.2)
        for k in range(14):
            a = TAU * (k + 0.5) / 14
            d = at(math.cos(a), math.sin(a))
            f.plate(at(x, y) + d * 27.0, NEAR, d, (3.4, 2.6, 7.4), "ray")
        ball(56.0, y, 11.5, "world", 7, 14)
        if y > 0:
            sea(56.0, y, 29.0, 15.5)
            ball(6.0, y, 6.4, "moon", 5, 10, 2.4)
            bar(f, at(-46.0, y), at(-6.0, y), 1.8, 1.8, "line", 7.4)
            bar(f, at(16.0, y), at(24.0, y), 1.8, 1.8, "line", 7.4)
            bar(f, at(88.0, y), at(100.0, y), 1.8, 1.8, "line", 7.4)
        else:
            sea(56.0, y, 18.5, 18.0)
            ball(56.0, y - 40.0, 6.4, "moon", 5, 10, 2.4)
            bar(f, at(-46.0, y), at(34.0, y), 1.8, 1.8, "line", 7.4)
            bar(f, at(56.0, y - 22.0), at(56.0, y - 32.0), 1.8, 1.8, "line", 7.4)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def high_low_loud_soft():
    """Four sounds drawn as waves, one under another, each across its own straight line: a high one with many close ripples, a low one with few long ones, a loud one that swings far up and down, and a soft one that hardly stirs."""
    f = Figure()
    for y0, amp, n, w in ((78.0, 13.0, 9.0, 3.4), (34.0, 13.0, 2.5, 4.4), (-39.0, 25.0, 4.5, 4.8), (-90.0, 5.0, 4.5, 3.6)):
        m = 600
        way = [(-94.0 + 188.0 * i / m, amp * math.sin(TAU * n * i / m)) for i in range(m + 1)]
        L = [0.0]
        for p, q in zip(way, way[1:]):
            L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        k = round(L[-1] / 6.2)
        j = 0
        for i in range(k):
            u = (i + 0.5) / k * L[-1]
            while L[j + 1] < u:
                j += 1
            p, q = way[max(0, j - 2)], way[min(m, j + 3)]
            t = W.unit(at(q[0] - p[0], q[1] - p[1]))
            for z in (-3.6, 3.6):                                # a band two tiles deep
                f.plate(at(way[j][0], y0 + way[j][1], z), W.unit(np.cross(t, NEAR)), t, (6.6, w, L[-1] / k * 0.92), "wave")
        for i in range(24):
            x = -94.0 + 188.0 * (i + 0.5) / 24
            f.plate(at(x, y0, -10.0), NEAR, RIGHT, (1.6, 1.6, 4.6), "line")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def ice_river():
    """A glacier coming down between two mountains: a broad tongue of ice that starts in a bowl under the peaks, bends as it comes, cracked across from side to side, with two dark lines of stones carried along its back, and ends in a steep blunt snout with a cave in it and a stream running out."""
    f = Figure()

    def mid(q):
        return 15.0 * math.sin(3.6 * q + 0.3) * q, 24.0 - 66.0 * q, -62.0 + 100.0 * q
    n = 20
    for i in range(n):
        q = (i + 0.5) / n
        x, y, z = mid(q)
        a, b = mid(q - 0.02), mid(q + 0.02)
        t = W.unit(at(*(b[k] - a[k] for k in range(3))))
        v = W.unit(np.cross(UP, t))
        v = v if float(v @ RIGHT) > 0.0 else -v
        u = W.unit(np.cross(t, v))
        u = u if float(u @ UP) > 0.0 else -u
        w = 27.0 + 7.0 * q
        L = float(np.linalg.norm(at(*(mid(q + 0.5 / n)[k] - mid(q - 0.5 / n)[k] for k in range(3)))))
        for j in range(8):
            s = (j - 3.5) / 4.0
            crack = 0.70 if i % 3 == 2 else 0.95                  # an open crack every third row
            stone = j in (2, 5)
            f.plate(at(x, y, z) + v * s * w + u * (7.0 * (1.0 - s * s) + (2.4 if stone else 0.0)) - t * (2.0 * abs(s) * L * 0.6), W.unit(u + v * 0.40 * s), t,
                    ((w / 4.0 * 0.93, 3.6, L * crack) if not stone else (3.0, 4.4, L * 0.52)), "stone" if stone else "ice")
    x, y, z = mid(1.0)                                           # the snout
    for j in range(8):
        s = (j - 3.5) / 4.0
        for r in range(3):
            if abs(s) < 0.30 and r > 0:                          # the cave
                continue
            f.plate(at(x + 34.0 * s, y - 1.0 - 7.6 * r + 6.0 * (1.0 - s * s), z + 6.0 + 2.2 * r - 9.0 * s * s), W.unit(NEAR + UP * 0.25 + RIGHT * 0.5 * s), RIGHT, (7.4, 3.6, 7.8), "ice")
    for i in range(7):                                           # the stream
        for g in (-1.0, 1.0):
            f.plate(at(x + 4.6 * g + 7.0 * math.sin(0.8 * i), y - 25.0 - 1.6 * i, z + 8.0 + 7.0 * i), UP, NEAR, (6.4, 2.4, 6.2), "water")

    def peak(cx, cz, foot, top, r, part="mountain", spin=0.0):
        rows = max(3, round(math.hypot(top - foot, r) / 9.4))
        for i in range(rows):
            q = (i + 0.5) / rows
            R = r * (1.0 - q) + 1.5
            m = max(5, round(TAU * R / 9.0))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m + spin
                e = (a - spin) % (TAU / 5) - TAU / 10            # five faces with a ridge between each two
                d = at(math.cos(a), 0.0, math.sin(a))
                o = at(math.cos(a - e), 0.0, math.sin(a - e))
                crag = 1.0 + 0.11 * math.sin(2.3 * i + 2.7 * round((a - e) * 5 / TAU) + cx) * (1.0 - 0.3 * q)
                t = W.unit(UP * (top - foot) - o * r)
                f.plate(at(cx + 8.0 * math.sin(3.2 * q + cx) * q, foot + (top - foot) * q, cz) + d * R * crag * 0.86 / math.cos(e), W.unit(np.cross(at(-math.sin(a - e), 0.0, math.cos(a - e)), t)), t, (TAU * R / m * 0.88, 3.4, math.hypot(top - foot, r) / rows * 0.93), part)
    peak(-72.0, -14.0, -50.0, 44.0, 46.0, spin=0.3)
    peak(76.0, -20.0, -50.0, 56.0, 49.0, spin=0.9)
    peak(-36.0, -74.0, 4.0, 82.0, 40.0, spin=0.2)
    peak(30.0, -78.0, 4.0, 70.0, 38.0, spin=0.7)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoPulls": (two_pulls, "Spring and neap tides: sun, moon and world in one line with the sea drawn out long, and the moon off to the side with the sea nearly round", "Twice a month they agree about the water. Each element is its own plant."),
    "HighLowLoudSoft": (high_low_loud_soft, "Four sounds as waves: high with close ripples, low with long ones, loud with tall ones, soft with small ones", "The same air, told four ways to move. Each element is its own plant."),
    "IceRiver": (ice_river, "A glacier between two mountains: a cracked tongue of ice with two lines of stones on its back, a blunt snout with a cave and a stream", "It is in no hurry, and nothing has ever stopped it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
