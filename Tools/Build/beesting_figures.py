#!/usr/bin/env python3
"""A honeybee, and its barbed sting left behind in the skin with the bag of poison still on it."""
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



def bee(f, ox, oy):
    """A honeybee side on, facing left: head, furry chest, striped pointed belly, two wings up, legs under it."""
    def oval(x, y, rx, ry, part, n=12, w=4.4):
        rim(f, [(ox + x + rx * math.cos(t), oy + y + ry * math.sin(t)) for t in np.linspace(0, TAU, n + 1)[:-1]], part, w, 9.0, step=5.0)
    oval(-54, 0, 11, 13, "head of the bee")
    f.plate(at(ox - 57, oy + 3, 4), NEAR, UP, (4.4, 5.0, 7.4), "eye")
    oval(-26, 5, 16, 17, "chest of the bee", 14)
    for x, y in ((-31, 10), (-22, 11), (-34, 1), (-26, 3), (-18, 2), (-29, -6), (-21, -5)):
        f.plate(at(ox + x, oy + y, 3), NEAR, W.unit(RIGHT + UP), (3.6, 4.0, 3.6), "fur")
    B = [(-8, 4), (-2, 15), (14, 19), (32, 14), (48, 3), (60, -12), (44, -14), (24, -14), (6, -10)]
    rim(f, [(ox + x, oy + y) for x, y in B], "belly of the bee", 4.6, 10.0, step=5.2)
    for x, a, b in ((8, 13, -7), (20, 14, -11), (32, 9, -11), (43, 1, -11)):
        chain(f, ((ox + x, oy + a, 2), (ox + x + 2, oy + b, 2)), 5.0, 5.0, "stripe", 8.0, step=5.0)
    for d, L, h in ((0, 40, 34), (-14, 28, 34)):
        P = [(-22 + d * 0.4, 25), (-14 + d, 25 + h * 0.6), (2 + d, 25 + h), (14 + d + L * 0.2, 25 + h * 0.92), (12 + d + L * 0.15, 25 + h * 0.55), (-6 + d * 0.5, 27)]
        rim(f, [(ox + x, oy + y) for x, y in P], "wing", 3.0, 4.0, z=-3.0 if d else 3.0, step=5.0)
    for x, dx in ((-36, -10), (-26, 0), (-15, 9)):
        chain(f, ((ox + x, oy - 15, 0), (ox + x + dx * 0.4, oy - 25, 0), (ox + x + dx, oy - 34, 0)), 3.0, 2.2, "leg", 4.0, step=4.8)
    for q in (0, 6):
        chain(f, ((ox - 60, oy + 13, 0), (ox - 66 - q, oy + 24 - q, 0), (ox - 76 - q, oy + 21 - q, 0)), 2.4, 2.0, "feeler", 3.0, step=4.6)


def cannot_take_it_back():
    """Why a honeybee stings only once: above, a honeybee side on, facing left, striped belly drawn out to a point; below, in a round frame, what it leaves behind, very large: the skin cut open, a straight sting sunk deep in it with barbs along both sides that all point back up, and on top of the skin the torn-off bag of poison still pumping between two bundles of muscle."""
    f = Figure()
    bee(f, 4, 58)
    cx, cy, R = 0, -62, 53
    ringof(f, cx, cy, R, "round frame", 4.4, 12.0, 6.2)
    chain(f, ((58, 38, 0), (22, -10, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    chain(f, ((70, 38, 0), (50, -36, 0)), 2.0, 2.0, "line of the closer look", 2.4, step=5.4)
    for y in (-66, -73, -87):
        w = math.sqrt(46 ** 2 - (y - cy) ** 2)
        for s in (-1, 1):
            chain(f, ((s * (11 if y > -80 else 19), y, 0), (s * w, y, 0)), 5.0 if y > -70 else 3.4, 5.0 if y > -70 else 3.4, "skin", 12.0, step=5.6)
    G = [(9 * math.cos(t), -36 + 14 * math.sin(t)) for t in np.linspace(0, TAU, 13)[:-1]]
    shape(f, G, 0, 0, 1.0, "bag of poison", 2.0, 4.4)
    for s in (-1, 1):
        rim(f, [(s * (18 + 6 * math.cos(t)), -49 + 9 * math.sin(t)) for t in np.linspace(0, TAU, 9)[:-1]], "bundle of muscle", 3.6, 8.0, step=4.6)
        chain(f, ((s * 3.4, -54, 0), (s * 3.0, -78, 0), (s * 1.6, -104, 0)), 3.6, 3.0, "sting", 6.0, step=5.0)
        for j in range(4):
            y = -75 - 8.6 * j
            chain(f, ((s * 5.0, y - 3, 0), (s * 13.5, y + 5, 0)), 3.2, 2.0, "barb", 5.0, step=4.4)
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "CannotTakeItBack": (cannot_take_it_back, "A honeybee, and its barbed sting left behind in the skin with the bag of poison still on it.", "One argument, and it is the last. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
