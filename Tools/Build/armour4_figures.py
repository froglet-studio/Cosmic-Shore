#!/usr/bin/env python3
"""Four animals in armour: an armadillo, a pangolin, an ankylosaur and an Indian rhinoceros."""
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

def wearing_it_to_the_office():
    """Four animals in armour side on, all facing right, two over two on strips of ground: an armadillo in bands, with a pointed face and tall ears; a pangolin, all over big overlapping scales with a
    long heavy tail; an ankylosaur, low and wide with rows of spikes and a club on its tail; and an Indian rhinoceros in plates with folds between them and one horn."""
    f = Figure()
    # armadillo
    ox, oy = -56.0, 46.0
    strip(f, ox, oy - 32, "ground", 80.0)
    beast(f, ox, oy, ((-28, -14), (-29, -2), (-24, 8), (-14, 13), (-14, -14)), "hip shield", None, 4.4, 3.8, 6.0)
    beast(f, ox, oy, ((8, 13), (17, 7), (21, -2), (19, -13), (8, -14)), "shoulder shield", None, 4.4, 3.8, 6.0)
    for i in range(6):
        x = -11.5 + 3.6 * i
        chain(f, ((ox + x, oy - 14, 2), (ox + x + 1.2, oy, 6), (ox + x, oy + 15.5, 2)), 2.7, 2.7, "band", 5.0, step=5.8)
    beast(f, ox, oy, ((20, -4), (24, 5), (31, 4), (45, -9), (43, -12), (28, -11)), "pointed face", (30.0, -2.5), 2.6, 2.6, 1.0)
    for x in (22, 27):
        chain(f, ((ox + x, oy + 5, 3), (ox + x - 2, oy + 17, 3)), 4.0, 3.0, "tall ear", 2.6, step=5.2)
    chain(f, ((ox - 28, oy - 8, 0), (ox - 36, oy - 18, 0), (ox - 42, oy - 26, 0)), 4.6, 2.0, "ringed tail", 4.4, step=4.0)
    for x, z in ((-23, 6), (-15, -6), (11, 6), (18, -6)):
        chain(f, ((ox + x, oy - 14, z), (ox + x + 1, oy - 28, z)), 5.6, 4.8, "short leg", 5.0, step=4.8)
    # pangolin
    ox, oy = 56.0, 46.0
    strip(f, ox, oy - 32, "ground", 92.0)
    back = [(-48, -24), (-36, -16), (-24, -4), (-10, 8), (6, 12), (19, 6), (28, -2)]
    P = np.array(back, float)
    L = np.concatenate(([0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))))
    for row in range(4):
        for i in range(13):
            s = L[-1] * (i + 0.5 * (row % 2) + 0.3) / 13.5
            x, y = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])
            deep = 6.4 * row * (0.32 + 0.68 * math.sin(math.pi * min(1.0, 0.12 + 0.8 * s / L[-1])))
            f.plate(at(ox + x + 0.2 * deep, oy + y - deep, 7 - row), W.unit(NEAR + (UP - RIGHT * 0.4) * 0.5), W.unit(-RIGHT * 0.85 - UP * 0.5), (7.0, 3.0, 9.4), "big scale")
    beast(f, ox, oy, ((25, -2), (30, 1), (37, -3), (47, -13), (44, -16), (30, -13), (24, -11)), "narrow face", (34.0, -6.0), 2.4, 2.6, 1.0)
    for x, z in ((-13, 6), (-4, -6), (13, 6), (20, -6)):
        chain(f, ((ox + x, oy - 12, z), (ox + x + 2, oy - 28, z)), 6.0, 5.0, "clawed leg", 5.4, step=5.0)
    # ankylosaur
    ox, oy = -56.0, -42.0
    strip(f, ox, oy - 32, "ground", 96.0)
    beast(f, ox, oy, ((-26, -14), (-26, 0), (-14, 9), (4, 11), (18, 6), (25, -3), (23, -14), (0, -18)), "low wide body", None, 5.0, 4.0, 11.0)
    for x, y in ((-24, 5), (-14, 13), (-3, 16), (8, 15), (18, 10)):
        chain(f, ((ox + x, oy + y, 0), (ox + x - 3, oy + y + 9, 0)), 6.0, 1.8, "spike", 5.0, step=4.6)
    for x, y in ((-18, 1), (-6, 4), (6, 4), (16, -1), (-12, -8), (0, -7), (12, -8)):
        f.plate(at(ox + x, oy + y, 9.5), NEAR, W.unit(UP + RIGHT * 0.2), (5.4, 6.0, 5.4), "stud")
    beast(f, ox, oy, ((23, -2), (29, 4), (40, 1), (46, -7), (43, -13), (27, -12)), "blunt head", (35.0, -4.0), 2.6, 2.8, 1.0)
    for x, y, u, v in ((28, 4, 22, 11), (27, -12, 21, -17)):
        chain(f, ((ox + x, oy + y, 3), (ox + u, oy + v, 3)), 4.4, 2.0, "cheek horn", 3.6, step=4.6)
    chain(f, ((ox - 26, oy - 4, 0), (ox - 38, oy - 5, 0), (ox - 47, oy + 1, 0)), 8.0, 4.4, "stiff tail", 6.0, step=5.4)
    orb(f, ox - 53, oy + 4, 0, 8.0, "club", 4.4)
    for x, z in ((-20, 7), (-11, -7), (11, 7), (19, -7)):
        chain(f, ((ox + x, oy - 15, z), (ox + x + 1, oy - 28, z)), 8.0, 7.4, "thick leg", 7.4, step=5.0)
    # rhinoceros
    ox, oy = 56.0, -42.0
    strip(f, ox, oy - 34, "ground", 100.0)
    beast(f, ox, oy, ((-38, -14), (-39, 6), (-32, 17), (-21, 19), (-19, -16)), "rump plate", None, 4.6, 3.8, 9.0)
    beast(f, ox, oy, ((-15, -17), (-16, 18), (-2, 16), (3, 14), (3, -17)), "middle plate", None, 4.6, 3.8, 9.0)
    beast(f, ox, oy, ((7, -15), (7, 15), (18, 17), (24, 8), (23, -11)), "shoulder plate", None, 4.6, 3.8, 9.0)
    beast(f, ox, oy, ((25, 6), (29, 9), (36, 2), (42, -2), (50, -4), (53, -12), (48, -18), (36, -15), (26, -8)), "long head", (36.0, -5.0), 2.8, 2.8, 1.0)
    chain(f, ((ox + 48, oy - 3, 0), (ox + 50, oy + 6, 0), (ox + 48, oy + 15, 0)), 7.0, 2.0, "horn", 5.0, step=4.6)
    for x in (26, 31):
        chain(f, ((ox + x, oy + 9, 2), (ox + x - 1, oy + 17, 2)), 4.6, 3.0, "ear", 2.6, step=4.4)
    for x, z in ((-34, 7), (-23, -7), (10, 7), (20, -7)):
        chain(f, ((ox + x, oy - 17, z), (ox + x, oy - 30, z)), 9.0, 8.0, "pillar leg", 8.0, step=5.0)
    chain(f, ((ox - 39, oy + 10, 0), (ox - 44, oy - 2, 0), (ox - 43, oy - 12, 0)), 2.6, 2.4, "thin tail", 2.6, step=5.0)
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "WearingItToTheOffice": (wearing_it_to_the_office, "Four animals in armour: an armadillo, a pangolin, an ankylosaur and an Indian rhinoceros.", "None of them has ever been asked to a pillow fight twice. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
