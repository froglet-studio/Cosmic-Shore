#!/usr/bin/env python3
"""Four of a part once more, three tongues and four pairs of ears, and the floors of a rainforest."""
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


def profile(f, side, eye, ring, part, mid, reach, deep=9.0, step=4.9):
    """An animal's head in profile, both faces of it, bulging in the middle, with a round hole of radius ring for the eye."""
    def within(x, y):
        c, j = False, len(side) - 1
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                c = not c
            j = i
        return c
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int(min(xs) / step) - 1, int(max(xs) / step) + 2):
        for k in range(int(min(ys) / step) - 1, int(max(ys) / step) + 2):
            x, y = step * (i + 0.5), step * k
            if not within(x, y) or math.hypot(x - eye[0], y - eye[1]) < ring:
                continue
            z = 5.0 + deep * max(0.0, 1.0 - ((x - mid[0]) / reach[0]) ** 2) * max(0.0, 1.0 - ((y - mid[1]) / reach[1]) ** 2)
            for g in (-1.0, 1.0):
                f.plate(at(x, y, z * g), W.unit(NEAR * g + RIGHT * (x - mid[0]) * 0.008 + UP * (y - mid[1]) * 0.008), UP, (step * 0.94, 3.0, step * 0.94), part)


def three_tongues():
    """Three tongues out, each head from the side: a chameleon's under its tall helmet, shot to a fly on the end, a giraffe's long and curled about a leafy twig, and a coiled snake's forked and flickering."""
    f = Figure()
    eye = (-86.0, 88.0)
    profile(f, [(-122.0, 60.0), (-124.0, 82.0), (-120.0, 104.0), (-108.0, 122.0), (-98.0, 112.0), (-84.0, 105.0), (-66.0, 92.0), (-52.0, 81.0), (-54.0, 75.0), (-88.0, 72.0), (-88.0, 66.0), (-56.0, 66.0), (-62.0, 58.0), (-90.0, 49.0), (-108.0, 44.0)],
            eye, 12.4, "chameleon", (-92.0, 78.0), (40.0, 46.0))
    for g in (-1.0, 1.0):                                        # a turret of an eye in a dark ring
        shell(f, at(eye[0], eye[1], 11.0 * g), NEAR * g, UP, RIGHT, 9.0, 8.4, 8.4, 4, 11, "turret", thick=2.8)
    string(f, [at(-76.0, 69.0), at(-52.0, 71.0), at(-10.0, 80.0), at(34.0, 82.0), at(72.0, 78.0)], [5.4, 5.4, 4.4, 4.4, 5.0], 0.95, "tongue", step=6.4)
    shell(f, at(78.0, 78.0), RIGHT, UP, NEAR, 7.0, 8.0, 7.4, 4, 10, "tongue", thick=2.8)
    fly = at(97.0, 80.0)
    shell(f, fly, RIGHT, UP, NEAR, 12.0, 7.4, 7.4, 6, 11, "fly", thick=2.4)
    for g in (-1.0, 1.0):
        v = W.unit(RIGHT * 0.65 * g + UP * 0.8 + NEAR * 0.3 * g)
        for i in range(4):
            f.plate(fly + UP * 6.0 + v * (4.0 + 6.0 * i), NEAR, v, (5.0 + 1.8 * i, 2.2, 5.6), "wing")
        for k in (-1.0, 0.0, 1.0):
            string(f, [fly - UP * 6.0 + RIGHT * 5.0 * k + NEAR * 3.0 * g, fly - UP * 16.0 + RIGHT * 9.0 * k + NEAR * 8.0 * g], [2.0, 2.0], 0.9, "leg", step=5.0)
    eye = (-80.0, -34.0)                                         # the giraffe
    profile(f, [(-126.0, -126.0), (-84.0, -126.0), (-80.0, -60.0), (-58.0, -62.0), (-32.0, -73.0), (-24.0, -68.0), (-25.0, -57.0), (-46.0, -42.0), (-68.0, -24.0), (-82.0, -15.0), (-97.0, -16.0), (-107.0, -34.0)],
            eye, 7.4, "giraffe", (-86.0, -46.0), (56.0, 90.0))
    for g in (-1.0, 1.0):
        shell(f, at(eye[0], eye[1], 9.0 * g), NEAR * g, UP, RIGHT, 4.0, 3.4, 3.4, 2, 6, "eye", thick=2.4)
        string(f, [at(-88.0, -13.0, 5.0 * g), at(-90.0, 1.0, 6.0 * g)], [4.6, 4.6], 0.95, "horn", step=5.4)
        shell(f, at(-91.0, 6.0, 6.0 * g), UP, RIGHT, NEAR, 4.6, 5.0, 5.0, 3, 8, "horn", thick=2.4)
        string(f, [at(-99.0, -21.0, 8.0 * g), at(-112.0, -12.0, 13.0 * g), at(-122.0, -9.0, 15.0 * g)], [6.4, 9.0, 4.0], 0.6, "ear", step=5.4)
    string(f, [at(20.0, -122.0), at(17.0, -94.0), at(12.0, -66.0), at(11.0, -32.0)], [4.4, 4.0, 3.4, 2.4], 0.95, "twig", step=6.0)
    for k in range(9):
        s = 1.0 if k % 2 else -1.0
        if 2 <= k <= 5 and s < 0:
            continue
        o = at(19.0 - 1.1 * k, -114.0 + 10.0 * k)
        for i in range(2):
            v = W.unit(RIGHT * s + UP * 0.6)
            f.plate(o + v * (6.0 + 6.4 * i), NEAR, v, (6.4 - 1.6 * i, 2.4, 6.4), "leaf")
    string(f, [at(-26.0, -64.0), at(-10.0, -72.0), at(4.0, -72.0, 6.0), at(18.0, -66.0, 9.0), at(26.0, -72.0, 1.0), at(20.0, -82.0, -8.0), at(5.0, -84.0, -8.0), at(-1.0, -91.0, 1.0)], [7.0, 6.6, 6.0, 5.4, 4.8, 4.4, 4.0, 3.0], 0.7, "tongue", step=5.4)
    way = [at(76.0 + r * math.cos(a), -114.0 + 5.4 * a, r * 0.72 * math.sin(a)) for a, r in ((0.4 + 0.42 * i, 35.0 - 0.75 * i) for i in range(30))]      # the snake, in two turns
    way += [at(72.0, -36.0, 6.0), at(62.0, -20.0, 4.0), at(62.0, 0.0), at(74.0, 12.0)]
    hose(f, way, 4.4, 8.4, 58, "snake", around=9)
    eye = (92.0, 21.0)
    profile(f, [(66.0, 4.0), (66.0, 22.0), (78.0, 31.0), (94.0, 31.0), (110.0, 24.0), (117.0, 17.0), (92.0, 13.0), (92.0, 8.5), (114.0, 6.0), (104.0, -3.0), (84.0, -6.0)], eye, 5.6, "snake", (86.0, 14.0), (34.0, 24.0), deep=8.0, step=4.4)
    for g in (-1.0, 1.0):
        shell(f, at(eye[0], eye[1], 10.0 * g), NEAR * g, UP, RIGHT, 3.0, 2.4, 2.4, 2, 5, "eye", thick=2.4)
        string(f, [at(131.0, 13.0), at(139.0, 14.0 + 6.0 * g), at(147.0, 14.0 + 14.0 * g)], [3.0, 2.8, 2.2], 0.95, "tongue", step=5.0)
    string(f, [at(100.0, 10.6), at(116.0, 11.0), at(130.0, 13.0)], [3.4, 3.4, 3.2], 0.95, "tongue", step=5.4)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def four_ears():
    """Four heads all ears, looking at you: a hare's two long upright ones, an elephant's two great flaps with the trunk hanging between, a long-eared bat's as big as itself and ribbed, and a desert fox's wide pointed pair over a small sharp face."""
    f = Figure()

    def face(x, y, tall, wide, eyes, er, part, nose=True, chin=0.62):
        """A face to the front, narrower at the chin, with two round holes for eyes."""
        for i in range(-9, 10):
            for k in range(-9, 10):
                X, Y = 5.0 * i, 5.0 * k
                w = wide * (1.0 if Y > 0 else 1.0 + (chin - 1.0) * (-Y / tall) ** 1.3)
                q = (X / w) ** 2 + (Y / tall) ** 2
                if q > 1.0 or any(math.hypot(X - g * eyes[0], Y - eyes[1]) < er for g in (-1.0, 1.0)):
                    continue
                m = W.unit(NEAR + RIGHT * X * 0.022 + UP * Y * 0.018)
                f.plate(at(x + X, y + Y, 17.0 * math.sqrt(1.0 - q)), m, W.unit(UP - m * float(m @ UP)), (4.6, 3.0, 4.6), part)
        for g in (-1.0, 1.0):
            f.plate(at(x + g * eyes[0], y + eyes[1], 13.0), NEAR, UP, (3.0, 3.4, 3.4), "eye")
        if nose:
            shell(f, at(x, y - tall * 0.52, 17.0), NEAR, UP, RIGHT, 4.0, 3.6, 5.0, 3, 8, "nose", thick=2.6)

    def ear(o, v, L, prof, part, rib=0, cup=7.0, step=5.0, bend=0.0):
        """An ear from o along v, its half width prof over its length, edges raised, open to the front."""
        e = W.unit(np.cross(NEAR, v))
        n = int(L / 6.0)
        for i in range(n):
            q = (i + 0.5) / n
            w = float(np.interp(q, np.linspace(0, 1, len(prof)), prof))
            m = max(1, int(round(2 * w / step)))
            for k in range(m):
                u = (k + 0.5) / m * 2.0 - 1.0
                if rib and i % rib == rib - 1 and abs(u) < 0.62:
                    continue
                f.plate(o + v * L * q + e * (u * w + bend * q * q) + NEAR * cup * (u * u - 0.4), W.unit(NEAR - e * u * 0.8), v, (2 * w / m * 0.92, 2.8, L / n * 0.94), part)
    x, y = -60.0, 32.0                                           # the hare
    face(x, y, 30.0, 23.0, (13.0, 6.0), 5.4, "hare", chin=0.70)
    for g in (-1.0, 1.0):
        ear(at(x + 9.0 * g, y + 27.0), W.unit(UP + RIGHT * 0.17 * g), 70.0, [5.0, 9.4, 11.4, 10.4, 7.0, 2.4], "ear")
        for k in range(3):
            f.plate(at(x + 17.0 * g, y - 13.0 - 1.0 * k, 16.0), NEAR, W.unit(RIGHT * g + UP * (0.16 - 0.22 * k)), (1.8, 1.8, 20.0), "whisker")
    x, y = 62.0, 66.0                                            # the elephant
    face(x, y, 33.0, 21.0, (13.0, 3.0), 4.4, "elephant", nose=False, chin=0.62)
    string(f, [at(x, y - 24.0, 18.0), at(x, y - 46.0, 22.0), at(x + 2.0, y - 66.0, 20.0), at(x + 13.0, y - 78.0, 20.0)], [15.0, 12.4, 9.4, 7.0], 0.85, "trunk", step=5.8)
    for g in (-1.0, 1.0):
        for i in range(9):                                       # the flaps
            Y = 32.0 - 7.6 * i
            w = [27.0, 39.0, 43.0, 43.0, 40.0, 34.0, 26.0, 18.0, 9.0][i]
            m = max(2, int(round(w / 6.8)))
            for k in range(m):
                q = (k + 0.5) / m
                f.plate(at(x + g * (19.0 + w * q), y + Y + 4.0 * math.sin(math.pi * q), -4.0 + 10.0 * q * q), W.unit(NEAR - RIGHT * g * 0.3 * q), UP, (w / m * 0.93, 3.0, 7.0), "ear")
        string(f, [at(x + 12.0 * g, y - 24.0, 14.0), at(x + 17.0 * g, y - 40.0, 22.0), at(x + 14.0 * g, y - 53.0, 32.0)], [5.4, 4.6, 3.0], 0.95, "tusk", step=5.0)
    x, y = -62.0, -92.0                                          # the bat
    face(x, y, 22.0, 20.0, (9.4, 0.0), 4.4, "bat", nose=False, chin=0.80)
    shell(f, at(x, y - 13.0, 15.0), NEAR, UP, RIGHT, 5.0, 5.0, 6.4, 3, 9, "nose", thick=2.6)
    for g in (-1.0, 1.0):
        ear(at(x + 11.0 * g, y + 14.0), W.unit(UP + RIGHT * 0.36 * g), 74.0, [9.0, 16.4, 18.4, 16.4, 11.4, 4.0], "ear", rib=2, cup=10.0)
        string(f, [at(x + 11.0 * g, y + 17.0, 12.0), at(x + 15.0 * g, y + 32.0, 14.0), at(x + 18.0 * g, y + 43.0, 13.0)], [6.0, 4.0, 2.0], 0.9, "tragus", step=5.0)
    x, y = 62.0, -86.0                                           # the fox
    face(x, y, 26.0, 27.0, (9.0, 3.0), 4.6, "fox", chin=0.26)
    for g in (-1.0, 1.0):
        ear(at(x + 15.0 * g, y + 15.0), W.unit(UP + RIGHT * 0.50 * g), 60.0, [13.0, 17.0, 16.0, 12.4, 7.4, 1.8], "ear", cup=9.0)
        for k in range(2):
            f.plate(at(x + 14.0 * g, y - 13.0 - 1.0 * k, 14.0), NEAR, W.unit(RIGHT * g + UP * (0.06 - 0.24 * k)), (1.8, 1.8, 18.0), "whisker")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def rain_floors():
    """The floors of a rainforest cut like a house: one giant standing over all with an eagle above it, a closed roof of round crowns with a toucan and a monkey hung by its tail, thin young palms in the half dark, and on the floor ferns, a toadstool and a jaguar walking among great buttress roots."""
    f = Figure()
    for i in range(3):
        for k in range(21):
            f.plate(at(-105.0 + 10.4 * k, -126.0 + 2.0 * math.sin(k * 1.3 + i), -14.0 + 14.0 * i), UP, RIGHT, (12.6, 3.6, 9.2), "floor")
    gx = 26.0                                                    # the giant
    hose(f, [at(gx, -122.0), at(gx + 1.0, -60.0), at(gx, 20.0), at(gx, 74.0)], 6.4, 5.0, 25, "trunk", around=9)
    for k in range(6):
        a = TAU * (k + 0.25) / 6
        v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.8
        for i in range(4):
            f.plate(at(gx, -118.0 + 7.6 * i) + v * (12.0 + 3.0 * (3 - i)), W.unit(np.cross(v, UP)), W.unit(v), (7.0, 3.0, 5.0 + 6.4 * (3 - i)), "root")

    def crown(x, y, a, b, part, lumps):
        """A crown of round lumps, closed all round, each lump's inner tiles left out."""
        L = [(x + p * a, y + q * b, z * a * 0.5, s * b) for p, q, z, s in lumps]
        for ix, (cx, cy, cz, s) in enumerate(L):
            n = max(4, int(math.pi * s / 9.0))
            for i in range(n):
                t = math.pi * (i + 0.5) / n
                rr = s * math.sin(t)
                m = max(3, int(TAU * rr / 9.6))
                for k in range(m):
                    c = TAU * (k + 0.5 * (i % 2)) / m
                    v = RIGHT * math.cos(c) * math.sin(t) + NEAR * math.sin(c) * math.sin(t) + UP * math.cos(t)
                    q = at(cx, cy, cz) + v * s
                    if any(np.linalg.norm(q - at(*o[:3])) < o[3] * 0.96 for jx, o in enumerate(L) if jx != ix):
                        continue
                    nn = W.unit(v + RIGHT * 0.22 * math.sin(k * 2.1 + i) + UP * 0.22 * math.cos(k * 1.3 + i))
                    f.plate(q, nn, W.unit(np.cross(nn, RIGHT * 0.3 + UP * 0.2 + NEAR)), (8.4, 3.2, 8.4), part)
    big = ((-0.62, 0.0, 0.2, 0.72), (0.0, 0.34, -0.1, 0.90), (0.62, 0.0, 0.1, 0.72), (0.0, -0.20, 0.7, 0.62))
    small = ((-0.50, -0.06, 0.1, 0.74), (0.10, 0.28, 0.0, 0.82), (0.58, -0.10, 0.1, 0.66))
    crown(gx, 92.0, 52.0, 27.0, "giant", big)
    for g, x, y in ((-1.0, -28.0, 78.0), (1.0, 28.0, 80.0)):
        string(f, [at(gx, 58.0), at(gx + x * 0.6, 68.0), at(gx + x, y + 6.0)], [5.4, 4.6, 3.6], 0.95, "bough", step=6.0)
    for x, y, a, b in ((-88.0, 14.0, 27.0, 21.0), (-32.0, 22.0, 25.0, 21.0), (84.0, 16.0, 30.0, 22.0)):      # the roof
        crown(x, y, a, b, "roof", small)
        hose(f, [at(x, -122.0), at(x + 2.0, -50.0), at(x, 28.0)], 3.4, 2.8, 17, "trunk", around=5)
    for x, y, s in ((56.0, -66.0, 0.94),):   # thin palms
        string(f, [at(x, -122.0, 8.0), at(x + 1.0, -92.0, 8.0), at(x, y, 8.0)], [4.0, 3.6, 3.4], 0.95, "palm", step=6.0)
        for k in range(8):
            c = TAU * (k + 0.3) / 8
            u = RIGHT * math.cos(c) + NEAR * math.sin(c) * 0.7
            o = at(x, y, 8.0)
            string(f, [o, o + u * 13.0 * s + UP * 9.0, o + u * 25.0 * s - UP * 3.0], [4.4, 6.4, 2.6], 0.5, "palm", step=5.8)
    ex, ey = -40.0, 104.0                                        # the eagle
    shell(f, at(ex, ey), W.unit(RIGHT + UP * 0.1), UP, NEAR, 14.0, 5.4, 5.4, 6, 9, "eagle", thick=2.4)
    for g in (-1.0, 1.0):
        for i in range(6):
            q = (i + 0.5) / 6
            v = W.unit(NEAR * g * 0.45 + UP * 0.50 - RIGHT * 0.30)
            f.plate(at(ex + 2.0, ey + 3.0) + v * (6.0 + 6.0 * i) + RIGHT * 6.0 * math.sin(math.pi * q), W.unit(np.cross(v, RIGHT)), RIGHT, (6.0, 2.4, 15.0 - 5.0 * q), "wing")
    for k in range(3):
        f.plate(at(ex - 18.0, ey - 1.0 + 0.6 * k, 4.4 * (k - 1)), UP, W.unit(-RIGHT + NEAR * 0.3 * (k - 1)), (4.0, 2.2, 13.0), "tail")
    tx, ty = -92.0, 52.0                                         # the toucan, on the roof
    shell(f, at(tx, ty), W.unit(UP + RIGHT * 0.5), RIGHT, NEAR, 11.0, 6.4, 6.4, 6, 10, "toucan", thick=2.4)
    shell(f, at(tx + 7.0, ty + 12.0), UP, RIGHT, NEAR, 6.0, 6.0, 5.4, 4, 9, "toucan", thick=2.4)
    string(f, [at(tx + 13.0, ty + 14.0), at(tx + 24.0, ty + 14.0), at(tx + 33.0, ty + 7.0)], [9.0, 8.4, 4.0], 0.8, "bill", step=5.0)
    string(f, [at(tx - 5.0, ty - 9.0), at(tx - 13.0, ty - 22.0)], [5.0, 4.0], 0.6, "toucan", step=6.0)
    mx, my = 62.0, -14.0                                         # the monkey, by its tail
    string(f, [at(58.0, 22.0, 9.0), at(66.0, 13.0, 9.0), at(62.0, 2.0, 9.0), at(mx, my + 8.0, 9.0)], [3.0, 3.0, 3.0, 3.4], 0.95, "tail", step=4.8)
    shell(f, at(mx, my - 3.0, 9.0), UP, RIGHT, NEAR, 12.0, 6.4, 6.0, 6, 10, "monkey", thick=2.4)
    shell(f, at(mx, my - 21.0, 10.0), UP, RIGHT, NEAR, 6.4, 6.4, 6.0, 4, 9, "monkey", thick=2.4)
    for g in (-1.0, 1.0):
        string(f, [at(mx + 5.0 * g, my - 11.0, 9.0), at(mx + 15.0 * g, my - 20.0, 11.0), at(mx + 12.0 * g, my - 34.0, 11.0)], [3.4, 3.0, 3.4], 0.95, "monkey", step=5.0)
        string(f, [at(mx + 5.0 * g, my + 6.0, 9.0), at(mx + 14.0 * g, my + 11.0, 11.0), at(mx + 19.0 * g, my - 0.0, 11.0)], [3.4, 3.0, 3.4], 0.95, "monkey", step=5.0)
    J = lambda a, b, z: at(-52.0 + 1.42 * a, -88.0 + 1.42 * b, z)                                      # the jaguar
    body(f, [J(-24.0, +3.0, 17.0), J(-6.0, +2.0, 17.0), J(+11.0, +5.0, 17.0)], [9.4, 11.4, 11.0], [8.0, 9.4, 9.0], 11, 13, "jaguar", thick=2.6)
    shell(f, J(+19.0, +7.0, 17.0), RIGHT, UP, NEAR, 12.0, 10.4, 9.4, 6, 12, "jaguar", thick=2.6)
    string(f, [J(-26.0, +5.0, 17.0), J(-39.0, -2.0, 17.0), J(-47.0, +7.0, 17.0)], [3.6, 3.2, 3.6], 0.95, "jaguar", step=5.0)
    for g in (-1.0, 1.0):
        f.plate(J(+15.0, +16.0, 17.0 + 6.0 * g), RIGHT, UP, (6.0, 3.0, 7.0), "ear")
        for x, s in ((-20.0, 5.0 * g), (9.0, -5.0 * g)):
            string(f, [J(x, -3.0, 17.0 + 4.0 * g), J(x + s * 0.6, -12.0, 17.0 + 6.0 * g), J(x + s, -22.0, 17.0 + 6.0 * g)], [7.4, 6.0, 6.4], 0.95, "jaguar", step=5.0)
    for x in (-98.0, 96.0):                                      # ferns
        for k in range(7):
            c = math.pi * (k + 0.5) / 7
            u = RIGHT * math.cos(c) + NEAR * (0.5 if k % 2 else -0.3)
            o = at(x, -122.0, 10.0)
            string(f, [o, o + u * 9.0 + UP * 15.0, o + u * 21.0 + UP * 15.0], [3.4, 6.4, 3.0], 0.5, "fern", step=5.6)
    string(f, [at(74.0, -122.0, 14.0), at(74.0, -108.0, 14.0)], [4.0, 3.6], 0.95, "toadstool", step=5.0)
    crown(74.0, -104.0, 10.0, 9.0, "toadstool", ((0.0, 0.0, 0.0, 1.0),))
    lit(f, clear=20.0, far=175.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "ThreeTongues": (three_tongues, "three mouths open: one shot like an arrow, one curled about a twig, one split and tasting the air",
        "Nobody is being rude. Each element is its own plant."),
    "FourEars": (four_ears, "four small faces under what they listen with: two tall spoons, two great sails, two ribbed trumpets, two wide points",
        "Say it quietly, they all heard. Each element is its own plant."),
    "RainFloors": (rain_floors, "a house of leaves with four floors and no stairs, somebody on each of them",
        "The rain takes ten minutes to reach the ground. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
