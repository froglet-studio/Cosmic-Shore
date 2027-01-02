#!/usr/bin/env python3
"""A chick out of its egg and a cicada out of the ground."""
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


def lets_itself_out():
    """A chick hatching, in three pictures, two over one: a whole egg with a small hole in it, a bill in the hole and cracks running from it; the egg broken across with a jagged edge, its cap lifting off a chick's head; and below, the chick standing between the two empty halves, dry and round, with stubby wings."""
    f = Figure()
    N = 9
    def across(i, A, B):                                                 # one upright strip of an egg: where, from, to
        x = A * (2.0 * (i + 0.5) / N - 1.0)
        h = B * math.sqrt(max(0.0, 1.0 - (x / A) ** 2))
        return x, -0.94 * h, 1.06 * h
    def strip(X, Y, tilt, x, a, b, w, part="egg", z=0.0, deep=16.0):
        if b - a < 1.5:
            return
        c, s = math.cos(tilt), math.sin(tilt); y = 0.5 * (a + b)
        f.plate(at(X + x * c - y * s, Y + x * s + y * c, z), NEAR, at(-s, c), (w, deep, b - a), part)
    def disc(X, Y, R, part, eye=None, z=0.0):                            # round and solid, in level strips
        n = max(4, int(round(2 * R / 5.4)))
        for i in range(n):
            v = -R + 2 * R * (i + 0.5) / n; w = 2.0 * math.sqrt(R * R - v * v)
            cuts = [(-0.5 * w, 0.5 * w)]
            if eye and abs(v - eye[1]) < R / n:
                cuts = [(-0.5 * w, eye[0] - 2.6), (eye[0] + 2.6, 0.5 * w)]
            for a, b in cuts:
                if b - a > 1.0:
                    f.plate(at(X + 0.5 * (a + b), Y + v, z), NEAR, RIGHT, (2 * R / n - 0.5, 1.0 * R, b - a), part)
    def bill(X, Y, k, open_):
        for g in (-1.0, 1.0):
            f.plate(at(X, Y + (1.8 + open_) * g * k), NEAR, W.unit(at(1.0, (0.10 * open_ - 0.24) * g)), (3.6 * k, 6.0, 11.0 * k), "bill")
    A, B = 28.0, 37.0; w = 2 * A / N - 0.6
    X, Y = -49.0, 50.0                                                   # one: the first hole
    for i in range(N):
        x, a, b = across(i, A, B)
        if i in (5, 6, 7):
            lo, hi = {5: (3.0, 14.0), 6: (0.0, 17.0), 7: (4.0, 13.0)}[i]
            strip(X, Y, 0.0, x, a, lo, w); strip(X, Y, 0.0, x, hi, b, w)
        elif i in (2, 3, 4):                                             # the crack, a dark step in each strip
            m = {4: 9.0, 3: 5.0, 2: 10.0}[i]
            strip(X, Y, 0.0, x, a, m - 1.4, w); strip(X, Y, 0.0, x, m + 1.4, b, w)
        else:
            strip(X, Y, 0.0, x, a, b, w)
    bill(X + 15.0, Y + 8.6, 0.8, 0.0)
    X, Y = 49.0, 42.0                                                    # two: across, and up
    for i in range(N):
        x, a, b = across(i, A, B)
        m = -6.0 + 4.0 * (-1) ** i
        strip(X, Y, 0.0, x, a, m, w)
        strip(X - 9.0, Y + 23.0, 0.34, x, m + 12.0, b, w)
    disc(X + 2.0, Y + 9.0, 14.0, "down", (5.0, 3.0))
    bill(X + 20.0, Y + 9.0, 1.0, 1.2)
    X, Y = 0.0, -52.0                                                    # three: out
    disc(X, Y, 25.0, "down"); disc(X + 15.0, Y + 31.0, 15.0, "down", (5.0, 3.4))
    bill(X + 34.6, Y + 30.6, 1.1, 0.0)
    f.plate(at(X - 7.0, Y + 1.0, 14.0), NEAR, W.unit(at(-1.0, -0.42)), (13.0, 4.0, 22.0), "wing")
    for x in (-6.0, 8.0):
        f.plate(at(X + x, Y - 31.0), NEAR, UP, (3.4, 4.4, 13.0), "leg")
        for a in (-0.6, 0.0, 0.6):
            f.plate(at(X + x + 5.0, Y - 38.6, 9.0 * a), UP, W.unit(at(1.0, 0.0, 1.2 * a)), (3.0, 2.6, 13.0), "leg")
    for i in range(N):                                                   # the halves, tipped over
        x, a, b = across(i, 24.0, 31.0); m = -4.0 + 3.6 * (-1) ** i
        strip(-60.0, -64.0, 0.30, x, a, m, 4.7); strip(63.0, -84.0, -0.24, x, m + 2.0, b, 4.7)
    for i in range(20):
        f.plate(at(-90.0 + 9.4 * i, -95.0, 0.0), UP, RIGHT, (44.0, 4.0, 8.8), "straw")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def seventeen_years_down():
    """Most of a cicada's life: the foot of a tree with the ground cut open under it; a pale humped young one with digging claws in a small round room on a root, sucking at it; a straight shaft beside it with another climbing to the surface; and up on the trunk, at last, a large winged one, side on, its long wings folded over it like a tent."""
    f = Figure()
    for g in (-1.0, 0.0, 1.0):                                               # the trunk, three strakes of bark
        chain(f, ((-52.0 + 14.0 * g, -8.0, -4.0), (-52.0 + 11.5 * g, 40.0, -4.0), (-52.0 + 11.0 * g, 104.0, -4.0)), 13.0, 10.6, "trunk", 15.0, 11.0)
    for i in range(20):
        u = -90.0 + 9.4 * i
        if abs(u - 60.0) < 20.0 or abs(u + 52.0) < 17.0:
            continue
        f.plate(at(u, -17.0), UP, RIGHT, (34.0, 7.0, 8.8), "turf")
    for pts in (((-64.0, -18.0, 0.0), (-76.0, -44.0, 0.0), (-78.0, -72.0, 0.0), (-88.0, -100.0, 0.0)), ((-50.0, -18.0, 0.0), (-52.0, -50.0, 0.0), (-62.0, -104.0, 0.0)), ((-38.0, -18.0, 0.0), (-18.0, -34.0, 0.0), (8.0, -40.0, 0.0), (30.0, -46.0, 0.0))):
        chain(f, pts, 9.0, 3.6, "root", 8.0, 8.0)
    def young(X, Y, a, k, g):                                            # humped, big digging fore legs; g: which side is its back
        d = at(math.cos(a), math.sin(a)); s = np.cross(d, NEAR) * g
        for u, w, h in ((-15.0, 7.0, -2.0), (-10.4, 13.0, 0.0), (-5.6, 17.0, 1.6), (-0.8, 19.0, 2.4), (4.0, 19.0, 2.4), (8.8, 16.0, 1.0), (13.4, 12.0, -1.0)):
            f.plate(at(X, Y) + d * (u * k) + s * (h * k), NEAR, d, (w * k, 13.0 * k, 4.3 * k), "young")
        c = at(X, Y, 5.0) + d * (11.0 * k) - s * (8.0 * k)
        f.plate(c + (d * 0.5 - s) * (3.6 * k), NEAR, W.unit(d * 0.5 - s), (7.0 * k, 6.0, 11.0 * k), "claw")
        f.plate(c + (d * 1.5 - s * 0.9) * (8.0 * k), NEAR, W.unit(d + s * 0.8), (5.4 * k, 5.0, 14.0 * k), "claw")
        for u in (3.0, -5.0):
            f.plate(at(X, Y, 5.0) + d * ((u - 2.0) * k) - s * (12.0 * k), NEAR, W.unit(-s - d * 0.5), (3.0 * k, 3.0, 11.0 * k), "limb")
        f.plate(at(X, Y, 7.6 * k) + d * (13.0 * k) + s * (1.0 * k), NEAR, W.unit(d + s), (4.4 * k, 3.0, 4.4 * k), "eye")
    n = 24
    for i in range(n):                                                   # its room
        a = 2 * math.pi * i / n
        f.plate(at(-8.0 + 34.0 * math.cos(a), -74.0 + 26.0 * math.sin(a), -3.0), NEAR, W.unit(at(-34.0 * math.sin(a), 26.0 * math.cos(a))), (3.4, 14.0, 0.92 * math.pi * 60.0 / n), "room")
    young(-8.0, -74.0, 0.5, 1.36, -1.0)
    for g in (-1.0, 1.0):                                                # the shaft
        chain(f, ((62.0 + 22.0 * g, -104.0, -3.0), (61.0 + 22.0 * g, -60.0, -3.0), (60.0 + 22.0 * g, -14.0, -3.0)), 4.0, 4.0, "shaft", 14.0, 7.0)
    young(60.0, -46.0, 1.55, 1.24, 1.0)
    # out at last: side on, head up, its feet on the bark
    C = at(-12.0, 52.0, 2.0)
    for u, w, x in ((-25.0, 6.0, 1.0), (-19.6, 11.0, 0.5), (-14.0, 15.0, 0.0), (-8.4, 18.0, 0.0), (-2.8, 20.0, 0.0), (2.8, 21.0, 0.0), (8.4, 21.0, 0.0), (14.0, 20.0, 0.0), (19.6, 17.0, -0.5)):
        f.plate(C + UP * u + RIGHT * x, NEAR, RIGHT, (5.0, 16.0, w), "cicada")
    f.plate(C + at(6.6, 24.0, 5.0), NEAR, W.unit(at(1.0, 1.0)), (6.4, 6.0, 6.4), "eye")
    f.plate(C + at(-5.0, 26.0, 0.0), NEAR, W.unit(at(-0.6, 1.0)), (1.8, 2.0, 8.0), "limb")
    for i in range(9):                                                   # the wing, long past the tail
        w = (9.0, 14.0, 17.0, 18.0, 18.0, 17.0, 15.0, 11.0, 6.0)[i]
        f.plate(C + at(4.0 + 1.1 * i + (0.4 * w - 3.0), 14.0 - 8.0 * i, 10.0), NEAR, W.unit(at(-0.07, 1.0)), (w * 0.95, 3.0, 7.4), "wing")
    for u, v in ((14.0, 22.0), (2.0, 0.0), (-10.0, -18.0)):              # legs to the bark
        bar(f, C + at(-9.0, u, 5.0), C + at(-19.0, 0.5 * (u + v) + 4.0, 7.0), 3.0, 3.0, "limb", 6.0)
        bar(f, C + at(-19.0, 0.5 * (u + v) + 4.0, 7.0), C + at(-27.0, v, 7.0), 2.6, 2.6, "limb", 6.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LetsItselfOut": (lets_itself_out, "A chick hatching: the first hole, the cap lifting, and the chick beside its shell.", "Nobody helped, and nobody should. Each element is its own plant."),
    "SeventeenYearsDown": (seventeen_years_down, "A young cicada at a tree root, another climbing out, and one with wings on the trunk.", "It counted every winter, in the dark. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
