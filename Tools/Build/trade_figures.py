#!/usr/bin/env python3
"""Trades: an anteater at a termite hill, a woodpecker at its trunk, and a seahorse holding on to the weed."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def anteater_hill():
    """A giant anteater at a termite hill: a tall fluted hill with a hole in it, the long tube of a face reaching in, a sloping back, the wedge of stripe across the shoulder, bent fists, and a tail like a great broom."""
    f = Figure()
    for i in range(13):                                          # the ground
        for j in range(4):
            f.plate(P(-126.0 + 21.0 * i + 10.0 * (j % 2), -100.0, -36.0 + 24.0 * j), UP, RIGHT, (19.4, 5.0, 21.0), "ground")
    c = P(-104.0, -92.0)
    hole = P(-82.0, -46.0)
    for i in range(17):                                          # the hill, with buttresses
        q = (i + 0.5) / 17
        r = 39.0 * (1.0 - q) ** 0.62 + 4.0
        m = max(6, int(TAU * r / 13.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            p = c + UP * 150.0 * q + RIGHT * 8.0 * math.sin(q * 5.0) + v * r * (1.0 + 0.14 * math.cos(5.0 * a))
            if np.linalg.norm(p - hole) < 14.0:
                continue
            f.plate(p, W.unit(v + UP * 0.35), W.unit(UP - v * 0.2), (TAU * r / m * 0.88, 5.0, 8.3), "hill")
    way = [P(92.0, -34.0), P(78.0, -26.0), P(50.0, -22.0), P(22.0, -20.0), P(-2.0, -26.0), P(-18.0, -32.0)]

    def stripe(p):                                               # the shoulder stripe, cut through, narrow at the back end
        x, y = float(p @ RIGHT), float(p @ UP)
        return 0.0 < x < 44.0 and abs(y - (-30.0 + 0.50 * x)) < 6.4 - 0.10 * x
    body(f, way, [12.0, 26.0, 28.0, 26.0, 18.0, 13.0], [11.0, 19.0, 21.0, 19.0, 14.0, 11.0], 21, 17, "body", skip=stripe)
    body(f, [P(-14.0, -30.0), P(-30.0, -35.0), P(-56.0, -41.0), P(-84.0, -46.0)], [13.5, 11.0, 7.4, 5.0], [11.0, 9.4, 6.6, 4.6], 15, 10, "face", thick=2.8, skip=lambda p: math.hypot(float(p @ RIGHT) + 31.0, float(p @ UP) + 31.0) < 3.6)
    for e in (-1.0, 1.0):
        f.plate(P(-14.0, -14.0, 9.0 * e), W.unit(NEAR + RIGHT * 0.3), UP, (8.0, 3.4, 7.0), "ear")
        for x0, x1, x2, w in ((8.0, 2.0 - 9.0 * e, 6.0 - 10.0 * e, 17.0), (78.0, 82.0 + 8.0 * e, 76.0 + 8.0 * e, 19.0)):
            string(f, [P(x0, -40.0, 12.0 * e), P(x1, -66.0, 14.0 * e), P(x2, -94.0, 14.0 * e)], [w, w * 0.72, w * 0.66], 0.95, "leg", step=8.4)
            f.plate(P(x2 - 9.0, -95.0, 14.0 * e), UP, RIGHT, (11.0, 5.0, 10.0), "leg")
    for i in range(12):                                          # the tail: a stout rod with long hair hanging from it
        q = (i + 0.5) / 12
        p = P(96.0 + 66.0 * q, -28.0 + 16.0 * math.sin(q * 2.8) - 14.0 * q)
        f.plate(p, UP, RIGHT, (9.0 - 4.0 * q, 7.0, 5.4), "tail")
        L = 20.0 + 38.0 * math.sin(math.pi * (0.16 + 0.70 * q))
        for g, share in ((-1.0, 1.0), (1.0, 0.34)):
            v = W.unit(UP * g + RIGHT * (0.42 + 0.3 * q))
            n = max(1, int(L * share / 10.0))
            for k in range(n):
                for z in (-1.0, 1.0):
                    f.plate(p + v * (9.0 + L * share * (k + 0.2) / n) + NEAR * z * 3.4, NEAR, v, (5.0, 3.0, L * share / n * 0.9), "tail")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def woodpecker_trunk():
    """A woodpecker at work: a standing trunk with a round nest hole high up and a row of pecked holes, and the bird clamped to its side, propped on its stiff tail, crest up, head drawn back to strike."""
    f = Figure()

    def T(y, x=0.0):
        return P(-62.0 + 0.04 * y + x, y)
    dug = [(T(66.0) + NEAR * 26.0, 13.0), (T(4.0) + NEAR * 26.0, 5.0), (T(-22.0, -9.0) + NEAR * 26.0, 5.0), (T(-60.0, 8.0) + NEAR * 26.0, 5.0)]
    for i in range(29):                                          # the trunk
        y = -118.0 + 8.6 * i
        r = 27.0 + 15.0 * max(0.0, (-80.0 - y) / 40.0) ** 1.5 + 1.6 * math.sin(i * 1.3)
        m = int(TAU * r / 10.6)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            p = T(y) + v * r
            if any(math.hypot(float((p - c) @ RIGHT), float((p - c) @ UP)) < w * (1.0 if float(p @ NEAR) > 0 else 1.15) for c, w in dug):
                continue
            f.plate(p, v, UP, (TAU * r / m * 0.90, 4.6, 8.0), "bark")
    for k in range(13):                                          # the rim of the nest hole
        a = TAU * k / 13
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        f.plate(dug[0][0] + v * 15.0 + NEAR * 3.0, NEAR, W.unit(np.cross(NEAR, v)), (4.6, 4.6, 6.6), "rim")
    for y, v in ((84.0, P(-0.85, 0.5)), (102.0, P(0.72, 0.7))):
        v = W.unit(v)
        string(f, [T(y) + v * 30.0, T(y) + v * 74.0], [13.0, 8.0], 0.95, "bough", step=9.0)
        for g in (-1.0, 0.0, 1.0):
            d = W.unit(v + np.cross(NEAR, v) * 0.8 * g)
            for q in range(3):
                f.plate(T(y) + v * 74.0 + d * (8.0 + 9.4 * q), W.unit(NEAR + d * 0.2), d, ((11.0, 14.0, 8.0)[q], 3.4, 8.8), "leaf")
    way = [P(16.0, -78.0), P(15.0, -58.0), P(18.0, -28.0), P(26.0, 0.0), P(36.0, 20.0), P(40.0, 34.0)]
    body(f, way, [7.0, 17.0, 25.0, 23.0, 14.0, 13.0], [6.0, 15.0, 22.0, 20.0, 12.0, 11.0], 21, 15, "bird",
         skip=lambda p: float(p @ RIGHT) > 24.0 and any(abs(float(p @ UP) - y) < 3.4 for y in (-52.0, -34.0, -16.0)))
    h = P(36.0, 46.0)
    shell(f, h, RIGHT, UP, NEAR, 18.0, 14.0, 13.0, 7, 13, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 5.0, float((p - h) @ UP) - 3.0) < 3.8)
    for i in range(7):                                           # the bill, a chisel aimed at the trunk
        q = (i + 0.5) / 7
        for z in (-1.0, 1.0):
            f.plate(h + P(-19.0 - 36.0 * q, -2.0) + NEAR * z * 1.9 * (1.4 - q), UP, RIGHT, (3.4, 7.6 - 4.6 * q, 4.9), "bill")
    for i in range(6):                                           # the crest, swept back to a point
        v = W.unit(P(0.86, 0.18 + 0.20 * i))
        for g in range(3 if i > 1 else 2):
            f.plate(h + P(6.0, 8.0) + v * (12.0 + 8.4 * g), NEAR, v, (5.0 - 1.0 * g, 4.6, 7.8), "crest")
    for k in range(5):                                           # the tail, a stiff prop against the bark
        z = 5.0 * (k - 2)
        for i in range(5):
            f.plate(P(12.0 - 5.4 * i, -84.0 - 8.4 * i, z * (1.0 + 0.14 * i)), W.unit(RIGHT - UP * 0.5), W.unit(P(-0.54, -0.84)), (4.6, 4.0, 9.0), "tail")
    for e in (-1.0, 1.0):
        for y in (-24.0, -40.0):
            string(f, [P(4.0, y, 12.0 * e), P(-16.0, y + 7.0, 13.0 * e)], [6.6, 5.6], 0.95, "leg", step=7.0)
        for i in range(8):                                       # the folded wing
            q = (i + 0.5) / 8
            w = 25.0 * math.sin(math.pi * (0.18 + 0.72 * q)) ** 0.8
            for k in (-0.5, 0.5):
                f.plate(P(32.0 - 9.0 * q, 6.0 - 84.0 * q) + RIGHT * k * w * 0.95 + NEAR * e * (25.0 - 8.0 * q * q), W.unit(NEAR * e + RIGHT * 0.4 * k), W.unit(P(-9.0, -84.0)), (w * 0.46, 3.4, 9.6), "wing")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def seahorse_weed():
    """A seahorse holding on: upright, nose down, belly out, ringed with ridges from neck to tail, a crown on its head and a fan of a fin on its back, the tail wound about a stem of ribbon weed that streams beside it."""
    f = Figure()
    way, r = [], []
    for i in range(27):                                          # crown of the neck down to the tail's hook
        q = i / 26
        way.append(P(60.0 - 26.0 * math.sin(q * 4.1), 66.0 - 132.0 * q))
        r.append(12.0 + 17.0 * math.exp(-((q - 0.34) / 0.20) ** 2) - 6.0 * max(0.0, q - 0.5) * 2.0)
    end = way[-1]
    for i in range(1, 15):                                       # and round the stem
        a = i / 14 * TAU * 1.12
        way.append(end + P(-19.0 * (1 - math.cos(a)), -15.0 * math.sin(a) - 7.0 * i / 14, 3.0 * i / 14 * 3))
        r.append(max(3.4, 6.4 - 0.24 * i))
    n = len(way) - 1
    for i in range(n):
        p, d = (way[i] + way[i + 1]) / 2, way[i + 1] - way[i]
        L = float(np.linalg.norm(d))
        d = d / L
        o = W.unit(np.cross(NEAR, d))
        R = (r[i] + r[i + 1]) / 2 + (2.6 if i % 2 == 0 else 0.0)            # every second ring stands proud
        g = max(5, int(TAU * R / 9.0))
        for k in range(g):
            a = TAU * (k + 0.5 * (i % 2)) / g
            v = o * math.cos(a) + NEAR * math.sin(a) * 0.8
            f.plate(p + v * R, W.unit(v), d, (TAU * R / g * 0.84, 3.2 + (1.6 if i % 2 == 0 else 0.0), L * 0.86), "body")
    h = way[0] + P(-12.0, 14.0)
    shell(f, h, RIGHT, UP, NEAR, 22.0, 17.0, 14.0, 8, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 4.0, float((p - h) @ UP) - 2.0) < 5.0)
    d = W.unit(P(-0.88, -0.47))
    for i in range(8):                                           # the pipe of a snout, flared at the lips
        R = 7.2 - 1.6 * math.sin(math.pi * i / 7)
        for k in range(7):
            a = TAU * k / 7
            v = W.unit(np.cross(NEAR, d)) * math.cos(a) + NEAR * math.sin(a)
            f.plate(h + d * (20.0 + 5.6 * i) + v * R, v, d, (TAU * R / 7 * 0.86, 2.6, 5.2), "snout")
    for i in range(5):                                           # the crown
        v = W.unit(P(0.44 * (i - 1.4), 1.0))
        for g in range(2):
            f.plate(h + P(4.0, 6.0) + v * (15.0 + 7.4 * g), NEAR, v, (5.4 - 1.6 * g, 4.6, 7.0), "crown")
    root = way[11]
    for i in range(8):                                           # the fin on its back
        a = -0.62 + 1.24 * i / 7
        v = RIGHT * math.cos(a) + UP * math.sin(a)
        for g in range(2):
            f.plate(root + v * (r[11] + 9.0 + 9.0 * g), NEAR, v, (4.2 + 2.0 * g, 2.6, 8.4), "fin")
    for k, (x, sway, tall) in enumerate(((-34.0, 7.0, 84.0), (-62.0, 12.0, 118.0), (122.0, 13.0, 206.0), (100.0, 9.0, 130.0))):   # ribbon weed
        m = int(tall / 11.0)
        q0 = None
        for i in range(m + 1):
            q = i / m
            p = P(end @ RIGHT - 19.0 if k == 0 else x, -112.0 + tall * q, (0.0, -14.0, -16.0, 20.0)[k] * (1.0 if k else 0.0)) + RIGHT * sway * math.sin(q * 6.0 + k) * (q if k else q * q * 1.5)
            if k == 0:
                p = p - RIGHT * 26.0 * max(0.0, q - 0.45) ** 1.1
            if q0 is not None:
                w = 11.0 if k == 0 else 17.0 * math.sin(math.pi * (0.22 + 0.70 * q)) ** 0.7
                f.plate((p + q0) / 2, W.unit(NEAR + RIGHT * 0.5 * math.sin(q * 7.0 + k)), p - q0, (w * (1.0 if k else (0.55 if q < 0.36 else 1.2)), 3.2, float(np.linalg.norm(p - q0)) * 0.94), "weed")
            q0 = p
    for i in range(4):                                           # the bed
        R = 18.0 + 24.0 * i
        m = int(TAU * R / 22.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.6
            f.plate(P(34.0, -118.0) + v * R, UP, v, (TAU * R / m * 0.8, 5.0, 15.0), "sand")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "AnteaterHill": (anteater_hill, "a tall fluted hill with a hole in it, and a long-faced animal with a broom of a tail reaching in",
        "All day, a lick at a time. Each element is its own plant."),
    "WoodpeckerTrunk": (woodpecker_trunk, "a standing trunk with a round hole high up, and a crested bird clamped to its side, drawn back to strike",
        "Who is it? Each element is its own plant."),
    "SeahorseWeed": (seahorse_weed, "ribbon weed streaming, and an upright ringed swimmer with a crown, its tail wound about a stem",
        "It has let go once and did not care for it. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
