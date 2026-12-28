#!/usr/bin/env python3
"""Four things in the night sky: a comet with two tails, a planet with rings, a crescent moon and three shooting stars."""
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



def nobody_sweeping(seed=0):
    """Four things to see in the night sky, two over two: a comet with a round head and two tails; a planet with a wide
    ring; a crescent moon with craters; and three shooting stars falling side by side."""
    f = Figure()
    # comet, head down to the right
    ox, oy = -30.0, 38.0
    orb(f, ox, oy, 0, 11.0, "head of the comet", 5.0)
    for i in range(9):
        a = math.radians(104 + 5.0 * i)
        L = 62 - 3.0 * abs(i - 4)
        chain(f, ((ox + 14 * math.cos(a), oy + 14 * math.sin(a), 0), (ox + (14 + 0.6 * L) * math.cos(a + 0.02 * (i - 4)), oy + (14 + 0.6 * L) * math.sin(a + 0.02 * (i - 4)), 0), (ox + (14 + L) * math.cos(a + 0.035 * (i - 4)), oy + (14 + L) * math.sin(a + 0.035 * (i - 4)), 0)), 3.4, 1.8, "dust tail", 2.8, step=5.6)
    a = math.radians(190)
    chain(f, ((ox + 14 * math.cos(a), oy + 14 * math.sin(a), 0), (ox + 66 * math.cos(a), oy + 66 * math.sin(a), 0)), 4.0, 2.0, "straight tail of gas", 3.0, step=5.4)
    # ringed planet
    ox, oy = 58.0, 52.0
    orb(f, ox, oy, 0, 22.0, "ball of the planet", 5.0)
    t0 = math.radians(20)
    for r, w in ((33, 5.0), (42, 5.6)):
        n = round(TAU * r / 6.6)
        for i in range(n):
            q = TAU * i / n
            x, y, z = r * math.cos(q), 0.30 * r * math.sin(q), -0.95 * r * math.sin(q)
            dx, dy, dz = -math.sin(q), 0.30 * math.cos(q), -0.95 * math.cos(q)
            X, Y = x * math.cos(t0) - y * math.sin(t0), x * math.sin(t0) + y * math.cos(t0)
            DX, DY = dx * math.cos(t0) - dy * math.sin(t0), dx * math.sin(t0) + dy * math.cos(t0)
            f.plate(at(ox + X, oy + Y, z), 0.35 * NEAR + UP, at(DX, DY, dz), (w, 2.4, 6.2), "ring of the planet")
    # crescent moon
    ox, oy = -46.0, -45.0
    P = [(42 * math.cos(q), 42 * math.sin(q)) for q in [math.radians(62 + 236 * i / 22) for i in range(23)]]
    P += [(17 + 37 * math.cos(q), 37 * math.sin(q)) for q in [math.radians(272 - 184 * i / 16) for i in range(17)]]
    shape(f, P, ox + 4, oy, 1.0, "crescent", 1.0, 3.7, holes=((-28, 12, 5.4), (-27, -14, 4.6), (-8, 32, 3.8), (-12, -31, 3.8)))
    # shooting stars
    for x, y, L in ((26, -26, 40), (52, -46, 56), (20, -66, 44)):
        a = math.radians(38)
        for i in range(8):
            b = TAU * i / 8
            f.plate(at(x + 4.4 * math.cos(b), y + 4.4 * math.sin(b)), NEAR, at(math.cos(b), math.sin(b)), (3.0, 4.0, 5.6 if i % 2 == 0 else 3.6), "spark at the front")
        for k in (-1, 0, 1):
            l = L * (1.0, 0.72, 0.5)[abs(k) + (1 if k > 0 else 0)]
            u = (-math.sin(a) * 3.6 * k, math.cos(a) * 3.6 * k)
            chain(f, ((x + 8 * math.cos(a) + u[0], y + 8 * math.sin(a) + u[1], 0), (x + l * math.cos(a) + u[0], y + l * math.sin(a) + u[1], 0)), 3.4, 1.2, "streak behind", 2.6, step=5.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodySweeping": (nobody_sweeping, "Four things in the night sky: a comet with two tails, a planet with rings, a crescent moon and three shooting stars.", "Some of it is dust, and all of it is late. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
