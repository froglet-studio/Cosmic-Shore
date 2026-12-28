#!/usr/bin/env python3
"""A penguin coming home, a giraffe drinking, a heron fishing."""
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


def out_of_the_sea():
    """How a penguin gets home, in four pictures from left to right: swimming up under the water, shooting out through the surface with a crown of spray, sailing over with its flippers out, and standing on the ice."""
    f = Figure()
    W0, ICE = -34.0, 6.0

    def penguin(cx, cy, turn, k=1.0, stand=False, flap=0.6):
        d = at(math.cos(turn), math.sin(turn))                           # which way the head is
        back = at(-math.sin(turn), math.cos(turn)) * (1.0 if not stand else 1.0)
        c = at(cx, cy)
        body(f, [c + d * q * k + (at(1.5, 0.0) * math.sin((q + 22.0) / 14.0) if stand else 0.0) for q in (-22.0, -15.0, -7.0, 1.0, 9.0, 15.0)], [3.6 * k, 8.4 * k, 10.6 * k, 10.4 * k, 8.0 * k, 5.6 * k], [3.4 * k, 8.0 * k, 9.6 * k, 9.4 * k, 7.4 * k, 5.4 * k], 6, 9, "body", thick=2.8)
        look = RIGHT if stand else d
        h = c + d * 21.0 * k + (at(1.5, 0.0) if stand else 0.0)
        lift = W.unit(np.cross(look, NEAR))
        for g in (-1.0, 1.0):
            f.plate(h + NEAR * g * 7.4 * k + look * 2.0 + lift * 1.5, W.unit(NEAR * g), look, (3.0, 2.4, 3.0), "eye")
        for e, w in ((-4.6, 9.0), (0.0, 12.0), (4.6, 9.0)):
            for g in (-1.0, 1.0):
                f.plate(h + look * e * k + NEAR * g * 3.4 * k, W.unit(NEAR * g), look, (w * k, 3.6, 4.4 * k), "head")
        for i in range(2):
            f.plate(h + look * (8.6 + 3.8 * i) * k - lift * (0.5 + 0.3 * i * i), NEAR, W.unit(look - lift * 0.12 * i), ((5.2 - 2.2 * i) * k, 4.2 - 1.2 * i, 3.8 * k), "bill")
        for g in (-1.0, 1.0):                                            # the flippers, long and stiff
            root = c + d * 9.0 * k + NEAR * g * 11.0 * k + back * (5.0 * g if not stand else 7.0) * k
            v = W.unit(-d * 1.0 + NEAR * g * flap + (back * 1.1 * g if not stand else back * 0.75))
            s = W.unit(np.cross(v, NEAR * g + d * 0.3))
            for i in range(5):
                f.plate(root + v * (3.0 + 4.8 * i) * k, W.unit(np.cross(v, s)), v, ((6.6 - 0.7 * i) * k, 2.4, 4.5 * k), "flipper")
        for g in (-1.0, 1.0):
            if stand:
                f.plate(c + d * -25.0 * k + at(3.0, 0.0, 5.0 * g), UP, RIGHT, (6.0 * k, 3.0, 10.0 * k), "foot")
            else:
                f.plate(c - d * 26.5 * k + NEAR * 3.4 * g, NEAR, d, (3.4, 2.6, 7.6 * k), "foot")
    penguin(-70.0, -62.0, 0.42, 0.95)
    penguin(-36.0, -8.0, 1.12, 0.95)
    penguin(12.0, 46.0, 0.10, 0.95)
    penguin(70.0, ICE + 28.0, math.pi / 2, 1.05, True, 0.25)
    for r, m, L in ((13.0, 13, 11.0), (20.0, 15, 6.0)):                  # the crown of spray
        for i in range(m):
            a = TAU * i / m
            o = at(math.cos(a), 0.0, math.sin(a) * 0.8)
            v = W.unit(UP + o * 0.55)
            f.plate(at(-44.0, W0 + 2.0) + o * r + v * L / 2, W.unit(o - UP * 0.5), v, (4.0, 2.2, L), "spray")
    n = 17                                                               # the sea
    for i in range(n):
        x = -97.0 + 124.0 * (i + 0.5) / n
        for g in range(4):
            z = 21.0 - 14.0 * g
            if math.hypot(x + 44.0, z) < 9.0:
                continue
            f.plate(at(x, W0 + 1.2 * math.sin(1.0 * i + 0.9 * g), z), UP, RIGHT, (12.4, 3.4, 124.0 / n * 0.93), "sea")
    for i in range(9):                                                   # the ice: a flat top and a sheer broken face
        x = 36.0 + 7.4 * i
        for g in range(4):
            f.plate(at(x, ICE - 2.0, 18.0 - 12.0 * g), UP, RIGHT, (10.8, 4.4, 6.9), "ice")
        y, j = ICE - 5.6, 0
        while y > -74.0:
            hh = min(9.0 + 7.0 * abs(math.sin(2.7 * i + 1.9 * j)), y + 79.0)
            f.plate(at(x, y - hh / 2, 17.0 + 3.0 * math.sin(3.1 * i + 2.0 * j)), W.unit(NEAR + RIGHT * 0.25 * math.sin(2.0 * i + j)), UP, (6.7, 5.4, hh * 0.93), "ice")
            y -= hh
            j += 1
    for g in range(3):
        for j in range(6):
            f.plate(at(32.0 - 1.4 * j, ICE - 11.0 - 13.0 * j, 8.0 - 12.0 * g), RIGHT, UP, (10.8, 4.4, 12.0), "ice")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def a_long_way_down():
    """How a giraffe drinks, in three pictures from left to right: standing tall beside the water, its front legs set wide apart and its neck half down, and its muzzle at the water with its back sloping up behind."""
    f = Figure()
    B = -66.0

    def giraffe(x, chest, knees, neck, look, k=1.0):
        """x, B: under the rump; chest: height of the shoulders; knees: how wide the front legs are set; neck: where the head is, from the shoulders."""
        rump, sh = at(x, B + 44.0 * k), at(x + 25.0 * k, B + chest * k)
        ax = W.unit(sh - rump)
        L = float(np.linalg.norm(sh - rump))
        body(f, [rump - ax * 5.0 * k, rump + ax * L * 0.18, rump + ax * L * 0.5, rump + ax * L * 0.82, sh + ax * 4.0 * k], [4.4 * k, 8.0 * k, 9.4 * k, 9.6 * k, 5.6 * k], [4.0 * k, 6.6 * k, 7.6 * k, 7.4 * k, 4.4 * k], 6, 8, "body", thick=2.8)
        for g in (-1.0, 1.0):
            for hip, foot, bend in ((rump + ax * 1.0, at(x - 1.0 + 3.0 * g, B + 4.0, 5.0 * g), -2.5), (sh - ax * 2.0, at(x + (24.0 + 3.0 * g + knees * g) * k, B + 4.0, (5.0 + 0.5 * knees) * g), 1.5)):
                a = hip + NEAR * 4.6 * g - UP * 5.0 * k
                mid = (a + foot) / 2 + RIGHT * bend
                bar(f, a, mid, 5.0 * k, 4.6, "leg", 5.6)
                bar(f, mid, foot, 3.6 * k, 3.8, "leg", 5.6)
                f.plate(foot + at(1.0, -1.6), UP, RIGHT, (4.6, 3.4, 6.0), "hoof")
        head = sh + at(*neck) * k
        base = sh + UP * 2.0 * k
        n = 9
        d = W.unit(head - base)
        s = W.unit(np.cross(d, NEAR))
        LL = float(np.linalg.norm(head - base))
        for i in range(n):                                               # the neck, patched, with a short mane
            q = (i + 0.5) / n
            w = (9.4 - 4.6 * q) * k
            for z in (-1.0, 1.0):
                for e in (-1.0, 1.0):
                    f.plate(base + d * LL * q + s * e * w / 4 + NEAR * z * 3.0, NEAR * z, d, (w / 2 * 0.90, 2.8, LL / n * 0.90), "neck")
            f.plate(base + d * LL * q + s * (w / 2 + 2.0) * (1.0 if d @ RIGHT > 0 or True else -1.0), NEAR, d, (2.6, 2.0, LL / n * 0.80), "mane")
        m = W.unit(at(*look))
        u = W.unit(np.cross(m, NEAR))
        for i, w in enumerate((8.4, 7.4, 5.6, 4.6)):
            for z in (-1.0, 1.0):
                f.plate(head + m * (4.0 * i - 2.4) * k, W.unit(NEAR * z), m, (w * k, 3.0, 4.4 * k), "head") if z > 0 else f.plate(head + m * (4.0 * i - 2.4) * k - NEAR * 4.0, NEAR, m, (w * k, 3.0, 4.4 * k), "head")
        for g in (-1.0, 1.0):                                            # ears and the two knobbed horns
            f.plate(head - m * 4.8 * k + u * 5.4 * k + NEAR * 4.0 * g, NEAR, W.unit(u + NEAR * 0.3 * g), (2.4, 2.4, 6.0 * k), "horn")
            f.plate(head - m * 4.8 * k + u * 9.8 * k + NEAR * 4.4 * g, NEAR, W.unit(u), (3.8, 3.4, 3.0), "horn")
            f.plate(head - m * 7.0 * k + u * 1.6 * k + NEAR * 6.0 * g, NEAR, W.unit(-m + NEAR * 0.8 * g), (3.4, 2.0, 7.0 * k), "ear")
        t = rump - ax * 7.0 * k
        bar(f, t, t + at(-3.0, -17.0) * k, 2.2, 2.2, "tail", 5.6)
        f.plate(t + at(-3.6, -21.0) * k, NEAR, UP, (4.4, 3.4, 6.6), "tail")
    for q, m in ((5.0, 6), (12.0, 12), (19.0, 18)):                          # rings going out from its lips
        for i in range(m):
            a = TAU * i / m
            f.plate(at(88.0 + q * math.cos(a) * 0.62, B + 5.0, 0.9 * q * math.sin(a)), UP, W.unit(at(-0.62 * math.sin(a), 0.0, 0.9 * math.cos(a))), (2.6, 2.0, 4.8), "ring")
    giraffe(-88.0, 53.0, 0.0, (15.0, 54.0), (1.0, -0.35))
    giraffe(-21.0, 49.0, 7.0, (36.0, 35.0), (1.0, -0.75))
    giraffe(34.0, 44.0, 12.0, (36.0, -31.0), (0.70, -1.0))
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            f.plate(at(x, B + 0.8 * math.sin(1.3 * i + 0.8 * g), 20.0 - 13.4 * g), UP, RIGHT, (12.0, 3.8, 194.0 / n * 0.93), "ground")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def stood_so_still():
    """How a heron fishes, in three pictures from left to right: waiting in the water with its neck in an S, its neck shot straight down with the bill in the water, and upright again with a fish held across its bill."""
    f = Figure()
    B = -70.0

    def heron(x, lean, neck, look, fish=False):
        c = at(x, B + 46.0)
        d = W.unit(at(math.cos(lean), math.sin(lean)))
        u = W.unit(np.cross(d, NEAR))
        body(f, [c - d * 17.0, c - d * 10.0, c - d * 2.0, c + d * 6.0, c + d * 12.0], [2.2, 6.2, 8.4, 7.6, 3.8], [2.0, 5.4, 7.0, 6.4, 3.4], 5, 8, "body", thick=2.8)
        for i in range(4):                                               # the folded wing's long ends and the tail
            for g in (-1.0, 1.0):
                f.plate(c - d * (9.0 + 4.6 * i) + u * (2.0 - 1.0 * i) + NEAR * g * (6.4 - 1.4 * i), W.unit(NEAR * g + u * 0.4), W.unit(-d - u * 0.15), (6.4 - 0.9 * i, 2.4, 7.4), "wing")
        for g in (-1.0, 1.0):
            hip = c - u * 6.0 + NEAR * 3.4 * g + RIGHT * 2.0 * g
            knee = at(x + 5.0 * g - 1.0, B + 20.0, 3.8 * g)
            bar(f, hip, knee, 3.0, 2.8, "leg", 5.4)
            bar(f, knee, at(x + 6.0 * g + 1.0, B + 2.6, 4.0 * g), 2.4, 2.4, "leg", 5.4)
            for r in (6.0,):                                             # a ring where it goes in
                for i in range(7):
                    a = TAU * i / 7
                    f.plate(at(x + 6.0 * g + 1.0 + r * math.cos(a), B + 3.6, 4.0 * g + 0.8 * r * math.sin(a)), UP, W.unit(at(-math.sin(a), 0.0, math.cos(a))), (2.2, 1.8, 4.6), "ring")
        pts = [c + d * 11.0 + at(px, py) for px, py in neck]
        for i in range(len(pts) - 1):
            q = pts[i + 1] - pts[i]
            w = 5.4 - 0.35 * i
            f.plate((pts[i] + pts[i + 1]) / 2, NEAR, W.unit(q), (w, w, float(np.linalg.norm(q)) * 0.93), "neck")
        h, m = pts[-1], W.unit(at(*look))
        v = W.unit(np.cross(m, NEAR))
        for g in (-1.0, 1.0):
            f.plate(h + m * 4.6 + NEAR * 2.4 * g, NEAR * g, m, (8.6, 3.4, 10.0), "head")
        f.plate(h - m * 7.0 + v * 2.0, NEAR, W.unit(-m + v * 0.05), (2.0, 1.8, 11.0), "plume")
        for i in range(4):                                               # the dagger
            f.plate(h + m * (11.6 + 4.6 * i), NEAR, m, (4.2 - 0.8 * i, 3.2 - 0.5 * i, 4.4), "bill")
        if fish:
            q, w_ = h + m * 23.0, W.unit(v + m * 0.55)
            for i, w in enumerate((8.6, 3.0, 6.4, 8.8, 9.0, 6.6, 3.4)):    # tail up, head down
                f.plate(q + w_ * (13.0 - 4.2 * i) + NEAR * 3.8, NEAR, w_, (w, 4.0, 3.9), "fish")
    heron(-70.0, 0.55, ((0, 0), (5.0, 3.0), (8.0, 9.0), (4.0, 14.5), (-2.0, 19.0), (-4.0, 26.0), (0.0, 32.0), (6.0, 34.0)), (1.0, -0.12))
    heron(-8.0, -0.12, ((0, 0), (5.0, -3.6), (10.0, -8.0), (15.0, -13.0), (19.4, -18.4), (23.4, -24.4)), (0.50, -1.0))
    heron(56.0, 0.60, ((0, 0), (4.6, 4.6), (7.4, 11.0), (6.4, 18.0), (4.0, 25.0), (3.4, 32.0), (6.4, 38.0)), (1.0, 0.18), True)
    n = 27
    for i in range(n):
        x = -97.0 + 194.0 * (i + 0.5) / n
        for g in range(4):
            f.plate(at(x, B + 1.0 * math.sin(1.1 * i + 0.9 * g), 18.0 - 12.0 * g), UP, RIGHT, (10.6, 3.6, 194.0 / n * 0.93), "water")
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OutOfTheSea": (out_of_the_sea, "A penguin coming home in four pictures: swimming up, bursting out in a crown of spray, sailing over, and standing on the ice.", "It cannot fly, except for this. Each element is its own plant."),
    "ALongWayDown": (a_long_way_down, "A giraffe drinking in three pictures: standing tall, front legs set wide with its neck half down, and its muzzle at the water.", "It has the longest neck there is, and the ground is still too far. Each element is its own plant."),
    "StoodSoStill": (stood_so_still, "A heron fishing in three pictures: waiting with its neck in an S, its neck shot down into the water, and upright with a fish across its bill.", "Everybody thought it was a stick. That was the plan. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
