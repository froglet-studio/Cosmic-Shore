#!/usr/bin/env python3
"""A lizard and its rock, and ants with a garden."""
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


def sun_time():
    """How a lizard keeps its heat, in two pictures one over the other: above, a low sun at the left and the lizard flat on top of a rock in the open; below, a high sun straight overhead and the same lizard down in the shade beside the rock, under its ledge."""
    f = Figure()
    def sun(x, y):
        orb(f, x, y, 0.0, 10.0, "sun", 3.0)
        for i in range(10):
            d = at(math.cos(TAU * i / 10), math.sin(TAU * i / 10))
            f.plate(at(x, y) + d * 19.0, NEAR, d, (3.6, 3.0, 9.0), "ray")
    def ground(y):
        for i in range(14):
            f.plate(at(-84.0 + 13.0 * i, y + 0.9 * math.sin(2.0 * i)), UP, RIGHT, (44.0, 7.0, 12.2), "ground")
    def lizard(x, y, g, z=10.0):
        """Side on, belly down, head up, a long tail out behind."""
        for dx, b, u in ((-14.0, 1.0, 9.0), (-8.0, 0.0, 11.4), (-2.0, 0.0, 12.4), (4.0, 0.0, 12.4), (10.0, 1.0, 12.6), (15.6, 5.0, 16.0), (21.4, 8.4, 19.4), (27.0, 9.6, 18.0), (32.0, 10.6, 16.0)):
            f.plate(at(x + g * dx, y + (b + u) / 2, z), NEAR, UP, (5.4, 14.0 if dx < 14.0 else 11.0, u - b), "lizard")
        f.plate(at(x + g * 24.0, y + 16.6, z + 6.8), NEAR, UP, (3.4, 3.0, 3.4), "eye")
        chain(f, ((x - g * 17.0, y + 5.0), (x - g * 32.0, y + 3.0), (x - g * 48.0, y + 5.0), (x - g * 60.0, y + 10.0)), 7.0, 2.8, "tail", 5.0, z=z)
        for dx, fx in ((11.0, 17.0), (-9.0, -4.0)):
            chain(f, ((x + g * dx, y + 5.0), (x + g * (dx - 4.0), y + 1.6), (x + g * fx, y - 1.6)), 3.8, 3.2, "leg", 3.4, z=z + 9.0)
    ground(12.0)
    for i in range(9):                                                   # the rock, smooth topped
        x = -30.0 + 12.4 * i
        h = 33.0 * math.sqrt(max(0.02, 1.0 - ((x - 20.0) / 62.0) ** 4))
        f.plate(at(x, 16.0 + h / 2), NEAR, UP, (11.8, 36.0 - 3.0 * (i % 2), h), "rock")
    lizard(20.0, 52.0, -1.0, 6.0)
    sun(-74.0, 46.0)
    ground(-96.0)
    for i in range(-1, 9):                                               # the same rock, its ledge standing out to the left
        x = -30.0 + 12.4 * i
        u = -92.0 + 42.0 * math.sqrt(max(0.02, 1.0 - ((x - 16.0) / 68.0) ** 6))
        b = -92.0 if i > 4 else -66.0
        if u - b > 3.0:
            f.plate(at(x, (u + b) / 2, -4.0), NEAR, UP, (11.8, 36.0 - 3.0 * (i % 2), u - b), "rock")
    lizard(-12.0, -91.0, -1.0, 8.0)
    sun(-20.0, -20.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def grows_its_supper():
    """Leafcutter ants at home, the ground cut open: a line of ants on top each holding a piece of leaf up like a sail, a shaft going down, and under the ground a round room filled with a knobbly ball of fungus, with small ants on it and the shaft joined to a second, lesser room."""
    f = Figure()
    def ant(x, y, k, z, sail):
        for dx, r in ((-8.0, 6.6), (-1.0, 4.0), (5.6, 5.6)):
            f.plate(at(x + k * dx, y + k * 5.0, z), NEAR, UP, (k * r, k * r, k * r), "ant")
        for dx, a in ((-4.0, -0.5), (-1.0, 0.0), (2.0, 0.5)):
            chain(f, ((x + k * dx, y + k * 3.6), (x + k * (dx + 6.0 * a), y - k * 1.0)), 1.9, 1.7, "antleg", 1.9, z=z + 3.4 * k)
        if sail:
            d = W.unit(at(-0.35, 1.0))                                   # a cut piece of leaf, held up like a sail
            e = W.unit(np.cross(d, NEAR))
            for m, h in enumerate((17.0, 27.0, 31.0, 28.0, 16.0)):
                f.plate(at(x + k * 6.0, y + k * 9.0, z) + d * 17.0 + e * 5.7 * (m - 2.0), NEAR, d, (5.4, 3.0, h), "sail")
    rooms = ((-24.0, -42.0, 44.0, 37.0), (58.0, -62.0, 27.0, 23.0))
    for i in range(15):                                                  # the earth, cut round the rooms and the shaft
        x = -91.0 + 13.0 * i
        cut = [(-112.0, 36.0)]
        for cx, cy, rx, ry in rooms:
            if abs(x - cx) < rx:
                h = ry * math.sqrt(1.0 - ((x - cx) / rx) ** 2)
                cut = [(cut[0][0], cy - h), (cy + h, cut[-1][1])]
        if 14.0 < x < 38.0 and len(cut) == 1:                            # the passage between the rooms
            cut = [(-112.0, -66.0), (-46.0, 36.0)]
        for u, v in cut:
            if abs(x + 26.0) < 6.0 and v > 0.0:                          # the shaft
                continue
            n = max(1, math.ceil((v - u) / 46.0))
            for m in range(n):
                if v - u > 4.0:
                    f.plate(at(x, u + (v - u) * (m + 0.5) / n, -6.0), NEAR, UP, (12.4, 40.0, (v - u) / n * 0.98), "earth")
    for cx, cy, r in ((-40.0, -56.0, 13.0), (-14.0, -58.0, 14.0), (-28.0, -38.0, 12.0), (58.0, -68.0, 12.0)):
        puffs(f, cx, cy, 2.0, r, "fungus", 7.0)
    ant(6.0, -38.0, 1.1, 10.0, False)
    ant(-52.0, -36.0, 1.1, 8.0, False)
    for x in (-72.0, 34.0, 80.0):
        ant(x, 41.0, 1.9, 8.0, x > 0.0)
    lit(f, clear=13.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SunTime": (sun_time, "How a lizard keeps its heat: on top of its rock under a low sun, below the ledge when the sun is high.", "A clock with four legs. Each element is its own plant."),
    "GrowsItsSupper": (grows_its_supper, "Leafcutter ants with their garden, the ground cut open: leaves carried in, fungus growing below.", "They have never eaten a leaf. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
