#!/usr/bin/env python3
"""Openings: a sinkhole, a smoking chimney in the deep sea, the floors of the air."""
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


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def ground_opens():
    """How a sinkhole comes about, in three steps from left to right: rain falling on whole ground and running down one crack in the rock, then a cave the water has eaten out under a thin roof with the grass still on it, then the roof fallen in, a pit open to the sky with a heap of broken rock and a pool at the bottom and a tree tipping over its edge."""
    f = Figure()
    B, T = -66.0, 14.0

    def gone(k, x, y):
        if k == 0:                                               # one crack, widening downward
            return abs(x - 3.0 * math.sin(0.22 * y)) < 3.0 and y > -44.0
        if k == 1:
            return (x / 21.0) ** 2 + ((y + 25.0) / 28.0) ** 2 < 1.0
        return abs(x) < 15.0 + 5.0 * math.sin(0.11 * y + 3.2) and y > -52.0 + 0.03 * x * x
    for k, cx in enumerate((-64.0, 0.0, 64.0)):
        n, m = 11, 14
        w, h = 58.0 / n, (T - B) / m
        for i in range(n):
            x = -29.0 + w * (i + 0.5)
            for j in range(m):
                y = B + h * (j + 0.5)
                if not gone(k, x, y):
                    f.plate(at(cx + x, y), NEAR, RIGHT, (h * 0.90, 5.0, w * 0.93), "rock")
            for g in range(4):                                   # the turf on top, going back
                if not gone(k, x, T - 2.0):
                    f.plate(at(cx + x, T + 1.8, -1.0 - 7.4 * g), UP, RIGHT, (6.8, 2.8, w * 0.93), "turf")

    def tree(x, y, lean, tall=15.0):
        u = W.unit(at(math.sin(lean), math.cos(lean)))
        o = at(x, y, -8.0)
        for i in range(3):
            f.plate(o + u * (tall / 3.0 * (i + 0.5)), NEAR, u, (3.8, 3.8, tall / 3.0 * 0.95), "trunk")
        c = o + u * (tall + 9.0)
        shell(f, c, UP, RIGHT, NEAR, 10.0, 10.0, 9.0, 6, 11, "crown", thick=2.6)
    tree(-83.0, T + 3.0, 0.0)
    tree(-19.0, T + 3.0, 0.0)
    tree(17.0, T + 3.0, 0.0, 11.0)
    tree(86.0, T + 3.0, 0.0)
    tree(44.5, T + 2.0, 0.72)                                    # tipping in
    # the cloud and its rain, over the first
    for dx, r in ((-13.0, 7.6), (-2.0, 10.6), (10.0, 8.0)):
        orb(f, -56.0 + dx, 66.0, 0.0, r, "cloud")
    for i in range(5):
        for r in range(3):
            x, y = -72.0 + 7.6 * i - 2.0 * r, 50.0 - 10.0 * r + (4.0 if i % 2 else 0.0)
            if y > 25.0 and not (x < -70.0 and y < 48.0):
                f.plate(at(x, y), NEAR, W.unit(at(-0.2, -1.0)), (1.9, 1.9, 6.4), "rain")
    for i in range(6):                                           # the water in the crack
        y = T - 5.0 - 9.0 * i
        f.plate(at(-64.0 + 3.0 * math.sin(0.22 * y), y, 1.0), NEAR, UP, (1.8, 1.8, 5.0), "rain")
    for i in range(5):                                           # and on the floor of the cave
        f.plate(at(-12.0 + 6.0 * i, -45.0, 2.0), UP, RIGHT, (6.0, 2.4, 5.6), "pool")
    for i in range(3):
        f.plate(at(-9.0 + 9.0 * i, -4.0 + 4.0 * (i == 1), 1.0), NEAR, UP, (2.2, 2.2, 6.4), "drip")
    for i, (x, y, a) in enumerate(((-9.0, -42.0, 0.5), (0.0, -44.0, -0.3), (9.0, -42.0, 0.9), (-4.0, -34.0, 1.2), (5.0, -33.0, -0.7), (0.0, -25.0, 0.3))):
        f.plate(at(64.0 + x, y, 2.0), W.unit(NEAR + UP * 0.4), W.unit(at(math.cos(a), math.sin(a))), (7.0, 6.0, 8.0), "fallen")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def sea_chimney():
    """A black smoker on the floor of the deep sea: two crooked stone chimneys, knobbed and narrowing to an open mouth, each pouring out a thick dark billow that swells as it climbs, a thicket of tube worms with feathered tips about their feet, and a crab on the rocks."""
    f = Figure()
    F = -72.0

    def chimney(cx, cz, top, r, bend, puffs):
        rows = round((top - F) / 7.2)

        def mid(q):
            return cx + bend * math.sin(2.6 * q), F + (top - F) * q, cz
        for i in range(rows):
            q = (i + 0.5) / rows
            x, y, z = mid(q)
            R = r * (1.0 - 0.70 * q ** 0.6) * (1.0 + 0.22 * math.sin(2.2 * i + cx)) + 1.6
            m = max(6, round(TAU * R / 6.6))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                d = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, y, z) + d * R * (1.0 + 0.10 * math.sin(3 * a + i)), d, UP, (TAU * R / m * 0.90, 3.4, (top - F) / rows * 0.92), "stone")
        for k in range(3):                                       # stubs on its sides
            q = 0.30 + 0.2 * k
            s = 1.0 if k % 2 else -1.0
            x, y, z = mid(q)
            o = r * (1.0 - 0.60 * q ** 0.7) + 4.0
            for j in range(2):
                f.plate(at(x + s * o + s * 2.0 * j, y + 5.6 * j, z + 2.0), NEAR, W.unit(at(0.35 * s, 1.0)), (5.6, 5.0, 5.8), "stone")
        x, y, z = mid(1.0)
        for dx, dy, R in puffs:
            shell(f, at(x + dx, y + dy, z), UP, RIGHT, NEAR, R * 0.9, R, R * 0.9, max(4, round(R * 0.5)), max(8, round(TAU * R / 7.2)), "smoke", thick=2.4)
    chimney(-44.0, -4.0, 20.0, 20.0, 7.0, ((2.0, 6.0, 5.4), (7.0, 16.0, 7.0), (15.0, 26.0, 8.6), (9.0, 38.0, 9.4), (28.0, 36.0, 9.6), (23.0, 52.0, 11.4), (44.0, 47.0, 11.0), (42.0, 66.0, 12.6), (63.0, 60.0, 12.0), (82.0, 73.0, 10.0)))
    chimney(40.0, -10.0, -10.0, 16.0, -6.0, ((1.0, 5.0, 4.4), (6.0, 13.0, 6.0), (14.0, 21.0, 7.6), (24.0, 30.0, 8.8), (38.0, 36.0, 9.0)))
    rng = np.random.default_rng(4)

    def worm(x, z, h, lean):
        u = W.unit(at(lean, 1.0))
        o = at(x, F, z)
        n = max(3, round(h / 6.4))
        for i in range(n):
            f.plate(o + u * h * (i + 0.5) / n, NEAR, u, (4.0, 3.6, h / n * 0.88), "tube")
        for k in (-1.0, 0.0, 1.0):
            v = W.unit(u + RIGHT * 0.55 * k)
            f.plate(o + u * (h + 1.0) + v * 4.2, NEAR, v, (3.0, 2.2, 7.4), "plume")
    for i in range(9):
        worm(-14.0 + 6.4 * i - (0.0 if i < 5 else -1.0), 17.0 + 4.0 * (i % 2), 16.0 + 14.0 * float(rng.random()) + (6.0 if 2 < i < 6 else 0.0), (i - 4) * 0.06)
    for i in range(4):
        worm(-90.0 + 7.0 * i, 10.0 + 3.0 * (i % 2), 14.0 + 10.0 * float(rng.random()), (i - 3) * 0.08)
    for i in range(20):                                          # the rough floor
        for g in range(5):
            x, z = -96.0 + 9.6 * i, -30.0 + 14.0 * g
            f.plate(at(x, F - 3.0 + 2.6 * math.sin(1.3 * i + 2.1 * g), z), W.unit(UP + RIGHT * 0.22 * math.sin(2.0 * i + g) + NEAR * 0.2 * math.cos(i + g)), RIGHT, (12.6, 3.6, 8.6), "floor")
    cx, cy, cz = 78.0, F + 19.0, 14.0                              # a crab
    orb(f, cx, F + 1.0, cz - 2.0, 12.0, "boulder", 3.4)
    body(f, [at(cx - 11.0, cy, cz), at(cx - 6.0, cy + 1.0, cz), at(cx, cy + 1.6, cz), at(cx + 6.0, cy + 1.0, cz), at(cx + 11.0, cy, cz)], [2.4, 5.6, 6.6, 5.6, 2.4], [2.0, 5.0, 6.0, 5.0, 2.0], 5, 9, "crab", thick=2.2)
    for s in (-1.0, 1.0):
        for k in range(3):
            bar(f, at(cx + s * (8.0 + k), cy - 2.0, cz - 5.0 + 5.0 * k), at(cx + s * (15.0 + 2.0 * k), cy + 2.4 - 2.0 * k, cz - 5.0 + 5.0 * k), 1.9, 1.9, "leg", 9.0)
            bar(f, at(cx + s * (15.6 + 2.0 * k), cy + 2.0 - 2.0 * k, cz - 5.0 + 5.0 * k), at(cx + s * (18.6 + 2.0 * k), cy - 7.4, cz - 5.0 + 5.0 * k), 1.9, 1.9, "leg", 9.0)
        bar(f, at(cx + s * 8.0, cy + 4.0, cz + 6.0), at(cx + s * 13.0, cy + 11.0, cz + 7.0), 2.8, 2.6, "claw", 9.0)
        bar(f, at(cx + s * 12.6, cy + 12.0, cz + 7.0), at(cx + s * 6.0, cy + 18.0, cz + 7.0), 4.6, 3.0, "claw", 9.0)
        bar(f, at(cx + s * 15.4, cy + 12.4, cz + 7.0), at(cx + s * 12.6, cy + 19.4, cz + 7.0), 2.6, 2.6, "claw", 9.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def sky_floors():
    """The air from bottom to top, floor over floor with a dashed line between: hills and two trees under heaped clouds with rain and a bird, then clear thin air, then shooting stars burning out, then the hanging curtain of the northern lights, and over all the moon and the stars."""
    f = Figure()
    X = 78.0

    def arch(x, k=1.0):
        return -5.0 * k * (x / X) ** 2
    for y in (-28.0, 14.0, 52.0):
        for i in range(21):
            x = -X + 2.0 * X * (i + 0.5) / 21
            if math.hypot(x, y) > 10.0:
                f.plate(at(x, y + arch(x)), NEAR, W.unit(at(1.0, -10.0 * x / X / X)), (1.8, 1.8, 4.8), "line")
    for i in range(24):                                          # the ground
        x = -X + 2.0 * X * (i + 0.5) / 24
        top = -88.0 + arch(x) + 13.0 * max(0.0, math.cos((x + 38.0) / 19.0)) * (abs(x + 38.0) < 30.0) + 7.0 * max(0.0, math.cos((x - 44.0) / 16.0)) * (abs(x - 44.0) < 25.0)
        n = max(1, round((top + 104.0) / 7.0))
        for j in range(n):
            f.plate(at(x, -104.0 + (top + 104.0) * (j + 0.5) / n), NEAR, RIGHT, ((top + 104.0) / n * 0.90, 5.0, 2.0 * X / 24 * 0.93), "ground")
    for x in (2.0, 16.0):
        for j in range(3):                                       # firs
            w = 7.6 - 2.0 * j
            for s in (-1.0, 1.0):
                f.plate(at(x + s * w * 0.42, -77.0 + 6.4 * j), NEAR, W.unit(at(s, -0.9)), (3.8, 3.0, w * 1.15), "tree")
        f.plate(at(x, -85.0), NEAR, UP, (2.6, 2.6, 6.4), "tree")
    for cx, cy, k in ((-42.0, -50.0, 1.0), (40.0, -46.0, 1.15)):
        for dx, dy, r in ((-14.0, 0.0, 6.4), (-3.0, 3.6, 9.0), (10.0, 0.8, 7.2)):
            orb(f, cx + dx * k, cy + dy * k, 0.0, r * k, "cloud")
    for i in range(5):
        for r in range(2):
            f.plate(at(28.0 + 6.4 * i - 2.0 * r, -62.0 - 8.6 * r), NEAR, W.unit(at(-0.25, -1.0)), (1.8, 1.8, 5.6), "rain")
    for bx, by, k in ((0.0, -52.0, 1.25), (2.0, -36.0, 0.9)):      # birds
        for s in (-1.0, 1.0):
            bar(f, at(bx, by), at(bx + s * 5.6 * k, by + 3.4 * k), 2.6, 2.0, "bird", 9.0)
            bar(f, at(bx + s * 5.8 * k, by + 3.4 * k), at(bx + s * 11.4 * k, by + 1.0 * k), 2.0, 2.0, "bird", 9.0)
    for cx, cy in ((-46.0, -8.0), (44.0, -4.0)):                  # a few wisps, high and thin
        for r in range(2):
            for i in range(4):
                f.plate(at(cx - 14.0 + 8.0 * i + 5.0 * r, cy + 5.6 * r + 1.6 * math.sin(1.5 * i)), NEAR, W.unit(at(1.0, 0.25 * math.cos(1.5 * i))), (2.0, 2.0, 7.0), "wisp")
    for sx, sy, k in ((-50.0, 26.0, 1.0), (8.0, 25.0, 0.8), (46.0, 23.0, 1.1)):   # shooting stars
        d = W.unit(at(-1.0, -0.55))
        orb(f, sx, sy, 0.0, 3.8 * k, "meteor", 2.2)
        for g in (-1.0, 0.0, 1.0):
            o = at(sx, sy) - d * 3.4 * k + W.unit(np.cross(NEAR, d)) * 2.9 * g * k
            for i in range(4 if g == 0.0 else 1):
                f.plate(o * 1.0 - d * 6.4 * k * (i + 0.5) + W.unit(np.cross(NEAR, d)) * (1.6 * g if g else 0.0), NEAR, W.unit(d - W.unit(np.cross(NEAR, d)) * 0.35 * g), (2.4 - 0.45 * i, 2.0, 5.6 * k), "tail")
    for i in range(28):                                          # the curtain
        q = (i + 0.5) / 28
        x = -72.0 + 144.0 * q
        z = 9.0 * math.sin(TAU * 2.4 * q)
        y0 = 60.0 + arch(x) + 3.4 * math.sin(TAU * 1.3 * q)
        h = 17.0 + 8.0 * math.sin(TAU * 3.7 * q + 1.0)
        t = W.unit(at(144.0, 0.0, 9.0 * TAU * 2.4 * math.cos(TAU * 2.4 * q)))
        n = 3 if h > 17.0 else 2
        for j in range(n):
            f.plate(at(x, y0 + h * (j + 0.5) / n, z), W.unit(np.cross(t, UP)), UP, (3.8 - 0.7 * j, 2.0, h / n * 0.93), "aurora")
    ring = [(9.0 * math.cos(a), 9.0 * math.sin(a)) for a in [math.radians(60.0 + 240.0 * i / 8) for i in range(9)]]
    for (x0, y0), (x1, y1) in zip(ring, ring[1:]):                # the moon
        bar(f, at(-46.0 + x0, 100.0 + y0), at(-46.0 + x1, 100.0 + y1), 4.4, 3.0, "moon", 9.0)
    for x, y in ((-14.0, 98.0), (12.0, 106.0), (34.0, 95.0), (58.0, 102.0)):
        for k in range(4):
            d = at(math.cos(TAU * k / 4), math.sin(TAU * k / 4))
            f.plate(at(x, y) + d * 3.2, NEAR, d, (1.9, 1.9, 4.8), "star")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "GroundOpens": (ground_opens, "How a sinkhole comes about in three steps: rain down a crack, a cave under a thin roof, the roof fallen in with a tree tipping over the edge", "The field was hollow for a thousand years before anyone heard it. Each element is its own plant."),
    "SeaChimney": (sea_chimney, "A black smoker in the deep sea: two crooked chimneys pouring out billows, tube worms and a crab at their feet", "Nothing here has ever needed the sun. Each element is its own plant."),
    "SkyFloors": (sky_floors, "The air from bottom to top: hills under rain clouds and birds, thin high air, shooting stars, the northern lights, the moon and stars", "Every floor of it is thinner than the last, and the top one has no roof. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
