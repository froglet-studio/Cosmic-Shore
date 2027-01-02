#!/usr/bin/env python3
"""A seahorse and a squid."""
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


def he_carries_them():
    """How seahorses are born, in three pictures from left to right: a slim father holding on by the tail, the same father with a pouch as round as a ball, and the father bent over as a stream of tiny seahorses shoots out of the pouch."""
    f = Figure()

    def horse(cx, cy, pouch, bow):
        c, s = math.cos(bow), math.sin(bow)

        def q(x, y, z=0.0):                                              # the upper half bends forward from the hip
            if y > -8.0:
                k = min(1.0, (y + 8.0) / 20.0)
                cc, ss = math.cos(bow * k), math.sin(bow * k)
                x, y = x * cc - (y + 8.0) * ss, -8.0 + x * ss + (y + 8.0) * cc
            return cx + x, cy + y, z
        spine = [q(*p)[:2] for p in ((6.0, 49.0), (9.0, 38.0), (6.0, 25.0), (2.0, 12.0), (3.0, 0.0), (7.0, -12.0), (10.0, -23.0))]
        body = outline(spine, (5.0, 6.0, 9.5, 11.0, 9.0 + pouch * 0.55, 6.0 + pouch * 0.35, 3.6), (4.6, 6.0, 7.0, 8.0, 7.0, 5.4, 3.6))
        shape(f, body, 0.0, 0.0, 1.0, "body", 9.0, 4.6, (), 1.0)
        chain(f, (q(10.0, -23.0), q(13.0, -34.0), (cx + 12.0, cy - 46.0, 0.0), (cx + 5.0, cy - 56.0, 0.0), (cx - 6.0, cy - 58.0, 0.0), (cx - 13.0, cy - 51.0, 0.0), (cx - 11.0, cy - 42.0, 0.0), (cx - 3.0, cy - 40.0, 0.0), (cx + 0.5, cy - 46.0, 0.0)), 7.4, 3.2, "tail", 6.0, 5.0)
        if pouch:
            x, y, _ = q(-7.0 - pouch * 0.45, -3.0)
            shell(f, at(x, y), UP, RIGHT, NEAR, pouch * 1.12, pouch, pouch * 0.9, 6, 11, "pouch", thick=3.0)
        x, y, _ = q(1.0, 53.0)                                           # the head, long nose down a little
        orb(f, x, y, 0.0, 8.0, "head", 3.0)
        d = at(-math.cos(0.30 - bow), -math.sin(0.30 - bow) if bow < 0.3 else math.sin(bow - 0.30) * -1.0)
        p = at(x, y) + d * 7.0
        bar(f, p, p + d * 17.0, 5.0, 5.0, "snout", 5.6)
        f.plate(p + d * 18.5, d, UP, (7.0, 3.4, 7.4), "snout")
        for g in (-1.0, 1.0):
            f.plate(at(x - 2.0, y + 2.4, 7.8 * g), NEAR * g, UP, (4.6, 2.6, 4.6), "eye")
        for i in (-1.0, 0.0, 1.0):                                       # its crown
            u = W.unit(at(0.42 * i + 0.25, 1.0))
            bar(f, at(x + 2.0, y) + u * 8.0, at(x + 2.0, y) + u * 16.0, 3.0, 2.6, "crown", 5.0)
        for i in range(5):                                               # the fin on its back
            a = -0.7 + 0.35 * i
            x, y, _ = q(10.0, 7.0 + 3.4 * (i - 2))
            u = W.unit(at(math.cos(a), math.sin(a)))
            f.plate(at(x, y) + u * 7.0, NEAR, u, (3.8, 2.4, 11.0), "fin")

    def child(x, y, a):
        u = W.unit(at(math.cos(a), math.sin(a)))
        e = W.unit(np.cross(u, NEAR))
        o = at(x, y, 14.0 + 2.0 * math.sin(x + 2 * y))
        f.plate(o, NEAR, u, (5.0, 3.0, 6.4), "child")
        f.plate(o + u * 4.4 - e * 2.4, NEAR, W.unit(-e + u * 0.1), (2.4, 2.4, 5.6), "child")
        f.plate(o - u * 4.8, NEAR, W.unit(u + e * 0.3), (2.3, 2.2, 5.0), "child")
        f.plate(o - u * 8.0 - e * 1.8, NEAR, W.unit(e + u * 0.4), (2.0, 2.0, 4.0), "child")
    for cx, pouch, bow in ((-58.0, 0.0, 0.0), (10.0, 17.0, 0.0), (78.0, 13.0, 0.42)):
        cy = -4.0
        horse(cx, cy, pouch, bow)
        for i in range(11):                                              # the stalk it holds
            y = cy - 66.0 + 7.4 * i
            if y > cy - 36.0:                                            # only what its tail is round
                break
            f.plate(at(cx - 4.0 + 1.5 * math.sin(i), y), NEAR, UP, (4.6, 3.4, 7.4), "weed")
    for x, y, a in ((50.0, -10.0, 0.5), (45.0, 8.0, 0.9), (40.0, -22.0, 0.2), (44.0, -40.0, 1.2), (52.0, -56.0, 0.7), (34.0, -58.0, 1.4), (30.0, -40.0, 0.6), (36.0, -76.0, 1.0)):
        child(x, y, a + 0.5)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def backwards_very_fast():
    """How a squid swims, in two pictures, one over the other: above, it fills itself with water, fat as a barrel, its arms spread, arrows going in at the collar; below, it squeezes thin and shoots off backwards, arms trailing together, with a jet of water behind."""
    f = Figure()

    def squid(cx, cy, L, r, spread):
        """The mantle is a torpedo with its point to the left, two fins like an arrow head on it."""
        top = [(-L * 1.10, 1.0), (-L * 0.80, r * 0.42), (-L * 0.45, r * 0.76), (0.0, r), (L * 0.45, r * 0.98), (L * 0.92, r * 0.66)]
        shape(f, tuple(top + [(x, -y) for x, y in top[::-1]]), cx, cy, 1.0, "mantle", max(9.0, r * 0.8), 5.0, (), 1.0)
        for s in (-1.0, 1.0):
            fin = ((-L * 1.02, 5.0), (-L * 0.84, 24.0), (-L * 0.66, 31.0), (-L * 0.34, r * 0.80 + 5.0), (-L * 0.62, r * 0.62 + 4.6))
            shape(f, tuple((x, y * s) for x, y in fin), cx, cy, 1.0, "fin", 4.0, 5.0, (), 1.0)
        x = cx + L * 0.96
        shell(f, at(x + 5.0, cy), RIGHT, UP, NEAR, 12.0, 9.0, 10.0, 4, 10, "head", thick=3.0)
        for g in (-1.0, 1.0):
            f.plate(at(x + 7.0, cy + 1.0, 11.5 * g), NEAR * g, UP, (11.0, 3.2, 11.0), "eye")
            f.plate(at(x + 7.0, cy + 1.0, 13.6 * g), NEAR * g, UP, (4.6, 3.0, 4.6), "eye")
        for i in range(8):
            a = TAU * (i + 0.5) / 8
            u, v = math.cos(a), math.sin(a)
            chain(f, tuple((x + 14.0 + 38.0 * t, cy + v * (5.0 + spread * t ** 1.3) + (1 - spread / 26.0) * 1.5 * math.sin(6 * t + i), u * (5.0 + spread * 0.8 * t ** 1.3)) for t in (0.0, 0.25, 0.5, 0.75, 1.0)), 4.6, 2.0, "arm", 3.8, 5.0)
        for s in (-1.0, 1.0):                                            # and the two long ones
            chain(f, tuple((x + 14.0 + 56.0 * t, cy + s * (2.0 + spread * 0.35 * t), 3.0) for t in (0.0, 0.33, 0.66, 1.0)), 2.8, 2.6, "arm", 2.8, 6.0)
            f.plate(at(x + 73.0, cy + s * (2.0 + spread * 0.36), 3.0), NEAR, RIGHT, (6.6, 3.0, 9.0), "arm")
    squid(-34.0, 46.0, 50.0, 26.0, 26.0)
    for s in (-1.0, 1.0):                                                # water going in at the collar
        arrow(f, (56.0, 46.0 + s * 57.0), (24.0, 46.0 + s * 34.0))
    squid(-34.0, -46.0, 52.0, 12.5, 5.0)
    for dy, x in ((-6.0, 74.0), (-14.0, 92.0), (-22.0, 74.0)):            # the jet out of the funnel under its chin
        arrow(f, (32.0, -64.0 + dy * 0.6), (x, -68.0 + dy * 1.5), 5.4, "jet")
    arrow(f, (-28.0, -84.0), (-84.0, -84.0), 6.4, "way")                  # and the way it goes
    chain(f, ((16.0, -56.0, 0.0), (28.0, -62.0, 0.0)), 8.0, 7.0, "funnel", 7.0, 5.4)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "HeCarriesThem": (he_carries_them, "Seahorses being born in three pictures: a slim father, the father with a pouch as round as a ball, and the young shooting out of it.", "Ask him how his day was. Each element is its own plant."),
    "BackwardsVeryFast": (backwards_very_fast, "A squid swimming in two pictures: fat with water and its arms spread, then squeezed thin and shooting backwards with a jet behind.", "It never sees where it is going, and it is always leaving. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
