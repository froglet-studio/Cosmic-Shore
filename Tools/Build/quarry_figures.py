#!/usr/bin/env python3
"""Quarry: an anglerfish and its lure, a sailfish at a ball of small fry, and an eagle with a fish."""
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


def angler_lure():
    """An anglerfish in the dark, side on: nearly all mouth, long needle teeth above and below, a small eye, a rod growing from the brow with a glowing bulb at its end, and one little fish coming to look."""
    f = Figure()
    c = P(28.0, 0.0)
    gape = P(-74.0, -6.0)

    def mouth(p):                                                # a deep wedge open to the left
        u, v = float((p - c) @ RIGHT), float((p - c) @ UP)
        if math.hypot(u + 24.0, v - 28.0) < 9.0:
            return True
        x = -u - 6.0
        return x > 0.0 and -0.88 * x - 5.0 < v + 4.0 < 0.40 * x + 3.0
    shell(f, c, RIGHT, UP, NEAR, 78.0, 56.0, 44.0, 20, 29, "body", thick=4.0, skip=mouth)
    for e in (-1.0, 1.0):
        shell(f, c + P(-24.0, 28.0, 33.0 * e), RIGHT, UP, NEAR, 5.6, 5.6, 4.4, 3, 7, "eye", thick=2.4)
    for up in (1.0, -1.0):                                       # two jaws, the lower one longer, each a bow of tile with needles standing out of it
        n = 13 if up > 0 else 15
        for k in range(n):
            b = math.pi * (k + 0.5) / n
            z = 40.0 * math.cos(b)
            fwd = math.sin(b) ** 0.7
            x = -6.0 - (56.0 if up > 0 else 78.0) * fwd
            y = (4.0 + 0.36 * (-x - 6.0)) if up > 0 else (-9.0 - 0.62 * (-x - 6.0))
            p = c + P(x, y, z)
            f.plate(p, W.unit(P(-0.7, 0.7 * up)), W.unit(P(-1.0 * math.cos(b), 0.0) + NEAR * -math.sin(b) * 1.0), (9.0, 6.0, 10.0), "lip")
            if k % 2 == 0:
                L = (24.0 if up > 0 else 36.0) * (0.75 + 0.35 * fwd)
                v = W.unit(P(-0.28, -up))
                for i in range(3):
                    f.plate(p + v * (5.0 + L * (i + 0.5) / 3), W.unit(NEAR + RIGHT * 0.3), v, (6.4 - 1.9 * i, 4.4 - 0.7 * i, L / 3 * 0.96), "tooth")
    rod = [c + P(-22.0, 58.0), P(-4.0, 88.0), P(-36.0, 104.0), P(-70.0, 94.0), P(-84.0, 64.0)]
    string(f, rod, [6.4, 5.4, 4.6, 4.0, 3.6], 0.95, "rod", step=8.0)
    b0 = P(-86.0, 49.0)
    shell(f, b0, RIGHT, UP, NEAR, 10.0, 12.0, 10.0, 6, 11, "bulb", thick=3.0)
    t0 = c + P(74.0, 4.0)
    for g in range(7):                                           # the tail fan
        v = W.unit(RIGHT + UP * 0.24 * (g - 3))
        for i in range(4):
            f.plate(t0 + v * (4.0 + 9.4 * i) + UP * 1.6 * (g - 3), NEAR, v, (4.6 + 1.9 * i, 3.4, 8.8), "fin")
    for u in (1.0, -1.0):                                        # back fin, belly fin
        for g in range(5):
            v = W.unit(RIGHT * 0.85 + UP * u)
            f.plate(c + P(30.0 + 7.4 * g, u * (52.0 - 5.4 * g)) + v * 12.0, NEAR, v, (5.8, 3.4, 22.0), "fin")
    for e in (-1.0, 1.0):                                        # side fins
        for g in range(5):
            v = W.unit(RIGHT * 0.9 + UP * 0.32 * (g - 2.6) + NEAR * 0.45 * e)
            f.plate(c + P(20.0, -14.0, 45.0 * e) + v * 13.0, W.unit(NEAR * e - RIGHT * 0.4), v, (5.6, 3.4, 23.0), "fin")
    s = P(-120.0, 22.0, 8.0)                                       # the little fish
    d = W.unit(P(0.86, 0.42))
    o = W.unit(P(-0.42, 0.86))
    e1 = s + d * 8.0 + o * 2.0
    body(f, [s - d * 18.0, s - d * 6.0, s + d * 6.0, s + d * 15.0], [3.4, 9.4, 10.4, 5.0], [2.6, 5.4, 6.0, 3.4], 7, 11, "prey", thick=2.6, skip=lambda p: math.hypot(float((p - e1) @ d), float((p - e1) @ o)) < 3.0)
    for g in (-1.0, 1.0):
        for i in range(2):
            v = W.unit(-d + o * 0.7 * g)
            f.plate(s - d * 19.0 + v * (4.0 + 7.0 * i), NEAR, v, (4.6, 3.0, 6.6), "prey")
    lit(f, far=120.0)
    return f.finish(38.0, heart=ROOM)


def sail_strike():
    """A sailfish cutting at a ball of small fry: the long body with its sword and its great sail up, and before it a round shoal of little fish all turned the same way round, split where the sword goes in."""
    f = Figure()
    c = P(-78.0, 2.0)
    d = W.unit(P(-0.965, 0.26))                                    # the way the hunter points
    o = W.unit(P(0.26, 0.965))
    b = P(76.0, -74.0, 0.0)
    e0 = b + d * 42.0 + o * 5.0
    body(f, [b - d * 82.0, b - d * 62.0, b - d * 26.0, b + d * 14.0, b + d * 40.0, b + d * 58.0], [5.0, 10.0, 21.0, 25.0, 19.0, 8.0], [4.0, 7.0, 13.0, 15.0, 12.0, 6.0], 21, 17, "sailfish", thick=3.2,
         skip=lambda p: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 4.6)
    for i in range(9):                                           # the sword
        q = (i + 0.5) / 9
        f.plate(b + d * (60.0 + 62.0 * q) + o * (2.0 - 2.0 * q), NEAR, d, (6.4 - 3.6 * q, 5.4 - 2.4 * q, 5.8), "sword")
    for i in range(15):                                          # the sail, a rib to each tile and a slot between
        q = (i + 0.5) / 15
        x = 34.0 - 84.0 * q
        tall = 62.0 * math.sin(math.pi * (0.16 + 0.80 * q)) ** 0.7
        base = 25.0 * math.sqrt(max(0.1, 1.0 - ((x - 8.0) / 82.0) ** 2))
        m = max(2, int(tall / 9.6))
        for g in range(m):
            f.plate(b + d * (x - 0.18 * tall * g / m) + o * (base + 2.0 + tall * (g + 0.5) / m), NEAR, o, (4.6, 3.4, tall / m * 0.88), "sail")
    for g in (-1.0, 1.0):                                        # the forked tail
        v = W.unit(-d * 0.55 + o * g)
        for i in range(5):
            f.plate(b - d * 84.0 + v * (5.0 + 9.4 * i), NEAR, W.unit(v), (9.6 - 1.4 * i, 3.4, 8.8), "tail")
    for g in range(3):                                           # the fins beneath
        v = W.unit(-d * 0.9 - o * (1.0 - 0.1 * g))
        f.plate(b + d * (22.0 - 6.0 * g) - o * 24.0 + v * 12.0, NEAR, v, (4.6, 3.4, 24.0), "tail")
    n = 92
    for k in range(n):                                           # the ball
        z = 1.0 - 2.0 * (k + 0.5) / n
        a = k * 2.39996
        v = RIGHT * math.cos(a) * math.sqrt(1 - z * z) + NEAR * math.sin(a) * math.sqrt(1 - z * z) + UP * z
        p = c + (RIGHT * float(v @ RIGHT) * (62.0 + 9.0 * math.sin(k * 1.3)) + UP * float(v @ UP) * (62.0 + 9.0 * math.sin(k * 1.3)) + NEAR * float(v @ NEAR) * 60.0)
        q = p - (b + d * 60.0)
        off = q - d * float(q @ d)
        if float(np.linalg.norm(off)) < 21.0 and float(q @ d) < 62.0:
            continue
        w = W.unit(np.cross(UP + NEAR * 0.25, v))                # they all go the same way round
        w = W.unit(w + UP * 0.18 * math.sin(k))
        f.plate(p + w * 3.0, v, w, (9.0, 5.0, 12.4), "fry")
        f.plate(p + w * 11.0, v, w, (5.0, 4.0, 5.6), "fry")
        t = np.cross(v, w)
        for g in (-1.0, 1.0):
            f.plate(p - w * 10.0 + t * 3.6 * g, v, W.unit(-w + t * 0.7 * g), (3.6, 3.2, 9.6), "fry")
    for k in range(20):                                          # and a few inside, to hold it together
        a = k * 2.39996
        z = 1.0 - 2.0 * (k + 0.5) / 20
        v = RIGHT * math.cos(a) * math.sqrt(1 - z * z) + NEAR * math.sin(a) * math.sqrt(1 - z * z) + UP * z
        w = W.unit(np.cross(UP + NEAR * 0.25, v))
        p = c + v * 33.0
        q = p - (b + d * 60.0)
        if float(np.linalg.norm(q - d * float(q @ d))) < 15.0:
            continue
        f.plate(p, v, w, (6.4, 4.4, 14.0), "fry")
    lit(f, far=110.0)
    return f.finish(38.0, heart=ROOM)


def eagle_catch():
    """A sea eagle lifting a fish off the water: both great wings up with their end feathers spread like fingers, white head and deep hooked bill, legs thrown forward, a fish gripped crosswise in the talons, and rings and drops below where it was."""
    f = Figure()
    d = W.unit(P(-0.88, 0.47))                                    # the way the body lies: breast forward and up
    o = W.unit(P(0.47, 0.88))
    b = P(64.0, 14.0)
    body(f, [b - d * 46.0, b - d * 30.0, b, b + d * 26.0, b + d * 44.0], [8.0, 17.0, 26.0, 23.0, 16.0], [8.0, 16.0, 23.0, 21.0, 15.0], 13, 18, "body", thick=3.4)
    h = b + d * 58.0 + o * 9.0
    hd = W.unit(P(-0.94, -0.34))
    ho = W.unit(P(-0.34, 0.94))
    e0 = h + hd * 8.0 + ho * 4.0
    shell(f, h, hd, ho, NEAR, 21.0, 17.0, 16.0, 10, 16, "head", thick=2.8, skip=lambda p: math.hypot(float((p - e0) @ hd), float((p - e0) @ ho)) < 4.4)
    for e in (-1.0, 1.0):
        f.plate(e0 + ho * 6.6 + NEAR * 12.0 * e, W.unit(ho + NEAR * 0.8 * e), hd, (5.4, 4.4, 15.0), "brow")
    for i in range(7):                                           # the bill
        q = (i + 0.5) / 7
        top = h + hd * (18.0 + 28.0 * q) + ho * (9.0 - 24.0 * q ** 2.6)
        tall = 19.0 * (1.0 - q) ** 0.7 + 3.0
        n = 2 if tall > 12.0 else 1
        for e in (-1.0, 1.0):
            for g in range(n):
                f.plate(top - ho * tall * (g + 0.5) / n + NEAR * e * (1.4 + 6.0 * (1.0 - q)), W.unit(NEAR * e + hd * 0.25), W.unit(ho + hd * 0.6 * q), (4.6, 3.4, tall / n * 0.92), "bill")
    for e in (-1.0, 1.0):                                        # the wings, up and back, one each side of the body
        s = W.unit(P(0.30, 0.66) + NEAR * 0.70 * e)
        s2 = W.unit(P(0.16, 0.92) + NEAR * 0.30 * e)
        back = W.unit(P(0.92, -0.40))
        r0 = b + d * 14.0 + o * 12.0 + NEAR * 19.0 * e
        for i in range(11):
            q = (i + 0.5) / 11
            p = r0 + s * 58.0 * min(q, 0.45) / 0.45 + s2 * 72.0 * max(0.0, q - 0.45) / 0.55
            u = s if q < 0.45 else s2
            nn = W.unit(np.cross(u, back))
            if i > 0:
                f.plate(p - back * 8.0, nn, W.unit(u), (10.0, 5.0, 11.4), "wing")
            for g in range(4 if q < 0.8 else 2):
                L = 12.0 if g < 3 else 18.0
                f.plate(p + back * (3.0 + 12.0 * g + (3.0 if g == 3 else 0.0)), nn, back, (10.0, 3.4, L * 0.92), "wing")
        tip = r0 + s * 58.0 + s2 * 72.0
        for g in range(6):                                       # the fingers
            v = W.unit(s2 * (1.0 - 0.10 * g) + back * (0.02 + 0.30 * g))
            for i in range(4):
                f.plate(tip - s2 * 3.0 + back * (4.4 * g - 6.0) + v * (6.0 + 9.4 * i), W.unit(np.cross(s2, back)), v, (5.6 - 0.8 * i, 3.4, 8.8), "finger")
    for g in range(7):                                           # the tail, fanned
        v = W.unit(-d + (NEAR * 0.5 + o * 0.9) * 0.24 * (g - 3) - o * 0.10)
        for i in range(4):
            f.plate(b - d * 44.0 + v * (6.0 + 10.4 * i), W.unit(np.cross(v, NEAR * 0.5 + o * 0.9)), v, (5.4 + 2.0 * i, 3.4, 9.8), "tail")
    fish = P(-30.0, -58.0)
    fd = W.unit(P(-0.95, 0.12, 0.28))
    fo = W.unit(np.cross(NEAR, fd))
    fo = fo if fo @ UP > 0 else -fo
    for e in (-1.0, 1.0):                                        # thighs, shanks, talons closing on it
        k0 = b - d * (2.0 - 14.0 * e) - o * 20.0 + NEAR * 13.0 * e
        g0 = fish + fd * 17.0 * e + fo * 17.0
        hose(f, [k0, k0 * 0.5 + g0 * 0.5 + P(6.0, -4.0) + NEAR * 7.0 * e, g0], 10.0, 4.4, 9, "leg", around=7)
        for a, z in ((-0.5, 1.0), (0.1, 1.0), (0.6, 1.0), (0.0, -1.0)):
            v = W.unit(NEAR * z + fd * a)
            string(f, [g0, g0 + v * 15.0 - fo * 5.0, g0 + v * 19.0 - fo * 17.0], [5.4, 4.8, 3.2], 0.95, "talon", step=6.0)
    ey = fish + fd * 27.0 + fo * 3.0
    body(f, [fish - fd * 42.0, fish - fd * 26.0, fish, fish + fd * 24.0, fish + fd * 42.0], [4.0, 11.0, 18.0, 15.0, 5.0], [3.0, 7.0, 10.0, 9.0, 4.0], 13, 14, "fish", thick=2.8,
         skip=lambda p: math.hypot(float((p - ey) @ fd), float((p - ey) @ fo)) < 3.8)
    for g in (-1.0, 1.0):
        v = W.unit(-fd + fo * 0.75 * g)
        for i in range(3):
            f.plate(fish - fd * 42.0 + v * (4.0 + 8.0 * i), NEAR, v, (9.4 - 0.8 * i, 3.4, 7.6), "fish")
    w0 = P(-6.0, -112.0)
    for i, r in enumerate((18.0, 42.0, 66.0, 90.0)):              # rings on the water
        m = max(7, int(TAU * r * 0.84 / 21.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.66
            f.plate(w0 + v * r, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.66 * math.cos(a)), (6.4, 4.0, 17.4), "water")
    for k in range(17):                                          # drops
        a = k * 2.39996
        y = 9.0 + 34.0 * ((k * 5) % 17) / 17.0
        f.plate(w0 + RIGHT * math.cos(a) * (8.0 + 1.6 * k) + NEAR * math.sin(a) * (6.0 + 1.1 * k) + UP * y, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), UP, (4.0, 4.0, 8.0), "water")
    lit(f, far=110.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "AnglerLure": (angler_lure, "a mouth with a fish built round it, teeth like needles, and out in front on a thin rod a light that something small has come to see",
        "Do not go into the light. Each element is its own plant."),
    "SailStrike": (sail_strike, "a round shoal of small fish all turning together, and a long hunter with a sword and a raised sail going through it",
        "Which one, though. Each element is its own plant."),
    "EagleCatch": (eagle_catch, "rings and drops on water, and over them a great hook-billed bird with its wings straight up and a fish crosswise in its feet",
        "It never got its head wet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
