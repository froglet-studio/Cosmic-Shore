#!/usr/bin/env python3
"""A mudskipper bringing air to its eggs: cheeks full at the mouth of its burrow, and a room of air down in the mud."""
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


def rim(f, pts, part, w=4.4, thick=6.0, z=0.0, step=5.6, closed=True):
    """Only the edge of a shape, so that what is inside shows."""
    P = list(pts) + ([pts[0]] if closed else [])
    chain(f, [(x, y, z) for x, y in P], w, w, part, thick, step=step)




def strip(f, ox, y, part="ground", w=44.0):
    chain(f, ((ox - w, y - 1, 0), (ox, y + 1, 0), (ox + w, y - 1, 0)), 5.0, 5.0, part, 10.0, step=7.0)


def legs(f, ox, oy, xs, top, w, part="leg"):
    """Legs from the height top down to the ground, near ones in front and far ones behind."""
    for k, x in enumerate(xs):
        z = 7 if k % 2 else -7
        chain(f, ((ox + x, oy + top, z), (ox + x - 1, oy + 0.5 * top, z), (ox + x + 1, oy + 5, z)), w, 0.8 * w, part, 0.8 * w, step=5.2)


def beast(f, ox, oy, pts, part, eye=None, r=4.4, step=3.6, deep=1.0):
    """A whole outline filled in, with a hole for an eye and a lone tile in it."""
    shape(f, pts, ox, oy, 1.0, part, deep, step, holes=((eye[0], eye[1], r),) if eye else ())
    if eye:
        f.plate(at(ox + eye[0], oy + eye[1], 3), NEAR, UP, (3.3, 4.0, 3.3), "eye")


def skipper(f, ox, oy, k, flip, cheeks, part):
    """A mudskipper side on: blunt head with pop eyes on top, cheeks blown up, arm-like fins and a sail on its back."""
    c = 7 if cheeks else 0
    B = [(38, 4), (35, 12), (26, 17), (14, 15), (-6, 11), (-28, 7), (-52, 6), (-52, -4), (-28, -6), (-4, -8), (10, -10 - 0.4 * c), (24, -11 - c), (34, -7 - c), (39, -3)]
    shape(f, [(x * k * flip, y * k) for x, y in B], ox, oy, 1.0, part, 1.0, 3.2)
    for x in (24, 32):
        shape(f, [(ox + k * (x * flip + 5.0 * math.cos(TAU * i / 10)), oy + k * (20 + 5.4 * math.sin(TAU * i / 10))) for i in range(10)], 0, 0, 1.0, "pop eye", 1.0, 3.0, holes=((ox + k * x * flip, oy + 20 * k, 1.9),))
    if cheeks:
        rim(f, [(ox + flip * k * (26 + 9 * math.cos(TAU * i / 14)), oy + k * (-6 + 9 * math.sin(TAU * i / 14))) for i in range(14)], "cheek full of air", 3.0, 5.0, z=6, step=3.6)
    for i in range(7):
        a = math.radians(118 - 7 * i)
        f.plate(at(ox + flip * k * (8 - 5 * i), oy + k * (22 - 0.8 * i)), NEAR, W.unit(RIGHT * flip * math.cos(a) + UP * math.sin(a)), (3.0 * k, 2.6, 17.0 * k), "sail on its back")
    for i in range(5):
        a = math.radians(150 + 15 * i)
        f.plate(at(ox + flip * k * (-52 + 7 * math.cos(a)), oy + k * (1 + 7 * math.sin(a))), NEAR, W.unit(RIGHT * flip * math.cos(a) + UP * math.sin(a)), (4.6 * k, 2.6, 14.0 * k), "tail")
    chain(f, ((ox + flip * k * 10, oy - 7 * k, 7), (ox + flip * k * 0, oy - 14 * k, 8), (ox + flip * k * 12, oy - 22 * k, 8)), 8.0 * k, 10.0 * k, "arm-like fin", 5.0, step=4.4)


def holds_its_breath_for_the_eggs():
    """A mudskipper bringing air to its eggs: a mud bank cut open, a burrow going down from its mouth and bending up again into a closed round room, the room's upper half full of air with eggs stuck to its ceiling over the level of the water; one mudskipper on top of the mud at the mouth, facing right, cheeks blown up, pop eyes, a sail on its back and arm-like fins; bubbles going along the burrow and up into the room."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + RIGHT * 34.0 + UP * 8.0, *a, **k)
    top = 34.0
    skipper(f, -26, top + 23, 0.9, 1.0, True, "mudskipper")
    out = [(28, top), (28, top - 30), (26, top - 62), (12, top - 86), (-14, top - 96), (-44, top - 92), (-62, top - 74), (-68, top - 48), (-58, top - 28), (-38, top - 20), (-18, top - 28), (-8, top - 48), (-10, top - 64), (0, top - 64), (6, top - 50), (6, top - 20), (6, top)]
    D = lambda p, q: math.hypot(p[0] - q[0], p[1] - q[1])

    def inside(x, y, P):
        c = False
        for (a, b), (d, e) in zip(P, P[1:] + P[:1]):
            if (b > y) != (e > y) and x < (d - a) * (y - b) / (e - b) + a:
                c = not c
        return c
    dense = [(a[0] + (b[0] - a[0]) * t / 8, a[1] + (b[1] - a[1]) * t / 8) for a, b in zip(out, out[1:] + out[:1]) for t in range(8)]
    s = 6.6
    for i in range(-18, 10):
        for j in range(17):
            x, y = s * i, top - 3 - s * j
            if inside(x, y, out) or min(D((x, y), p) for p in dense) < 4.6 or (abs(x - 17) < 14 and j == 0):
                continue
            f.plate(at(x, y), NEAR, UP, (s * 0.94, 9.0, s * 0.94), "mud")
    rim(f, out, "burrow wall", 4.0, 13.0, z=1, step=5.0, closed=False)
    for i in range(8):
        f.plate(at(-61 + 6.4 * i, top - 62), NEAR, RIGHT, (2.4, 8.0, 5.4), "top of the water")
    for i in range(6):
        a = math.radians(154 - 25.6 * i)
        x, y = -38 + 21 * math.cos(a), top - 49 + 20 * math.sin(a)
        for w, z in ((5.2, 0), (8.2, 3.0)):
            f.plate(at(x, y, z), NEAR, W.unit(RIGHT * math.cos(a) + UP * math.sin(a)), (w * (0.8 if z else 1.5), 4.0, w), "egg")
    for x, y, r in ((17, top - 16, 3.8), (15, top - 36, 3.4), (15, top - 56, 3.8), (4, top - 76, 3.4), (-14, top - 83, 3.8), (-34, top - 78, 3.4)):
        rim(f, [(x + r * math.cos(TAU * i / 9), y + r * math.sin(TAU * i / 9)) for i in range(9)], "bubble", 2.2, 4.0, z=2, step=2.6)
    lit(f, clear=11.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HoldsItsBreathForTheEggs": (holds_its_breath_for_the_eggs, "A mudskipper bringing air to its eggs: cheeks full at the mouth of its burrow, and a room of air down in the mud.", "Mouthful by mouthful it fills the nursery. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
