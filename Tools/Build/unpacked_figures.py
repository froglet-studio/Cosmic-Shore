#!/usr/bin/env python3
"""A young dragonfly's jaw, and the bones in a whale."""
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


def folded_under_its_chin():
    """How a dragonfly's young one catches its supper, in two pictures, one over the other, both side on along a water weed: above, waiting, its jaw folded flat under its head and a tadpole swimming up; below, the jaw shot out on a long hinged arm with two hooks at its end shut on the tadpole."""
    f = Figure()
    def nymph(X, Y, out):
        for u, w in ((-52.0, 5.0), (-46.0, 9.0), (-40.0, 13.0), (-34.0, 16.0), (-28.0, 18.0), (-22.0, 19.0), (-16.0, 18.0), (-10.0, 16.0)):
            f.plate(at(X + u, Y), NEAR, UP, (5.4, 0.8 * w, w), "belly")
        for a in (-0.4, 0.0, 0.4):                                       # the spikes at its tail
            f.plate(at(X - 59.0, Y + 6.0 * a), NEAR, W.unit(at(-1.0, a)), (2.6, 3.0, 10.0), "belly")
        for u, w in ((-4.0, 17.0), (2.0, 18.0), (8.0, 15.0)):
            f.plate(at(X + u, Y + 1.0), NEAR, UP, (5.4, 14.0, w), "chest")
        for k in range(3):                                               # wing cases, laid back
            f.plate(at(X - 4.0 - 7.4 * k, Y + 11.6 - 0.6 * k, 5.0), NEAR, W.unit(at(-1.0, -0.06)), (7.0 - 1.4 * k, 3.4, 7.0), "case")
        for u, w in ((14.4, 14.0), (19.8, 16.0), (25.0, 11.0)):
            f.plate(at(X + u, Y + 2.0), NEAR, UP, (4.8, 15.0, w), "head")
        f.plate(at(X + 21.0, Y + 7.0, 8.4), NEAR, RIGHT, (6.4, 4.0, 7.4), "eye")
        for g in (-1.0, 1.0):
            f.plate(at(X + 31.0, Y + 8.0, 3.0 * g), NEAR, W.unit(at(1.0, 0.5)), (1.8, 2.0, 8.0), "feeler")
            for u, k, e in ((8.0, 18.0, 24.0), (2.0, 3.0, 6.0), (-4.0, -14.0, -20.0)):
                bar(f, at(X + u, Y - 7.0, 5.0 * g), at(X + k, Y - 10.0 + 2.0 * g, 13.0 * g), 3.2, 3.2, "leg", 7.0)
                bar(f, at(X + k, Y - 10.0 + 2.0 * g, 13.0 * g), at(X + e, Y - 25.0, 12.0 * g), 2.8, 2.8, "leg", 7.0)
        if out:                                                          # two long links and the hooks
            bar(f, at(X + 16.0, Y - 8.0), at(X + 38.0, Y - 14.0), 7.4, 9.0, "jaw", 7.4)
            bar(f, at(X + 38.0, Y - 14.0), at(X + 66.0, Y - 5.0), 8.6, 10.0, "jaw", 7.4)
            for g in (-1.0, 1.0):
                chain(f, ((X + 68.0, Y - 4.0 + 4.0 * g, 0.0), (X + 74.0, Y - 3.0 + 13.0 * g, 0.0), (X + 84.0, Y - 1.0 + 10.0 * g, 0.0)), 5.0, 3.0, "hook", 7.0, 6.0)
        else:
            bar(f, at(X + 22.0, Y - 8.4), at(X + 4.0, Y - 12.4), 5.0, 9.0, "jaw", 7.0)
            for g in (-1.0, 1.0):
                f.plate(at(X + 25.6, Y - 3.6, 5.0 * g), NEAR, UP, (4.0, 4.0, 9.0), "hook")
    def tad(X, Y, k, bend):                                              # head to the left, tail to the right
        for u, w in ((-9.6, 7.0), (-5.6, 13.0), (-1.2, 15.0), (3.2, 13.0), (7.4, 8.0)):
            f.plate(at(X + u * k, Y), NEAR, UP, (4.1 * k, 11.0 * k, w * k), "tadpole")
        f.plate(at(X - 5.0 * k, Y + 2.6 * k, 6.6 * k), NEAR, W.unit(at(1.0, 1.0)), (3.4 * k, 3.0, 3.4 * k), "eye")
        for i in range(6):
            f.plate(at(X + (12.0 + 5.0 * i) * k, Y + bend * 4.0 * k * math.sin(0.9 * i)), NEAR, W.unit(at(1.0, bend * 0.7 * math.cos(0.9 * i))), ((5.0, 10.0, 12.0, 10.0, 7.0, 3.4)[i] * k, 3.0, 5.2 * k), "tail")
    for Y in (18.0, -64.0):                                              # the weed each one stands on
        chain(f, ((-92.0, Y - 3.0, 0.0), (-50.0, Y + 1.0, 0.0), (0.0, Y - 1.0, 0.0), (28.0, Y + 1.0, 0.0), (62.0, Y - 4.0, 0.0)), 6.0, 5.0, "weed", 12.0, 8.0)
        for x, a in ((-80.0, -0.9), (-62.0, -2.0), (-34.0, -1.1), (22.0, -0.7)):
            for m in range(3):
                f.plate(at(x, Y - 3.0) + at(math.cos(a), math.sin(a)) * (5.0 + 6.0 * m), NEAR, at(math.cos(a), math.sin(a)), (5.0 - m, 3.0, 5.6), "weed")
    nymph(-28.0, 46.0, False); tad(56.0, 52.0, 1.1, 1.0)
    nymph(-28.0, -36.0, True); tad(60.0, -37.0, 1.1, -1.0)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def left_over_from_walking():
    """What is inside a whale: a great whale side on in outline, and in the outline its bones only: a long low jaw and arched skull, a backbone right to the flukes, ribs, a paddle with the bones of an arm and four fingers in it, and far back, joined to nothing, two small bones that were its hips."""
    f = Figure()
    skin = ((-94, 2), (-90, 18), (-70, 30), (-44, 35), (-14, 36), (14, 33), (26, 40), (30, 30), (50, 20), (68, 10), (76, 14), (94, 34), (92, 14), (84, 4), (94, -14), (74, 0), (54, 4), (30, -4), (4, -18), (-24, -30), (-54, -32), (-80, -22), (-94, 2))
    p = [at(0.84 * x, y) for x, y in skin]
    for a, b in zip(p, p[1:]):
        bar(f, a, b, 4.6, 9.0, "skin", 8.0)
    def spine(u):
        return -36.0 + 101.0 * u, 20.0 + 6.0 * math.sin(math.pi * u * 0.8) - 18.0 * u * u
    n = 17
    for i in range(n):                                                   # the backbone, each with its spur
        u = (i + 0.5) / n; x, y = spine(u); x1, y1 = spine(u + 0.02); d = W.unit(at(x1 - x, y1 - y)); s = np.cross(d, NEAR)
        w = 9.0 - 5.0 * u
        f.plate(at(x, y), NEAR, d, (w, 8.0 - 4.0 * u, 4.6), "spine")
        if i < 13:
            f.plate(at(x, y) + s * (0.5 * w + 2.8 - 1.4 * u), NEAR, s, (2.4, 3.0, 5.4 - 3.0 * u), "spine")
    chain(f, ((-40.0, 22.0, 0.0), (-54.6, 21.0, 0.0), (-67.3, 14.0, 0.0), (-72.8, 4.0, 0.0)), 8.0, 3.4, "skull", 7.0, 6.0)
    chain(f, ((-40.0, 14.0, 0.0), (-47.3, -8.0, 0.0), (-56.4, -20.0, 0.0), (-68.2, -11.0, 0.0), (-72.8, 0.0, 0.0)), 5.0, 3.4, "jaw", 7.0, 6.0)
    for i in range(7):                                                   # ribs
        x = -33.0 + 6.4 * i; q = (24.0, 30.0, 33.0, 33.0, 30.0, 24.0, 17.0)[i]
        chain(f, ((x, 18.0, 4.0), (x + 4.0, 18.0 - 0.5 * q, 7.0), (x + 1.0, 18.0 - q, 4.0)), 2.8, 2.2, "rib", 3.0, 6.0)
    S = at(-42.0, -14.0, 8.0)                                            # the arm: one bone, two, then fingers
    d = W.unit(at(0.42, -1.0)); s = np.cross(d, NEAR)
    f.plate(S + d * 1.0, NEAR, d, (7.0, 6.0, 12.0), "arm")
    for g in (-1.0, 1.0):
        f.plate(S + d * 15.0 + s * (3.4 * g), NEAR, d, (4.4, 5.0, 13.0), "arm")
    for g in (-1.5, -0.5, 0.5, 1.5):
        for m in range(4):
            if abs(g) > 1.0 and m == 3:
                continue
            v = W.unit(d + s * (0.13 * g))
            f.plate(S + d * 25.0 + s * (3.6 * g) + v * (7.4 * m), NEAR, v, (2.8, 3.6, 6.2), "finger")
    pad = [S + d * a + s * b for a, b in ((-2.0, 9.0), (18.0, 12.0), (40.0, 11.0), (57.0, 2.0), (44.0, -11.0), (20.0, -12.0), (-2.0, -9.0))]
    for a, b in zip(pad, pad[1:]):
        bar(f, a, b, 3.6, 6.0, "skin", 8.0)
    for x, y, a in ((25.0, 6.0, -0.35), (35.0, 6.6, 0.25)):              # and the hips
        f.plate(at(x, y, 4.0), NEAR, at(math.cos(a), math.sin(a)), (4.0, 5.0, 9.0), "hip")
    f.plate(at(-58.0, 6.0, 5.0), NEAR, W.unit(at(1.0, 1.0)), (4.4, 4.0, 4.4), "eye")
    lit(f, clear=10.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FoldedUnderItsChin": (folded_under_its_chin, "A young dragonfly waiting for a tadpole, and the same one with its jaw shot out and shut on it.", "It keeps its manners folded under its chin. Each element is its own plant."),
    "LeftOverFromWalking": (left_over_from_walking, "A whale in outline with its bones drawn in: fingers in the flipper and two small bones where its legs were.", "It never quite unpacked. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
