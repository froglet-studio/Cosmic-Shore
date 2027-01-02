#!/usr/bin/env python3
"""A slice of what a lotus keeps under it in the mud, and a coffee bean (FigureFlora).

    python3 Tools/Build/still_water_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from passing_figures import turned
from primer_figures import F, X, Y, ribbon, smooth, spot
from wild_figures import ROOM
import world as W

np = W.np


def under_the_lotus():
    """A slice of what a lotus keeps in the mud: its root is run through from end to end by tunnels, six big drops with their points to the middle, two smaller ones squeezed in at one side, and a round one at the centre. The crystal is in the centre one, and all the others go right through."""
    f = Figure()
    def drop(turn, at, long, wide):          # a hole as a closed line: round outside, narrow toward the middle
        q = np.linspace(0.0, TAU, 160)
        r = at + long * np.cos(q)
        s = wide * np.sin(q) * (1.0 + 0.42 * np.cos(q))
        return np.stack([r * math.cos(turn) - s * math.sin(turn), r * math.sin(turn) + s * math.cos(turn)], 1)
    big = [(1.18, 25.0, 19.0), (2.02, 23.0, 17.0), (2.84, 26.0, 19.5), (3.68, 23.0, 17.5), (4.50, 25.0, 19.0), (5.30, 22.0, 16.0)]
    holes = [drop(a, 55.0, long, wide) for a, long, wide in big]
    holes += [drop(-0.24, 60.0, 16.0, 12.0), drop(0.40, 60.0, 16.0, 12.5), None]
    holes[-1] = np.array([(15.0 * math.cos(a), 15.0 * math.sin(a)) for a in np.linspace(0.0, TAU, 160)])
    edge = lambda a: 91.0 + max(3.4 * math.cos(3.8 * (a % TAU - c)) for c in (1.18, 2.02, 2.84, 3.68, 4.50, 5.30, 0.08, TAU + 0.08) if abs(a % TAU - c) < 0.75)
    def inside(line, u, v):
        x, y = line[:, 0], line[:, 1]
        a, b = np.roll(x, -1), np.roll(y, -1)
        hit = ((y > v) != (b > v)) & (u < (a - x) * (v - y) / np.where(b == y, 1e-9, b - y) + x)
        return hit.sum() % 2 == 1
    for h in holes[:-1]:          # the tunnels
        ribbon(f, h, (-9.6, 0.0, 9.6), 9.0, 2.6, "tunnel", step=9.0)
    ribbon(f, holes[-1], (-9.6, 0.0, 9.6), 9.0, 2.6, "tunnel", step=9.0, root=True)
    for z in (-14.5, 14.5):          # the two cut faces, between the holes
        for u in np.arange(-91.0, 91.1, 7.0):
            for v in np.arange(-91.0, 91.1, 7.0):
                if math.hypot(u, v) > edge(math.atan2(v, u)) - 4.0:
                    continue
                if any(inside(h, u, v) or np.hypot(h[:, 0] - u, h[:, 1] - v).min() < 2.6 for h in holes):
                    continue
                f.plate(spot(u, v, z), F * (1 if z > 0 else -1), Y, (6.6, 3.0, 6.6), "cut face")
    line = np.array([(edge(a) * math.cos(a), edge(a) * math.sin(a)) for a in np.linspace(0.0, TAU, 220)])
    ribbon(f, line, (-9.6, 0.0, 9.6), 9.0, 3.2, "rind", step=9.6)
    return f.finish(13.0, heart=ROOM)


def coffee_bean():
    """One roasted coffee bean, as it is drawn over every cafe: a long round loaf, flat on one side, with a deep bent crease down the whole of the flat side. The crystal is in the crease."""
    f = Figure()
    long, wide, fat = 104.0, 72.0, 46.0
    lean = 0.42
    e = X * math.sin(lean) + Y * math.cos(lean)          # along the bean
    s = X * math.cos(lean) - Y * math.sin(lean)
    crease = lambda v: 13.0 * math.sin(v / long * math.pi * 1.02)
    gap = lambda v: 13.5 * math.sqrt(max(0.0, 1.0 - (v / (long * 0.95)) ** 2)) + 1.5
    for v in np.arange(-long + 6.0, long - 2.0, 9.6):          # the flat side, a little swollen
        half = wide * math.sqrt(max(0.0, 1.0 - (v / long) ** 2))
        for lo, hi in ((-half, crease(v) - gap(v)), (crease(v) + gap(v), half)):
            m = max(1, round((hi - lo) / 9.8))
            for j in range(m):
                u = lo + (hi - lo) * (j + 0.5) / m
                q = (u / wide) ** 2 + (v / long) ** 2
                n = W.unit(F + s * 0.55 * u / wide + e * 0.4 * v / long)
                f.plate(e * v + s * u + F * (5.0 + 9.0 * (1.0 - q)), n, e, ((hi - lo) / m * 0.95, 3.4, 9.1), "face", root=abs(v) < 6.0 and j == (m - 1 if hi < half else 0))
        for side in (-1.0, 1.0):          # the walls of the crease
            if abs(v) > long * 0.93:
                continue
            for k in range(2):
                f.plate(e * v + s * (crease(v) + side * gap(v) * (0.92 - 0.30 * k)) + F * (5.0 - 9.0 * k), W.unit(s * -side + F * 0.3), e, (8.6, 3.0, 9.1), "crease")
    rows = 12
    for g in range(rows):          # the round side
        th = math.pi * (g + 0.5) / rows
        ring = math.sin(th)
        n = max(3, round(math.pi * math.sqrt((wide ** 2 + fat ** 2) / 2) * ring / 10.2))
        for i in range(n):
            a = math.pi * (i + 0.5) / n
            p = e * long * math.cos(th) + (s * wide * math.cos(a) - F * fat * math.sin(a)) * ring
            d = e * math.cos(th) / long + (s * math.cos(a) / wide - F * math.sin(a) / fat) * ring
            t = W.unit(-e * long * math.sin(th) + (s * wide * math.cos(a) - F * fat * math.sin(a)) * math.cos(th))
            nn = W.unit(d)
            f.plate(p + F * 3.0, W.unit(nn - t * float(nn @ t)), t, (math.pi * math.sqrt(wide * wide * math.sin(a) ** 2 + fat * fat * math.cos(a) ** 2) * ring / n * 0.95, 3.4, 9.4 * long * math.pi / rows / 2 / 9.4 * math.sqrt((math.sin(th)) ** 2 + (wide / long * math.cos(th)) ** 2) * 1.9), "round side")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "UnderTheLotus": (under_the_lotus, "a thick round slice run through by six big drop-shaped holes, two smaller ones and a round one in the middle",
        "It breathes through the mud, one tunnel at a time. Each element is its own plant."),
    "CoffeeBean": (coffee_bean, "a long round loaf with one flat side and a deep bent crease down the middle of it",
        "It is a seed. It had other plans. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
