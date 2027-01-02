#!/usr/bin/env python3
"""Left with strangers: an acorn, a coconut and a cuckoo."""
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


def forgot_one():
    """How a squirrel plants an oak, in two pictures side by side, the ground cut open under them: the squirrel on its haunches with a great curled tail, an acorn held out over the hole it has dug, and a young oak with lobed leaves standing over the same acorn, its roots in the ground."""
    f = Figure()
    G = -30.0

    def nut(x, y, k=1.0, tilt=0.0):
        d = W.unit(at(math.sin(tilt), math.cos(tilt)))
        shell(f, at(x, y), d, W.unit(np.cross(d, NEAR)), NEAR, 9.0 * k, 6.6 * k, 6.6 * k, 4, 8, "acorn", thick=2.8)
        for i, w in enumerate((17.0, 12.0)):
            f.plate(at(x, y) + d * (8.4 + 3.8 * i) * k, NEAR, d, (w * k, 12.0 * k, 3.6 * k), "cup")
        f.plate(at(x, y) + d * 17.6 * k, NEAR, d, (2.8, 2.8, 5.4 * k), "cup")
    st = 6.6
    for i in range(29):                                                  # the cut ground
        x = -95.0 + st * (i + 0.5)
        dug = abs(x + 6.0) < 13.0
        for j in range(6):
            y = G - 3.0 - st * j
            if (dug and y > G - 24.0) or math.hypot(x - 58.0, y + 46.0) < 15.0:
                continue
            f.plate(at(x, y, 12.0), W.unit(NEAR + RIGHT * 0.15 * math.sin(3.1 * i + 1.7 * j)), UP, (st * 0.92, 5.0, st * 0.92), "earth")
        if not dug:
            for g in (0.0, 1.0):
                f.plate(at(x, G + 1.6, 4.0 - 12.0 * g), UP, RIGHT, (11.0, 3.6, st * 0.92), "turf")
    for i, (x, y) in enumerate(((13.0, 6.0), (20.0, 4.6), (15.6, 11.0))):  # the heap it dug out
        orb(f, x, G + y, 5.0 - 5.0 * i, 3.6, "heap", 2.4)
    x0, k = -46.0, 1.42
    o = ((-9.0, 0.0), (-14.0, 9.0), (-12.0, 21.0), (-4.0, 32.0), (-1.0, 39.0), (-1.5, 52.0), (4.0, 46.0), (11.0, 44.0), (20.0, 37.0), (18.0, 33.0), (9.0, 30.0), (11.0, 22.0), (12.0, 12.0), (20.0, 4.0), (20.0, 0.0))
    shape(f, o, x0, G + 5.0, k, "squirrel", 12.0, 4.9, ((8.6, 38.6, 2.8),))
    tail = ((-14.0, 2.0), (-21.0, 7.0), (-24.0, 17.0), (-23.0, 28.0), (-20.0, 38.0), (-20.5, 48.0), (-25.0, 54.0), (-30.0, 50.0))
    pts = [at(x0 + k * x, G + 5.0 + k * y) for x, y in tail]             # one fat brush, fluffed either side of its bone
    for a, b, w in zip(pts, pts[1:], (10.0, 15.0, 18.0, 19.0, 19.0, 17.0, 12.0)):
        d = W.unit(b - a)
        e = W.unit(np.cross(d, NEAR))
        for m in range(3):
            for g in (-1.0, 1.0):
                f.plate((a + b) / 2 + e * w * (m - 1) / 3 + NEAR * 3.4 * g, W.unit(NEAR * g + e * 0.5 * (m - 1)), d, (w / 3 * 0.92, 3.4, float(np.linalg.norm(b - a)) * 0.9), "brush")
    for g in (-1.0, 1.0):
        bar(f, at(x0 + 15.0, G + 33.0, 6.0 * g), at(x0 + 32.0, G + 17.0, 8.0 * g), 4.6, 4.0, "arm", 5.6)
    nut(-5.0, G + 0.0, 1.05, 0.0)
    # the young oak
    nut(58.0, -46.0, 0.8, 1.3)
    chain(f, ((58.0, -36.0, 0.0), (59.0, -16.0, 0.0), (57.0, 6.0, 0.0), (58.0, 30.0, 0.0)), 7.0, 4.6, "stem", 6.4)
    for i in range(5):
        a = -math.pi * (0.10 + 0.20 * i)
        chain(f, ((58.0 + 8.0 * math.cos(a), -51.0 + 6.0 * math.sin(a), 0.0), (58.0 + 18.0 * math.cos(a), -52.0 + 15.0 * math.sin(a), 0.0), (58.0 + 28.0 * math.cos(a), -53.0 + 22.0 * math.sin(a), 0.0)), 3.4, 1.8, "root", 2.6, 5.4)
    for y, a, L in ((-9.0, 0.30, 33.0), (-2.0, 2.84, 33.0), (14.0, 0.72, 34.0), (20.0, 2.40, 34.0), (31.0, 1.5, 36.0)):
        d = W.unit(at(math.cos(a), math.sin(a), 0.12))
        e = W.unit(np.cross(d, NEAR))
        p = at(58.0, y)
        n = 6
        for i in range(n):                                               # round lobes either side of the rib
            q = (i + 0.8) / n
            w = (3.6, 8.6, 5.0, 10.6, 6.0, 7.0)[i]
            for s in (-1.0, 1.0):
                f.plate(p + d * L * q + e * s * (w * 0.5 + 0.7), W.unit(NEAR + e * 0.25 * s), d, (w, 2.2, L / n * 0.9), "leaf")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def far_shore():
    """How a coconut crosses the sea, in three pictures from left to right along one line of water: a palm leaning out from its island with a nut dropping, the nut afloat among the waves, and the nut run up on another beach with a shoot of leaves and a root."""
    f = Figure()
    S = -36.0

    def isle(cx, wide, tall):
        for i in range(5):
            q = (i + 0.5) / 5
            r = wide * math.cos(0.5 * math.pi * q * 0.94)
            y = S - 4.0 + tall * math.sin(0.5 * math.pi * q)
            m = max(4, round(TAU * r * 0.8 / 9.0))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx + r * math.cos(a), y, 0.55 * r * math.sin(a)), W.unit(UP * (0.3 + q) + o * (1.0 - q)), W.unit(np.cross(UP, o)), (wide / 5 * 1.1, 3.4, TAU * r * 0.8 / m * 0.9), "sand")

    def coco(x, y, r, tilt=0.5):
        orb(f, x, y, 0.0, r, "coconut", 3.0)
    # one: the palm
    isle(-68.0, 26.0, 13.0)
    trunk = ((-74.0, S + 8.0, 0.0), (-72.0, S + 24.0, 0.0), (-66.0, S + 42.0, 0.0), (-55.0, S + 60.0, 0.0), (-46.0, S + 70.0, 0.0))
    chain(f, trunk, 9.0, 6.0, "trunk", 8.0, 5.6)
    c = at(-45.0, S + 74.0)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        o = at(math.cos(a), 0.0, math.sin(a))
        p, v = c, W.unit(o + UP * 0.75)
        for j in range(6):
            q = p + v * 6.4
            e = W.unit(np.cross(v, UP) + RIGHT * 1e-3)
            w = (3.0, 9.0, 11.0, 10.0, 8.0, 5.0)[j]
            for s in (-1.0, 1.0):
                f.plate((p + q) / 2 + e * s * (w * 0.5 + 0.4) - UP * 1.4, W.unit(np.cross(e, v) + e * 0.6 * s), v, (w, 2.2, 5.8), "frond")
            p, v = q, W.unit(v - UP * 0.36)
    for a in (0.4, 2.2, 3.9):
        orb(f, -45.0 + 7.0 * math.cos(a), S + 65.0, 7.0 * math.sin(a), 4.8, "coconut", 2.4)
    coco(-33.0, S + 30.0, 5.6)
    for i in range(3):                                                   # it is falling
        for s in (-1.0, 1.0):
            f.plate(at(-33.0 + 4.4 * s, S + 43.0 + 6.4 * i), NEAR, UP, (1.8, 1.8, 4.4), "fall")
    # two: afloat
    coco(8.0, S + 5.0, 10.5)
    for g in range(5):                                                   # the sea, five rows of small waves
        z = 24.0 - 12.0 * g
        for i in range(34):
            x = -95.0 + 190.0 * (i + 0.5) / 34
            y = S - 2.0 + 3.2 * math.sin(0.30 * x + 0.9 * g)
            if math.hypot(x - 8.0, z) < 12.5 or math.hypot(x + 68.0, z / 0.55) < 31.0 or math.hypot(x - 72.0, z / 0.55) < 29.0:
                continue
            f.plate(at(x, y, z), W.unit(UP - RIGHT * 0.96 * math.cos(0.30 * x + 0.9 * g)), W.unit(RIGHT + UP * 0.96 * math.cos(0.30 * x + 0.9 * g)), (6.6, 3.0, 6.4), "wave")
    # three: ashore
    isle(72.0, 24.0, 11.0)
    coco(68.0, S + 16.0, 10.0)
    for i, a in enumerate((-0.35, -0.75, -2.6)):
        chain(f, ((68.0 + 10.0 * math.cos(a), S + 14.0, 3.0), (68.0 + 17.0 * math.cos(a), S + 8.0, 7.0), (68.0 + 21.0 * math.cos(a), S + 2.0, 10.0)), 2.8, 1.8, "root", 2.4, 5.0)
    chain(f, ((71.0, S + 27.0, 0.0), (73.0, S + 40.0, 0.0)), 5.0, 4.4, "shoot", 4.4, 5.0)
    for a0, L in ((2.35, 30.0), (1.60, 38.0), (0.80, 32.0)):
        p, v = at(73.0, S + 41.0), at(math.cos(a0), math.sin(a0))
        n = 6
        for j in range(n):
            q = p + v * L / n
            w = (4.0, 8.0, 10.0, 9.0, 6.0, 3.0)[j]
            e = W.unit(np.cross(v, NEAR))
            for s in (-1.0, 1.0):
                f.plate((p + q) / 2 + e * s * w * 0.5, W.unit(NEAR + e * 0.7 * s), v, (w * 0.96, 2.0, L / n * 0.92), "blade")
            p, v = q, W.unit(v + at(0.16 * (1.0 if a0 < 1.6 else -1.0), -0.12))
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def not_her_child():
    """How a cuckoo brings up its young, in three pictures along one bough: a small nest with three little eggs and one big one, the bare new chick heaving an egg out over the rim on its back, and the chick grown so big that it covers the nest, its bill wide open to a tiny bird that feeds it."""
    f = Figure()
    B = -60.0

    def nest(cx, r=21.0):
        for i, (rr, y) in enumerate(((0.45, 0.0), (0.74, 3.4), (0.92, 8.8), (1.0, 14.8), (1.02, 20.6))):
            m = max(6, round(TAU * r * rr / 7.0))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx, B + y) + o * r * rr, W.unit(o - UP * (1.0 - rr) * 1.6), W.unit(np.cross(UP, o) + UP * 0.35 * (-1) ** (i + j)), (5.0, 3.6, TAU * r * rr / m * 0.96), "nest")

    def egg(x, y, z, r):
        shell(f, at(x, y, z), UP, RIGHT, NEAR, r * 1.25, r, r, max(3, round(math.pi * r / 4.6)), max(5, round(TAU * r / 4.8)), "egg", thick=2.6)
    chain(f, ((-96.0, B - 8.0, 0.0), (-50.0, B - 5.0, 0.0), (0.0, B - 7.0, 0.0), (50.0, B - 5.0, 0.0), (96.0, B - 9.0, 0.0)), 8.0, 7.0, "bough", 9.0, 6.4)
    for x, a, L in ((-84.0, -2.0, 15.0), (-28.0, -1.1, 16.0), (32.0, -2.1, 16.0), (88.0, -1.2, 13.0)):      # leaves under it
        d = at(math.cos(a), math.sin(a), 0.2)
        for i, w in enumerate((0.36, 0.56, 0.44, 0.18)):
            f.plate(at(x, B - 13.0) + d * L * (i + 0.5) / 4, NEAR, W.unit(d), (L * w, 2.2, L / 4 * 0.9), "leaf")
    nest(-64.0)
    egg(-77.0, B + 23.0, 0.0, 5.2)
    egg(-66.0, B + 23.0, 7.0, 5.2)
    egg(-68.0, B + 23.0, -8.0, 5.2)
    egg(-51.0, B + 25.6, 0.0, 8.2)
    # the chick at the rim, its burden on its back
    nest(0.0)
    shell(f, at(0.0, B + 28.0), W.unit(at(1.0, 0.35)), W.unit(at(-0.35, 1.0)), NEAR, 13.0, 9.0, 9.0, 6, 10, "chick", thick=2.8)
    orb(f, -15.0, B + 25.0, 0.0, 6.6, "chick", 2.6)
    for s in (-1.0, 1.0):
        f.plate(at(-23.6, B + 25.0 + 1.6 * s), NEAR, W.unit(at(-1.0, 0.35 * s)), (2.8, 3.4, 6.0), "bill")
    for g in (-1.0, 1.0):                                                # bare wing stubs held back round the egg
        chain(f, ((-6.0, B + 34.0, 8.0 * g), (-7.0, B + 43.0, 10.0 * g), (-3.0, B + 50.0, 9.0 * g)), 4.2, 3.0, "stub", 3.0, 5.0)
    egg(5.0, B + 46.0, 0.0, 7.0)
    egg(31.0, B + 12.0, 0.0, 6.4)
    for i in range(3):
        for s in (-1.0, 1.0):
            f.plate(at(29.0 + 4.0 * s, B + 25.0 + 6.0 * i), NEAR, UP, (1.8, 1.8, 4.4), "fall")
    # the great fledgling and the small bird
    nest(64.0, 17.0)
    shell(f, at(66.0, B + 34.0), UP, RIGHT, NEAR, 20.0, 19.0, 17.0, 8, 16, "cuckoo", thick=3.0)
    orb(f, 63.0, B + 60.0, 0.0, 10.5, "cuckoo", 3.0)
    for s, a in ((1.0, 2.05), (-1.0, 2.95)):                             # a gape as wide as its head
        p = at(56.0, B + 63.0)
        bar(f, p, p + at(16.0 * math.cos(a), 16.0 * math.sin(a)), 6.0, 7.0, "gape", 5.4)
    chain(f, ((83.0, B + 28.0, 0.0), (94.0, B + 17.0, 0.0)), 10.0, 7.0, "tail", 4.0, 5.6)
    bird = ((-12.0, -4.0), (-24.0, -8.0), (-25.0, -4.0), (-11.0, 4.0), (-4.0, 7.0), (3.0, 9.0), (9.0, 13.0), (15.0, 11.0), (22.0, 8.0), (16.0, 5.0), (12.0, -2.0), (4.0, -7.0))
    shape(f, bird, 13.0, B + 66.0, 1.05, "warbler", 6.0, 4.6)
    for g in (-1.0, 1.0):                                                # wings up: it hovers
        for j in range(4):
            for m in range(2):
                f.plate(at(10.0 - 3.0 * j + 5.6 * (m - 0.5), B + 77.0 + 5.4 * j, (5.0 + 4.0 * j) * g), W.unit(NEAR * g * 0.8 - UP * 0.4), W.unit(at(-0.3, 1.0, 0.6 * g)), (5.2 - 0.6 * j, 2.2, 5.6), "wing")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ForgotOne": (forgot_one, "A squirrel planting an oak in two pictures, the ground cut open: it holds an acorn over the hole it dug, and a young oak stands on that acorn.", "Half the wood was put there by somebody with a bad memory. Each element is its own plant."),
    "FarShore": (far_shore, "A coconut crossing the sea in three pictures: dropping from a leaning palm, afloat among the waves, and sprouting on another beach.", "It carries its own water and asks no one the way. Each element is its own plant."),
    "NotHerChild": (not_her_child, "A cuckoo brought up in three pictures along a bough: one big egg among small ones, the chick heaving an egg out, and a huge chick fed by a tiny bird.", "She has never once asked it why. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
