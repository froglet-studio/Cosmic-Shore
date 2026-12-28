#!/usr/bin/env python3
"""A day and its turns: a sunflower after the sun, a cobra rising, a snail coming out."""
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


def faces_the_sun():
    """How a young sunflower follows the sun through one day, in three pictures from left to right: bent over to the left with the sun low on that side, straight up under the sun at noon, and bent over to the right with the sun going down."""
    f = Figure()
    B = -72.0

    def flower(x, lean):
        """lean: -1 looks to the left, 0 up, 1 to the right."""
        pts = []
        for i in range(12):
            q = i / 11
            pts.append(at(x + 19.0 * lean * q ** 2.6, B + 3.0 + (94.0 - 14.0 * abs(lean)) * q))
        for i in range(11):
            d = pts[i + 1] - pts[i]
            f.plate((pts[i] + pts[i + 1]) / 2, NEAR, W.unit(d), (4.6, 4.6, float(np.linalg.norm(d)) * 0.93), "stalk")
        for k, (i, s) in enumerate(((3, -1.0), (5, 1.0), (7, -1.0))):      # three leaves, each a heart
            p = pts[i]
            d = W.unit(at(s * 0.9, 0.45))
            n = W.unit(np.cross(d, NEAR))
            for j, w in enumerate((3.0, 9.0, 11.0, 7.5, 3.2)):
                f.plate(p + d * (5.5 + 4.6 * j) - UP * 0.25 * j * j, W.unit(NEAR + UP * 0.5), d, (w, 2.4, 4.3), "leaf")
        way = W.unit(at(1.05 * lean, 0.50 if lean else 0.9, 0.62))
        c = pts[-1] + way * 7.0
        u = W.unit(np.cross(way, NEAR))
        v = W.unit(np.cross(u, way))
        for r, m in ((2.6, 3), (7.6, 9), (12.4, 14)):                     # the seeds
            for i in range(m):
                a = TAU * (i + 0.5 * (m % 2)) / m
                o = u * math.cos(a) + v * math.sin(a)
                f.plate(c + o * r + way * (2.6 - 0.10 * r), way, W.unit(np.cross(way, o)), (4.4, 3.0, 4.6), "seed")
        for ring, (m, L, tip) in enumerate(((18, 13.0, 0.30), (18, 11.0, -0.10))):   # two rounds of petals
            for i in range(m):
                a = TAU * (i + 0.5 * ring) / m
                o = u * math.cos(a) + v * math.sin(a)
                d = W.unit(o + way * tip)
                f.plate(c + o * 15.6 + d * L / 2 - way * 2.8 * ring, W.unit(way - o * tip), d, (4.3, 1.9, L), "petal")
        for i in range(8):                                               # the green cup behind
            a = TAU * i / 8
            o = u * math.cos(a) + v * math.sin(a)
            f.plate(c + o * 6.0 - way * 3.8, W.unit(-way + o * 0.7), W.unit(np.cross(way, o)), (7.0, 2.4, 4.6), "cup")

    def sun(x, y, r=9.5):
        orb(f, x, y, 0.0, r, "sun", 3.0)
        for i in range(12):
            a = TAU * i / 12
            L = 11.0 if i % 2 else 7.0
            f.plate(at(x + (r + 4.0 + L / 2) * math.cos(a), y + (r + 4.0 + L / 2) * math.sin(a)), NEAR, at(math.cos(a), math.sin(a)), (3.4, 2.6, L), "ray")
    flower(-30.0, -1.0)
    flower(12.0, 0.0)
    flower(50.0, 1.0)
    sun(-80.0, 50.0)
    sun(12.0, 80.0)
    sun(92.0, 50.0)
    ground(f, -60.0, 84.0, B, rows=4, deep=24.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def rises_to_look():
    """How a cobra rears up, in three pictures from left to right: lying in a flat coil with its chin on top, its neck lifted out of the coil, and standing tall with its hood spread wide and its tongue out."""
    f = Figure()
    B = -62.0

    def snake(x, up, hood, k=1.0):
        for lay, (r, y) in enumerate(((23.0, 4.5), (20.5, 14.0), (13.0, 23.5))):   # the coil, three thick loops
            n = round(TAU * r / 8.4)
            for i in range(n):
                a = TAU * (i + 0.5 * lay) / n
                o = at(math.cos(a), 0.0, math.sin(a) * 0.8)
                t = W.unit(at(-math.sin(a), 0.0, math.cos(a) * 0.8))
                f.plate(at(x, B + y) + o * (r + 1.0), o, t, (7.4, 4.0, TAU * r / n * 0.90), "coil")
                f.plate(at(x, B + y + 2.6) + o * (r - 5.0), W.unit(UP - o * 0.2), t, (5.0, 2.8, TAU * (r - 5.0) / n * 0.86), "coil")
        for i in range(5):                                               # the tail end
            f.plate(at(x + 24.0 + 4.6 * i, B + 3.2 + 0.4 * i, 14.0 - 1.0 * i), UP, W.unit(at(1.0, 0.1, -0.2)), (5.2 - 0.9 * i, 3.4 - 0.4 * i, 4.4), "tail")
        top = B + 27.0
        n = max(1, round(up / 6.0))
        path = [at(x + 7.0 * math.sin(math.pi * min(1.0, i / max(1, n)) * 1.0) * (1.0 if up > 20 else 0.0), top + up * i / n, 3.0) for i in range(n + 1)]
        for i in range(n):
            c = (path[i] + path[i + 1]) / 2
            d = W.unit(path[i + 1] - path[i])
            q = (i + 0.5) / n
            w = 5.8 + hood * 17.0 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (q - 0.30) / 0.72)))) ** 0.8
            m = max(2, round(2.0 * w / 6.4))
            s = W.unit(np.cross(d, NEAR))
            for j in range(m):                                           # the belly's broad scales and the hood each side
                e = -w + 2.0 * w * (j + 0.5) / m
                f.plate(c + s * e + NEAR * (2.6 - 0.018 * e * e), W.unit(NEAR + s * e * 0.03), d, (2.0 * w / m * 0.92, 2.6, up / n * 0.92), "hood" if hood else "neck")
            f.plate(c - NEAR * 3.4, NEAR, d, (min(w, 5.0) * 1.7, 2.6, up / n * 0.92), "back")
        h = path[-1] + UP * 4.0                                          # the head, chin to you
        for g in (-1.0, 1.0):
            f.plate(h + at(5.4 * g, 4.0, 8.4), W.unit(NEAR + RIGHT * 0.5 * g), UP, (3.0, 2.6, 3.0), "eye")
        for y, w in ((-1.0, 11.0), (4.0, 16.0), (8.6, 13.0)):
            for g in (-1.0, 1.0):
                f.plate(h + at(g * w / 4, y, 4.4), W.unit(NEAR + RIGHT * 0.35 * g), UP, (w / 2 * 0.92, 2.8, 4.4), "head")
                f.plate(h + at(g * w / 4, y, -2.6), NEAR, UP, (w / 2 * 0.92, 2.8, 4.4), "head")
        if hood:
            f.plate(h + at(0.0, -5.6, 8.8), NEAR, UP, (1.9, 1.6, 7.0), "tongue")
            for g in (-1.0, 1.0):
                f.plate(h + at(2.4 * g, -11.2, 8.8), NEAR, W.unit(at(0.6 * g, -1.0)), (1.8, 1.6, 5.4), "tongue")
    snake(-66.0, 5.0, 0.0)
    snake(-16.0, 46.0, 0.0)
    snake(52.0, 84.0, 1.0)
    ground(f, -94.0, 94.0, B - 3.0, rows=5, deep=34.0)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def one_horn_at_a_time():
    """How a snail comes out, in four pictures from the top left: the shell alone lying shut, a little of the foot let down, the head out with its horns still short, and the whole snail stretched along the ground with two long horns up."""
    f = Figure()

    def shell_(cx, cy, R):
        """A coiled shell from the side: a spiral ridge of tiles, dark between the turns, round on both faces."""
        a, turns = 0.0, 2.6
        end = TAU * turns
        while a < end:
            q = a / end
            r = R * (0.10 + 0.90 * (1.0 - q) ** 0.95)
            w = R * 0.30 * (0.30 + 0.70 * (1.0 - q))
            b = a - 0.9
            step = 5.2 / max(4.0, r)
            o, d = at(math.cos(b), -math.sin(b)), at(-math.sin(b), -math.cos(b))
            for g in (-1.0, 1.0):
                f.plate(at(cx, cy, g * (4.5 + 9.0 * q)) + o * (r - w * 0.5), W.unit(NEAR * g + o * 0.45), d, (w, 2.8, step * r * 0.90), "shell")
            if a < TAU:
                for z in (-3.6, 3.6):
                    f.plate(at(cx, cy, z) + o * (r + 0.6), o, d, (6.4, 2.6, step * r * 0.90), "rim")
            a += step

    def foot(x0, x1, y, h, half=8.0):
        """The long flat foot, x0 the tail."""
        n = max(1, round(abs(x1 - x0) / 5.6))
        for i in range(n):
            q = (i + 0.5) / n
            x = x0 + (x1 - x0) * q
            w = half * min(1.0, 0.25 + 2.2 * q)
            hh = h * min(1.0, 0.25 + 2.2 * q)
            for z in (-1.0, 0.0, 1.0):
                f.plate(at(x, y + hh * (1.0 - 0.35 * abs(z)), z * w * 0.66), W.unit(UP + NEAR * 0.6 * z), RIGHT, (w * 0.62, 2.8, abs(x1 - x0) / n * 0.92), "foot")

    def horn(x, y, dx, L, z):
        d = W.unit(at(dx, 1.0, 0.25 * z))
        n = max(1, round(L / 5.0))
        for i in range(n):
            f.plate(at(x, y, 3.4 * z) + d * (L * (i + 0.5) / n), NEAR, d, (2.4, 2.2, L / n * 0.92), "horn")
        f.plate(at(x, y, 3.4 * z) + d * (L + 2.2), NEAR, d, (4.0, 3.6, 4.0), "eye")

    def floor(x0, x1, y):
        ground(f, x0, x1, y, rows=3, deep=20.0, wave=0.4)
    U, D = 16.0, -66.0
    shell_(-51.0, U + 26.0, 23.0)                                       # shut
    foot(32.0, 78.0, U + 3.0, 8.0, 11.0)                                # a little foot
    shell_(50.0, U + 36.0, 23.0)
    foot(-92.0, -30.0, D + 3.0, 9.0, 12.0)                              # the head, horns short
    orb(f, -25.0, D + 14.0, 0.0, 10.5, "head", 2.8)
    for z in (-1.0, 1.0):
        horn(-20.0, D + 27.0, 0.35, 6.5, 1.8 * z)
    shell_(-62.0, D + 37.0, 23.0)
    foot(2.0, 78.0, D + 3.0, 9.0, 12.0)                                 # all of it
    for i in range(5):
        c = at(70.0 + 3.6 * i, D + 13.0 + 6.0 * i)
        up = W.unit(at(0.5, 1.0))
        out = W.unit(np.cross(up, NEAR))
        for j in range(7):
            a = TAU * (j + 0.5 * (i % 2)) / 7
            o = out * math.cos(a) + NEAR * math.sin(a)
            f.plate(c + o * 7.2, o, up, (5.8, 2.8, 6.4), "head")
    for z in (-1.0, 1.0):
        horn(86.0, D + 45.0, 0.12, 17.0, 1.5 * z)
        f.plate(at(94.5, D + 34.0, 4.0 * z), NEAR, W.unit(at(1.0, -0.4)), (2.4, 2.2, 7.0), "feeler")
    shell_(36.0, D + 37.0, 23.0)
    floor(-92.0, -12.0, U)
    floor(12.0, 92.0, U)
    floor(-96.0, -12.0, D)
    floor(0.0, 96.0, D)
    lit(f, clear=14.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FacesTheSun": (faces_the_sun, "A young sunflower following the sun through a day: bent left to the low sun, straight up at noon, bent right to the setting sun.", "It has one thought all day, and turns to look at it. Each element is its own plant."),
    "RisesToLook": (rises_to_look, "A cobra rearing up in three pictures: lying in a coil, the neck lifted, and standing tall with its hood spread.", "It was only resting. Now it is only looking. Each element is its own plant."),
    "OneHornAtATime": (one_horn_at_a_time, "A snail coming out of its shell in four pictures: shut, a little foot, the head with short horns, and stretched out with its horns up.", "It asks the world one question with each horn. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
