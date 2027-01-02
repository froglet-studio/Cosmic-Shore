#!/usr/bin/env python3
"""A kingfisher's nest and a fallen tree that raises others."""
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


def at_the_end_of_the_tunnel():
    """A kingfisher's nest, a river bank cut open: a steep bank with grass on top, water at its foot; from a round hole in its face a sloping tunnel runs in to a round chamber where four chicks stand in a row, bills up; and the parent, big headed and dagger billed, arriving at the hole with a fish across its bill."""
    f = Figure()
    # the bank: courses of earth with the tunnel and the chamber left out
    def open_(x, y):
        if (x + 50.0) ** 2 / 38.0 ** 2 + (y + 1.0) ** 2 / 25.0 ** 2 < 1.0:
            return True
        return x > -22.0 and abs(y - (-8.0 - 0.10 * x)) < 12.5
    def bed(x, r):                                                       # the beds dip and swell
        return 2.6 * math.sin(0.045 * x + 0.9 * r) + 0.06 * x
    y, r = 80.0, 0
    while y > -96.0:
        h = (13.0, 6.0, 9.0, 4.6, 15.0, 5.6)[r % 6]
        edge = 24.0 + (5.0 if h > 8.0 else -3.0) - (5.0 if r < 2 else 0.0) + 0.22 * max(0.0, -30.0 - y)
        if abs(y - 0.5 * h + 8.0) < 26.0:
            edge -= 9.0                                                  # worn back about the hole
        x, k = -96.0, r
        while x < edge - 4.0:
            q = (31.0, 17.0, 24.0, 38.0, 13.0)[(k * 3 + r) % 5]; q = min(q, edge - x)
            a, b = x, x + q                                              # shorten or drop it where the hollow is
            while a < b and open_(a + 1.0, y - 0.5 * h + bed(a, r)):
                a += 2.0
            while b > a and open_(b - 1.0, y - 0.5 * h + bed(b, r)):
                b -= 2.0
            m = 0.5 * (a + b)
            if b - a > 4.0 and not open_(m, y - 0.5 * h + bed(m, r)):
                f.plate(at(m, y - 0.5 * h + bed(m, r), -4.0), NEAR, W.unit(at(1.0, 0.06 + 0.117 * math.cos(0.045 * m + 0.9 * r))), (h - 0.8, 12.0 if h > 8.0 else 7.0, b - a - 0.8), "earth")
            x += q; k += 1
        y -= h; r += 1
    for i in range(12):                                                  # grass on it
        x = -90.0 + 9.6 * i
        for a in (-0.3 - 0.05 * (i % 3), 0.05 * (i % 4), 0.38):
            f.plate(at(x + 9.0 * a, 88.0), NEAR, at(math.sin(a), math.cos(a)), (3.0, 3.0, 11.0 + 5.0 * ((i * 5) % 3) + 9.0 * abs(a)), "grass")
    for i in range(24):                                                  # the lining: a line round the way in and the room
        a = 2 * math.pi * i / 24
        x, y = -50.0 + 36.0 * math.cos(a), -1.0 + 23.5 * math.sin(a)
        if x < -20.0:
            f.plate(at(x, y, 4.0), NEAR, W.unit(at(-36.0 * math.sin(a), 23.5 * math.cos(a))), (2.8, 8.0, 7.2), "lining")
    for g in (-1.0, 1.0):
        bar(f, at(-18.0, -6.0 + 11.6 * g, 4.0), at(13.0, -9.3 + 11.6 * g, 4.0), 2.8, 8.0, "lining", 7.0)
    for k, x in enumerate((-72.0, -58.0, -44.0, -31.0)):                 # the brood
        y = -10.0 + (1.6 if k in (1, 2) else 0.0)
        for dy, w in ((-6.0, 9.0), (-1.4, 11.0), (3.2, 10.0), (7.8, 9.4)):
            f.plate(at(x, y + dy, 2.0), NEAR, RIGHT, (4.2, 9.0, w), "chick")
        f.plate(at(x + 1.6, y + 8.6, 7.4), NEAR, UP, (2.8, 2.6, 2.8), "eye")
        for g in (-1.0, 1.0):
            f.plate(at(x + 6.0 + 1.4 * g, y + 16.0 - 1.4 * g, 2.0), NEAR, W.unit(at(1.0 + 0.2 * g, 1.3 - 0.2 * g)), (2.6, 4.0, 11.0), "bill")
    # the parent, side on, flying in from the right
    X, Y = 66.0, -2.0
    for x, y, w in ((-18.0, 2.0, 15.0), (-13.0, 3.0, 20.0), (-8.0, 3.4, 21.0), (-3.0, 2.0, 18.0), (2.0, 0.6, 19.0), (7.0, -0.6, 18.0), (12.0, -2.2, 15.0), (17.0, -4.0, 10.0), (22.0, -5.6, 6.0)):
        if x == -13.0:                                                   # the eye, cut through
            f.plate(at(X + x, Y + y + 7.4), NEAR, UP, (4.7, 0.6 * w, 5.0), "bird"); f.plate(at(X + x, Y + y - 4.2), NEAR, UP, (4.7, 0.6 * w, 11.0), "bird"); continue
        f.plate(at(X + x, Y + y), NEAR, UP, (4.7, 0.6 * w, w), "bird")
    for g in (-1.0, 1.0):
        f.plate(at(X - 32.0, Y + 1.4 + 1.7 * g), NEAR, W.unit(at(-1.0, -0.06 - 0.05 * g)), (3.0, 5.0, 23.0), "bill")
    u = W.unit(at(0.45, 1.0)); s = np.cross(u, NEAR); c = at(X - 38.0, Y + 1.0, 7.0)       # the fish, slantwise in it
    for i, w in enumerate((4.0, 8.0, 9.0, 7.6, 4.6)):
        f.plate(c + u * (9.0 - 4.6 * i), NEAR, u, (w, 5.0, 4.2), "fish")
    for g in (-1.0, 1.0):
        f.plate(c - u * 14.6 + s * (2.6 * g), NEAR, W.unit(-u + s * (0.7 * g)), (3.2, 4.0, 7.0), "fish")
    for i in range(7):                                                   # one wing up
        a = 1.95 - 0.17 * i; q = (30.0, 35.0, 37.0, 35.0, 31.0, 26.0, 20.0)[i]
        d = at(math.cos(a), math.sin(a))
        f.plate(at(X - 4.0 + 2.6 * i, Y + 6.0, 9.0) + d * (0.32 * q), NEAR, d, (4.0, 3.4, 0.62 * q), "wing"); f.plate(at(X - 4.0 + 2.6 * i, Y + 6.0, 9.0) + d * (0.90 * q), NEAR, d, (6.4, 3.0, 0.5 * q), "wing")
    for g in (-1.0, 0.0, 1.0):
        f.plate(at(X + 29.0, Y - 8.0 + 1.6 * g), NEAR, W.unit(at(1.0, -0.4 + 0.2 * g)), (3.6, 3.0, 11.0), "tail")
    for r in range(2):                                                   # the river
        for i in range(6 - r):
            f.plate(at(48.0 + 9.4 * (i + 0.5 * r), -76.0 - 12.0 * r + 1.4 * (i % 2)), UP, RIGHT, (34.0, 3.4, 8.8), "water")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def still_in_one_piece():
    """A nurse log: a great tree fallen along the forest floor, broken end toward you with rings in it, and along its back a straight row of young firs, small at one end and tall at the other, with their roots coming down over its sides to the ground; two bracket fungi on its flank."""
    f = Figure()
    L0, L1, YC, R = -78.0, 92.0, -52.0, 25.0
    for i in range(19):                                                  # the bark: rows round its near and upper side
        x = L0 + 9.0 * (i + 0.5)
        for j, a in enumerate((-0.62, -0.1, 0.42, 0.94, 1.46)):
            if (i * 3 + j) % 11 == 0:
                continue
            n = at(0.0, math.sin(a), math.cos(a))
            f.plate(at(x, YC) + n * R, n, RIGHT, (12.4, 5.0, 8.5), "bark")
    for rr, m in ((23.0, 18), (15.0, 12), (7.4, 7)):                     # its broken end, ring in ring
        for i in range(m):
            a = 2 * math.pi * i / m
            f.plate(at(L0 - 4.0 - 0.10 * rr * math.cos(a), YC + rr * math.sin(a), rr * math.cos(a)), W.unit(at(-1.0, 0.0, 0.5)), W.unit(at(0.0, math.cos(a), -math.sin(a))), (5.0, 4.0, 2 * math.pi * rr / m * 0.9), "ring")
    for i in range(20):
        f.plate(at(-90.0 + 9.4 * i, -84.0 + 1.2 * ((i * 5) % 3)), UP, RIGHT, (56.0, 6.0, 8.8), "floor")
    for x, H in ((-58.0, 34.0), (-30.0, 58.0), (32.0, 104.0), (70.0, 128.0)):
        y0 = YC + R
        n = max(3, int(H // 13.0)); w0 = 0.40 * H
        chain(f, ((x, y0 + 2.0, 0.0), (x, y0 + 0.22 * H, 0.0)), 0.055 * H + 1.6, 0.05 * H + 1.4, "trunk", 6.0, 6.0)
        for k in range(n):                                               # tiers, wide below
            u = k / n; y = y0 + H * (0.22 + 0.78 * (k + 0.5) / n); w = w0 * (1.0 - u) + 3.0
            for g in (-1.0, 1.0):
                f.plate(at(x + 0.5 * w * g, y), NEAR, W.unit(at(g, -0.42)), (0.52 * H / n + 2.0, 6.0, w), "bough")
            for z in (-1.0, 1.0):
                f.plate(at(x, y, 0.4 * w * z), W.unit(at(1.0, 0.0)), W.unit(at(0.0, -0.42, z)), (0.46 * H / n + 1.0, 4.0, 0.8 * w), "bough")
        f.plate(at(x, y0 + H + 2.0), NEAR, UP, (2.6, 3.0, 7.0), "bough")
        s = 0.5 + H / 128.0
        for g in (-1.0, 1.0):                                            # its roots, down over the side
            chain(f, ((x + 3.0 * g, y0 + 4.0, 6.0), (x + 8.0 * g * s, y0 - 5.0, 24.0), (x + 10.0 * g * s, y0 - 26.0, 33.0), (x + 13.0 * g * s, y0 - 50.0, 33.0)), 3.0 + 1.8 * s, 2.4, "root", 4.0, 7.0)
    for x, y, q in ((4.0, -50.0, 1.0), (14.0, -62.0, 0.8)):              # brackets
        for a in (-0.9, -0.3, 0.3, 0.9):
            d = at(math.sin(a), 0.0, math.cos(a))
            f.plate(at(x, y, 27.0) + d * (7.0 * q), UP, d, (6.6 * q, 4.0, 13.0 * q), "bracket")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AtTheEndOfTheTunnel": (at_the_end_of_the_tunnel, "A kingfisher bringing a fish to four chicks at the end of a tunnel in the bank.", "They hear the river long before they see it. Each element is its own plant."),
    "StillStandingInARow": (still_in_one_piece, "A fallen tree with a row of young firs growing along its back.", "Ask them why they stand so straight. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
