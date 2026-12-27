#!/usr/bin/env python3
"""Holds: an ibex on a crag, an orangutan on a vine, and a dragonfly at rest on a reed."""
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


def ibex_crag():
    """An ibex on the point of a crag: all four feet drawn together on the last ledge, a short deep body, a beard, and two great ridged horns that sweep up and right over its back."""
    f = Figure()
    def edge(y, a):                                              # how far out the rock stands at a height, in facets
        k = max(0.0, (-46.0 - y) / 78.0)
        return (24.0 + 74.0 * k ** 0.85) * (1.0 + 0.13 * math.cos(3.0 * a + 1.0) + 0.10 * math.sin(5.0 * a + 9.0 * k))
    for i in range(9):
        y = -50.0 - 9.0 * i
        m = int(TAU * edge(y, 0.4) * 0.8 / 17.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.72
            f.plate(P(10.0 + 14.0 * i / 8, y) + o * edge(y, a), W.unit(o + UP * 0.6), W.unit(np.cross(o, UP)), (12.0, 7.0, TAU * edge(y, a) * 0.8 / m * 0.88), "crag")
    for x in (-10.0, 8.0, 26.0):
        for z in (-11.0, 5.0):
            f.plate(P(x + 4.0, -45.0, z + 3.0), UP, RIGHT, (15.0, 6.0, 17.0), "crag")
    m0 = P(0.0, 56.0)
    way = [P(62.0, 34.0), P(50.0, 38.0), P(28.0, 38.0), P(4.0, 42.0), P(-14.0, 50.0), P(-28.0, 72.0), P(-38.0, 92.0)]
    body(f, way, [10.0, 21.0, 23.0, 25.0, 21.0, 14.0, 11.0], [9.0, 16.0, 19.0, 19.0, 15.0, 10.0, 8.0], 21, 15, "body")
    h = P(-50.0, 98.0)
    d = W.unit(P(-0.88, -0.47))
    o = W.unit(P(-0.47, 0.88))
    body(f, [h - d * 12.0, h, h + d * 16.0, h + d * 31.0], [11.0, 13.0, 9.6, 6.4], [9.0, 10.0, 7.4, 5.6], 9, 11, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 3.0, float((p - h) @ o) - 4.0) < 4.0)
    for e in (-1.0, 1.0):
        v = W.unit(P(0.5, 0.1, 0.9 * e))
        for g in range(2):
            f.plate(h + P(8.0, 3.0, 9.0 * e) + v * (5.0 + 7.4 * g), UP, v, (7.0 - 2.0 * g, 3.0, 7.0), "ear")
        prev = None
        for i in range(17):                                      # a horn, ridged at every other step
            q = i / 16
            a = math.pi * (0.66 - 0.98 * q)
            p = P(6.0, 92.0, 6.0 * e + 20.0 * q * e) + RIGHT * math.cos(a) * 62.0 + UP * math.sin(a) * 58.0 - P(27.0 - 0.0, 38.0)
            if prev is not None:
                c = (p + prev) / 2
                u = p - prev
                L = float(np.linalg.norm(u))
                w = 12.6 - 8.4 * q + (2.6 if i % 2 else 0.0)
                n = W.unit(np.cross(NEAR, u))
                for g in (-1.0, 1.0):
                    f.plate(c + n * g * w * 0.27, n, u / L, (w, w * 0.46, L * 0.90), "horn")
            prev = p
        fx = (-6.0 + 5.0 * e, 27.0 + 5.0 * e)
        for x0, x1, w in ((-6.0, fx[0], 13.0), (52.0, fx[1], 15.0)):
            string(f, [P(x0, 26.0, 10.0 * e), P((x0 + x1) / 2 + (4.0 if x0 > 0 else -3.0), -6.0, 9.0 * e), P(x1, -40.0, 7.0 * e)], [w, 8.6, 7.4], 0.95, "leg", step=8.4)
    for i in range(3):                                           # beard and tail
        f.plate(h + d * 14.0 - o * 11.0 - UP * (4.0 + 8.0 * i), NEAR, UP, (8.0 - 2.0 * i, 5.0, 7.6), "beard")
        f.plate(P(70.0 + 3.0 * i, 40.0 + 7.0 * i), RIGHT, UP, (7.0 - 1.4 * i, 4.0, 7.0), "tail")
    for x, z, a in ((-58.0, 34.0, 0.4), (78.0, 40.0, 2.0), (92.0, 8.0, 1.0)):       # tufts in the cracks
        for k in range(4):
            v = W.unit(UP + P(0.5 * math.cos(a + k * 1.6), 0.0, 0.5 * math.sin(a + k * 1.6)))
            f.plate(P(x, -88.0 - abs(x) * 0.06, z) + v * 13.0, W.unit(np.cross(v, NEAR + UP * 0.1)), v, (4.0, 3.0, 17.0), "tuft")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def orang_vine():
    """An orangutan hanging by one long arm from a vine: the other arm out to a fruit, legs loose, long hair streaming from the arms, a high domed head with broad cheek flanges and a round muzzle, facing you."""
    f = Figure()
    string(f, [P(-128.0, 120.0), P(-40.0, 108.0), P(40.0, 112.0), P(130.0, 128.0)], [12.0, 15.0, 15.0, 12.0], 0.95, "vine", step=10.6)
    for x, y0, L, k in ((-104.0, 112.0, 132.0, 0.0), (112.0, 116.0, 150.0, 1.4), (88.0, 112.0, 70.0, 2.4)):
        string(f, [P(x + 5.0 * math.sin(k + 4.0 * q), y0 - L * q, 5.0 * math.cos(k + 4.0 * q)) for q in (0.06, 0.35, 0.65, 1.0)], [6.0, 6.0, 5.0, 4.0], 0.95, "vine", step=10.0)
        for q in (0.35, 0.65, 0.95):
            v = W.unit(P(0.9 if q == 0.65 else -0.9, -0.4))
            for g in range(3):
                f.plate(P(x + 5.0 * math.sin(k + 4.0 * q), y0 - L * q) + v * (9.0 + 8.4 * g), NEAR, v, ((9.0, 13.0, 7.0)[g], 3.0, 8.0), "leaf")
    b = [P(6.0, -84.0), P(8.0, -62.0), P(6.0, -34.0), P(0.0, -8.0)]
    move = P(12.0, -4.0, -4.0)
    b = [p + move for p in b]
    body(f, b, [22.0, 35.0, 37.0, 26.0], [18.0, 29.0, 31.0, 22.0], 13, 19, "body")
    h = P(4.0, 14.0, 22.0) + move                                  # the face, broad and flat, with a dark mask cut round the eyes

    def hole(p):
        x, y = float((p - h) @ RIGHT), float((p - h) @ UP)
        return min(math.hypot(x - 10.0, y - 8.0), math.hypot(x + 10.0, y - 8.0)) < 8.0
    shell(f, h + UP * 5.0, RIGHT, UP, NEAR, 25.0, 28.0, 14.0, 13, 24, "head", thick=2.8, skip=hole)
    for e in (-1.0, 1.0):
        for i in range(7):                                       # the cheek flanges, two half moons
            a = -1.25 + 2.5 * (i + 0.5) / 7
            o = P(math.cos(a) * e, math.sin(a) * 1.15)
            for g in range(3):
                f.plate(h + P(5.0 * e, 0.0, 6.0) + o * (25.0 + 8.6 * g), W.unit(NEAR + o * 0.25), W.unit(o), (10.0 + 2.4 * g, 4.6, 8.0), "cheek")
    m0 = h + P(0.0, -21.0, 13.0)
    shell(f, m0, RIGHT, UP, NEAR, 19.0, 13.0, 14.0, 7, 15, "muzzle", thick=2.8, skip=lambda p: abs(float((p - m0) @ UP) + 2.0) < 2.6 and abs(float((p - m0) @ RIGHT)) < 12.0)

    def limb(way, w, hair):
        string(f, way, w, 0.95, "limb", step=8.4)
        for a_, b_, n in zip(way, way[1:], hair):
            for i in range(n):
                p = a_ + (b_ - a_) * (i + 0.5) / n
                for z in (-1.0, 1.0):
                    f.plate(p - UP * 17.0 + NEAR * z * 4.0, W.unit(NEAR + RIGHT * 0.3 * z), W.unit(-UP + NEAR * z * 0.1), (7.0, 3.0, 15.0 + 5.0 * (i % 2)), "hair")
    limb([P(-16.0, -12.0) + move, P(-52.0, 38.0), P(-44.0, 104.0)], [23.0, 17.0, 14.0], (6, 3))           # the arm it hangs by
    limb([P(30.0, -12.0) + move, P(74.0, -30.0, 10.0), P(96.0, 8.0, 14.0)], [23.0, 17.0, 13.0], (5, 4))        # and the one with the fruit
    limb([P(-12.0, -78.0) + move, P(-46.0, -92.0, 14.0), P(-58.0, -124.0, 10.0)], [22.0, 16.0, 13.0], (4, 2))
    limb([P(22.0, -80.0) + move, P(56.0, -100.0, 14.0), P(48.0, -134.0, 10.0)], [22.0, 16.0, 13.0], (4, 2))
    for k in range(4):                                           # fingers over the vine
        f.plate(P(-56.0 + 8.0 * k, 121.0, 0.0), UP, NEAR, (6.4, 5.0, 24.0), "hand")
    for at in (P(-60.0, -130.0, 12.0), P(46.0, -140.0, 12.0)):
        for k in range(4):
            f.plate(at + P(6.4 * (k - 1.5), -7.0, 4.0), NEAR, W.unit(P(0.12 * (k - 1.5), -1.0)), (5.4, 4.6, 13.0), "hand")
    fruit = P(98.0, 30.0, 14.0)
    shell(f, fruit, RIGHT, UP, NEAR, 14.0, 13.0, 14.0, 6, 12, "fruit", thick=3.0)
    for k in range(3):
        f.plate(fruit + P(12.0 * (k - 1), -15.0), NEAR, W.unit(P(0.5 * (k - 1), 1.0)), (5.0, 5.0, 10.0), "hand")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def dragonfly_reed():
    """A dragonfly at rest on a bulrush: four long netted wings held out flat, each with a dark cell near its tip, two great eyes that meet, a barrel of a chest and a long thin jointed tail, and blades of rush about it."""
    f = Figure()
    string(f, [P(-14.0, -124.0, -12.0), P(-8.0, -60.0, -12.0), P(-2.0, 14.0, -14.0)], [6.0, 6.0, 5.0], 0.95, "rush", step=10.0)
    for i in range(6):                                           # the brown head of the rush
        for k in range(6):
            a = TAU * (k + 0.5 * (i % 2)) / 6
            f.plate(P(0.0, 26.0 + 8.4 * i, -14.0) + (RIGHT * math.cos(a) + NEAR * math.sin(a)) * 8.0, RIGHT * math.cos(a) + NEAR * math.sin(a), UP, (7.4, 3.6, 7.8), "rush")
    f.plate(P(0.0, 84.0, -14.0), NEAR, UP, (4.0, 4.0, 14.0), "rush")
    for x, lean, tall in ((-44.0, -46.0, 168.0), (30.0, 40.0, 184.0), (-24.0, -10.0, 120.0), (52.0, 62.0, 116.0)):       # blades
        q0 = None
        n = int(tall / 11.0)
        for i in range(n + 1):
            q = i / n
            p = P(x + lean * q ** 1.8, -124.0 + tall * (q - 0.18 * q ** 3), -26.0)
            if q0 is not None:
                f.plate((p + q0) / 2, W.unit(NEAR + RIGHT * 0.3), p - q0, (11.0 * (1.0 - q) ** 0.6 + 3.0, 3.2, float(np.linalg.norm(p - q0)) * 0.94), "blade")
            q0 = p
    for k in range(26):                                          # the mud it all stands in
        a = k * 2.39996
        d = 12.0 * math.sqrt(k + 0.5)
        f.plate(P(4.0, -128.0, -20.0) + RIGHT * math.cos(a) * d * 1.2 + NEAR * math.sin(a) * d * 0.7, UP, RIGHT, (17.0, 5.0, 15.0), "mud")
    top = W.unit(P(0.42, 0.90))                                    # the insect lies across the picture, seen from above
    out = W.unit(P(0.90, -0.42))
    c = P(8.0, 46.0, 22.0)
    shell(f, c, out, top, NEAR, 14.0, 22.0, 13.0, 7, 12, "chest", thick=3.0)
    for e in (-1.0, 1.0):
        shell(f, c + top * 32.0 + out * e * 8.4, out, top, NEAR, 9.0, 11.0, 10.0, 5, 9, "eye", thick=2.8)
    q0 = c - top * 22.0
    for i in range(10):                                          # the tail, in ten joints
        L = 11.6
        w = (13.0, 9.6, 8.0, 7.4, 7.4, 7.4, 8.0, 9.4, 10.0, 7.0)[i]
        p = q0 - top * (L * (i + 0.5))
        for a in range(4):
            v = out * math.cos(TAU * a / 4 + 0.78) + NEAR * math.sin(TAU * a / 4 + 0.78)
            f.plate(p + v * w * 0.52, v, top, (w * 0.82, 2.8, L * 0.86), "tail")
    for e in (-1.0, 1.0):
        f.plate(q0 - top * 123.0 + out * e * 3.6, NEAR, W.unit(-top + out * 0.35 * e), (3.0, 3.0, 11.0), "tail")
        for lift, at, L, wide in ((0.26, 9.0, 112.0, 25.0), (-0.24, -9.0, 106.0, 31.0)):        # fore wing and hind wing
            s = W.unit(out * e + top * lift)
            b = W.unit(np.cross(NEAR, s))
            b = b if b @ top > 0 else -b
            n = 12
            for i in range(n):
                q = (i + 0.5) / n
                w = wide * math.sin(math.pi * (0.12 + 0.80 * q ** 0.8)) ** 0.62
                rows = 3
                for g in range(rows):
                    if g == 2 and i == 9:                          # the dark cell on the front edge
                        continue
                    f.plate(c + top * at + out * e * 13.0 + s * L * q + b * (w * ((g + 0.5) / rows - 0.62)) + NEAR * (3.0 * math.sin(q * 3.0)), W.unit(NEAR + b * 0.12 * (g - 1)), s, (w / rows * 0.84, 2.6, L / n * 0.86), "wing")
        for k in range(3):
            string(f, [c + out * e * 10.0 + top * (14.0 - 9.0 * k) - NEAR * 6.0, P(2.0 * e, 44.0 + 12.0 * (1 - k), -4.0)], [3.6, 3.0], 0.95, "leg", step=7.6)
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "IbexCrag": (ibex_crag, "a crag narrowing to a ledge, and on the ledge a stout bearded animal with two ridged horns swept over its back",
        "Four feet, room for three. Each element is its own plant."),
    "OrangVine": (orang_vine, "a hanging vine, and a long-armed shaggy animal with a broad flat face swinging from it by one hand, a fruit in the other",
        "No hurry in it at all. Each element is its own plant."),
    "DragonflyReed": (dragonfly_reed, "a bulrush among its blades, and across it a thin jointed flier with four long netted wings held flat",
        "It has kept this post a very long time. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
