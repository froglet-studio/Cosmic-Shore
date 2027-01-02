#!/usr/bin/env python3
"""A dog with burrs in its coat, and the hooks of one burr very large, with hairs caught in the bend."""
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



def takes_the_dog():
    """How a burr travels: above, a dog side on, trotting to the left with its tail up, three round burrs stuck in the long hair of its belly and leg; below, in a round frame, two hooks of a burr very large, standing up out of the burr's round side on straight stalks and bent over at the top like a crook, with long hairs of the dog's coat caught in the bend; two thin lines lead from one burr to the frame."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 10, *a, **k)
    ox, oy = 0, 60
    D = [(-70, 18), (-62, 24), (-53, 34), (-46, 37), (-38, 28), (-26, 20), (0, 18), (26, 19), (38, 17), (46, 28), (58, 38), (62, 34), (52, 20), (43, 6), (40, -8), (50, -20), (47, -40), (39, -40), (38, -22), (28, -10), (4, -8), (-14, -7), (-20, -20), (-31, -40), (-39, -39), (-30, -16), (-32, 0), (-42, 8), (-56, 9), (-69, 11)]
    rim(f, [(ox + x, oy + y) for x, y in D], "dog", 4.8, 11.0, step=5.2)
    f.plate(at(ox - 53, oy + 22, 0), NEAR, UP, (4.4, 6.0, 4.4), "eye")
    chain(f, ((ox - 43, oy + 32, 5), (ox - 36, oy + 24, 6), (ox - 37, oy + 13, 6)), 6.0, 4.4, "hanging ear", 4.0, step=4.8)
    for pts in (((-22, -6), (-10, -20), (-14, -42)), ((30, -8), (24, -22), (29, -42))):
        chain(f, [(ox + x, oy + y, -8) for x, y in pts], 6.0, 4.4, "far leg", 5.0, step=5.0)
    for x, y in ((-2, 2), (14, 4), (36, 2)):
        ringof(f, ox + x, oy + y, 4.8, "burr", 3.4, 7.0, 3.6)
        for q in range(8):
            a = TAU * (q + 0.5) / 8
            f.plate(at(ox + x + 9 * math.cos(a), oy + y + 9 * math.sin(a), 3), NEAR, W.unit(RIGHT * math.cos(a) + UP * math.sin(a)), (1.6, 2.0, 3.8), "prickle of the burr")
    cx, cy, R = 0, -66, 55
    ringof(f, cx, cy, R, "round frame", 4.6, 12.0, 6.2)
    chain(f, ((ox + 2, oy - 14, 4), (cx - 10, cy + 60, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    chain(f, ((ox + 10, oy - 14, 4), (cx + 20, cy + 58, 2)), 1.8, 1.8, "line of the closer look", 2.4, step=4.8)
    # the burr's side
    chain(f, [(cx + x, cy - 34 - 0.006 * x * x, 0) for x in range(-36, 38, 6)], 8.0, 8.0, "side of the burr", 13.0, step=5.6)
    for x in (-30, 6):
        S = [(cx + x, cy - 28, 0), (cx + x, cy + 4, 0)] + [(cx + x + 11 - 11 * math.cos(a), cy + 7 + 14 * math.sin(a), 0) for a in np.linspace(0.3, math.pi + 0.35, 9)]
        chain(f, S, 9.0, 6.0, "hook", 10.0, step=5.2)
    # one long hair of the coat drawn through both crooks, and one more under it
    for k, y in enumerate((10, 3)):
        for a, b in ((-23, -13) if k == 0 else (-23, -4), (-3, 0) if k == 0 else (-3, -1), (13, 23) if k == 0 else (13, 46)):
            chain(f, [(cx + q, cy + y + 1.4 * math.sin(q / 5.0), 0) for q in np.linspace(a, b, 5)], 3.0, 3.0, "hair", 4.0, step=4.4)
    del f.plate
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TakesTheDog": (takes_the_dog, "A dog with burrs in its coat, and the hooks of one burr very large, with hairs caught in the bend.", "It never paid for a ride. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
