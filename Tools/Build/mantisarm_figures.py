#!/usr/bin/env python3
"""A praying mantis with its arms folded, and one arm very large and open, spines down both blades and a fly between."""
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



def folds_on_a_fly():
    """How a praying mantis catches a fly, in two pictures one over the other: above, the mantis side on, facing left, three-cornered head with a great eye, long upright neck, long body on thin legs, its two spined arms folded under its chin; below, one arm very large, open like a jackknife, two rows of spines that will fit between each other, and the fly standing in the gap."""
    f = Figure()
    rim(f, [(-74, 88), (-66, 100), (-54, 110), (-38, 112), (-34, 100), (-42, 90), (-58, 84)], "three-cornered head", 4.2, 7.0, step=5.0)
    f.plate(at(-46, 102, 0), NEAR, W.unit(RIGHT + UP), (10.0, 8.0, 10.0), "great eye")
    for q in (0, 1):
        chain(f, ((-52 + 7 * q, 114, 0), (-62 + 10 * q, 125, 0), (-78 + 14 * q, 130, 0)), 2.0, 1.6, "feeler", 2.4, step=4.8)
    chain(f, ((-42, 86, 0), (-34, 70, 0), (-22, 52, 0)), 6.0, 8.0, "long neck", 7.0, step=5.2)
    rim(f, [(-20, 50), (0, 52), (30, 44), (62, 32), (84, 22), (66, 20), (36, 26), (6, 34), (-16, 40)], "body and wings", 4.2, 7.0, step=5.2)
    chain(f, ((-10, 45, 0), (24, 38, 0), (62, 27, 0)), 2.4, 2.0, "edge of the wing", 4.0, step=5.2)
    for x0, x1, x2 in ((-14, -26, -30), (0, 2, 10), (12, 30, 42)):
        chain(f, ((x0, 38, 0), (x1, 26, 0), (x2, 4, 0)), 2.8, 2.0, "thin leg", 4.0, step=5.0)
    chain(f, ((-32, 62, 0), (-50, 50, 0), (-70, 44, 0)), 6.0, 7.0, "folded arm", 6.0, step=5.0)
    chain(f, ((-74, 50, 0), (-62, 58, 0), (-46, 66, 0)), 5.0, 3.0, "folded arm", 6.0, step=5.0)
    hinge = (70, -54)
    def arm(a, L, w0, w1, part, inner, off):
        d = (math.cos(a), math.sin(a)); n = (-d[1] * inner, d[0] * inner)
        for s in (-1, 1):
            chain(f, [(hinge[0] + d[0] * L * q + n[0] * s * (w0 + (w1 - w0) * q) / 2, hinge[1] + d[1] * L * q + n[1] * s * (w0 + (w1 - w0) * q) / 2, 0) for q in np.linspace(0.03, 1, 6)], 4.4, 4.0, part, 8.0, step=5.4)
        for k in range(8):
            u = 26 + 14.0 * k + off
            if u < L - 4:
                w = (w0 + (w1 - w0) * u / L) / 2
                b = (hinge[0] + d[0] * u + n[0] * (w + 3), hinge[1] + d[1] * u + n[1] * (w + 3))
                e = (b[0] + n[0] * 11 - d[0] * 3, b[1] + n[1] * 11 - d[1] * 3)
                chain(f, ((*b, 0), (*e, 0)), 4.2, 2.0, "spine", 5.0, step=4.4)
    arm(math.pi + 0.36, 142, 16, 11, "upper arm", -1, 0)
    arm(math.pi - 0.20, 128, 11, 5, "forearm", 1, 7)
    ringof(f, hinge[0] + 5, hinge[1], 8.5, "elbow", 4.4, 9.0, 4.8)
    fx, fy = -48, -66
    ringof(f, fx - 12, fy, 6.0, "fly's head", 3.4, 6.0, 4.2)
    chain(f, ((fx - 5, fy, 0), (fx + 4, fy, 0), (fx + 13, fy, 0)), 8.0, 5.0, "fly's body", 7.0, step=4.8)
    chain(f, ((fx, fy + 5, 0), (fx + 10, fy + 11, 0), (fx + 20, fy + 12, 0)), 3.6, 3.0, "fly's wing", 3.0, step=4.6)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FoldsOnAFly": (folds_on_a_fly, "A praying mantis with its arms folded, and one arm very large and open, spines down both blades and a fly between.", "Not praying. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
