#!/usr/bin/env python3
"""Four grains of pollen under a microscope: a sunflower's in spikes, a pine's with two air bags, a lily's with a furrow and an evening primrose's with three pores."""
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



def something_to_sneeze_at(seed=0):
    """Four grains of pollen under the microscope, two over two: a sunflower's, a ball covered in spikes; a pine's, a body
    between two round bags of air; a lily's, a long grain with one deep furrow and a net over it; and an evening
    primrose's, a rounded triangle with a pore in each corner."""
    f = Figure()
    # spikes
    ox, oy = -56.0, 54.0
    orb(f, ox, oy, 0, 27.0, "round grain", 5.0)
    for i in range(15):
        a = TAU * i / 15
        chain(f, ((ox + 28 * math.cos(a), oy + 28 * math.sin(a), 0), (ox + 42 * math.cos(a), oy + 42 * math.sin(a), 0)), 6.6, 1.8, "spike", 5.0, step=4.6)
    for r, n in ((10, 5), (19, 9)):
        for i in range(n):
            a = TAU * (i + 0.5) / n
            z = math.sqrt(27.0 ** 2 - r * r)
            chain(f, ((ox + r * math.cos(a), oy + r * math.sin(a), z), (ox + 1.4 * r * math.cos(a), oy + 1.4 * r * math.sin(a), 1.4 * z)), 5.4, 1.8, "spike toward you", 4.6, step=4.6)
    # pine
    ox, oy = 56.0, 50.0
    shape(f, ((-22, 2), (-16, -12), (0, -18), (16, -12), (22, 2), (14, 10), (0, 12), (-14, 10)), ox, oy, 1.0, "body of the grain", 3.0, 3.6)
    for s in (-1.0, 1.0):
        x0, y0 = ox + s * 25, oy + 14
        rim(f, [(x0 + 19 * math.cos(q), y0 + 17 * math.sin(q)) for q in [TAU * i / 20 for i in range(20)]], "bag of air", 4.4, 7.0, z=2.0, step=5.4)
        for u in (-9, 0, 9):
            h = 17 * math.sqrt(1 - (u / 19) ** 2) - 3
            chain(f, ((x0 + u, y0 - h, 5), (x0 + u, y0 + h, 5)), 1.6, 1.6, "net of the bag", 2.0, step=5.2)
        for v in (-7, 7):
            h = 19 * math.sqrt(1 - (v / 17) ** 2) - 3
            chain(f, ((x0 - h, y0 + v, 5), (x0 + h, y0 + v, 5)), 1.6, 1.6, "net of the bag", 2.0, step=5.2)
    # lily
    ox, oy = -56.0, -54.0
    a0 = math.radians(24)
    c, s = math.cos(a0), math.sin(a0)
    T = lambda u, v: (ox + u * c - v * s, oy + u * s + v * c)
    H = lambda u: 25 * math.sqrt(max(0.0, 1 - (u / 47.0) ** 2))
    rim(f, [T(47 * math.cos(q), 25 * math.sin(q)) for q in [TAU * i / 32 for i in range(32)]], "edge of the grain", 4.6, 8.0, step=5.6)
    for d in (-1.0, 1.0):
        chain(f, [T(u, d * 3.6 * (1 - (u / 42.0) ** 2) + d * 0.8) + (4,) for u in range(-40, 41, 8)], 3.0, 3.0, "lip of the furrow", 5.0, step=5.2)
    for d in (-1.0, 1.0):
        for i in range(9):
            u = -36 + 9 * i
            h = H(u)
            if h < 11:
                continue
            chain(f, (T(u, d * 7) + (3,), T(u + 4, d * (h - 3)) + (1,)), 1.8, 1.8, "net over the grain", 2.4, step=5.0)
            if h > 13:
                chain(f, (T(u - 4, d * 14) + (2,), T(u + 6, d * 14) + (2,)), 1.8, 1.8, "net over the grain", 2.4, step=5.0)
    # evening primrose
    ox, oy = 56.0, -56.0
    R = lambda a: 33.0 + 5.0 * math.cos(3 * (a - math.pi / 2))
    for k, w in ((1.0, 5.6), (0.76, 3.0)):
        P = []
        for i in range(42):
            a = TAU * i / 42
            near = min(abs((a - math.pi / 2 - TAU * q / 3 + math.pi) % TAU - math.pi) for q in range(3))
            if k == 1.0 and near < 0.10:
                continue
            P.append((ox + k * R(a) * math.cos(a), oy + k * R(a) * math.sin(a)))
            f.plate(at(P[-1][0], P[-1][1]), NEAR, at(-math.sin(a), math.cos(a)), (w, 7.0, TAU * k * R(a) / 42 * 0.9), "wall of the grain")
    for q in range(3):
        a = math.pi / 2 + TAU * q / 3
        for i in range(8):
            b = TAU * i / 8
            f.plate(at(ox + 40 * math.cos(a) + 7.4 * math.cos(b), oy + 40 * math.sin(a) + 7.4 * math.sin(b), 3), NEAR, at(-math.sin(b), math.cos(b)), (3.4, 6.0, 5.2), "ring round a pore")
    for i in range(12):
        a = 2.4 * i
        r = 5.4 * math.sqrt(i + 0.3)
        f.plate(at(ox + r * math.cos(a), oy + r * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (3.4, 3.4, 3.4), "grain inside")
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "SomethingToSneezeAt": (something_to_sneeze_at, "Four grains of pollen under a microscope: a sunflower's in spikes, a pine's with two air bags, a lily's with a furrow and an evening primrose's with three pores.", "Each is addressed to one flower. Your nose opened it by mistake. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
