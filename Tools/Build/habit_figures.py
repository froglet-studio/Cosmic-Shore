#!/usr/bin/env python3
"""Creatures of habit: a swan with cygnets on its back, a panda at its bamboo, an elephant showering (FigureFlora).

    python3 Tools/Build/habit_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell, turn
from waterside_figures import P
from wild_figures import ROOM, UP
import world as W

np = W.np


def swan_cygnets():
    """A swan with its cygnets aboard: a long low body on the water, both wings arched up like a boat's sides, the neck in its great S with the bill turned down, two small round cygnets looking out from between the wings, and one swimming behind."""
    f = Figure()
    c = P(20.0, -86.0)
    shell(f, c, W.unit(RIGHT + UP * 0.06), UP, NEAR, 84.0, 33.0, 38.0, 9, 24, "body", thick=3.0)
    for i in range(3):                                           # the tail, tipped up
        for k in range(-1, 2):
            v = W.unit(RIGHT + UP * 0.42 + NEAR * 0.20 * k)
            f.plate(c + P(80.0, 9.0) + v * (6.0 + 10.0 * i) + NEAR * k * 8.0, W.unit(UP - RIGHT * 0.4), v, (9.0 - 1.4 * i, 3.4, 9.6), "tail")
    for e in (-1.0, 1.0):                                        # the wings, long feathers lapped and lifted at the tips
        for row in range(4 if e < 0 else 3):
            for k in range(7):
                q = (k + 0.5) / 7
                p = c + RIGHT * (-46.0 + 102.0 * q + 9.0 * row) + UP * (15.0 + 13.0 * row + 15.0 * math.sin(math.pi * q) + 9.0 * q * row * 0.5) + NEAR * e * (36.0 - 1.5 * row - 4.0 * q)
                v = W.unit(RIGHT + UP * (0.20 + 0.18 * row))
                f.plate(p, W.unit(NEAR * e + UP * 0.16), v, (14.4, 3.2, 17.0 + 2.0 * row), "wing")
    neck = [P(-46.0, -78.0), P(-84.0, -56.0), P(-92.0, -8.0), P(-68.0, 40.0), P(-62.0, 82.0), P(-88.0, 104.0)]
    m = 26
    pts = []
    for i in range(m + 1):                                       # one smooth S
        s = i / m * (len(neck) - 1)
        j = min(len(neck) - 2, int(s))
        u = s - j
        g = [neck[max(0, j - 1)], neck[j], neck[j + 1], neck[min(len(neck) - 1, j + 2)]]
        pts.append(0.5 * (2 * g[1] + (g[2] - g[0]) * u + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * u * u + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * u ** 3))
    for i in range(m):
        d = pts[i + 1] - pts[i]
        L = float(np.linalg.norm(d))
        d = d / L
        o = np.cross(NEAR, d)
        r = 13.0 - 6.4 * min(1.0, i / 12)
        for k in range(6):
            a = TAU * (k + 0.5 * (i % 2)) / 6
            s = o * math.cos(a) + NEAR * math.sin(a)
            f.plate((pts[i] + pts[i + 1]) / 2 + s * r, W.unit(s), d, (TAU * r / 6 * 0.90, 3.0, L * 0.94), "neck")
    h = P(-97.0, 101.0)
    x = W.unit(-RIGHT - UP * 0.42)
    shell(f, h, x, W.unit(np.cross(x, NEAR)), NEAR, 17.0, 11.4, 11.0, 6, 11, "head", thick=2.6)
    shell(f, h + x * 11.0 + UP * 8.0, RIGHT, UP, NEAR, 4.6, 4.6, 4.6, 3, 5, "knob", thick=2.4)
    string(f, [h + x * 11.0, h + x * 26.0, h + x * 39.0 - UP * 2.0], [11.0, 9.0, 7.0], 0.8, "bill", step=7.6)

    def cygnet(p, k, body):
        if body:
            shell(f, p - UP * 15.0 * k + RIGHT * 6.0 * k, RIGHT, UP, NEAR, 19.0 * k, 12.0 * k, 12.0 * k, 5, 9, "cygnet", thick=2.6)
        string(f, [p - UP * 13.0 * k + RIGHT * 2.0 * k, p - UP * 2.0], [9.0 * k, 8.0 * k], 0.95, "cygnet", step=6.0)
        shell(f, p + UP * 7.0 * k, RIGHT, UP, NEAR, 10.0 * k, 9.0 * k, 9.0 * k, 5, 9, "cygnet", thick=2.4)
        string(f, [p + UP * 6.0 * k - RIGHT * 9.0 * k, p + UP * 3.0 * k - RIGHT * 19.0 * k], [5.4 * k, 4.0 * k], 0.8, "bill", step=6.0)
    cygnet(P(50.0, 2.0, 8.0), 1.35, True)
    cygnet(P(98.0, 0.0, 6.0), 1.35, True)
    cygnet(P(146.0, -84.0, 26.0), 1.2, True)
    for r in range(3):                                           # the water, spreading behind
        rx, rz = 104.0 + 22.0 * r, 52.0 + 22.0 * r
        m = 20 + 4 * r
        for k in range(m):
            a = TAU * k / m
            p = P(26.0 + 5.0 * r + rx * math.cos(a), -104.0 - 1.0 * r, rz * math.sin(a))
            f.plate(p, UP, W.unit(RIGHT * -math.sin(a) * rx + NEAR * math.cos(a) * rz), (5.0, 3.0, 19.0), "ripple")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def panda_bamboo():
    """A panda at its bamboo: a round heavy body sat down with its feet out in front, a broad face with a dark patch round each eye and two round ears, a cane held in one paw, and jointed canes with narrow leaves standing behind."""
    f = Figure()
    b = P(-44.0, -72.0)
    shell(f, b, RIGHT, UP, NEAR, 48.0, 50.0, 41.0, 11, 20, "body", thick=3.2)
    h = b + P(4.0, 72.0, 16.0)

    def face(p):
        x, y = float((p - h) @ RIGHT), float((p - h) @ UP)
        e = abs(x)
        # the patches slope outward and down; the muzzle is left open round a nose
        patch = ((e - 17.0) * 0.8 + (y - 3.0) * 0.6) ** 2 / 52.0 + ((e - 17.0) * 0.6 - (y - 3.0) * 0.8) ** 2 / 120.0 < 1.0
        return patch or (e < 9.0 and -14.0 < y < -5.0) or (abs(y + 20.0 - 0.02 * x * x) < 2.6 and e < 11.0)
    shell(f, h, RIGHT, UP, NEAR, 43.0, 35.0, 31.0, 19, 38, "head", thick=2.8, skip=face)
    f.plate(h + P(0.0, -8.6, 31.0), NEAR, UP, (13.0, 6.0, 7.0), "nose")
    for e in (-1.0, 1.0):
        f.plate(h + P(16.0 * e, 4.0, 27.0), NEAR, UP, (5.0, 5.0, 5.0), "eye")
        q = h + P(33.0 * e, 33.0, -6.0)
        shell(f, q, RIGHT, UP, NEAR, 14.0, 14.0, 7.0, 5, 9, "ear", thick=3.0)
        leg = b + P(26.0 * e, -36.0, 30.0)                          # a leg straight out, sole up
        string(f, [leg - NEAR * 8.0, leg + P(9.0 * e, -2.0, 22.0)], [28.0, 25.0], 0.95, "leg", step=9.0)
        s = leg + P(11.0 * e, 2.0, 30.0)
        for k in range(8):
            a = TAU * k / 8
            f.plate(s + (RIGHT * math.cos(a) + UP * math.sin(a)) * 11.0, NEAR, RIGHT * math.cos(a) + UP * math.sin(a), (8.4, 4.0, 8.0), "sole")
        f.plate(s, NEAR, UP, (9.0, 4.0, 9.0), "sole")
    string(f, [b + P(38.0, 26.0, 14.0), b + P(62.0, 10.0, 34.0), b + P(44.0, 32.0, 50.0)], [23.0, 20.0, 17.0], 0.95, "arm", step=8.6)
    string(f, [b + P(-40.0, 24.0, 14.0), b + P(-60.0, -2.0, 28.0), b + P(-38.0, -14.0, 46.0)], [23.0, 20.0, 17.0], 0.95, "arm", step=8.6)

    def cane(a, z, w, joints, seed):
        for i in range(joints):
            p, q = a[0] + (a[1] - a[0]) * i / joints, a[0] + (a[1] - a[0]) * (i + 1) / joints
            d = W.unit(q - p)
            L = float(np.linalg.norm(q - p))
            for g in range(2):
                f.plate(p + d * L * (0.27 + 0.42 * g), NEAR, d, (w, w, L * 0.39), "cane")
            f.plate(q - d * L * 0.05, NEAR, d, (w * 1.45, w * 1.45, 3.6), "joint")
            if (i + seed) % 2 and i > 0:
                for e in (-1.0, 1.0):
                    if e * seed < 0 and i < joints - 1:
                        continue
                    v = W.unit(RIGHT * e * 0.95 + UP * 0.28)
                    for t in range(3):                           # three narrow leaves to a joint
                        u = W.unit(v + UP * (0.55 - 0.62 * t) + NEAR * 0.15 * (t - 1))
                        for g in range(4):
                            f.plate(q + u * (9.0 + 11.0 * g) - UP * 0.9 * g * g, W.unit(np.cross(u, NEAR) * 0.5 + NEAR), u, ((6.0, 9.4, 8.0, 4.4)[g], 2.6, 10.4), "leaf")
    for i in range(11):                                          # the ground they all come out of
        for j in range(3):
            f.plate(P(-138.0 + 25.0 * i + 8.0 * (j % 2), -136.0 + 3.0 * math.sin(i * 1.9 + j), -38.0 + 25.0 * j), W.unit(UP + RIGHT * 0.12 * math.sin(i * 2.7 + j)), RIGHT, (23.0, 6.0, 23.0), "ground")
    cane((P(38.0, -150.0, -34.0), P(56.0, 136.0, -30.0)), 0, 13.0, 7, 1)
    cane((P(98.0, -150.0, -18.0), P(92.0, 112.0, -22.0)), 0, 13.0, 6, 2)
    cane((P(-114.0, -150.0, -34.0), P(-124.0, 124.0, -30.0)), 0, 13.0, 7, -1)
    cane((b + P(66.0, -30.0, 56.0), b + P(12.0, 58.0, 54.0)), 0, 7.6, 3, 4)       # the one in its paw, up to its mouth
    lit(f)
    return f.finish(36.0, heart=ROOM)


def elephant_shower():
    """An elephant taking a shower: side on and knee deep, one great ear spread, short tusks, the trunk thrown up and back over its head, and water flying out of the end of it in a fan that falls along its back."""
    f = Figure()
    b = P(30.0, -76.0)
    shell(f, b, RIGHT, UP, NEAR, 72.0, 48.0, 40.0, 13, 26, "body", thick=3.4)
    for x, z in ((-42.0, 20.0), (-30.0, -20.0), (42.0, 20.0), (54.0, -20.0)):
        string(f, [b + P(x, -28.0, z), b + P(x, -62.0, z), b + P(x + 1.0, -90.0, z)], [32.0, 27.0, 28.0], 0.95, "leg", step=9.6)
    h = b + P(-86.0, 28.0)
    shell(f, h, RIGHT, UP, NEAR, 32.0, 36.0, 29.0, 11, 19, "head", thick=3.0,
          skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 14.0, float((p - h) @ UP) - 6.0) < 4.8)
    string(f, [h + P(18.0, -2.0), b + P(-56.0, 10.0)], [48.0, 56.0], 1.0, "neck", step=9.0)
    e = h + P(20.0, 4.0, 50.0)                                       # the ear, a broad ragged leaf
    for i in range(7):
        q = (i + 0.5) / 7
        y = 34.0 - 78.0 * q
        w = 52.0 * math.sin(math.pi * (0.16 + 0.76 * q)) ** 0.8
        m = 4
        for k in range(m):
            t = (k + 0.5) / m
            f.plate(e + P(-6.0 + w * t, y - 6.0 * t, 14.0 * t), W.unit(NEAR - RIGHT * 0.32), UP, (w / m * 0.98, 4.0, 11.0), "ear")
    trunk = [h + P(-24.0, 2.0), h + P(-54.0, -4.0), h + P(-66.0, 26.0), h + P(-48.0, 66.0), h + P(-14.0, 86.0)]
    m = 17
    last = None
    for i in range(m + 1):
        s = i / m * (len(trunk) - 1)
        j = min(len(trunk) - 2, int(s))
        u = s - j
        g = [trunk[max(0, j - 1)], trunk[j], trunk[j + 1], trunk[min(len(trunk) - 1, j + 2)]]
        p = 0.5 * (2 * g[1] + (g[2] - g[0]) * u + (2 * g[0] - 5 * g[1] + 4 * g[2] - g[3]) * u * u + (3 * g[1] - g[0] - 3 * g[2] + g[3]) * u ** 3)
        if last is not None:
            d = p - last
            L = float(np.linalg.norm(d))
            d = d / L
            o = np.cross(NEAR, d)
            r = 14.0 - 7.6 * i / m
            for k in range(7):
                a = TAU * (k + 0.5 * (i % 2)) / 7
                v = o * math.cos(a) + NEAR * math.sin(a)
                f.plate((p + last) / 2 + v * r, W.unit(v), d, (TAU * r / 7 * 0.92, 3.0, L * 0.93), "trunk")
        last = p
    for z in (-13.0, 15.0):
        string(f, [h + P(-22.0, -20.0, z), h + P(-42.0, -36.0, z), h + P(-62.0, -36.0, z)], [9.0, 7.6, 4.0], 0.95, "tusk", step=8.4)
    f.plate(h + P(-22.0, -34.0), W.unit(UP - RIGHT * 0.5), W.unit(RIGHT * -1.0 - UP * 0.4), (20.0, 6.0, 18.0), "jaw")
    string(f, [b + P(70.0, 12.0), b + P(84.0, -12.0), b + P(82.0, -40.0)], [6.0, 5.0, 4.4], 0.95, "tail", step=8.4)
    f.plate(b + P(82.0, -50.0), NEAR, UP, (10.0, 5.0, 13.0), "tail")
    for k in range(7):                                           # the spray, thrown back and falling
        a = 1.15 - 0.07 * k
        for i in range(10):
            t = 0.16 + 0.122 * i
            p = last + P((34.0 + 19.0 * k) * t, 78.0 * a * t - 74.0 * t * t, (k - 3) * 9.0 * t)
            v = W.unit(P(34.0 + 19.0 * k, 78.0 * a - 148.0 * t, 0.0))
            if p @ UP < -24.0:
                break
            f.plate(p, NEAR, v, (4.6, 4.0, 9.6 - 0.4 * i), "spray")
    for r in range(3):                                           # the pool
        rx, rz = 104.0 + 21.0 * r, 48.0 + 21.0 * r
        m = 21 + 4 * r
        for k in range(m):
            a = TAU * k / m
            f.plate(P(22.0 + rx * math.cos(a), -154.0, rz * math.sin(a)), UP, W.unit(RIGHT * -math.sin(a) * rx + NEAR * math.cos(a) * rz), (6.0, 3.4, 18.6), "ripple")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "SwanCygnets": (swan_cygnets, "a swan afloat with its wings arched and its neck in an S, two cygnets riding on its back and one swimming after",
        "The view is better from up there. Each element is its own plant."),
    "PandaBamboo": (panda_bamboo, "a round heavy animal sat among jointed canes, dark round the eyes, with a cane in its paw",
        "Lunch began at breakfast. Each element is its own plant."),
    "ElephantShower": (elephant_shower, "an elephant in a pool with its trunk thrown up and water falling in a fan along its back",
        "Stand back, or do not. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
