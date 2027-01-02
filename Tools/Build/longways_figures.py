#!/usr/bin/env python3
"""Lessons on a wall: a star's life, how the horse lost its toes, and the family that counts in fives."""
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


def cut(f, side, part, deep=8.0, step=4.7, holes=(), thin=2.8):
    """A shape filled with square tiles on both faces, fatter in the middle, open wherever one of holes(x, y) says so."""
    def within(x, y):
        c, j = False, len(side) - 1
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
            j = i
        return c
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    mx, my = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = (max(xs) - min(xs)) / 2 + step, (max(ys) - min(ys)) / 2 + step
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * (k + 0.5)
            if not within(x, y) or any(h(x, y) for h in holes):
                continue
            z = thin + deep * max(0.0, 1.0 - ((x - mx) / rx) ** 2) * max(0.0, 1.0 - ((y - my) / ry) ** 2)
            for g in (-1.0, 1.0):
                f.plate(at(x, y, z * g), W.unit(NEAR * g + RIGHT * (x - mx) * 0.006 + UP * (y - my) * 0.006), UP, (step * 0.94, 2.6, step * 0.94), part)


def disc(a, b, p, q=None):
    return lambda x, y: math.hypot((x - a) / p, (y - b) / (q or p)) < 1.0


def star_ages():
    """The ages of a star like ours in a ring: a cloud drawing itself together, a steady sun with its short flames, the same sun swollen huge and thin at the end of its life, and a pinprick left in the middle of a blown-off ring, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    c.ring((56.0, -28.0, -124.0, 146.0), 26.0, R=88.0)
    X, Y, N = c.at, c.V, c.N

    def ball(o, r, part, tile, thin=3.0, gap=0.9):
        n = max(3, int(math.pi * r / tile))
        for i in range(n):
            t = math.pi * (i + 0.5) / n
            m = max(4, int(TAU * r * math.sin(t) / tile))
            for k in range(m):
                b = TAU * (k + 0.5 * (i % 2)) / m
                u = (RIGHT * math.cos(b) + N * math.sin(b)) * math.sin(t) + Y * math.cos(t)
                f.plate(o + u * r, u, W.unit(np.cross(u, np.cross(Y, u))), (TAU * r * math.sin(t) / m * gap, thin, math.pi * r / n * gap), part)

    def sparkle(o, L, w, part="sparkle", turn=0.0):
        """A star as a child draws it: four long points."""
        for k in range(4):
            b = TAU * k / 4 + turn
            u = RIGHT * math.cos(b) + Y * math.sin(b)
            m = max(2, int(L / 6.0))
            for i in range(m):
                q = (i + 0.5) / m
                f.plate(o + u * (w * 0.7 + L * q), N, u, (w * (1.0 - 0.8 * q), 3.0, L / m * 0.94), part)
        f.plate(o, N, RIGHT, (w * 1.1, 4.0, w * 1.1), part)
    o = X(0.0, 106.0)                                            # the cloud: a flat wheel of dust winding in on a new star
    tip = W.unit(N * 0.62 + Y * 0.78)
    e1, e2 = RIGHT, W.unit(np.cross(tip, RIGHT))
    for arm in range(2):
        for i in range(30):
            q = i / 29
            a = math.pi * arm + 4.4 * q
            r = 14.0 + 40.0 * q
            u, v = e1 * math.cos(a) + e2 * math.sin(a), e2 * math.cos(a) - e1 * math.sin(a)
            for j in (-1.0, 1.0):
                f.plate(o + u * (r + 3.4 * j) + tip * 1.4 * math.sin(3.0 * i + j), tip, W.unit(v + u * 0.25), (6.0 - 1.6 * q, 3.0, (r + 3.4 * j) * 4.4 / 29 * 0.92 + 1.4), "cloud")
    ball(o, 8.4, "seed", 5.4)
    o = X(106.0, 0.0)                                            # the sun, as a child draws it
    ball(o, 14.0, "sun", 6.0)
    for k in range(12):
        b = TAU * k / 12
        u = RIGHT * math.cos(b) + Y * math.sin(b)
        L = 15.0 if k % 2 == 0 else 8.0
        for i in range(2):
            f.plate(o + u * (18.0 + L * (i + 0.5) / 2), N, u, ((6.0, 2.6)[i], 3.0, L / 2 * 0.94), "ray")
    o = X(0.0, -108.0)                                           # swollen
    ball(o, 41.0, "giant", 10.0, gap=0.90)
    o = X(-106.0, 0.0)                                           # what is left
    sparkle(o, 15.0, 6.0, "ember")
    for r, m, w, z in ((29.0, 20, 6.0, 4.0), (39.0, 26, 8.0, 0.0)):
        for k in range(m):
            b = TAU * k / m
            u = RIGHT * math.cos(b) * 0.90 + Y * math.sin(b)
            f.plate(o + u * (r + 1.6 * math.sin(5 * b)) + N * z, W.unit(N + u * 0.5), np.cross(N, W.unit(u)), (w, 3.0, TAU * r / m * 0.88), "blown ring")
    for x, y, L in ((-34.0, 34.0, 12.0), (40.0, 26.0, 9.0), (30.0, -36.0, 12.0), (-42.0, -26.0, 9.0), (4.0, 46.0, 7.0)):
        sparkle(X(x, y), L, 4.4)
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def horse_toes():
    """How the horse came to stand on one toe: four horses in a row, from one the size of a fox to the one we ride, and under each the bones of its foot, four toes, then three, then a big one between two small ones that no longer reach the ground, then one with a hoof."""
    f = Figure()
    unit = ((-0.44, 0.50), (-0.40, 0.62), (-0.10, 0.58), (0.10, 0.62), (0.18, 0.78), (0.27, 0.94), (0.33, 1.02), (0.37, 0.94), (0.53, 0.77), (0.51, 0.69), (0.42, 0.71), (0.35, 0.75), (0.30, 0.58), (0.24, 0.42), (0.0, 0.36), (-0.24, 0.40), (-0.42, 0.40))
    feet = ((-99.0, 34.0, 60.0), (-53.0, 45.0, 74.0), (6.0, 60.0, 90.0), (82.0, 82.0, 108.0))
    for n, (x, s, L) in enumerate(feet):
        G = 24.0
        step = (3.0, 3.4, 3.9, 4.6)[n]
        cut(f, [(x + s * a, G + s * b) for a, b in unit], "horse", 0.07 * s, step=step, thin=2.4)
        w = 0.085 * s + 0.6
        for g in (-1.0, 1.0):
            z = 0.07 * s * g
            string(f, [at(x + s * (0.20 + 0.03 * g), G + 0.44 * s, z), at(x + s * (0.21 + 0.06 * g), G + 0.22 * s, z), at(x + s * (0.20 + 0.06 * g), G, z)], [w * 1.4, w, w], 0.95, "leg", step=max(4.0, 0.09 * s))
            string(f, [at(x + s * (-0.32 + 0.03 * g), G + 0.46 * s, z), at(x + s * (-0.36 + 0.06 * g), G + 0.24 * s, z), at(x + s * (-0.31 + 0.06 * g), G, z)], [w * 1.7, w, w], 0.95, "leg", step=max(4.0, 0.09 * s))
        string(f, [at(x - 0.42 * s, G + 0.58 * s), at(x - 0.54 * s, G + 0.44 * s), at(x - 0.53 * s, G + 0.22 * s)], [2.4 + 0.03 * s, 3.0 + 0.05 * s, 2.0], 0.9, "tail", step=max(4.6, 0.09 * s))
        k = L / 100.0                                            # the foot, bone by bone
        T = 8.0
        toes = (((-21.0, 0.84, 0.60), (-7.4, 1.0, 0.8), (7.4, 1.0, 0.8), (21.0, 0.78, 0.56)),
                ((-17.0, 0.88, 0.60), (0.0, 1.0, 1.0), (17.0, 0.88, 0.60)),
                ((-14.0, 0.60, 0.42), (0.0, 1.0, 1.25), (14.0, 0.60, 0.42)),
                ((0.0, 1.0, 1.7),))[n]
        for i in range(1 if n != 2 else 0):                      # a knuckled wrist above
            for j in range(12):
                b = TAU * j / 12
                v = RIGHT * math.cos(b) * 1.5 + NEAR * math.sin(b)
                f.plate(at(x, T - 5.0 * k) + v * 7.0 * k, W.unit(RIGHT * math.cos(b) / 1.5 + NEAR * math.sin(b)), UP, (4.2 * k + 0.4, 2.6, 8.0 * k), "wrist")
        for dx, reach, fat in toes:
            top, foot = T - 16.0 * k, T - 16.0 * k - (L - 16.0 * k) * reach
            y = top
            for i, q in enumerate((0.50, 0.21, 0.13, 0.16) if n > 1 else (0.54, 0.28, 0.0, 0.18)):     # one long bone, two short ones and a nail, dark at every joint
                if not q:
                    continue
                H = (top - foot) * q
                r = max(1.8, 4.6 * k * fat)
                xx = x + dx * k * (1.0 + 0.13 * i)
                lo = y - H * (0.84 if i < 3 else 1.0)
                if i < 3:
                    n4 = max(2, int((y - lo) / 6.4))
                    for a in range(n4):
                        u = (a + 0.5) / n4
                        rr = r * (0.82 + 0.5 * (2 * u - 1) ** 2)
                        m = 6 if rr < 6 else 8
                        for b in range(m):
                            v = RIGHT * math.cos(TAU * b / m) + NEAR * math.sin(TAU * b / m)
                            f.plate(at(xx, y - (y - lo) * u) + v * rr, v, UP, (TAU * rr / m * 0.92, 2.4, (y - lo) / n4 * 0.95), "bone")
                else:                                            # the nail, or the hoof
                    for a in range(2 if n < 3 else 3):
                        u = (a + 0.5) / (2 if n < 3 else 3)
                        rr = r * (1.5 - 0.7 * u) if n < 3 else r * (1.1 + 0.9 * u)
                        m = max(6, int(TAU * rr / 5.4))
                        for b in range(m):
                            v = RIGHT * math.cos(TAU * b / m) + NEAR * math.sin(TAU * b / m)
                            f.plate(at(xx, y - H * u) + v * rr, W.unit(v + UP * (0.4 if n == 3 else -0.4)), UP, (TAU * rr / m * 0.92, 2.8, H / (2 if n < 3 else 3) * 0.95), "hoof")
                y -= H
    lit(f, clear=18.0, far=175.0)
    return f.finish(38.0, heart=8.0)


def all_in_fives():
    """The family that counts in fives: a knobbled starfish, a brittle star with thin arms like whips, a sea urchin in all its spines, and a sand dollar, a flat round biscuit with a flower of five petals cut in it."""
    f = Figure()
    X, Y = -62.0, 58.0                                           # the starfish
    for k in range(5):
        a = math.radians(90.0 + 72.0 * k)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        e = np.cross(NEAR, v)
        for i in range(9):
            q = (i + 0.5) / 9
            r = 12.0 + 45.0 * q
            wide = 17.0 * (1.0 - q) ** 0.75 + 3.6
            m = max(2, int(round(wide * 2 / 7.0)))
            for j in range(m):
                u = (j + 0.5) / m * 2 - 1
                if r * math.sin(math.radians(36)) < abs(u) * wide * 0.9 and i < 3:
                    continue
                z = 10.0 * math.sqrt(max(0.0, 1 - u * u * 0.9)) * (1 - 0.6 * q)
                f.plate(at(X, Y, z) + v * r + e * wide * u, W.unit(NEAR + e * u * 0.9 + v * 0.1), v, (2 * wide / m * 0.88, 3.2, 5.4), "star")
            if i % 2 == 0:
                f.plate(at(X, Y, 10.0 * (1 - 0.6 * q) + 5.0) + v * r, NEAR, v, (3.4, 4.4, 3.4), "knob")
    shell(f, at(X, Y), NEAR, UP, RIGHT, 13.0, 14.0, 14.0, 5, 14, "star", thick=3.0, skip=lambda p: float(p @ NEAR) < 3.0)
    X, Y = 62.0, 58.0                                            # the brittle star
    shell(f, at(X, Y), NEAR, UP, RIGHT, 6.0, 12.0, 12.0, 5, 13, "disc", thick=2.8)
    for k in range(5):
        a = math.radians(90.0 + 72.0 * k)
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        e = np.cross(NEAR, v)
        way = [at(X, Y) + v * (12.0 + 8.4 * i) + e * 8.4 * math.sin(0.95 * i + 1.3 * k) * min(1.0, i / 3.0) + NEAR * 3.0 * math.sin(0.8 * i + k) for i in range(7)]
        string(f, way, [6.0, 5.4, 5.0, 4.4, 3.8, 3.0, 2.2], 0.95, "whip", step=5.0)
        for i in range(1, 6):
            d = W.unit(way[i + 1] - way[i - 1])
            s = np.cross(NEAR, d)
            for g in (-1.0, 1.0):
                f.plate(way[i] + s * g * 6.4, NEAR, W.unit(s * g + d * 0.5), (1.6, 1.6, 6.4), "bristle")
    X, Y = -62.0, -60.0                                          # the urchin
    shell(f, at(X, Y), UP, RIGHT, NEAR, 17.0, 20.0, 20.0, 7, 17, "urchin", thick=3.0)
    m = 84
    for k in range(m):
        h = 1.0 - 2.0 * (k + 0.5) / m
        b = k * math.pi * (3.0 - math.sqrt(5.0))
        u = W.unit((RIGHT * math.cos(b) + NEAR * math.sin(b)) * math.sqrt(1.0 - h * h) + UP * h)
        L = 27.0 + 5.0 * math.sin(k * 1.9)
        for i, w in enumerate((3.0, 2.3, 1.6)):
            f.plate(at(X, Y) + u * (22.0 + L * (i + 0.5) / 3), W.unit(np.cross(u, UP + RIGHT * 0.2)), u, (w, w, L / 3 * 0.94), "spine")
    X, Y, R = 62.0, -60.0, 47.0                                  # the sand dollar
    s = 4.7
    for i in range(-10, 11):
        for k in range(-10, 11):
            x, y = i * s, k * s
            r = math.hypot(x, y)
            if r > R - 2.0:
                continue
            a = (math.degrees(math.atan2(y, x)) - 90.0) % 72.0
            a = math.radians(min(a, 72.0 - a))
            along, off = r * math.cos(a), r * math.sin(a)
            edge = 8.4 * math.sin(math.pi * min(1.0, max(0.0, (along - 6.0) / 27.0))) ** 0.7
            if 6.0 < along < 33.0 and off < edge * 0.8:
                continue
            z = 9.0 * (1.0 - (r / R) ** 2)
            n = W.unit(NEAR + (RIGHT * x + UP * y) * 0.008)
            f.plate(at(X + x, Y + y, z), n, W.unit(UP - n * float(n @ UP)), (s * 0.94, 2.8, s * 0.94), "dollar")
    for k in range(38):
        b = TAU * k / 38
        u = RIGHT * math.cos(b) + UP * math.sin(b)
        f.plate(at(X, Y) + u * R, W.unit(u + NEAR * 0.5), np.cross(NEAR, u), (6.0, 3.0, TAU * R / 38 * 0.92), "rim")
    lit(f, clear=18.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "StarAges": (star_ages, "The ages of a star in a ring: a winding cloud, a steady sun, a swollen giant, and an ember in a blown-off ring", "It was a cloud, and it will be a cloud, and in between it gets five thousand million summers. Each element is its own plant."),
    "HorseToes": (horse_toes, "How the horse came to stand on one toe: four horses growing in size and under each the bones of its foot", "It started with four and kept the one it was fastest on. Each element is its own plant."),
    "AllInFives": (all_in_fives, "The family that counts in fives: a starfish, a brittle star, a sea urchin and a sand dollar", "Ask any of them the time and it is always five. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
