#!/usr/bin/env python3
"""Hard bargains: a snake and an egg, a gecko and its tail."""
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


def arrow(f, a, b, part, w=2.6):
    """A line of tiles with two barbs at its far end."""
    bar(f, a, b, w, 2.4, part, 5.4)
    d = W.unit(b - a)
    s = W.unit(np.cross(NEAR, d))
    for g in (-1.0, 1.0):
        v = W.unit(-d + s * 0.8 * g)
        f.plate(b + d * 4.4 + v * 6.4, NEAR, v, (w, 2.4, 9.6), part)


def looks_impossible():
    """How an egg-eating snake eats an egg, in three pictures from the top down: the small head nosing an egg far wider than itself, the jaws stretched right over it with the skin of the neck pulled thin, and the egg a great lump in the neck, with a crushed shell already lying on the ground."""
    f = Figure()

    def snake(pts, r0, r1, part="snake", lump=None):
        """A body along pts, r0 thick at the neck and r1 in the middle; lump = (where, how long, how big)."""
        P_ = [np.array(p, float) for p in pts]
        line = []
        for i in range(len(P_) - 1):
            a, b, c, d = P_[max(i - 1, 0)], P_[i], P_[i + 1], P_[min(i + 2, len(P_) - 1)]
            for j in range(12):
                q = j / 12
                line.append(0.5 * (2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q ** 3))
        line.append(P_[-1])
        L = np.concatenate([[0.0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(line, line[1:])])])
        n = round(L[-1] / 5.6)
        for i in range(n):
            u = L[-1] * (i + 0.5) / n
            k = min(int(np.searchsorted(L, u)), len(line) - 1)
            a, b = line[k - 1], line[k]
            p = a + (b - a) * ((u - L[k - 1]) / max(1e-6, L[k] - L[k - 1]))
            d = W.unit(b - a)
            q = u / L[-1]
            r = r0 + (r1 - r0) * math.sin(math.pi * min(1.0, q * 1.1) ** 0.8) if q < 0.9 else r0 * (1.0 - q) / 0.1 + 1.2
            if lump:
                w, l, big = lump
                r = max(r, big * math.sqrt(max(0.0, 1.0 - ((u - w) / l) ** 2)))
            s = W.unit(np.cross(d, NEAR))
            m = max(4, round(TAU * r / 5.8))
            for j in range(m):
                t = TAU * (j + 0.5 * (i % 2)) / m
                o = s * math.cos(t) + NEAR * math.sin(t)
                f.plate(p + o * r, o, d, (TAU * r / m * 0.9, 2.2, 5.1), part)

    def egg(x, y, a, b, part="egg", skip=None):
        shell(f, at(x, y), RIGHT, UP, NEAR, a, b, b, max(5, round(math.pi * a / 6.4)), max(8, round(TAU * b / 6.4)), part, thick=2.4, **({"skip": skip} if skip else {}))

    def head(c, d, k=1.0):
        """A small blunt head, mouth shut, looking along d."""
        u = W.unit(np.cross(NEAR, d))
        u = u if float(u @ UP) > 0 else -u
        for g in (-1.0, 1.0):
            orb(f, *[float((c + d * 3.6 * k + u * 1.6 + NEAR * g * 5.0 * k) @ e) for e in (RIGHT, UP, NEAR)], 1.9, "eye", 1.6)
        body(f, [c - d * 4, c + d * 1, c + d * 6 * k, c + d * 10.5 * k], [4.4 * k, 5.8 * k, 5.0 * k, 2.4 * k], [4.4 * k, 6.0 * k, 5.2 * k, 2.6 * k], 4, 9, "head", thick=2.0)
        for g in (-1.0, 1.0):
            t = W.unit(d + u * 0.35 * g)
            f.plate(c + d * 13.0 * k + t * 3.4, NEAR, t, (1.3, 1.3, 6.0), "tongue")
    # one: nose to nose with it
    Y = 50.0
    snake([at(28, Y + 2), at(16, Y - 7), at(-4, Y - 9), at(-24, Y - 4), at(-44, Y - 9), at(-66, Y - 6), at(-86, Y - 9), at(-96, Y - 8)], 4.2, 6.4)
    head(at(33, Y + 3), RIGHT)
    egg(68, Y + 3, 18.0, 14.0)
    # two: right over it
    Y = -4.0
    c = at(40, Y + 4)
    egg(40, Y + 4, 18.0, 14.0, skip=lambda p: float(p @ RIGHT) < 42.0)
    for i in range(4):                                           # the lips and the skin, stretched round the near half
        q = (i + 0.5) / 4
        x = 44.0 - 24.0 * q
        r = 17.4 * math.sqrt(max(0.05, 1.0 - ((x - 42.0) / 27.0) ** 2))
        m = max(8, round(TAU * r / 6.2))
        for j in range(m):
            t = TAU * (j + 0.5 * (i % 2)) / m
            o = UP * math.cos(t) + NEAR * math.sin(t)
            f.plate(at(x, Y + 4) + o * r, W.unit(o - RIGHT * 0.5 * q), RIGHT, (TAU * r / m * (0.94 if i == 0 else 0.62), 2.6 if i else 4.0, 5.4), "lip" if i == 0 else "skin")
    for g in (-1.0, 1.0):
        orb(f, 36.0, Y + 17.0, g * 13.0, 2.6, "eye", 1.6)
    snake([at(18, Y + 4), at(8, Y - 2), at(-10, Y - 8), at(-28, Y - 4), at(-48, Y - 9), at(-68, Y - 5), at(-86, Y - 9), at(-96, Y - 8)], 5.6, 6.4)
    # three: a lump, and the shell
    Y = -58.0
    snake([at(50, Y + 4), at(36, Y + 2), at(14, Y + 0), at(-8, Y - 6), at(-28, Y - 3), at(-48, Y - 9), at(-68, Y - 5), at(-86, Y - 9), at(-96, Y - 8)], 4.4, 6.4, lump=(34.0, 20.0, 14.0))
    head(at(55, Y + 5), W.unit(at(1.0, 0.1)))
    for i in range(9):                                           # the shell, crushed flat
        a = TAU * i / 9
        r = 4.0 + 5.0 * (i % 3) / 2
        f.plate(at(84 + r * math.cos(a), Y - 10 + 1.8 * (i % 3), 0.9 * r * math.sin(a)), W.unit(at(0.7 * math.cos(2.3 * i), 1.0, 0.7 * math.sin(1.7 * i))), W.unit(at(1.0, 0.2 * math.sin(i), 0.4)), (6.0, 2.0, 6.6), "shards")
    for Y in (50.0, -4.0, -58.0):
        ground(f, -98.0, 98.0, Y - 18.6, rows=3, deep=18.0, wave=0.6)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def pays_with_its_tail():
    """How a gecko gets away, in four pictures side by side, seen from above: a whole one with its long tail, the same one running with the tail left behind it, curled and still jumping, one with a short round stump, and one with a new tail, shorter and fatter and smooth."""
    f = Figure()

    def gecko(cx, cy, tail, stride):
        c = at(cx, cy)
        for g in (-1.0, 1.0):
            orb(f, cx + 8.0 * g, cy + 36.0, 4.0, 3.2, "eye", 1.6)
        body(f, [at(cx, cy + 51), at(cx, cy + 46), at(cx, cy + 40), at(cx, cy + 33), at(cx, cy + 26)], [1.8, 4.6, 7.2, 8.6, 3.6], [1.8, 3.8, 5.0, 5.4, 3.4], 5, 9, "head", thick=2.2)
        bend = 2.0 * stride
        body(f, [at(cx, cy + 25), at(cx + bend, cy + 17), at(cx + bend, cy + 6), at(cx, cy - 6), at(cx, cy - 13)], [3.6, 7.8, 8.8, 6.6, 4.2], [3.4, 5.6, 6.0, 5.0, 4.0], 7, 10, "body", thick=2.2)
        for i in range(4):                                       # a row of studs down the back
            f.plate(at(cx + bend * 0.8, cy + 20 - 8 * i, 9.4), NEAR, UP, (2.6, 2.6, 3.2), "stud")
        for y, fore in ((20.0, 1.0), (-6.0, -1.0)):
            for g in (-1.0, 1.0):
                sw = stride * g * fore
                a = at(cx + 7.5 * g, cy + y)
                b = a + at(9.5 * g, 4.0 * fore + 7.0 * sw)
                e = b + at(4.0 * g, 6.0 * fore + 4.0 * sw)
                bar(f, a, b, 3.8, 3.4, "leg", 5.4)
                bar(f, b, e, 3.2, 3.0, "leg", 5.4)
                for j in range(5):
                    h = math.atan2(6.0 * fore + 4.0 * sw, 4.0 * g) + 0.52 * (j - 2)
                    d = at(math.cos(h), math.sin(h))
                    f.plate(e + d * 3.4, NEAR, d, (1.5, 1.6, 4.4), "toe")
                    f.plate(e + d * 7.2, NEAR, d, (2.7, 1.8, 2.7), "toe")
        T = cy - 13.0
        if tail == "whole":
            pts = [at(cx + 6.0 * math.sin(0.55 * i) * min(1.0, i / 4), T - 4.6 * i) for i in range(13)]
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                w = 3.9 * (1.0 - i / 13) + 0.9
                for g in (-1.0, 1.0):
                    d = W.unit(b - a)
                    s = at(float(d @ UP), -float(d @ RIGHT))
                    f.plate((a + b) / 2 + s * g * w * 0.5, W.unit(NEAR + s * g * 0.4), d, (w * 0.94, w * 1.3 + 1.0, 4.2), "tail")
        elif tail == "stump":
            orb(f, cx, T - 3.6, 0.0, 4.4, "tail", 2.2)
        elif tail == "new":
            body(f, [at(cx, T), at(cx - 1.0, T - 7), at(cx - 3.0, T - 16), at(cx - 6.0, T - 25), at(cx - 9.0, T - 31)], [4.0, 6.6, 6.2, 3.6, 1.6], [3.8, 5.6, 5.2, 3.2, 1.6], 6, 9, "new tail", thick=2.2)
    gecko(-74.0, 14.0, "whole", 0.35)
    gecko(-26.0, 40.0, None, 1.0)
    for i in range(11):                                          # the tail it left, still curling
        a0, a1 = i / 11, (i + 1) / 11
        p = lambda q: at(-24.0 + 15.0 * math.sin(7.4 * q) * (0.25 + 0.75 * q), -18.0 - 44.0 * q)
        w = 4.4 * (1.0 - i / 11) + 1.2
        d = W.unit(p(a1) - p(a0))
        s = at(float(d @ UP), -float(d @ RIGHT))
        for g in (-1.0, 1.0):
            f.plate((p(a0) + p(a1)) / 2 + s * g * w * 0.5, W.unit(NEAR + s * g * 0.4), d, (w * 0.94, w * 1.3 + 1.0, 5.4), "left tail")
    for y, g in ((-26.0, -1.0), (-34.0, 1.0), (-50.0, -1.0), (-58.0, 1.0)):   # it jumps
        for k in (0, 1):
            f.plate(at(-24.0 + g * (21.0 + 5.0 * k), y), NEAR, at(0.25 * g, 1.0), (1.8, 1.8, 7.4 - 2.0 * k), "jump")
    gecko(22.0, 14.0, "stump", 0.35)
    gecko(80.0, 14.0, "new", 0.35)
    lit(f, clear=11.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LooksImpossible": (looks_impossible, "How an egg-eating snake eats an egg in three pictures: nosing it, jaws stretched over it, a lump in the neck beside a crushed shell", "It did not measure first. Each element is its own plant."),
    "PaysWithItsTail": (pays_with_its_tail, "How a gecko gets away in four pictures from above: whole, running from its own curled tail, a round stump, a new fat tail", "The bill came, and it left the exact amount on the table. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
