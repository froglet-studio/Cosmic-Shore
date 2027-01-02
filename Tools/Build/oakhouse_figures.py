#!/usr/bin/env python3
"""An old oak and who lives in it: an owl, a squirrel, a woodpecker, a nesting bird and a badger under the roots."""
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

def mind_the_owl():
    """An old oak and who lives in it: a broad trunk that opens into great boughs with leaves in heaps, an owl face on in a round hole, a squirrel sitting on a bough with its tail up, a woodpecker upright on
    the bark, a nest with a bird on it, and under the roots a badger in its burrow, the ground cut open."""
    f = Figure()
    base = f.plate
    f.plate = lambda c, *a, **k: base(c + UP * 4, *a, **k)
    big = lambda pts, k: [(x * k, y * k) for x, y in pts]
    # trunk as an outline filled, with a hole for the owl
    trunk = ((-26, -46), (-20, -20), (-20, 8), (-30, 30), (-12, 34), (0, 24), (12, 36), (30, 32), (20, 8), (20, -20), (27, -46))
    shape(f, trunk, 0.0, 0.0, 1.0, "bark", 8.0, 5.4, holes=((0.0, 2.0, 16.5),))
    # owl
    for i in range(18):
        q = TAU * i / 18
        f.plate(at(16 * math.cos(q), 2 + 16 * math.sin(q), 7), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (6.0, 2.6, 4.8), "lip of the hole")
    for s in (-1, 1):
        for i in range(8):
            q = TAU * i / 8
            f.plate(at(s * 6.0 + 4.8 * math.cos(q), 6 + 4.8 * math.sin(q), 5), NEAR, W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (2.0, 2.0, 3.4), "owl's eye")
        f.plate(at(s * 6.0, 6, 5), NEAR, UP, (3.2, 2.4, 3.2), "pupil")
        f.plate(at(s * 8.0, 13.4, 5), NEAR, W.unit(UP + RIGHT * 0.5 * s), (2.6, 2.4, 4.4), "ear tuft")
    f.plate(at(0, 2, 7), NEAR, UP, (2.6, 3.0, 4.4), "beak")
    # boughs and leaves
    for P in (((-24, 30), (-46, 40), (-74, 40), (-94, 48)), ((-20, 32), (-38, 60), (-58, 82)), ((2, 30), (-2, 56), (4, 90)), ((22, 32), (42, 58), (60, 84)), ((26, 30), (52, 38), (78, 34), (98, 42))):
        chain(f, [(x, y, 0) for x, y in P], 9.0, 4.4, "bough", 8.0, step=6.0)
    for cx, cy, r in ((-94, 104, 14), (-60, 102, 18), (-24, 116, 20), (18, 118, 20), (58, 104, 18), (90, 88, 15), (-4, 98, 16)):
        n = round(r * r * 0.12)
        for i in range(n):
            v = 1 - 2 * (i + 0.5) / n
            q = i * 2.39996 + cx
            c = math.sqrt(1 - v * v)
            m = RIGHT * c * math.cos(q) + UP * v * 0.8 + NEAR * c * math.sin(q) * 0.7
            f.plate(at(cx, cy) + m * r, W.unit(m + NEAR * 0.3), W.unit(RIGHT * math.sin(5 * q) + UP * math.cos(5 * q)), (6.0, 2.6, 7.4), "leaf")
    # squirrel on the right bough
    ox, oy, k = 78.0, 40.0, 1.45
    beast(f, ox, oy, big(((-8, 0), (-9, 9), (-3, 16), (4, 15), (9, 6), (8, 0)), k), "squirrel", None, 3.4, 3.4, 4.0)
    beast(f, ox, oy, big(((0, 15), (1, 22), (7, 24), (14, 19), (12, 15), (6, 13)), k), "squirrel's head", (10.0, 27.6), 2.4, 2.6, 1.0)
    f.plate(at(ox + 4, oy + 39), NEAR, UP, (3.0, 2.6, 6.4), "ear")
    chain(f, ((ox - 14, oy + 3, 0), (ox - 26, oy + 13, 0), (ox - 26, oy + 32, 0), (ox - 16, oy + 41, 0), (ox - 9, oy + 34, 0)), 8.0, 9.0, "bushy tail", 6.0, step=5.2)
    chain(f, ((ox + 9, oy + 14, 3), (ox + 18, oy + 17, 3)), 3.0, 2.6, "paw", 3.0, step=4.4)
    f.plate(at(ox + 22, oy + 18, 3), NEAR, UP, (5.0, 5.0, 6.0), "acorn")
    # woodpecker on the left side of the trunk
    chain(f, ((-32, -30, 2), (-35, -14, 2), (-35, 0, 2)), 6.4, 10.0, "woodpecker", 7.0, step=5.0)
    beast(f, -37.0, 9.0, big(((-5, -4), (-6, 3), (-1, 7), (5, 3), (4, -4)), 1.5), "woodpecker's head", (-0.5, 1.0), 2.2, 2.4, 1.0)
    chain(f, ((-29, 11, 0), (-19, 9, 0)), 3.2, 1.8, "bill", 3.0, step=4.4)
    chain(f, ((-41, 18, 0), (-50, 21, 0)), 4.0, 2.4, "crest", 3.0, step=4.4)
    chain(f, ((-31, -34, 2), (-25, -44, 2)), 4.4, 3.0, "stiff tail", 3.0, step=4.8)
    # nest on the left bough
    for i in range(11):
        q = math.radians(185 + 170 * i / 10)
        f.plate(at(-74 + 17 * math.cos(q), 57 + 11 * math.sin(q), 4), W.unit(RIGHT * math.cos(q) + UP * math.sin(q)), W.unit(UP * math.cos(q) - RIGHT * math.sin(q)), (11.0, 4.0, 5.2), "nest")
    beast(f, -76.0, 60.0, ((-20, 9), (-12, 0), (8, 0), (15, 6), (12, 12), (-4, 10)), "sitting bird", None, 2.0, 3.4, 3.0)
    beast(f, -76.0, 60.0, ((6, 11), (5, 19), (12, 23), (19, 19), (18, 12)), "bird's head", (12.4, 17.6), 2.2, 2.4, 1.0)
    chain(f, ((-56, 77, 0), (-48, 75, 0)), 3.0, 1.6, "bird's bill", 2.4, step=4.0)
    # ground cut open
    for i in range(27):
        x = -98 + 7.5 * i
        if abs(x + 62) < 9:
            continue
        f.plate(at(x, -49), UP, RIGHT, (18.0, 5.0, 6.8), "ground")
    for P in (((-20, -50), (-30, -62), (-24, -78)), ((0, -52), (4, -66), (-2, -84), (4, -98)), ((20, -52), (34, -62), (52, -64)), ((12, -52), (18, -74), (14, -92))):
        chain(f, [(x, y, 0) for x, y in P], 5.4, 2.0, "root", 5.0, step=5.6)
    tunnel = ((-68, -48), (-72, -58), (-96, -68), (-106, -86), (-98, -106), (-66, -114), (-32, -108), (-24, -90), (-34, -72), (-54, -64), (-57, -48))
    rim(f, tunnel, "wall of the burrow", 4.0, 12.0, 0.0, 5.6, closed=False)
    ox, oy, k = -70.0, -88.0, 1.3
    beast(f, ox, oy, big(((-22, -10), (-23, -1), (-14, 7), (0, 8), (9, 4), (9, -8), (0, -11)), k), "badger", None, 3.4, 3.8, 6.0)
    beast(f, ox, oy, big(((9, 4), (13, 8), (18, 6), (28, -4), (26, -8), (10, -8)), k), "striped face", (22.0, 1.4), 2.4, 2.6, 1.0)
    for x in (-21, -11, 5):
        f.plate(at(ox + x, oy - 17, 3), NEAR, UP, (6.0, 5.0, 5.4), "short leg")
    lit(f, clear=15.0, far=170.0)
    del f.plate
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "MindTheOwl": (mind_the_owl, "An old oak and who lives in it: an owl, a squirrel, a woodpecker, a nesting bird and a badger under the roots.", "No rent since 1620. Nobody has read the lease. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
