#!/usr/bin/env python3
"""Stances: a cheetah up on a mound, and a kiwi beside its egg."""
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


def cheetah_mound():
    """A cheetah sitting bolt upright on a termite mound: small round head on a long neck, a deep chest and a waist, forelegs straight as posts, spots as dark holes in its side and the long ringed tail hanging down the slope."""
    f = Figure()
    foot = -136.0
    hose(f, [P(4.0, foot), P(6.0, -112.0), P(-2.0, -84.0), P(4.0, -58.0)], 74.0, 44.0, 24, "mound", around=26)
    for k in range(26):                                          # its top
        a = k * 2.39996
        r = 42.0 * math.sqrt((k + 0.5) / 26)
        f.plate(P(4.0, -55.0) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r, UP, W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (14.0, 5.0, 14.0), "mound")
    for x, z, h, w in ((-70.0, 20.0, 46.0, 19.0), (74.0, -14.0, 58.0, 22.0)):       # the small chimneys beside it
        hose(f, [P(x, foot, z), P(x + 3.0, foot + h * 0.5, z), P(x - 2.0, foot + h, z)], w, w * 0.5, 6, "mound", around=11)
    spots = [(i, g) for i in range(9) for g in range(-3, 4)]
    way = [P(44.0, -36.0), P(42.0, -18.0), P(28.0, 14.0), P(6.0, 50.0), P(-14.0, 78.0), P(-20.0, 98.0), P(-22.0, 116.0)]

    def spot(p):
        """small round holes, in rows that miss each other, on the near side; the far side lies open behind them"""
        x, y, z = float(p @ RIGHT), float(p @ UP), float(p @ NEAR)
        if y > 104.0 or y < -30.0:
            return False
        q = 38.0 - 0.60 * (y + 20.0) if y < 60.0 else -10.0 - 0.3 * (y - 60.0)
        u = x - q
        if z < -2.0:
            return abs(u) < 11.0
        for i, g in spots:
            if math.hypot(y - (-22.0 + 14.0 * i), u - (13.0 * g + 6.5 * (i % 2))) < 4.8:
                return True
        return False
    body(f, way, [17.0, 25.0, 22.0, 24.0, 17.0, 12.0, 11.0], [16.0, 24.0, 18.0, 20.0, 15.0, 11.0, 10.0], 32, 28, "cheetah", thick=2.8, skip=spot)
    for g in (-1.0, 1.0):
        hose(f, [P(-12.0, 62.0, 10.0 * g), P(-22.0, 26.0, 13.0 * g), P(-22.0, -12.0, 13.0 * g), P(-24.0, -44.0, 13.0 * g)], 10.0, 6.2, 17, "leg", around=8)
        shell(f, P(-29.0, -48.0, 13.0 * g), RIGHT, UP, NEAR, 12.0, 6.4, 8.0, 5, 10, "leg", thick=2.8)
        shell(f, P(30.0, -26.0, 21.0 * g), W.unit(P(-0.7, 0.7)), W.unit(P(0.7, 0.7)), NEAR, 26.0, 18.0, 10.0, 8, 13, "leg", thick=3.0)     # the folded thigh
        hose(f, [P(20.0, -38.0, 26.0 * g), P(6.0, -46.0, 27.0 * g), P(-8.0, -48.0, 27.0 * g)], 7.0, 6.0, 5, "leg", around=8)
    d = W.unit(-RIGHT * 0.50 + NEAR * 0.86 - UP * 0.06)
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    h = P(-26.0, 128.0, 6.0)

    def face(p):
        q = p - h
        u, v = float(q @ s), float(q @ o)
        return any(math.hypot(u - 8.8 * g, v - 4.0) < 5.6 or (abs(u - 6.0 * g) < 2.2 and -11.0 < v < 2.0) for g in (-1.0, 1.0))
    shell(f, h, d, o, s, 20.0, 18.5, 20.0, 13, 24, "head", thick=2.6, skip=face)
    shell(f, h + d * 17.0 - o * 6.0, d, o, s, 9.0, 6.6, 7.6, 6, 11, "head", thick=2.4)
    for g in (-1.0, 1.0):
        for k in range(6):
            a = math.pi * (k + 0.5) / 6
            v = W.unit(o * math.sin(a) + s * math.cos(a) * 0.9)
            f.plate(h - d * 3.0 + o * 15.0 + s * 14.0 * g + v * 5.4, W.unit(d + v * 0.4), v, (4.2, 3.2, 5.6), "ear")
    tail = [P(56.0, -38.0, 8.0), P(74.0, -56.0, 20.0), P(76.0, -88.0, 30.0), P(82.0, -112.0, 34.0), P(100.0, -118.0, 36.0), P(112.0, -106.0, 36.0)]
    hose(f, tail, 6.0, 6.4, 20, "tail", around=7)
    for k in range(38):                                          # grass round the foot
        a = k * 2.39996
        r = 78.0 + 36.0 * ((k * 0.618) % 1.0)
        p = P(4.0, foot) + RIGHT * math.cos(a) * r + NEAR * math.sin(a) * r * 0.8
        f.plate(p + UP * 9.0, W.unit(NEAR + RIGHT * 0.4 * math.sin(k)), W.unit(UP + RIGHT * 0.3 * math.sin(k * 1.9)), (4.6, 3.2, 20.0), "grass")
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def kiwi_egg():
    """A kiwi and its egg: a round shaggy bird with no wings and no tail, thick legs set far back, a very long thin bill probing the ground, and beside it an egg a third its size, with ferns over both."""
    f = Figure()
    foot = -120.0
    c = P(-88.0, 4.0, -4.0)
    d = W.unit(P(0.90, -0.16))
    o = W.unit(P(0.16, 0.90))
    for i in range(17):                                          # shaggy: long narrow hairs laid backwards, in rows
        a = math.pi * (i + 0.5) / 17
        r = math.sin(a)
        n = max(5, int(round(30 * r)))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            u = o * math.cos(b) + NEAR * math.sin(b)
            p = c + d * math.cos(a) * 56.0 + u * r * 45.0 * (1.0 - 0.12 * math.cos(a))
            nn = W.unit(d * math.cos(a) / 56.0 + u * r / 45.0)
            back = W.unit(-d + nn * float(d @ nn) - UP * 0.5 + nn * 0.34)
            f.plate(p, W.unit(nn - back * float(nn @ back)), back, (6.4, 3.2, 14.0), "feather")
    neck = [c + d * 46.0 + o * 10.0, P(22.0, 6.0, -2.0) + P(-4.0, 14.0), P(46.0, 34.0, 0.0)]
    neck = [P(-66.0, 34.0, -2.0), P(-46.0, 58.0, -2.0), P(-20.0, 72.0, 0.0)]
    hose(f, neck, 30.0, 14.0, 9, "neck", around=13)
    hd = W.unit(P(0.86, -0.50) + NEAR * 0.10)
    ho = W.unit(UP - hd * float(UP @ hd))
    hs = W.unit(np.cross(hd, ho))
    h = P(-6.0, 72.0)
    shell(f, h, hd, ho, hs, 23.0, 17.0, 16.0, 10, 17, "head", thick=2.6, skip=lambda p: math.hypot(float((p - h) @ hd) - 5.0, float((p - h) @ ho) - 3.0) < 3.6)
    string(f, [h + hd * 17.0 - ho * 3.0, P(42.0, 44.0), P(68.0, 4.0), P(82.0, -50.0), P(88.0, foot + 2.0)], [10.0, 8.0, 7.0, 6.0, 4.6], 0.95, "bill", step=8.0)
    for k in range(5):                                           # whiskers at the bill's root
        v = W.unit(hd * 0.6 + hs * (k - 2) * 0.5 + ho * 0.5)
        string(f, [h + hd * 13.0 + ho * 3.0, h + hd * 13.0 + ho * 3.0 + v * 20.0], [2.6, 1.8], 0.95, "bill", step=8.0)
    for g, x in ((1.0, -100.0), (-1.0, -70.0)):
        hose(f, [P(x - 4.0, -34.0, 19.0 * g), P(x - 16.0, -72.0, 21.0 * g), P(x - 4.0, foot + 8.0, 21.0 * g)], 14.0, 6.6, 10, "leg", around=9)
        for a in (-0.55, 0.0, 0.55):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a))
            string(f, [P(x - 6.0, foot + 4.0, 21.0 * g), P(x - 6.0, foot + 4.0, 21.0 * g) + v * 34.0], [8.4, 5.0], 0.95, "leg", step=8.0)
    shell(f, P(10.0, foot + 28.0, 6.0), W.unit(P(0.93, 0.36)), W.unit(P(-0.36, 0.93)), NEAR, 39.0, 27.0, 27.0, 15, 23, "egg", thick=3.2)
    for k in range(86):                                          # leaf litter
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(-14.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.22 + NEAR * math.sin(a) * r * 0.55, W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (13.0, 4.6, 19.0), "ground")
    for x, z, L, lean in ((-150.0, -40.0, 178.0, 0.55), (-128.0, -48.0, 196.0, 0.75), (140.0, -30.0, 150.0, -0.35)):          # ferns
        p0 = P(x, foot, z)
        pts = [p0, p0 + UP * L * 0.5 + RIGHT * L * 0.10 * lean, p0 + UP * L * 0.88 + RIGHT * L * 0.40 * lean, p0 + UP * L * 0.96 + RIGHT * L * 0.74 * lean]
        string(f, pts, [6.4, 5.4, 4.2, 3.0], 0.95, "fern", step=9.0)
        for i in range(12):
            q = 0.26 + 0.72 * i / 11
            j = min(int(q * 3), 2)
            e = q * 3 - j
            p = pts[j] * (1 - e) + pts[j + 1] * e
            v = W.unit(pts[j + 1] - pts[j])
            w = W.unit(np.cross(NEAR, v))
            for g in (-1.0, 1.0):
                R = 34.0 * math.sin(math.pi * (0.15 + 0.80 * (i / 11)))
                f.plate(p + w * g * R * 0.52 + v * 3.0, W.unit(NEAR + w * 0.3 * g), W.unit(w * g + v * 0.4), (7.0, 3.0, R * 0.92), "fern")
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "CheetahMound": (cheetah_mound, "a termite mound with grass about its foot, and somebody slim and spotted sitting up very straight on top of it",
        "It can see lunch from here. Lunch can see it. Each element is its own plant."),
    "KiwiEgg": (kiwi_egg, "ferns, leaf litter, a round shaggy bird with a very long bill, and an egg much too large for it",
        "Nobody has asked how. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
