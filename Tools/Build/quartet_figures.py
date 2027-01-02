#!/usr/bin/env python3
"""Quartets: the four beasts that learned to fly, how the elephant got its trunk, and four heads with their horns."""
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


def eye(e0, r):
    """Cuts an eye right through a head seen from the side."""
    return lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < r


def four_wings():
    """The four beasts that learned to fly, seen from above with their wings out: a dragonfly with two pairs of netted panes, a pterosaur with a sail hung from one endless finger, a bird with fingers of feathers, and a bat with skin between its fingers."""
    f = Figure()

    def pane(ps, qs, rows, part, thick=2.4, gap=0.94, skip=None):
        """Fills between a front edge ps and a back edge qs."""
        n = len(ps)
        for i in range(n - 1):
            a0, a1, b0, b1 = ps[i], ps[i + 1], qs[i], qs[i + 1]
            for k in range(rows):
                if skip and skip(i, k):
                    continue
                t0, t1 = k / rows, (k + 1) / rows
                c = [a0 + (b0 - a0) * t0, a1 + (b1 - a1) * t0, a0 + (b0 - a0) * t1, a1 + (b1 - a1) * t1]
                o = sum(c) / 4.0
                along = (c[2] + c[3] - c[0] - c[1]) / 2.0
                wide = float(np.linalg.norm((c[1] + c[3] - c[0] - c[2]) / 2.0))
                L = float(np.linalg.norm(along))
                if L > 2.4 and wide > 2.0:
                    f.plate(o, NEAR, W.unit(along), (wide * gap, thick, L * gap), part)
    o = at(-62.0, 66.0)                                          # the dragonfly
    hose(f, [o - UP * 50.0, o - UP * 20.0, o - UP * 2.0], 3.4, 3.8, 11, "body", around=7)
    shell(f, o + UP * 9.0, UP, RIGHT, NEAR, 13.0, 8.0, 8.0, 7, 11, "body", thick=2.6)
    for g in (-1.0, 1.0):
        shell(f, o + UP * 26.0 + RIGHT * 5.4 * g, UP, RIGHT, NEAR, 6.4, 6.0, 6.0, 4, 8, "eye", thick=2.4)
        for y, a, L, w in ((14.0, 12.0, 50.0, 13.0), (4.0, -14.0, 46.0, 15.0)):
            v = RIGHT * g * math.cos(math.radians(a)) + UP * math.sin(math.radians(a))
            e = W.unit(np.cross(NEAR, v)) * (-g)
            r = o + UP * y + RIGHT * 8.6 * g
            n = 7
            ps = [r + v * L * k / n for k in range(n + 1)]
            qs = [p + e * w * (0.55 + 0.45 * math.sin(math.pi * min(1.0, 0.15 + 0.75 * k / n))) for k, p in enumerate(ps)]
            pane(ps, qs, 3, "pane", skip=lambda i, k: k == 1 and i % 2 == 1)
    o = at(62.0, 74.0)                                           # the pterosaur
    body(f, [o - UP * 28.0, o - UP * 14.0, o + UP * 2.0, o + UP * 13.0], [3.0, 8.0, 9.4, 6.0], [3.0, 6.0, 7.0, 5.0], 8, 11, "beast", thick=2.6)
    hose(f, [o + UP * 13.0, o + UP * 22.0], 5.0, 4.4, 3, "beast", around=8)
    string(f, [o + UP * 24.0, o + UP * 31.0 + RIGHT * 2.0, o + UP * 50.0 + RIGHT * 7.0], [9.0, 8.0, 2.8], 0.95, "beak", step=5.0)
    string(f, [o + UP * 26.0 - RIGHT * 5.0, o + UP * 18.0 - RIGHT * 17.0], [6.0, 3.0], 0.95, "crest", step=5.0)
    for g in (-1.0, 1.0):
        arm = [o + UP * 8.0 + RIGHT * 9.0 * g, o + UP * 3.0 + RIGHT * 21.0 * g, o + UP * 15.0 + RIGHT * 33.0 * g, o - UP * 2.0 + RIGHT * 52.0 * g, o - UP * 26.0 + RIGHT * 63.0 * g]
        string(f, arm[:3], [6.0, 5.4, 5.0], 0.95, "arm", step=5.4)
        string(f, arm[2:], [5.0, 4.0, 2.4], 0.95, "finger", step=6.0)
        for k in range(3):
            string(f, [arm[2], arm[2] + UP * (8.0 - 1.4 * k) + RIGHT * (3.4 * (k - 1)) * g], [2.4, 1.8], 0.9, "claw", step=4.6)
        ps = [arm[0], arm[1], arm[2], (arm[2] + arm[3]) / 2, arm[3], (arm[3] + arm[4]) / 2]
        qs = [o + (-UP * 24.0 + RIGHT * 5.0 * g), o - UP * 26.0 + RIGHT * 15.0 * g, o - UP * 20.0 + RIGHT * 27.0 * g, o - UP * 13.0 + RIGHT * 37.0 * g, o - UP * 14.0 + RIGHT * 47.0 * g, o - UP * 20.0 + RIGHT * 57.0 * g]
        pane([p - UP * 4.4 for p in ps], qs, 4, "sail", thick=2.2)
        string(f, [o - UP * 25.0 + RIGHT * 4.0 * g, o - UP * 37.0 + RIGHT * 7.0 * g], [3.0, 2.2], 0.9, "leg", step=5.0)
    o = at(-62.0, -56.0)                                         # the bird
    body(f, [o - UP * 18.0, o - UP * 6.0, o + UP * 8.0, o + UP * 18.0], [5.0, 9.4, 11.0, 7.0], [5.0, 8.0, 9.0, 6.0], 7, 12, "beast", thick=2.6)
    shell(f, o + UP * 24.0, UP, RIGHT, NEAR, 8.0, 7.4, 7.0, 5, 11, "beast", thick=2.6)
    string(f, [o + UP * 32.0, o + UP * 41.0], [5.4, 2.4], 0.95, "beak", step=4.6)
    for g in (-1.0, 1.0):
        arm = [o + UP * 12.0 + RIGHT * 10.0 * g, o + UP * 19.0 + RIGHT * 27.0 * g, o + UP * 15.0 + RIGHT * 44.0 * g]
        string(f, arm, [8.0, 7.0, 5.0], 0.95, "arm", step=5.4)
        for k in range(11):
            t = k / 10.0
            p = arm[0] * (1 - 2 * t) + arm[1] * 2 * t if t < 0.5 else arm[1] * (2 - 2 * t) + arm[2] * (2 * t - 1)
            a = math.radians(-92.0 + 86.0 * max(0.0, t - 0.25) / 0.75)
            v = RIGHT * g * math.cos(a) + UP * math.sin(a)
            L = 21.0 + 8.0 * t
            for i in range(3):
                f.plate(p + v * (6.0 + L * (i + 0.5) / 3), NEAR, v, (4.6, 2.4, L / 3 * 0.95), "feather")
    for k in range(5):
        v = W.unit(-UP + RIGHT * 0.25 * (k - 2))
        for i in range(3):
            f.plate(o - UP * 16.0 + v * (13.0 + 8.2 * i), NEAR, v, (3.0 + 1.3 * i, 2.4, 7.8), "feather")
    o = at(62.0, -50.0)                                          # the bat
    body(f, [o - UP * 18.0, o - UP * 8.0, o + UP * 4.0, o + UP * 12.0], [4.0, 8.0, 9.0, 6.0], [4.0, 7.0, 8.0, 6.0], 6, 11, "beast", thick=2.6)
    shell(f, o + UP * 17.0, UP, RIGHT, NEAR, 7.0, 7.0, 6.4, 5, 10, "beast", thick=2.6)
    for g in (-1.0, 1.0):
        string(f, [o + UP * 21.0 + RIGHT * 4.0 * g, o + UP * 29.0 + RIGHT * 7.4 * g, o + UP * 35.0 + RIGHT * 7.0 * g], [6.0, 5.4, 2.4], 0.7, "ear", step=4.8)
        s, e, w = o + UP * 8.0 + RIGHT * 9.0 * g, o - UP * 1.0 + RIGHT * 20.0 * g, o + UP * 21.0 + RIGHT * 32.0 * g
        string(f, [s, e, w], [5.4, 4.6, 4.4], 0.95, "arm", step=5.2)
        string(f, [w, w + UP * 9.0 - RIGHT * 2.0 * g], [2.8, 1.8], 0.9, "claw", step=4.4)
        tips = [o + UP * 9.0 + RIGHT * 63.0 * g, o - UP * 16.0 + RIGHT * 55.0 * g, o - UP * 31.0 + RIGHT * 37.0 * g, o - UP * 30.0 + RIGHT * 17.0 * g]
        mids = [w + (t - w) * 0.5 + UP * m for t, m in zip(tips, (5.0, 4.0, 2.0, 0.0))]
        for t, m in zip(tips[:3], mids):
            string(f, [w - UP * 3.0, m, t], [3.0, 2.8, 2.0], 0.95, "finger", step=5.6)
        for a in range(3):                                       # skin between two fingers, scooped at its edge
            for i in range(1, 7):
                t = i / 6.4
                p = (w * (1 - 2 * t) + mids[a] * 2 * t) if t < 0.5 else (mids[a] * (2 - 2 * t) + tips[a] * (2 * t - 1))
                q = (w * (1 - 2 * t) + mids[a + 1] * 2 * t) if t < 0.5 else (mids[a + 1] * (2 - 2 * t) + tips[a + 1] * (2 * t - 1))
                L = float(np.linalg.norm(q - p)) - 4.4
                if L > 3.0:
                    d = W.unit(q - p)
                    m = max(1, int(round(L / 9.0)))
                    for k in range(m):
                        f.plate(p + (q - p) * (0.5 + (k + 0.5 - m / 2) / m * L / (L + 4.4)), NEAR, d, (5.2, 2.0, L / m * 0.93), "skin")
        ps = [o - UP * 3.0 + RIGHT * 9.0 * g, o - UP * 7.0 + RIGHT * 17.0 * g]
        pane([ps[0], ps[1]], [o - UP * 20.0 + RIGHT * 6.0 * g, o - UP * 24.0 + RIGHT * 14.0 * g], 2, "skin", thick=2.0)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def longer_nose():
    """How the elephant got its trunk, in three steps down the page: a low wading beast like a pig with a soft snout, one with a short trunk, a long chin and four straight tusks, and an elephant with a trunk to the ground, great ears and curved tusks, an arrow from each to the next."""
    f = Figure()

    def beast(x, y, s, hs, leg, lw, part="beast"):
        q = lambda a, b, z=0.0: at(x + a * s, y + b * s, z * s)
        body(f, [q(-46, -6), q(-34, -1), q(-10, 2), q(14, 1), q(30, 1)], [k * s for k in (9.0, 21.0, 24.0, 23.0, 15.0)], [k * s for k in (8.0, 17.0, 19.0, 18.0, 12.0)], max(9, int(76 * s / 6.4)), max(12, int(130 * s / 7.4)), part, thick=3.0)
        for z, sh in ((11.0, 0.0), (-11.0, 9.0)):
            for a in (-31.0, 17.0):
                string(f, [q(a + sh, -17, z), q(a + sh + 2, -17 - leg * 0.5, z), q(a + sh, -17 - leg, z)], [lw * s, lw * 0.86 * s, lw * s], 0.95, "leg", step=5.6)
                f.plate(q(a + sh + 1.5, -19 - leg, z), UP, RIGHT, (lw * s * 1.1, 3.0, lw * s * 1.3), "foot")
        string(f, [q(-47, 0), q(-54, -11), q(-54, -25)], [4.0, 3.4, 3.0], 0.9, "tail", step=5.0)
        return q
    q = beast(-10.0, 108.0, 0.66, 1.0, 17.0, 11.0)               # the wader
    e = q(49.0, 8.0)
    body(f, [q(28, 3), q(42, 3), q(56, 1), q(68, -4)], [13.0 * 0.66, 10.4, 8.0, 4.6], [8.0, 8.0, 6.0, 4.0], 7, 12, "head", thick=2.6, skip=eye(e, 3.2))
    string(f, [q(66, -4), q(72, -9), q(73, -15)], [6.4, 5.4, 4.0], 0.9, "trunk", step=4.6)
    for z in (-7.0, 7.0):
        string(f, [q(35, 12, z), q(31, 18, z * 1.4)], [5.0, 3.4], 0.7, "ear", step=4.6)
    q = beast(-12.0, 41.0, 0.80, 1.0, 26.0, 11.0)                # four straight tusks
    e = q(47.0, 13.0)
    body(f, [q(28, 6), q(40, 10), q(52, 8), q(60, 3)], [14.0, 13.4, 10.0, 6.0], [10.0, 10.0, 8.0, 5.0], 6, 14, "head", thick=2.8, skip=eye(e, 3.4))
    string(f, [q(60, 5), q(70, 0), q(76, -11), q(80, -20)], [9.0, 8.0, 6.4, 5.0], 0.95, "trunk", step=5.4)
    string(f, [q(47, -5), q(62, -11), q(76, -18)], [8.0, 6.4, 4.6], 0.95, "jaw", step=5.4)
    for z in (-6.0, 6.0):
        string(f, [q(58, 2, z), q(76, 4, z * 1.5), q(90, 3, z * 1.7)], [4.0, 3.4, 2.0], 0.95, "tusk", step=5.6)
        string(f, [q(77, -19, z * 0.6), q(88, -23, z * 0.6)], [3.4, 2.2], 0.95, "tusk", step=5.4)
        for i in range(3):
            f.plate(q(33 - 5 * i, 8 - 2 * i, z * 2.2 + (3.0 if z > 0 else -3.0) * i), W.unit(NEAR * (1.0 if z > 0 else -1.0) + RIGHT * 0.3), UP, (5.0, 2.4, 13.0 + 2.0 * i), "ear")
    q = beast(-14.0, -50.0, 1.12, 1.0, 34.0, 13.0)               # the elephant
    e = q(47.0, 18.0)
    body(f, [q(28, 10), q(38, 15), q(49, 14), q(57, 7)], [18.0, 20.0, 17.0, 10.0], [13.0, 15.0, 13.0, 8.0], 7, 18, "head", thick=3.0, skip=eye(e + RIGHT * 4.0, 3.8))
    string(f, [q(58, 9), q(67, 0), q(70, -17), q(70, -34), q(74, -46), q(82, -48)], [15.0, 13.0, 10.4, 8.4, 7.0, 5.4], 0.95, "trunk", step=6.0)
    for z in (-9.0, 9.0):
        string(f, [q(56, -1, z), q(68, -11, z * 1.6), q(82, -13, z * 1.8), q(92, -6, z * 1.7)], [5.4, 5.0, 4.0, 2.2], 0.95, "tusk", step=5.6)
        g = 1.0 if z > 0 else -1.0
        for i in range(4):                                       # a great ear, hung in strips
            for k in range(4 - (i == 3)):
                f.plate(q(34 - 6.4 * i, 24 - 9.0 * k - 1.6 * i, (17.0 + 2.6 * i) * g), W.unit(NEAR * g + RIGHT * 0.4), UP, (6.4, 2.6, 9.4), "ear")
    for x, y0, y1 in ((86.0, 104.0, 74.0), (102.0, 30.0, 2.0)):
        for i in range(4):
            f.plate(at(x, y0 - (y0 - y1 - 6.0) * (i + 0.5) / 4), NEAR, UP, (8.0, 4.0, (y0 - y1 - 6.0) / 4 * 0.95), "arrow")
        for k, wide in enumerate((27.0, 20.0, 13.0, 6.0)):
            f.plate(at(x, y1 + 2.6 - 6.4 * k), NEAR, UP, (wide, 4.0, 6.0), "arrow")
    lit(f, clear=20.0, far=165.0)
    return f.finish(38.0, heart=8.0)


def four_crowns():
    """Four heads from in front, each with its own horns: a stag's branching antlers, a ram's curled right round, a kudu's in long corkscrews, and a buffalo's joined across the brow and swept out."""
    f = Figure()

    def face(o, s, wide, long, part):
        """A long face looking at you: brow, cheeks, nostrils; ears out to each side."""
        n = 9
        for i in range(n):
            t = (i + 0.5) / n
            r = s * float(np.interp(t, [0, 0.18, 0.40, 0.72, 0.92, 1.0], [0.62, 1.0, 0.92, 0.60, 0.62, 0.42])) * wide
            y = 0.5 * long * s - long * s * t
            m = max(7, int(TAU * r / 5.6))
            for k in range(m):
                a = TAU * (k + 0.5 * (i % 2)) / m
                u = RIGHT * math.cos(a) + NEAR * math.sin(a)
                p = o + UP * y + RIGHT * r * math.cos(a) + NEAR * (r * 0.9 * math.sin(a) + 7.0 * t)
                dx = abs(float((p - o) @ RIGHT))
                near = math.sin(a) > 0
                if near and i == 3 and 0.40 * r < dx < 0.92 * r:
                    continue                                     # eyes
                if near and i == n - 2 and 0.16 * r < dx < 0.62 * r:
                    continue                                     # nostrils
                f.plate(p, W.unit(u), UP, (TAU * r / m * 0.94, 2.8, long * s / n * 0.93), part)
        for k in range(7):
            a = TAU * k / 7
            f.plate(o + UP * 0.5 * long * s + (RIGHT * math.cos(a) * wide + NEAR * math.sin(a)) * s * 0.30, UP, RIGHT, (5.0, 2.6, 5.0), part)
        for g in (-1.0, 1.0):
            r = o + UP * 0.30 * long * s + RIGHT * s * wide * 1.0 * g
            string(f, [r, r + RIGHT * 9.0 * g + UP * 2.0, r + RIGHT * 19.0 * g - UP * 2.0], [6.0, 7.0, 3.0], 0.6, "ear", step=5.0)
    o = at(-62.0, 40.0)                                          # the stag
    face(o, 13.0, 1.0, 3.4, "face")
    for g in (-1.0, 1.0):
        beam = [o + at(6.0 * g, 24.0), o + at(20.0 * g, 36.0), o + at(33.0 * g, 52.0), o + at(33.0 * g, 72.0), o + at(24.0 * g, 88.0)]
        string(f, beam, [6.4, 6.0, 5.4, 4.6, 2.8], 0.95, "antler", step=5.6)
        for a, b in ((o + at(12.0 * g, 30.0), o + at(9.0 * g, 48.0, 6.0)), (beam[1], o + at(39.0 * g, 41.0, 6.0)), (o + at(34.0 * g, 60.0), o + at(50.0 * g, 72.0, 3.0)), (beam[3], o + at(45.0 * g, 88.0)), (o + at(30.0 * g, 78.0), o + at(14.0 * g, 78.0, 4.0))):
            string(f, [a, (a + b) / 2 + UP * -1.5, b], [4.6, 4.0, 2.2], 0.95, "antler", step=5.4)
    o = at(60.0, 50.0)                                           # the ram
    face(o, 15.0, 1.0, 3.0, "face")
    for g in (-1.0, 1.0):
        c = o + at(29.0 * g, 10.0)
        n = 26
        for i in range(n):
            t = i / (n - 1)
            a = math.radians(118.0 - 460.0 * t)
            r = 24.0 - 15.0 * t
            u = RIGHT * g * math.cos(a) + UP * math.sin(a)
            v = RIGHT * g * math.sin(a) - UP * math.cos(a)
            w = 12.0 - 8.6 * t
            z = 4.0 + 13.0 * t
            for k in range(3 if w > 6.0 else 2):
                b = (k - (1.0 if w > 6.0 else 0.5)) * 0.9
                nn = W.unit(NEAR * math.cos(b) + u * math.sin(b))
                f.plate(c + u * (r + w * 0.52 * math.sin(b)) + NEAR * (z + w * 0.4 * math.cos(b)), nn, v, (w * 0.46, 3.0, max(2.6, math.radians(460.0) / n * r * 0.92)), "horn")
    o = at(-62.0, -88.0)                                         # the kudu
    face(o, 12.0, 0.96, 3.6, "face")
    for g in (-1.0, 1.0):
        n = 26
        for i in range(n):
            t = i / (n - 1)
            a = TAU * 2.4 * t + 0.4
            axis = o + at((7.0 + 26.0 * t) * g, 25.0 + 76.0 * t)
            rr = 9.0 - 5.0 * t
            p = axis + RIGHT * g * rr * math.cos(a) + NEAR * rr * math.sin(a)
            v = W.unit(UP * 76.0 + RIGHT * 26.0 * g + (-RIGHT * g * math.sin(a) + NEAR * math.cos(a)) * rr * TAU * 2.4)
            u = W.unit(RIGHT * g * math.cos(a) + NEAR * math.sin(a))
            w = 8.6 - 6.0 * t
            f.plate(p, u, v, (w, w * 0.6, 5.4), "horn")
    o = at(62.0, -66.0)                                          # the buffalo
    face(o, 17.0, 1.05, 2.9, "face")
    for g in (-1.0, 1.0):
        for i in range(4):                                       # the boss
            f.plate(o + at((4.0 + 6.4 * i) * g, 29.0 - 1.2 * i * i * 0.6, 8.0), W.unit(NEAR + UP * 0.6), RIGHT, (15.0 - 1.4 * i, 5.0, 6.0), "horn")
        hose(f, [o + at(25.0 * g, 22.0, 6.0), o + at(34.0 * g, 11.0, 8.0), o + at(46.0 * g, 8.0, 8.0), o + at(56.0 * g, 17.0, 6.0), o + at(58.0 * g, 31.0, 3.0), o + at(50.0 * g, 41.0)], 7.0, 1.8, 17, "horn", around=8)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourWings": (four_wings, "four things with their arms out: one in panes of glass, one in a sail, one in quills and one in an umbrella",
        "Four times something looked up and thought: why not. Each element is its own plant."),
    "LongerNose": (longer_nose, "a wading lump with a soft snout, a longer one with four straight spears, and a giant that can pick up a pea without bending, one under the other",
        "It was asked what it wanted, and it said: that, over there. Each element is its own plant."),
    "FourCrowns": (four_crowns, "four long faces, one under branches, one between curls, one below corkscrews and one with its parting in stone",
        "None of them was ever asked to take it off indoors. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
