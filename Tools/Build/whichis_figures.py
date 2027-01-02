#!/usr/bin/env python3
"""Lessons on a wall: ostrich or emu, hawk or falcon, porcupine or hedgehog."""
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


OSTRICH = [(-40, 20), (-50, 30), (-58, 26), (-52, 12), (-46, 0), (-30, -14), (-8, -18), (14, -12), (26, 0), (32, 14), (28, 24), (10, 32), (-16, 32)]
EMU = [(-30, 28), (-46, 18), (-56, 0), (-60, -20), (-52, -22), (-44, -12), (-38, -24), (-28, -14), (-20, -26), (-8, -15), (2, -24), (12, -10), (24, -8), (34, 6), (36, 18), (24, 28), (0, 34)]


def two_toes():
    """An ostrich and an emu side by side, side on: the ostrich with a black ball of plumes, a fan of tail, a neck and legs as bare as sticks and two toes to a foot, the emu with a haystack of hanging feathers, feathers half way up its neck and three toes."""
    f = Figure()
    for side, ox, oy, k, s, ostrich in ((OSTRICH, -60.0, 6.0, 1.0, 1.0, True), (EMU, 66.0, -8.0, 0.88, -1.0, False)):
        shape(f, side, ox, oy, k, "body", deep=22.0, flip=s)
        P = lambda x, y, z=0.0: at(ox + s * k * x, oy + k * y, z)
        foot = -92.0
        for g, a in ((-1.0, 13.0), (1.0, -11.0)):                # legs: thigh, shank, foot
            hip, knee, ankle = P(-4.0, -12.0, 9.0 * g), P(5.0 + a * 0.5, -32.0, 9.0 * g), P(-7.0 + a, -58.0, 9.0 * g)
            toe = at(ox + s * (3.0 + a), foot + 5.0, 9.0 * g)
            hose(f, [hip, knee], 9.0, 6.0, 3, "thigh", around=8)
            hose(f, [knee, ankle, toe], 3.8, 2.8, 9, "leg", around=6)
            for w in ((0.0, 0.55) if ostrich else (-0.5, 0.0, 0.5)):
                L = 22.0 if w == 0.0 else 14.0
                d = W.unit(at(s, -0.12, w * g if ostrich else w))
                string(f, [toe - UP * 2.0, toe - UP * 3.0 + d * L * 0.6, toe - UP * 4.0 + d * L], [7.0, 5.6, 3.0], 0.7, "toe", step=6.0)
        # neck and head
        way = [P(24.0, 14.0), P(38.0, 24.0), P(40.0, 44.0), P(35.0, 66.0), P(39.0, 84.0)] if ostrich else [P(28.0, 16.0), P(43.0, 28.0), P(44.0, 48.0), P(41.0, 66.0), P(46.0, 80.0)]
        hose(f, way, 6.0 if ostrich else 8.6, 3.6 if ostrich else 4.4, 15, "neck", around=7)
        h = way[-1] + at(s * 3.0, 6.0)
        eye = h + at(s * 1.0, 2.0)
        shell(f, h, UP, RIGHT, NEAR, 8.6, 11.5, 8.0, 6, 13, "head", thick=2.6, skip=lambda p: math.hypot(float((p - eye) @ RIGHT), float((p - eye) @ UP)) < 3.4)
        for y in (0.0, -4.6):
            string(f, [h + at(s * 13.6, y), h + at(s * 20.0, y - 0.6), h + at(s * 29.0, y * 0.6 - 2.4)], [8.4, 7.0, 3.6], 0.42, "bill", step=4.4)
        for j in range(0 if ostrich else 7):                     # bristles on its crown
            u = W.unit(at(-s * (0.9 - 0.25 * j), 1.0, 0.4 * math.sin(3.0 * j)))
            f.plate(h + u * 13.0, NEAR, u, (1.8, 1.8, 8.0), "bristle")
        if ostrich:                                              # plumes: tail and wing
            for j in range(9):
                a = math.radians(120.0 + 13.0 * j)
                b = P(-42.0, 19.0, 6.0 * math.sin(2.4 * j))
                d = at(math.cos(a), math.sin(a) * 0.9)
                string(f, [b, b + d * 13.0, b + d * 24.0 - UP * 3.0, b + d * 31.0 - UP * 10.0], [6.0, 7.6, 7.0, 4.0], 0.6, "plume", step=6.4)
            for g in (-1.0, 1.0):
                for j in range(7):
                    b = P(18.0 - 6.0 * j, 17.0 + 0.8 * j, 26.0 * g)
                    string(f, [b, b + at(-11.0, -9.0, 3.0 * g), b + at(-20.0, -23.0, 0.0)], [6.4, 7.0, 3.6], 0.5, "wing", step=6.4)
        else:                                                    # a coat that hangs
            for g in (-1.0, 1.0):
                for i in range(13):
                    x = 26.0 - 6.4 * i
                    top = 27.0 - 0.012 * (x - 4.0) ** 2
                    for q, L in ((0.0, 22.0), (1.0, 21.0)):
                        b = P(x + 3.0 * q, top - 4.0 - 19.0 * q, (13.0 + 12.0 * q) * g)
                        string(f, [b, b + at(-s * 3.0, -L * 0.5, 4.0 * g), b + at(-s * 5.0, -L, 3.0 * g)], [5.0, 5.4, 2.6], 0.6, "coat", step=6.2)
                for i in range(5):                               # up the neck too
                    b = P(43.0 + 0.4 * i, 28.0 + 7.6 * i, 7.0 * g)
                    string(f, [b, b + at(-s * 2.0, -8.0, 4.0 * g), b + at(-s * 2.0, -15.0, 4.0 * g)], [4.6, 4.6, 2.2], 0.6, "coat", step=5.6)
        for i in range(8):
            for j in range(5):
                f.plate(at(ox - 42.0 + 12.4 * i, foot - 3.0 + 1.1 * math.sin(1.4 * i + 2.0 * j), -28.0 + 14.0 * j), UP, RIGHT, (13.4, 4.0, 11.4), "ground")
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def fingers_or_points():
    """A hawk and a falcon overhead, one above the other, seen from below with their wings spread: the hawk broad, its wings ending in fingers and its tail an open fan, the falcon with long wings swept back to a point and a narrow tail."""
    f = Figure()

    def bird(oy, hawk):
        o = at(0.0, oy)
        body(f, [o + UP * y for y in (-24.0, -14.0, 2.0, 16.0, 25.0)], [5.0, 8.6, 11.0, 9.6, 6.0], [4.6, 7.4, 9.4, 8.0, 5.4], 11, 13, "body", thick=2.8)
        h = o + UP * 32.0
        shell(f, h, UP, RIGHT, NEAR, 9.0, 8.4, 7.6, 6, 12, "head", thick=2.6)
        string(f, [h + UP * 10.4, h + UP * 15.0 + NEAR * 2.0, h + UP * 18.0 + NEAR * 7.0], [7.0, 5.0, 2.6], 0.8, "bill", step=4.0)
        for g in (-1.0, 1.0):
            # leading edge out to the wrist and on to the tip, trailing edge back
            if hawk:
                lead = [(9.0, 20.0), (30.0, 31.0), (56.0, 34.0), (78.0, 26.0)]
                trail = [(9.0, -13.0), (30.0, -15.0), (56.0, -11.0), (78.0, -2.0)]
            else:
                lead = [(9.0, 20.0), (30.0, 34.0), (52.0, 31.0), (76.0, 10.0), (104.0, -24.0)]
                trail = [(9.0, -9.0), (30.0, -6.0), (52.0, -4.0), (76.0, -12.0), (104.0, -29.0)]
            def along(side, q):
                q = q * (len(side) - 1)
                i = min(len(side) - 2, int(q))
                r = q - i
                return np.array([side[i][0] + (side[i + 1][0] - side[i][0]) * r, side[i][1] + (side[i + 1][1] - side[i][1]) * r])
            n = 14 if hawk else 19
            for i in range(n):
                q = (i + 0.5) / n
                a, b = along(lead, q), along(trail, q)
                m = max(1, round(np.linalg.norm(a - b) / 8.4))
                wide = (lead[-1][0] - 9.0) / n
                for j in range(m):
                    if j % 3 == 2 and j < m - 1 and i % 2 == 0:  # bars across the feathers
                        continue
                    p = a + (b - a) * (j + 0.5) / m
                    lift = 9.0 * math.sin(math.pi * 0.5 * q)
                    f.plate(o + at(g * p[0], p[1], -lift), W.unit(NEAR + RIGHT * g * 0.14), W.unit(at(g * (b - a)[0], (b - a)[1])), (wide * 0.92, 3.0, np.linalg.norm(a - b) / m * 0.93), "wing")
                f.plate(o + at(g * a[0], a[1] + 1.6, -9.0 * math.sin(math.pi * 0.5 * q) + 3.4), NEAR, at(g, 0.2 if hawk else -0.4), (4.4, 5.0, wide * 1.02), "arm")
            if hawk:
                for j in range(6):                               # fingers
                    d = W.unit(at(g * 1.0, 0.62 - 0.27 * j, -0.10 - 0.02 * j))
                    b = o + at(g * 80.0, 23.0 - 5.0 * j, -10.0)
                    L = (24.0, 31.0, 34.0, 32.0, 27.0, 20.0)[j]
                    string(f, [b, b + d * L * 0.5, b + d * L], [5.6, 6.0, 3.4], 0.5, "finger", step=6.4)
            for k in (0.0, 1.0):                                 # feet folded under
                b = o + at(g * (4.4 + 2.4 * k), -16.0 - 6.0 * k, 9.0)
                f.plate(b, NEAR, UP, (4.0, 3.0, 6.0), "foot")
        for j in range(-4, 5):                                   # tail
            a = math.radians(-90.0 + (12.0 if hawk else 2.4) * j)
            L = 38.0 if hawk else 50.0
            b = o + at((1.4 if hawk else 2.0) * j, -21.0)
            d = at(math.cos(a), math.sin(a))
            for i in range(6):
                if (i == 4 and hawk) or (not hawk and i in (1, 3)) and j % 2 == 0:
                    continue
                r = L * (i + 0.5) / 6
                f.plate(b + d * r + NEAR * (0.8 if j % 2 else -0.8), NEAR, d, ((1.4 + 0.19 * r) if hawk else 2.0 + 0.045 * r, 2.8, L / 6 * 0.92), "tail")
    bird(62.0, True)
    bird(-56.0, False)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def quills_or_needles():
    """A porcupine and a hedgehog, one over the other, side on: the porcupine big, with a crest on its nape and a sheaf of quills as long as itself swept back in black and white bands, the hedgehog small, its whole back a dome of short needles and a long wet nose in front."""
    f = Figure()

    def beast(ox, oy, s, big):
        P = lambda x, y, z=0.0: at(ox + s * x, oy + y, z)
        if big:
            body(f, [P(-44.0, 4.0), P(-26.0, 8.0), P(0.0, 10.0), P(24.0, 8.0), P(42.0, 6.0), P(56.0, 1.0), P(66.0, -3.0)], [9.0, 18.0, 21.0, 18.0, 13.0, 10.0, 6.5], [9.0, 17.0, 20.0, 17.0, 13.0, 10.0, 7.0], 18, 15, "body", thick=3.0, skip=lambda p: math.hypot(float((p - P(53.0, 5.0)) @ RIGHT), float((p - P(53.0, 5.0)) @ UP)) < 3.6)
        else:
            body(f, [P(-32.0, -8.0), P(-18.0, -4.0), P(2.0, -3.0), P(20.0, -4.0), P(32.0, -8.0), P(43.0, -12.0), P(53.0, -13.0)], [9.0, 14.0, 16.0, 14.0, 9.6, 6.6, 3.6], [9.0, 14.0, 16.0, 14.0, 9.6, 6.6, 3.6], 14, 11, "body", thick=2.8, skip=lambda p: math.hypot(float((p - P(35.0, -6.0)) @ RIGHT), float((p - P(35.0, -6.0)) @ UP)) < 3.0)
        nose = P(69.0, -2.0) if big else P(56.0, -13.0)
        shell(f, nose, UP, RIGHT, NEAR, 4.4, 4.4, 5.0, 3, 8, "nose", thick=2.4)
        for g in (-1.0, 1.0):
            e = P(43.0, 13.0, 11.0 * g) if big else P(27.0, 5.0, 10.0 * g)
            for k in range(6):
                a = TAU * k / 6
                f.plate(e + at(4.6 * math.cos(a), 4.6 * math.sin(a), 2.0 * g), W.unit(NEAR * g), at(-math.sin(a), math.cos(a)), (3.6, 2.6, 4.4), "ear")
            for x, w in (((-24.0, 6.6), (24.0, 6.0)) if big else ((-16.0, 4.6), (18.0, 4.4))):
                y0, y1 = (-6.0, -27.0) if big else (-14.0, -26.0)
                hose(f, [P(x, y0, 9.0 * g), P(x + 2.0, (y0 + y1) / 2, 10.0 * g), P(x + 2.0 * g, y1, 10.0 * g)], w, w * 0.8, 4, "leg", around=7)
                string(f, [P(x + 2.0 * g, y1 - 1.0, 10.0 * g), P(x + 9.0 + 2.0 * g, y1 - 2.0, 10.0 * g)], [7.0, 5.0], 0.6, "foot", step=5.0)
            for j in range(3 if big else 0):
                w = W.unit(at(s * 0.2, 0.3 - 0.3 * j, g))
                f.plate((P(62.0, -4.0) if big else P(48.0, -13.0)) + w * 13.0, UP, w, (1.6, 1.6, 12.0), "whisker")
        if big:
            for i in range(9):                                   # long quills, banded
                for k in range(7):
                    b = (k - 3.0) * 0.40
                    x = 14.0 - 7.4 * i
                    root = P(x, 10.0 + 17.0 * math.cos(b), 19.0 * math.sin(b))
                    L = 34.0 + 5.0 * i - 6.0 * abs(b)
                    lean = 0.50 + 0.10 * i
                    d = W.unit(at(-s * lean, 1.0 * math.cos(b) + 0.05, math.sin(b) * 0.9))
                    for t in range(5):
                        if (t + i) % 4 == 3 and t < 4:
                            continue
                        f.plate(root + d * L * (t + 0.5) / 5, W.unit(np.cross(d, NEAR)), d, (2.9 - 0.3 * t, 2.9 - 0.3 * t, L / 5 * 0.94), "quill")
            for i in range(7):                                   # and its crest
                for z in (-1.0, 0.0, 1.0):
                    root = P(42.0 - 5.0 * i, 21.0 + 0.8 * i, 6.0 * z)
                    d = W.unit(at(-s * (0.35 + 0.12 * i), 1.0, 0.22 * z))
                    string(f, [root, root + d * 14.0, root + d * 26.0 - at(s * 6.0, 2.0)], [2.2, 2.0, 1.4], 0.9, "crest", step=8.0)
        else:
            for i in range(13):                                  # short needles, all over
                x = 24.0 - 4.8 * i
                rr = 17.0 * math.sqrt(max(0.05, 1.0 - ((x + 4.0) / 36.0) ** 2))
                for k in range(11):
                    b = (k - 5.0 + 0.5 * (i % 2)) * 0.31
                    u = at(s * (x + 4.0) / 60.0 - s * 0.32, math.cos(b), math.sin(b))
                    root = P(x, -4.0 + rr * math.cos(b), rr * math.sin(b))
                    d = W.unit(u)
                    f.plate(root + d * 5.0, W.unit(np.cross(d, NEAR + UP * 0.3)), d, (2.9, 2.9, 13.0), "needle")
        gy = oy + (-32.0 if big else -31.0)
        for i in range(15 if big else 12):
            for z in ((-14.0, -3.0, 8.0) if big else (-26.0, -13.0, 0.0, 13.0, 26.0)):
                x = ((-92.0 + 11.6 * i) if big else (-64.0 + 11.6 * i)) 
                f.plate(at(ox + s * x, gy + 1.0 * math.sin(1.3 * i + z), z), UP, RIGHT, (12.4, 3.6, 10.8), "ground")
    beast(10.0, 28.0, 1.0, True)
    beast(0.0, -56.0, -1.0, False)
    lit(f, clear=20.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "TwoToes": (two_toes, "An ostrich beside an emu, side on: a ball of plumes on bare legs with two toes, a haystack of a coat with three", "One gave up its wings and a toe, and the other could not see why. Each element is its own plant."),
    "FingersOrPoints": (fingers_or_points, "A hawk above a falcon, wings spread, from below: broad wings with fingers and a fan of a tail, long ones drawn to a point", "One waits up there all day. The other is already past you. Each element is its own plant."),
    "QuillsOrNeedles": (quills_or_needles, "A porcupine over a hedgehog, side on: a sheaf of long banded quills and a crest, a dome of short needles and a long nose", "Hug neither, but one of them twice as much. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
