#!/usr/bin/env python3
"""Lessons on a wall: one seed leaf or two, sea lion or seal, monkey or ape."""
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
        return s and near > min(4.4, step * 0.9), near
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


def one_leaf_or_two():
    """The two great families of flowering plants side by side, root and all: on the left one with a single seed leaf, long blades with veins that run side by side, a flower in threes and a tuft of thread roots; on the right one with two seed leaves, broad leaves with veins like a net, a flower in fives and one deep root with branches."""
    f = Figure()

    def leaf(b, d, L, wide, part, long_ribs):
        """A leaf along d from b, seen flat on, with dark veins: along it, or out from the middle."""
        e = W.unit(np.cross(NEAR, d))
        n = max(5, int(L / 6.0))
        for i in range(n):
            q = (i + 0.5) / n
            ww = wide * math.sin(math.pi * (0.07 + 0.86 * q) ** (0.8 if long_ribs else 0.66))
            if long_ribs:                                        # strips with air between them
                for t in (-1.5, -0.5, 0.5, 1.5):
                    f.plate(b + d * L * q + e * ww * 0.25 * t + NEAR * (-0.0016 * (L * q) ** 2), NEAR, d, (max(2.0, ww * 0.25 - 1.5), 2.8, L / n * 0.94), part)
            else:
                f.plate(b + d * L * q + NEAR * 1.0, NEAR, d, (2.6, 3.4, L / n * 0.94), "rib")
                for g in (-1.0, 1.0):
                    v = W.unit(d * 0.62 + e * g)
                    f.plate(b + d * L * q + e * g * (1.8 + ww * 0.25) + d * ww * 0.12, W.unit(NEAR + e * g * 0.25), v, (4.4, 2.8, ww * 0.52), part)
    ground = -30.0
    # one
    x = -58.0
    string(f, [at(x, ground - 4.0), at(x + 1.0, 10.0), at(x, 74.0)], [6.4, 6.0, 5.0], 0.95, "stem", step=8.0)
    for y, a, L in ((-14.0, 2.50, 62.0), (4.0, 0.72, 60.0), (24.0, 2.22, 56.0)):
        leaf(at(x, y), at(math.cos(a), math.sin(a)), L, 17.0, "blade", True)
    c = at(x, 97.0, 4.0)
    for k in range(3):                                           # threes, twice over
        for off, w, L, z, part in ((0.0, 17.0, 31.0, 3.0, "petal"), (0.5, 11.0, 29.0, -3.0, "sepal")):
            a = TAU * (k + off) / 3 + math.pi / 2
            d = at(math.cos(a), math.sin(a))
            e = np.cross(NEAR, d)
            for i in range(5):
                q = (i + 0.5) / 5
                ww = w * math.sin(math.pi * (0.12 + 0.80 * q) ** 0.9)
                for g in (-1.0, 1.0):
                    f.plate(c + d * (6.0 + L * q) + e * g * ww * 0.27 + NEAR * (z - 0.010 * (L * q) ** 2), W.unit(NEAR + d * 0.2), d, (ww * 0.47, 2.8, L / 5 * 0.93), part)
    for k in range(3):
        a = TAU * (k + 0.5) / 3 + math.pi / 2
        string(f, [c + NEAR * 5.0, c + at(8.0 * math.cos(a), 8.0 * math.sin(a), 13.0)], [2.8, 3.4], 0.9, "anther", step=5.0)
    for k in range(11):                                          # thread roots
        v = (k - 5) / 5.0
        z = 10.0 * math.cos(2.4 * k)
        r = at(x + 4.0 * v, ground - 6.0, z * 0.2)
        L = 66.0 - 16.0 * abs(v)
        string(f, [r, r + at(17.0 * v, -L * 0.34, z * 0.6), r + at(29.0 * v + 3.0 * math.sin(3 * k), -L * 0.7, z), r + at(33.0 * v, -L, z)], [3.4, 3.2, 2.8, 2.0], 0.95, "root", step=7.4)
    # two
    x = 58.0
    string(f, [at(x, ground - 4.0), at(x - 1.0, 10.0), at(x, 74.0)], [7.0, 6.4, 5.0], 0.95, "stem", step=8.0)
    for g in (-1.0, 1.0):                                        # the seed leaves, thick, low and a pair
        c0 = at(x + 17.0 * g, -10.0, 0.0)
        string(f, [at(x + 2.0 * g, -18.0), at(x + 11.0 * g, -13.0)], [4.0, 4.0], 0.9, "stem", step=5.0)
        shell(f, c0 + at(4.0 * g, 6.0), W.unit(at(g, 0.7)), W.unit(at(-0.7 * g, 1.0)), NEAR, 15.0, 4.4, 9.0, 6, 11, "seed leaf", thick=2.8)
    for y, a, L in ((14.0, 2.62, 52.0), (14.0, 0.52, 52.0), (40.0, 2.62, 38.0), (40.0, 0.52, 38.0)):
        d = at(math.cos(a), math.sin(a))
        string(f, [at(x, y), at(x, y) + d * 11.0], [3.6, 3.4], 0.95, "stem", step=6.0)
        leaf(at(x, y) + d * 12.0, d, L, 32.0 if L > 40 else 24.0, "leaf", False)
    c = at(x, 97.0, 4.0)
    for k in range(5):
        a = TAU * k / 5 + math.pi / 2
        d = at(math.cos(a), math.sin(a))
        e = np.cross(NEAR, d)
        for i in range(4):
            q = (i + 0.5) / 4
            ww = 22.0 * math.sin(math.pi * (0.16 + 0.66 * q))
            for g in (-1.0, 1.0):
                f.plate(c + d * (7.0 + 22.0 * q) + e * g * ww * 0.27 + NEAR * (2.0 - 2.0 * (k % 2)), W.unit(NEAR + d * 0.2), d, (ww * 0.46, 2.8, 5.0), "petal")
    for k in range(5):
        a = TAU * (k + 0.5) / 5 + math.pi / 2
        string(f, [c + NEAR * 5.0, c + at(6.4 * math.cos(a), 6.4 * math.sin(a), 13.0)], [2.6, 3.2], 0.9, "anther", step=5.0)
    string(f, [at(x, ground - 6.0), at(x + 1.0, -62.0), at(x - 1.0, -90.0), at(x + 1.0, -112.0)], [11.0, 9.0, 5.4, 2.4], 0.95, "root", step=7.4)
    for k in range(8):                                           # and what branches off it
        g = 1.0 if k % 2 else -1.0
        r = at(x + 3.0 * g, -46.0 - 7.4 * k)
        L = 30.0 - 2.6 * k
        z = 9.0 * math.cos(2.0 * k)
        string(f, [r, r + at(g * L * 0.6, -8.0, z * 0.6), r + at(g * L, -20.0, z)], [3.4, 3.0, 2.0], 0.95, "root", step=6.4)
    for i in range(23):                                          # the ground
        for z in (-14.0, 0.0, 14.0):
            X = -110.0 + 10.0 * i
            if min(abs(X + 58.0), abs(X - 58.0)) < 6.0 and z == 0.0:
                continue
            f.plate(at(X, ground + 1.0 * math.sin(1.3 * i + z), z), UP, RIGHT, (12.4, 4.0, 9.2), "ground")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def ears_or_none():
    """A sea lion and a seal, one over the other: the sea lion sitting up on long front flippers like arms with its hind ones turned forward under it, a small ear on its head and its nose in the air, the seal lying flat on the ice like a sausage, a short flipper at its side and the hind pair trailing out behind."""
    f = Figure()
    # sitting up
    way = [at(-40.0, 14.0), at(-26.0, 20.0), at(-4.0, 30.0), at(14.0, 48.0), at(22.0, 70.0), at(28.0, 88.0)]
    body(f, way, [8.0, 14.0, 19.0, 20.0, 13.0, 9.0], [8.0, 14.0, 18.0, 18.0, 12.0, 8.6], 18, 16, "lion", thick=3.0)
    h = at(35.0, 101.0)
    d = W.unit(at(0.80, 0.60))
    n = W.unit(at(-0.60, 0.80))
    shell(f, h, d, n, NEAR, 15.0, 10.6, 10.0, 8, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 3.0, float((p - h) @ n) - 3.0) < 3.4)
    shell(f, h + d * 14.0 - n * 1.0, d, n, NEAR, 7.0, 6.0, 6.6, 4, 9, "muzzle", thick=2.6)
    for g in (-1.0, 1.0):
        e = h - d * 7.0 + n * 3.0 + NEAR * g * 10.0
        string(f, [e, e - d * 8.0 + NEAR * g * 5.0 + n * 2.0, e - d * 17.0 - n * 1.0 + NEAR * g * 6.0], [6.4, 6.0, 3.0], 0.6, "ear", step=5.0)
        for k in range(3):
            w = W.unit(NEAR * g - d * (0.1 + 0.25 * k) - n * 0.7)
            f.plate(h + d * 14.0 + w * 10.0, n, w, (1.8, 1.8, 10.0), "whisker")
        b = at(16.0, 42.0, 17.0 * g)                             # arms
        pts = [b, b + at(6.0, -18.0, 6.0 * g), b + at(12.0, -35.0, 9.0 * g), b + at(30.0, -39.0, 13.0 * g)]
        for s in (-1.0, 1.0):
            string(f, [p + RIGHT * s * 4.0 * k for p, k in zip(pts[:3], (1.0, 0.9, 0.9))], [8.0, 7.4, 7.4], 0.6, "flipper", step=6.4)
        for s in (-1.0, 0.0, 1.0):
            string(f, [pts[2] + NEAR * s * 4.0 - UP * 3.0, pts[3] + NEAR * s * 6.4 - RIGHT * 3.0 * abs(s)], [5.6, 4.0], 0.5, "flipper", step=6.0)
        b = at(-34.0, 10.0, 8.0 * g)                             # and feet that point forward
        for s in (-1.0, 0.0, 1.0):
            string(f, [b, b + at(12.0, -5.0, 6.0 * g + 3.0 * s), b + at(29.0, -6.0, 9.0 * g + 6.0 * s)], [6.0, 5.4, 3.6], 0.5, "flipper", step=6.0)
    # lying down
    o = -66.0
    way = [at(66.0, o), at(48.0, o + 2.0), at(20.0, o + 4.0), at(-14.0, o + 5.0), at(-40.0, o + 7.0), at(-54.0, o + 11.0)]
    body(f, way, [6.0, 13.0, 20.0, 22.0, 16.0, 12.0], [6.4, 14.0, 22.0, 24.0, 17.0, 12.0], 19, 17, "seal", thick=3.0)
    h2 = at(-65.0, o + 16.0)
    d = W.unit(at(-1.0, 0.16))
    n = W.unit(at(0.16, 1.0))
    shell(f, h2, d, n, NEAR, 14.0, 12.4, 12.4, 7, 15, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h2) @ d) - 4.0, float((p - h2) @ n) - 3.0) < 4.0)
    shell(f, h2 + d * 12.0 - n * 3.0, d, n, NEAR, 6.0, 5.6, 7.4, 4, 9, "muzzle", thick=2.6)
    for g in (-1.0, 1.0):
        for k in range(3):
            w = W.unit(NEAR * g + d * (0.2 + 0.3 * k) - n * 0.3)
            f.plate(h2 + d * 14.0 - n * 4.0 + w * 10.0, n, w, (1.8, 1.8, 10.0), "whisker")
        b = at(-28.0, o - 5.0, 19.0 * g)                         # one short paddle
        for s in (-1.0, 0.0, 1.0):
            string(f, [b + RIGHT * 4.4 * s, b + at(8.0 + 5.4 * s, -7.0, 8.0 * g), b + at(18.0 + 6.4 * s, -11.0, 11.0 * g)], [5.0, 5.0, 3.6], 0.6, "flipper", step=5.4)
        b = at(66.0, o, 4.0 * g)                                 # hind ones, soles together
        for s in (-1.0, 0.0, 1.0):
            string(f, [b, b + at(12.0, 3.0 + 3.0 * s, 3.0 * g), b + at(28.0, 7.0 + 9.0 * s, 4.0 * g)], [6.0, 5.4, 3.6], 0.5, "flipper", step=6.0)
    for i in range(12):                                          # a rock, and a floe
        for j in range(5):
            x, z = -58.0 + 11.4 * i, -26.0 + 13.0 * j
            f.plate(at(x, -1.0 - 3.0 * abs(math.sin(1.9 * i + 2.6 * j)), z), W.unit(UP + at(0.3 * math.sin(2.0 * i + j), 0.0, 0.3 * math.cos(1.7 * i - j))), RIGHT, (11.8, 6.0, 10.4), "rock")
    for i in range(17):
        for j in range(5):
            x, z = -92.0 + 11.6 * i, -30.0 + 15.0 * j
            if abs(x) > 86.0 and j in (0, 4):
                continue
            f.plate(at(x, o - 22.0, z), UP, RIGHT, (14.0, 5.4, 10.8), "floe")
            if j in (0, 4) or i in (0, 16):
                f.plate(at(x * 0.97, o - 31.0, z * 0.9), W.unit(NEAR * z + RIGHT * x * 0.1), UP, (10.8, 5.0, 9.4), "floe")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


MONKEY = [(-30, 16), (-36, 4), (-32, -8), (-36, -20), (-40, -30), (-26, -30), (-28, -18), (-20, -6), (-6, 0), (10, 2), (18, -4), (20, -18), (18, -30), (31, -30), (28, -16), (28, 2), (32, 14), (42, 12), (49, 17), (48, 24), (43, 29), (41, 38), (31, 41), (23, 36), (20, 26), (4, 24), (-16, 23)]


def tail_or_none():
    """A monkey and an ape on one branch: the monkey walking along the top of it on all fours with a tail longer than all the rest of it held up in a hook, the chimpanzee hanging underneath by two long arms, broad in the chest, its face to us between big round ears, and no tail at all."""
    f = Figure()
    # hanging below it, face to us
    c = at(8.0, -62.0)                                           # the middle of its chest
    hands = {-1.0: at(-34.0, 18.0, 6.0), 1.0: at(56.0, 21.0, 4.0)}
    body(f, [c + at(0.0, 20.0), c + at(0.0, 10.0), c + at(1.0, -4.0), c + at(1.0, -20.0), c + at(2.0, -31.0)], [15.0, 22.0, 21.0, 17.0, 9.0], [11.0, 15.0, 15.0, 13.0, 8.0], 10, 19, "ape", thick=3.0)
    h = c + at(1.0, 35.0, 9.0)
    dark = [h + at(6.0 * g, 2.0, 13.0) for g in (-1.0, 1.0)]
    shell(f, h, UP, RIGHT, NEAR, 16.0, 14.0, 13.0, 8, 15, "head", thick=2.8, skip=lambda p: float((p - h) @ NEAR) > 5.0 and any(math.hypot(float((p - e) @ RIGHT), float((p - e) @ UP)) < 4.4 for e in dark))
    mouth = h + at(0.0, -7.0, 12.0)                              # a wide muzzle, with a dark line for the mouth
    shell(f, mouth, UP, RIGHT, NEAR, 8.0, 11.0, 8.0, 6, 13, "muzzle", thick=2.6, skip=lambda p: float((p - mouth) @ NEAR) > 3.0 and abs(float((p - mouth) @ UP) + 2.0 - 0.03 * float((p - mouth) @ RIGHT) ** 2) < 1.6)
    string(f, [h + at(-11.0, 9.0, 14.0), h + at(0.0, 8.0, 17.0), h + at(11.0, 9.0, 14.0)], [4.0, 4.0, 4.0], 0.9, "brow", step=6.0)
    for g in (-1.0, 1.0):
        for r, m in ((8.4, 11), (4.0, 5)):                       # ears that stand out
            for k in range(m):
                a = TAU * k / m
                f.plate(h + at(21.0 * g + r * 0.8 * math.cos(a), 1.0 + r * math.sin(a), -6.0), NEAR, at(-math.sin(a), math.cos(a)), (3.8, 3.0, TAU * r / m * 0.84), "ear")
        s = c + at(20.0 * g, 14.0)                               # arms far longer than its legs
        w = hands[g]
        elbow = (s + w) / 2 + at(15.0 * g, -3.0)
        hose(f, [s, elbow, w - UP * 2.0], 9.0, 5.4, 11, "arm", around=8)
        for k in range(4):                                       # fingers over the branch
            string(f, [w + at(4.0 * (k - 1.5), 3.0, 4.0), w + at(4.0 * (k - 1.5), 13.0, 2.0), w + at(4.0 * (k - 1.5), 16.0, -7.0)], [3.0, 3.0, 2.6], 0.9, "finger", step=5.4)
        r = c + at(11.0 * g, -28.0, 2.0)                         # and the legs, short and bent
        hose(f, [r, r + at(17.0 * g, -9.0, 9.0), r + at(9.0 * g, -27.0, 5.0)], 8.4, 5.0, 6, "leg", around=8)
        foot = r + at(9.0 * g, -30.0, 6.0)
        for k in range(4):
            string(f, [foot, foot + at(3.4 * (k - 1.5), -8.0, 5.0)], [3.6, 2.8], 0.9, "toe", step=5.0)
    # up in a tree
    o = at(16.0, 58.0)
    shape(f, MONKEY, 16.0, 58.0, 1.0, "monkey", deep=10.0, holes=((36.0, 27.0, 3.0),))
    for g in (-1.0, 1.0):
        for i in range(6):
            a = TAU * i / 6
            f.plate(o + at(25.0 + 4.6 * math.cos(a), 30.0 + 4.6 * math.sin(a), 14.0 * g), NEAR * g, at(-math.sin(a), math.cos(a)), (3.4, 3.0, 4.4), "ear")
    a = o + at(22.0, 6.0, -13.0)
    string(f, [a, a + at(9.0, -18.0), a + at(15.0, -35.0)], [8.0, 6.4, 6.0], 0.9, "arm", step=7.0)
    a = o + at(-27.0, 0.0, -13.0)
    string(f, [a, a + at(9.0, -13.0), a + at(3.0, -29.0)], [9.0, 7.0, 6.0], 0.9, "leg", step=7.0)
    hose(f, [o + at(-33.0, 14.0), o + at(-50.0, 12.0), o + at(-68.0, 20.0), o + at(-78.0, 40.0), o + at(-70.0, 60.0), o + at(-52.0, 63.0), o + at(-45.0, 50.0), o + at(-54.0, 42.0)], 4.6, 3.0, 26, "tail", around=6)
    hose(f, [at(-104.0, 12.0), at(-60.0, 20.0), at(-10.0, 21.0), at(50.0, 20.0), at(104.0, 32.0)], 7.4, 5.0, 26, "branch", around=8)
    for x, y, a, L in ((-96.0, 14.0, 2.0, 24.0), (-84.0, 4.0, 4.4, 24.0), (94.0, 30.0, 1.2, 25.0), (104.0, 26.0, 0.1, 22.0), (82.0, 14.0, 5.2, 25.0), (-104.0, 5.0, 3.4, 20.0), (66.0, 24.0, 1.5, 20.0)):
        d = at(math.cos(a), math.sin(a), 0.2)
        e = W.unit(np.cross(NEAR, d))
        for i in range(4):
            q = (i + 0.5) / 4
            w = 14.0 * math.sin(math.pi * (0.1 + 0.8 * q))
            for g in (-1.0, 1.0):
                f.plate(at(x, y + 6.0) + d * L * q + e * g * w * 0.27, W.unit(NEAR + e * g * 0.3), d, (w * 0.46, 2.6, L / 4 * 0.92), "leaf")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "OneLeafOrTwo": (one_leaf_or_two, "Two flowering plants, root and all: one seed leaf, straight veins, threes and a tuft of roots; two seed leaves, netted veins, fives and one deep root", "Count the petals and you know the roots. Each element is its own plant."),
    "EarsOrNone": (ears_or_none, "A sea lion sitting up on its flippers over a seal lying flat on the ice", "One can walk and has ears for the applause. The other gets about like a sack. Each element is its own plant."),
    "TailOrNone": (tail_or_none, "A monkey walking a branch with its long tail in a hook, and a chimpanzee with none hanging under it by its arms", "The clever one lost its tail and has been looking for something to do with its hands. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
