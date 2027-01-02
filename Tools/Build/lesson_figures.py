#!/usr/bin/env python3
"""A canyon with its river, light split by a prism, the tree inside the lungs and a waisted tower of straight lines (FigureFlora).

    python3 Tools/Build/lesson_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT
from wild_figures import ROOM, UP
import world as W

np = W.np
A = W.unit(RIGHT * 0.94 + NEAR * 0.34)
B = W.unit(NEAR * 0.94 - RIGHT * 0.34)


def line(f, p, q, face, wide, thick, part, step=9.2, fill=0.96, root=False):
    """One straight line of pieces from p to q; root makes its middle piece the one the figure hangs from."""
    d = q - p
    long = float(np.linalg.norm(d))
    if long < 2.0:
        return
    e = d / long
    n = max(1, round(long / step))
    for i in range(n):
        f.plate(p + d * (i + 0.5) / n, face, e, (wide, thick, long / n * fill), part, root=(root and i == n // 2))


def canyon():
    """A canyon in a square block of land, as a geography book cuts it: flat ground on top, a winding gap through it with walls stepped in ledges, a river along the bottom, and the beds of rock showing on the cut ends. The crystal hangs in the gap and you can fly the whole length of it."""
    f = Figure()
    ahead = W.unit(B * 0.93 + UP * 0.36)
    x = W.unit(A - ahead * float(A @ ahead))
    up = np.cross(ahead, x)
    up = up if float(up @ UP) > 0 else -up
    floor, half, edge = -48.0, 72.0, 86.0
    beds = [(11.0, 0.0), (11.0, 2.0), (11.0, 9.0), (11.0, 11.0), (11.0, 18.0), (11.0, 20.0), (11.0, 27.0)]
    top = floor + sum(h for h, _ in beds)
    first = True

    def bend(v):
        return 12.0 * math.sin(v / 23.0)
    m = 15
    s = 2 * half / m
    for side in (-1.0, 1.0):
        for i in range(m):
            v = -half + s * (i + 0.5)
            slope = math.atan(12.0 / 23.0 * math.cos(v / 23.0))
            along = W.unit(ahead * math.cos(slope) + x * math.sin(slope))
            face = np.cross(along, up)
            for j, (h, back) in enumerate(beds):          # the walls
                y = floor + 11.0 * j
                p = x * (bend(v) + side * (22.0 + back)) + ahead * v + up * (y + h / 2)
                near = first and float(np.linalg.norm(p)) < 45.0
                f.plate(p, face, along, (h * 0.96, 7.0, s / math.cos(slope) * 0.98), "wall", root=near)
                first = first and not near
            inner = bend(v) * side + 22.0 + beds[-1][1] + 4.5          # the ground on top, out to a straight edge
            n = max(1, round((edge - inner) / 9.8))
            for k in range(n):
                f.plate(x * side * (inner + (edge - inner) * (k + 0.5) / n) + ahead * v + up * top, up, ahead, ((edge - inner) / n * 0.96, 4.0, s * 0.96), "land")
        for end in (-1.0, 1.0):          # the cut ends, bed on bed
            for j, (h, back) in enumerate(beds):
                inner = bend(end * half) * side + 22.0 + back + 4.0
                n = max(1, round((edge - inner) / 12.0))
                for k in range(n):
                    f.plate(x * side * (inner + (edge - inner) * (k + 0.5) / n) + ahead * end * (half + 1.0) + up * (floor + 11.0 * j + 5.0 - (0.0 if j % 2 else 0.6)), ahead, x, (h * (0.95 if j % 2 else 0.62), 4.0, (edge - inner) / n * 0.98), "bed")
    for i in range(m + 3):          # the river, running out at both ends
        v = -half - s + s * i
        slope = math.atan(12.0 / 23.0 * math.cos(v / 23.0))
        along = W.unit(ahead * math.cos(slope) + x * math.sin(slope))
        for k in (-1, 0, 1):
            f.plate(x * (bend(v) + 9.0 * k) + ahead * v + up * (floor + 1.0 + 1.0 * math.sin(i * 1.9 + k)), up, along, (6.0, 2.6, s * 0.92), "water")
    return f.finish(13.0, heart=ROOM)


def split_light():
    """Light split by a prism: an upright three-sided block of glass drawn in its edges with the crystal inside, one white line of light coming in at the left, and seven lines fanning out on the right."""
    f = Figure()
    F = W.unit(NEAR * 0.95 + UP * 0.12 + RIGHT * 0.18)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    Y = Y if float(Y @ UP) > 0 else -Y
    r, deep = 56.0, 24.0
    pts = [X * r * math.cos(a) + Y * r * math.sin(a) for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 + 2 * TAU / 3)]
    for i in range(3):
        p, q = pts[i], pts[(i + 1) % 3]
        for z in (-deep / 2, deep / 2):
            line(f, p + F * z, q + F * z, F, 6.4, 6.4, "glass", root=(i == 0 and z > 0))
        line(f, p * 0.97 - F * (deep / 2 - 3.6), p * 0.97 + F * (deep / 2 - 3.6), W.unit(p), 6.0, 6.0, "glass", step=8.0)
    enter = (pts[0] + pts[1]) / 2 - Y * 3.0          # the middle of the left face
    leave = (pts[0] + pts[2]) / 2 - Y * 3.0
    line(f, enter - X * 74.0 - Y * 34.0, enter - X * 2.0, F, 6.0, 5.0, "white light")
    for k in range(7):
        a = math.radians(9.0 - 8.4 * k)
        d = X * math.cos(a) + Y * math.sin(a)
        start = leave + X * 4.0 + (pts[2] - pts[0]) * 0.036 * (k - 3)
        for i in range(9):
            t = 3.0 + 9.4 * i
            wide = min(9.0, 2.6 + 0.85 * i)
            f.plate(start + d * t + F * (1.2 * (k % 2)), F, d, (wide, 3.4, 8.8), "colour %d" % k)
    # and what happens inside the glass
    line(f, enter + X * 3.0, leave - X * 3.0 - Y * 0.0, F, 3.0, 3.0, "inside")
    return f.finish(13.0, heart=ROOM)


def lung_tree():
    """The tree inside the lungs: a ringed pipe coming down and forking in two, each branch forking again and again until it fills one of two rounded shapes standing side by side, their outlines drawn round them. The crystal is between them, where the heart would be."""
    f = Figure()
    F = W.unit(NEAR * 0.97 + UP * 0.10)
    X = W.unit(RIGHT - F * float(RIGHT @ F))
    Y = np.cross(X, F)
    Y = Y if float(Y @ UP) > 0 else -Y
    fork = Y * 27.0
    # the pipe, in rings
    for i in range(7):
        c = Y * (36.0 + 8.6 * i)
        for k in range(6):
            a = (k + 0.5) * TAU / 6
            o = X * math.cos(a) + F * math.sin(a)
            f.plate(c + o * 7.2, o, Y, (7.0, 3.0, 6.0), "pipe", root=(i == 0 and k == 0))

    def inside(p, side):
        u, v = float(p @ X) * side, float(p @ Y)
        return ((u - 50.0) / 33.0) ** 2 + ((v + 8.0) / 63.0) ** 2 < 0.80

    def twig(p, d, long, wide, deep, side, rng):
        q = p + d * long
        if not inside(q, side):          # turn back from the edge rather than cross it
            d = W.unit(d + (X * 50.0 * side - Y * 8.0 - p) / 34.0)
            q = p + d * long * 0.8
            if not inside(q, side):
                return
        line(f, p, q, F, wide, wide, "branch", step=8.6)
        if deep == 0:
            f.plate(q + d * 3.4, F, d, (5.6, 5.6, 5.6), "bud")
            return
        turn = rng.uniform(0.50, 0.74)
        out = (X * float(d @ Y) - Y * float(d @ X)) * side
        depth = F * rng.uniform(-0.40, 0.40)
        for z in (1.0, -1.0):
            twig(q, W.unit(d * math.cos(turn) + out * math.sin(turn) * z + depth * z), long * 0.84, max(2.4, wide * 0.76), deep - 1, side, rng)
    for side in (-1.0, 1.0):
        # the outline: rounded above, broad below, hollowed on the inner side
        m = 40
        rim = []
        for i in range(m + 1):
            a = i * TAU / m
            u, v = math.cos(a), math.sin(a)
            w = 35.0 * (1.0 - 0.26 * v) * (1.0 if u > 0 else 0.86)
            rim.append(X * side * (49.0 + w * u + (7.0 * v * -1 if u < 0 else 0.0)) + Y * (-8.0 + 66.0 * v))
        for i in range(m):
            line(f, rim[i], rim[i + 1], F, 3.4, 3.4, "outline", step=9.0)
    for side in (-1.0, 1.0):
        knee = X * 30.0 * side + Y * 10.0
        line(f, fork + X * 3.0 * side, knee, F, 7.0, 7.0, "branch", step=8.6)
        rng = np.random.default_rng(12)          # the same throw both sides, so that one mirrors the other
        twig(knee, W.unit(X * 0.42 * side - Y * 0.85), 19.0, 5.6, 4, side, rng)
        twig(knee, W.unit(X * 0.85 * side + Y * 0.10), 15.0, 5.0, 3, side, rng)
        twig(knee, W.unit(X * 0.40 * side + Y * 0.85), 17.0, 5.0, 3, side, rng)
    return f.finish(13.0, heart=ROOM)


def straight_curve():
    """A waisted tower made only of straight lines: two rings, one above and one below, joined by leaning rods that all lean one way and as many that lean the other, so that a smooth curved waist appears that no rod has. The crystal is in the waist."""
    f = Figure()
    up = W.unit(UP * 0.98 + B * 0.18)
    x = W.unit(A - up * float(A @ up))
    z = np.cross(x, up)
    r, tall, twist, n = 68.0, 80.0, math.radians(124), 18

    def ring(a, y, rr=r):
        return (x * math.cos(a) + z * math.sin(a)) * rr + up * y
    for y in (-tall, tall):
        m = round(TAU * r / 9.0)
        for i in range(m):
            a = i * TAU / m
            f.plate(ring(a, y), W.unit(ring(a, 0.0)), np.cross(up, W.unit(ring(a, 0.0))), (7.0, 6.0, TAU * r / m * 0.96), "ring")
    for way in (-1.0, 1.0):
        rr = r + 2.4 * way - 1.0
        for i in range(n):
            a = i * TAU / n + (0.5 * TAU / n if way > 0 else 0.0)
            p, q = ring(a, -tall + 5.0, rr), ring(a + twist * way, tall - 5.0, rr)
            mid = W.unit((p + q) / 2)
            line(f, p, q, mid, 3.4, 3.4, "leaning left" if way < 0 else "leaning right", step=9.4, root=(way < 0 and i == 0))
    return f.finish(13.0, heart=ROOM)


SPECIES = {
    "Canyon": (canyon, "a square block of land with a winding gap cut right through it, walls stepped in ledges and a river along the bottom",
        "The river did all of it and is not finished. Each element is its own plant."),
    "SplitLight": (split_light, "a three-sided block of glass with one line of light going in on the left and seven fanning out on the right",
        "It was all in there the whole time. Each element is its own plant."),
    "LungTree": (lung_tree, "a ringed pipe forking in two, each branch forking again and again until it fills one of two rounded shapes side by side",
        "In, and then out. That is all it asks. Each element is its own plant."),
    "StraightCurve": (straight_curve, "two rings joined by straight leaning rods, half one way and half the other, so that a curved waist appears that no rod has",
        "There is not one bend in it. Look again. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
