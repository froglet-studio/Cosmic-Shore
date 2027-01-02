#!/usr/bin/env python3
"""By the water: a frog on its lily pad, a bear at the falls when the salmon run, flamingos at a nest of mud (FigureFlora).

    python3 Tools/Build/waterside_figures.py [Species ...] [--elements]    # draw them
"""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell, turn
from wild_figures import ROOM, UP
import world as W

np = W.np


def P(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def frog_on_pad():
    """A frog on a lily pad: a great round leaf with one slit in it, tipped to be looked at, a wide-mouthed frog sitting on it with its eyes up and its knees out, and a water lily open beside it."""
    f = Figure()
    up = W.unit(UP + NEAR * 0.62)                                # the pad leans to whoever looks
    back = W.unit(np.cross(RIGHT, up)) * -1.0
    c = P(-4.0, -64.0, 0.0)
    rings = 7
    for i in range(rings):
        r = 126.0 * (i + 0.5) / rings
        m = max(5, int(round(TAU * r / 19.0)))
        for k in range(m):
            a = TAU * (k + 0.5) / m
            if r > 20.0 and abs((a - math.pi / 2 + 0.75 + math.pi) % TAU - math.pi) < 0.17 + 3.0 / r:
                continue
            o = RIGHT * math.cos(a) + back * math.sin(a)
            curl = 7.0 if i == rings - 1 else 0.0
            f.plate(c + o * r + up * curl, W.unit(up - o * 0.05 * curl), o, (TAU * r / m * 0.92, 3.6, 126.0 / rings * 0.92), "pad")
    b = P(-58.0, -30.0, 20.0)                                       # the frog, facing us
    shell(f, b, RIGHT, UP, NEAR, 33.0, 28.0, 28.0, 7, 14, "body", thick=3.0)
    h = b + P(0.0, 32.0, 10.0)

    def mouth(p):
        q = p - h
        x, y, z = float(q @ RIGHT), float(q @ UP), float(q @ NEAR)
        return abs(y + 5.0 - 0.008 * x * x) < 3.2 and abs(x) < 33.0
    shell(f, h, RIGHT, UP, NEAR, 37.0, 19.0, 26.0, 12, 24, "head", thick=2.8, skip=mouth)
    for e in (-1.0, 1.0):
        q = h + P(23.0 * e, 19.0, 4.0)
        shell(f, q, RIGHT, UP, NEAR, 11.5, 11.5, 11.0, 5, 9, "eye", thick=2.6,
              skip=lambda p, q=q: float((p - q) @ NEAR) > 7.0)
        f.plate(q + NEAR * 9.0, NEAR, RIGHT, (4.4, 3.0, 11.0), "pupil")
        hip = b + P(30.0 * e, -10.0, -6.0)
        knee = b + P(60.0 * e, 12.0, 0.0)
        ankle = b + P(40.0 * e, -26.0, 14.0)
        string(f, [hip, knee], [19.0, 14.0], 0.9, "thigh", step=9.0)
        string(f, [knee, ankle], [12.0, 8.0], 0.9, "shin", step=9.0)
        for t in (-0.5, 0.0, 0.5):                               # a long foot with three toes
            v = W.unit(RIGHT * e * (0.9 - abs(t) * 0.3) + NEAR * (0.45 + t) - UP * 0.30)
            for i in range(3):
                f.plate(ankle + v * (7.0 + 9.0 * i), W.unit(UP + NEAR * 0.4), v, (4.4 if i < 2 else 7.0, 3.0, 8.4), "toe")
        elbow = b + P(25.0 * e, -10.0, 26.0)
        hand = b + P(17.0 * e, -33.0, 38.0)
        string(f, [b + P(22.0 * e, 6.0, 20.0), elbow, hand], [11.0, 9.0, 7.0], 0.9, "arm", step=8.0)
        for t in (-0.7, 0.0, 0.7):
            v = W.unit(NEAR * 0.8 + RIGHT * (t + 0.2 * e) - UP * 0.35)
            f.plate(hand + v * 7.0, UP, v, (4.4, 3.0, 11.0), "toe")
    w = P(66.0, -36.0, 6.0)                                         # the water lily
    for ring, (m, lean, L, half) in enumerate(((9, 0.42, 50.0, 13.0), (8, 0.95, 46.0, 12.0), (6, 1.9, 38.0, 10.0))):
        for k in range(m):
            a = TAU * (k + 0.5 * (ring % 2)) / m
            o = W.unit(turn(a) + up * lean)
            nn = W.unit(np.cross(np.cross(turn(a), up), o))
            for i in range(4):
                q = (i + 0.5) / 4
                f.plate(w + o * (8.0 + L * q) + nn * 6.0 * (q - 0.5) ** 2, nn, o, (2 * half * math.sin(math.pi * (0.14 + 0.80 * q)), 2.8, L / 4 * 0.94), "petal")
    for k in range(8):
        f.plate(w + up * 22.0 + turn(TAU * k / 8) * 5.0, turn(TAU * k / 8), up, (3.6, 3.0, 14.0), "stamen")
    string(f, [c - up * 6.0, P(4.0, -120.0, -14.0), P(-6.0, -176.0, -8.0)], [8.0, 7.0, 6.0], 0.95, "stem", step=10.0)
    lit(f)
    return f.finish(36.0, heart=ROOM)


def salmon_run():
    """A bear at the falls when the salmon run: water sliding over a lip of rock and dropping in long threads, a brown bear standing on the lip with its neck stretched and its mouth open, and a fish in the air an arm's length off."""
    f = Figure()
    for x in range(14):                                          # the river above, and what falls from it
        X = -136.0 + 21.0 * x
        for z in range(3):
            f.plate(P(X, -44.0 + 1.4 * math.sin(x * 1.7 + z), 26.0 - 21.0 * z), UP, RIGHT, (19.6, 4.0, 19.6), "river")
        f.plate(P(X, -50.0, 39.0), W.unit(NEAR + UP * 0.8), RIGHT, (12.0, 3.4, 19.6), "lip")
        drop = 5 + (x * 5) % 3
        for i in range(drop):
            f.plate(P(X - 5.0, -64.0 - 17.0 * i, 45.0 + 2.6 * i ** 0.6), NEAR, UP, (8.2, 3.0, 15.6), "fall")
            if (x + i) % 4:
                f.plate(P(X + 5.0, -70.0 - 17.0 * i, 44.0 + 2.6 * i ** 0.6), NEAR, UP, (7.0, 3.0, 13.0), "fall")
    for k in range(22):                                          # foam at the foot
        X = -138.0 + 13.0 * k
        f.plate(P(X, -172.0 + 5.0 * math.sin(k * 2.3), 58.0 + 5.0 * math.cos(k * 1.7)), W.unit(UP + NEAR + RIGHT * math.sin(k * 3.1)), RIGHT, (11.0, 4.0, 12.0), "foam")
    b = P(-92.0, 12.0, 0.0)                                        # the bear, side on
    shell(f, b, RIGHT, UP, NEAR, 48.0, 27.0, 22.0, 9, 17, "bear", thick=3.0)
    shell(f, b + P(26.0, 10.0), RIGHT, UP, NEAR, 24.0, 26.0, 20.0, 7, 12, "bear", thick=3.0)
    for x, z, lean in ((-30.0, 11.0, -6.0), (-19.0, -11.0, 8.0), (25.0, 11.0, 7.0), (36.0, -11.0, 12.0)):
        string(f, [b + P(x, -14.0, z), b + P(x + lean * 0.6, -36.0, z), b + P(x + lean, -53.0, z)], [19.0, 15.0, 14.0], 0.95, "leg", step=9.0)
        f.plate(b + P(x + lean + 5.0, -54.0, z), UP, RIGHT, (14.0, 6.0, 20.0), "paw")
    h = b + P(60.0, 24.0)
    string(f, [b + P(38.0, 16.0), h - P(8.0, 1.0)], [32.0, 27.0], 1.0, "neck", step=8.0)
    shell(f, h, RIGHT, UP, NEAR, 18.0, 17.0, 16.0, 7, 13, "head", thick=2.8)
    for v, w0, w1 in ((W.unit(RIGHT + UP * 0.30), 16.0, 11.0), (W.unit(RIGHT - UP * 0.55), 12.0, 8.0)):  # an open mouth
        shell(f, h + v * 23.0, v, W.unit(np.cross(NEAR, v)), NEAR, 16.0, w0 * 0.62, w1 * 0.80, 4, 9, "jaw", thick=2.6)
    for z in (-8.0, 8.0):
        f.plate(h + P(-8.0, 18.0, z), NEAR, UP, (12.0, 3.4, 12.0), "ear")
    f.plate(b + P(-50.0, 8.0), RIGHT, UP, (9.0, 7.0, 11.0), "tail")
    c = P(76.0, 34.0)                                             # the salmon, whole and side on, nose up toward the bear
    n = 14
    for i in range(n):
        q = (i + 0.5) / n                                        # nose 0, root of the tail 1
        s = 50.0 - 100.0 * q
        bow = 13.0 * (1.0 - (s / 50.0) ** 2)
        d = W.unit(-RIGHT * 0.62 + UP * 0.78 + (RIGHT * 0.78 + UP * 0.62) * -s * 0.010)
        o = W.unit(np.cross(NEAR, d)) * -1.0
        half = 19.0 * (q / 0.36) ** 0.62 if q < 0.36 else 19.0 - 13.5 * ((q - 0.36) / 0.64) ** 1.25
        m = 5 if half > 13 else 3
        for k in range(m):
            v = (k + 0.5) / m * 2.0 - 1.0
            if i == 2 and k == m - 2:
                continue                                         # its eye, left dark
            for z in (-1.0, 1.0):
                f.plate(c + (-RIGHT * 0.62 + UP * 0.78) * s + (RIGHT * 0.78 + UP * 0.62) * bow + o * v * half + NEAR * z * 8.0 * math.sqrt(1.0 - 0.8 * v * v) * half / 19.0,
                        W.unit(NEAR * z + o * v * 0.7), d, (2 * half / m * 0.92, 2.8, 100.0 / n * 0.93), "fish")
        if i in (5, 6, 7):
            f.plate(c + (-RIGHT * 0.62 + UP * 0.78) * s + (RIGHT * 0.78 + UP * 0.62) * bow + o * (half + 7.0), NEAR, W.unit(o - d * 0.7), (6.6, 3.0, 16.0 - 2.0 * (i - 5)), "fin")
        if i in (4, 9):
            f.plate(c + (-RIGHT * 0.62 + UP * 0.78) * s + (RIGHT * 0.78 + UP * 0.62) * bow - o * (half + 6.0), NEAR, W.unit(-o - d * 0.9), (8.0, 3.0, 15.0), "fin")
        if i == n - 1:
            for e in (-1.0, 1.0):                                # its tail, wide and forked
                v = W.unit(-d + o * 0.80 * e)
                for g in range(3):
                    f.plate(c + (-RIGHT * 0.62 + UP * 0.78) * s + (RIGHT * 0.78 + UP * 0.62) * bow - d * 4.0 + v * (6.0 + 9.0 * g), NEAR, v, (9.0 + 3.6 * g, 3.4, 8.6), "fin")
    for i, (x, y) in enumerate(((58.0, -34.0), (84.0, -32.0), (92.0, -20.0), (50.0, -22.0), (98.0, -34.0))):
        f.plate(P(x, y, 8.0 - 5.0 * (i % 2)), NEAR, UP, (4.0, 3.0, 8.0), "splash")
    lit(f)
    return f.finish(36.0, heart=ROOM)


def flamingo_nest():
    """Flamingos at their nest: a stump of dried mud with a dished top, one bird folded down on it, its long neck in an S and its bent bill hanging, and another standing by on one straight leg."""
    f = Figure()
    c = P(-58.0, 0.0)
    for i in range(6):                                           # the mud, a cone cut short
        q = (i + 0.5) / 6
        r = 50.0 - 19.0 * q ** 0.7
        m = int(round(TAU * r / 14.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            f.plate(c + turn(a) * (r + math.sin(k * 2.9 + i * 1.7)) + UP * (-124.0 + 62.0 * q), W.unit(turn(a) + UP * 0.35), np.cross(UP, turn(a)), (9.6, 5.0, TAU * r / m * 0.94), "mud")

    def bird(b, face, neck, k):
        """The body, the tail plumes, the neck through its points, the head and its bent bill."""
        x = RIGHT * face
        shell(f, b, W.unit(x + UP * 0.16), W.unit(UP - x * 0.16), NEAR, 37.0 * k, 21.0 * k, 19.0 * k, 7, 14, "body", thick=3.0)
        for i in range(5):                                       # plumes over the back end
            v = W.unit(-x - UP * (0.10 + 0.16 * i))
            for j in range(3):
                f.plate(b - x * 24.0 * k + UP * (9.0 - 5.0 * i) * k + v * (6.0 + 9.0 * j) * k + NEAR * (-1) ** i * 5.0, W.unit(NEAR + UP * 0.2), v, (7.6 * k, 3.0, 8.6 * k), "plume")
        pts = [b + x * (neck[0][0] - 8.0) * k + UP * (neck[0][1] - 5.0) * k] + [b + x * p[0] * k + UP * p[1] * k for p in neck[1:]]
        string(f, pts, [13.0, 9.4, 8.4, 8.0, 8.0][:len(pts)], 0.98, "neck", step=6.2)
        h = pts[-1] + x * 4.0 * k
        shell(f, h, x, UP, NEAR, 11.0 * k, 9.0 * k, 8.4 * k, 5, 9, "head", thick=2.6)
        u, w = h + W.unit(x - UP * 0.45) * 10.0 * k, W.unit(x - UP * 0.75)
        string(f, [u, u + w * 13.0 * k, u + w * 13.0 * k + W.unit(-UP - x * 0.35) * 14.0 * k], [11.0 * k, 12.4 * k, 6.0 * k], 0.9, "bill", step=6.4)
    bird(c + UP * -40.0, -1.0, ((30.0, 8.0), (46.0, 26.0), (30.0, 50.0), (20.0, 70.0), (36.0, 86.0)), 1.0)
    b = P(62.0, 8.0)
    bird(b, 1.0, ((31.0, 10.0), (52.0, 30.0), (36.0, 58.0), (26.0, 84.0), (42.0, 102.0)), 1.08)
    string(f, [b + P(-2.0, -20.0, 4.0), b + P(-4.0, -66.0, 4.0), b + P(0.0, -128.0, 4.0)], [9.0, 6.4, 6.0], 0.95, "leg", step=9.6)
    shell(f, b + P(-4.0, -68.0, 4.0), RIGHT, UP, NEAR, 6.6, 6.6, 6.4, 3, 6, "knee", thick=2.4)
    string(f, [b + P(8.0, -20.0, -5.0), b + P(-20.0, -58.0, -5.0), b + P(18.0, -48.0, -5.0)], [9.0, 6.4, 5.6], 0.95, "leg", step=9.0)
    for t in (-0.6, 0.0, 0.6):
        v = W.unit(RIGHT + NEAR * t)
        f.plate(b + P(0.0, -130.0, 4.0) + v * 9.0, UP, v, (7.0, 3.4, 16.0), "foot")
    for i in range(3):                                           # the shallow water they stand in
        r = 46.0 + 24.0 * i
        m = int(TAU * r / 21.0)
        for k in range(m):
            a = TAU * k / m
            f.plate(P(30.0, -131.0) + turn(a) * r * np.array(1.0) + RIGHT * math.cos(a) * r * 0.4, UP, np.cross(UP, turn(a)), (4.4, 3.0, 17.0), "ripple")
    lit(f)
    return f.finish(36.0, heart=ROOM)


SPECIES = {
    "FrogOnPad": (frog_on_pad, "a round floating leaf with a slit in it, a wide-mouthed frog sitting on it with its knees out, and a water lily open beside",
        "It has not moved since you came. Each element is its own plant."),
    "SalmonRun": (salmon_run, "a bear on the lip of a waterfall, neck out and mouth open, and a fish in the air in front of it",
        "One of them gets home tonight. Each element is its own plant."),
    "FlamingoNest": (flamingo_nest, "a stump of mud with a long-necked bird folded down on it, and another beside it on one leg",
        "They take turns at everything but standing. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
