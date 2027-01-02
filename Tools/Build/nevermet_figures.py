#!/usr/bin/env python3
"""The two ends of the world, day and night, and a bee's errand."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def ball(f, x, y, r, part, thick=3.0):
    shell(f, at(x, y), UP, RIGHT, NEAR, r, r, r, max(4, round(r / 1.9)), max(7, round(r * 1.05)), part, thick=thick)


def ray(f, a, b, part="light", w=2.4, gap=9.0):
    """A dashed line from a to b."""
    a, b = at(*a), at(*b)
    d = b - a
    L = float(np.linalg.norm(d))
    n = max(1, round(L / gap))
    for i in range(n):
        f.plate(a + d * (i + 0.5) / n, NEAR, W.unit(d), (w, 2.4, L / n * 0.72), part)


def lands_on(f, x, y, r, only=None):
    """Proud patches on the near side of a world."""
    for a, b, w in ((0.35, 0.5, 6.4), (0.1, 0.3, 6.0), (-0.35, 0.35, 5.0), (0.3, -0.45, 6.0), (-0.1, -0.6, 5.0), (-0.45, -0.3, 4.4)):
        o = W.unit(at(math.sin(b) * math.cos(a), math.sin(a), math.cos(b) * math.cos(a)))
        f.plate(at(x, y) + o * (r + 2.2), o, UP, (w * r / 17.0, 4.0, w * r / 17.0), "land")


NORTH = ((-168, 66), (-125, 70), (-92, 74), (-78, 66), (-62, 58), (-56, 50), (-70, 44), (-80, 30), (-81, 25), (-90, 29), (-97, 22), (-88, 16), (-78, 8), (-92, 13), (-106, 20), (-115, 30), (-124, 42), (-132, 56), (-152, 59))
SOUTH = ((-78, 8), (-60, 9), (-50, 0), (-35, -6), (-40, -22), (-55, -35), (-66, -50), (-73, -54), (-73, -35), (-71, -18), (-81, -5))
AFRICA = ((-17, 15), (-10, 30), (-2, 35), (11, 36), (32, 31), (43, 11), (51, 11), (40, -5), (35, -22), (27, -34), (18, -34), (12, -16), (9, 4), (-8, 5))
ASIA = ((-9, 37), (-9, 43), (0, 49), (8, 55), (5, 61), (18, 70), (40, 67), (70, 73), (105, 77), (140, 73), (178, 67), (160, 59), (142, 54), (130, 42), (121, 38), (121, 28), (108, 18), (103, 3), (98, 13), (90, 22), (79, 8), (72, 19), (60, 25), (57, 17), (45, 13), (35, 32), (28, 38), (14, 40), (3, 42))
AUSTRAL = ((114, -22), (130, -12), (142, -11), (153, -27), (149, -38), (138, -34), (116, -35))


def inside(p, poly):
    """Is a point in a closed outline?"""
    x, y = p
    c = False
    for (a, b), (d, e) in zip(poly, poly[1:] + poly[:1]):
        if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
            c = not c
    return c


def globe(f, x, y, r, face=-40.0, tile=4.6):
    """A school globe: the lands in solid tiles, the sea only thin lines round and down; face is the longitude nearest to you."""
    def spot(lon, lat):
        a, b = math.radians(lat), math.radians(lon - face)
        return at(math.cos(a) * math.sin(b), math.sin(a), math.cos(a) * math.cos(b))
    n = round(math.pi * r / tile)
    for i in range(n):
        lat = 90.0 - 180.0 * (i + 0.5) / n
        m = max(5, round(TAU * r * math.cos(math.radians(lat)) / tile))
        for j in range(m):
            lon = -180.0 + 360.0 * (j + 0.5) / m
            if any(inside((lon, lat), q) for q in (NORTH, SOUTH, AFRICA, ASIA, AUSTRAL)):
                o = spot(lon, lat)
                f.plate(at(x, y) + o * r, o, UP, (tile * 0.98, 4.0, tile * 0.98), "land")
    for lat in (-45.0, 0.0, 45.0):
        m = round(TAU * r * math.cos(math.radians(lat)) / 6.0)
        for j in range(m):
            lon = -180.0 + 360.0 * (j + 0.5) / m
            if not any(inside((lon, lat), q) for q in (NORTH, SOUTH, AFRICA, ASIA, AUSTRAL)):
                o = spot(lon, lat)
                f.plate(at(x, y) + o * r, o, np.cross(UP, o), (1.7, 2.2, 5.6), "line")
    for lon in range(-160, 200, 45):
        m = round(math.pi * r / 6.0)
        for j in range(1, m - 1):
            lat = 90.0 - 180.0 * (j + 0.5) / m
            if not any(inside((lon - 360.0 if lon > 180 else lon, lat), q) for q in (NORTH, SOUTH, AFRICA, ASIA, AUSTRAL)):
                o = spot(lon, lat)
                f.plate(at(x, y) + o * r, o, UP, (1.7, 2.2, 5.6), "line")


def never_met():
    """A polar bear and a penguin at the two ends of the world: a round world with the crystal in it, its lands standing proud, a cap of ice at the top with a bear walking on it, and a cap of ice underneath with a penguin standing on it, upside down."""
    f = Figure()
    R = 29.0
    globe(f, 0.0, 0.0, R, 14.0)
    for s in (-1.0, 1.0):                                                # a cap of ice at each end
        for q, m in ((0.0, 1), (0.24, 7), (0.48, 13)):
            for j in range(m):
                b = TAU * j / m
                o = at(math.sin(q) * math.sin(b), s * math.cos(q), math.sin(q) * math.cos(b))
                f.plate(at(0.0, 0.0) + o * (R + 1.6), o, RIGHT if m == 1 else UP, (6.8, 5.0, 6.8), "ice")
    BEAR = ((-41, 22), (-36, 27), (-29, 30), (-27, 34), (-23, 33), (-22, 29), (-12, 33), (4, 35), (20, 33), (28, 27), (30, 15), (28, 0), (17, 0), (17, 11), (6, 14), (-6, 13), (-7, 0), (-18, 0), (-17, 14), (-22, 19), (-30, 19), (-38, 17))
    shape(f, BEAR, 2.0, R + 5.6, 1.4, "bear", 17.0, 5.0, (), 1.0)
    for x, z in ((18.0, -13.0), (-30.0, -13.0)):                         # the far legs, a step on
        bar(f, at(x, R + 22.0, z), at(x - 3.0, R + 6.0, z), 11.0, 9.0, "bear", 6.0)
    f.plate(at(-41.0, R + 5.6 + 27.5 * 1.4, 9.6), NEAR, UP, (4.0, 3.4, 4.0), "eye")
    PENG = ((-19, 47), (-9, 51), (-5, 56), (2, 57), (8, 52), (9, 44), (14, 34), (16, 20), (13, 8), (8, 0), (-9, 0), (-12, 10), (-12, 26), (-8, 38), (-9, 45))
    P = tuple((x * 1.28, -y * 1.22) for x, y in PENG)
    shape(f, P, 0.0, -R - 7.0, 1.0, "penguin", 14.0, 4.8, (), 1.0)
    for s, x in ((-1.0, -16.0), (1.0, 21.0)):                            # flippers held out, and feet
        chain(f, ((x, -R - 47.0, 0.0), (x + 9.0 * s, -R - 34.0, 0.0), (x + 15.0 * s, -R - 20.0, 0.0)), 6.0, 4.0, "flipper", 5.0, 5.0)
        f.plate(at(6.0 * s - 2.0, -R - 5.6, 5.0), UP, NEAR, (7.0, 3.0, 12.0), "foot")
    f.plate(at(1.0, -R - 7.0 - 61.0, 8.0), NEAR, UP, (4.0, 3.4, 4.0), "eye")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def half_at_a_time():
    """Why there is day and night: a sun on the left with short flames, its light in straight dashed lines, and a big world turning on a leaning axle, the half toward the sun tiled solid and the half away from it only thin ribs, with a moon and two stars on the dark side."""
    f = Figure()
    ball(f, -68.0, 0.0, 17.0, "sun")
    for i in range(14):
        a = TAU * i / 14
        u = at(math.cos(a), math.sin(a))
        f.plate(at(-68.0, 0.0) + u * 24.0, NEAR, u, (3.2, 3.0, 6.6), "flame")
    X, Y, R = 34.0, 0.0, 36.0
    tilt = 0.41
    AX = at(math.sin(tilt), math.cos(tilt))
    E1 = W.unit(np.cross(AX, NEAR))
    n = 13
    for i in range(n):
        a = math.pi * (i + 0.5) / n
        rr = R * math.sin(a)
        m = max(6, round(TAU * rr / 8.6))
        for j in range(m):
            b = TAU * (j + 0.5 * (i % 2)) / m
            o = AX * math.cos(a) + (E1 * math.cos(b) + NEAR * math.sin(b)) * math.sin(a)
            d = float(np.dot(o, RIGHT))
            al = W.unit(np.cross(np.cross(o, AX), o))
            if d < 0.03:
                f.plate(at(X, Y) + o * R, o, al, (TAU * rr / m * 0.96, 3.4, math.pi * R / n * 0.98), "day")
            elif i % 2 == 0:
                f.plate(at(X, Y) + o * R, o, al, (TAU * rr / m * 0.98, 2.2, 1.9), "night")
    for s in (-1.0, 1.0):
        bar(f, at(X, Y) + AX * s * (R + 3.0), at(X, Y) + AX * s * (R + 19.0), 3.4, 3.4, "axle", 5.4)
    for s in (-1.9, -1.1, -0.3, 0.5, 1.3, 2.0):
        y = 15.0 * s
        x1 = X - math.sqrt(max(0.0, R * R - y * y)) - 5.0
        ray(f, (-39.0, y, 0.0), (x1, y, 0.0), "light", 3.0, 8.4)
    for x, y in ((82.0, 38.0), (88.0, -34.0), (72.0, -62.0)):
        for k in range(5):
            u = at(math.sin(TAU / 5 * k), math.cos(TAU / 5 * k))
            f.plate(at(x, y) + u * 4.2, NEAR, u, (2.6, 2.6, 6.4), "star")
    for i in range(9):                                                   # a crescent, lit from the sun's side
        a = math.pi * 0.5 + math.pi * (i + 0.5) / 9
        o = at(math.cos(a), math.sin(a))
        f.plate(at(88.0, 4.0) + o * 9.0, NEAR, np.cross(NEAR, o), (1.6 + 4.0 * math.sin(math.pi * (i + 0.5) / 9), 3.4, 3.4), "moon")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def go_between():
    """How a flower sends its dust to another: two open flowers on tall stalks, a bee on the left one with its legs in the pollen, a dashed line looping over to the right, and the same bee coming down on the right one with grains falling from it."""
    f = Figure()
    B = -92.0

    def flower(cx, cy):
        for i in range(9):                                               # petals laid open, seen from the side and a little above
            a = TAU * (i + 0.5) / 9
            o = W.unit(at(math.cos(a), 0.30, math.sin(a)))
            f.plate(at(cx, cy) + o * 17.0, W.unit(np.cross(o, np.cross(UP, o))), o, (11.0, 3.0, 19.0), "petal")
        shell(f, at(cx, cy + 3.0), UP, RIGHT, NEAR, 6.0, 9.0, 9.0, 4, 11, "middle", thick=3.0)
        for i in range(7):
            a = TAU * i / 7
            p = at(cx + 6.5 * math.cos(a), cy + 7.0, 6.5 * math.sin(a))
            q = p + at(2.6 * math.cos(a), 9.0, 2.6 * math.sin(a))
            bar(f, p, q, 1.9, 1.9, "thread", 5.0)
            f.plate(q + UP * 2.0, UP, RIGHT, (4.0, 3.0, 4.0), "dust")
        chain(f, ((cx, cy - 5.0, 0.0), (cx - 3.0, cy - 30.0, 0.0), (cx, B, 0.0)), 5.0, 5.0, "stalk", 5.0, 6.0)
        for s, y in ((-1.0, -44.0), (1.0, -32.0)):
            u = W.unit(at(s, 0.6))
            for i in range(4):
                f.plate(at(cx - 2.0, cy + y) + u * (5.0 + 6.4 * i), W.unit(np.cross(u, NEAR) + NEAR * 0.5), u, ((6.0, 9.0, 8.4, 4.6)[i], 2.6, 6.2), "leaf")

    def bee(cx, cy, s):
        shell(f, at(cx + 11.0 * s, cy), RIGHT, UP, NEAR, 13.0, 9.0, 9.0, 6, 11, "tail", thick=3.0)
        for k in (4.0, 11.0, 18.0):                                      # its bands stand proud
            rr = 10.4 * math.sqrt(max(0.1, 1.0 - ((k - 11.0) / 13.0) ** 2)) + 0.8
            for i in range(11):
                a = TAU * i / 11
                o = at(0.0, math.cos(a), math.sin(a))
                f.plate(at(cx + k * s, cy) + o * rr, o, np.cross(RIGHT, o), (3.0, 2.8, TAU * rr / 11 * 0.98), "band")
        orb(f, cx - 6.0 * s, cy + 1.0, 0.0, 8.0, "chest", 3.0)
        orb(f, cx - 17.0 * s, cy - 1.0, 0.0, 5.6, "head", 2.8)
        for g in (-1.0, 1.0):
            chain(f, ((cx - 20.0 * s, cy + 3.0, 2.5 * g), (cx - 26.0 * s, cy + 8.0, 4.0 * g), (cx - 31.0 * s, cy + 5.0, 5.0 * g)), 1.9, 1.8, "feeler", 2.0, 5.0)
            for w, l, u in ((9.0, 26.0, W.unit(at(0.42 * s, 1.0, 0.42 * g))), (7.0, 18.0, W.unit(at(0.95 * s, 0.9, 0.5 * g)))):
                for i in range(3):
                    f.plate(at(cx - 4.0 * s, cy + 7.0, 3.0 * g) + u * l * (i + 0.6) / 3, W.unit(np.cross(u, at(s, 0.0, 0.0)) + NEAR * 0.3), u, (w * (0.7, 1.0, 0.8)[i], 2.2, l / 3 * 0.96), "wing")
            for k in (-10.0, -5.0, 1.0):
                chain(f, ((cx + k * s, cy - 6.0, 4.0 * g), (cx + (k - 1.0) * s, cy - 14.0, 8.0 * g)), 2.4, 2.0, "leg", 2.4, 5.0)
            f.plate(at(cx + 2.0 * s, cy - 13.0, 9.0 * g), NEAR, UP, (6.0, 5.0, 6.6), "dust")
    flower(-54.0, -26.0)
    flower(56.0, -26.0)
    bee(-54.0, 9.0, -1.0)
    bee(56.0, 40.0, -1.0)
    P = [(-34.0, 26.0), (-20.0, 52.0), (0.0, 62.0), (12.0, 46.0), (0.0, 34.0), (-9.0, 46.0), (4.0, 70.0), (20.0, 72.0), (30.0, 56.0)]
    for a, b in zip(P, P[1:]):                                           # the way it came
        ray(f, a, b, "way", 2.6, 8.0)
    for x, y in ((52.0, 17.0), (60.0, 13.0), (66.0, 20.0), (56.0, 5.0)):
        f.plate(at(x, y, 6.0), NEAR, UP, (3.4, 3.0, 3.4), "dust")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NeverMet": (never_met, "A polar bear and a penguin at the two ends of the world: a round world with ice top and bottom, the bear walking on one cap and the penguin standing upside down on the other.", "They would have a lot to say. Each element is its own plant."),
    "HalfAtATime": (half_at_a_time, "Why there is day and night: a sun, its light in straight lines, and a world on a leaning axle, solid on the side toward the sun and only ribs on the side away.", "It is always morning somewhere. Each element is its own plant."),
    "GoBetween": (go_between, "How one flower sends its dust to another: a bee on the left flower, a dashed loop, and the same bee coming down on the right one with grains falling from it.", "Paid in sugar. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
