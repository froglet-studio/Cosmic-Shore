#!/usr/bin/env python3
"""Lessons on a wall: how a cell divides in two and in four, turned or folded evenness, atoms joined or split."""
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


def rim(f, pts, part, deep=9.0, thick=3.0, step=7.0):
    """A closed wall round a list of (x, y)."""
    way = [0.0]
    pts = [at(*p) for p in pts]
    for p, q in zip(pts, pts[1:] + pts[:1]):
        way.append(way[-1] + float(np.linalg.norm(q - p)))
    n = round(way[-1] / step)
    for i in range(n):
        u = (i + 0.5) / n * way[-1]
        j = max(k for k in range(len(pts)) if way[k] <= u)
        p, q = pts[j], pts[(j + 1) % len(pts)]
        t = W.unit(q - p)
        for z in (-0.5, 0.5):
            f.plate(p + (q - p) * (u - way[j]) / max(1e-6, way[j + 1] - way[j]) + NEAR * z * deep, W.unit(np.cross(t, NEAR)), t, (deep * 0.92, thick, way[-1] / n * 0.93), part)


def rod(f, a, b, w, part):
    n = max(1, round(float(np.linalg.norm(b - a)) / 6.0))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, w, float(np.linalg.norm(d)) * 0.93), part)


def cross(f, x, y, L, a, part, w=4.2):
    """A doubled chromosome: two bent arms side by side that touch at the waist."""
    d, e = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    c = at(x, y)
    for s in (-1.0, 1.0):
        for g in (-1.0, 1.0):
            rod(f, c + e * s * 0.58 * w + d * g * 1.0, c + e * s * (0.58 * w + 0.30 * L) + d * g * L, w, part)


def single(f, x, y, L, a, part, w=4.2, bend=0.0):
    """One arm of it by itself, bent at the waist toward where it is being pulled."""
    d, e = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
    c = at(x, y)
    for g in (-1.0, 1.0):
        rod(f, c, c + d * g * L - e * bend * L, w, part)


def oval(cx, cy, a, b, n=60):
    return [(cx + a * math.cos(TAU * i / n), cy + b * math.sin(TAU * i / n)) for i in range(n)]


def two_or_four():
    """The two ways a cell divides, side by side and read from the top down: left, one cell with two crosses in it becomes a cell drawn in at the waist with the crosses lined up on a spindle, and then two cells with as many threads each as the first had, right, one cell becomes two and those two become four, each with half."""
    f = Figure()

    def arrow(x, y, x1, y1):
        a, b = at(x, y), at(x1, y1)
        d = W.unit(b - a)
        e = W.unit(np.cross(NEAR, d))
        rod(f, a, b - d * 1.0, 2.6, "arrow")
        for s in (-1.0, 1.0):
            rod(f, b + d * 2.0 + e * s * 1.2, b - d * 4.0 + e * s * 6.4, 2.4, "arrow")
    # once: two
    ox = -60.0
    rim(f, oval(ox, 74.0, 25.0, 23.0), "cell")
    cross(f, ox - 9.0, 76.0, 10.0, 1.35, "long")
    cross(f, ox + 9.5, 73.0, 7.0, 1.75, "short", 3.8)
    arrow(ox, 46.0, ox, 34.0)
    rim(f, oval(ox, 2.0, 34.0, 25.0), "cell")                    # lined up between two poles
    for y, L, w in ((10.5, 6.6, 4.0), (-7.5, 5.4, 3.8)):
        cross(f, ox, y, L, math.pi / 2.0, "long" if y > 0 else "short", w)
    for s in (-1.0, 1.0):
        for y in (-9.0, 2.0, 12.0):
            rod(f, at(ox + s * 27.0, 2.0), at(ox + s * 7.6, y), 1.5, "thread")
    for s in (-1.0, 1.0):
        arrow(ox + s * 12.0, -28.0, ox + s * 19.0, -42.0)
        rim(f, oval(ox + s * 23.5, -69.0, 20.5, 20.5), "cell")
        single(f, ox + s * 23.5 - 6.0, -69.0, 9.5, 1.45, "long")
        single(f, ox + s * 23.5 + 6.5, -69.0, 6.5, 1.70, "short", 3.8)
    # twice: four
    ox = 60.0
    rim(f, oval(ox, 74.0, 25.0, 23.0), "cell")
    cross(f, ox - 9.0, 76.0, 10.0, 1.35, "long")
    cross(f, ox + 9.5, 75.0, 10.0, 1.75, "long")
    for s in (-1.0, 1.0):
        arrow(ox + s * 10.0, 47.0, ox + s * 18.0, 32.0)
        rim(f, oval(ox + s * 27.0, 6.0, 20.5, 20.5), "cell")
        cross(f, ox + s * 27.0, 6.0, 10.0, math.pi / 2.0 - 0.15 * s, "long")
        for g in (-1.0, 1.0):
            arrow(ox + s * 27.0 + g * 5.0, -19.0, ox + s * 27.0 + g * 10.0, -34.0)
            rim(f, oval(ox + s * 27.0 + g * 12.8, -58.0 - 0.0, 11.4, 17.0), "cell", 8.0, 2.8, 6.4)
            single(f, ox + s * 27.0 + g * 12.8, -58.0, 9.0, math.pi / 2.0 + 0.12 * g, "long")
    lit(f, clear=18.0, far=170.0)
    return f.finish(38.0, heart=8.0)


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
        return s and near > 4.4, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (4.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for j in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def turn_or_fold():
    """The two ways an animal can be even: left, a starfish, which can be cut through the middle along any of five lines and comes out the same, right, a butterfly, which has only the one line, down its back, with a left wing and a right wing to match."""
    f = Figure()
    # five lines
    c = at(-56.0, 0.0)
    for k in range(5):
        a = math.pi / 2.0 + TAU * k / 5
        d, e = at(math.cos(a), math.sin(a)), at(-math.sin(a), math.cos(a))
        for i in range(8):
            r = 7.0 + 5.8 * i
            w = 13.0 - 1.15 * i
            h = 9.0 - 0.8 * i
            for s in (-1.0, 1.0):                                # a roof with a ridge
                f.plate(c + d * r + e * s * w * 0.52 + NEAR * h * 0.6, W.unit(NEAR + e * s * 0.62), d, (w * 1.02, 3.0, 5.3), "arm")
                f.plate(c + d * r + e * s * w * 0.52 - NEAR * 3.0, NEAR, d, (w * 0.98, 2.4, 5.3), "arm")
            f.plate(c + d * r + NEAR * (h * 1.05 + 1.6), NEAR, d, (3.0, 3.0, 3.2), "bead")
        for i in range(3):                                       # the lines go on past the tips
            f.plate(c + d * (57.5 + 8.4 * i), NEAR, d, (1.8, 1.8, 5.2), "line")
        for i in range(5):                                       # and out between the arms
            g = W.unit(-d)
            f.plate(c + g * (28.0 + 8.4 * i), NEAR, g, (1.8, 1.8, 5.2), "line")
    # one line
    ox = 57.6                                                    # nine tiles out, so that the two wings match tile for tile
    FORE = [(4.0, 8.0), (14.0, 22.0), (30.0, 38.0), (46.0, 47.0), (52.0, 44.0), (51.0, 32.0), (46.0, 18.0), (40.0, 6.0), (22.0, 0.0), (5.0, -2.0)]
    HIND = [(5.0, -5.0), (20.0, -4.0), (36.0, -3.0), (41.0, -14.0), (38.0, -28.0), (28.0, -38.0), (20.0, -42.0), (13.0, -32.0), (6.0, -16.0)]
    for s in (-1.0, 1.0):
        for side, holes, part in ((FORE, ((38.0, 31.0, 5.8),), "fore"), (HIND, ((26.0, -20.0, 5.4),), "hind")):
            pts = [(s * x, y) for x, y in side]
            shape(f, pts if s > 0 else pts[::-1], ox, 0.0, 1.0, part, deep=6.0, step=6.4, holes=tuple((s * x, y, r) for x, y, r in holes))
        string(f, [at(ox + 1.5 * s, 19.0), at(ox + 5.0 * s, 34.0, 2.0), at(ox + 13.0 * s, 47.0, 4.0)], [1.8, 1.6, 1.6], 1.6, "feeler", step=5.2)
    body(f, [at(ox, 18.0), at(ox, 12.0), at(ox, 0.0), at(ox, -16.0), at(ox, -30.0)], [2.6, 4.0, 3.8, 3.2, 1.6], [2.6, 4.0, 3.8, 3.2, 1.6], 9, 7, "body", thick=2.0)
    for y in (50.0, 58.4, 66.8, -40.0, -48.4, -56.8, -65.2):
        f.plate(at(ox, y), NEAR, UP, (1.8, 1.8, 5.2), "line")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def join_or_split():
    """The two ways to let the fire out of an atom, side by side and read from the top down: left, two small hearts fall together, make one bigger, and throw one grain out, right, one grain strikes a great heart, which draws in at the waist and flies apart into two with three grains loose."""
    f = Figure()

    def grain(c, r, part):
        for x in (-1, 0, 1):
            for y in (-1, 0, 1):
                for z in (-1, 0, 1):
                    g = abs(x) + abs(y) + abs(z)
                    if g not in (1, 2) or (g == 2 and z < 0):
                        continue
                    n = W.unit(at(x, y, z))
                    d = W.unit(np.cross(n, UP)) if abs(y) != 1 else RIGHT if x == 0 else NEAR
                    f.plate(c + n * (r - 0.8), n, d, (0.80 * r if g == 1 else 0.58 * r, 1.6, 0.80 * r), part)

    def heart(cx, cy, spots, part, r=7.6):
        for x, y, z in spots:
            grain(at(cx + x, cy + y, z), r, part)

    def arrow(x, y, x1, y1):
        a, b = at(x, y), at(x1, y1)
        d = W.unit(b - a)
        e = W.unit(np.cross(NEAR, d))
        rod(f, a, b - d * 1.0, 2.6, "arrow")
        for s in (-1.0, 1.0):
            rod(f, b + d * 2.0 + e * s * 1.2, b - d * 4.0 + e * s * 6.4, 2.4, "arrow")
    S = 16.6
    ox = -56.0
    heart(ox - 30.0, 66.0, ((-0.5 * S, 0, 0), (0.5 * S, 0, 0)), "small")
    heart(ox + 30.0, 66.0, ((-0.5 * S, -0.3 * S, 0), (0.5 * S, -0.3 * S, 0), (0, 0.58 * S, 0)), "small")
    arrow(ox - 22.0, 48.0, ox - 11.0, 30.0)
    arrow(ox + 22.0, 46.0, ox + 11.0, 30.0)
    heart(ox, 2.0, ((-0.5 * S, 0.5 * S, 0), (0.5 * S, 0.5 * S, 0), (-0.5 * S, -0.5 * S, 0), (0.5 * S, -0.5 * S, 0)), "one")
    for k in range(10):                                          # the light it gives
        a = TAU * (k + 0.5) / 10
        d = at(math.cos(a), math.sin(a))
        if abs(math.sin(a)) > 0.93 or a > 5.0 and a < 5.7:
            continue
        for i in range(2):
            f.plate(at(ox, 2.0) + d * (26.0 + 7.0 * i), NEAR, d, (2.4, 2.2, 5.6), "ray")
    arrow(ox + 14.0, -22.0, ox + 24.0, -44.0)
    heart(ox + 31.0, -59.0, ((0, 0, 0),), "loose")
    # and apart
    ox = 56.0
    heart(ox, 84.0, ((0, 0, 0),), "loose")
    arrow(ox, 73.0, ox, 60.0)
    big = [(0, 0, 0)] + [(S * math.cos(TAU * k / 6), S * math.sin(TAU * k / 6), 0) for k in range(6)] + [(S * 0.58 * math.cos(TAU * (k + 0.75) / 3), S * 0.58 * math.sin(TAU * (k + 0.75) / 3), 0.82 * S) for k in range(3)]
    heart(ox, 28.0, big, "great")
    for s in (-1.0, 1.0):
        arrow(ox + s * 13.0, -2.0, ox + s * 21.0, -18.0)
        heart(ox + s * 31.0, -46.0, [(S * 0.5, -0.2 * S, 0), (-S * 0.5, -0.2 * S, 0), (0, 0.66 * S, 0), (0, -1.06 * S, 0)], "half")
    for x, y in ((0.0, -20.0), (-4.0, -80.0), (17.0, -86.0)):
        heart(ox + x, y, ((0, 0, 0),), "loose")
    lit(f, clear=18.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoOrFour": (two_or_four, "How a cell divides: once, into two alike, beside twice over, into four with half each", "One way makes more of you. The other way makes somebody else. Each element is its own plant."),
    "TurnOrFold": (turn_or_fold, "The two kinds of evenness: a starfish with its five lines and a butterfly with its one", "One can be folded five ways and the other only shut. Each element is its own plant."),
    "JoinOrSplit": (join_or_split, "Fusion and fission: two small nuclei falling together into one that shines, a great one struck and flying in two", "The sun does it by hugging. We do it by hitting. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
