#!/usr/bin/env python3
"""Homes that hang: a swallow's nest under a ledge, a grass spider's funnel web, a reed warbler's nest (FigureFlora).

    python3 Tools/Build/lodging_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, cloud, string
from wild_figures import ROOM, UP
import world as W

np = W.np


def turn(a):
    return RIGHT * math.cos(a) + NEAR * math.sin(a)


def shell(f, c, x, y, z, a, b, d, rows, m, part, thick=2.6, lo=0.0, hi=1.0, skip=None):
    """A closed skin round an egg: half sizes a along x, b along y, d along z; tiled in rows down the y axis."""
    for i in range(rows):
        t = math.pi * (lo + (hi - lo) * (i + 0.5) / rows)
        s, u = math.sin(t), math.cos(t)
        n = max(4, int(round(m * s ** 0.8)))
        for k in range(n):
            g = TAU * (k + 0.5 * (i % 2)) / n
            e = x * math.cos(g) * s * a + z * math.sin(g) * s * d
            p = c + e + y * u * b
            if skip and skip(p):
                continue
            o = W.unit(x * math.cos(g) * s / a + z * math.sin(g) * s / d + y * u / b)
            w = W.unit(z * math.cos(g) * d - x * math.sin(g) * a)
            wide = TAU / n * s * math.hypot(z.dot(w) * d, x.dot(w) * a)
            f.plate(p, o, np.cross(o, w), (max(2.0, wide * 0.94), thick, math.pi * (hi - lo) / rows * math.hypot(a * u, b * s) * 0.94), part)


def bird(f, at, d, k, tail=1.0):
    """A small perched bird: `at` the middle of its body, `d` the way it leans, `k` its size."""
    d = W.unit(d)
    n = W.unit(NEAR - d * float(np.dot(NEAR, d)))
    s = np.cross(n, d)
    shell(f, at, s, d, n, 12.0 * k, 23.0 * k, 11.0 * k, 6, 9, "bird", thick=2.8)
    side = RIGHT if float(np.dot(d, RIGHT)) >= 0 else -RIGHT
    h = at + d * 24.0 * k + side * 5.0 * k
    shell(f, h, RIGHT, UP, NEAR, 9.0 * k, 8.4 * k, 8.4 * k, 4, 8, "bird", thick=2.6)
    f.plate(h + side * 14.0 * k, NEAR, W.unit(side - UP * 0.1), (4.0 * k, 4.0, 11.0 * k), "bill")
    for e in (-1.0, 0.0, 1.0):
        for i in range(4):
            f.plate(at - d * (24.0 + 9.0 * i * tail) * k + s * e * (2.0 + 1.6 * i) * k, n, W.unit(-d + s * e * 0.18), (4.6 * k, 2.6, 9.4 * k * tail), "tail")


def swallow_nest():
    """A swallow's nest under a ledge: a half cup of mud pellets stuck to the wall right under the overhang, straws hanging out of it, four chicks in a row over the rim with their beaks wide open, and the parent hanging on at the side with its long forked tail."""
    f = Figure()
    top = 78.0
    back = -52.0
    for j in range(3):                                           # the ledge
        for i in range(11):
            f.plate(RIGHT * (-130.0 + 26.0 * i + (13.0 if j % 2 else 0.0) - 6.0) + UP * (top + 5.0 * (i % 2)) + NEAR * (back + 20.0 + 27.0 * j), UP, RIGHT, (25.0, 9.0, 24.4), "ledge")
    for i in range(11):
        f.plate(RIGHT * (-136.0 + 26.0 * i) + UP * (top + 17.0) + NEAR * (back + 88.0), NEAR, RIGHT, (20.0, 8.0, 24.0), "ledge")
    for j in range(8):                                           # the wall behind, let go ragged at the edges
        for i in range(9):
            x = -112.0 + 26.0 * i + (13.0 if j % 2 else 0.0)
            y = top - 14.0 - 20.0 * j
            if abs(x) > 120.0 - 7.0 * j + 12.0 * math.sin(j * 2.3 + (x > 0)):
                continue
            if abs(x - 12.0) < 98.0 and -10.0 < y < 62.0:           # left dark behind the chicks and the parent
                continue
            f.plate(RIGHT * x + UP * y + NEAR * (back - 6.0), NEAR, RIGHT, (18.8, 6.0, 24.4), "wall")
    c = UP * -2.0 + NEAR * back
    R = 74.0
    rows = 9
    for i in range(rows):                                        # the cup: half a bowl of pellets against the wall
        t = 0.10 + 1.40 * (i + 0.5) / rows                         # from the foot up to the rim
        r = R * math.sin(t)
        m = max(3, int(round(math.pi * r / 13.5)))
        for k in range(m):
            a = math.pi * (k + 0.5) / m
            d = (RIGHT * math.cos(a) + NEAR * math.sin(a)) * math.sin(t) - UP * math.cos(t)
            g = (RIGHT * math.cos(a) + NEAR * math.sin(a)) * math.cos(t) + UP * math.sin(t)
            f.plate(c + (RIGHT * math.cos(a) + NEAR * math.sin(a) * 1.12) * r - UP * math.cos(t) * R * 1.05 + d * 1.6 * math.sin(k * 2.7 + i), W.unit(d + g * 0.2 * math.sin(k * 1.9 + i * 2.0)), g, (12.4, 6.4, 13.0), "mud", root=(i == rows - 1 and k == m // 2))
    for k in range(9):                                           # straws
        a = 0.35 + 2.4 * k / 8
        o = RIGHT * math.cos(a) + NEAR * math.sin(a)
        f.plate(c + o * R * 0.98 - UP * (14.0 + 9.0 * (k % 3)), o, W.unit(-UP + RIGHT * 0.5 * math.sin(k * 2.1) + o * 0.3), (2.6, 2.4, 26.0), "straw")
    for k in range(4):                                           # the chicks
        a = math.pi * (0.21 + 0.58 * k / 3)
        o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 1.10
        h = c + o * R * 0.90 + UP * (17.0 + 5.0 * (k % 2))
        shell(f, h - UP * 7.0, RIGHT, UP, NEAR, 11.0, 11.0, 10.0, 4, 8, "chick", thick=2.6)
        w = W.unit(RIGHT * (0.9 if math.cos(a) > 0 else -0.9) + UP * 0.8 + NEAR * 0.25)
        q = W.unit(UP - w * float(np.dot(UP, w)))
        for e, L in ((1.0, 18.0), (-1.0, 16.0)):                    # the beak, wide open
            b = W.unit(w + q * e * 0.62)
            f.plate(h + UP * 1.0 + w * 9.0 + b * L * 0.5, W.unit(np.cross(b, np.cross(w, q))), b, (10.0, 4.6, L), "gape")
    p = c + RIGHT * 96.0 + NEAR * 34.0 + UP * 2.0
    d = W.unit(UP - RIGHT * 0.40)
    shell(f, p, np.cross(NEAR, d), d, NEAR, 13.0, 27.0, 12.0, 6, 9, "bird", thick=2.8)
    h = p + d * 30.0 - RIGHT * 4.0
    shell(f, h, RIGHT, UP, NEAR, 10.0, 9.4, 9.4, 4, 8, "bird", thick=2.6)
    f.plate(h - RIGHT * 14.0 + UP * 1.0, NEAR, W.unit(-RIGHT + UP * 0.2), (4.6, 4.0, 10.0), "bill")
    for e in (-1.0, 1.0):                                        # folded wings and the fork
        s = np.cross(NEAR, d)
        string(f, [p + d * 12.0 + s * e * 11.0 + NEAR * 6.0, p - d * 16.0 + s * e * 13.0 + NEAR * 5.0, p - d * 48.0 + s * e * 8.0], [9.0, 8.0, 3.6], 0.95, "wing")
        string(f, [p - d * 26.0 + s * e * 3.0, p - d * 52.0 + s * e * 11.0, p - d * 88.0 + s * e * 21.0], [6.0, 4.6, 2.4], 0.95, "fork")
    return f.finish(32.0, heart=ROOM)


def funnel_web():
    """A grass spider's funnel web: a wide sheet of silk slung between grass blades, drawn down into a round dark tunnel, threads running out from the mouth and others crossing them, and the spider waiting at the lip with her front legs on the silk."""
    f = Figure()
    ax = W.unit(NEAR * 0.80 + UP * 0.60)
    s = W.unit(np.cross(UP, ax)); s = s if float(np.dot(s, RIGHT)) > 0 else -s
    g = np.cross(ax, s); g = g if g[1] > 0 else -g

    def at(q, a):                                                # q 0 at the bottom of the tunnel, 1 at the edge of the sheet
        if q < 0.30:
            r = 25.0 + 11.0 * (q / 0.30) ** 2
            z = -92.0 + 82.0 * (q / 0.30)
        else:
            k = (q - 0.30) / 0.70
            r = 36.0 + (92.0 + 15.0 * math.sin(a * 3.0 + 0.8) + 8.0 * math.sin(a * 5.0)) * k
            z = -10.0 + 40.0 * k ** 0.6 - 10.0 * k * math.sin(a * 5.0 + 1.0)
        bend = -g * 30.0 * max(0.0, 0.30 - q) ** 2 * 11.0
        return s * r * math.cos(a) + g * r * math.sin(a) + ax * z + bend
    den = at(0.56, -math.pi / 2 + 0.10)
    M = 28
    for k in range(M):                                           # the threads that run out
        a = TAU * k / M
        N = 13
        pts = [at((i + 0.0) / N, a + 0.05 * math.sin(k * 3.0 + i)) for i in range(N + 1)]
        for i in range(N):
            v = pts[i + 1] - pts[i]
            L = float(np.linalg.norm(v))
            if float(np.linalg.norm((pts[i] + pts[i + 1]) * 0.5 - den)) < 27.0 and i > 5:
                continue
            f.plate((pts[i] + pts[i + 1]) * 0.5, W.unit(ax * 0.6 + W.unit(s * math.cos(a) + g * math.sin(a)) * -0.6), v / L, (2.7, 2.0, L * 0.92), "silk", root=(k == 7 and i == 4))
    for j, q in enumerate((0.08, 0.18, 0.29, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 0.985)):   # the ones that cross
        for k in range(M):
            if j > 3 and (k * 5 + j * 7) % 9 == 0:
                continue
            a0, a1 = TAU * k / M, TAU * (k + 1) / M
            p, r = at(q + 0.012 * math.sin(k * 2.0 + j), a0), at(q + 0.012 * math.sin(k * 2.0 + 2.0 + j), a1)
            v = r - p
            L = float(np.linalg.norm(v))
            am = (a0 + a1) / 2
            if float(np.linalg.norm((p + r) * 0.5 - den)) < 27.0 and j > 2:
                continue
            f.plate((p + r) * 0.5, W.unit(ax * 0.6 - (s * math.cos(am) + g * math.sin(am)) * 0.6), v / L, (3.0 if 2 != j else 5.0, 2.2, L * 0.9), "silk")
    for k in range(9):                                           # the grass that holds it
        a = TAU * (k + 0.3) / 9
        p = at(1.0, a)
        b = np.array((p[0] * 1.04, -128.0, p[2] * 0.96))
        t = p + UP * (46.0 + 16.0 * math.sin(k * 2.0)) + RIGHT * 9.0 * math.sin(k * 1.4)
        string(f, [b, (b + p) * 0.5 + RIGHT * 4.0 * math.sin(k), p, t], [6.4, 6.0, 5.0, 2.4], 0.95, "blade", step=13.0)
    c = at(0.56, -math.pi / 2 + 0.10) + ax * 12.0                     # the spider at the lip, looking out
    out = W.unit(-g + ax * 0.25)
    n = W.unit(ax - out * float(np.dot(ax, out)))
    w = np.cross(n, out)
    shell(f, c - out * 13.0, w, out, n, 11.0, 15.0, 9.0, 5, 8, "spider", thick=2.8)
    shell(f, c + out * 7.0, w, out, n, 8.0, 9.4, 7.0, 4, 7, "spider", thick=2.6)
    for e in (-1.0, 1.0):
        for i, b in enumerate((0.42, 0.95, 1.75, 2.5)):
            o = out * math.cos(b) + w * e * math.sin(b)
            hip = c + out * (9.0 - 4.0 * i) + w * e * 6.0
            string(f, [hip, hip + o * 15.0 + n * 10.0, hip + o * (37.0 if i in (0, 3) else 31.0) - n * 4.0], [4.6, 4.2, 3.2], 0.95, "leg", step=7.0)
    return f.finish(32.0, heart=ROOM)


def reed_nest():
    """A reed warbler's nest: tall reeds with bent leaves and feathery heads, a deep cup woven round three of the stems halfway up, and the warbler clinging sideways to the stem next to it."""
    f = Figure()
    c = UP * -30.0
    stems = [(-34.0, 10.0, 1), (33.0, 14.0, 1), (4.0, -36.0, 1), (-84.0, -20.0, 0), (78.0, -26.0, 0), (-62.0, 40.0, 0), (104.0, 26.0, 0), (-112.0, 16.0, 0)]
    for k, (x, z, held) in enumerate(stems):
        H = 176.0 + 26.0 * math.sin(k * 2.2)
        b = RIGHT * x + NEAR * z
        lean = RIGHT * (9.0 * math.sin(k * 1.7)) + NEAR * 5.0 * math.cos(k)
        ln = string(f, [b - UP * 150.0 - lean * 0.4, b - UP * 40.0, b + UP * 50.0 + lean * 0.5, b + UP * (H - 20.0) + lean * 1.6], [6.6, 6.2, 5.4, 3.6], 0.95, "reed", step=14.0)
        top = ln[-1]
        for i in range(16):                                      # the feathery head, all blown one way
            q = i / 15.0
            o = W.unit(UP * (0.9 - 0.5 * q) + RIGHT * (0.55 + 0.3 * math.sin(i * 2.4)) + NEAR * 0.5 * math.sin(i * 2.4 + k))
            f.plate(top + UP * (34.0 - 40.0 * q) + RIGHT * 7.0 * (1 - q) + o * 9.0, np.cross(o, NEAR + UP * 0.1), o, (3.4, 2.6, 19.0), "plume")
        for i, e in ((3 + k % 2, 1.0), (8 + k % 3, -1.0), (14 + k % 2, 1.0)):
            if i >= len(ln) - 2 or (held and i == 8 + k % 3):
                continue
            o = W.unit(RIGHT * e + NEAR * 0.5 * math.sin(k * 2.0 + i))
            L = 62.0
            for r in range(5):
                q = (r + 0.5) / 5
                v = W.unit(o * 0.8 + UP * (0.95 - 1.9 * q))
                f.plate(ln[i] + o * L * q * 0.9 + UP * (L * (0.9 * q - 0.95 * q * q)), W.unit(np.cross(v, NEAR)), v, (6.4 * (1.0 - 0.7 * q), 2.4, L / 5 * 1.08), "blade")
    rows = 11
    for i in range(rows):                                        # the cup: bands of woven strips
        q = (i + 0.5) / rows
        y = -52.0 + 80.0 * q
        r = 42.0 * math.sin(min(1.0, 0.25 + 1.15 * q) * math.pi / 2) ** 0.8 * (1.0 - 0.10 * max(0.0, q - 0.75) * 4.0)
        m = max(6, int(round(TAU * r / 17.0)))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = turn(a)
            v = W.unit(np.cross(UP, o) + UP * 0.22 * (-1) ** (k + i))
            f.plate(c + o * r + UP * y, W.unit(o - UP * 0.3 * (1 - q)), v, (6.8, 4.4, 18.6), "weave", root=(i == rows - 1 and k == 0))
    for x, z, held in stems[:3]:                                   # bound to the stems
        for i in range(3):
            for k in range(6):
                o = turn(TAU * k / 6)
                f.plate(c + RIGHT * x * 1.02 + NEAR * z * 1.02 + o * 6.6 + UP * (6.0 - 15.0 * i), o, np.cross(UP, o), (4.4, 2.6, 7.6), "lashing")
    for k in range(10):                                          # loose ends
        a = k * W.GOLDEN
        o = turn(a)
        f.plate(c + o * 42.0 - UP * (30.0 - 5.0 * (k % 4)), o, W.unit(-UP + o * 0.7), (2.6, 2.4, 20.0), "straw")
    bird(f, RIGHT * 92.0 + UP * 34.0 - NEAR * 8.0, UP * 0.75 - RIGHT * 0.66, 1.15)
    for e in (0.0, 9.0):
        f.plate(RIGHT * 84.0 + UP * (24.0 + e) - NEAR * 18.0, NEAR, RIGHT, (3.0, 3.0, 12.0), "leg")
    return f.finish(32.0, heart=ROOM)


SPECIES = {
    "SwallowNest": (swallow_nest, "a half cup of mud under a ledge with four chicks gaping over the rim and a fork-tailed parent beside it",
        "Six thousand miles, to this ledge. Each element is its own plant."),
    "FunnelWeb": (funnel_web, "a wide sheet of silk between grass blades drawn down into a round tunnel, with the spider at the lip",
        "She felt you land. Each element is its own plant."),
    "ReedNest": (reed_nest, "a deep woven cup slung between three reeds, with a small bird clinging to the stem beside it",
        "It has never touched the ground. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
