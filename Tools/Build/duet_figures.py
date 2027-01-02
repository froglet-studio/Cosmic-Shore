#!/usr/bin/env python3
"""Poses: two cranes dancing, a leopard along a bough, and one rhinoceros beetle lifting another."""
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


def crane_dance():
    """Two cranes dancing: one leaping with its legs dangling and its wings thrown up, the other bowed low before it with wings half spread, long bills, long necks, and a bustle of plumes behind each."""
    f = Figure()
    foot = -128.0

    def crane(b, d, neck, h, hd, wing, legs, s):
        """b the breast, d the way the body points, neck three points on to the head at h, hd the way it looks; s the side it faces."""
        o = W.unit(np.cross(NEAR, d))
        o = o if o @ UP > 0 else -o
        body(f, [b - d * 40.0, b - d * 24.0, b - d * 2.0, b + d * 16.0, b + d * 28.0], [7.0, 16.0, 20.0, 16.0, 8.0], [7.0, 14.0, 17.0, 14.0, 7.0], 11, 16, "body", thick=3.0)
        hose(f, [b + d * 26.0 + o * 3.0] + neck + [h], 8.0, 5.0, 15, "neck", around=7)
        ho = W.unit(np.cross(NEAR, hd))
        ho = ho if ho @ UP > 0 else -ho
        e0 = h + hd * 5.0 + ho * 2.0
        shell(f, h + hd * 3.0, hd, ho, NEAR, 12.0, 8.4, 8.0, 7, 11, "head", thick=2.6, skip=lambda p: math.hypot(float((p - e0) @ hd), float((p - e0) @ ho)) < 2.9)
        string(f, [h + hd * 14.0, h + hd * 46.0], [5.4, 2.6], 0.95, "bill", step=7.0)
        for k in range(9):                                       # the bustle
            v = W.unit(-d * (1.0 - 0.06 * k) - o * (0.10 + 0.12 * k) + NEAR * 0.26 * (k % 3 - 1))
            for i in range(3):
                f.plate(b - d * 34.0 + v * (6.0 + 10.0 * i), W.unit(np.cross(v, NEAR + 0.3 * o)), v, (6.4 - 1.0 * i, 3.0, 9.4), "plume")
        for e in (-1.0, 1.0):
            out, back, L = wing(e)
            nn = W.unit(np.cross(out, back))
            for i in range(9):
                q = (i + 0.5) / 9
                for g in range(3):
                    f.plate(b + d * 8.0 + o * 9.0 + NEAR * 14.0 * e + out * L * q + back * (11.0 * (g - 0.4) + 14.0 * q * q), nn, back, (L / 9 * 0.90, 3.2, 10.0), "wing")
            for g in range(6):                                   # long end feathers
                v = W.unit(out * (1.0 - 0.10 * g) + back * (0.10 + 0.24 * g))
                for i in range(3):
                    f.plate(b + d * 8.0 + o * 9.0 + NEAR * 14.0 * e + out * L * 0.96 + back * (8.0 + 4.2 * g) + v * (6.0 + 9.0 * i), nn, v, (5.0 - 0.8 * i, 3.0, 8.4), "wing")
        for pts in legs:
            string(f, pts, [7.4, 5.0, 5.4, 4.4, 4.0][:len(pts)], 0.95, "leg", step=9.0)

    # the one in the air, on the right, facing left
    b = P(74.0, 26.0)
    d = W.unit(P(-0.72, 0.70))
    crane(b, d, [P(38.0, 66.0), P(40.0, 86.0), P(34.0, 106.0)], P(24.0, 118.0), W.unit(P(-0.90, 0.44)),
          lambda e: (W.unit(P(0.20, 0.72) + NEAR * 0.62 * e), W.unit(P(0.94, -0.30)), 62.0),
          [[P(86.0, 8.0, 7.0), P(74.0, -20.0, 8.0), P(82.0, -52.0, 8.0), P(74.0, -66.0, 8.0)], [P(88.0, 6.0, -7.0), P(94.0, -24.0, -8.0), P(108.0, -54.0, -8.0), P(102.0, -68.0, -8.0)]], -1.0)
    # the one that bows, on the left, facing right
    b = P(-82.0, -50.0)
    d = W.unit(P(0.86, -0.50))
    crane(b, d, [P(-44.0, -78.0), P(-22.0, -70.0), P(-10.0, -50.0)], P(-3.0, -46.0, 0.0) + P(4.0, -6.0), W.unit(P(0.80, -0.60)),
          lambda e: (W.unit(P(-0.38, 0.58) + NEAR * 0.72 * e), W.unit(P(-0.86, -0.42)), 52.0),
          [[P(-88.0, -66.0, 8.0), P(-86.0, -84.0, 9.0), P(-98.0, -106.0, 9.0), P(-86.0, foot + 5.0, 9.0)], [P(-94.0, -64.0, -8.0), P(-98.0, -84.0, -9.0), P(-110.0, -106.0, -9.0), P(-100.0, foot + 5.0, -9.0)]], 1.0)
    for x, z in ((-86.0, 9.0), (-100.0, -9.0)):
        for a in (-0.5, 0.0, 0.5):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a))
            string(f, [P(x, foot + 3.0, z), P(x, foot + 3.0, z) + v * 16.0], [3.8, 3.0], 0.95, "leg", step=7.0)
    for x, y, z in ((74.0, -68.0, 8.0), (102.0, -70.0, -8.0)):
        for a in (-0.5, 0.0, 0.5):
            v = W.unit(-UP + RIGHT * 0.2 + NEAR * a)
            string(f, [P(x, y, z), P(x, y, z) + v * 14.0], [3.8, 3.0], 0.95, "leg", step=7.0)
    for k in range(60):                                          # snow, trodden
        a = k * 2.39996
        dd = 14.4 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0) + RIGHT * math.cos(a) * dd * 1.25 + NEAR * math.sin(a) * dd * 0.66, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (17.0, 5.0, 19.0), "snow")
    for k in range(9):                                           # and kicked up under the leaper
        f.plate(P(86.0 + 17.0 * math.sin(k * 2.1), foot + 10.0 + 5.0 * k, 15.0 * math.cos(k * 2.1)), NEAR, UP, (4.6, 4.6, 4.6), "snow")
    lit(f, clear=30.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def leopard_bough():
    """A leopard asleep along a bough: the long body draped on it, chin on the wood, all four legs and the tail hanging straight down, rosettes let into its side as dark rings, and the thorn tree's flat top above."""
    f = Figure()
    foot = -132.0
    hose(f, [P(128.0, foot, -4.0), P(120.0, -70.0, -4.0), P(124.0, -8.0, -4.0), P(116.0, 60.0, -4.0), P(124.0, 118.0, -4.0)], 20.0, 13.0, 24, "trunk", around=10)
    bough = [P(120.0, -8.0), P(88.0, 28.0), P(40.0, 46.0), P(-30.0, 48.0), P(-94.0, 52.0), P(-150.0, 74.0)]
    hose(f, bough, 13.0, 8.0, 30, "bough", around=8)
    way = [P(78.0, 58.0), P(66.0, 68.0), P(34.0, 78.0), P(0.0, 74.0), P(-34.0, 79.0), P(-54.0, 77.0), P(-66.0, 76.0)]
    spots = []
    for i in range(6):
        for g in range(-1, 3):
            spots.append((60.0 - 22.0 * i + 11.0 * (g % 2), 0.80 * g - 0.1))

    def rosette(p):
        """a ring of dark with a lit middle, on the near and the far flank"""
        x, y, z = float(p @ RIGHT), float(p @ UP), float(p @ NEAR)
        if z < 2.0 and y < 90.0 and x < 74.0:
            return True                                          # the far flank lies open: a lit wall behind the rings would hide them
        a = math.atan2(y - 76.0, abs(z) + 1e-6)
        for sx, sa in spots:
            q = math.hypot(x - sx, (a - sa) * 21.0)
            if 3.4 < q < 8.6:
                return True
        return False
    body(f, way, [9.0, 19.0, 21.0, 18.0, 22.0, 18.0, 13.0], [9.0, 20.0, 21.0, 18.0, 21.0, 17.0, 12.0], 30, 31, "leopard", thick=3.0, skip=rosette)
    d = W.unit(P(-0.72, -0.10) + NEAR * 0.72)
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    h = P(-84.0, 84.0, 10.0)

    def face(p):
        q = p - h
        if float(q @ d) < 0.0:
            return False
        return any(abs(float(q @ s) - 9.6 * g) < 5.6 and abs(float(q @ o) - 4.0 - 0.25 * g * (float(q @ s) - 9.6 * g)) < 2.8 for g in (-1.0, 1.0))
    shell(f, h, d, o, s, 23.0, 20.0, 23.0, 11, 20, "head", thick=2.8, skip=face)
    shell(f, h + d * 20.0 - o * 7.0, d, o, s, 10.0, 8.0, 11.0, 6, 11, "head", thick=2.6)
    for g in (-1.0, 1.0):
        for k in range(6):
            a = math.pi * (k + 0.5) / 6
            v = W.unit(o * math.sin(a) + s * math.cos(a) * 0.9)
            f.plate(h - d * 2.0 + o * 17.0 + s * 15.0 * g + v * 7.4, W.unit(d + v * 0.4), v, (4.6, 3.4, 6.6), "ear")
    for x, z, L in ((-44.0, 21.0, 74.0), (-60.0, -20.0, 66.0), (52.0, 22.0, 78.0), (38.0, -21.0, 70.0)):     # legs, hung like washing
        hose(f, [P(x, 70.0, z * 0.9), P(x - 3.0, 46.0, z * 1.1), P(x + 2.0, 46.0 - L * 0.5, z * 1.05), P(x - 2.0, 60.0 - L, z)], 11.5 if x > 0 else 10.0, 6.4, 11, "leg", around=8)
        shell(f, P(x - 4.0, 54.0 - L, z), RIGHT, UP, NEAR, 9.4, 8.0, 8.4, 5, 9, "leg", thick=2.8)
    string(f, [P(82.0, 56.0, 6.0), P(84.0, 30.0, 14.0), P(78.0, -6.0, 15.0), P(82.0, -42.0, 13.0), P(74.0, -66.0, 12.0), P(60.0, -70.0, 12.0)], [8.4, 8.0, 7.4, 7.0, 6.4, 5.4], 0.95, "tail", step=7.0)
    for a, b, w in ((P(120.0, 98.0, -4.0), P(60.0, 150.0, -10.0), 9.0), (P(122.0, 112.0, -4.0), P(168.0, 156.0, 4.0), 9.0), (P(121.0, 106.0, -4.0), P(110.0, 158.0, -20.0), 8.0), (P(-140.0, 70.0), P(-160.0, 100.0, 6.0), 6.0)):
        string(f, [a, (a + b) * 0.5 + UP * 5.0, b], [w, w * 0.8, w * 0.6], 0.95, "bough", step=9.0)
    for cx, cz, rx, n in ((56.0, -10.0, 48.0, 36), (134.0, 0.0, 46.0, 34), (-6.0, -12.0, 28.0, 14)):       # the flat top
        for k in range(n):
            a = k * 2.39996
            r = rx * math.sqrt((k + 0.5) / n)
            f.plate(P(cx, 161.0 + 5.0 * math.sin(k * 1.7), cz) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.9, W.unit(UP + P(0.25 * math.sin(k), 0.0, 0.25 * math.cos(k * 1.3))), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (9.4, 3.6, 13.0), "leaf")
    for k in range(20):                                          # the ground at its foot
        a = k * 2.39996
        dd = 13.4 * math.sqrt(k + 0.5)
        f.plate(P(122.0, foot - 5.0) + RIGHT * math.cos(a) * dd + NEAR * math.sin(a) * dd * 0.8, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (16.0, 5.0, 17.0), "ground")
    lit(f, clear=28.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def beetle_lift():
    """Two rhinoceros beetles fighting on a branch: one with its feet set and its long forked horn under the other, and the other levered right off the bark, legs clawing at nothing."""
    f = Figure()
    hose(f, [P(-146.0, -76.0), P(-100.0, -80.0), P(-40.0, -74.0), P(30.0, -84.0), P(96.0, -76.0)], 19.0, 17.0, 29, "bark", around=11)
    hose(f, [P(30.0, -80.0), P(64.0, -56.0, -8.0), P(92.0, -22.0, -8.0), P(102.0, 14.0, -6.0)], 11.0, 6.0, 14, "bark", around=8)

    def beetle(c, d, up, legs):
        s = W.unit(np.cross(d, up))
        ab = c - d * 20.0

        def seam(p):
            q = p - ab
            return float(q @ up) > 3.0 and abs(float(q @ s) - 6.0) < 2.6      # the line between the wing cases
        shell(f, ab, d, up, s, 41.0, 24.0, 28.0, 15, 23, "case", thick=3.6, skip=seam)
        shell(f, c + d * 23.0 + up * 1.0, d, up, s, 17.0, 19.0, 22.0, 8, 18, "shield", thick=3.4)
        hd = c + d * 42.0 - up * 5.0
        shell(f, hd, d, up, s, 10.0, 9.0, 11.0, 6, 12, "head", thick=2.8)
        for g in (-1.0, 1.0):
            shell(f, hd + d * 2.0 + s * 10.0 * g + up * 2.0, d, up, s, 3.6, 3.6, 3.6, 3, 6, "eye", thick=2.2)
        w = [hd + d * 7.0 + up * 3.0, hd + d * 24.0 + up * 8.0, hd + d * 42.0 + up * 21.0, hd + d * 52.0 + up * 38.0]       # the long horn, forked twice
        string(f, w, [12.0, 10.5, 9.0, 8.0], 0.95, "horn", step=7.0)
        for g in (-1.0, 1.0):
            m = w[3] + s * 13.0 * g + up * 12.0 + d * 12.0 * g
            string(f, [w[3], m], [7.6, 6.4], 0.95, "horn", step=6.0)
            string(f, [m, m + s * 8.0 * g + d * 13.0 * g + up * 3.0], [5.6, 3.6], 0.95, "horn", step=5.0)
            string(f, [m, m + up * 15.0 - d * 2.0 * g], [5.6, 3.6], 0.95, "horn", step=5.0)
        t0 = c + d * 30.0 + up * 18.0                              # and the short one on the shield, bent forward
        string(f, [t0, t0 + up * 10.0 + d * 8.0, t0 + up * 13.0 + d * 21.0], [9.0, 7.6, 5.0], 0.95, "horn", step=6.0)
        for g in (-1.0, 1.0):
            for k in range(3):
                root = c + d * (24.0 - 19.0 * k) - up * 13.0 + s * 17.0 * g
                a, b_, e_ = legs(k, g)
                string(f, [root, root + a, root + a + b_, root + a + b_ + e_], [8.0, 7.0, 6.0, 4.6], 0.95, "leg", step=7.0)
        return w

    d1 = W.unit(P(0.95, 0.31))
    u1 = W.unit(P(-0.31, 0.95))
    s1 = W.unit(np.cross(d1, u1))
    spread = (15.0, 2.0, -15.0)
    beetle(P(-88.0, -24.0), d1, u1, lambda k, g: (s1 * 15.0 * g + RIGHT * spread[k] * 0.7 + UP * 6.0, s1 * 6.0 * g + RIGHT * spread[k] * 0.5 - UP * (28.0 + (8.0 if k == 0 else 0.0)), -s1 * 9.0 * g + RIGHT * spread[k] * 0.4 - UP * 8.0))
    d2 = W.unit(P(-0.80, -0.60))
    u2 = W.unit(P(-0.60, 0.80))
    s2 = W.unit(np.cross(d2, u2))
    beetle(P(42.0, 90.0), d2, u2, lambda k, g: (s2 * 17.0 * g + d2 * spread[k] * 0.8 - u2 * 4.0, s2 * 22.0 * g + d2 * spread[k] * 0.9 + u2 * 9.0, s2 * 14.0 * g + d2 * spread[k] * 0.6 - u2 * 11.0))
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "CraneDance": (crane_dance, "trodden snow, and two long-legged long-billed birds: one bowed to the ground with its wings half open, one off the ground altogether",
        "They have danced this one for years. Each element is its own plant."),
    "LeopardBough": (leopard_bough, "a thorn tree with one long bough, and along it something ringed and heavy, asleep, with four legs and a tail hanging down",
        "Eleven hours so far. Each element is its own plant."),
    "BeetleLift": (beetle_lift, "a branch, and two armoured fighters with forked horns, one of them already in the air",
        "Eight hundred times its own weight. This is only one. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
