#!/usr/bin/env python3
"""Lessons on a wall: fish or not, two shells, hare or rabbit."""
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
    return RIGHT * x + UP * y + NEAR * z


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


SHARK = [(92, 4), (80, 13), (60, 20), (36, 24), (26, 26), (14, 48), (8, 50), (6, 40), (2, 24), (-20, 18), (-40, 11), (-46, 17), (-50, 16), (-51, 8), (-66, 6), (-74, 18), (-90, 38), (-95, 37), (-86, 14), (-82, 0), (-90, -20), (-86, -23), (-72, -6), (-64, -2), (-48, -5), (-46, -12), (-42, -12), (-38, -7), (-10, -14), (2, -17), (24, -18), (52, -14), (66, -10), (76, -5), (70, 0), (84, -1)]
DOLPHIN = [(96, 1), (92, 7), (78, 9), (70, 20), (56, 27), (34, 30), (16, 31), (6, 42), (-6, 50), (-13, 50), (-11, 40), (-12, 29), (-34, 22), (-58, 10), (-74, 2), (-92, 4), (-96, 0), (-78, -6), (-58, -3), (-34, 0), (-8, -8), (20, -12), (46, -10), (64, -5), (76, 0), (92, -2)]


def fish_or_not():
    """A shark and a dolphin, one over the other, side on: the shark with slits behind its head and a tail that stands upright, the dolphin with a beak, a hooked fin, a breath going up from the top of its head and a tail that lies flat."""
    f = Figure()
    ox, oy, k = 0.0, 48.0, 0.98
    slits = tuple((38.0 + 5.4 * i - 0.10 * j, 12.0 - 5.0 * j, 1.9) for i in (0, 2, 4) for j in range(4))
    shape(f, SHARK, ox, oy, k, "shark", deep=13.0, holes=((74.0, 7.0, 3.4),) + tuple((x, y, 2.9) for x, y, r in slits))
    for g in (-1.0, 1.0):                                        # its side fins, like a plane's
        for i in range(6):
            q = i / 6
            p = at(ox + 26.0 - 30.0 * q, oy - 10.0 - 22.0 * q, g * (13.0 + 24.0 * q))
            w = 21.0 * (1.0 - 0.72 * q)
            for j in (-1.0, 1.0):
                f.plate(p + RIGHT * j * w * 0.26, W.unit(UP * 0.7 + NEAR * g * 0.6), W.unit(at(-30.0, -22.0, 24.0 * g)), (w * 0.48, 3.0, 6.6), "fin")
    for i in range(6):                                           # teeth
        f.plate(at(ox + 63.0 + 2.9 * i, oy - 7.6 + 1.4 * i, 7.0), NEAR, UP, (2.0, 2.4, 3.4), "tooth")
    ox, oy = 4.0, -62.0
    shape(f, DOLPHIN, ox, oy, k, "dolphin", deep=14.0, holes=((68.0, 9.0, 3.2),), flip=-1.0)
    for g in (-1.0, 1.0):
        for i in range(5):                                       # its flippers
            q = i / 5
            p = at(ox - 36.0 + 20.0 * q, oy - 10.0 - 20.0 * q, g * (13.0 + 10.0 * q))
            f.plate(p, W.unit(NEAR * g + UP * 0.5), W.unit(at(20.0, -20.0, 10.0 * g)), (14.0 * (1.0 - 0.14 * i), 3.0, 6.4), "flipper")
        for i in range(6):                                       # half of a tail that lies flat
            q = (i + 0.5) / 6
            p = at(ox + 82.0 + 13.0 * q, oy + 1.0, g * (5.0 + 31.0 * q))
            w = 24.0 * (1.0 - 0.66 * q)
            for j in (-1.0, 1.0):
                f.plate(p + RIGHT * j * w * 0.26, UP, W.unit(at(13.0, 0.0, 31.0 * g)), (w * 0.47, 3.0, 6.0), "fluke")
    b = at(ox - 57.0, oy + 29.0)                                 # its breath
    for k in range(7):
        a = 0.26 * (k - 3)
        L = 30.0 - 1.4 * abs(k - 3) ** 1.6
        d = lambda q: b + at(math.sin(a) * L * 0.7 * q * (1.0 + 0.7 * q), L * q - 5.0 * abs(a) * q * q * 4, 5.0 * math.sin(2.0 * k) * q)
        string(f, [d(0.12), d(0.5), d(0.8), d(1.0)], [3.0, 3.0, 2.6, 2.2], 0.9, "breath", step=6.0)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def dome(f, o, a, b, h, part, skip=None, rows=8, m=26):
    """A shell of plates over an oval, a along x and b along z, h high."""
    shell(f, o, RIGHT, UP, NEAR, a, h, b, rows, m, part, thick=3.4, hi=0.5, skip=skip)
    for k in range(m):
        c = TAU * (k + 0.5) / m
        u = RIGHT * math.cos(c) * a + NEAR * math.sin(c) * b
        f.plate(o + u * 1.03 - UP * 3.0, W.unit(RIGHT * math.cos(c) / a + NEAR * math.sin(c) / b), W.unit(NEAR * math.cos(c) * b - RIGHT * math.sin(c) * a), (5.0, 4.0, TAU / m * math.hypot(math.sin(c) * a, math.cos(c) * b) * 0.9), "rim")


def shell_or_shell():
    """A tortoise and a sea turtle, one over the other: the tortoise standing on the ground on four legs like posts under a high dome, the turtle in the water under a low streamlined shell, its fore flippers long as oars and thrown wide."""
    f = Figure()
    o = at(0.0, 42.0)
    ribs = lambda p, o=o: abs(math.sin(math.atan2(float((p - o) @ NEAR) * 1.3, float((p - o) @ RIGHT)) * 3.0)) < 0.17 and float((p - o) @ UP) < 37.0
    dome(f, o, 52.0, 38.0, 52.0, "dome", rows=9, m=28, skip=ribs)
    for x, z in ((-32.0, 22.0), (30.0, 22.0), (-32.0, -22.0), (30.0, -22.0)):
        hose(f, [at(x, 38.0, z), at(x * 1.06, 24.0, z * 1.1), at(x * 1.04, 8.0, z * 1.1)], 9.0, 9.6, 5, "leg", around=9)
        for g in (-1.0, 0.0, 1.0):
            f.plate(at(x * 1.04 + 10.0, 3.6, z * 1.1 + 5.0 * g), W.unit(RIGHT + UP * 0.3), UP, (3.4, 3.0, 5.4), "nail")
    hose(f, [at(44.0, 38.0), at(58.0, 44.0), at(66.0, 56.0), at(70.0, 66.0)], 9.0, 7.4, 6, "neck", around=9)
    h = at(77.0, 73.0)
    shell(f, h, W.unit(RIGHT - UP * 0.2), W.unit(UP + RIGHT * 0.2), NEAR, 15.0, 10.0, 9.6, 7, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT) - 4.0, float((p - h) @ UP) - 3.0) < 3.4)
    string(f, [at(-54.0, 38.0), at(-64.0, 32.0)], [6.0, 3.0], 0.9, "tail", step=5.4)
    for i in range(15):                                          # the ground
        for z in (-24.0, -12.0, 0.0, 12.0, 24.0):
            x = -70.0 + 10.0 * i
            f.plate(at(x, -1.4 - 1.0 * math.sin(1.1 * i + z), z), W.unit(UP + RIGHT * 0.1 * math.cos(i + z)), RIGHT, (10.6, 3.6, 9.2), "ground")
    # the swimmer, banked so that you see its back
    u = W.unit(UP * 0.72 + NEAR * 0.66 + RIGHT * 0.06)
    d = W.unit(-RIGHT + UP * 0.16)
    d = W.unit(d - u * float(d @ u))
    e = np.cross(u, d)
    if float(e @ UP) < 0:
        e = -e
    o2 = at(4.0, -70.0)
    R = lambda q: 32.0 * max(0.0, math.sin(math.pi * min(1.0, 0.5 + 0.5 * abs(q)) if q > 0 else math.pi * (0.5 + 0.42 * abs(q)))) ** 0.6
    for i in range(13):                                          # a shell like a drop, blunt in front
        q = 1.0 - 2.0 * (i + 0.5) / 13
        r = max(6.0, 32.0 * (1.0 - abs(q) ** 2.6) ** 0.5 * (1.0 if q > 0 else 1.0 + 0.24 * q))
        m = max(3, int(2.1 * r / 6.6))
        for k in range(m):
            v = 2.0 * (k + 0.5) / m - 1.0
            if abs(abs(v) - 0.42) < 0.09 and i % 3 != 1:
                continue
            f.plate(o2 + d * 44.0 * q + e * r * v + u * 11.0 * math.sqrt(max(0.0, 1.0 - 0.8 * v * v)) * (1.0 - 0.5 * q * q), W.unit(u + e * 0.45 * v + d * 0.25 * q), d, (2.0 * r / m * 0.92, 3.4, 88.0 / 13 * 0.92), "shell")
        for g in (-1.0, 1.0):
            f.plate(o2 + d * 44.0 * q + e * g * (r + 3.0) - u * 1.0, u, W.unit(d + e * g * -0.3 * q), (4.6, 4.0, 6.4), "rim")

    def oar(b, way, wide, part):
        """A flipper: two rows of plates along a bent line."""
        pts = [b + d * x + e * y + u * z for x, y, z in way]
        for s in (-1.0, 1.0):
            line = []
            for i, p in enumerate(pts):
                t = W.unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
                line.append(p + W.unit(np.cross(u, t)) * s * wide[i] * 0.26)
            for a, c, w in zip(line, line[1:], wide):
                n = max(1, round(float(np.linalg.norm(c - a)) / 6.8))
                for i in range(n):
                    f.plate(a + (c - a) * (i + 0.5) / n, u, W.unit(c - a), (w * 0.47, 3.0, float(np.linalg.norm(c - a)) / n * 0.92), part)
    for g in (-1.0, 1.0):
        oar(o2 + d * 30.0 + e * g * 24.0, [(0, 0, 0), (8, 14 * g, 2), (4, 32 * g, 5), (-14, 48 * g, 7), (-30, 54 * g, 7)], [15.0, 16.0, 13.0, 9.0, 4.0], "oar")
        oar(o2 - d * 36.0 + e * g * 15.0, [(0, 0, 0), (-12, 8 * g, 0), (-25, 12 * g, 0)], [10.0, 12.0, 8.0], "paddle")
    hose(f, [o2 + d * 42.0, o2 + d * 52.0 + u * 2.0, o2 + d * 60.0 + u * 3.0], 8.0, 7.4, 3, "neck", around=9)
    h2 = o2 + d * 69.0 + u * 4.0
    shell(f, h2, d, e, u, 14.0, 9.6, 9.0, 6, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h2) @ d) - 3.0, float((p - h2) @ e) + 5.0) < 3.0 and float((p - h2) @ u) > 0)
    for k in range(9):                                           # bubbles, up to the ground above
        c = h2 + UP * (13.0 + 6.0 * k) + RIGHT * 6.0 * math.sin(1.9 * k)
        f.plate(c, NEAR, W.unit(UP + RIGHT), (4.4, 4.4, 4.4), "bubble")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


RABBIT = [(38, 20), (44, 14), (43, 8), (34, 4), (28, -2), (30, -14), (36, -22), (24, -22), (18, -14), (6, -16), (14, -20), (14, -23), (-18, -23), (-26, -16), (-34, -14), (-36, -8), (-32, -4), (-30, 6), (-20, 15), (-4, 18), (10, 17), (18, 22), (20, 27), (12, 36), (4, 47), (6, 51), (13, 48), (22, 37), (28, 29), (34, 27)]
HARE = [(43, 66), (57, 57), (58, 49), (46, 43), (36, 38), (33, 26), (31, 6), (32, -20), (38, -33), (26, -33), (24, -20), (20, -4), (12, -10), (10, -22), (22, -30), (22, -34), (-20, -34), (-30, -22), (-38, -20), (-42, -13), (-34, -10), (-33, 4), (-22, 18), (-4, 28), (12, 38), (22, 50), (24, 60), (18, 76), (12, 98), (13, 108), (18, 108), (25, 96), (32, 80), (37, 70)]


def hare_or_rabbit():
    """A rabbit and a hare side by side in the grass: the rabbit small, round and low with short ears, at the mouth of its hole, the hare half as big again, sitting up on long legs, its ears longer than its head and dipped at the tips."""
    f = Figure()
    shape(f, HARE, 46.0, -6.0, 1.05, "hare", deep=13.0, holes=((40.0, 56.0, 3.4),), flip=-1.0)
    shape(f, RABBIT, -62.0, -18.0, 1.0, "rabbit", deep=13.0, holes=((33.0, 18.0, 3.2),))
    for ox, oy, k, s, pts in ((46.0, -6.0, 1.05, -1.0, [(19, 62), (12, 74), (4, 92), (2, 104)]), (-62.0, -18.0, 1.0, 1.0, [(16, 26), (6, 34), (-2, 43)])):      # the other ear, further off
        string(f, [at(ox + s * k * x, oy + k * y, -11.0) for x, y in pts], [8.0, 9.4, 7.0, 4.0][:len(pts)], 0.5, "ear", step=6.4)
    for ox, oy, s, x, y in ((46.0, -6.0, -1.0, 49.0, 51.0), (-62.0, -18.0, 1.0, 40.0, 11.0)):      # whiskers
        for g in (-1.0, 1.0):
            for j in (-1.0, 0.0, 1.0):
                p = at(ox + s * x, oy + y, 6.0 * g)
                f.plate(p + W.unit(at(-s * 0.3, 0.3 * j, g)) * 8.0, UP, W.unit(at(-s * 0.3, 0.3 * j, g)), (1.8, 1.8, 11.0), "whisker")
    ground = lambda x: -43.0 + 3.0 * math.sin(0.05 * x)
    hole = at(-62.0, -79.0)
    for i in range(24):                                          # earth, cut away in front of a burrow
        x = -118.0 + 10.0 * i
        for z in (() if -103.0 < x < -93.0 else (-14.0, 0.0, 14.0)):      # the way in
            f.plate(at(x, ground(x), z), UP, RIGHT, (12.8, 4.4, 9.2), "earth")
        for j in range(1, 7):
            y = ground(x) - 9.4 * j
            if j > 6 - 3.0 * (abs(x) / 118.0) ** 4:
                continue
            u, v = (x + 62.0) / 30.0, (y + 76.0) / 16.0
            pipe = -103.0 < x < -93.0 and y > -84.0
            if math.hypot(u, v) < 1.0 or pipe:
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, 14.0 * g), NEAR * g, UP, (8.8, 3.4, 8.4), "earth")
    for k, (dx, dy) in enumerate(((-13.0, 0.0), (2.0, -1.0), (16.0, 0.0))):      # three asleep in it
        shell(f, hole + at(dx, dy - 4.0), RIGHT, UP, NEAR, 9.0, 6.4, 6.4, 5, 9, "kit", thick=2.4)
        for g in (-1.0, 1.0):
            f.plate(hole + at(dx + 5.0, dy + 5.0, 2.6 * g), NEAR, W.unit(UP - RIGHT * 0.5), (2.6, 2.2, 7.0), "kit")
    for k in range(26):                                          # grass
        x = -114.0 + 9.2 * k
        L = 13.0 + 6.0 * math.sin(2.7 * k)
        r = at(x, ground(x) + 3.0, 16.0 * math.sin(1.7 * k))
        string(f, [r, r + at(2.0 * math.sin(k), L * 0.6), r + at(7.0 * math.sin(1.3 * k), L)], [3.4, 3.0, 2.0], 0.8, "grass", step=6.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FishOrNot": (fish_or_not, "A shark over a dolphin, side on: one with slits and an upright tail, one with a breath going up and a tail that lies flat", "One of them has to come up for air, and would like you to know it is not a fish. Each element is its own plant."),
    "ShellOrShell": (shell_or_shell, "A tortoise on the ground over a sea turtle in the water: four posts under a dome, four oars under a drop", "One walked off, one swam off, and both took the house. Each element is its own plant."),
    "HareOrRabbit": (hare_or_rabbit, "A rabbit over its burrow beside a hare in the open: short ears and a hole to run to, long ears and long legs", "One digs in, one runs for it. Ears first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
