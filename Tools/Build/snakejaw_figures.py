#!/usr/bin/env python3
"""A snake's skull twice, shut and gaping round an egg: the lower jaw swings down on a second hinge bone, and every tooth slants back."""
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



def walks_over_its_dinner():
    """How a snake swallows what is wider than its head, its skull twice, side on, facing right: above, the mouth shut, a long low skull with a round eye ring, the two jaws together with rows of teeth that all slant back; below, the mouth gaping round a great egg, the lower jaw let down on a second long bone that swings behind the skull like a hinge on a hinge, teeth hooked over the egg above and below, and the ribs of the neck beginning behind."""
    f = Figure()
    def skull(ox, oy, tilt, drop):
        c, s = math.cos(tilt), math.sin(tilt)
        def p(x, y, z=0.0):
            return (ox + c * x - s * y, oy + s * x + c * y, z)
        def q(pts, *a, **k):
            chain(f, [p(*u) for u in pts], *a, **k)
        q(((-40, 0), (-34, 14), (-10, 20), (14, 18), (36, 10), (50, 0)), 4.6, 4.0, "roof of the skull", 9.0, step=5.2)
        q(((-40, 0), (-14, 1), (10, 0), (50, -2)), 4.2, 4.0, "upper jaw", 9.0, step=5.2)
        for i in range(11):
            a = TAU * i / 11
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            u = p(10, 9)
            f.plate(at(u[0], u[1], 3) + d * 6.2, NEAR, np.cross(d, NEAR), (2.6, 4.0, 3.4), "eye ring")
        for i in range(8):
            q(((44 - 7 * i, -4, 2), (39 - 7 * i, -12, 2)), 2.8, 1.6, "tooth that slants back", 3.4, step=4.4)
        # quadrate and lower jaw
        h = p(-38, -2)
        if drop:
            k = (h[0] - 6, h[1] - 40)
            e = (k[0] + 80, k[1] - 34)
        else:
            k = (h[0] - 8, h[1] - 13)
            e = (k[0] + 92, k[1] - 4)
        chain(f, ((h[0], h[1], 1), (k[0], k[1], 1)), 5.6, 5.0, "second hinge bone", 7.0, step=4.8)
        chain(f, ((k[0], k[1], 0), (0.5 * (k[0] + e[0]), 0.5 * (k[1] + e[1]) - 5, 0), (e[0], e[1], 0)), 5.4, 4.0, "lower jaw", 8.0, step=5.2)
        dx, dy = W.unit(np.array([e[0] - k[0], e[1] - k[1]]))
        for i in range(8):
            t = 30 + 7.2 * i
            x, y = k[0] + dx * t, k[1] + dy * t - 4 * math.sin(math.pi * t / 92)
            chain(f, ((x, y + 4, 2), (x - 5, y + 11, 2)), 2.6, 1.6, "tooth that slants back", 3.4, step=4.2)
        # neck: vertebrae and ribs
        for i in range(5):
            x, y = h[0] - 11 - 9.6 * i, h[1] + 4 - 1.6 * i * tilt * 4
            f.plate(at(x, y, 0), NEAR, RIGHT, (8.0, 9.0, 7.4), "neck bone")
            chain(f, ((x, y - 5, 3), (x - 5, y - 16, 5), (x - 4, y - 28 - (12 if drop else 0), 3)), 2.4, 1.8, "rib", 3.0, step=4.8)
    skull(16, 66, 0.0, False)
    skull(4, 10, 0.38, True)
    # the egg
    E = []
    for i in range(26):
        a = TAU * i / 26
        r = 1.0 + 0.10 * math.cos(a)
        E.append((38 + 33 * math.cos(a), -25 + 25 * r * math.sin(a)))
    rim(f, E, "egg", 5.0, 14.0, step=5.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WalksOverItsDinner": (walks_over_its_dinner, "A snake's skull twice, shut and gaping round an egg: the lower jaw swings down on a second hinge bone, and every tooth slants back.", "First the left side takes a step, then the right. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
