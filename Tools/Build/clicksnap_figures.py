#!/usr/bin/env python3
"""A click beetle on its back with a peg held at the edge of a pit, and the same beetle thrown into the air as the peg snaps home."""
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



def lands_on_its_feet_anyhow():
    """How a click beetle gets off its back, in two pictures one over the other: below, the long beetle lying on its back on the ground, its six legs in the air, its body arched like a bridge so that only its head end and its tail end touch, and underneath the bend, now on top, a long peg held back at the lip of a pit; above, the same beetle folded the other way like a book, in the air, the peg gone home into the pit, its legs trailing, an arrow going up from the ground to it."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * -2, *a, **k)
    def beetle(place, bend, cocked):
        # place(u, v): along the body from head (-) to tail (+), v away from the ground side
        U = lambda u, v, z=0: place(u, v, z)
        back = [(-52, 1), (-46, -5), (-34, -8), (-20, -8.5)]
        front = [(-50, 6), (-40, 9), (-28, 10), (-18, 9)]
        chain(f, [U(*p) for p in back], 5.0, 5.4, "front shield", 12.0, step=5.0)
        chain(f, [U(*p) for p in front], 4.4, 4.4, "front shield", 12.0, step=5.0)
        chain(f, [U(*p) for p in ((-12, -9), (8, -10), (30, -9), (48, -5), (58, 2))], 5.6, 4.6, "wing case", 13.0, step=5.2)
        chain(f, [U(*p) for p in ((-8, 9), (10, 10), (30, 9), (46, 6), (56, 3))], 4.4, 4.0, "belly", 12.0, step=5.0)
        for s in (-1, 1):
            chain(f, [U(-55, 1, 4 * s), U(-63, 5, 6 * s), U(-72, 5, 8 * s)], 2.6, 1.6, "feeler", 2.6, step=4.2)
        for u, d in ((-34, -1), (0, 1), (18, 1)):
            for z in (-5, 7):
                q = u + (3 if z > 0 else -2)
                chain(f, [U(q, 13, z), U(q + 6 * d, 21, z), U(q + 1 * d, 30, z)], 2.8, 1.6, "leg", 3.0, step=4.4)
        for u in (6, 22, 38):
            chain(f, [U(u, -5, 2), U(u + 1.5, 5, 2)], 3.4, 3.4, "groove of the wing case", 7.0, step=4.8)
        f.plate(at(*U(-44, 1.5, 6)), NEAR, UP, (5.0, 6.0, 5.0), "eye")
        # peg and pit
        if cocked:
            chain(f, [U(-24, 13, 1), U(-14, 15.5, 1), U(-5, 15, 1)], 5.0, 3.0, "peg", 6.0, step=4.4)
        else:
            chain(f, [U(-22, 11, 1), U(-13, 8, 1), U(-3, 2, 1)], 5.0, 3.0, "peg", 6.0, step=4.4)
    def lying(u, v, z=0):
        return (u, -60 + 17 * (1 - (u / 58) ** 2) + v, z)
    beetle(lying, 0, True)
    def flying(u, v, z=0):
        # a fold at u = -14: both halves swing up towards the legs
        t = 0.44 if u < -14 else 0.24
        s = -1 if u < -14 else 1
        L = abs(u + 14)
        c, q = math.cos(t), math.sin(t)
        x = -14 + s * (L * c - v * q)
        y = 40 + L * q + v * c
        return (x, y, z)
    beetle(flying, 0, False)
    strip(f, 0, -80, "ground", 88.0)
    arrow(f, (78, -62, 0), (78, 18, 0), 5.0)
    del f.plate
    lit(f, clear=8.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LandsOnItsFeetAnyhow": (lands_on_its_feet_anyhow, "A click beetle on its back with a peg held at the edge of a pit, and the same beetle thrown into the air as the peg snaps home.", "Click, and the right way up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
