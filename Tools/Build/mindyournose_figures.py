#!/usr/bin/env python3
"""A dolphin that minds its nose."""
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


def dolphin(f, x, y, z, k, tilt):
    """A dolphin side on, beak to the right and tilted down: a slim body, a round brow over a long beak, a sickle of a back fin, the flukes lying flat, and a sponge worn on the tip of the beak."""
    d = at(math.cos(tilt), -math.sin(tilt))
    e = W.unit(np.cross(d, NEAR))
    if e[1] < 0:
        e = -e
    B = at(x, y, z)
    def p(s, h, w=0.0):
        """s along the body, h toward its back; the tail bends up."""
        return B + (d * s + e * (h + 0.006 * min(0.0, s + 10.0) ** 2) + NEAR * w) * k
    for s, up, lo in ((-56.0, 2.2, 2.2), (-50.4, 3.2, 2.8), (-44.8, 4.4, 3.8), (-39.2, 5.6, 5.0), (-33.6, 7.0, 6.2), (-28.0, 8.2, 7.4), (-22.4, 9.2, 8.6), (-16.8, 10.0, 9.4), (-11.2, 10.4, 10.0), (-5.6, 10.6, 10.2), (0.0, 10.6, 10.0), (5.6, 10.4, 9.4), (11.2, 10.4, 8.6), (16.8, 11.0, 7.8), (22.0, 10.0, 7.2), (26.6, 6.4, 6.6)):
        f.plate(p(s, (up - lo) / 2), NEAR, d, ((up + lo) * k, 0.95 * (up + lo) * k, 5.3 * k), "dolphin")
    for m in range(4):                                                   # the beak: two jaws and the line between
        f.plate(p(31.4 + 4.6 * m, -1.2), NEAR, d, (4.4 * k, 6.4 * k, 4.4 * k), "beak")
        f.plate(p(30.8 + 4.4 * m, -5.4), NEAR, W.unit(d + 0.04 * e), (3.4 * k, 5.6 * k, 4.2 * k), "beak")
    f.plate(p(20.0, -0.6, 9.4), NEAR, d, (3.8 * k, 2.8 * k, 3.8 * k), "eye")
    for m, (s, L) in enumerate(((-3.0, 19.0), (-5.4, 14.6), (-8.0, 10.6), (-11.0, 7.0), (-14.0, 4.0))):    # one swept back fin, laid in courses
        f.plate(p(s, 12.0 + 3.7 * m), NEAR, d, (3.6 * k, 4.0 * k, L * k), "fin")
    for m in range(3):
        f.plate(p(7.0 - 4.6 * m, -8.6 - 5.0 * m, 6.0), NEAR, W.unit(-0.9 * d - e), ((8.0 - 1.8 * m) * k, 3.0 * k, 7.0 * k), "fin")
    T = p(-59.0, 0.0)
    a = W.unit(p(-59.0, 0.0) - p(-52.0, 0.0))
    for g in (-1.0, 1.0):                                                # flukes, flat like a whale's
        for m in range(4):
            u = W.unit(NEAR * g * 0.8 + 0.5 * a + W.unit(np.cross(a, NEAR)) * g * 0.5)
            f.plate(T + u * (2.0 + 5.4 * m) * k, W.unit(np.cross(u, a)), u, ((11.0 - 2.0 * m) * k, 2.8 * k, 5.2 * k), "fluke")
    P = p(52.0, -3.6)
    for m, w in enumerate((10.0, 15.0, 17.0, 15.0, 10.0)):                # the sponge, a ragged cone over the tip
        q = P + d * k * (4.4 * (m - 2))
        n = 7
        for i in range(n):
            t = TAU * (i + 0.5 * (m % 2)) / n
            u = e * math.cos(t) + NEAR * math.sin(t)
            f.plate(q + u * 0.44 * w * k, u, d, (0.44 * w * k, (3.0 + 1.6 * ((3 * i + m) % 3)) * k, 4.0 * k), "sponge")


def wears_a_sponge():
    """Dolphins that protect their beaks: a mother dolphin and her calf side on, one over the other, both slanting down to a sea floor of sharp stones, each with a sponge worn over the tip of its beak."""
    f = Figure()
    dolphin(f, 2.0, 41.0, 0.0, 1.12, 0.42)
    dolphin(f, -34.0, -18.0, 10.0, 0.62, 0.30)
    for i in range(14):
        h = 9.0 + 5.0 * math.sin(2.7 * i) + 3.0 * math.sin(1.1 * i)
        f.plate(at(-86.0 + 13.4 * i, -62.0 + h / 2), NEAR, W.unit(at(0.24 * math.sin(4.0 * i), 1.0)), (11.6, 40.0 + 6.0 * math.sin(3.0 * i), h + 8.0), "stone")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindYourNose": (wears_a_sponge, "A dolphin and her calf nosing along a stony sea floor, each with a sponge worn over its beak.", "Her mother showed her which one to wear. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
