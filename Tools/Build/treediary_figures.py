#!/usr/bin/env python3
"""A trunk sawn across and what its rings say: the seed at the middle, wide wet years, a narrow band of drought and the scar of a fire."""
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


def ringof(f, cx, cy, R, part, w=4.4, th=12.0, step=6.2):
    n = round(TAU * R / step)
    for i in range(n):
        a = TAU * i / n
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(cx, cy) + d * R, NEAR, np.cross(d, NEAR), (w, th, TAU * R / n * 0.93), part)



def wrote_it_all_down():
    """What a tree remembers, a trunk sawn across: thick bark round a disc of many rings; near the middle the rings are wide, then a band of five squeezed close together where the rain failed, then wide again; at the lower right a black scar where a fire burned in, its edges rolled over by the later rings; and round the disc four small signs, each with a line to its own ring: a cloud with rain, a blazing sun, a flame, and a sprouting seed for the middle."""
    f = Figure()
    cx, cy = 0, 0
    def ring(r, w, part, th=9.0, gap=None):
        n = max(8, round(TAU * r / 5.8))
        for i in range(n):
            a = TAU * (i + 0.5) / n
            if gap and abs((a - gap[0] + math.pi) % TAU - math.pi) < gap[1]:
                continue
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            wob = 1.0 + 0.03 * math.sin(3 * a + 1.0) + 0.02 * math.sin(5 * a)
            f.plate(at(cx, cy) + d * r * wob, NEAR, np.cross(d, NEAR), (w, th, TAU * r / n * 0.92), part)
    fire = -0.80
    for r in (13, 21, 29):
        ring(r, 3.0, "wide ring")
    for r in (35.0, 38.6, 42.2, 45.8):
        ring(r, 1.9, "narrow ring")
    ring(52, 3.0, "wide ring", gap=(fire, 0.26))
    ring(60, 3.0, "wide ring", gap=(fire, 0.17))
    ring(68, 3.0, "wide ring", gap=(fire, 0.09))
    ring(77, 7.0, "bark", 14.0, gap=(fire, 0.10))
    for s in (-1, 1):
        P = []
        for r, g in ((50, 0.22), (58, 0.17), (66, 0.10), (74, 0.07)):
            a = fire + s * g
            P.append((r * math.cos(a), r * math.sin(a), 2))
        chain(f, P, 4.4, 4.4, "scar of the fire", 11.0, step=4.8)
    def line(a, b):
        chain(f, ((a[0], a[1], 7), (b[0], b[1], 7)), 1.6, 1.6, "line to its ring", 2.0, step=5.6)
    # the seed: upper left, to the middle
    rim(f, [(-90, 72), (-84, 79), (-74, 81), (-64, 78), (-60, 72), (-65, 66), (-75, 63), (-85, 66)], "seed", 3.4, 6.0, step=4.4)
    chain(f, ((-74, 83, 2), (-73, 90, 2)), 3.0, 2.6, "shoot", 3.6, step=4.4)
    for s in (-1, 1):
        chain(f, ((-72, 91, 2), (-72 + 9 * s, 97, 2)), 5.0, 3.4, "first leaf", 3.0, step=4.8)
    line((-64, 62), (-7, 7))
    # rain: upper right, to a wide ring
    rim(f, [(62, 80), (66, 90), (76, 94), (86, 90), (92, 82), (84, 76), (70, 76)], "cloud", 4.0, 7.0, step=4.8)
    for i in range(4):
        chain(f, ((67 + 6 * i, 71, 0), (65 + 6 * i, 62, 0)), 1.8, 1.8, "rain", 2.4, step=4.8)
    line((60, 62), (41, 42.5 + 4))
    # sun: lower left, to the narrow band
    for i in range(10):
        a = TAU * i / 10
        d = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(at(-78, -76) + d * 8, NEAR, np.cross(d, NEAR), (3.4, 4.0, 4.8), "blazing sun")
        f.plate(at(-78, -76) + d * 16, NEAR, d, (2.6, 3.0, 7.0), "ray")
    line((-62, -62), (-30, -29))
    # flame: lower right, to the scar
    rim(f, [(72, -98), (62, -86), (64, -74), (71, -80), (75, -54), (84, -70), (88, -64), (94, -84), (86, -98)], "flame", 3.8, 6.0, step=4.4)
    chain(f, ((76, -94, 2), (74, -82, 2), (79, -72, 2)), 4.4, 2.4, "flame", 4.0, step=4.4)
    line((63, -68), (55, -58))
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WroteItAllDown": (wrote_it_all_down, "A trunk sawn across and what its rings say: the seed at the middle, wide wet years, a narrow band of drought and the scar of a fire.", "It kept a diary and never learned to write. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
