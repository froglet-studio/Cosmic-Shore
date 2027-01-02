#!/usr/bin/env python3
"""Descent and dinner: a fish that got feet, a hunter that got wings, and a ring of who eats whom."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from lifetimes_figures import Wall
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def eye(e0, r):
    """Cuts an eye right through a head seen from the side."""
    return lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < r


def pair(f, ps, ws, part, z=7.0, shift=4.0, bend=0.95):
    """Two of a limb, one on each side, the far one a little on."""
    for s in (-1.0, 1.0):
        string(f, [p + NEAR * z * s + RIGHT * (shift if s < 0 else 0.0) for p in ps], ws, bend, part, step=5.4)


def down(f, x, y0, y1):
    """A straight arrow down the page."""
    for i in range(4):
        f.plate(at(x, y0 + (y1 + 13.0 - y0) * i / 3), NEAR, UP, (10.0, 4.0, max(3.0, abs(y1 + 13.0 - y0) / 3 * 0.92)), "arrow")
    for k, wide in enumerate((30.0, 23.0, 16.0, 9.0)):
        f.plate(at(x, y1 + 5.0 - 7.4 * k), NEAR, UP, (wide, 4.0, 7.0), "arrow")


def fish_to_foot():
    """How a fish got feet, in four steps down the page: a fish with fleshy fins, a flat-headed one propped on fins with elbows, one with eight-toed legs and still a fish's tail, and a walker on four legs with its belly off the ground, an arrow from each to the next."""
    f = Figure()
    y = 104.0                                                    # the fish
    e = at(68.0, y + 5.0)
    body(f, [at(-66.0, y), at(-44.0, y), at(-8.0, y), at(34.0, y), at(66.0, y), at(90.0, y - 1.0)], [6.0, 10.0, 17.0, 18.0, 14.0, 6.0], [4.0, 6.0, 10.0, 12.0, 10.0, 5.0], 27, 15, "fish", thick=2.8, skip=lambda p: eye(e, 5.0)(p) or abs(float(p @ RIGHT) - 50.0 + 0.02 * float((p - e) @ UP) ** 2) < 1.8)
    for k in range(7):                                           # a tail in three lobes
        a = math.radians(180.0 + 56.0 * (k - 3) / 3)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        for i in range(3 if k != 3 else 4):
            f.plate(at(-60.0, y) + v * (9.0 + 9.0 * i), NEAR, v, (6.0 + 1.6 * i, 2.6, 8.4), "tail")
    for x, s, L in ((-22.0, 1.0, 19.0), (-46.0, 1.0, 16.0), (-44.0, -1.0, 16.0), (-14.0, -1.0, 19.0), (42.0, -1.0, 22.0)):
        r = at(x, y + s * (11.0 if x < -30 else 16.0))
        v = W.unit(UP * s - RIGHT * 0.9)
        string(f, [r, r + v * L * 0.5], [6.4, 6.0], 0.9, "lobe", step=5.0)
        for k in range(4):
            u = W.unit(v + (RIGHT * 0.34 - UP * 0.2 * s) * (k - 1.5))
            f.plate(r + v * L * 0.5 + u * L * 0.42, NEAR, u, (4.6, 2.2, L * 0.62), "fin")
    y = 42.0                                                     # flat head, fins with elbows
    e = at(74.0, y + 10.0)
    body(f, [at(-104.0, y - 6.0), at(-74.0, y - 4.0), at(-34.0, y), at(10.0, y + 3.0), at(40.0, y + 4.0)], [3.0, 7.0, 12.0, 13.4, 11.0], [3.0, 6.0, 12.0, 14.0, 13.0], 25, 14, "wader", thick=2.8)
    body(f, [at(46.0, y + 6.0), at(60.0, y + 7.0), at(78.0, y + 5.0), at(104.0, y + 1.0)], [9.0, 10.0, 8.0, 3.0], [13.0, 15.0, 13.0, 7.0], 11, 14, "wader", thick=2.8, skip=eye(e - RIGHT * 6.0, 3.4))
    for x, d in ((28.0, 1.0), (-32.0, -1.0)):
        for z in (-12.0, 12.0):
            r = at(x + (5.0 if z < 0 else 0.0), y - 6.0, z)
            q = r - UP * 9.0 - RIGHT * 7.0
            w = q - UP * 8.0 + RIGHT * 4.0
            string(f, [r, q, w], [7.4, 6.4, 6.0], 0.9, "lobe", step=5.0)
            for k in range(5):
                v = W.unit(-UP * 0.5 + RIGHT * (0.55 * (k - 2)))
                f.plate(w + v * 8.4, NEAR, v, (3.8, 2.2, 10.0), "fin")
    y = -26.0                                                    # legs, toes, and a fish's tail
    e = at(70.0, y + 11.0)
    body(f, [at(-100.0, y - 4.0), at(-66.0, y - 2.0), at(-30.0, y), at(12.0, y + 2.0), at(42.0, y + 3.0)], [3.0, 6.0, 12.0, 14.0, 10.0], [3.0, 5.0, 11.0, 13.0, 10.0], 25, 14, "newt", thick=2.8)
    body(f, [at(46.0, y + 5.0), at(60.0, y + 7.0), at(76.0, y + 5.0), at(94.0, y + 1.0)], [8.4, 10.0, 8.0, 4.0], [10.0, 13.0, 12.0, 6.0], 10, 14, "newt", thick=2.8, skip=eye(e - RIGHT * 4.0, 3.4))
    for k in range(9):                                           # rays above and below the tail
        q = k / 8.0
        x = -42.0 - 62.0 * q
        for s in (-1.0, 1.0):
            L = 13.0 * math.sin(math.pi * (0.16 + 0.74 * q))
            v = W.unit(UP * s - RIGHT * 0.6)
            f.plate(at(x, y - 2.0 + s * (10.0 - 7.0 * q)) + v * L * 0.5, NEAR, v, (5.0, 2.2, L), "fin")
    for x, d in ((26.0, 1.0), (-24.0, -1.0)):
        for z in (-12.0, 12.0):
            r = at(x + (5.0 if z < 0 else 0.0), y - 7.0, z)
            q = r - UP * 9.0 - RIGHT * 6.0
            w = q - UP * 11.0 + RIGHT * 3.0
            string(f, [r, q, w], [7.0, 5.4, 4.8], 0.9, "leg", step=5.0)
            for k in range(5):
                v = W.unit(RIGHT * (0.5 * (k - 1.4)) - UP * 0.5)
                f.plate(w + v * 7.0, NEAR, v, (2.8, 2.6, 8.0), "toe")
    y = -94.0                                                    # the walker
    e = at(74.0, y + 21.0)
    body(f, [at(-34.0, y), at(-14.0, y + 2.0), at(12.0, y + 3.0), at(34.0, y + 7.0), at(48.0, y + 12.0)], [9.0, 14.0, 15.0, 13.0, 9.0], [8.0, 12.0, 13.0, 11.0, 8.0], 16, 15, "walker", thick=2.8)
    body(f, [at(48.0, y + 13.0), at(62.0, y + 18.0), at(78.0, y + 16.0), at(94.0, y + 12.0)], [8.0, 11.0, 8.4, 4.4], [8.0, 11.0, 9.0, 5.0], 10, 14, "walker", thick=2.8, skip=eye(e - RIGHT * 6.0, 3.4))
    string(f, [at(-36.0, y), at(-58.0, y - 5.0), at(-80.0, y - 12.0), at(-104.0, y - 20.0)], [10.0, 7.4, 5.0, 3.0], 0.95, "tail", step=5.6)
    for x, k in ((-24.0, -1.0), (30.0, 1.0)):
        ps = [at(x, y - 5.0), at(x - 12.0 * k, y - 13.0), at(x - 5.0 * k, y - 26.0), at(x - 1.0, y - 30.0)]
        pair(f, ps, [9.4, 7.4, 6.0, 5.4], "leg", z=14.0, shift=9.0)
        for s in (-1.0, 1.0):
            for j in range(4):
                v = W.unit(RIGHT * (0.7 + 0.12 * j) + NEAR * 0.5 * (j - 1.5) - UP * 0.1)
                f.plate(ps[-1] + NEAR * 14.0 * s + RIGHT * (9.0 if s < 0 else 0.0) - UP * 2.0 + v * 7.0, UP, v, (2.8, 2.8, 9.0), "toe")
    down(f, 118.0, 86.0, 66.0)
    down(f, 122.0, 22.0, 2.0)
    down(f, 118.0, -44.0, -64.0)
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def scale_to_feather():
    """How a hunter got wings, in three steps down the page: a small running dinosaur, a toothed one with full wings and a long bony tail in feathers, and a bird with a beak and hardly any tail at all, an arrow from each to the next."""
    f = Figure()

    def runner(x, y, part, tail, neck, head_r, jaw):
        """A two-legged body; returns the shoulder."""
        body(f, [at(x - 30.0, y + 2.0), at(x - 14.0, y + 2.0), at(x + 8.0, y + 2.0), at(x + 24.0, y + 6.0)], [6.0, 11.0, 11.0, 7.0], [5.0, 8.0, 8.4, 6.0], 10, 13, part, thick=2.8)
        hose(f, [at(x + 23.0, y + 6.0), at(x + 32.0, y + 14.0), at(x + 35.0, y + 14.0 + neck)], 6.4, 5.0, 7, part, around=9)
        h = at(x + 38.0, y + 20.0 + neck)
        body(f, [h - RIGHT * 9.0, h, h + RIGHT * 10.0, h + RIGHT * jaw], [5.0, head_r, head_r * 0.7, 2.6], [4.4, head_r * 0.8, head_r * 0.6, 2.4], 9, 11, part, thick=2.6, skip=eye(h + UP * 2.0, 3.0))
        if tail:
            string(f, [at(x - 30.0, y + 2.0), at(x - 52.0, y + 4.0), at(x - 74.0, y + 8.0), at(x - 30.0 - tail, y + 13.0)], [8.0, 6.0, 4.4, 3.0], 0.95, "tail", step=5.8)
        for s in (-1.0, 1.0):                                    # it is running
            r = at(x - 8.0, y - 5.0, 7.0 * s)
            if s > 0:
                ps = [r, r + RIGHT * 13.0 - UP * 12.0, r + RIGHT * 3.0 - UP * 24.0, r + RIGHT * 9.0 - UP * 33.0]
            else:
                ps = [r, r + RIGHT * 2.0 - UP * 15.0, r - RIGHT * 14.0 - UP * 21.0, r - RIGHT * 17.0 - UP * 32.0]
            string(f, ps, [9.0, 6.0, 4.0, 3.4], 0.95, "leg", step=5.2)
            for j in range(3):
                v = W.unit(RIGHT + NEAR * 0.6 * (j - 1) - UP * 0.2)
                f.plate(ps[-1] + v * 5.0, UP, v, (2.8, 2.8, 8.0), "toe")
        return at(x + 20.0, y + 1.0)
    a = runner(-4.0, 104.0, "hunter", 64.0, 2.0, 7.4, 23.0)      # scales
    pair(f, [a, a + RIGHT * 4.0 - UP * 9.0, a + RIGHT * 13.0 - UP * 11.0, a + RIGHT * 18.0 - UP * 15.0], [4.6, 4.0, 3.4, 2.4], "arm", z=7.0, shift=3.0)
    def wing(r, s, L, wide, n, back):
        """A wing thrown up and back, in fingers of feather."""
        lead = W.unit(UP * 0.86 - RIGHT * back + NEAR * 0.42 * s)
        tip = r + lead * L
        string(f, [r, r + lead * L * 0.5 + RIGHT * 4.0, tip], [6.0, 5.4, 4.0], 0.9, "arm", step=5.4)
        for k in range(n):
            t = (k + 0.3) / n
            o = r + (tip - r) * t + RIGHT * 4.0 * math.sin(math.pi * t)
            v = W.unit(-RIGHT * (1.0 - 0.45 * t) + UP * (-0.10 + 0.75 * t) + NEAR * 0.18 * s)
            m = 3
            ww = wide * (0.72 + 0.28 * math.sin(math.pi * t))
            for i in range(m):
                f.plate(o + v * (3.0 + ww * (i + 0.5) / m), W.unit(np.cross(v, lead)), v, (L / n * 1.0, 2.2, ww / m * 0.95), "feather")
    c = runner(4.0, 8.0, "first", 66.0, 0.0, 7.0, 18.0)        # wings, teeth, a long tail
    wing(c + NEAR * 7.0 - RIGHT * 10.0 + UP * 7.0, 1.0, 40.0, 36.0, 7, 0.7)
    wing(c - NEAR * 7.0 - RIGHT * 2.0 + UP * 7.0, -1.0, 38.0, 24.0, 7, 0.05)
    for k in range(9):
        t = k / 8.0
        o = at(-32.0 - 58.0 * t, 10.0 + 10.0 * t)
        for s in (-1.0, 1.0):
            v = W.unit(-RIGHT + UP * 0.55 * s)
            f.plate(o + v * 7.0 + NEAR * 2.0, NEAR, v, (4.4, 2.0, 13.0), "feather")
    x, y = 0.0, -96.0                                           # a bird
    body(f, [at(x - 34.0, y - 5.0), at(x - 16.0, y - 2.0), at(x + 8.0, y), at(x + 26.0, y + 7.0)], [5.0, 13.0, 17.0, 11.0], [5.0, 11.0, 14.0, 9.0], 13, 16, "bird", thick=2.8)
    h = at(x + 37.0, y + 19.0)
    body(f, [at(x + 24.0, y + 8.0), at(x + 32.0, y + 14.0), h, h + RIGHT * 9.0 + UP * 1.0], [10.0, 9.4, 9.4, 5.0], [8.0, 8.0, 8.0, 4.0], 7, 13, "bird", thick=2.6, skip=eye(h + UP * 2.0, 3.2))
    string(f, [h + RIGHT * 9.0, h + RIGHT * 22.0 - UP * 3.0], [6.0, 2.6], 0.9, "bill", step=5.0)
    for k in range(5):
        v = W.unit(-RIGHT + UP * 0.16 * (k - 2.6))
        for i in range(3):
            f.plate(at(x - 32.0, y - 5.0) + v * (6.0 + 9.0 * i), W.unit(NEAR + UP * 0.4), v, (4.6, 2.2, 8.6), "feather")
    wing(at(x + 12.0, y + 10.0, 9.0), 1.0, 46.0, 40.0, 8, 0.6)
    wing(at(x + 20.0, y + 10.0, -9.0), -1.0, 44.0, 30.0, 8, -0.4)
    for s in (-1.0, 1.0):
        r = at(x + 2.0 + 5.0 * s, y - 14.0, 5.0 * s)
        string(f, [r, r - UP * 9.0 - RIGHT * 3.0, r - UP * 18.0], [4.0, 3.2, 3.0], 0.95, "leg", step=4.6)
        for j in range(3):
            v = W.unit(RIGHT + NEAR * 0.6 * (j - 1) - UP * 0.1)
            f.plate(r - UP * 18.0 + v * 5.0, UP, v, (2.6, 2.6, 8.0), "toe")
    down(f, 88.0, 84.0, 56.0)
    down(f, 88.0, -20.0, -48.0)
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def who_eats_whom():
    """A food chain in a ring: a tuft of grass, a grasshopper, a frog, a snake and a hawk, a bent arrow from each to the one that eats it."""
    f = Figure()
    c = Wall(f)
    A, N, V = c.at, c.N, c.V
    c.ring((68.0, 0.0, -72.0, -146.0), 24.0)
    rad = lambda a, r: (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))

    def tube(ps, hs, ws, n, m, part, skip=None):
        """A body whose rings stand in the plane of the wall."""
        way = np.array(ps)
        q = np.linspace(0, len(ps) - 1, n + 1)
        pts = np.stack([np.interp(q, range(len(ps)), way[:, i]) for i in range(3)], 1)
        hh, wd = np.interp(q, range(len(ps)), hs), np.interp(q, range(len(ps)), ws)
        for i in range(n):
            o, v = (pts[i] + pts[i + 1]) / 2, W.unit(pts[i + 1] - pts[i])
            L = float(np.linalg.norm(pts[i + 1] - pts[i]))
            e = W.unit(np.cross(N, v))
            a, b = (hh[i] + hh[i + 1]) / 2, (wd[i] + wd[i + 1]) / 2
            for k in range(m):
                t = TAU * (k + 0.5 * (i % 2)) / m
                p = o + e * a * math.cos(t) + N * b * math.sin(t)
                if skip and skip(p):
                    continue
                f.plate(p, W.unit(e * math.cos(t) / a + N * math.sin(t) / b), v, (TAU * (a + b) / 2 / m * 0.95, 2.6, L * 0.94), part)
    hole = lambda e0, r: (lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ V)) < r)
    x, y = 0.0, 94.0                                             # grass
    for k in range(9):
        g = (k - 4) / 4.0
        h = 58.0 - 20.0 * abs(g) + 7.0 * (k % 2)
        string(f, [A(x + 9.0 * g, y - 8.0, 5.0 * math.cos(k * 2.0)), A(x + 15.0 * g, y - 8.0 + h * 0.55, 5.0 * math.cos(k * 2.0)), A(x + (30.0 + 8.0 * (k % 2)) * g, y - 8.0 + h * (1.0 - 0.18 * abs(g)))], [5.4, 4.6, 2.2], 0.6, "blade", step=6.0)
    x, y = rad(32.0, 108.0)                                      # the grasshopper
    x += 8.0
    e = A(x + 27.0, y + 8.0)
    tube([A(x - 34.0, y + 6.0), A(x - 12.0, y + 3.0), A(x + 10.0, y + 3.0), A(x + 24.0, y + 5.0), A(x + 34.0, y + 4.0)], [2.6, 5.4, 6.8, 9.4, 6.4], [2.6, 4.6, 5.4, 6.4, 4.4], 13, 11, "hopper", hole(e, 3.0))
    for q in (0.0, 9.0):
        string(f, [A(x + 32.0, y + 9.0), A(x + 46.0 - q * 0.2, y + 15.0 + q), A(x + 60.0 - q, y + 16.0 + 2.2 * q)], [2.4, 2.0, 1.6], 0.9, "horn", step=5.0)
    for z in (-7.0, 7.0):
        s = 0.0 if z > 0 else 5.0
        string(f, [A(x - 2.0 + s, y - 1.0, z), A(x - 25.0 + s, y + 36.0, z)], [9.4, 4.0], 0.8, "leg", step=5.0)
        string(f, [A(x - 25.0 + s, y + 36.0, z), A(x - 36.0 + s, y - 17.0, z), A(x - 28.0 + s, y - 19.0, z)], [3.4, 2.8, 2.8], 0.9, "leg", step=5.0)
        for q in (8.0, 20.0):
            string(f, [A(x + q + s, y - 3.0, z), A(x + q + 5.0 + s, y - 10.0, z), A(x + q + 3.0 + s, y - 19.0, z)], [3.2, 2.8, 2.2], 0.9, "leg", step=4.6)
    x, y = rad(-38.0, 118.0)                                     # the frog, from above, head up
    tube([A(x, y - 25.0), A(x, y - 12.0), A(x, y + 4.0), A(x, y + 17.0), A(x, y + 27.0)], [6.0, 15.0, 18.0, 16.0, 6.0], [5.0, 9.0, 11.0, 10.0, 5.0], 12, 17, "frog")
    for g in (-1.0, 1.0):
        e = A(x + 13.0 * g, y + 17.0, 7.0)
        shell(f, e, N, RIGHT, V, 6.4, 6.4, 6.4, 6, 11, "eye", thick=2.4, skip=lambda p, e=e: float((p - e) @ N) > 0 and hole(e, 2.8)(p))
        string(f, [A(x + 9.0 * g, y - 19.0), A(x + 34.0 * g, y - 4.0), A(x + 21.0 * g, y - 26.0), A(x + 31.0 * g, y - 34.0)], [9.0, 8.0, 5.4, 4.4], 0.8, "leg", step=5.2)
        string(f, [A(x + 15.0 * g, y + 8.0), A(x + 27.0 * g, y + 11.0), A(x + 28.0 * g, y + 23.0)], [6.0, 5.0, 4.0], 0.9, "leg", step=5.0)
        for q, d in ((A(x + 31.0 * g, y - 34.0), -V + RIGHT * 0.6 * g), (A(x + 28.0 * g, y + 23.0), V)):
            d = W.unit(d)
            for j in range(4):
                v = W.unit(d + np.cross(N, d) * 0.5 * (j - 1.5))
                f.plate(q + v * 7.0, N, v, (2.8, 2.6, 9.0), "toe")
    x, y = rad(-110.0, 108.0)                                    # the snake
    ps = [A(x + 40.0, y - 14.0)]
    for k in range(1, 15):
        q = k / 14.0
        ps.append(A(x + 40.0 - 74.0 * q, y - 14.0 + 11.0 * math.sin(q * 11.0) * (1.0 - 0.3 * q)))
    ps += [A(x - 42.0, y + 1.0), A(x - 38.0, y + 14.0), A(x - 44.0, y + 23.0)]
    tube(ps, [2.0] + [2.6 + 3.4 * min(1.0, k / 6.0) for k in range(1, 15)] + [6.0, 5.4, 5.0], [2.0] + [2.6 + 3.4 * min(1.0, k / 6.0) for k in range(1, 15)] + [6.0, 5.4, 5.0], 34, 9, "snake")
    h = A(x - 52.0, y + 26.0)
    tube([A(x - 43.0, y + 23.0), h, A(x - 65.0, y + 25.0)], [5.0, 7.4, 3.6], [5.0, 8.0, 4.0], 6, 11, "snake", hole(h + V * 1.0, 2.8))
    for g in (-1.0, 1.0):
        string(f, [A(x - 66.0, y + 25.0), A(x - 74.0, y + 25.0), A(x - 81.0, y + 25.0 + 4.0 * g)], [2.4, 2.2, 1.8], 0.7, "tongue", step=4.6)
    x, y = -98.0, 36.0                                           # the hawk, wings spread, talons down
    h = A(x + 1.0, y + 30.0)
    tube([A(x, y - 20.0), A(x, y - 6.0), A(x, y + 9.0), A(x, y + 21.0)], [6.0, 10.0, 12.0, 8.0], [5.0, 8.0, 10.0, 7.0], 10, 14, "hawk")
    tube([A(x, y + 20.0), h, A(x + 5.0, y + 38.0)], [8.0, 8.4, 4.0], [7.0, 8.0, 4.0], 5, 12, "hawk", hole(h + RIGHT * 2.0, 2.8))
    string(f, [A(x + 7.0, y + 34.0), A(x + 15.0, y + 32.0), A(x + 16.0, y + 25.0)], [6.0, 4.6, 2.6], 0.9, "bill", step=4.4)
    for g in (-1.0, 1.0):
        arm = [A(x + 9.0 * g, y + 12.0), A(x + 27.0 * g, y + 25.0), A(x + 56.0 * g, y + 21.0)]
        string(f, arm, [8.0, 7.0, 4.6], 0.8, "wing", step=5.6)
        for k in range(9):
            t0 = k / 8.0 * 1.9
            o = arm[int(t0)] * (1 - t0 % 1) + arm[int(t0) + 1] * (t0 % 1)
            v = W.unit(-V + RIGHT * g * (0.04 + 0.95 * (k / 8.0) ** 2.2))
            L = 17.0 + 19.0 * (k / 8.0) ** 0.8
            for i in range(3):
                f.plate(o + v * (4.0 + L * (i + 0.5) / 3), W.unit(N + V * 0.15), v, (5.4, 2.4, L / 3 * 0.95), "wing")
        q = A(x + 7.0 * g, y - 15.0, 8.0)
        string(f, [q, q - V * 9.0 + RIGHT * 5.0 * g], [5.0, 3.6], 0.9, "leg", step=4.6)
        for j in range(3):
            v = W.unit(-V + RIGHT * (0.7 * (j - 1) + 0.3 * g))
            f.plate(q - V * 11.0 + RIGHT * 6.0 * g + v * 4.6, N, v, (2.6, 2.6, 7.6), "claw")
    for k in range(5):
        v = W.unit(-V + RIGHT * 0.24 * (k - 2))
        for i in range(3):
            f.plate(A(x, y - 19.0, -3.0) + v * (5.0 + 8.0 * i), N, v, (4.6 + 0.6 * i, 2.4, 7.6), "tail")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FishToFoot": (fish_to_foot, "a fish, a fish on its elbows, a paddler with too many toes and a walker with its belly in the air, one under the other",
        "It only went to see what was past the mud. Each element is its own plant."),
    "ScaleToFeather": (scale_to_feather, "a small runner, the same with wings and teeth, and something with a beak that has lost its tail, one under the other",
        "The great beasts are not gone; one is on the fence. Each element is its own plant."),
    "WhoEatsWhom": (who_eats_whom, "a ring of bent arrows, and between them a tuft of blades, a jumper, a croaker, something with no legs, and wings coming down",
        "The sun is in every one of them, at second hand. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
