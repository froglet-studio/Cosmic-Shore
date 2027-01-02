#!/usr/bin/env python3
"""How a phage multiplies: it stands on a bacterium and sends a thread in, the bacterium fills with new ones, and bursts."""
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

def borrows_your_kitchen():
    """How a virus that eats bacteria multiplies, in three pictures from left to right: a phage standing on a bacterium's wall and sending a thread in;
    the bacterium filled with new phage heads and tails; the wall burst open and the finished phages coming out."""
    f = Figure()
    def phage(x, y, k, up=1.0, tilt=0.0):
        c, s = math.cos(tilt), math.sin(tilt)
        def T(a, b):
            return x + k * (a * c - b * s), y + up * k * (a * s + b * c)
        head = [T(a, b) for a, b in ((0, 56), (10, 50), (10, 37), (0, 31), (-10, 37), (-10, 50))]
        rim(f, head, "phage's head", 3.4 * k + 0.8, 8.0 * k, 0.0, 4.6)
        a, b = T(0, 43.5), T(0, 44)
        f.plate(at(a[0], a[1]), NEAR, UP, (9.0 * k, 6.0 * k, 9.0 * k), "phage's head")
        p, q = T(0, 29), T(0, 4)
        chain(f, ((p[0], p[1], 0), (q[0], q[1], 0)), 5.4 * k, 5.4 * k, "phage's tail", 5.4 * k, step=3.8 * k + 0.6)
        for v in (-1, 1):
            for w in (8, 15):
                P = [T(v * 2, 4), T(v * w, 11 if w == 15 else 9), T(v * (w + 5), 0)]
                chain(f, [(a, b, 4 if w == 8 else -4) for a, b in P], 1.9, 1.5, "phage's leg", 2.0, step=4.6)
    def germ(ox, oy, gap=0.0):
        pts = []
        for i in range(37):
            q = math.radians(90 + gap + (360 - 2 * gap) * i / 36)
            pts.append((ox + 23 * abs(math.cos(q)) ** 0.8 * (1 if math.cos(q) > 0 else -1), oy + 46 * abs(math.sin(q)) ** 0.7 * (1 if math.sin(q) > 0 else -1)))
        rim(f, pts, "bacterium's wall", 4.2, 9.0, 0.0, 5.4, closed=False)
    # lands and sends its thread in
    ox, oy = -64.0, -24.0
    germ(ox, oy)
    phage(ox, oy + 49, 0.95)
    P = [(ox + 7 * math.sin(0.9 * i) * min(1, i / 3), oy + 38 - 5.0 * i, 0) for i in range(10)]
    chain(f, P, 2.4, 2.4, "thread going in", 2.4, step=4.4)
    # fills it
    ox = 0.0
    germ(ox, oy)
    for x, y in ((-10, 24), (10, 26), (-12, 2), (12, -22), (-9, -26)):
        rim(f, [(ox + x + 6.4 * math.cos(q), oy + y + 6.4 * math.sin(q)) for q in [TAU * (i + 0.5) / 6 for i in range(6)]], "new head", 2.8, 5.0, 0.0, 4.4)
        f.plate(at(ox + x, oy + y), NEAR, UP, (5.4, 4.0, 5.4), "new head")
    for x, y in ((11, 5), (1, -10), (0, 12)):
        chain(f, ((ox + x, oy + y - 5, 0), (ox + x, oy + y + 5, 0)), 3.6, 3.6, "new tail", 3.6, step=3.4)
    # bursts
    ox = 64.0
    germ(ox, oy, 34)
    for x, y, q, L in ((-20, 46, 135, 10), (20, 46, 45, 10)):
        a = math.radians(q)
        chain(f, ((ox + x, oy + y, 0), (ox + x + L * math.cos(a), oy + y + L * math.sin(a), 0)), 4.2, 3.6, "torn edge", 8.0, step=5.0)
    phage(ox, oy - 40, 0.62)
    phage(ox - 17, oy + 48, 0.7, tilt=0.45)
    phage(ox + 17, oy + 50, 0.7, tilt=-0.45)
    phage(ox, oy + 2, 0.62)
    arrow(f, (-41, -82, 0), (-24, -82, 0), 4.0)
    arrow(f, (24, -82, 0), (41, -82, 0), 4.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BorrowsYourKitchen": (borrows_your_kitchen, "How a phage multiplies: it stands on a bacterium and sends a thread in, the bacterium fills with new ones, and bursts.", "One guest, no luggage, and half an hour later a hundred of him. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
