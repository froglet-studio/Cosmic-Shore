#!/usr/bin/env python3
"""From foot to top: a stag's year, a mountain's floors, a dolphin's question."""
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


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def antler_year():
    """A stag's antlers through one year, four heads face on: in spring two knobs, in early summer thick blunt forks still growing in their skin, in autumn the whole branched crown with sharp points, and in winter a bare head over two antlers lying where they fell."""
    f = Figure()

    def head(x, y):
        half = [(0.0, 21.0), (8.0, 20.0), (13.0, 11.0), (11.0, -3.0), (7.6, -14.0), (8.4, -23.0), (4.0, -28.0)]
        shape(f, half + [(-a, b) for a, b in reversed(half[1:])], x, y, 1.12, "head", deep=6.0, step=3.3, holes=((6.4, 4.6, 4.3), (-6.4, 4.6, 4.3)))
        for s in (-1.0, 1.0):
            f.plate(at(x + 7.2 * s, y + 5.2, 6.0), NEAR, UP, (3.0, 2.6, 3.0), "eye")
            for w, r, L in ((6.6, 6.6, 6.0), (8.2, 13.0, 6.4), (4.8, 19.0, 5.6)):    # an ear, out to the side
                d = W.unit(at(s, 0.18))
                f.plate(at(x + 13.6 * s, y + 13.0) + d * r, W.unit(NEAR + UP * 0.3), d, (w, 2.8, L), "ear")
        f.plate(at(x, y - 24.0, 9.0), W.unit(NEAR + UP * 0.2), RIGHT, (6.6, 3.0, 9.0), "nose")

    def antler(x, y, s, k, w, lines, part, turn=0.0):
        c, q = math.cos(turn), math.sin(turn)
        for way in lines:
            for (x0, y0), (x1, y1) in zip(way, way[1:]):
                a, b = ((x + k * (s * u * c - v * q), y + k * (s * u * q + v * c)) for u, v in ((x0, y0), (x1, y1)))
                bar(f, at(*a, 1.0), at(*b, 1.0), w, w, part, 7.0)
    full = [[(5.0, 21.0), (12.0, 29.0), (22.0, 36.0), (28.0, 47.0), (27.0, 60.0), (20.0, 71.0)],
            [(11.0, 30.0), (4.5, 38.0), (4.0, 46.0)], [(22.5, 38.0), (14.5, 45.0), (12.5, 53.0)], [(28.0, 49.0), (37.0, 56.0), (39.0, 65.0)], [(27.0, 61.0), (32.0, 68.0), (32.0, 77.0)]]
    grow = [[(5.0, 21.0), (12.0, 29.0), (19.0, 36.0), (22.0, 47.0)], [(12.0, 31.0), (6.0, 38.0)], [(22.0, 46.0), (29.0, 53.0)]]
    for x, y in ((-50.0, 24.0), (50.0, 12.0), (-50.0, -86.0), (50.0, -56.0)):
        head(x, y)
    for s in (-1.0, 1.0):
        antler(-50.0, 28.0, s, 1.0, 6.4, [[(6.0, 21.5), (7.6, 28.5)]], "antler")
        antler(50.0, 16.0, s, 1.0, 5.4, grow, "antler")
        antler(-50.0, -77.5, s, 0.86, 3.2, full, "antler")
    antler(114.0, -112.0, 1.0, 0.76, 3.0, full, "antler", 1.50)   # and two on the ground
    antler(-14.0, -112.0, -1.0, 0.76, 3.0, full, "antler", -1.50)
    arrow(f, at(-14.0, 30.0), at(8.0, 30.0), "arrow")
    arrow(f, at(12.0, -36.0), at(-12.0, -46.0), "arrow")
    arrow(f, at(-8.0, -74.0), at(14.0, -74.0), "arrow")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def mountain_floors():
    """A mountain from its foot to its top, pulled apart into five floors: a wood of round leafy trees, a wood of pointed firs, a meadow with grass, flowers and a goat, a floor of bare broken rock, and a cap of snow, with an eagle turning in the air beside it."""
    f = Figure()

    def half(y):                                                  # how wide it is at a height
        return 5.0 + 92.0 * max(0.0, 1.0 - (y + 104.0) / 208.0) ** 1.12

    def deep(y):
        return -0.16 * (y + 104.0)

    def ledge(y, part, rows=3):
        w = half(y)
        n = round(2.0 * w / 7.6)
        for i in range(n):
            x = -w + 2.0 * w * (i + 0.5) / n
            for g in range(rows):
                f.plate(at(x, y + 1.2 * math.sin(1.7 * i + g), deep(y) + 9.0 - 7.4 * g), UP, RIGHT, (6.8, 4.0, 2.0 * w / n * 0.93), part)

    def wall(y0, y1, part, rough, thick=4.6, size=7.2):
        rng = np.random.default_rng(int(y0) + 500)
        m = max(1, round((y1 - y0) / size))
        for j in range(m):
            y = y0 + (y1 - y0) * (j + 0.5) / m
            w = half(y)
            n = max(1, round(2.0 * w / size))
            for i in range(n):
                x = -w + 2.0 * w * (i + 0.5) / n
                k = rough * float(rng.uniform(-1.0, 1.0))
                ridge = 9.0 * (1.0 - abs(x) / w)                  # it stands out toward you in the middle
                f.plate(at(x, y, deep(y) + ridge + 4.0 * k), W.unit(NEAR + RIGHT * (0.45 * math.copysign(1.0, x) + k) + UP * (0.25 + 0.6 * k)), UP, (2.0 * w / n * 0.90, thick, (y1 - y0) / m * 0.90), part)
    ledge(-104.0, "foot")
    for row, (n, y, r) in enumerate(((8, -83.0, 8.8), (7, -69.0, 7.6))):   # the leafy wood
        w = half(y) - 6.0
        for i in range(n):
            x = -w + 2.0 * w * i / (n - 1)
            orb(f, x, y + 1.6 * math.sin(2.1 * i + row), deep(y) + 5.0 - 7.0 * row, r, "crown")
            if row == 0:
                f.plate(at(x, -97.0, deep(y) + 7.0), NEAR, UP, (4.0, 4.0, 9.6), "trunk")
    ledge(-54.0, "ledge")
    n = 7
    w = half(-54.0) - 8.0
    for i in range(n):                                            # the firs
        x = -w + 2.0 * w * i / (n - 1)
        z = deep(-54.0) + 5.0 - 6.0 * (i % 2)
        f.plate(at(x, -48.6, z), NEAR, UP, (3.2, 3.2, 5.0), "trunk")
        for j in range(4):
            v = 9.4 - 2.1 * j
            for s in (-1.0, 1.0):
                f.plate(at(x + s * v * 0.46, -43.0 + 6.6 * j - v * 0.3, z), W.unit(NEAR + UP * 0.2), W.unit(at(s, -0.8)), (4.8, 3.0, v * 1.05), "fir")
    ledge(12.0, "ledge")
    for i, x in enumerate((-42.0, -30.0, -18.0, 24.0, 40.0)):      # grass and flowers
        z = deep(12.0) + 4.0
        if i % 2 == 0:
            for g in (-1.0, 0.0, 1.0):
                d = W.unit(at(0.5 * g, 1.0))
                f.plate(at(x + 2.4 * g, 15.4, z) + d * 4.6, NEAR, d, (2.0, 1.8, 8.6), "grass")
        else:
            f.plate(at(x, 18.4, z), NEAR, UP, (1.8, 1.8, 7.0), "stalk")
            for k in range(5):
                a = TAU * k / 5 + 0.3
                d = at(math.cos(a), math.sin(a))
                f.plate(at(x, 26.6, z) + d * 3.7, NEAR, d, (3.2, 1.8, 4.4), "flower")
    gx, gy, gz = 4.0, 25.0, deep(12.0) + 4.0                       # the goat
    body(f, [at(gx - 10.0, gy + 1.0, gz), at(gx - 5.0, gy + 1.0, gz), at(gx + 3.0, gy + 0.6, gz), at(gx + 10.0, gy + 0.4, gz)], [3.4, 5.4, 5.0, 3.0], [2.8, 4.2, 4.2, 2.6], 5, 9, "goat", thick=2.2)
    bar(f, at(gx - 9.0, gy + 5.6, gz), at(gx - 11.6, gy + 10.0, gz), 4.8, 4.0, "goat", 9.0)
    f.plate(at(gx - 15.4, gy + 11.0, gz), NEAR, W.unit(at(-1.0, -0.4)), (4.2, 3.8, 6.8), "goat")
    for k, (dx, dy, a) in enumerate(((-11.4, 15.6, 1.9), (-9.6, 19.6, 0.75), (-5.6, 20.4, -0.35))):
        f.plate(at(gx + dx, gy + dy, gz), NEAR, at(math.cos(a), math.sin(a)), (2.4 - 0.2 * k, 2.4, 4.6), "horn")
    for dx in (-6.4, -3.0, 4.4, 7.8):
        f.plate(at(gx + dx, gy - 7.8, gz), NEAR, UP, (2.0, 2.2, 7.0), "goat")
    wall(55.0, 73.0, "rock", 0.65, 5.4, 6.6)
    wall(85.0, 107.0, "snow", 0.04, 5.0, 5.6)
    ledge(83.0, "snow", 2)
    for s in (-1.0, 1.0):                                         # the mountain's own outline, craggy, joining the floors
        ys = [-104.0 + 9.4 * k for k in range(20)]
        pts = [at(s * (half(y) + 5.0 + 2.6 * math.sin(2.4 * k + s)), y, deep(y)) for k, y in enumerate(ys)]
        for a, b in zip(pts, pts[1:]):
            f.plate((a + b) * 0.5, NEAR, W.unit(b - a), (3.6, 5.0, float(np.linalg.norm(b - a)) * 0.94), "edge")
    ex, ey = -74.0, 60.0                                          # the eagle
    body(f, [at(ex + 9.0, ey - 2.0), at(ex + 4.0, ey - 0.6), at(ex - 3.0, ey), at(ex - 9.0, ey + 0.6)], [1.8, 3.4, 3.8, 2.0], [1.8, 3.2, 3.6, 2.0], 3, 7, "eagle", thick=2.0)
    f.plate(at(ex - 12.6, ey + 0.4), NEAR, RIGHT, (1.8, 1.8, 3.4), "bill")
    for g in (-1.0, 0.0, 1.0):
        d = W.unit(at(1.0, -0.2 + 0.35 * g))
        f.plate(at(ex + 11.0, ey - 2.6 + 1.6 * g) + d * 3.0, NEAR, d, (2.4, 1.8, 6.4), "tail")
    for s in (-1.0, 1.0):
        for i in range(5):
            r = 5.0 + 5.0 * i
            c = 9.6 - 1.0 * i
            f.plate(at(ex + 1.2 * i * 0.6, ey + s * r * 0.86 + 1.0, 0.32 * r), W.unit(NEAR - UP * 0.35 * s), RIGHT, (4.4, 2.0, c), "wing")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def asking_the_dark():
    """A dolphin finding a fish with its voice: the dolphin at the left with its bulging brow, its beak and its curved fin, wide bows of sound going out from its brow, larger and larger, to a fish at the right, and small bows coming back from the fish."""
    f = Figure()
    C = (-58.0, 18.0)
    way = [(-88.0, -14.0), (-83.0, -6.0), (-75.0, 4.0), (-64.0, 13.0), (-51.0, 18.0), (-38.0, 18.0), (-28.0, 14.0), (-24.0, 12.0)]
    body(f, [at(*p) for p in way], [2.8, 5.0, 9.0, 13.0, 14.8, 13.2, 9.0, 4.4], [2.4, 4.0, 7.6, 11.4, 12.6, 11.0, 7.4, 3.8], 17, 19, "dolphin", thick=2.8,
         skip=lambda p: math.hypot(float(p @ RIGHT) + 33.0, float(p @ UP) - 15.0) < 3.4 and float(p @ NEAR) > 0.0)
    f.plate(at(-33.0, 15.0, 9.6), NEAR, RIGHT, (2.4, 2.6, 2.4), "eye")
    for z in (-2.2, 2.2):                                         # the beak, two jaws
        for g, w, L in ((1.4, 3.0, 17.0), (-2.6, 2.4, 14.0)):
            bar(f, at(-22.0, 9.4 + g, z), at(-22.0 + L, 7.4 + g, z), w, 3.6, "beak", 5.8)
    for i in range(5):                                            # the fin on its back, swept
        w = 19.0 - 3.6 * i
        for g in (-0.5, 0.5):
            f.plate(at(-55.0 - 2.6 * i + g * w * 0.5, 30.4 + 3.6 * i), NEAR, RIGHT, (3.4, 3.2, w * 0.48), "fin")
    for z in (-1.0, 1.0):                                         # flippers
        for i in range(4):
            f.plate(at(-44.0 - 4.0 * i, 3.0 - 4.6 * i, z * (8.0 + 2.0 * i)), W.unit(NEAR * z + RIGHT * 0.3), W.unit(at(-0.8, -1.0, 0.4 * z)), (7.6 - 1.2 * i, 2.6, 5.6), "flipper")
        for i in range(4):                                        # flukes
            f.plate(at(-91.0 - 2.0 * i, -18.0 - 1.4 * i, z * (3.0 + 4.6 * i)), W.unit(at(-0.75, 1.0)), W.unit(at(-0.4, -0.3, z)), (9.0 - 1.4 * i, 2.6, 5.0), "fluke")

    def bow(cx, cy, r, a0, spread, w, part, tile=6.4):
        k = max(3, round(2.0 * spread * r / tile))
        for i in range(k):
            a = a0 - spread + 2.0 * spread * (i + 0.5) / k
            f.plate(at(cx + r * math.cos(a), cy + r * math.sin(a)), NEAR, at(-math.sin(a), math.cos(a)), (w, 3.0, 2.0 * spread * r / k * 0.92), part)
    for i, r in enumerate((37.0, 51.0, 65.0)):
        bow(-24.0, 12.0, r, -0.20, 0.72, 4.4 - 0.4 * i, "out")
    fx, fy = 88.0, -10.0
    body(f, [at(fx - 14.0, fy), at(fx - 9.0, fy), at(fx, fy), at(fx + 8.0, fy), at(fx + 12.0, fy)], [2.2, 5.6, 7.4, 4.6, 2.0], [1.8, 3.6, 4.6, 3.0, 1.6], 7, 12, "fish", thick=2.2,
         skip=lambda p: math.hypot(float(p @ RIGHT) - fx + 8.6, float(p @ UP) - fy - 1.4) < 2.9 and float(p @ NEAR) > 0.0)
    f.plate(at(fx - 8.6, fy + 1.4, 3.8), NEAR, RIGHT, (2.0, 2.0, 2.0), "eye")
    for g in (-1.0, 0.0, 1.0):
        d = W.unit(at(1.0, 0.75 * g))
        f.plate(at(fx + 13.0, fy + 2.6 * g) + d * 4.6, NEAR, d, (3.0, 2.0, 8.0), "tail")
    for r in (15.0, 22.0, 29.0):                                  # the answer, thin and dashed
        bow(fx - 6.0, fy - 2.0, r, math.pi - 0.18, 0.62, 2.2, "back", 5.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AntlerYear": (antler_year, "A stag's antlers through one year in four heads: two knobs, thick forks in their skin, the whole crown, and a bare head over two shed antlers", "It makes the whole thing again every year, a little larger. Each element is its own plant."),
    "MountainFloors": (mountain_floors, "A mountain pulled apart into its floors: leafy trees, firs, a meadow with a goat, bare rock, a cap of snow, an eagle beside it", "To climb it is to walk a thousand miles north in a morning. Each element is its own plant."),
    "AskingTheDark": (asking_the_dark, "A dolphin finding a fish by sound: wide bows going out from its brow and small ones coming back", "It says one thing over and over, and the sea tells it everything. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
