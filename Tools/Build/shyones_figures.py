#!/usr/bin/env python3
"""A leaf that folds, and a flower that melts the snow."""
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


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def says_sorry():
    """What a sensitive plant does when it is touched, in two pictures side by side: at the left a leaf like a double feather held up and wide open, every leaflet spread; at the right the same leaf with a grasshopper just landed on it, its leaflets folded flat together in pairs and its stalk dropped."""
    f = Figure()
    for i in range(15):
        f.plate(at(-91.0 + 13.0 * i, -106.0 + 1.2 * math.sin(1.9 * i)), NEAR, UP, (12.4, 44.0, 11.0), "ground")
    def plant(x, shut):
        chain(f, ((x, -100.0), (x + 2.0, -60.0), (x, -22.0)), 6.4, 5.0, "stem", 6.0, step=9.0)
        for g, y in ((-1.0, -66.0), (1.0, -48.0)):                       # thorns
            f.plate(at(x + 6.0 * g, y), NEAR, W.unit(at(g, -0.4)), (2.4, 2.4, 9.0), "thorn")
        if not shut:
            top = (x, 14.0)
            chain(f, ((x, -22.0), top), 4.6, 4.0, "stalk", 4.4, step=8.0)
            fans = ((-1.15, 48.0), (-0.42, 66.0), (0.42, 66.0), (1.15, 48.0))
        else:
            top = (x + 13.0, -40.0)
            chain(f, ((x, -22.0), (x + 6.0, -26.0), top), 4.6, 4.0, "stalk", 4.4, step=7.0)
            fans = ((2.05, 40.0), (2.5, 50.0), (2.95, 52.0), (3.4, 44.0))
        for a, L in fans:
            d = at(math.sin(a), math.cos(a))
            e = W.unit(np.cross(d, NEAR))
            T = at(*top)
            n = round(L / 7.4)
            for m in range(n):
                p = T + d * (5.0 + L * (m + 0.5) / n)
                f.plate(p, NEAR, d, (2.8, 3.0, L / n * 0.95), "rib")
                w = (17.0 if L > 60.0 else 14.0) * math.sin(math.pi * (0.16 + 0.8 * (m + 0.5) / n)) ** 0.6
                if m < 1:
                    continue
                for g in (-1.0, 1.0):
                    if shut:                                             # folded forward, two and two, like hands
                        u = W.unit(d + e * 0.12 * g)
                        f.plate(p + e * 2.8 * g + d * 5.0, e * g, u, (6.0, 2.2, 11.0), "leaflet")
                    else:
                        u = W.unit(e * g + d * 0.22)
                        f.plate(p + u * (2.4 + w / 2), NEAR, u, (5.2, 2.6, w), "leaflet")
    plant(-46.0, False)
    plant(38.0, True)
    H = at(38.0, -15.0, 4.0)                                             # the grasshopper, on the top of the stem, the one who did it
    for x, h in ((-13.0, 5.0), (-8.0, 7.6), (-3.0, 9.0), (2.0, 10.0), (7.0, 11.0), (12.0, 12.0)):
        f.plate(H + at(x, 4.0 + 0.3 * x), NEAR, UP, (4.8, 9.0, h), "hopper")
    f.plate(H + at(12.0, 11.0, 5.0), NEAR, UP, (3.4, 2.6, 3.4), "eye")
    for z in (6.0, -6.0):
        chain(f, ((38.0 + 2.0, -13.0), (38.0 - 13.0, 8.0)), 5.0, 3.4, "leg", 3.0, step=8.0, z=4.0 + z)
        chain(f, ((38.0 - 14.0, 7.0), (38.0 - 18.0, -18.0)), 2.6, 2.2, "leg", 2.4, step=8.0, z=4.0 + z)
        chain(f, ((38.0 + 14.0, 4.0), (38.0 + 26.0, 15.0)), 1.9, 1.7, "feeler", 1.9, step=8.0, z=4.0 + z * 0.4)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def brings_its_own_spring():
    """A skunk cabbage in flower in the snow: a fat pointed hood, open down its near side to show the round knob of small flowers inside, standing in a round hole that its own warmth has melted in deep snow, the first rolled leaf coming up beside it, thin threads of warm air rising, and snow lying everywhere else."""
    f = Figure()
    for i in range(13):                                                  # the snow, cut across the middle, with the warm hollow in it
        for j in range(3):
            x = -90.0 + 15.0 * i
            z = -34.0 + 26.0 * j
            r = math.hypot(x / 1.15, z - 4.0)
            if r < 45.0 or (z > 0.0 and abs(x) < 52.0):
                continue
            top = -46.0 + 5.0 * math.sin(0.06 * x + 0.8 * j) - (16.0 if r < 58.0 else 0.0)
            f.plate(at(x, (top - 98.0) / 2, z), UP, RIGHT, (25.0, top + 98.0, 14.4), "snow")
    for i in range(15):                                                  # wet black ground
        f.plate(at(-91.0 + 13.0 * i, -104.0, 0.0), UP, RIGHT, (90.0, 10.0, 12.4), "ground")
    n = 16
    for i in range(n):                                                   # the hood, open towards you, its tip twisted over
        a = TAU * (i + 0.5) / n
        o = at(math.cos(a), 0.0, math.sin(a))
        if math.sin(a) > 0.62:
            continue
        for m in range(6):
            q = (m + 0.5) / 6
            r = 30.0 * math.sin(math.pi * (0.2 + 0.72 * q)) ** 0.9
            r1 = 30.0 * math.sin(math.pi * (0.2 + 0.72 * (q + 0.02))) ** 0.9
            t = at(-math.sin(a), 0.0, math.cos(a))
            u = W.unit(UP * (0.02 * 112.0) + o * (r1 - r) + RIGHT * 0.5 * q * q)
            f.plate(at(12.0 * q ** 3, -96.0 + 112.0 * q) + o * r, W.unit(np.cross(t, u)), u, (max(3.0, TAU * r / n * 0.94), 5.0, 112.0 / 6 * 0.98), "hood")
    chain(f, ((10.0, 14.0), (16.0, 26.0), (26.0, 32.0)), 13.0, 5.0, "hood", 9.0, step=6.0)
    orb(f, 0.0, -56.0, 2.0, 14.0, "knob", 4.0)
    chain(f, ((0.0, -96.0), (0.0, -72.0)), 9.0, 8.0, "knob", 8.0, step=8.0, z=2.0)
    for m in range(6):                                                   # the leaf, still rolled
        f.plate(at(46.0 + 0.8 * m, -94.0 + 11.0 * m, 8.0), NEAR, W.unit(at(0.08, 1.0)), (13.0 - 2.0 * abs(m - 2) ** 1.2, 11.0 - 1.4 * m, 10.6), "leaf")
    for x, y in ((-26.0, 44.0), (-4.0, 52.0), (48.0, 50.0)):             # warm air
        chain(f, ((x, y), (x + 7.0, y + 14.0), (x - 3.0, y + 28.0), (x + 5.0, y + 42.0)), 3.6, 2.8, "warmth", 3.0, step=7.6)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SaysSorry": (says_sorry, "A sensitive plant before and after a touch: one leaf spread wide, one folded and dropped with a grasshopper just landed.", "It is over it in ten minutes. Each element is its own plant."),
    "BringsItsOwnSpring": (brings_its_own_spring, "A skunk cabbage in flower, standing in the hole it has melted in the snow.", "The only stove in the wood. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
