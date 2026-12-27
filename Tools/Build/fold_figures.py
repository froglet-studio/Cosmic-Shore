#!/usr/bin/env python3
"""Three shapes that need more room than there is: a cube inside a cube, a knot and a bottle with no inside (FigureFlora).

    python3 Tools/Build/fold_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from openwork_figures import bar
from wild_figures import ROOM, UP
import world as W

np = W.np


def cube_in_cube():
    """A tesseract, the shadow a four-sided cube throws: a big open cube of square beams, a small one hung in the middle of it round the crystal, and a beam from every corner of the one to the same corner of the other, with a stout block at each of the sixteen corners."""
    f = Figure()
    e = [W.unit(RIGHT * 0.95 + NEAR * 0.31), None, None]
    e[1] = W.unit(UP * 0.97 + NEAR * 0.24)
    e[1] = W.unit(e[1] - e[0] * float(e[0] @ e[1]))
    e[2] = np.cross(e[0], e[1])
    corners = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]

    def at(k, size):
        return sum((e[i] * k[i] * size for i in range(3)), np.zeros(3))
    big, small = 66.0, 27.0
    first = True
    for size, block, wide in ((small, 9.6, 6.0), (big, 11.0, 7.4)):
        for k in corners:
            f.plate(at(k, size), e[2], e[1], (block, block, block), "corner", root=first)
            first = False
        for k in corners:
            for i in range(3):
                if k[i] > 0:
                    continue
                j = tuple(1 if q == i else k[q] for q in range(3))
                p, q = at(k, size), at(j, size)
                d = e[i]
                p, q = p + d * block * 0.52, q - d * block * 0.52
                n = max(1, round(float(np.linalg.norm(q - p)) / 9.4))
                for s in range(n):
                    f.plate(p + (q - p) * (s + 0.5) / n, e[(i + 1) % 3], d, (wide, wide, float(np.linalg.norm(q - p)) / n * 0.95), "beam")
    for k in corners:          # and the beams that go the fourth way
        p, q = at(k, small), at(k, big)
        d = W.unit(q - p)
        p, q = p + d * 8.8, q - d * 10.0
        n = max(1, round(float(np.linalg.norm(q - p)) / 5.8))
        side = W.unit(np.cross(d, e[1]))
        for s in range(n):
            v = (s + 0.5) / n
            f.plate(p + (q - p) * v, side, d, (4.6 + 2.2 * v, 4.6 + 2.2 * v, float(np.linalg.norm(q - p)) / n * 0.94), "fourth")
    return f.finish(13.0, heart=ROOM)


def trefoil():
    """A trefoil knot: one smooth round cord with no ends, going over and under itself three times, drawn as a six-sided tube with a raised thread winding along it. The crystal sits in the open middle."""
    f = Figure()
    F = W.unit(NEAR * 0.96 + UP * 0.28)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(F, X)

    def line(t):
        r = 62.0 + 34.0 * math.cos(1.5 * t)
        return X * r * math.sin(t) + Y * r * math.cos(t) + F * 31.0 * math.sin(1.5 * t)
    n = 96
    tube = 11.5
    pts = [line(i * 2 * TAU / n) for i in range(n)]
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        d = W.unit(q - p)
        c = (p + q) / 2
        # a frame that comes back to itself: lean on the way out from the middle
        o = W.unit(c - F * float(c @ F))
        a1 = W.unit(o - d * float(o @ d))
        a2 = np.cross(d, a1)
        long = float(np.linalg.norm(q - p))
        for k in range(8):
            a = (k + 0.5 * (i % 2)) * TAU / 8
            s = a1 * math.cos(a) + a2 * math.sin(a)
            bend = 1.0
            f.plate(c + s * tube, s, d, (TAU * tube / 8 * 0.92, 3.2, long * 0.93 * bend), "cord", root=(i == 0 and k == 0))
        a = i * TAU * 12 / n          # the thread winding along it
        s = a1 * math.cos(a) + a2 * math.sin(a)
        f.plate(c + s * (tube + 4.4), s, W.unit(d + np.cross(d, s) * 0.8), (4.0, 3.4, 9.6), "thread")
    return f.finish(13.0, heart=ROOM)


def no_inside():
    """A Klein bottle: a round-bellied flask whose neck rises, bends over like a swan's, goes in through its own side and opens out through the floor, built of rings of tile with a lip where the neck goes through the wall."""
    f = Figure()
    F = W.unit(NEAR * 0.985 + UP * 0.17)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    # the neck's middle line and how wide it is, from the shoulder over, down through the wall, to the floor
    keys = [((0.0, 24.0), 45.0), ((0.0, 46.0), 32.0), ((2.0, 66.0), 21.0), ((8.0, 86.0), 15.5), ((26.0, 104.0), 13.5), ((50.0, 106.0), 13.0), ((68.0, 90.0), 13.0), ((70.0, 66.0), 13.0), ((58.0, 42.0), 13.0), ((38.0, 20.0), 13.0), ((18.0, -4.0), 14.0), ((6.0, -30.0), 16.0), ((0.0, -56.0), 21.0), ((0.0, -78.0), 32.0), ((0.0, -90.0), 46.0)]
    P = np.array([k[0] for k in keys])
    R = np.array([k[1] for k in keys])
    t = np.arange(len(keys), dtype=float)

    def smooth(v):          # Catmull-Rom through the keys
        i = min(len(keys) - 2, max(0, int(v)))
        u = v - i
        a, b, c, d = (np.append(P[max(0, min(len(keys) - 1, j))], R[max(0, min(len(keys) - 1, j))]) for j in (i - 1, i, i + 1, i + 2))
        return 0.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)
    fine = [smooth(v) for v in np.linspace(0, len(keys) - 1.001, 700)]
    rows, last = [fine[0]], fine[0]
    for z in fine[1:]:
        if math.dist(z, last) >= 9.0:
            rows.append(z)
            last = z

    def ring(c, d, r, part, thick=3.2, long=8.6, tilt=0.0, skip=None):
        s1 = W.unit(np.cross(d, F))
        n = max(6, round(TAU * r / 8.8))
        for i in range(n):
            a = (i + 0.5 * (len(done) % 2)) * TAU / n
            s = s1 * math.cos(a) + F * math.sin(a)
            p = c + s * r
            if skip and skip(p):
                continue
            f.plate(p, W.unit(s + d * tilt), W.unit(d - s * tilt), (TAU * r / n * 0.93, thick, long), part, root=not done and i == 0)
        done.append(1)
    done: list[int] = []
    through = X * 47.0 + Y * 31.0          # where the neck goes in through the wall
    belly = [(-90.0, 50.0), (-84.0, 61.0), (-76.0, 68.0), (-66.0, 72.5), (-56.0, 74.5), (-46.0, 75.0), (-36.0, 74.0), (-26.0, 71.5), (-16.5, 68.0), (-7.0, 63.5), (2.0, 58.5), (11.0, 53.0), (19.5, 47.5)]
    for q, (y, r) in enumerate(belly):          # the flask, with a window left in the near side so the neck can be seen inside
        b = belly[min(q + 1, len(belly) - 1)]
        a = belly[max(q - 1, 0)]
        dr = (b[1] - a[1]) / (b[0] - a[0])
        ring(Y * y, Y, r, "flask", tilt=-dr, long=9.6, skip=lambda p: np.linalg.norm(p - through) < 21.0 or (-62.0 < float(p @ Y) < -8.0 and float(p @ F) > 30.0 and abs(float(p @ X) - 6.0) < 38.0))
    for i, z in enumerate(rows[:-1]):          # the neck
        q = rows[i + 1]
        p0, p1 = X * z[0] + Y * z[1], X * q[0] + Y * q[1]
        d = W.unit(p1 - p0)
        dr = (q[2] - z[2]) / max(1.0, float(np.linalg.norm(p1 - p0)))
        ring((p0 + p1) / 2, d, (z[2] + q[2]) / 2, "neck", tilt=-dr, long=float(math.dist(z, q)) * 0.95)
    d = W.unit(X * 0.66 + Y * 0.75)          # the lip round the way in
    s1 = np.cross(d, F)
    for i in range(16):
        a = i * TAU / 16
        s = s1 * math.cos(a) + F * math.sin(a)
        f.plate(through + d * 1.0 + s * 19.0, W.unit(s + d), W.unit(np.cross(s, d)), (6.0, 4.0, 7.0), "lip")
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "CubeInCube": (cube_in_cube, "a big open cube of square beams with a small one hung in the middle of it, and a beam from every corner of the one to the same corner of the other",
        "This is only its shadow. The rest of it is over there. Each element is its own plant."),
    "TrefoilKnot": (trefoil, "one smooth round cord with no ends, going over and under itself three times, with a raised thread winding along it",
        "It cannot be undone. People have checked. Each element is its own plant."),
    "NoInside": (no_inside, "a round-bellied flask whose neck bends over like a swan's, goes in through its own side and opens out through the floor",
        "It holds nothing, and everything is already in it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
