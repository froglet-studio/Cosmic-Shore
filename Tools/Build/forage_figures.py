#!/usr/bin/env python3
"""Forage: a hedgehog in fallen leaves, a heron at the water's edge, and an ostrich over its eggs."""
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


def hedgehog_leaves():
    """A hedgehog rooting through fallen leaves: a dome all over spines that point back and up, a bare pointed face low in front with a ball of a nose, small round ears, short feet, and big lobed leaves on the ground, one spiked on its back."""
    f = Figure()
    c = P(24.0, -64.0)

    def face(p):
        return float((p - c) @ RIGHT) < -48.0
    shell(f, c, RIGHT, UP, NEAR, 74.0, 50.0, 52.0, 11, 26, "coat", thick=4.0, lo=0.0, hi=0.66, skip=face)
    n = 170
    for k in range(n):                                           # the spines
        z = 1.0 - 1.28 * (k + 0.5) / n
        a = k * 2.39996
        r = math.sqrt(1.0 - z * z)
        u = RIGHT * r * math.cos(a) + NEAR * r * math.sin(a) + UP * z
        if r * math.cos(a) < -0.66:
            continue
        p = c + RIGHT * 74.0 * float(u @ RIGHT) + UP * 50.0 * float(u @ UP) + NEAR * 52.0 * float(u @ NEAR)
        v = W.unit(RIGHT * float(u @ RIGHT) / 74.0 + UP * float(u @ UP) / 50.0 + NEAR * float(u @ NEAR) / 52.0)
        d = W.unit(v + RIGHT * 0.45)
        for g in range(2):
            f.plate(p + v * 3.0 + d * (8.0 + 10.4 * g), W.unit(np.cross(d, NEAR + RIGHT * 0.1)), d, (4.6 - 1.6 * g, 4.0 - 1.4 * g, 10.0), "spine")
    d = W.unit(P(-0.94, -0.34))                                    # the face, a cone out from under the fringe
    h = c + P(-46.0, 0.0)
    eye = h + d * 26.0 + UP * 5.0
    for i in range(10):
        q = (i + 0.5) / 10
        r = 30.0 * (1.0 - q) ** 0.85 + 5.0
        m = max(7, int(TAU * r / 8.6))
        o = W.unit(np.cross(NEAR, d))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = o * math.cos(a) + NEAR * math.sin(a)
            p = h + d * 58.0 * q + v * r
            if math.hypot(float((p - eye) @ RIGHT), float((p - eye) @ UP)) < 9.5:
                continue
            f.plate(p, W.unit(v + d * 0.5), d, (TAU * r / m * 0.88, 3.0, 5.4), "face")
    shell(f, h + d * 64.0, RIGHT, UP, NEAR, 7.0, 7.0, 7.0, 4, 8, "nose", thick=2.6)
    for e in (-1.0, 1.0):
        for k in range(5):
            a = math.pi * (k + 0.5) / 5
            f.plate(h + P(-8.0, 24.0, 21.0 * e) + (RIGHT * math.cos(a) + UP * math.sin(a)) * 7.0, W.unit(NEAR * e - RIGHT * 0.3), RIGHT * math.cos(a) + UP * math.sin(a), (4.8, 3.0, 10.0), "ear")
        for x in (-26.0, 68.0):
            string(f, [P(x, -84.0, 24.0 * e), P(x - 4.0, -101.0, 26.0 * e)], [12.0, 10.0], 0.95, "foot", step=8.0)
            for i in range(3):
                f.plate(P(x - 12.0, -103.0, 26.0 * e + 6.0 * (i - 1)), UP, RIGHT, (4.6, 4.0, 9.0), "foot")
    rng = [(-118.0, 30.0, 0.4, 1.0), (-84.0, 58.0, 2.4, 1.1), (-34.0, 60.0, 0.1, 1.0), (18.0, 66.0, 2.9, 1.15), (72.0, 58.0, 0.9, 1.0), (112.0, 26.0, 2.2, 1.0),
           (-104.0, -22.0, 1.2, 0.9), (-54.0, -46.0, 2.0, 1.0), (4.0, -58.0, 0.5, 1.0), (64.0, -52.0, 1.7, 1.0), (108.0, -18.0, 0.2, 0.9), (-60.0, 6.0, 2.7, 0.9), (20.0, 6.0, 1.0, 1.0)]

    def oak(at, up, along, k):
        """One lobed leaf: a rib and three pairs of round lobes."""
        s = W.unit(np.cross(up, along))
        for i in range(5):
            f.plate(at + along * (-26.0 + 11.6 * i) * k, up, along, (5.0 * k, 3.4, 10.8 * k), "leaf")
        for i, w in enumerate((8.0, 13.0, 11.0, 7.0)):
            for e in (-1.0, 1.0):
                f.plate(at + along * (-18.0 + 12.4 * i) * k + s * e * (3.4 + w / 2) * k, W.unit(up + s * e * 0.18), W.unit(s * e + along * 0.45), (9.4 * k, 3.0, w * k), "leaf")
    for x, z, a, k in rng:
        oak(P(x, -110.0, z), W.unit(UP + 0.16 * (RIGHT * math.cos(a * 3.0) + NEAR * math.sin(a * 3.0))), W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), k)
    oak(P(52.0, 14.0, 22.0), W.unit(P(0.3, 0.8, 0.5)), W.unit(P(0.9, -0.34, 0.0)), 1.1)
    lit(f)
    return f.finish(38.0, heart=ROOM)


def heron_edge():
    """A heron standing in the reeds on one leg, neck folded in an S and the dagger of a bill held level over ringed water; a plume streams back from its crown and a fish turns below."""
    f = Figure()
    for i, r in enumerate((20.0, 42.0, 64.0)):                     # rings where the fish is
        m = int(TAU * r / 19.0)
        for k in range(m):
            a = TAU * k / m
            f.plate(P(-74.0, -112.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.6, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.6 * math.cos(a)), (5.4, 3.4, 15.6), "water")
    for k in range(17):                                          # the bank
        a = k * 2.39996
        r = 13.0 * math.sqrt(k + 0.5)
        f.plate(P(52.0, -112.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.8, UP, RIGHT, (19.0, 6.0, 17.0), "bank")
    body(f, [P(106.0, -34.0), P(84.0, -20.0), P(58.0, -4.0), P(34.0, 8.0), P(14.0, 14.0)], [6.0, 16.0, 23.0, 22.0, 12.0], [6.0, 14.0, 20.0, 18.0, 10.0], 17, 15, "body")
    neck = [P(18.0, 14.0), P(-4.0, 20.0), P(-15.0, 34.0), P(-4.0, 52.0), P(16.0, 66.0), P(20.0, 84.0), P(6.0, 98.0)]
    body(f, neck, [11.0, 9.0, 8.0, 7.4, 7.2, 7.4, 8.0], [10.0, 8.4, 7.4, 7.0, 6.8, 7.0, 7.6], 22, 8, "neck", thick=3.0)
    h = P(-4.0, 100.0)
    shell(f, h, RIGHT, UP, NEAR, 18.0, 11.0, 10.0, 6, 12, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT) + 5.0, float((p - h) @ UP) - 2.0) < 3.6)
    d = W.unit(P(-0.97, -0.20))
    for i in range(11):                                          # the bill
        q = (i + 0.5) / 11
        for z in (-1.0, 1.0):
            f.plate(h + d * (17.0 + 74.0 * q) + NEAR * z * 2.2 * (1.3 - q), UP, d, (3.8, 9.4 - 6.4 * q, 6.4), "bill")
    string(f, [h + P(10.0, 7.0), h + P(38.0, 10.0), h + P(68.0, -4.0)], [5.4, 4.4, 3.0], 0.95, "plume", step=8.0)
    string(f, [h + P(12.0, 1.0), h + P(36.0, -1.0), h + P(56.0, -14.0)], [4.4, 3.6, 3.0], 0.95, "plume", step=8.0)
    for i in range(4):                                           # long plumes on the breast
        string(f, [P(2.0 + 6.0 * i, 6.0 - 4.0 * i, 4.0 - 3.0 * i), P(-4.0 + 7.0 * i, -26.0 - 4.0 * i, 6.0 - 4.0 * i)], [4.0, 3.0], 0.95, "plume", step=8.0)
    for i in range(10):                                          # the folded wing, long quills behind
        q = (i + 0.5) / 10
        w = 31.0 * math.sin(math.pi * (0.20 + 0.72 * q)) ** 0.8
        v = W.unit(P(84.0, -44.0))
        s = np.cross(NEAR, v)
        for e in (-1.0, 1.0):
            for k in range(3):
                f.plate(P(28.0 + 84.0 * q, 14.0 - 44.0 * q) + s * w * (k - 1.0) / 3 + NEAR * e * (25.0 - 10.0 * q ** 2 - 3.0 * abs(k - 1.0)), W.unit(NEAR * e + s * 0.3 * (k - 1.0)), v, (w / 3 * 0.92, 3.4, 8.8), "wing")
    string(f, [P(52.0, -24.0, 4.0), P(50.0, -40.0, 4.0), P(56.0, -68.0, 4.0), P(52.0, -106.0, 4.0)], [11.0, 6.4, 6.0, 5.6], 0.95, "leg", step=8.4)
    string(f, [P(66.0, -28.0, -6.0), P(46.0, -46.0, -6.0), P(24.0, -52.0, -5.0), P(38.0, -74.0, -4.0)], [10.0, 6.0, 5.6, 5.0], 0.95, "leg", step=8.4)
    for a in (-0.7, 0.0, 0.7, math.pi):
        v = -RIGHT * math.cos(a) + NEAR * math.sin(a)
        f.plate(P(52.0, -107.0, 4.0) + v * 11.0, UP, v, (4.0, 3.4, 15.0), "leg")
    for x, z, tall, lean, head in ((104.0, 22.0, 150.0, 8.0, 1), (124.0, -6.0, 178.0, 12.0, 1), (112.0, -28.0, 120.0, -6.0, 0), (92.0, -34.0, 164.0, -4.0, 1), (128.0, 26.0, 104.0, 14.0, 0)):   # reeds
        foot = P(x, -110.0, z)
        tip = P(x + lean, -110.0 + tall, z)
        string(f, [foot, (foot + tip) / 2 + RIGHT * lean * 0.1, tip], [6.0, 5.4, 4.6], 0.95, "reed", step=10.0)
        if head:
            for i in range(4):
                f.plate(tip + UP * (8.0 + 8.0 * i), NEAR, UP, (12.0, 12.0, 7.4), "reed")
    fish = P(-74.0, -104.0)
    shell(f, fish, W.unit(P(0.9, 0.3)), W.unit(P(-0.3, 0.9)), NEAR, 15.0, 6.6, 5.0, 4, 9, "fish", thick=2.4)
    for e in (-1.0, 1.0):
        f.plate(fish + P(19.0, 6.0 + 5.0 * e), NEAR, W.unit(P(0.9, 0.3 + 0.7 * e)), (5.0, 2.8, 11.0), "fish")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def ostrich_eggs():
    """An ostrich over its eggs: a great ball of plumes on two long bare legs, a bare neck twice as long as its body, a small flat head bending down to look, and a scrape in the sand full of huge eggs."""
    f = Figure()
    nest = P(-62.0, -106.0)
    for i in range(7):                                           # the sand, dished under the eggs
        r = 24.0 + 17.0 * i
        m = int(TAU * r / 23.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            p = P(-20.0, -118.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.62
            q = float(np.linalg.norm((p - nest) * 1.0)) / 40.0
            f.plate(p + UP * 7.0 * math.exp(-(q - 1.15) ** 2 * 9.0), W.unit(UP), RIGHT * math.cos(a) + NEAR * math.sin(a), (TAU * r / m * 0.72, 5.0, 14.6), "sand")
    for x, z, y in ((-38.0, 6.0, 0.0), (0.0, 16.0, 0.0), (38.0, 4.0, 0.0), (-20.0, -20.0, 0.0), (20.0, -22.0, 0.0)):
        shell(f, nest + P(x, 6.0 + y, z), UP, W.unit(P(1.0, 0.25)), NEAR, 14.0, 17.0, 14.0, 6, 9, "egg", thick=3.0)
    b = P(62.0, 18.0)
    shell(f, b, RIGHT, UP, NEAR, 50.0, 36.0, 36.0, 10, 20, "body", thick=4.0)
    for k in range(62):                                          # loose plumes
        z = 1.0 - 1.7 * (k + 0.5) / 62
        a = k * 2.39996
        r = math.sqrt(1.0 - z * z)
        u = P(r * math.cos(a), z, r * math.sin(a))
        if float(u @ RIGHT) < -0.72:
            continue
        p = b + P(50.0 * float(u @ RIGHT), 36.0 * float(u @ UP), 36.0 * float(u @ NEAR))
        v = W.unit(u + RIGHT * 0.5 - UP * 0.5)
        for g in range(2):
            f.plate(p + u * 5.0 + v * (6.0 + 9.4 * g), W.unit(np.cross(v, np.cross(u, v))), v, (11.0 - 3.0 * g, 3.0, 9.0), "plume")
    for k in range(9):                                           # the tail, a drooping tuft
        a = -0.9 + 0.225 * k
        v = W.unit(P(math.cos(a) * 0.9, 0.25 + 0.5 * math.sin(a), 0.55 * math.sin(k * 2.1)))
        for g in range(3):
            f.plate(b + P(48.0, 6.0) + v * (10.0 + 9.4 * g) - UP * 1.6 * g * g, W.unit(NEAR + UP * 0.2), v, (8.0, 3.0, 9.0), "tail")
    neck = [P(16.0, 24.0), P(-8.0, 50.0), P(-24.0, 84.0), P(-48.0, 104.0), P(-76.0, 96.0), P(-88.0, 72.0)]
    body(f, neck, [12.0, 9.0, 7.0, 6.4, 6.4, 7.0], [11.0, 8.4, 6.6, 6.0, 6.0, 6.6], 25, 8, "neck", thick=3.0)
    h = P(-92.0, 60.0)
    x = W.unit(P(-0.42, -0.90))
    shell(f, h, x, W.unit(P(-0.90, 0.42)), NEAR, 17.0, 11.6, 11.0, 6, 12, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ RIGHT), float((p - h) @ UP) - 2.0) < 5.0)
    for g, w in ((0.0, 13.0), (1.0, 11.0), (2.0, 8.0)):
        for z in (-1.0, 1.0):
            f.plate(h + x * (18.0 + 6.4 * g) + NEAR * z * 3.0, W.unit(np.cross(NEAR, x)), x, (w * 0.5, 5.4, 6.0), "bill")
    for e in (-1.0, 1.0):
        string(f, [P(58.0, -14.0, 15.0 * e), P(66.0 - 15.0 * e, -46.0, 15.0 * e)], [23.0, 14.0], 0.95, "leg", step=8.6)
        string(f, [P(67.0 - 15.0 * e, -54.0, 15.0 * e), P(56.0 - 28.0 * e, -112.0, 15.0 * e)], [10.0, 8.6], 0.95, "leg", step=8.6)
        for g in (-1.0, 1.0):
            v = W.unit(-RIGHT + NEAR * 0.3 * g)
            f.plate(P(54.0 - 28.0 * e, -113.0, 15.0 * e) + v * 9.0 + NEAR * 3.0 * g, UP, v, (6.4, 6.0, 18.0 + 4.0 * g), "leg")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "HedgehogLeaves": (hedgehog_leaves, "a dome of spines with a small pointed face, rooting among great lobed leaves, one of them stuck on its back",
        "It knows you are there. Each element is its own plant."),
    "HeronEdge": (heron_edge, "a tall still bird on one leg among reeds, its neck folded and its bill held out over ringed water",
        "Any minute now. Each element is its own plant."),
    "OstrichEggs": (ostrich_eggs, "a ball of plumes on two long legs, its bare neck bent over to look into a scrape full of great eggs",
        "Six. There were six. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
