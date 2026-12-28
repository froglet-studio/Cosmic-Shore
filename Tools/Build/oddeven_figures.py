#!/usr/bin/env python3
"""Lessons on a wall: beaver or otter, viper or grass snake, dugong or manatee."""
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




def paddle_or_rudder():
    """A beaver and an otter, one over the other, side on: the beaver round-backed and heavy, two long front teeth, a stick between its paws and a flat scaled paddle for a tail, the otter long and low as a sausage, whiskers, short legs, a fish crosswise in its jaws and a thick tail that runs to a point."""
    f = Figure()
    # the beaver
    ox, oy, s = -2.0, 46.0, 1.0
    P = lambda x, y, z=0.0: at(ox + s * x, oy + y, z)
    body(f, [P(-52.0, -4.0), P(-38.0, 0.0), P(-16.0, 4.0), P(8.0, 2.0), P(28.0, 0.0), P(44.0, 1.0), P(57.0, 0.0), P(68.0, -4.0)], [9.0, 20.0, 26.0, 23.0, 17.0, 14.5, 13.0, 9.0], [9.0, 19.0, 24.0, 22.0, 17.0, 14.0, 12.5, 9.0], 22, 17, "body", thick=3.0)
    for g in (-1.0, 1.0):
        shell(f, P(57.0, 6.0, 11.5 * g), UP, RIGHT, NEAR, 3.4, 3.4, 3.4, 3, 7, "eye", thick=2.2)
        shell(f, P(46.0, 17.0, 10.0 * g), UP, RIGHT, NEAR, 5.0, 4.6, 3.4, 3, 8, "ear", thick=2.4)
        for x in (-30.0, 24.0):
            hose(f, [P(x, -14.0, 14.0 * g), P(x + 3.0, -27.0, 15.0 * g)], 6.4, 5.0, 3, "leg", around=7)
            for w in (-1.0, 0.0, 1.0):
                string(f, [P(x + 5.0, -30.0, 15.0 * g + 3.0 * w), P(x + 17.0, -31.0, 15.0 * g + 5.4 * w)], [4.0, 3.0], 0.7, "foot", step=6.0)
        f.plate(P(71.0, -14.0, 2.4 * g), RIGHT, UP, (4.0, 3.0, 12.0), "tooth")
        for j in range(3):
            w = W.unit(at(0.3, 0.2 - 0.25 * j, g))
            f.plate(P(66.0, -4.0) + w * 15.0, UP, w, (1.5, 1.5, 13.0), "whisker")
    for i in range(9):                                           # the paddle, seen from its flat side
        q = (i + 0.5) / 9
        half = 17.0 * math.sin(math.pi * (0.13 + 0.80 * q)) ** 0.6
        m = max(2, round(2.0 * half / 7.0))
        for k in range(m):
            v = 2.0 * half * ((k + 0.5) / m - 0.5)
            c = P(-55.0 - 48.0 * q, -5.0 - 6.0 * q) + (UP * 0.80 + NEAR * 0.60) * v
            f.plate(c, W.unit(NEAR * 0.80 - UP * 0.60), RIGHT, (2.0 * half / m * 0.86, 4.0, 4.7), "paddle")
    hose(f, [P(74.0, -23.0, -26.0), P(76.0, -24.0, 0.0), P(78.0, -23.0, 28.0)], 3.4, 3.0, 8, "stick", around=6)
    for i in range(14):
        for j in range(5):
            f.plate(at(ox - 86.0 + 12.4 * i, oy - 36.0 + 1.2 * math.sin(1.3 * i + j), -26.0 + 13.0 * j), UP, RIGHT, (12.8, 4.0, 10.8), "bank")
    # the otter
    ox, oy, s = 6.0, -44.0, -1.0
    P = lambda x, y, z=0.0: at(ox + s * x, oy + y, z)
    body(f, [P(-54.0, -3.0), P(-38.0, 0.0), P(-14.0, 2.0), P(12.0, 0.0), P(32.0, 1.0), P(46.0, 6.0), P(58.0, 6.0), P(70.0, 2.0)], [8.0, 13.0, 14.5, 12.5, 10.5, 11.0, 11.5, 6.0], [8.0, 13.0, 14.0, 12.0, 10.5, 11.5, 12.0, 7.0], 22, 14, "body", thick=2.8)
    body(f, [P(-52.0, -4.0), P(-70.0, -8.0), P(-90.0, -15.0), P(-108.0, -19.0)], [8.4, 7.6, 5.0, 2.0], [8.0, 7.0, 4.6, 2.0], 9, 9, "tail", thick=2.8)
    for g in (-1.0, 1.0):
        shell(f, P(61.0, 9.0, 10.0 * g), UP, RIGHT, NEAR, 3.0, 3.0, 3.0, 3, 7, "eye", thick=2.0)
        shell(f, P(50.0, 16.0, 8.0 * g), UP, RIGHT, NEAR, 3.6, 3.6, 2.8, 3, 7, "ear", thick=2.2)
        for x in (-36.0, 28.0):
            hose(f, [P(x, -8.0, 11.0 * g), P(x + 2.0, -20.0, 12.0 * g)], 5.0, 4.0, 3, "leg", around=6)
            for w in (-1.0, 0.0, 1.0):
                string(f, [P(x + 4.0, -23.0, 12.0 * g + 2.6 * w), P(x + 14.0, -24.0, 12.0 * g + 5.4 * w)], [3.6, 3.0], 0.7, "foot", step=5.4)
        for j in range(3):
            w = W.unit(at(s * 0.1, 0.35 - 0.25 * j, g))
            f.plate(P(68.0, 4.0) + w * 14.0, UP, w, (1.4, 1.4, 11.0), "whisker")
    c = P(75.0, -7.0)                                            # its fish
    body(f, [c - NEAR * 22.0, c - NEAR * 8.0, c + NEAR * 6.0, c + NEAR * 20.0], [2.6, 6.0, 6.4, 3.0], [2.0, 3.4, 3.6, 2.0], 7, 8, "fish", thick=2.4)
    for g in (-1.0, 1.0):
        f.plate(c - NEAR * 28.0 + UP * 4.4 * g, RIGHT, W.unit(-NEAR + UP * 0.9 * g), (5.0, 2.4, 10.0), "fish")
    for i in range(15):
        for j in range(5):
            f.plate(at(ox - 88.0 + 12.4 * i, oy - 28.0 + 1.4 * math.sin(0.9 * i + 0.8 * j), -26.0 + 13.0 * j), W.unit(UP + RIGHT * 0.12 * math.cos(0.9 * i)), RIGHT, (12.8, 3.6, 10.8), "shore")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def stripe_or_band():
    """Two snakes side by side, seen from above, each lying in slow bends: a viper, short and stout with a head like an arrowhead on a thin neck, slit eyes and a row of dark diamonds down its back, and a grass snake, long and slim with a small oval head no wider than its neck, round eyes and a collar."""
    f = Figure()

    def snake(x0, viper):
        A, N, L = (17.0, 40, 180.0) if viper else (17.0, 52, 200.0)
        def mid(t):
            return at(x0 + A * math.sin((9.6 if viper else 14.0) * t + (0.0 if viper else 0.4)) * min(1.0, 3.4 * t), L * (0.5 - t))
        def half(t):
            if viper:
                k = [(0.0, 5.0), (0.03, 9.0), (0.10, 21.0), (0.135, 18.0), (0.17, 9.0), (0.26, 15.0), (0.5, 20.0), (0.74, 15.0), (0.86, 7.0), (1.0, 1.8)]
            else:
                k = [(0.0, 4.6), (0.03, 8.4), (0.07, 10.0), (0.11, 8.6), (0.2, 8.6), (0.5, 11.0), (0.75, 8.0), (1.0, 1.6)]
            for (a, u), (b, v) in zip(k, k[1:]):
                if a <= t <= b:
                    return u + (v - u) * (t - a) / (b - a)
            return k[-1][1]
        way = sum(float(np.linalg.norm(mid((i + 1) / 200) - mid(i / 200))) for i in range(200))
        n = round(way / 5.4)
        for i in range(n):
            t = (i + 0.5) / n
            c, w = mid(t), half(t)
            d = W.unit(mid(min(1.0, t + 0.006)) - mid(max(0.0, t - 0.006)))
            e = W.unit(np.cross(d, NEAR))
            m = max(6, 2 * round(TAU * w / 11.0))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                across = w * math.cos(a)
                top = abs(math.sin(a)) > 0.15
                if viper and t > 0.19 and abs(math.sin(a)) > 0.3 and i % 6 < 3 and abs(across) < (0.26, 0.46, 0.26)[i % 6] * w:
                    continue                                     # diamonds down its back, left dark
                if not viper and top and (0.112 < t < 0.128):    # its collar, left dark
                    continue
                if top and (0.055 < t < 0.085 if viper else 0.035 < t < 0.062) and 0.45 < abs(math.cos(a)) < 0.85:
                    continue                                     # eyes
                f.plate(c + e * across + NEAR * 0.6 * w * math.sin(a), W.unit(e * math.cos(a) * 0.7 + NEAR * math.sin(a)), d, (TAU * w / m * 0.88, 2.8, way / n * 0.93), "snake")
        p = mid(0.0)                                             # a forked tongue
        string(f, [p + UP * 5.0, p + UP * 15.0], [2.4, 2.0], 0.8, "tongue", step=5.0)
        for g in (-1.0, 1.0):
            string(f, [p + UP * 17.0 + RIGHT * 1.4 * g, p + UP * 27.0 + RIGHT * 7.0 * g], [1.8, 1.4], 0.8, "tongue", step=5.0)
    snake(-46.0, True)
    snake(46.0, False)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def fluke_or_paddle():
    """A dugong and a manatee, one over the other, side on: the dugong with a snout turned down to the sea bed and a tail in two points like a whale's, the manatee rounder, with a blunt square face, nails on its flippers and a tail like one great round spoon."""
    f = Figure()

    def cow(oy, s, dugong):
        P = lambda x, y, z=0.0: at(s * x, oy + y, z)
        if dugong:
            way = [P(-66.0, 6.0), P(-48.0, 5.0), P(-22.0, 5.0), P(6.0, 5.0), P(32.0, 4.0), P(50.0, 2.0), P(62.0, -5.0), P(70.0, -17.0)]
            hs, hd = [5.0, 9.0, 17.0, 22.0, 19.0, 13.0, 12.0, 11.0], [6.0, 9.0, 16.0, 20.0, 18.0, 13.0, 12.0, 11.0]
        else:
            way = [P(-58.0, 0.0), P(-42.0, 2.0), P(-18.0, 4.0), P(10.0, 4.0), P(34.0, 2.0), P(50.0, 0.0), P(63.0, -2.0), P(74.0, -5.0)]
            hs, hd = [9.0, 14.0, 23.0, 26.0, 21.0, 15.0, 13.0, 12.0], [9.0, 13.0, 21.0, 24.0, 20.0, 15.0, 13.0, 12.0]
        eye = P(56.0, 4.0) if dugong else P(59.0, 5.0)
        body(f, way, hs, hd, 24, 17, "cow", thick=3.0, skip=lambda p: math.hypot(float((p - eye) @ RIGHT), float((p - eye) @ UP)) < 5.0)
        m = way[-1]                                              # a bristled lip
        d = W.unit(way[-1] - way[-2])
        e = W.unit(np.cross(d, NEAR))
        for r, n in ((9.0, 10), (4.0, 5)):
            for k in range(n):
                a = TAU * k / n
                u = e * math.cos(a) + NEAR * math.sin(a)
                f.plate(m + d * 4.0 + u * r, d, W.unit(np.cross(d, u)), (4.6, 3.4, TAU * r / n * 0.86), "lip")
        for k in range(8):
            u = e * math.cos(TAU * k / 8) + NEAR * math.sin(TAU * k / 8)
            f.plate(m + d * 12.0 + u * 9.0, u, W.unit(d + u * 0.6), (1.5, 1.5, 8.0), "bristle")
        for g in (-1.0, 1.0):                                    # flippers
            b = P(34.0, -9.0, 17.0 * g)
            v = W.unit(at(-s * 0.35, -0.80, 0.55 * g))
            w = W.unit(np.cross(v, NEAR * g))
            for i in range(6):
                q = (i + 0.5) / 6
                h = 13.0 * math.sin(math.pi * (0.24 + 0.62 * q)) ** 0.6 * (1.0 if not dugong else 1.0 - 0.4 * q)
                for t in (-1.0, 1.0):
                    f.plate(b + v * 34.0 * q + w * t * h * 0.27, W.unit(np.cross(v, w)), v, (h * 0.50, 3.4, 5.2), "flipper")
            if not dugong:
                for t in (-1.0, 0.0, 1.0):
                    f.plate(b + v * 37.0 + w * t * 4.4, W.unit(np.cross(v, w)), v, (2.6, 3.0, 4.6), "nail")
        # the tail lies flat: tipped to the camera so that its outline shows
        T = W.unit(NEAR * 0.55 + UP * 0.84)
        r0 = way[0]
        if dugong:
            for g in (-1.0, 1.0):
                for i in range(7):
                    q = (i + 0.5) / 7
                    c = r0 - RIGHT * s * (4.0 + 24.0 * q - 3.0 * q * q) + T * g * (2.5 + 33.0 * q)
                    w = 23.0 * (1.0 - q) ** 0.75 + 4.0
                    m2 = max(1, round(w / 7.4))
                    for k in range(m2):
                        f.plate(c + RIGHT * (-s * (w * ((k + 0.5) / m2 - 0.5))), W.unit(np.cross(T, RIGHT)), RIGHT, (4.7, 3.6, w / m2 * 0.92), "fluke")
        else:
            R = 25.0
            for i in range(-6, 7):
                for j in range(-6, 7):
                    x, y = 4.7 * i, 4.7 * j
                    if math.hypot(x, y) < R:
                        f.plate(r0 - RIGHT * s * (24.0 + x) + T * y, W.unit(np.cross(T, RIGHT)), RIGHT, (4.4, 3.8, 4.4), "spoon")
    cow(38.0, 1.0, True)
    cow(-40.0, -1.0, False)
    for k in range(17):                                          # the meadow they came for
        x, z = -84.0 + 10.5 * k, 22.0 * math.sin(2.3 * k)
        h = 17.0 + 6.0 * math.sin(1.7 * k)
        for g in (-1.0, 1.0):
            string(f, [at(x + 2.0 * g, -90.0, z), at(x + 4.0 * g, -90.0 + h * 0.6, z), at(x + 9.0 * g, -90.0 + h, z)], [3.6, 3.4, 2.0], 0.6, "grass", step=6.4)
    for i in range(15):
        for j in range(5):
            f.plate(at(-86.0 + 12.4 * i, -94.0 + 1.6 * math.sin(0.8 * i + j), -26.0 + 13.0 * j), UP, RIGHT, (12.8, 4.0, 10.8), "sand")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "PaddleOrRudder": (paddle_or_rudder, "A beaver over an otter, side on: a round back, long teeth and a flat paddle of a tail, a long low body and a fish", "One works all night on the house. The other is on holiday in it. Each element is its own plant."),
    "ArrowOrOval": (stripe_or_band, "A viper beside a grass snake, from above: an arrow of a head and diamonds down its back, a small oval head with a collar", "Only one of them would like you to be afraid. The other is hoping. Each element is its own plant."),
    "FlukeOrPaddle": (fluke_or_paddle, "A dugong over a manatee and a meadow of sea grass: a tail in two points like a whale's, a tail like a round spoon", "Sailors fell in love with one of them, and nobody will say which. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
