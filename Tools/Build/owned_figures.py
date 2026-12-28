#!/usr/bin/env python3
"""Four of a part again: four eyes, four shells, four homes."""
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


def ball(f, x, y, r, hole, part, step=4.7, deep=0.5):
    """The front of a ball facing you, square tiles in a round rim, left out wherever hole(u, v) in units of r says so."""
    k = int(r / step) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            u, v = i * step / r, j * step / r
            q = u * u + v * v
            if q > 0.86 or hole(u, v):
                continue
            m = W.unit(NEAR + RIGHT * u * deep + UP * v * deep)
            f.plate(at(x + r * u, y + r * v, r * deep * math.sqrt(1.0 - q)), m, W.unit(UP - m * float(m @ UP)), (step * 0.93, 2.8, step * 0.93), part)
    n = int(TAU * r / 7.0)
    for k in range(n):
        b = TAU * k / n
        u = RIGHT * math.cos(b) + UP * math.sin(b)
        f.plate(at(x, y, r * 0.10) + u * r, W.unit(NEAR + u), W.unit(np.cross(NEAR, u)), (4.6, 3.4, 6.6), part)


def four_eyes():
    """Four eyes looking at you, each with its own dark in the middle: a cat's upright slit between two lids, a goat's bar lying level, a cuttlefish's bent like a W, and a fly's two great domes of small windows with no pupil at all, on its own face over a pad of a mouth."""
    f = Figure()

    def lids(x, y, wide, tall, tilt=0.0):
        for g in (-1.0, 1.0):
            for row, off in ((0, 0.0), (1, 6.4)):
                n = 17
                for k in range(n):
                    q = (k + 0.5) / n * 2.0 - 1.0
                    X, Y = wide * q, g * ((tall + off) * (1.0 - abs(q) ** 2.2)) + tilt * q
                    d = W.unit(RIGHT * 1.0 + UP * (-g * (tall + off) * 2.2 * abs(q) ** 1.2 * math.copysign(1.0, q) + tilt) / wide)
                    f.plate(at(x + X, y + Y, 8.0 - 9.0 * q * q - 3.0 * row), W.unit(NEAR + UP * g * 0.2), d, (5.6, 3.6, 2 * wide / n * 1.02), "lid")
    ball(f, -62.0, 62.0, 37.0, lambda u, v: abs(u) < 0.25 * (1.0 - (v / 0.92) ** 2) if abs(v) < 0.92 else False, "iris")      # the cat's
    lids(-62.0, 62.0, 57.0, 40.0, 7.0)
    ball(f, 62.0, 62.0, 37.0, lambda u, v: abs(v) < 0.24 and abs(u) < 0.70, "iris")                                            # the goat's
    lids(62.0, 62.0, 57.0, 40.0)

    def bent(u, v):
        w = -0.02 + 0.24 * math.cos(u * 9.0)
        return abs(u) < 0.74 and abs(v - w) < 0.155
    ball(f, -62.0, -62.0, 42.0, bent, "iris")                                                                                  # the cuttlefish's
    for k in range(26):
        b = TAU * k / 26
        f.plate(at(-62.0 + 49.0 * math.cos(b), -62.0 + 46.0 * math.sin(b), -3.0), W.unit(NEAR + RIGHT * math.cos(b) * 0.4 + UP * math.sin(b) * 0.4), RIGHT * -math.sin(b) + UP * math.cos(b), (6.0, 4.0, 10.6), "lid")
    X, Y = 62.0, -62.0                                                                                                                  # the fly's, a whole face
    for g in (-1.0, 1.0):
        ex, ey, rx, ry = X + 33.0 * g, Y + 6.0, 28.0, 40.0
        for i in range(-6, 7):
            for k in range(-7, 8):
                x, y = 7.4 * (i + 0.5 * (k % 2)), 6.4 * k
                q = (x / rx) ** 2 + (y / ry) ** 2
                if q > 1.0:
                    continue
                m = W.unit(NEAR + RIGHT * x * 0.030 + UP * y * 0.020)
                f.plate(at(ex + x, ey + y, 24.0 * math.sqrt(1.0 - q)), m, W.unit(RIGHT + UP - m * float(m @ (RIGHT + UP))), (4.5, 4.0, 4.5), "window")
        string(f, [at(X + 3.4 * g, Y + 14.0, 14.0), at(X + 4.4 * g, Y + 2.0, 20.0)], [4.4, 5.4], 0.95, "feeler", step=5.0)
        string(f, [at(X + 6.0 * g, Y + 4.0, 21.0), at(X + 13.0 * g, Y - 4.0, 31.0)], [2.0, 2.0], 0.95, "feeler", step=5.0)
        for k in range(3):
            f.plate(at(X + (3.0 + 6.0 * k) * g, Y + 50.0 - 1.5 * k, 2.0), NEAR, W.unit(UP + RIGHT * 0.25 * g * k), (2.0, 2.0, 10.0), "bristle")
    for y in (30.0, 24.0, -10.0, -17.0, -24.0, -31.0):
        for k in (-1, 0, 1):
            f.plate(at(X + 5.4 * k * (1.0 if y > 0 else 1.3), Y + y, 12.0), NEAR, UP, (5.0 if y > 0 else 6.6, 3.0, 5.8), "face")
    string(f, [at(X, Y - 34.0, 12.0), at(X, Y - 46.0, 16.0)], [8.0, 7.0], 0.95, "mouth", step=6.0)
    for g in (-1.0, 1.0):
        for k in range(3):
            f.plate(at(X + 8.0 * g, Y - 49.0 - 4.4 * k, 18.0), NEAR, W.unit(RIGHT - UP * 0.2 * g), (3.4, 4.0, 14.0), "mouth")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_shells():
    """Four shells: a scallop's ribbed fan with two ears, a nautilus sawn in half to show its rooms along a coil, a tall turret wound to a point, and a cowrie with its toothed slit."""
    f = Figure()
    x0, y0 = -64.0, 32.0                                         # the scallop
    for k in range(13):
        a = math.radians(6.0 + 168.0 * k / 12)
        far = 0.70 + 0.30 * math.sin(a) ** 0.8
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        high = k % 2 == 0
        for i in range(9):
            r = (13.0 + 7.6 * i) * far + 2.0
            f.plate(at(x0, y0, (9.0 if high else 3.0) * math.sin(math.pi * (i + 1.5) / 11) + 9.0 * math.sin(math.pi * (i + 1) / 11)) + v * r, NEAR, v, (r * math.radians(14.0) * (0.86 if high else 0.70), 3.4, 7.0 * far), "rib")
        f.plate(at(x0, y0, 5.0) + v * (81.0 * far + 2.0), NEAR, W.unit(np.cross(NEAR, v)), (4.0, 4.0, 10.0 if high else 6.0), "rib")
    for g in (-1.0, 1.0):
        for i in range(4):
            f.plate(at(x0 + g * (3.6 + 7.0 * i), y0 - 7.0 + 0.6 * i), NEAR, UP, (6.4, 3.6, 13.0), "ear")
    cx, cy = 60.0, 66.0                                          # the nautilus, cut
    turn = lambda a: 7.4 * math.exp(0.172 * a)
    a = 1.2
    while a < 3.86 * math.pi:
        r = turn(a)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        d = W.unit(RIGHT * (0.172 * math.cos(a) - math.sin(a)) + UP * (0.172 * math.sin(a) + math.cos(a)))
        step = min(8.0, 2.6 + r * 0.15)
        for z in (-5.0, 5.0):
            f.plate(at(cx, cy, z) + v * r, W.unit(np.cross(d, NEAR)), d, (9.0, 3.2, step * 0.95), "wall")
        a += step / (r * math.sqrt(1 + 0.172 ** 2))
    a = 1.6 * math.pi
    while a < 3.34 * math.pi:                                    # its rooms, each wall bowed
        lo, hi = turn(a - TAU), turn(a)
        ps = []
        for q in (0.10, 0.36, 0.64, 0.90):
            b = a - 0.26 * math.sin(math.pi * q)
            ps.append(at(cx, cy) + (RIGHT * math.cos(b) + UP * math.sin(b)) * (lo + (hi - lo) * q))
        for s, e in zip(ps, ps[1:]):
            f.plate((s + e) / 2, W.unit(np.cross(e - s, NEAR)), W.unit(e - s), (9.0, 2.6, float(np.linalg.norm(e - s)) * 0.94), "room")
        a += 0.46
    p0, p1 = at(-90.0, -112.0), at(-36.0, -14.0)                 # the turret
    d = W.unit(p1 - p0)
    e, L = W.unit(np.cross(d, NEAR)), float(np.linalg.norm(p1 - p0))
    a, y = 0.0, 0.0
    while y < L:
        r = 27.0 * (1.0 - y / L) ** 0.92 + 1.5
        t = y / (r * 0.62 + 2.0)
        n = max(5, int(TAU * r / 6.6))
        rise = r * 0.86 + 2.0
        for j in range(4):                                       # each turn bulges, with a dark seam under it
            q = (j + 0.5) / 4
            rr = r * (0.70 + 0.34 * math.sin(math.pi * q)) * (1.0 - 0.12 * q)
            for k in range(n):
                b = TAU * k / n
                u = e * math.cos(b) + NEAR * math.sin(b)
                f.plate(p0 + d * (y + rise * (0.92 * q + 0.10 * math.cos(b))) + u * rr, W.unit(u - d * 0.7 * math.cos(math.pi * q) * -1.0), W.unit(d - e * 0.0 + u * (0.5 * math.cos(math.pi * q))), (TAU * rr / n * 0.92, 2.8, rise / 4 * 0.84), "turn")
        y += rise
    for k in range(9):                                           # and its mouth
        b = TAU * k / 9
        f.plate(p0 - d * 8.0 + e * (6.0 + 17.0 * math.cos(b)) + d * 13.0 * math.sin(b) + NEAR * 20.0, NEAR, W.unit(-e * math.sin(b) * 17.0 + d * math.cos(b) * 13.0), (4.4, 3.4, 11.0), "lip")
    X, Y = 62.0, -64.0                                           # the cowrie, mouth to you
    for i in range(17):
        a = math.pi * (i + 0.5) / 17
        yy, rr = 47.0 * math.cos(a), 33.0 * math.sin(a) ** 0.8
        n = max(4, int(math.pi * rr / 6.0))
        for k in range(n):
            b = math.pi * (k + 0.5) / n
            x = rr * math.cos(b)
            slit = 4.0 * math.sin(yy * 0.045)
            if abs(x - slit) < 11.0 and abs(yy) < 45.0:
                continue
            m = W.unit(RIGHT * math.cos(b) + NEAR * math.sin(b) + UP * math.cos(a) * 0.7)
            f.plate(at(X + x, Y + yy, rr * 0.62 * math.sin(b)), m, W.unit(UP - m * float(m @ UP)), (math.pi * rr / n * 0.92, 3.0, 6.4), "cowrie")
    for i in range(12):
        yy = -36.0 + 72.0 * i / 11
        for g in (-1.0, 1.0):
            f.plate(at(X + 4.0 * math.sin(yy * 0.045) + 8.0 * g, Y + yy, 21.0 * math.sqrt(1 - (yy / 49.0) ** 2)), NEAR, W.unit(RIGHT + UP * 0.1 * g), (3.2, 4.0, 7.0), "tooth")
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def four_homes():
    """Four homes with nobody in: a spider's wheel of a web in a forked twig, a bees' comb of six-sided rooms hung from a bough, a bird's cup of sticks with three eggs, and a rabbit's hole running down through the ground to a round room."""
    f = Figure()
    x0, y0 = -62.0, 64.0                                         # the web
    n = 12
    R = [50.0 + 6.0 * math.sin(2.3 * k) for k in range(n)]
    ang = [TAU * (k + 0.3) / n for k in range(n)]
    spoke = [RIGHT * math.cos(a) + UP * math.sin(a) for a in ang]
    for k in range(n):
        m = int(R[k] / 8.0)
        for i in range(m):
            f.plate(at(x0, y0) + spoke[k] * (6.0 + (R[k] - 6.0) * (i + 0.5) / m), NEAR, spoke[k], (2.4, 2.4, (R[k] - 6.0) / m * 0.95), "spoke")
        for q in (0.22, 0.38, 0.54, 0.70, 0.86):
            a, b = at(x0, y0) + spoke[k] * R[k] * q, at(x0, y0) + spoke[(k + 1) % n] * R[(k + 1) % n] * q
            c = (a + b) / 2 + W.unit(at(x0, y0) - (a + b) / 2) * float(np.linalg.norm(b - a)) * 0.13
            for s, e in ((a, c), (c, b)):
                f.plate((s + e) / 2, NEAR, W.unit(e - s), (2.2, 2.2, float(np.linalg.norm(e - s)) * 0.92), "thread")
    for pts, w in (([at(x0 - 60.0, y0 - 58.0), at(x0 - 62.0, y0 - 10.0), at(x0 - 54.0, y0 + 40.0), at(x0 - 30.0, y0 + 62.0)], [6.0, 5.4, 4.6, 3.0]),
                   ([at(x0 - 60.0, y0 - 58.0), at(x0 - 18.0, y0 - 62.0), at(x0 + 30.0, y0 - 54.0), at(x0 + 58.0, y0 - 26.0)], [6.0, 5.4, 4.4, 3.0])):
        string(f, pts, w, 0.9, "twig", step=7.0)
    X, Y = 62.0, 62.0                                            # the comb
    hose(f, [at(X - 58.0, Y + 49.0), at(X, Y + 54.0), at(X + 56.0, Y + 50.0)], 6.4, 5.0, 17, "bough", around=9)
    s = 8.8
    for row in range(8):
        wide = [6, 7, 6, 7, 6, 5, 4, 3][row]
        for k in range(wide):
            x, y = X + s * math.sqrt(3.0) * (k - (wide - 1) / 2), Y + 38.0 - 1.5 * s * row
            for j in range(6):
                if j in (3, 4) and row and k + j - 3 < [6, 7, 6, 7, 6, 5, 4, 3][row - 1] and False:
                    continue
                b = math.radians(60.0 * j)
                u = RIGHT * math.cos(b) + UP * math.sin(b)
                f.plate(at(x, y) + u * (s * 0.866 - 1.3), u, W.unit(np.cross(NEAR, u)), (11.0, 2.0, s * 0.90), "cell")
    nx, ny = -62.0, -66.0                                        # the nest
    for i in range(7):
        q = i / 6
        r, y = 22.0 + 26.0 * q ** 0.6, ny - 24.0 + 33.0 * q
        n = int(TAU * r / 13.0)
        for k in range(n):
            b = TAU * (k + 0.5 * (i % 2)) / n
            u = RIGHT * math.cos(b) + NEAR * math.sin(b) * 0.8
            v = RIGHT * -math.sin(b) + NEAR * math.cos(b) * 0.8
            f.plate(at(nx, y) + u * r, W.unit(u - UP * 0.4), W.unit(v + UP * 0.42 * (-1.0 if (k + i) % 2 else 1.0)), (3.6, 3.0, 17.0), "stick")
    for x, z, t in ((-17.0, 2.0, 0.2), (3.0, -8.0, -0.1), (17.0, 8.0, 0.25)):
        shell(f, at(nx + x, ny + 13.0, z), W.unit(UP + RIGHT * t), RIGHT, NEAR, 14.0, 10.4, 10.4, 7, 13, "egg", thick=2.6)
    string(f, [at(nx - 58.0, ny - 38.0), at(nx - 14.0, ny - 31.0), at(nx + 30.0, ny - 34.0), at(nx + 56.0, ny - 22.0)], [7.0, 6.4, 5.4, 3.4], 0.9, "twig", step=7.0)
    for k in range(3):
        f.plate(at(nx + 40.0 + 8.0 * k, ny - 18.0 + 5.0 * k), NEAR, W.unit(UP + RIGHT * (0.3 * k - 0.2)), (6.0, 2.4, 13.0), "leaf")
    gx, gy = 62.0, -66.0                                         # the burrow, the ground cut open
    way = [(-42.0, 36.0), (-26.0, 16.0), (-4.0, 6.0), (4.0, -12.0), (14.0, -26.0)]

    def open_at(x, y):
        if math.hypot((x - 22.0) / 26.0, (y + 28.0) / 17.0) < 1.0:
            return True
        for (a, b), (c, d) in zip(way, way[1:]):
            t = min(1.0, max(0.0, ((x - a) * (c - a) + (y - b) * (d - b)) / ((c - a) ** 2 + (d - b) ** 2)))
            if math.hypot(x - a - t * (c - a), y - b - t * (d - b)) < 8.4:
                return True
        return False
    for i in range(-10, 11):
        for k in range(-9, 7):
            x, y = 5.6 * i, 5.6 * k
            if not open_at(x, y):
                f.plate(at(gx + x, gy + y, 1.2 * math.sin(i * 1.1 + k * 1.7)), NEAR, UP, (5.2, 4.0, 5.2), "earth")
    for i in range(-10, 11):
        for z in range(2):
            x = 5.6 * i
            if abs(x + 42.0) > 9.0:
                f.plate(at(gx + x, gy + 37.0, -7.0 - 7.0 * z), UP, NEAR, (5.2, 3.0, 6.4), "earth")
        if i % 2 == 0 and abs(5.6 * i + 42.0) > 11.0:
            f.plate(at(gx + 5.6 * i, gy + 43.0, -4.0), NEAR, W.unit(UP + RIGHT * 0.35 * math.sin(i * 2.0)), (2.4, 2.4, 11.0), "grass")
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourEyes": (four_eyes, "four rounds that look back: one split upright, one barred across, one crossed by a crooked line, and one all windows",
        "Hold still, and see which of them blinks. Each element is its own plant."),
    "FourShells": (four_shells, "a ribbed fan with ears, a coil sawn open on its rooms, a tower wound to a point, and a smooth back with a toothed smile",
        "Four houses, all built from the inside. Each element is its own plant."),
    "FourHomes": (four_homes, "a wheel of thread in a fork, a slab of six-sided rooms, a cup of sticks with three in it, and a crooked passage to a round room",
        "Nobody is in. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
