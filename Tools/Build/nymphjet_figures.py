#!/usr/bin/env python3
"""A dragonfly's young under water, twice: drawing water in at its tail, then squirting it out and shooting forward."""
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



def breathes_out_and_goes():
    """How a dragonfly's young gets away under water, in two pictures one over the other, the same six-legged grub each time side on, facing left, with a big eye, wing stumps and a pointed tail: above, its belly swollen round, a stream of water going in at the tail, three small arrows pointing in, its legs spread on the bottom; below, the belly squeezed flat, a long jet of water shooting out behind it to the right and an arrow to the left before it, its legs folded back along its sides."""
    f = Figure()
    for k, oy in ((0, 48), (1, -44)):
        fat = 17 if k == 0 else 9
        ox = 0
        ringof(f, ox - 48, oy + 1, 10.5, "head", 4.6, 11.0, 4.8)
        ringof(f, ox - 50, oy + 5, 4.0, "eye", 3.0, 7.0, 3.4)
        chain(f, ((ox - 58, oy + 8, 2), (ox - 66, oy + 15, 2)), 2.0, 1.4, "feeler", 2.4, step=4.2)
        rim(f, [(ox - 36, oy + 7), (ox - 26, oy + 11), (ox - 14, oy + 10), (ox - 11, oy), (ox - 14, oy - 9), (ox - 27, oy - 9), (ox - 36, oy - 6)], "chest", 4.4, 11.0, step=4.8)
        for q in (0, 1):
            chain(f, ((ox - 22 + 7 * q, oy + 14, 4 - 6 * q), (ox - 8 + 8 * q, oy + 17 + 3 * (1 - k), 4 - 6 * q), (ox + 6 + 8 * q, oy + (20 if k == 0 else 15), 4 - 6 * q)), 5.0, 3.0, "wing stump", 3.4, step=4.8)
        A = [(ox - 7, oy + 8)] + [(ox - 7 + 62 * u, oy + 4 + fat * math.sin(math.pi * (0.16 + 0.80 * u)) - 2) for u in (0.2, 0.4, 0.6, 0.8)] + [(ox + 56, oy + 4), (ox + 56, oy - 4)] + [(ox - 7 + 62 * u, oy - 4 - fat * math.sin(math.pi * (0.16 + 0.80 * u)) + 2) for u in (0.8, 0.6, 0.4, 0.2)] + [(ox - 7, oy - 8)]
        rim(f, A, "belly", 4.8, 11.0, step=5.0)
        for u in (0.25, 0.5, 0.75):
            h = 0.72 * (2 + fat * math.sin(math.pi * (0.16 + 0.80 * u)))
            chain(f, ((ox - 7 + 62 * u, oy + h, 0), (ox - 4 + 62 * u, oy, 0), (ox - 7 + 62 * u, oy - h, 0)), 3.0, 3.0, "ring of the belly", 6.0, step=4.8)
        for s in (-1, 1):
            chain(f, ((ox + 60, oy + 4 * s, 0), (ox + 70, oy + 7 * s, 0)), 3.0, 1.6, "point of the tail", 3.0, step=4.4)
        for i, x in enumerate((-32, -24, -16)):
            for z in (-5, 6):
                if k == 0:
                    chain(f, ((ox + x, oy - 11, z), (ox + x - 9 + 9 * i, oy - 17, z), (ox + x - 14 + 14 * i, oy - 30, z)), 3.0, 1.8, "leg", 3.0, step=4.6)
                else:
                    chain(f, ((ox + x, oy - 11, z), (ox + x + 9, oy - 18, z), (ox + x + 27, oy - 17 - 2 * i, z)), 3.0, 1.8, "leg", 3.0, step=4.6)
        if k == 0:
            chain(f, [(x, oy - 33, 0) for x in range(-72, 90, 6)], 4.6, 4.6, "stream bed", 13.0, step=5.6)
            for y in (-12, 0, 12):
                arrow(f, (ox + 98, oy + 1.6 * y, 0), (ox + 77, oy + 0.7 * y, 0), 3.0)
        else:
            for y, L in ((0, 36), (8, 27), (-8, 27)):
                chain(f, ((ox + 74, oy + y * 0.8, 0), (ox + 74 + L * 0.5, oy + y * 1.3, 0), (ox + 74 + L, oy + y * 2.0, 0)), 4.4, 2.4, "jet of water", 5.0, step=5.2)
            arrow(f, (ox - 64, oy - 2, 0), (ox - 86, oy - 2, 0), 5.4)
    lit(f, clear=7.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "BreathesOutAndGoes": (breathes_out_and_goes, "A dragonfly's young under water, twice: drawing water in at its tail, then squirting it out and shooting forward.", "One breath, two uses. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
