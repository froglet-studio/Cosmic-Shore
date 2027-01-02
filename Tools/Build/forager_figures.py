#!/usr/bin/env python3
"""Foragers: a bear at a honey tree, a chimpanzee fishing for termites, and two koi going round each other."""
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


def bear_honey():
    """A bear standing up against a tree with its arm in the bees' hollow: heavy hunched back, round ears, a square muzzle lifted, one paw on the trunk and the other deep in a slot full of comb, and the bees out all round its head."""
    f = Figure()
    foot = -122.0
    tx = -94.0
    way = [P(tx - 4.0, foot, -8.0), P(tx, -70.0, -8.0), P(tx - 4.0, 0.0, -8.0), P(tx - 2.0, 70.0, -8.0), P(tx - 8.0, 138.0, -8.0)]
    def hollow(p):
        return ((float(p @ RIGHT) - tx - 6.0) / 13.0) ** 2 + ((float(p @ UP) - 60.0) / 25.0) ** 2 < 1.0 and float(p @ NEAR) > 0.0
    body(f, way, [33.0, 28.0, 25.0, 24.0, 25.0], [33.0, 28.0, 25.0, 24.0, 25.0], 25, 15, "trunk", skip=hollow, thick=5.0)
    for a, b, w in ((way[4], P(tx - 60.0, 164.0, 0.0), 11.0), (way[4], P(tx + 26.0, 168.0, -14.0), 12.0), (P(tx - 4.0, 108.0, -8.0), P(tx + 60.0, 140.0, -26.0), 9.0)):
        string(f, [a, (a + b) * 0.5 + UP * 4.0, b], [w, w * 0.8, w * 0.6], 0.95, "bough", step=10.0)
    for k in range(9):                                           # the hollow's lip
        a = TAU * (k + 0.5) / 9
        v = RIGHT * math.cos(a) * 0.70 + UP * math.sin(a) * 1.35
        f.plate(P(tx + 6.0, 60.0, 19.0) + v * 18.0, NEAR, W.unit(np.cross(NEAR, v)), (6.4, 9.0, 12.0), "lip")
    body(f, [P(48.0, -80.0), P(44.0, -62.0), P(38.0, -30.0), P(26.0, 14.0), P(6.0, 44.0), P(-6.0, 58.0)], [22.0, 40.0, 43.0, 38.0, 30.0, 21.0], [22.0, 40.0, 43.0, 40.0, 32.0, 22.0], 21, 23, "bear", thick=4.4)
    d = W.unit(P(-0.86, 0.50))
    o = W.unit(P(0.50, 0.86))
    h = P(-8.0, 82.0, 2.0)
    e0 = h + d * 14.0 + o * 6.0
    shell(f, h, d, o, NEAR, 27.0, 24.0, 25.0, 11, 19, "head", thick=3.4, skip=lambda p: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 5.8 or math.hypot(float((p - h) @ d) + 8.0, float((p - h) @ o) - 25.0) < 14.5)
    for i in range(5):                                           # the muzzle
        q = (i + 0.5) / 5
        r = 14.0 - 3.6 * q
        for k in range(9):
            a = TAU * k / 9
            v = o * math.cos(a) * 0.92 + NEAR * math.sin(a)
            f.plate(h + d * (24.0 + 20.0 * q) - o * 5.0 + v * r, W.unit(v), d, (TAU * r / 9 * 0.86, 3.4, 4.0), "muzzle")
    shell(f, h + d * 46.0 - o * 1.0, d, o, NEAR, 5.0, 6.0, 7.0, 3, 8, "nose", thick=2.6)
    for e in (-1.0, 1.0):                                        # round ears
        c = h - d * 8.0 + o * 27.0 + NEAR * 17.0 * e
        for k in range(8):
            a = TAU * k / 8
            v = W.unit(o * math.cos(a) + d * math.sin(a))
            f.plate(c + o * 7.0 + v * 7.4, W.unit(NEAR * e + d * 0.5), W.unit(o * math.cos(a) + d * math.sin(a)), (6.6, 4.4, 8.0), "ear")
    hose(f, [P(8.0, 34.0, 34.0), P(-26.0, 30.0, 48.0), P(-60.0, 44.0, 46.0), P(tx + 9.0, 56.0, 22.0)], 16.0, 9.0, 14, "arm", around=9)
    hose(f, [P(8.0, 20.0, 36.0), P(-22.0, -14.0, 44.0), P(-58.0, -4.0, 26.0)], 15.0, 11.0, 9, "arm", around=9)
    for k in range(5):
        f.plate(P(-65.0, -2.0 + 6.0 * (k - 2), 24.0), W.unit(P(0.6, 0.0, 0.8)), W.unit(P(-1.0, 0.1 * (k - 2))), (4.4, 4.4, 13.0), "claw")
    for e in (-1.0, 1.0):                                        # short stout hind legs, flat feet
        hose(f, [P(42.0, -62.0, 30.0 * e), P(24.0, -88.0, 38.0 * e), P(38.0, foot + 9.0, 34.0 * e)], 24.0, 16.0, 7, "leg", around=11)
        for k in range(4):
            f.plate(P(14.0, foot + 5.0, 34.0 * e + 8.4 * (k - 1.5)), UP, RIGHT, (7.6, 9.0, 34.0), "foot")
    for k in range(5):
        a = TAU * k / 5
        f.plate(P(80.0, -72.0) + (UP * math.cos(a) + NEAR * math.sin(a)) * 6.0, W.unit(UP * math.cos(a) + NEAR * math.sin(a)), RIGHT, (6.0, 4.0, 9.0), "bear")
    for k in range(19):                                          # the bees
        a = k * 2.39996
        z = 1.0 - 2.0 * (k + 0.5) / 19
        v = RIGHT * math.cos(a) * math.sqrt(1 - z * z) + NEAR * math.sin(a) * math.sqrt(1 - z * z) + UP * z
        p = P(-24.0, 92.0, 4.0) + (RIGHT * float(v @ RIGHT) * 74.0 + UP * float(v @ UP) * 58.0 + NEAR * float(v @ NEAR) * 62.0) * (0.92 + 0.14 * math.sin(k * 2.0))
        if math.hypot(float(p @ RIGHT) - tx, float(p @ NEAR) + 8.0) < 38.0:
            continue
        w = W.unit(np.cross(UP, v) + UP * 0.4 * math.sin(k))
        f.plate(p, v, w, (6.4, 6.0, 5.0), "bee")
        f.plate(p - w * 6.0, v, w, (5.4, 5.0, 4.6), "bee")
        for s in (-1.0, 1.0):
            q0 = W.unit(np.cross(v, w) * s + v * 0.8 - w * 0.3)
            f.plate(p + q0 * 7.4, W.unit(np.cross(q0, w)), q0, (4.4, 2.6, 8.0), "bee")
    for k in range(46):                                          # the ground
        a = k * 2.39996
        dd = 15.4 * math.sqrt(k + 0.5)
        f.plate(P(-16.0, foot - 6.0) + RIGHT * math.cos(a) * dd * 1.1 + NEAR * math.sin(a) * dd * 0.72, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (19.0, 5.0, 19.0), "ground")
    lit(f, far=130.0)
    return f.finish(38.0, heart=ROOM)


def chimp_stem():
    """A chimpanzee squatting at a termite mound with a grass stem: long arms, round standing ears, a heavy brow and pushed-out mouth, the stem held in finger and thumb and run into a hole in a spired mound of earth."""
    f = Figure()
    foot = -92.0
    for i in range(12):                                          # the mound, spires run together
        q = (i + 0.5) / 12
        y = foot + 172.0 * q
        r = 47.0 * (1.0 - q) ** 0.8 + 7.0
        m = max(6, int(TAU * r / 14.0))
        c = P(-92.0 + 6.0 * math.sin(i * 0.9), y, -6.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            rr = r * (1.0 + 0.16 * math.sin(3.0 * a + i * 0.5))
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            p = c + v * rr
            if float(np.linalg.norm(p - P(-50.0, -18.0, 12.0))) < 11.0:
                continue
            f.plate(p, W.unit(v + UP * 0.25), UP, (TAU * r / m * 0.84, 6.0, 12.6), "mound")
    for x, z, tall in ((-62.0, 22.0, 78.0), (-116.0, 26.0, 104.0)):
        for i in range(int(tall / 13.0)):
            q = (i + 0.5) / int(tall / 13.0)
            r = 17.0 * (1.0 - q) ** 0.7 + 4.0
            for k in range(7):
                a = TAU * (k + 0.5 * (i % 2)) / 7
                v = RIGHT * math.cos(a) + NEAR * math.sin(a)
                f.plate(P(x, foot + tall * q, z) + v * r, W.unit(v + UP * 0.2), UP, (TAU * r / 7 * 0.84, 5.0, 11.4), "mound")
    body(f, [P(76.0, -70.0), P(76.0, -50.0), P(72.0, -16.0), P(58.0, 18.0), P(44.0, 38.0)], [20.0, 31.0, 31.0, 28.0, 15.0], [20.0, 30.0, 32.0, 33.0, 15.0], 16, 19, "body", thick=3.8)
    d = W.unit(P(-0.93, -0.36))
    o = W.unit(P(-0.36, 0.93))
    h = P(32.0, 62.0, 4.0)
    e0 = h + d * 15.0 + o * 1.0

    def eye(p):
        u, v = float((p - h) @ d), float((p - h) @ o)
        return math.hypot(u - 13.5, v - 1.0) < 6.2 or math.hypot((u + 8.0) / 0.86, (v - 1.0) / 1.1) < 17.0
    shell(f, h, d, o, NEAR, 24.0, 23.0, 21.0, 10, 17, "head", thick=3.2, skip=eye)
    for k in range(5):
        z = 6.4 * (k - 2)
        f.plate(h + d * (22.0 - 0.03 * z * z) + o * 8.0 + NEAR * z, W.unit(d + o * 0.4), NEAR, (5.0, 6.0, 6.0), "brow")
    m0 = h + d * 22.0 - o * 12.0
    shell(f, m0, d, o, NEAR, 15.0, 11.0, 15.0, 7, 13, "mouth", thick=2.8, skip=lambda p: abs(float((p - m0) @ o) + 1.0) < 1.7 and float((p - m0) @ d) > 1.0)
    for e in (-1.0, 1.0):                                        # ears that stand right out
        c = h - d * 8.0 + o * 1.0 + NEAR * 25.0 * e
        for k in range(10):
            a = TAU * k / 10
            v = d * math.cos(a) * 0.86 + o * math.sin(a) * 1.1
            f.plate(c + v * 9.0 + NEAR * e * (2.0 - 3.0 * math.cos(a)), W.unit(NEAR * e + d * 0.35 + v * 0.5), W.unit(v), (6.0, 4.6, 6.6), "ear")
    hose(f, [P(52.0, 24.0, 32.0), P(38.0, -22.0, 50.0), P(6.0, -48.0, 44.0), P(-8.0, -44.0, 34.0)], 12.0, 7.0, 16, "arm", around=8)      # the arm with the stem
    for k in range(4):
        f.plate(P(-16.0, -42.0 + 4.4 * (k - 1.5), 30.0), NEAR, W.unit(P(-1.0, 0.12 * (k - 1.5))), (3.8, 4.4, 12.0), "hand")
    stem = [P(-18.0, -38.0, 30.0), P(-34.0, -26.0, 22.0), P(-50.0, -18.0, 12.0), P(-68.0, -16.0, 6.0)]
    string(f, [P(6.0, -52.0, 36.0)] + stem, [3.4, 3.4, 3.2, 3.0, 3.0], 0.95, "stem", step=9.0)
    hose(f, [P(56.0, 20.0, -30.0), P(50.0, -30.0, -44.0), P(40.0, foot + 8.0, -36.0)], 12.0, 7.4, 13, "arm", around=8)
    for e in (-1.0, 1.0):                                        # knees up beside it
        hose(f, [P(72.0, -66.0, 20.0 * e), P(36.0, -30.0, 32.0 * e), P(46.0, -60.0, 32.0 * e), P(38.0, foot + 6.0, 28.0 * e)], 14.0, 7.4, 15, "leg", around=8)
        for k in range(4):
            f.plate(P(24.0, foot + 2.0, 28.0 * e + 6.0 * (k - 1.5)), UP, RIGHT, (5.0, 5.0, 24.0), "leg")
    for k in range(48):                                          # bare earth
        a = k * 2.39996
        dd = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(-10.0, foot - 5.0) + RIGHT * math.cos(a) * dd * 1.2 + NEAR * math.sin(a) * dd * 0.74, UP, W.unit(RIGHT * math.cos(k * 0.7) + NEAR * math.sin(k * 0.7)), (18.0, 5.0, 19.0), "ground")
    lit(f, far=120.0)
    return f.finish(38.0, heart=ROOM)


def koi_round():
    """Two koi going round each other in a pond, seen from above: each a long curved body with side fins spread and a veil of a tail, nose to the other's tail, rings on the water between them and lily pads with a slot at the edge."""
    f = Figure()
    n = W.unit(UP * 0.62 + NEAR * 0.78)                            # the pond is tipped up to be looked into
    x = RIGHT
    y = W.unit(np.cross(n, x))
    y = y if y @ UP > 0 else -y

    def at(r, a, hgt=0.0):
        return (x * math.cos(a) + y * math.sin(a)) * r + n * hgt
    R = 80.0
    for s in (0.0, math.pi):
        way = [at(R + 2.0, s + 0.10 + 0.30 * i) for i in range(8)]     # tail to nose, along the circle
        a_, b_ = [4.0, 8.0, 13.0, 17.0, 20.0, 21.0, 18.0, 10.0], [4.0, 7.0, 11.0, 14.0, 16.0, 16.0, 14.0, 9.0]
        m = 25
        for i in range(m):
            q = (i + 0.5) / m * 7
            j = min(6, int(q))
            a0 = s + 0.10 + 0.30 * q
            p = at(R + 2.0, a0)
            u = W.unit(-x * math.sin(a0) + y * math.cos(a0))
            w = W.unit(np.cross(n, u))
            wa, hb = a_[j] + (a_[j + 1] - a_[j]) * (q - j), b_[j] + (b_[j + 1] - b_[j]) * (q - j)
            c = max(5, int(TAU * wa / 9.0))
            for k in range(c):
                t0 = TAU * (k + 0.5 * (i % 2)) / c
                v = w * math.cos(t0) * wa + n * math.sin(t0) * hb
                if 4.95 < q < 5.25 and math.sin(t0) > -0.3:
                    continue                                     # the gill, a dark line behind the head
                if 5.5 < q < 6.15 and 0.10 < math.sin(t0) < 0.86:
                    continue                                     # eyes
                f.plate(p + v, W.unit(w * math.cos(t0) / wa + n * math.sin(t0) / hb), u, (TAU * (wa + hb) / 2 / c * 0.84, 3.4, 5.8), "koi")
        a0 = s + 0.10 + 0.30 * 5.85
        u = W.unit(-x * math.sin(a0) + y * math.cos(a0))
        w = np.cross(n, u)
        for g in (-1.0, 1.0):                                    # an eye standing out on each side of the head
            shell(f, at(R + 2.0, a0, 9.0) + w * 16.0 * g, u, n, w, 5.6, 5.0, 5.0, 4, 8, "eye", thick=2.4)
        for i, dq in enumerate((0.45, 0.45)):                      # barbels
            g = 1.0 if i else -1.0
            a0 = s + 0.10 + 0.30 * 7.0
            u = W.unit(-x * math.sin(a0) + y * math.cos(a0))
            w = np.cross(n, u)
            string(f, [at(R + 2.0, a0) + w * 7.0 * g, at(R + 2.0, a0) + w * 13.0 * g + u * 10.0], [2.8, 2.4], 0.95, "koi", step=5.0)
        for q, L, back in ((5.0, 42.0, 0.55), (2.3, 27.0, 0.75)):   # paired fins, spread flat
            a0 = s + 0.10 + 0.30 * q
            u = W.unit(-x * math.sin(a0) + y * math.cos(a0))
            w = np.cross(n, u)
            for g in (-1.0, 1.0):
                for k in range(5):
                    v = W.unit(w * g - u * (back - 0.55 + 0.30 * k))
                    for i in range(3):
                        rr = L * (0.24 + 0.33 * i)
                        f.plate(at(R + 2.0, a0) + w * g * (21.0 if q > 4 else 13.0) + v * rr, n, v, (max(2.6, rr * 0.25), 3.4, L * 0.31), "fin")
        a0 = s + 0.10
        u = W.unit(-x * math.sin(a0) + y * math.cos(a0))
        w = np.cross(n, u)
        for k in range(8):                                       # the veil of the tail
            v = W.unit(-u + w * 0.20 * (k - 3.5) + w * (0.16 if k > 3 else -0.16))
            for i in range(5):
                f.plate(at(R + 2.0, a0) + v * (13.0 + 10.4 * i), n, v, (2.6 + 1.9 * i, 3.4, 9.8), "fin")
    for px, py, pr, cut in ((-104.0, 96.0, 36.0, 5.4), (116.0, -92.0, 38.0, 2.4), (-122.0, -84.0, 24.0, 0.7), (124.0, 88.0, 25.0, 3.8)):       # lily pads: whole discs of long wedges, one wedge out
        c = x * px + y * py + n * 16.0
        f.plate(c, n, x, (pr * 0.42, 3.6, pr * 0.42), "pad")
        m = 11
        for k in range(1, m):                                    # one ring of long straight wedges: rows of tiles wind into a snail
            a = cut + TAU * k / m
            v = x * math.cos(a) + y * math.sin(a)
            for rr, L in ((0.45, 0.34), (0.83, 0.36)):
                f.plate(c + v * pr * rr, n, W.unit(v), (TAU * pr * rr / m * 0.93, 3.6, pr * L), "pad")
    lit(f, clear=34.0, far=120.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "BearHoney": (bear_honey, "a hollow tree with something sweet in it, a great round-eared animal stood up against it with an arm inside, and the owners out in the air",
        "Worth it. Each element is its own plant."),
    "ChimpStem": (chimp_stem, "a spired mound of earth with one hole in it, and a long-armed squatter with round ears feeding a grass stem into the hole",
        "Wait. Wait. Now. Each element is its own plant."),
    "KoiRound": (koi_round, "a pond with lily pads at its edge, and two long fish with veils for tails following each other in a ring",
        "Who is following. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
