#!/usr/bin/env python3
"""Four of the slowest animals: a sloth, a giant tortoise, a snail and a sea horse."""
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

def nobody_is_late():
    """Four of the slowest animals, two above two: a sloth hanging under a branch by its long hooked arms; a giant tortoise walking, neck out, its dome in big plates; a snail with its coiled shell
    on a trail; and a sea horse upright, its tail wound round a blade of sea grass."""
    f = Figure()
    # sloth
    ox, oy = -56.0, 56.0
    chain(f, ((ox - 44, oy + 32, 0), (ox - 10, oy + 36, 0), (ox + 20, oy + 34, 0), (ox + 46, oy + 38, 0)), 8.0, 6.4, "branch", 8.0, step=6.0)
    beast(f, ox, oy, ((-26, 6), (-30, -6), (-24, -20), (-8, -27), (10, -24), (22, -14), (24, -2), (14, 4), (0, -2), (-14, 0)), "shaggy body", None, 4.4, 3.8, 8.0)
    beast(f, ox, oy, ((22, -2), (20, 10), (26, 18), (37, 17), (43, 8), (40, -2), (31, -7)), "round face", (35.0, 8.0), 3.8, 3.4, 1.0)
    f.plate(at(ox + 42, oy + 4, 5.0), NEAR, UP, (4.0, 4.0, 4.0), "nose")
    for x, y, bx, hx, z in ((-24, 2, -27, -30, 5), (-14, 2, -15, -18, -5), (13, 2, 9, 6, 5), (20, 0, 17, 15, -5)):
        chain(f, ((ox + x, oy + y, z), (ox + bx, oy + 16, z), (ox + hx, oy + 31, z)), 6.4, 4.6, "long arm", 5.6, step=5.4)
        for k in (-2.6, 2.6):
            chain(f, ((ox + hx + k, oy + 33, z), (ox + hx + k + 1, oy + 43, z * 0.8), (ox + hx + k + 6, oy + 43, 0)), 2.0, 1.4, "hook of the claw", 2.2, step=4.6)
    for i in range(9):
        x = -24 + 5.4 * i
        f.plate(at(ox + x, oy - 21 - 6.5 * math.sin(math.pi * (i + 0.6) / 9), 0), NEAR, W.unit(-UP - RIGHT * 0.15), (2.6, 4.0, 7.4), "hanging hair")
    # tortoise
    ox, oy = 56.0, 52.0
    strip(f, ox, oy - 38, "ground", 70.0)
    beast(f, ox, oy, ((-33, -14), (-31, 2), (-22, 16), (-8, 24), (8, 23), (21, 14), (28, 1), (30, -12), (10, -17), (-12, -18)), "domed shell", None, 4.8, 4.0, 11.0)
    for x, y, r in ((-18, 1, 8), (-1, 6, 9), (16, 0, 8)):
        for k in range(6):
            a, b = TAU * k / 6, TAU * (k + 1) / 6
            chain(f, ((ox + x + r * math.cos(a), oy + y + r * math.sin(a), 8.5), (ox + x + r * math.cos(b), oy + y + r * math.sin(b), 8.5)), 2.2, 2.2, "edge of a plate", 3.0, step=5.0)
    for x, z in ((-25, 6), (-13, -6), (12, -6), (22, 6)):
        chain(f, ((ox + x, oy - 17, z), (ox + x + 1, oy - 34, z)), 9.0, 8.0, "thick leg", 8.0, step=5.6)
    chain(f, ((ox + 28, oy - 6, 0), (ox + 36, oy + 2, 0), (ox + 39, oy + 12, 0)), 7.4, 6.0, "wrinkled neck", 7.0, step=4.6)
    beast(f, ox, oy, ((33, 11), (34, 21), (41, 24), (49, 20), (51, 14), (45, 10)), "blunt head", (43.0, 18.0), 2.8, 2.8, 1.0)
    # snail
    ox, oy = -56.0, -56.0
    strip(f, ox, oy - 32, "slimy trail", 78.0)
    beast(f, ox, oy, ((-46, -28), (-30, -20), (0, -18), (20, -14), (28, 2), (37, 6), (43, -2), (40, -18), (32, -28)), "soft foot", None, 4.4, 3.8, 6.0)
    P = []
    for i in range(60):
        q = math.radians(-80) - TAU * 2.4 * i / 59
        r = 27.0 * (1 - i / 59) ** 0.8 + 1.5
        P.append((ox - 7 + r * math.cos(q), oy + 8 + r * math.sin(q), 0.0))
    chain(f, P, 9.4, 3.0, "coil of the shell", 12.0, step=6.0)
    for dx, h in ((-3, 23), (5, 19)):
        chain(f, ((ox + 36, oy + 4, dx), (ox + 38 + dx, oy + 4 + h, dx)), 2.4, 1.8, "eye stalk", 2.4, step=5.0)
        orb(f, ox + 38 + dx * 1.1, oy + 7 + h, dx, 2.8, "eye on its stalk", 2.4)
    chain(f, ((ox + 42, oy - 4, 0), (ox + 50, oy - 8, 0)), 2.2, 1.6, "short feeler", 2.2, step=4.4)
    # sea horse
    ox, oy = 56.0, -56.0
    strip(f, ox, oy - 46, "sea bed", 60.0)
    B = [(4, 27), (-3, 20), (-9, 9), (-9, -3), (-3, -13), (1, -22), (-3, -31), (-12, -35), (-21, -31), (-22, -23), (-14, -21)]
    for i, (w0, w1) in enumerate(((9, 12), (13, 19), (21, 20), (18, 13), (11, 9), (8.5, 7.5), (7.5, 6.5), (6.5, 5.5), (5.5, 4.5), (4.5, 3.5))):
        (x0, y0), (x1, y1) = B[i], B[i + 1]
        chain(f, ((ox + x0, oy + y0, 0), (ox + x1, oy + y1, 0)), w0, w1, "ring of the body", max(4.0, 9.0 - 0.6 * i), step=5.0)
    for x, y in ((-13, 23), (-20, 15), (-24, 6), (-22, -4), (-14, -13)):
        f.plate(at(ox + x, oy + y), NEAR, W.unit(RIGHT * -1 + UP * 0.3), (3.4, 3.6, 3.4), "knob down the back")
    beast(f, ox, oy, ((-1, 26), (-3, 36), (5, 42), (14, 38), (18, 32), (17, 25), (12, 22), (5, 22)), "horse's head", (9.0, 33.0), 3.2, 3.0, 1.0)
    chain(f, ((ox + 18, oy + 28, 0), (ox + 35, oy + 22, 0)), 6.0, 5.0, "long snout", 6.0, step=5.4)
    f.plate(at(ox + 37, oy + 21.4), W.unit(RIGHT - UP * 0.35), W.unit(UP + RIGHT * 0.35), (7.0, 3.0, 8.0), "little mouth")
    for x, y in ((-2, 42), (4, 47), (10, 45)):
        f.plate(at(ox + x, oy + y), NEAR, W.unit(RIGHT * (x - 4) * 0.12 + UP), (2.6, 3.0, 6.0), "crown")
    for i in range(5):
        q = math.radians(150 + 16 * i)
        f.plate(at(ox - 19 + 7 * math.cos(q), oy + 2 + 10 * math.sin(q)), NEAR, W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), (2.6, 2.4, 10.0), "fluttering fin")
    chain(f, ((ox - 18, oy - 44, 0), (ox - 17, oy - 27, 0), (ox - 20, oy - 16, 0)), 4.0, 2.4, "blade of sea grass", 2.6, step=6.0)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyIsLate": (nobody_is_late, "Four of the slowest animals: a sloth, a giant tortoise, a snail and a sea horse.", "They set off this morning. Do not wait up. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
