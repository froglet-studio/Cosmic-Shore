#!/usr/bin/env python3
"""Four seabirds going under for fish: a gannet folded like a dart, a pelican, a penguin and a cormorant."""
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

def head_first():
    """Four seabirds going under for fish, two over two, the top of the water across each: a gannet falling head down with its wings folded back like a dart; a brown pelican plunging with its big bill and pouch first;
    a penguin flying under the water on its flippers after a small fish; and a cormorant swimming down with its webbed feet pushing out behind."""
    f = Figure()
    def water(ox, y, w=88):
        n = round(w / 7.2)
        for i in range(n):
            f.plate(at(ox - w / 2 + w * (i + 0.5) / n, y + 1.6 * math.sin(1.2 * i)), NEAR, RIGHT, (3.0, 15.0, 6.2), "top of the water")
    def fish(x, y, s=1, k=1.0):
        chain(f, ((x - s * 9 * k, y, 0), (x + s * 9 * k, y, 0)), 5.0, 6.4, "small fish", 4.0, step=4.4)
        for v in (-1, 1):
            f.plate(at(x - s * 12 * k, y + 2.6 * v * k), NEAR, W.unit(RIGHT * -s + UP * 0.8 * v), (2.6, 2.4, 6.0 * k), "fish tail")
    # gannet
    ox, oy = -55.0, 60.0
    water(ox, oy - 42)
    beast(f, ox, oy, ((-4, -20), (-8, -6), (-8, 10), (-3, 24), (3, 24), (8, 10), (8, -6), (4, -20)), "falling body", None, 2.0, 3.6, 6.0)
    beast(f, ox, oy, ((-5, -20), (-5, -28), (0, -32), (5, -28), (5, -20)), "head", None, 2.0, 2.8, 3.0)
    chain(f, ((ox, oy - 32, 0), (ox, oy - 43, 0)), 4.0, 1.6, "dagger bill", 3.6, step=4.6)
    for s in (-1, 1):
        chain(f, ((ox + s * 8, oy - 4, 0), (ox + s * 19, oy + 4, 0), (ox + s * 17, oy + 22, 0), (ox + s * 9, oy + 46, 0)), 10.0, 3.0, "wing folded back", 2.8, step=5.2)
        chain(f, ((ox + s * 2, oy + 25, 0), (ox + s * 3.5, oy + 37, 0)), 4.6, 2.0, "tail", 2.4, step=5.0)
        for k in (0, 1):
            f.plate(at(ox + s * (13 + 8 * k), oy - 34 + 5 * k, 3), NEAR, W.unit(UP + RIGHT * s * (0.5 + 0.4 * k)), (2.2, 2.2, 7.0), "splash")
    # pelican
    ox, oy = 55.0, 60.0
    water(ox, oy - 42)
    q = math.radians(-34)
    c, s0 = math.cos(q), math.sin(q)
    T = lambda pts: [(x * c - y * s0, x * s0 + y * c) for x, y in pts]
    dx, dy = -10, 12
    beast(f, ox + dx, oy + dy, T(((-24, -4), (-22, 6), (-8, 11), (10, 10), (18, 4), (16, -6), (0, -11), (-14, -9))), "heavy body", None, 2.0, 3.8, 6.0)
    N = T(((16, 3), (25, 8), (30, 5)))
    chain(f, [(ox + dx + x, oy + dy + y, 0) for x, y in N[:2]], 8.0, 7.0, "neck", 6.0, step=4.8)
    hx, hy = N[2]
    beast(f, ox + dx + hx, oy + dy + hy, ((-8, 0), (-5, 7), (3, 7), (8, 1), (5, -6), (-4, -7)), "head", (0.0, 1.0), 2.4, 2.4, 1.0)
    B1 = T(((38, 5), (50, 2), (64, -2)))
    B2 = T(((35, -5), (42, -13), (52, -13), (62, -5)))
    chain(f, [(ox + dx + x, oy + dy + y, 0) for x, y in B1], 5.4, 3.0, "long bill", 5.0, step=5.0)
    chain(f, [(ox + dx + x, oy + dy + y, 0) for x, y in B2], 4.4, 3.0, "pouch", 6.0, step=4.6)
    for W0, z in ((((4, 9), (4, 24), (-10, 36), (-30, 44)), 4), (((10, 8), (16, 24), (8, 40), (-8, 52)), -5)):
        P = T(W0)
        chain(f, [(ox + dx + x, oy + dy + y, z) for x, y in P], 13.0, 4.0, "wing thrown back", 2.8, step=5.4)
    P = T(((-23, 1), (-34, 3)))
    chain(f, [(ox + dx + x, oy + dy + y, 0) for x, y in P], 9.0, 6.0, "short tail", 2.8, step=5.0)
    # penguin
    ox, oy = -55.0, -52.0
    water(ox, oy + 34)
    q = math.radians(-14)
    c1, s1 = math.cos(q), math.sin(q)
    R = lambda pts: [(x * c1 - y * s1, x * s1 + y * c1) for x, y in pts]
    beast(f, ox - 4, oy, R(((-34, 0), (-24, 9), (-4, 12), (14, 9), (22, 4), (22, -4), (12, -9), (-6, -11), (-24, -7))), "body like a torpedo", None, 2.0, 3.8, 7.0)
    beast(f, ox - 4, oy, R(((20, 5), (25, 8), (33, 6), (36, 1), (31, -5), (21, -5))), "head", (29.0, -5.6), 2.0, 2.4, 1.0)
    P = R(((36, 1), (46, -1)))
    chain(f, [(ox - 4 + x, oy + y, 0) for x, y in P], 3.4, 1.6, "bill", 3.0, step=4.6)
    P = R(((8, 6), (0, 18), (-14, 25)))
    chain(f, [(ox - 4 + x, oy + y, -4) for x, y in P], 9.0, 4.6, "flipper", 2.8, step=5.0)
    P = R(((8, -6), (-2, -22), (-16, -31)))
    chain(f, [(ox - 4 + x, oy + y, 5) for x, y in P], 9.0, 4.6, "flipper", 2.8, step=5.0)
    for v in (-1, 1):
        P = R(((-33, v * 1), (-44, v * 6)))
        chain(f, [(ox - 4 + x, oy + y, 2 * v) for x, y in P], 5.0, 4.0, "foot for a rudder", 2.6, step=4.8)
    fish(ox + 49, oy - 27, 1, 1.0)
    # cormorant
    ox, oy = 55.0, -52.0
    water(ox, oy + 34)
    q = math.radians(-24)
    c2, s2 = math.cos(q), math.sin(q)
    D = lambda pts: [(x * c2 - y * s2, x * s2 + y * c2) for x, y in pts]
    ux, uy = -6, -2
    beast(f, ox + ux, oy + uy, D(((-26, 0), (-18, 9), (0, 11), (13, 5), (13, -5), (0, -11), (-18, -8))), "slim body", None, 2.0, 3.6, 6.0)
    P = D(((12, 0), (23, 4), (33, 2)))
    chain(f, [(ox + ux + x, oy + uy + y, 0) for x, y in P], 6.4, 5.0, "long neck", 5.6, step=4.6)
    P = D(((34, 2), (41, 1)))
    beast(f, ox + ux + D(((38, 3),))[0][0], oy + uy + D(((38, 3),))[0][1], ((-6, -1), (-4, 5), (3, 5), (6, 0), (3, -5), (-4, -5)), "head", (0.6, 0.6), 2.0, 2.4, 1.0)
    P = D(((42, 1), (54, -1), (56, -4)))
    chain(f, [(ox + ux + x, oy + uy + y, 0) for x, y in P], 2.8, 1.8, "hooked bill", 2.8, step=4.6)
    P = D(((-26, 0), (-42, 2)))
    chain(f, [(ox + ux + x, oy + uy + y, 0) for x, y in P], 5.0, 9.0, "stiff tail", 2.6, step=5.0)
    for v in (-1, 1):
        P = D(((-14, v * 7), (-24, v * 17)))
        chain(f, [(ox + ux + x, oy + uy + y, 3 * v) for x, y in P], 3.4, 3.0, "leg", 3.0, step=4.6)
        for k in (-1, 0, 1):
            x, y = D(((-24, v * 17),))[0]
            a = math.radians(180 - 24 + v * -30 + 26 * k)
            e = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(ox + ux + x, oy + uy + y, 3 * v) + e * 6, NEAR, e, (4.6, 2.0, 9.0), "webbed foot")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeadFirst": (head_first, "Four seabirds going under for fish: a gannet folded like a dart, a pelican, a penguin and a cormorant.", "Nobody tests the water with a toe. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
