#!/usr/bin/env python3
"""Barnacles and the tide, and an elephant's well."""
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


def comes_and_goes():
    """What barnacles do about the tide, in two pictures one over the other on the same rock: above, the tide is out and three cone-shaped shells stand shut, two plates closed over the top like a lid; below, the water is over them, the lids are open and out of each a fan of curled feathery legs sweeps for food, with crumbs drifting past."""
    f = Figure()
    def rock(y):
        for i in range(15):
            f.plate(at(-91.0 + 13.0 * i, y + 2.4 * math.sin(1.3 * i), -2.0), NEAR, UP, (12.4, 50.0, 17.0), "rock")
    def shell(x, y, k, wide):
        """A cone of upright plates with its top cut off."""
        n = 9
        for i in range(n):
            a = TAU * (i + 0.5) / n
            o = at(math.cos(a), 0.0, math.sin(a))
            p, q = at(x, y) + o * 25.0 * k, at(x, y + 34.0 * k) + o * 11.5 * k
            d = q - p
            L = float(np.linalg.norm(d))
            t = W.unit(at(-math.sin(a), 0.0, math.cos(a)))
            for m in range(2):
                s = (m + 0.5) / 2
                f.plate(p + d * s, W.unit(np.cross(d, t)), W.unit(d), ((25.0 - 13.5 * s) * k * 0.70, 4.4, L / 2 * 0.97), "shell")
        top = y + 34.0 * k
        for g in (-1.0, 1.0):
            if wide:                                                     # the doors, swung open
                f.plate(at(x + 12.0 * k * g, top + 6.0 * k), W.unit(at(1.0, -0.5 * g)), W.unit(at(0.45 * g, 1.0)), (13.0 * k, 3.4, 13.0 * k), "door")
            else:
                f.plate(at(x + 4.6 * k * g, top + 3.0 * k), W.unit(at(0.6 * g, 1.0)), W.unit(at(-1.0, 0.6 * g) * -g), (15.0 * k, 3.4, 11.0 * k), "door")
        if wide:
            for j in range(7):                                           # the legs, a fan that curls over to the right
                a = -0.75 + 0.27 * j
                L = (34.0 - 1.6 * abs(j - 3)) * k
                pts = []
                for s in (0.0, 0.35, 0.7, 1.0):
                    b = a + 0.85 * s * s
                    pts.append((x + math.sin(b) * L * s * 1.1, top + 2.0 + math.cos(b) * L * s * 1.1))
                chain(f, pts, 3.4 * k, 2.4, "feather", 3.0, step=6.4, z=3.0 * (-1.0) ** j)
    rock(16.0)
    for x, k in ((-58.0, 0.92), (2.0, 1.12), (62.0, 0.98)):
        shell(x, 25.0, k, False)
    rock(-100.0)
    for x, k in ((-58.0, 0.86), (2.0, 1.0), (62.0, 0.9)):
        shell(x, -91.0, k, True)
    for i in range(14):                                                  # the top of the water
        f.plate(at(-84.0 + 13.0 * i, -9.0 + 1.0 * math.sin(1.6 * i), -14.0), UP, RIGHT, (24.0, 3.4, 12.4), "water")
    for x, y in ((-86.0, -30.0), (-28.0, -34.0), (-24.0, -58.0), (33.0, -30.0), (36.0, -56.0), (92.0, -34.0)):
        f.plate(at(x, y, 4.0), NEAR, W.unit(at(0.6, 1.0)), (4.0, 4.0, 4.0), "crumb")
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def well_dug():
    """An elephant digging a well in a dry river bed, the ground cut open: the elephant side on at the left with its trunk reaching down a deep round hole it has dug to a pocket of water under the sand, heaps of dug sand either side, and a small antelope waiting its turn at the right."""
    f = Figure()
    H = 28.0                                                             # where the hole is
    for i in range(15):                                                  # the bed, cut, wet sand low down
        x = -91.0 + 13.0 * i
        d = abs(x - H)
        top = -38.0 + (12.0 * math.exp(-((d - 31.0) / 11.0) ** 2) if d > 18.0 else 0.0)
        if d < 14.0:
            top = -94.0
        n = 2 if top > -80.0 else 1
        for m in range(n):
            u, v = -112.0, top
            f.plate(at(x, u + (v - u) * (m + 0.5) / n, -4.0), NEAR, UP, (12.4, 42.0, (v - u) / n * 0.98), "sand")
    f.plate(at(H - 6.0, -88.0, 0.0), UP, RIGHT, (34.0, 6.0, 12.0), "water")
    f.plate(at(H + 6.6, -87.0, 0.0), UP, RIGHT, (34.0, 6.0, 12.0), "water")
    G = -38.0
    for x, b, u in ((-90.0, 38.0, 74.0), (-82.0, 32.0, 84.0), (-74.0, 29.0, 88.0), (-66.0, 28.0, 90.0), (-58.0, 28.0, 90.0), (-50.0, 28.0, 89.0), (-42.0, 29.0, 87.0), (-34.0, 32.0, 86.0), (-26.0, 36.0, 86.0)):
        for m in range(2):
            f.plate(at(x, G + b + (u - b) * (m + 0.5) / 2), NEAR, UP, (7.6, 40.0, (u - b) / 2 * 0.98), "elephant")
    for x, b, u in ((-18.0, 40.0, 92.0), (-10.0, 38.0, 92.0), (-2.0, 36.0, 86.0), (6.0, 34.0, 74.0), (13.0, 32.0, 58.0)):
        for m in range(2):
            f.plate(at(x, G + b + (u - b) * (m + 0.5) / 2, 4.0), NEAR, UP, (7.4, 30.0, (u - b) / 2 * 0.98), "elephant")
    for m, h in enumerate((30.0, 38.0, 34.0)):
        f.plate(at(-26.0 + 7.0 * m, G + 63.0 - 1.0 * m, 23.0), NEAR, W.unit(at(0.12, 1.0)), (6.6, 4.0, h), "ear")
    f.plate(at(2.0, G + 64.0, 21.0), NEAR, UP, (4.6, 3.0, 4.6), "eye")
    chain(f, ((18.0, G + 42.0), (27.0, G + 24.0), (28.0, G - 6.0), (26.0, G - 42.0)), 12.0, 7.0, "trunk", 11.0, step=7.0, z=4.0)
    f.plate(at(20.0, G + 24.0, 14.0), NEAR, W.unit(at(1.0, -0.5)), (4.4, 4.4, 20.0), "tusk")
    for x, z in ((-82.0, 12.0), (-66.0, -12.0), (-38.0, 12.0), (-24.0, -12.0)):
        chain(f, ((x, G + 32.0), (x, G + 1.0)), 15.0, 13.0, "leg", 14.0, step=8.0, z=z)
    chain(f, ((-95.0, G + 70.0), (-99.0, G + 46.0)), 4.0, 3.4, "tail", 4.0)
    A = at(80.0, G, 0.0)                                                 # the one who waits, looking at the hole
    for dx, b, u in ((14.0, 28.0, 41.0), (8.0, 26.0, 43.0), (2.0, 26.0, 43.0), (-4.0, 26.0, 44.0), (-10.0, 29.0, 58.0), (-15.6, 46.0, 66.0), (-21.0, 53.0, 64.0), (-26.0, 53.0, 60.0)):
        f.plate(A + at(dx, (b + u) / 2), NEAR, UP, (5.6, 12.0, u - b), "antelope")
    for z, s in ((3.0, -1.0), (-3.0, 1.0)):                              # the horns stand apart, one to each side
        chain(f, ((80.0 - 14.0 + 2.0 * s, G + 68.0), (80.0 - 13.0 + 9.0 * s, G + 80.0), (80.0 - 14.0 + 6.0 * s, G + 92.0)), 3.2, 2.4, "horn", 3.0, step=6.0, z=z)
    for x, z in ((12.0, 3.0), (7.0, -4.0), (-6.0, 4.0), (-10.0, -3.0)):
        chain(f, ((80.0 + x, G + 27.0), (80.0 + x, G + 2.0)), 3.8, 3.2, "leg", 3.6, step=7.0, z=z)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ComesAndGoes": (comes_and_goes, "Barnacles at low and at high tide: shut tight on the bare rock, then open under water with their feathery legs out.", "It stands on its head and kicks its dinner in. Each element is its own plant."),
    "WellDug": (well_dug, "An elephant digging down to water in a dry river bed, with an antelope waiting its turn.", "Everybody drinks from it afterwards. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
