#!/usr/bin/env python3
"""Things that come down: a rock out of the sky, a tornado."""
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


def sudden_guest():
    """How a crater is made, in four pictures, two over two, the ground cut through each time: a rock falling with a tail of fire behind it, the rock buried and a sheet of ground thrown up and out all round, the floor of the hollow springing back up in the middle, and the crater left lying quiet with its rim, its peak and rubble round it."""
    f = Figure()
    HALF = 41.0

    def land(cx, cy, top, deep=26.0, front=18.0, cols=12):
        """A block of ground, cut open in front; top(x, z) is the height of its surface."""
        w = 2 * HALF / cols
        for i in range(cols):
            x = -HALF + w * (i + 0.5)
            for g in range(4 if front < 10.0 else 5):
                z = front - 4.0 - 8.4 * g
                y0, y1 = top(x - w / 2, z), top(x + w / 2, z)
                t = W.unit(at(w, y1 - y0))
                zz = W.unit(at(0.0, top(x, z + 3.0) - top(x, z - 3.0), 6.0))
                f.plate(at(cx + x, cy + top(x, z), z), W.unit(np.cross(zz, t)), t, (7.7, 3.4, w * 0.93 * min(1.5, float(np.hypot(w, y1 - y0)) / w)), "ground")
            h = top(x, front) + deep + (1.0 if front < 10.0 else -2.0)
            n = max(1, round(h / 6.4))
            for j in range(n):                                   # the cut face, in layers
                f.plate(at(cx + x, cy - deep + h * (j + 0.5) / n, front + 2.4), NEAR, UP, (w * 0.91, 3.0, h / n * 0.90), "cut")

    def bowl(r, d, rim, peak=0.0):
        def top(x, z):
            q = math.hypot(x, z * 0.95) / r
            y = -d * (1.0 - q * q) if q < 1.0 else rim * math.exp(-((q - 1.0) / 0.32) ** 2) * min(1.0, 0.0 + 1.0)
            if q < 1.0:
                y += rim * q ** 6
            return y + peak * math.exp(-(q / 0.24) ** 2)
        return top
    A, B, C, D = (-48.0, 28.0), (48.0, 28.0), (-48.0, -58.0), (48.0, -58.0)
    # falling
    land(*A, lambda x, z: 0.0)
    d = W.unit(at(0.55, -1.0))
    c = at(A[0] - 6.0, A[1] + 24.0)
    orb(f, float(c @ RIGHT), float(c @ UP), 0.0, 8.4, "rock", 3.0)
    for i in range(7):
        a = TAU * i / 7
        s = W.unit(at(1.0, 0.55)) * math.cos(a) + NEAR * math.sin(a)
        for k in range(5 - (i % 2)):
            f.plate(c - d * (10.0 + 7.4 * k) + s * (6.8 - 1.1 * k), W.unit(s - d * 0.2), d, (4.2 - 0.6 * k, 2.4, 6.6), "fire")
    # struck
    land(*B, bowl(17.0, 13.0, 3.0))
    orb(f, B[0], B[1] - 6.0, 0.0, 5.4, "rock", 2.6)
    for i in range(16):
        a = TAU * (i + 0.5) / 16
        o = at(math.cos(a), 0.0, 0.8 * math.sin(a))
        s = W.unit(at(-math.sin(a), 0.0, 0.8 * math.cos(a)))
        for k in range(5):
            p = at(*B) + o * (17.0 + 3.4 * k + 0.6 * k * k) + UP * (6.0 + 6.4 * k - 0.45 * k * k)
            e = W.unit(o * (3.4 + 1.2 * k) + UP * (6.4 - 0.9 * k))
            if p @ NEAR < 16.0 or k > 0:
                f.plate(p, W.unit(np.cross(s, e)), e, ((6.0 - 0.5 * k), 2.4, 6.0), "thrown")
        if i % 2:
            p = at(*B) + o * 46.0 + UP * (30.0 + 5.0 * math.sin(3.0 * i))
            f.plate(p, W.unit(o + UP), s, (3.8, 3.4, 4.2), "rubble")
    def heap(cx, cy, h, r0, r1):
        """A peak standing in the middle of the floor."""
        n = round(h / 5.4)
        for i in range(n):
            q = (i + 0.5) / n
            r = r0 + (r1 - r0) * q ** 0.6
            m = max(4, round(TAU * r / 5.8))
            for j in range(m):
                a = TAU * (j + 0.5 * (i % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(cx, cy + h * q, -2.0) + o * r, W.unit(o + UP * (r0 - r1) / h), W.unit(np.cross(UP, o)), (5.0, 2.6, TAU * r / m * 0.88), "peak")
    # springing back
    heap(C[0], C[1] - 13.0, 34.0, 13.0, 2.6)
    land(*C, bowl(29.0, 14.0, 6.0), front=3.0, cols=16)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        o = at(math.cos(a), 0.0, 0.5 * math.sin(a))
        f.plate(at(*C) + o * (24.0 + 9.0 * (i % 3)) + UP * (26.0 + 6.0 * math.sin(2.2 * i)), W.unit(o + UP * 0.6), W.unit(at(-math.sin(a), 0.4, math.cos(a))), (3.8, 3.2, 4.4), "rubble")
    # quiet
    heap(D[0], D[1] - 10.0, 25.0, 13.0, 2.6)
    land(*D, bowl(32.0, 11.0, 6.0), front=3.0, cols=16)
    for i, (x, z) in enumerate(((-38, -4), (38, -10), (36, 0), (-37, -20))):
        orb(f, D[0] + x, D[1] + 7.0, z, 2.4 + 0.5 * (i % 2), "rubble", 1.8)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def finger_down():
    """How a tornado comes down, in three pictures from left to right: a dark cloud with a lump beginning to turn under it, a funnel hanging halfway to the fields, and the funnel touching the ground with a skirt of dust and torn boards flying round its foot."""
    f = Figure()
    T, B = 56.0, -62.0

    def spin(cx, y0, y1, r0, r1, sway, part, turns=0.35):
        n = max(2, round((y0 - y1) / 6.2))
        for i in range(n):
            q = (i + 0.5) / n
            r = r1 + (r0 - r1) * (1.0 - q) ** 1.7
            x = cx + sway * math.sin(2.6 * q) * q
            m = max(4, round(TAU * r / 7.4))
            for j in range(m):
                a = TAU * j / m + turns * i
                o = at(math.cos(a), 0.0, math.sin(a))
                t = W.unit(at(-math.sin(a), -0.30, math.cos(a)))
                f.plate(at(x, y0 + (y1 - y0) * q) + o * r, W.unit(o - UP * 0.25), t, (4.6, 2.6, TAU * r / m * 0.84), part)

    def cloud(cx, w):
        for i in range(7):
            x = cx + w * (i - 3) / 3.4
            r = 11.0 + 2.6 * math.sin(1.9 * i + cx)
            orb(f, x, T + 14.0 + 4.0 * math.cos(1.4 * i + cx), 5.0 * math.sin(2.3 * i), r * (1.0 - 0.20 * abs(i - 3) / 3), "cloud", 3.0)
        for i in range(8):                                       # its flat dark base
            for g in range(3):
                f.plate(at(cx + w * 0.92 * (i - 3.5) / 3.5, T, 10.0 - 10.0 * g), UP, RIGHT, (9.0, 3.4, w * 0.92 / 3.5 * 0.92), "base")
    cloud(-68.0, 25.0)
    cloud(-10.0, 25.0)
    cloud(58.0, 34.0)
    spin(-68.0, T - 4.0, T - 20.0, 17.0, 8.0, 0.0, "funnel")
    spin(-10.0, T - 4.0, T - 66.0, 17.0, 2.4, 9.0, "funnel")
    spin(58.0, T - 4.0, B + 7.0, 23.0, 4.0, -13.0, "funnel")
    fx = 58.0 - 13.0 * math.sin(2.6)
    for k in range(3):                                           # the skirt of dust
        r = 12.0 + 6.4 * k
        m = round(TAU * r / 8.0)
        for j in range(m):
            a = TAU * j / m + 0.4 * k
            o = at(math.cos(a), 0.0, 0.85 * math.sin(a))
            f.plate(at(fx, B + 6.0 + 3.4 * k) + o * r, W.unit(o + UP * 0.9), W.unit(at(-math.sin(a), 0.1, math.cos(a))), (5.2, 2.6, 6.2), "dust")
    for i in range(11):                                          # boards going round
        a = 2.399963 * i
        r = 21.0 + 1.1 * i
        f.plate(at(fx + r * math.cos(a), B + 24.0 + 3.4 * i, 0.8 * r * math.sin(a)), W.unit(at(math.sin(3 * i), 1.0, math.cos(2 * i))), W.unit(at(-math.sin(a), 0.5 * math.sin(i), math.cos(a))), (2.8, 1.8, 9.0), "board")
    ground(f, -98.0, 98.0, B, rows=5, deep=28.0)
    for x, h in ((-82.0, 15.0), (-62.0, 12.0), (-6.0, 14.0)):        # trees, the last one bending
        lean = 0.0 if x < -10.0 else 0.35
        d = W.unit(at(lean, 1.0))
        bar(f, at(x, B + 3.0), at(x, B + 3.0) + d * h * 0.6, 3.0, 3.0, "trunk", 5.0)
        for k in range(4):                                       # a fir, four skirts of it
            r = 7.6 - 1.8 * k
            m = max(4, round(TAU * r / 5.6))
            for j in range(m):
                a = TAU * (j + 0.5 * (k % 2)) / m
                o = at(math.cos(a), 0.0, math.sin(a))
                f.plate(at(x, B + 3.0) + d * (h * 0.6 + 2.6 + 5.0 * k) + RIGHT * lean * 1.6 * k + o * r, W.unit(o + UP * 0.8), W.unit(np.cross(UP, o)), (6.0, 2.2, TAU * r / m * 0.88), "tree")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SuddenGuest": (sudden_guest, "How a crater is made in four pictures, the ground cut through: a burning rock falling, ground thrown up, the floor springing back, a quiet crater with a peak", "It stayed one second and they named the place after it. Each element is its own plant."),
    "FingerDown": (finger_down, "How a tornado comes down in three pictures: a turning lump under a cloud, a funnel halfway, touching the ground in a skirt of dust and boards", "The sky puts one finger on the map. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
