#!/usr/bin/env python3
"""An owl on spread wings, and one of its long feathers very large: a comb along the front edge and a soft fringe behind."""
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



def nobody_heard_it():
    """Why an owl flies without a sound, in two parts: above, the owl from in front with its broad wings spread and its long feathers fanned, round face, two great eyes and hooked beak; below, one long feather from its wing very large, lying level with its quill at the right: a bent shaft, slanting barbs on either side, a stiff comb of separate teeth standing along its front edge, and the back edge frayed into a soft loose fringe."""
    f = Figure()
    X, Y = 0, 66
    rim(f, [(X + 17 * math.cos(TAU * q / 14), Y + 12 + 16 * math.sin(TAU * q / 14)) for q in range(14)], "round face", 4.2, 8.0, step=4.8)
    for s in (-1, 1):
        for i in range(8):
            a = TAU * i / 8
            d = RIGHT * math.cos(a) + UP * math.sin(a)
            f.plate(at(X + 7 * s, Y + 14, 4) + d * 4.6, NEAR, np.cross(d, NEAR), (2.8, 4.0, 3.4), "great eye")
        T = [(X + 14 * s, Y + 6), (X + 34 * s, Y + 22), (X + 60 * s, Y + 28), (X + 84 * s, Y + 20)]
        chain(f, [(a, b, 0) for a, b in T], 6.0, 5.0, "arm of the wing", 6.0, step=5.2)
        for i in range(9):
            u = (i + 0.5) / 9
            x0 = X + (20 + 64 * u) * s
            y0 = Y + 8 + 34 * math.sin(math.pi * (0.16 + 0.60 * u)) - 14
            g = -1.5 + 0.95 * u
            L = 24 + 8 * u
            chain(f, ((x0, y0, 1), (x0 + s * L * math.cos(g), y0 + L * math.sin(g), 1)), 5.0, 3.4, "long feather", 3.0, step=5.2)
    f.plate(at(X, Y + 7, 5), NEAR, UP, (4.0, 5.0, 7.0), "hooked beak")
    rim(f, [(X - 13, Y - 3), (X - 12, Y - 22), (X, Y - 32), (X + 12, Y - 22), (X + 13, Y - 3)], "body", 4.0, 8.0, step=4.8, closed=False)
    for x in (-7, 0, 7):
        chain(f, ((X + 0.5 * x, Y - 34, 0), (X + 1.4 * x, Y - 45, 0)), 4.4, 3.8, "tail", 3.0, step=4.6)
    # the feather, tip at the left
    def sh(u):
        return (92 - 184 * u, -58 - 14 * math.sin(math.pi * u) + 8 * u)
    chain(f, [(*sh(q / 16), 2) for q in range(17)], 5.0, 2.2, "shaft", 6.0, step=5.6)
    for i in range(29):
        u = 0.16 + 0.80 * i / 28
        x, y = sh(u)
        up = 15 * min(1.0, 3.6 * (1.0 - u) + 0.25)
        dn = 29 * min(1.0, 2.6 * (1.0 - u) + 0.2) * min(1.0, 4.0 * (u - 0.05))
        chain(f, ((x, y + 2, 0), (x - 0.7 * up, y + up, 0)), 2.8, 2.6, "barb", 3.0, step=5.0)
        chain(f, ((x, y - 2, 0), (x - 0.62 * dn, y - dn, 0)), 2.8, 2.6, "barb", 3.0, step=5.0)
        if 1 <= i <= 27:
            e = (x - 0.7 * up - 2, y + up + 3)
            chain(f, ((e[0], e[1], 1), (e[0] - 1, e[1] + 7, 2), (e[0] - 5, e[1] + 12, 3)), 2.0, 1.2, "tooth of the comb", 2.4, step=4.0)
        g = (x - 0.62 * dn - 1, y - dn - 3)
        chain(f, ((g[0], g[1], 0), (g[0] - 5 + 3 * math.sin(2.4 * i), g[1] - 8 - 3 * math.sin(1.7 * i), 1)), 1.3, 1.0, "loose fringe", 1.8, step=4.4)
    for a, b in (((54, Y - 14), (94, -36)), ((30, Y - 20), (-82, -28))):
        chain(f, ((a[0], a[1], 5), (b[0], b[1], 5)), 1.6, 1.6, "line of the closer look", 2.0, step=6.4)
    lit(f, clear=9.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "NobodyHeardIt": (nobody_heard_it, "An owl on spread wings, and one of its long feathers very large: a comb along the front edge and a soft fringe behind.", "The mouse was listening too. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
