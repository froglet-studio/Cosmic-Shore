#!/usr/bin/env python3
"""A whale that dives for its dinner, and three animals that carry it."""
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


def down_for_dinner():
    """How a sperm whale hunts: the surface of the sea across the top with two small waves; a sperm whale diving nearly straight down from it, its huge square head first and its broad flukes up; and far below, a big squid spreading its arms up at it."""
    f = Figure()
    for i in range(15):
        f.plate(at(-84.0 + 12.0 * i, 112.0 + 2.6 * math.sin(1.25 * i)), UP, RIGHT, (30.0, 3.0, 11.4), "sea")
    d = W.unit(at(0.30, -1.0))                                           # nose down
    e = W.unit(np.cross(d, NEAR))                                        # toward its back
    if e[0] < 0:
        e = -e
    B = at(-44.0, 33.0)
    prof = ((-54.0, 2.6, 2.6), (-48.0, 4.0, 4.0), (-42.0, 5.4, 5.2), (-36.0, 7.4, 6.8), (-30.0, 9.4, 8.6), (-24.0, 11.4, 10.4), (-18.0, 13.0, 12.0), (-12.0, 14.0, 13.6), (-6.0, 14.6, 14.6), (0.0, 15.0, 15.0), (6.0, 15.0, 14.0), (12.0, 15.4, 9.0), (18.0, 15.8, 8.0), (24.0, 16.0, 7.6), (30.0, 16.0, 7.6), (36.0, 15.6, 7.6), (42.0, 14.6, 7.4))
    for s, up, lo in prof:
        f.plate(B + d * s + e * 1.35 * (up - lo) / 2, NEAR, d, (1.35 * (up + lo), 1.7 * min(up, 14.0), 5.7), "whale")
    for m in range(5):                                                   # the thin lower jaw, a little open
        f.plate(B + d * (13.0 + 5.6 * m) - e * (17.4 + 1.1 * m), NEAR, W.unit(d - 0.2 * e), (3.4, 6.0, 5.4), "jaw")
    f.plate(B + d * 8.0 - e * 7.0 + NEAR * 13.4, NEAR, d, (3.0, 2.4, 3.0), "eye")
    for m in range(3):
        f.plate(B + d * (0.0 - 4.0 * m) - e * (9.0 + 6.0 * m) + NEAR * 14.5, NEAR, W.unit(-d - 1.1 * e), (10.0 - 1.6 * m, 3.0, 7.4), "fin")
    for m, h in ((-24.0, 4.0), (-31.0, 3.0), (-38.0, 2.4)):
        f.plate(B + d * m + e * (17.0 + 0.4 * (m + 24.0)), NEAR, d, (h, 6.0, 5.0), "hump")
    T = B - d * 56.0
    for g in (-1.0, 1.0):                                                # the flukes, turned to be seen
        for m in range(4):
            u = W.unit(e * g * 1.0 - d * 0.22)
            f.plate(T + u * (4.0 + 7.4 * m), NEAR, u, (13.0 - 2.6 * m, 4.0, 7.0), "fluke")
    S = at(42.0, -76.0)                                                  # the squid, its arms toward the whale
    c = W.unit(at(-0.55, 0.84))
    g = W.unit(np.cross(c, NEAR))
    for m, w in enumerate((3.4, 7.0, 10.0, 12.4, 13.6, 14.0, 13.6)):
        f.plate(S - c * (43.0 - 5.8 * m), NEAR, c, (1.25 * w, 1.1 * w, 5.5), "squid")
    for s in (-1.0, 1.0):
        for m in range(3):
            f.plate(S - c * (39.0 - 5.4 * m) + g * s * (8.4 + 3.0 * m), NEAR, W.unit(-c + 0.9 * g * s), (6.0, 3.6, 11.0), "fin")
    f.plate(S - c * 2.6, NEAR, c, (14.0, 13.0, 6.0), "head")
    f.plate(S - c * 2.6 + NEAR * 7.6, NEAR, c, (5.0, 2.6, 4.6), "eye")
    for m, (b, L) in enumerate(((-1.0, 26.0), (-0.62, 32.0), (-0.24, 48.0), (0.14, 34.0), (0.5, 50.0), (0.9, 28.0))):
        p = S + c * 2.0 + g * 2.3 * (m - 2.5)
        n = round(L / 6.0)
        for q in range(n):
            a = b * (0.35 + 0.9 * q / n) + 0.22 * math.sin(1.0 * q + 2.0 * m)
            u = W.unit(c * math.cos(a) + g * math.sin(a))
            f.plate(p + u * 3.0, NEAR, u, (4.2 - 1.8 * q / n, 4.0, 5.8), "arm")
            p = p + u * 6.0
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def camel(f, x, y, k, hump, z=0.0):
    """A one-humped camel side on, facing right, its feet at y; hump = 1 stands up full, 0 hangs thin over to one side."""
    def p(a, b, c=0.0):
        return at(x + k * a, y + k * b, z + k * c)
    for a, lo, hi in ((-25.0, 37.0, 49.0), (-20.0, 34.0, 53.0), (-15.0, 33.0, 54.0), (-10.0, 32.0, 54.5), (-5.0, 31.0, 54.5), (0.0, 30.0, 54.5), (5.0, 30.0, 54.0), (10.0, 31.0, 53.0), (15.0, 33.0, 51.0), (19.5, 36.0, 50.0)):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (4.8 * k, 20.0 * k, (hi - lo) * k), "camel")
    if hump:
        for a, h in ((-15.0, 5.0), (-10.0, 14.0), (-5.0, 21.0), (0.0, 23.0), (5.0, 17.0), (10.0, 7.0)):
            f.plate(p(a, 55.0 + h / 2), NEAR, UP, (4.8 * k, 15.0 * k, h * k), "hump")
    else:                                                                # an empty bag, tipped over toward us
        for a, h in ((-9.0, 7.0), (-4.0, 12.0), (1.0, 12.0), (6.0, 7.0)):
            f.plate(p(a, 57.0), NEAR, UP, (4.8 * k, 12.0 * k, 4.0 * k), "hump")
            f.plate(p(a, 57.0 - h / 2, 13.0), NEAR, UP, (4.8 * k, 4.6 * k, h * k), "hump")
    for a, c, g in ((-21.0, 6.0, 1.0), (-13.0, -6.0, 1.0), (9.0, -6.0, 0.0), (15.5, 6.0, 0.0)):
        for lo, hi, w, s in ((23.0, 36.0, 6.0, 0.0), (12.0, 22.0, 4.4, -1.6), (1.6, 11.4, 3.6, -0.6)):
            f.plate(p(a + g * s, (lo + hi) / 2, c), NEAR, UP, (w * k, 6.0 * k, (hi - lo) * k), "leg")
        f.plate(p(a + 1.6, 0.6, c), UP, RIGHT, (7.0 * k, 2.6 * k, 8.0 * k), "foot")
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((21.0, 43.0), (30.0, 38.0), (38.0, 43.0), (42.0, 55.0), (43.0, 66.0))], 11.0 * k, 7.0 * k, "neck", 9.0 * k, step=5.0 * k, z=z)
    for m, (a, lo, hi) in enumerate(((41.0, 65.0, 76.0), (45.5, 65.0, 76.0), (50.0, 64.0, 74.0), (54.5, 63.0, 71.0), (58.5, 63.0, 69.0))):
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (4.4 * k, 9.0 * k, (hi - lo) * k), "head")
    f.plate(p(40.0, 77.5, 3.0), NEAR, at(-0.5, 1.0), (2.6 * k, 2.4 * k, 5.0 * k), "ear")
    f.plate(p(47.0, 72.0, 5.4), NEAR, UP, (2.2 * k, 2.0 * k, 2.2 * k), "eye")
    chain(f, [tuple(p(a, b)[:2]) for a, b in ((-28.0, 46.0), (-31.0, 37.0), (-31.0, 27.0))], 2.4 * k, 3.4 * k, "tail", 2.4 * k, step=5.0 * k, z=z)


def lunch_for_a_month():
    """What a camel's hump is, in two pictures one over the other: above, the camel setting out, its hump standing up tall and full; below, the same camel after weeks in the desert, its hump empty and flopped over on one side, sand under both and a hot sun over the second."""
    f = Figure()
    for y0, full in ((22.0, True), (-104.0, False)):
        camel(f, -22.0, y0, 1.12, full)
        for i in range(13):
            f.plate(at(-84.0 + 14.0 * i, y0 - 5.0 + 2.0 * math.sin(1.1 * i + y0)), UP, RIGHT, (40.0, 5.0, 13.4), "sand")
    orb(f, 76.0, -8.0, 0.0, 9.0, "sun", 3.4)
    for m in range(10):
        u = at(math.cos(TAU * m / 10), math.sin(TAU * m / 10))
        f.plate(at(76.0, -8.0) + u * 17.0, NEAR, u, (3.4, 3.0, 8.0), "ray")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def bear(f, x, y, k, fat, z=0.0):
    """A brown bear side on, facing right, its feet at y; fat = 1 is a barrel whose belly brushes the grass, 0 is all legs and shoulder."""
    def p(a, b, c=0.0):
        return at(x + k * a, y + k * b, z + k * c)
    def mix(lean, full):
        return lean + (full - lean) * fat
    for a, l0, h0, l1, h1 in ((-29.0, 25.0, 39.0, 19.0, 41.0), (-24.0, 22.0, 42.0, 14.0, 46.0), (-19.0, 23.0, 42.0, 11.0, 49.0), (-14.0, 25.0, 42.0, 8.0, 50.0), (-9.0, 26.0, 42.0, 7.0, 51.0), (-4.0, 26.0, 43.0, 7.0, 51.0), (1.0, 25.0, 44.0, 8.0, 52.0), (6.0, 23.0, 46.0, 11.0, 54.0), (11.0, 22.0, 47.0, 14.0, 54.0), (16.0, 23.0, 45.0, 19.0, 50.0)):
        lo, hi = mix(l0, l1), mix(h0, h1)
        f.plate(p(a, (lo + hi) / 2), NEAR, UP, (4.9 * k, mix(15.0, 24.0) * k, (hi - lo) * k), "bear")
    for a, c in ((-25.0, 7.0), (-17.0, -7.0), (6.0, -7.0), (13.0, 7.0)):
        top = mix(26.0, 19.0)
        n = 2 if top > 18.0 else 1
        for m in range(n):
            f.plate(p(a, 2.0 + top * (m + 0.5) / n, mix(c, 1.75 * c)), NEAR, UP, (mix(5.6, 9.0) * k, 7.0 * k, top / n * 0.94 * k), "leg")
        f.plate(p(a + 2.0, 1.4, mix(c, 1.75 * c)), UP, RIGHT, (7.0 * k, 3.0 * k, 10.0 * k), "paw")
    hy = mix(38.0, 38.0)
    for a, w in ((21.0, mix(15.0, 22.0)), (26.0, 18.0), (31.0, 17.0), (36.0, 12.6), (40.5, 11.6), (44.5, 10.6)):
        f.plate(p(a, hy - (1.4 if a > 34.0 else 0.0) - (1.0 if a > 40.0 else 0.0)), NEAR, UP, (4.7 * k, 0.9 * w * k, w * k), "head")
    f.plate(p(27.0, hy + 13.0, 3.0), NEAR, UP, (7.6 * k, 4.0 * k, 7.6 * k), "ear")
    f.plate(p(35.0, hy + 1.6, 7.4), NEAR, UP, (2.4 * k, 2.2 * k, 2.4 * k), "eye")
    f.plate(p(47.6, hy - 0.4), NEAR, UP, (2.4 * k, 5.0 * k, 4.6 * k), "nose")


def winter_ahead():
    """What a winter does to a brown bear, in two pictures one over the other: in autumn, with two salmon leaping before it, a bear as round as a barrel, its belly nearly on the ground; in spring, with two flowers open before it, the same bear thin, all legs and shoulders."""
    f = Figure()
    for y0, fat in ((22.0, 1.0), (-104.0, 0.0)):
        bear(f, -22.0, y0, 1.2, fat)
        for i in range(13):
            f.plate(at(-84.0 + 14.0 * i, y0 - 4.0 + 1.6 * math.sin(1.7 * i + y0)), UP, RIGHT, (40.0, 5.0, 13.4), "ground")
    for (x, y), b, k in (((60.0, 84.0), 0.55, 1.15), ((72.0, 50.0), 0.95, 1.0)):    # two salmon leaping
        u = at(math.cos(b), math.sin(b))
        g = W.unit(np.cross(u, NEAR))
        for m, w in enumerate((4.6, 8.0, 11.0, 12.4, 12.0, 10.4, 7.0)):
            f.plate(at(x, y) + u * k * 4.6 * (m - 2.6), NEAR, u, (w * k, 6.0 * k, 4.4 * k), "salmon")
        for s in (-1.0, 1.0):
            f.plate(at(x, y) - u * 16.6 * k + g * s * 3.6 * k, NEAR, W.unit(-u + 0.75 * s * g), (4.0 * k, 3.0, 9.0 * k), "tail")
        f.plate(at(x, y) + u * 15.0 * k + NEAR * 4.4, NEAR, u, (2.4, 2.0, 2.4), "eye")
        f.plate(at(x, y) + u * 1.0 - g * 8.0 * k, NEAR, W.unit(-u - 0.6 * g), (3.6 * k, 2.6, 6.0 * k), "tail")
    for x, h in ((56.0, 34.0), (76.0, 26.0)):                              # and spring
        chain(f, ((x, -102.0), (x + 1.5, -102.0 + h)), 2.6, 2.2, "stem", 2.6, step=6.0)
        for m in range(6):
            u = at(math.cos(TAU * m / 6 + 0.3), math.sin(TAU * m / 6 + 0.3))
            f.plate(at(x + 1.5, -98.0 + h) + u * 6.6, NEAR, u, (5.0, 2.6, 7.0), "petal")
        f.plate(at(x + 1.5, -98.0 + h, 1.6), NEAR, UP, (5.4, 4.0, 5.4), "flower")
        for g in (-1.0, 1.0):
            f.plate(at(x + 6.0 * g, -92.0), NEAR, W.unit(at(g, 0.8)), (4.4, 2.2, 10.0), "blade")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def until_spring():
    """How a python eats, in two pictures one over the other: above, a long slim snake along the ground with its head up, looking at a small deer; below, the same snake alone, stretched out, slim before and behind and with one enormous lump in the middle, the shape of the deer."""
    f = Figure()
    for y0, fed in ((26.0, False), (-74.0, True)):
        for i in range(14):
            f.plate(at(-86.0 + 13.4 * i, y0 - 6.0 + 1.2 * math.sin(1.7 * i)), UP, RIGHT, (44.0, 4.0, 12.8), "ground")
        L = 96.0 if not fed else 142.0
        n = round(L / 5.6)
        for m in range(n):
            q = (m + 0.5) / n
            x = -88.0 + L * q
            r = 1.6 + 3.8 * min(1.0, 5.0 * q)
            if fed:
                r += 10.5 * math.exp(-((q - 0.50) / 0.13) ** 2)
            z = 10.0 * math.sin(9.0 * q) * (0.0 if fed else 1.0)
            y = y0 - 3.0 + r + (30.0 * max(0.0, (q - 0.80) / 0.2) ** 1.5 if not fed else 0.0)
            f.plate(at(x, y, z), NEAR, UP, (5.5, 2 * r, 2 * r), "snake")
        hx, hy = -88.0 + L + 2.0, (y0 + 33.0 if not fed else y0 + 2.4)
        for m, w in enumerate((9.0, 11.0, 10.0, 6.6)):
            f.plate(at(hx + 4.6 * m, hy), NEAR, UP, (4.5, 1.2 * w, w), "head")
        f.plate(at(hx + 9.4, hy + 2.0, 6.8), NEAR, UP, (2.6, 2.2, 2.6), "eye")
        for g in (-1.0, 1.0):
            f.plate(at(hx + 21.0, hy - 1.0 + 1.4 * g), NEAR, W.unit(at(1.0, 0.36 * g)), (1.4, 1.6, 8.0), "tongue")
    D = (58.0, 24.0)                                                     # a small deer, facing the snake
    for a, lo, hi in ((-10.0, 19.0, 31.0), (-5.0, 17.0, 32.0), (0.0, 17.0, 32.0), (5.0, 17.0, 32.0), (10.0, 18.0, 33.0), (14.6, 21.0, 32.0)):
        f.plate(at(D[0] + a, D[1] + (lo + hi) / 2), NEAR, UP, (4.8, 12.0, hi - lo), "deer")
    for a, z in ((-10.0, 4.0), (-6.0, -4.0), (9.0, -4.0), (14.0, 4.0)):
        for m in range(2):
            f.plate(at(D[0] + a, D[1] + 4.6 + 9.0 * m, z), NEAR, UP, (2.8 + m, 3.4, 8.6), "leg")
    chain(f, ((D[0] - 11.0, D[1] + 30.0), (D[0] - 17.0, D[1] + 44.0)), 6.4, 5.0, "deer", 6.0, step=5.0)
    for m, w in enumerate((8.0, 7.4, 5.4, 4.2)):
        f.plate(at(D[0] - 16.0 - 4.0 * m, D[1] + 48.0 - 1.2 * m), NEAR, UP, (3.9, 5.0, w), "head")
    f.plate(at(D[0] - 20.0, D[1] + 49.0, 3.4), NEAR, UP, (2.0, 2.0, 2.0), "eye")
    for z in (3.0, -3.0):
        f.plate(at(D[0] - 12.0, D[1] + 55.0, z), NEAR, W.unit(at(0.6, 1.0)), (3.4, 2.0, 8.0), "ear")
    f.plate(at(D[0] + 18.6, D[1] + 28.0), NEAR, W.unit(at(0.5, -1.0)), (3.0, 3.0, 6.0), "deer")
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "AMileDown": (down_for_dinner, "A sperm whale diving straight down at a giant squid.", "Supper is a mile down, and it has arms. Each element is its own plant."),
    "LunchForAMonth": (lunch_for_a_month, "A camel with a full hump, and the same camel weeks later with it empty and flopped over.", "It is not water. It is lunch. Each element is its own plant."),
    "WinterAhead": (winter_ahead, "A brown bear as round as a barrel in autumn, and the same bear thin in spring.", "Getting fat was the plan. Each element is its own plant."),
    "UntilSpring": (until_spring, "A slim python looking at a small deer, and the same python with a very big lump in it.", "That will do until spring. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
