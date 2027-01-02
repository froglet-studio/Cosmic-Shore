#!/usr/bin/env python3
"""Four of a part, and one more life: four leaves, a mosquito's ages, four tails."""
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


def within(line, x, y):
    c, j = False, len(line) - 1
    for i in range(len(line)):
        (x0, y0), (x1, y1) = line[i], line[j]
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
            c = not c
        j = i
    return c


def blade(f, o, line, part, ribs=(), step=5.8, dome=0.0, wide=80.0):
    """A leaf with any outline (x, y about o): tiles inside, a rim that follows the edge, dark ribs left open, the middle raised."""
    pts = np.array(line + [line[0]], float)
    run = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    high = lambda x, y: dome * max(0.0, 1.0 - (x * x + y * y) / (wide * wide))
    fine = np.array([[np.interp(q, run, pts[:, 0]), np.interp(q, run, pts[:, 1])] for q in np.arange(0.0, run[-1], 1.5)])

    def near(a, b, x, y):
        d = np.array(b, float) - np.array(a, float)
        t = min(1.0, max(0.0, ((x - a[0]) * d[0] + (y - a[1]) * d[1]) / float(d @ d)))
        return math.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
    k = int(np.abs(pts).max() / step) + 1
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x, y = i * step, j * step
            if within(line, x, y) and float(np.hypot(fine[:, 0] - x, fine[:, 1] - y).min()) > 4.0 and not any(near(a, b, x, y) < 2.3 for a, b in ribs):
                f.plate(at(o[0] + x, o[1] + y, high(x, y)), W.unit(NEAR + RIGHT * x * dome * 0.0006 + UP * y * dome * 0.0006), UP, (step * 0.93, 3.0, step * 0.93), part)
    m = int(run[-1] / 5.0)
    for i in range(m):
        a, c, b = (np.array([np.interp(run[-1] * (i + q) / m, run, pts[:, n]) for n in (0, 1)]) for q in (0.04, 0.5, 0.96))
        d = W.unit(RIGHT * (b - a)[0] + UP * (b - a)[1])
        f.plate(at(o[0] + c[0], o[1] + c[1], high(*c)), NEAR, d, (3.6, 4.4, float(np.hypot(*(b - a)))), "edge")


def four_leaves():
    """Four leaves, each flat to you with its ribs dark: an oak's with round lobes, a maple's like a hand with points, a ginkgo's fan with one notch, and a holly's with a spine at the end of every scoop, each on its stalk."""
    f = Figure()

    def mirror(right):
        return right + [(-x, y) for x, y in reversed(right) if abs(x) > 0.01]
    oak = []
    for i in range(61):                                          # round lobes, deep gaps
        t = i / 60
        w = float(np.interp(t, [0.0, 0.15, 0.5, 0.8, 0.9, 1.0], [10.0, 27.0, 43.0, 34.0, 24.0, 6.0]))
        if t < 0.80:
            w *= 0.42 + 0.60 * abs(math.sin(math.pi * t / 0.267)) ** 0.5
        oak.append((max(3.4, w), -48.0 + 100.0 * t))
    oak = mirror(oak + [(0.0, 54.0)])
    maple = mirror([(3.4, -34.0), (24.0, -38.0), (22.0, -29.0), (45.0, -19.0), (39.0, -12.0), (58.0, 9.0), (44.0, 9.0), (43.0, 20.0), (22.0, 5.0), (26.0, 38.0), (16.0, 33.0), (0.0, 58.0)])
    fan = [(3.4, -40.0)]
    for i in range(25):
        a = math.radians(26.0 + 60.0 * i / 24)
        r = 88.0 + 2.0 * math.sin(i * 1.5)
        fan.append((r * math.cos(a) * 0.70, -44.0 + r * math.sin(a) * 1.04))
    ginkgo = mirror(fan + [(0.0, 8.0)])
    holly = [(3.4, -50.0)]
    tips = [(15.0, -46.0), (34.0, -29.0), (40.0, -5.0), (36.0, 19.0), (23.0, 39.0), (0.0, 58.0)]
    for (x0, y0), (x1, y1) in zip([(3.4, -50.0)] + tips[:-1], tips):
        for q in (0.25, 0.5, 0.75, 1.0):
            s = 11.0 * math.sin(math.pi * q)
            L = math.hypot(x1 - x0, y1 - y0)
            holly.append((max(3.4, x0 + (x1 - x0) * q - s * (y1 - y0) / L), y0 + (y1 - y0) * q + s * (x1 - x0) / L * 0.6))
    holly = mirror(holly[:-1] + [(0.0, 58.0)])
    for o, line, ribs, foot in (
            ((-62.0, 66.0), oak, [((0, -48), (0, 42)), ((0, -22), (18, -10)), ((0, -22), (-18, -10)), ((0, 2), (24, 15)), ((0, 2), (-24, 15))], -48.0),
            ((62.0, 66.0), maple, [((0, -34), (0, 40)), ((0, -32), (42, 3)), ((0, -32), (-42, 3))], -34.0),
            ((-62.0, -64.0), ginkgo, [((0, -36), (g * 60 * math.sin(math.radians(a)), -30 + 58 * math.cos(math.radians(a)))) for a in (13, 33) for g in (-1, 1)], -40.0),
            ((62.0, -64.0), holly, [((0, -50), (0, 44))], -50.0)):
        blade(f, o, line, "leaf", ribs, step=4.5, dome=9.0, wide=60.0)
        x, y = o[0], o[1] + foot
        string(f, [at(x, y - 1.0), at(x + 1.0, y - 9.0), at(x + 5.0, y - 18.0)], [4.4, 4.0, 4.4], 0.95, "stalk", step=5.0)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def mosquito_ages():
    """The ages of a mosquito in a ring: a raft of upright eggs on the water, a wriggler hanging head down from the surface by its breathing tube, a comma of a pupa with two little trumpets, and the gnat itself on long bent legs with its needle down, a bent arrow from each to the next."""
    f = Figure()
    c = Wall(f)
    at, N, V = c.at, c.N, c.V
    c.ring((58.0, -34.0, -122.0, 146.0), 28.0)

    def water(x, y, n=9):
        for i in range(3):
            for k in range(n):
                f.plate(at(x + 10.4 * (k - (n - 1) / 2), y + 2.0 * math.sin(k * 1.4 + i), -11.0 + 11.0 * i), V, RIGHT, (8.6, 3.0, 9.4), "water")
    water(0.0, 96.0)
    for i in range(3):                                           # the raft, dished, each egg on end
        for k in range(9 - 2 * abs(i - 1)):
            x = 6.6 * (k - (8 - 2 * abs(i - 1)) / 2)
            y = 104.0 + 0.010 * x * x
            string(f, [at(x, y, 9.0 * (i - 1)), at(x * 1.06, y + 12.0, 9.0 * (i - 1)), at(x * 1.1, y + 21.0, 9.0 * (i - 1))], [5.4, 5.0, 3.0], 0.95, "egg", step=6.4)
    water(108.0, 38.0, 7)                                        # the wriggler
    s = [at(104.0, 34.0, 4.0), at(107.0, 20.0, 4.0), at(112.0, 6.0, 4.0), at(108.0, -10.0, 4.0), at(98.0, -25.0, 4.0), at(92.0, -36.0, 4.0)]
    string(f, [at(94.0, 36.0, 4.0), at(101.0, 22.0, 4.0)], [4.4, 5.0], 0.95, "tube", step=5.0)
    for k in range(5):
        v = W.unit(RIGHT * (0.5 + 0.24 * k) + V * (0.9 - 0.36 * k))
        f.plate(at(110.0, 25.0, 4.0) + v * 8.0, N, v, (2.0, 2.0, 11.0), "brush")
    for k in range(6):                                           # its beads
        q = k / 5
        p = np.array([np.interp(q, np.linspace(0, 1, 4), [a[n] for a in s[1:5]]) for n in range(3)])
        shell(f, p, V, RIGHT, N, 4.0, 6.0 + 0.5 * k, 6.0, 3, 9, "wriggler", thick=2.4)
        for g in (-1.0, 1.0):
            f.plate(p + RIGHT * g * (11.0 + 0.5 * k) - V * 1.0, N, W.unit(RIGHT * g - V * 0.3), (2.0, 2.0, 8.0), "hair")
    shell(f, at(94.0, -31.0, 4.0), V, RIGHT, N, 9.0, 12.0, 9.0, 5, 13, "wriggler", thick=2.6)
    shell(f, at(87.0, -47.0, 4.0), V, RIGHT, N, 7.4, 8.4, 7.4, 4, 10, "head", thick=2.6)
    for g in (-1.0, 1.0):
        string(f, [at(87.0 + 5.0 * g, -54.0, 4.0), at(87.0 + 8.0 * g, -63.0, 4.0)], [4.0, 5.4], 0.9, "brush", step=5.0)
    water(0.0, -66.0)                                            # the pupa
    shell(f, at(-6.0, -94.0, 4.0), V, RIGHT, N, 17.0, 18.0, 13.0, 9, 19, "pupa", thick=2.8)
    shell(f, at(-17.0, -92.0, 13.0), N, V, RIGHT, 4.0, 4.4, 4.4, 3, 7, "eye", thick=2.4)
    for g in (-1.0, 1.0):
        string(f, [at(-4.0 + 5.0 * g, -79.0, 4.0), at(-4.0 + 8.0 * g, -69.0, 4.0)], [3.6, 6.0], 0.95, "trumpet", step=5.0)
    tail = [at(9.0, -101.0, 4.0), at(22.0, -113.0, 4.0), at(20.0, -131.0, 4.0), at(5.0, -141.0, 4.0), at(-9.0, -139.0, 4.0)]
    hose(f, tail, 10.0, 4.4, 15, "pupa", around=11)
    for g in (-1.0, 1.0):
        f.plate(tail[-1] + RIGHT * -8.0 + V * 3.6 * g, N, W.unit(-RIGHT + V * 0.4 * g), (6.4, 2.4, 10.0), "paddle")
    b = at(-106.0, 6.0, 6.0)                                     # the gnat, side on, looking left
    hose(f, [b + RIGHT * 7.0 - V * 2.0, b + RIGHT * 24.0 - V * 11.0, b + RIGHT * 43.0 - V * 19.0], 5.6, 3.6, 11, "gnat", around=9)
    shell(f, b, RIGHT, V, N, 11.0, 10.4, 8.4, 6, 13, "gnat", thick=2.6)
    h = b - RIGHT * 15.0 - V * 5.0
    shell(f, h, RIGHT, V, N, 6.0, 6.0, 6.0, 4, 10, "head", thick=2.4)
    string(f, [h - RIGHT * 5.0 - V * 3.0, h - RIGHT * 12.0 - V * 18.0, h - RIGHT * 17.0 - V * 34.0], [3.4, 2.8, 2.0], 0.95, "needle", step=6.0)
    for g in (-1.0, 1.0):
        fl = [h - RIGHT * 4.0 + V * 5.0 + N * 2.0 * g, h - RIGHT * 17.0 + V * 13.0 + N * 4.0 * g]
        string(f, fl, [2.6, 2.0], 0.95, "feeler", step=5.4)
        for x, kx, fx in ((-6.0, -20.0, -29.0), (0.0, 10.0, 2.0), (6.0, 30.0, 40.0)):
            z = N * 7.0 * g
            dx = 3.0 * g
            string(f, [b + RIGHT * x - V * 7.0 + z * 0.6, b + RIGHT * (kx + dx) + V * (27.0 if x else 22.0) + z, b + RIGHT * (fx + dx) - V * 18.0 + z * 1.4, b + RIGHT * (fx + dx * 1.6 + (8.0 if x > 0 else -6.0)) - V * 49.0 + z * 1.6], [3.0, 2.6, 2.4, 2.4], 0.95, "leg", step=6.4)
        for k in range(8):                                       # narrow wings laid back
            q = (k + 0.5) / 8
            f.plate(b + V * 11.0 + (RIGHT * 0.86 + V * 0.50) * 58.0 * q + N * 6.0 * g, W.unit(N * g - RIGHT * 0.3 + V * 0.5), W.unit(RIGHT * 0.86 + V * 0.50), (5.0 + 8.0 * math.sin(math.pi * q ** 0.8), 2.4, 6.8), "wing")
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


def four_tails():
    """Four tails and no animals: a beaver's flat paddle covered in scales, a whale's two flukes with a notch, a scorpion's row of beads arched over to a sting, and a peacock's train opened in a fan of eyes."""
    f = Figure()
    bx, by = -62.0, 66.0                                         # the beaver's
    for i in range(16):
        q = (i + 0.5) / 16
        y = by + 20.0 - 78.0 * q
        w = 24.0 * math.sin(math.pi * min(1.0, 0.10 + 0.80 * q)) ** 0.7
        m = max(3, int(round(2 * w / 7.4)))
        for k in range(m):
            u = (k + 0.5 + (0.25 if i % 2 else -0.25)) / m * 2.0 - 1.0
            if abs(u) < 1.0:
                f.plate(at(bx + u * w, y, 5.0 * (1.0 - u * u)), W.unit(NEAR + RIGHT * u * 0.4 + UP * 0.28), UP, (6.2, 3.0, 5.4), "scale")
    shell(f, at(bx, by + 47.0), UP, RIGHT, NEAR, 25.0, 31.0, 24.0, 9, 27, "fur", thick=3.0)      # its round rump, and two webbed feet
    for g in (-1.0, 1.0):
        h = at(bx + 26.0 * g, by + 30.0, 9.0)
        for k in range(4):
            v = W.unit(-UP + RIGHT * g * (0.05 + 0.36 * k))
            string(f, [h, h + v * 13.0, h + v * 25.0], [3.6, 5.0, 6.4], 0.7, "foot", step=6.0)
    wx, wy = 62.0, 62.0                                          # the whale's, standing up out of the sea
    stem = [at(wx, wy - 34.0), at(wx, wy - 10.0), at(wx, wy + 14.0)]
    body(f, stem, [16.0, 9.0, 6.4], [13.0, 8.0, 5.0], 9, 13, "whale", thick=3.0)
    for g in (-1.0, 1.0):
        for i in range(10):
            q = (i + 0.5) / 10
            x = 58.0 * q
            top = 27.0 + 19.0 * math.sin(math.pi * 0.5 * q) - 13.0 * q ** 3 + (3.0 if i else -5.0)
            low = 12.0 + 27.0 * q ** 1.4 - 9.0 * q ** 4
            m = max(1, int(round((top - low) / 6.4)))
            for k in range(m):
                y = low + (top - low) * (k + 0.5) / m
                f.plate(at(wx + g * x, wy + y, 9.0 * q * q), W.unit(NEAR - RIGHT * g * 0.24 * q), W.unit(UP + RIGHT * g * 0.16), (5.6, 3.4, (top - low) / m * 0.93), "fluke")
    for i in range(3):
        for k in range(9):
            f.plate(at(wx + 10.4 * (k - 4), wy - 38.0 + 3.0 * math.sin(1.3 * k + i), -11.0 + 11.0 * i), W.unit(UP + NEAR * 0.2), RIGHT, (9.0, 3.4, 9.4), "sea")
    path = [(-104.0, -104.0), (-88.0, -96.0), (-72.0, -87.0), (-60.0, -72.0), (-55.0, -54.0), (-61.0, -37.0), (-76.0, -27.0)]
    for k, (x, y) in enumerate(path):                            # the scorpion's
        x0, y0 = path[max(0, k - 1)]
        x1, y1 = path[min(len(path) - 1, k + 1)]
        d = W.unit(at(x1 - x0, y1 - y0))
        shell(f, at(x, y), d, W.unit(np.cross(NEAR, d)), NEAR, 7.6, 9.4 - 0.5 * k, 9.0 - 0.5 * k, 4, 11, "bead", thick=2.8)
        f.plate(at(x, y) + W.unit(np.cross(d, NEAR)) * (13.0 - 0.5 * k), NEAR, W.unit(np.cross(d, NEAR)), (3.4, 3.0, 6.0), "thorn")
    shell(f, at(-86.0, -28.0), W.unit(at(-0.9, -0.4)), W.unit(at(0.4, -0.9)), NEAR, 10.0, 8.4, 8.0, 5, 11, "sting", thick=2.8)
    string(f, [at(-94.0, -33.0), at(-103.0, -42.0), at(-105.0, -55.0)], [6.0, 4.4, 1.8], 0.95, "sting", step=4.6)
    px, py = 62.0, -100.0                                        # the peacock's
    for row, (n, r0) in enumerate(((5, 44.0), (7, 62.0), (8, 81.0))):
        for k in range(n):
            a = math.radians(20.0 + 140.0 * (k + 0.5) / n)
            v = RIGHT * math.cos(a) * 0.86 + UP * math.sin(a)
            v = W.unit(v)
            o = at(px, py, 3.0 * (2 - row)) + v * r0
            for m in range(8):                                   # an eye with a dark ring
                b = TAU * m / 8
                e = v * math.cos(b) + W.unit(np.cross(NEAR, v)) * math.sin(b)
                f.plate(o + e * 6.6, NEAR, W.unit(np.cross(NEAR, e)), (3.0, 2.6, 5.0), "eye")
            f.plate(o, NEAR, v, (4.4, 3.4, 4.4), "eye")
            if row == 2:
                for i in range(6):
                    f.plate(at(px, py, -4.0) + v * (15.0 + 9.6 * i), NEAR, v, (2.8, 2.4, 8.6), "quill")
    shell(f, at(px, py, 4.0), NEAR, UP, RIGHT, 9.0, 12.0, 12.0, 4, 13, "rump", thick=2.8)
    lit(f, clear=20.0, far=160.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "FourLeaves": (four_leaves, "four green hands flat to the light: one all round knuckles, one all points, one a fan with a nick, one with a needle on every corner",
        "They all do the same work and sign it differently. Each element is its own plant."),
    "MosquitoAges": (mosquito_ages, "a raft of pegs on the water, a beaded thing hung upside down by its breath, a comma with two horns, and the long-legged one with the needle",
        "Three parts of its life you never heard. Each element is its own plant."),
    "FourTails": (four_tails, "a scaled paddle, two broad blades with a nick, a string of beads curled over to a hook, and a fan full of eyes",
        "A slap, a push, a warning and a boast. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
