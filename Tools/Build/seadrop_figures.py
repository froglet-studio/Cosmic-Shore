#!/usr/bin/env python3
"""A drop of sea water under a microscope: a copepod, a crab's larva, an arrow worm and glassy diatoms."""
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

def swallowed_one_once():
    """A drop of sea water under a microscope: a big round field with a thick bright edge, and drifting in it a copepod with two long feelers held out like oars and one eye; the glassy larva of a crab, all spines and one great eye; an arrow worm, a clear dart with hooks for a mouth; a round diatom like a
    pillbox and a chain of small ones with long hairs."""
    f = Figure()
    rim(f, [(88 * math.cos(TAU * i / 60), 88 * math.sin(TAU * i / 60)) for i in range(60)], "edge of the field", 7.0, 10.0, step=6.2)
    # copepod, upper left, seen from above, head up
    ox, oy = -34.0, 34.0
    B = [(0, 24), (8, 20), (11, 10), (10, -2), (6, -11), (-6, -11), (-10, -2), (-11, 10), (-8, 20)]
    shape(f, B, ox, oy, 1.0, "copepod", 2.0, 3.2, holes=((0, 17, 2.4),))
    f.plate(at(ox, oy + 17, 3), NEAR, UP, (2.2, 4.0, 2.2), "one eye")
    for y in (6, -1):
        pass
    for i in range(4):
        f.plate(at(ox, oy - 14.5 - 4.4 * i), NEAR, UP, (5.4 - 0.5 * i, 5.0, 4.0), "tail of the copepod")
    for s in (-1, 1):
        chain(f, ((ox + 7 * s, oy + 21, 2), (ox + 20 * s, oy + 23, 2), (ox + 34 * s, oy + 14, 2), (ox + 39 * s, oy + 4, 2)), 2.4, 1.6, "long feeler", 3.0, step=4.4)
        for x, y in ((17, 26), (26, 22.6), (33, 18)):
            f.plate(at(ox + x * s, oy + y, 2), NEAR, W.unit(UP + RIGHT * 0.5 * s), (1.0, 1.8, 5.4), "hair of the feeler")
        for k in range(3):
            d = W.unit(RIGHT * s * (0.35 + 0.25 * k) - UP)
            f.plate(at(ox + 2.6 * s, oy - 30) + d * 6, NEAR, d, (1.3, 2.0, 9.0), "tail plume")
        for k in range(3):
            d = W.unit(RIGHT * s - UP * 0.7)
            f.plate(at(ox + 11 * s, oy + 8 - 6.4 * k, 1) + d * 3.4, NEAR, d, (1.8, 2.2, 6.6), "swimming leg")
    # crab larva, upper right
    ox, oy = 38.0, 34.0
    B = [(-12, 4), (-8, 13), (2, 15), (11, 10), (13, 0), (8, -8), (-3, -10), (-11, -5)]
    shape(f, B, ox, oy, 1.0, "crab larva", 2.0, 3.2, holes=((-5, 3, 4.6),))
    rim(f, [(ox - 5 + 4.4 * math.cos(TAU * i / 9), oy + 3 + 4.4 * math.sin(TAU * i / 9)) for i in range(9)], "great eye", 1.8, 4.0, z=3, step=3.2)
    f.plate(at(ox - 5, oy + 3, 3), NEAR, UP, (2.6, 4.0, 2.6), "great eye")
    chain(f, ((ox + 2, oy + 16, 0), (ox + 5, oy + 27, 0), (ox + 12, oy + 37, 0)), 3.4, 1.4, "spine on its back", 3.4, step=4.4)
    chain(f, ((ox - 11, oy - 7, 0), (ox - 16, oy - 17, 0), (ox - 18, oy - 28, 0)), 3.0, 1.2, "spine on its nose", 3.0, step=4.4)
    chain(f, ((ox + 9, oy - 8, 0), (ox + 19, oy - 14, 0), (ox + 27, oy - 11, 0), (ox + 32, oy - 2, 0)), 4.2, 3.4, "tail of the larva", 4.0, step=4.2)
    for s in (-1, 1):
        d = W.unit(UP + RIGHT * 0.55 * s)
        f.plate(at(ox + 33 + 2.2 * s, oy + 3), NEAR, d, (1.6, 2.4, 8.0), "fork of the tail")
    for x in (-5, 1, 6):
        chain(f, ((ox + x, oy - 10, 2), (ox + x - 3, oy - 19, 2), (ox + x - 1, oy - 25, 2)), 1.8, 1.2, "leg of the larva", 2.4, step=4.0)
    # arrow worm, across the bottom
    d = W.unit(RIGHT + UP * 0.16); n = np.cross(d, NEAR)
    c = at(-8.0, -36.0)
    for s in (-1, 1):
        for i in range(17):
            q = i / 16
            w = 5.4 * min(1, 0.55 + q * 3) * (1 - max(0, q - 0.8) * 2.2)
            f.plate(c + d * (38 - 76 * q) + n * s * w, NEAR, d, (1.8, 5.0, 4.4), "clear side of the arrow worm")
        for y0 in (-6, -30):
            for i in range(5):
                f.plate(c + d * (y0 - 3.0 * (i - 2) + 6) + n * s * (9.4 - 0.7 * abs(i - 2)), NEAR, W.unit(n * s - d * 0.4), (1.6, 2.0, 6.0 - abs(i - 2)), "side fin")
        for i in range(4):
            e = W.unit(d + n * s * (0.5 + 0.25 * i))
            f.plate(c + d * 41 + n * s * 2.6 + e * 4.4, NEAR, e, (1.3, 2.0, 7.4), "hook of its mouth")
        for i in range(3):
            e = W.unit(-d + n * s * (0.25 + 0.35 * i))
            f.plate(c - d * 40 + e * 5.0, NEAR, e, (1.8, 2.0, 8.0), "tail fin")
    for i in range(12):
        f.plate(c + d * (32 - 5.6 * i), NEAR, d, (1.8, 3.0, 4.0), "gut")
    # pillbox diatom and a chain
    ox, oy = 40.0, -56.0
    for r, w in ((12.5, 2.8), (6.5, 2.0)):
        m = round(TAU * r / 4)
        rim(f, [(ox + r * math.cos(TAU * i / m), oy + r * math.sin(TAU * i / m)) for i in range(m)], "round diatom", w, 5.0, step=4.0)
    for i in range(12):
        a = TAU * i / 12
        f.plate(at(ox + 9.6 * math.cos(a), oy + 9.6 * math.sin(a)), NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (1.2, 3.0, 3.4), "rib of the diatom")
    for i in range(5):
        x, y = -38 + 9.0 * i, -66 - 1.2 * (i - 2.5) ** 2 * 0.3
        rim(f, [(x - 3.4, y - 3), (x + 3.4, y - 3), (x + 3.4, y + 3), (x - 3.4, y + 3)], "small diatom", 1.6, 4.0, step=3.6)
        for s in (-1, 1):
            f.plate(at(x + 4.4, y + 8.6 * s), NEAR, W.unit(UP * s + RIGHT * 0.2), (0.9, 1.6, 10.0), "long hair")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SwallowedOneOnce": (swallowed_one_once, "A drop of sea water under a microscope: a copepod, a crab's larva, an arrow worm and glassy diatoms.", "Everyone who has ever swum has had some for breakfast. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
