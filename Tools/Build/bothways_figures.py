#!/usr/bin/env python3
"""An arm and a mosquito."""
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


def ground(f, x0, x1, y, part="ground", rows=4, deep=22.0, wave=0.8):
    n = round((x1 - x0) / 7.2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        for g in range(rows):
            f.plate(at(x, y + wave * math.sin(1.3 * i + 0.8 * g), deep * (0.5 - (g + 0.5) / rows) * 2 / 2 * 1.4), UP, RIGHT, (deep * 1.4 / rows * 0.92, 4.0, (x1 - x0) / n * 0.93), part)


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


def outline(spine, left, right):
    """A closed outline round a spine drawn from the top down, so far out to its left and so far to its right."""
    P = np.array(spine, float)
    a, b = [], []
    for i in range(len(P)):
        d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
        d = d / np.linalg.norm(d)
        n = np.array([d[1], -d[0]])                                      # left of the way down
        a.append(tuple(P[i] + n * left[i]))
        b.append(tuple(P[i] - n * right[i]))
    return tuple(a + b[::-1])


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def pull_and_let_go():
    """How an arm bends, in two pictures side by side, bones and the two muscles that move them: bent, with the front muscle short and fat and the back one long and thin; and straight, with the front one long and thin and the back one bunched up."""
    f = Figure()

    def bone(a, b, w):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        chain(f, (tuple(a), tuple(b)), w, w, "bone", w * 0.8, 6.0)
        for p in (a, b):
            orb(f, p[0], p[1], p[2], w * 0.92, "bone", 2.8)

    def muscle(a, b, fat, part):
        """A spindle from a to b with a thin cord at each end."""
        a, b = np.array(a, float), np.array(b, float)
        d = b - a
        L = float(np.linalg.norm(d))
        d = d / L
        c = (a + b) / 2
        e = np.array([d[1], -d[0], 0.0])
        shell(f, at(*c), W.unit(at(*d)), W.unit(at(*e)), NEAR, L * (0.27 if fat > 9.0 else 0.38), fat, fat * 0.95, max(6, round(L * 0.72 / 6.0)), 12, part, thick=3.0)
        chain(f, (tuple(a), tuple(a + d * L * (0.24 if fat > 9.0 else 0.14))), 3.0, 3.0, "cord", 3.0, 5.0)
        chain(f, (tuple(b - d * L * (0.24 if fat > 9.0 else 0.14)), tuple(b)), 3.0, 3.0, "cord", 3.0, 5.0)

    def arm(cx, ang, front, back):
        S, E = (cx, 66.0, 0.0), (cx, -18.0, 0.0)                         # shoulder and elbow
        bone(S, E, 8.0)
        u = np.array([math.cos(ang), math.sin(ang), 0.0])
        n = np.array([-u[1], u[0], 0.0])
        e = np.array(E)
        w = e + u * 62.0
        bone(tuple(e + u * 9.0 + n * 3.6), tuple(w + n * 2.6), 5.0)      # two bones in the lower arm
        bone(tuple(e + u * 5.0 - n * 4.6), tuple(w - n * 3.6), 5.0)
        for i in range(4):                                               # and a hand
            k = (i - 1.5) * 0.17
            v = u * math.cos(k) + n * math.sin(k)
            chain(f, (tuple(w + u * 7.0 + n * 2.6 * (i - 1.5)), tuple(w + u * 13.0 + v * 6.0 + n * 2.4 * (i - 1.5)), tuple(w + v * 27.0)), 3.4, 2.8, "hand", 3.0, 5.0)
        chain(f, (tuple(w + u * 4.0 + n * 4.0), tuple(w + u * 11.0 + n * 11.0), tuple(w + u * 17.0 + n * 13.0)), 3.4, 2.8, "hand", 3.0, 5.0)
        muscle((cx + 9.0, 70.0, 0.0), tuple(e + u * 17.0 + n * 7.0), front, "front")
        muscle((cx - 9.0, 66.0, 0.0), tuple(e - u * 9.0 + np.array([-5.0, 0.0, 0.0])), back, "back")
    arm(-66.0, 0.62, 13.0, 5.4)
    arm(38.0, -1.05, 5.4, 11.5)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def only_she_bites():
    """How a mosquito feeds, in two pictures, one over the other, each on a strip of skin: come to land, thin as a thread, its needle just touching; and the same one with the needle sunk in and its belly blown up like a berry."""
    f = Figure()

    def gnat(cx, B, full):
        T = (cx, B + (38.0 if full else 50.0), 0.0)
        shell(f, at(T[0], T[1]), RIGHT, UP, NEAR, 13.0, 11.0, 9.5, 6, 11, "chest", thick=3.0)
        h = (cx - 19.0, T[1] - 7.0)
        orb(f, h[0], h[1], 0.0, 6.4, "head", 2.8)
        for g in (-1.0, 1.0):
            f.plate(at(h[0] - 1.0, h[1] + 1.0, 6.6 * g), NEAR * g, UP, (6.0, 3.0, 6.0), "eye")
        tip = (h[0] - 13.0, B + (-15.0 if full else 1.5))
        chain(f, ((h[0] - 4.0, h[1] - 5.0, 0.0), (tip[0], tip[1], 0.0)), 3.6, 2.2, "needle", 3.4, 5.4)
        for g in (-1.0, 1.0):                                            # feathered feelers
            chain(f, ((h[0] - 5.0, h[1] + 4.0, 3.0 * g), (h[0] - 16.0, h[1] + 9.0, 6.0 * g), (h[0] - 27.0, h[1] + 7.0, 8.0 * g)), 2.0, 1.8, "feeler", 2.0, 5.0)
            y0 = T[1] - 8.0
            chain(f, ((cx - 6.0, y0, 6.0 * g), (cx - 12.0, T[1] + 8.0, 22.0 * g), (cx - 18.0, B + 2.5, 26.0 * g), (cx - 26.0, B + 2.5, 26.0 * g)), 2.8, 2.0, "leg", 2.6, 6.0)
            chain(f, ((cx + 2.0, y0, 6.0 * g), (cx + 14.0, T[1] + 10.0, 20.0 * g), (cx + 22.0, B + 2.5, 24.0 * g), (cx + 30.0, B + 2.5, 24.0 * g)), 2.8, 2.0, "leg", 2.6, 6.0)
            chain(f, ((cx + 8.0, y0, 5.0 * g), (cx + 30.0, T[1] + 14.0, 14.0 * g), (cx + 52.0, T[1] + 8.0, 16.0 * g), (cx + 70.0, T[1] + 26.0, 17.0 * g)), 2.8, 2.0, "leg", 2.6, 6.0)   # the last pair is held up behind
            r = W.unit(at(1.0, 0.16, 0.20 * g))                          # two narrow wings laid back
            for i in range(6):
                f.plate(at(cx + 8.0, T[1] + 12.0, 3.0 * g) + r * (4.0 + 7.4 * i), W.unit(UP + NEAR * 0.6 * g), r, ((5.0, 7.4, 8.8, 9.0, 7.6, 4.6)[i], 2.2, 7.0), "wing")
        a0 = at(cx + 12.0, T[1] - 4.0)
        d = W.unit(at(1.0, -0.20))
        if full:
            shell(f, a0 + d * 25.0, d, W.unit(np.cross(d, NEAR)), NEAR, 26.0, 14.0, 14.0, 9, 13, "belly", thick=3.0)
        else:
            for i in range(8):
                f.plate(a0 + d * (2.0 + 6.2 * i), W.unit(np.cross(d, NEAR)), d, (6.6 - 0.4 * i, 6.4 - 0.4 * i, 5.8), "belly")
        for i in range(24):                                              # the skin it stands on
            x = -80.0 + 160.0 * (i + 0.5) / 24
            for g in range(4):
                z = 24.0 - 16.0 * g
                if full and abs(z) < 9.0 and abs(x - tip[0]) < 3.4:
                    continue
                f.plate(at(x, B + 1.2 * math.sin(0.33 * i), z), UP, RIGHT, (14.0, 3.6, 6.4), "skin")
    gnat(-10.0, 22.0, False)
    gnat(-10.0, -86.0, True)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PullAndLetGo": (pull_and_let_go, "How an arm bends, in two pictures: bent, with the front muscle short and fat, and straight, with the back one bunched and the front one thin.", "Neither of them can push, so there have to be two. Each element is its own plant."),
    "OnlySheBites": (only_she_bites, "A mosquito feeding in two pictures: landed and thin as a thread, then with its needle sunk in and its belly like a berry.", "He drinks nectar. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
