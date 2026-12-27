#!/usr/bin/env python3
"""Shows of strength: a cobra and a mongoose, an octopus at its door, and a lyrebird dancing."""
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


def cobra_standoff():
    """A cobra reared up with its hood spread, face to face with a mongoose: the hood is one wide thin shield with the two eyes of the spectacle mark cut through it, the body lies in coils behind, and the mongoose stands low with its back arched and its tail a brush."""
    f = Figure()
    foot = -92.0
    n = W.unit(P(-0.62, 0.0, 0.78))                               # the hood is turned half to the viewer
    s = W.unit(np.cross(UP, n))
    way = [P(70.0, foot + 9.0, 40.0), P(118.0, foot + 9.0, 22.0), P(124.0, foot + 9.0, -30.0), P(74.0, foot + 9.0, -52.0), P(26.0, foot + 9.0, -34.0), P(20.0, foot + 9.0, 8.0),
           P(48.0, foot + 11.0, 22.0), P(76.0, foot + 20.0, 8.0), P(74.0, -46.0, -8.0), P(58.0, -10.0, -10.0)]
    hose(f, way, 6.0, 12.0, 46, "coil", around=8)
    c = P(52.0, 34.0, -8.0)

    def half(v):                                                 # how wide the hood is at a height
        q = (v + 52.0) / 100.0
        return 12.0 + 38.0 * math.sin(math.pi * min(1.0, max(0.0, q)) ** 0.85) ** 0.9 if 0.0 <= q <= 1.0 else 0.0
    for i in range(12):
        v = -48.0 + 8.4 * i
        w = half(v)
        m = max(3, int(2 * w / 8.6 + 0.5))
        for k in range(m):
            u = w * (2.0 * (k + 0.5) / m - 1.0)
            ring = min(abs(math.hypot(u - g * 17.0, v - 10.0) - 7.6) for g in (-1.0, 1.0))
            bridge = abs(math.hypot(u, v - 10.0) - 20.0) < 3.6 and v < -2.0
            if ring < 4.2 or bridge:                             # the spectacles
                continue
            p = c + s * u + UP * v - n * (u * u / 130.0)
            f.plate(p, W.unit(n + s * u / 65.0), UP, (2 * w / m * 0.90, 4.0, 7.6), "hood")
    h = c + UP * 52.0 + n * 9.0
    shell(f, h, n, UP, s, 23.0, 11.0, 15.0, 8, 14, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ n) - 9.0, float((p - h) @ UP) - 3.0) < 4.0)
    for g in (-1.0, 1.0):                                        # the tongue
        string(f, [h + n * 22.0 - UP * 3.0, h + n * 34.0 - UP * 5.0, h + n * 44.0 - UP * 4.0 + s * 5.0 * g], [2.6, 2.4, 2.0], 0.95, "tongue", step=6.0)
    # the mongoose, side on, head up toward it
    mg = [P(-118.0, -52.0, 12.0), P(-108.0, -46.0, 12.0), P(-84.0, -34.0, 12.0), P(-60.0, -38.0, 12.0), P(-40.0, -40.0, 14.0), P(-26.0, -28.0, 16.0)]
    body(f, mg, [7.0, 15.0, 18.0, 16.0, 13.0, 10.0], [6.0, 12.0, 14.0, 13.0, 11.0, 9.0], 17, 14, "mongoose", thick=3.0)
    d = W.unit(P(0.94, 0.30, 0.10))
    o = W.unit(np.cross(NEAR, d))
    o = o if o @ UP > 0 else -o
    k0 = P(-13.0, -20.0, 17.0)
    e0 = k0 + d * 5.0 + o * 3.0
    shell(f, k0, d, o, NEAR, 15.0, 11.0, 10.0, 8, 13, "face", thick=2.6, skip=lambda p: math.hypot(float((p - e0) @ d), float((p - e0) @ o)) < 3.6)
    for i in range(3):
        for k in range(6):
            a = TAU * k / 6
            v = o * math.cos(a) + NEAR * math.sin(a)
            r = 5.6 - 1.4 * i
            f.plate(k0 + d * (15.0 + 4.6 * i) - o * 2.0 + v * r, W.unit(v + d * 0.3), d, (TAU * r / 6 * 0.86, 2.4, 4.2), "face")
    for e in (-1.0, 1.0):
        f.plate(k0 - d * 8.0 + o * 9.0 + NEAR * 8.0 * e, W.unit(NEAR * e + d * 0.4), o, (7.6, 3.0, 6.0), "face")
        for x, y in ((-42.0, -48.0), (-102.0, -54.0)):
            string(f, [P(x, y, 12.0 + 9.0 * e), P(x - 4.0, (y + foot) * 0.5, 12.0 + 11.0 * e), P(x + 2.0, foot + 3.0, 12.0 + 11.0 * e)], [8.0, 6.4, 5.4], 0.95, "leg", step=7.0)
            f.plate(P(x + 8.0, foot + 2.0, 12.0 + 11.0 * e), UP, RIGHT, (6.0, 4.0, 11.0), "leg")
    tail = [P(-122.0, -52.0, 12.0), P(-142.0, -42.0, 12.0), P(-154.0, -14.0, 12.0), P(-150.0, 16.0, 12.0)]
    for i in range(11):                                          # its tail, every hair on end
        q = (i + 0.5) / 11 * 3
        j = min(2, int(q))
        p, u = tail[j] + (tail[j + 1] - tail[j]) * (q - j), W.unit(tail[j + 1] - tail[j])
        a0 = W.unit(np.cross(NEAR, u))
        L = 14.0 - 6.0 * i / 10
        for k in range(8):
            a = TAU * (k + 0.5 * (i % 2)) / 8
            v = a0 * math.cos(a) + NEAR * math.sin(a)
            f.plate(p + W.unit(v + u * 0.7) * L * 0.6, W.unit(np.cross(u, v)), W.unit(v + u * 0.7), (4.4, 3.0, L), "brush")
    for i in range(6):                                           # bare ground
        for k in range(11):
            x = -160.0 + 29.0 * k + 14.0 * (i % 2)
            z = -62.0 + 23.0 * i
            if ((x + 8.0) / 165.0) ** 2 + (z / 76.0) ** 2 < 1.0:
                f.plate(P(x, foot - 5.0, z), W.unit(UP + P(0.10 * math.sin(k + i), 0.0, 0.10 * math.cos(k * 2 + i))), RIGHT, (19.0, 5.0, 25.0), "ground")
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def octopus_door():
    """An octopus looking out of its den: a tall soft bag of a body leaning back, two raised eyes with bar pupils, arms rolling out over the stones with their suckers up, and the shells of its suppers heaped before the door."""
    f = Figure()
    foot = -84.0
    b0, ax = P(34.0, 36.0, -8.0), W.unit(P(0.50, 0.86))
    sd = W.unit(np.cross(ax, NEAR))
    shell(f, b0, ax, sd, NEAR, 56.0, 38.0, 36.0, 17, 23, "bag", thick=3.8, skip=lambda p: float((p - b0) @ ax) < -46.0)
    h = P(-4.0, -20.0, 6.0)
    shell(f, h, RIGHT, UP, NEAR, 30.0, 26.0, 30.0, 10, 20, "head", thick=3.6)
    for e, z in ((-1.0, -13.0), (1.0, 26.0)):                    # the eyes, up on their mounds, a bar across each
        c = h + P(-17.0, 27.0, z)
        look = W.unit(P(-0.55, 0.12, 0.83 * e))
        shell(f, c, look, UP, W.unit(np.cross(look, UP)), 14.0, 16.0, 16.0, 8, 15, "eye", thick=2.8,
              skip=lambda p: abs(float((p - c) @ UP)) < 4.2 and float((p - c) @ look) > 1.0)
    for k in range(8):                                           # eight arms, each its own curl
        a = math.pi * (0.62 + 1.42 * k / 7) + 0.15
        v = W.unit(RIGHT * math.cos(a) * 1.0 + NEAR * -math.sin(a) * 0.86)
        s = W.unit(np.cross(UP, v)) * (1.0 if k % 2 else -1.0)
        L = 1.0 + 0.16 * math.sin(k * 2.3)
        o = h - UP * 12.0
        up = 1.0 if k in (1, 4, 6) else 0.0
        way = [o + v * 17.0, o + v * 46.0 * L - UP * 26.0 + UP * 10.0 * up, o + v * 84.0 * L + s * 9.0 - UP * (40.0 - 40.0 * up),
               o + v * 112.0 * L + s * 28.0 - UP * (38.0 - 74.0 * up), o + v * 108.0 * L + s * 52.0 - UP * (32.0 - 88.0 * up), o + v * 88.0 * L + s * 54.0 - UP * (30.0 - 74.0 * up),
               o + v * 88.0 * L + s * 38.0 - UP * (28.0 - 64.0 * up)]
        hose(f, way, 14.0, 3.6, 22, "arm", around=6)
        for i in range(3, 20):                                   # suckers along the outer curl
            q = (i + 0.5) / 22 * 6
            j = min(5, int(q))
            p, u = way[j] + (way[j + 1] - way[j]) * (q - j), W.unit(way[j + 1] - way[j])
            r = 14.0 - 10.4 * i / 22
            w = W.unit(np.cross(u, UP) * (1.0 if k % 2 else -1.0) + UP * 0.35)
            if i % 2 == 0:
                f.plate(p + w * (r + 3.4), w, u, (max(4.0, r * 0.8), 4.0, max(4.0, r * 0.8)), "sucker")
    for k in range(26):                                          # the den: boulders round and behind
        a = math.pi * (-0.02 + 1.04 * (k % 13) / 12)
        r = 74.0 + 21.0 * (k // 13)
        c = P(22.0, foot + 6.0, -26.0 - 18.0 * (k // 13)) + RIGHT * math.cos(a) * r + UP * math.sin(a) * (r * 1.22 + 14.0)
        nrm = W.unit(-RIGHT * math.cos(a) - UP * math.sin(a) + NEAR * 1.1)
        f.plate(c, nrm, W.unit(np.cross(nrm, RIGHT) + 0.2 * RIGHT * math.sin(k)), (24.0, 13.0, 27.0), "rock")
    for k in range(40):                                          # sea bed
        a = k * 2.39996
        d = 21.0 * math.sqrt(k + 0.5)
        f.plate(P(-6.0, foot - 7.0) + RIGHT * math.cos(a) * d + NEAR * math.sin(a) * d * 0.80, W.unit(UP + P(0.12 * math.sin(k), 0.0, 0.12 * math.cos(k))), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (20.0, 5.0, 24.0), "bed")
    for x, z, t0 in ((-92.0, 56.0, 0.3), (-62.0, 78.0, 1.6), (28.0, 88.0, 2.6), (-122.0, 14.0, 0.0)):       # empty scallops
        for g in range(7):
            a = t0 + math.pi * (g + 0.5) / 7
            v = W.unit(RIGHT * math.cos(a) + UP * math.sin(a) * 0.9 + NEAR * 0.3)
            f.plate(P(x, foot + 4.0, z) + v * 10.0, NEAR, v, (5.0, 3.4, 15.0), "scallop")
    lit(f, far=110.0)
    return f.finish(38.0, heart=ROOM)


def lyrebird():
    """A lyrebird dancing on its mound: a plain long-legged bird, head up and singing, and over it the tail held high like the instrument, two broad banded plumes curling out at the tips and a mist of fine threads between."""
    f = Figure()
    foot = -98.0
    way = [P(34.0, -34.0), P(24.0, -34.0), P(2.0, -36.0), P(-22.0, -28.0), P(-38.0, -8.0), P(-45.0, 10.0)]
    body(f, way, [9.0, 18.0, 25.0, 22.0, 14.0, 11.0], [8.0, 16.0, 21.0, 18.0, 12.0, 10.0], 16, 17, "body", thick=3.2)
    h = P(-51.0, 22.0)
    e0 = h + P(-3.0, 3.0)
    shell(f, h, RIGHT, UP, NEAR, 15.0, 14.0, 12.0, 9, 14, "head", thick=2.8, skip=lambda p: math.hypot(float((p - e0) @ RIGHT), float((p - e0) @ UP)) < 4.0)
    for g, a in ((1.0, 0.36), (-1.0, -0.20)):                    # open bill
        string(f, [h + P(-13.0, 1.0 + 2.0 * g), h + P(-32.0, 1.0 + 2.0 * g + 20.0 * a)], [5.0, 2.8], 0.95, "bill", step=6.0)
    for i in range(3):
        f.plate(h + P(9.0 + 5.0 * i, 11.0 - 2.0 * i), W.unit(P(0.4, 0.9)), W.unit(P(0.9, -0.1)), (7.0, 3.0, 9.0), "crest")
    for e in (-1.0, 1.0):
        for i in range(5):
            for g in range(3):
                f.plate(P(-16.0 + 11.0 * i, -26.0 - 3.4 * i - 8.0 * (g - 1), (23.0 - 1.3 * i - 2.0 * abs(g - 1)) * e), W.unit(NEAR * e + UP * 0.15), W.unit(P(0.94, -0.30)), (7.4, 3.0, 11.0), "wing")
        string(f, [P(4.0, -54.0, 9.0 * e), P(12.0, -74.0, 11.0 * e), P(0.0 - 6.0 * e, foot + 3.0, 12.0 * e)], [8.0, 5.4, 4.6], 0.95, "leg", step=7.0)
        for g in range(3):
            v = W.unit(-RIGHT + NEAR * 0.5 * (g - 1))
            string(f, [P(-6.0 * e, foot + 2.0, 12.0 * e), P(-6.0 * e, foot + 2.0, 12.0 * e) + v * 20.0], [4.0, 3.0], 0.95, "leg", step=7.0)
    r0 = P(36.0, -28.0)
    side = W.unit(P(0.80, 0.0, 0.60))                             # the fan is turned to face us
    nrm = W.unit(np.cross(UP, side))
    nrm = nrm if nrm @ NEAR > 0 else -nrm
    for e in (-1.0, 1.0):                                        # the two lyre plumes
        pts = [(6.0, 8.0), (30.0, 38.0), (46.0, 76.0), (44.0, 114.0), (50.0, 142.0), (72.0, 156.0), (88.0, 144.0), (82.0, 128.0)]
        m = 27
        for i in range(m):
            q = (i + 0.5) / m * 7
            j = min(6, int(q))
            a, b = pts[j], pts[j + 1]
            x, y = a[0] + (b[0] - a[0]) * (q - j), a[1] + (b[1] - a[1]) * (q - j)
            p = r0 + side * e * x + UP * y
            u = W.unit(side * e * (b[0] - a[0]) + UP * (b[1] - a[1]))
            w = W.unit(np.cross(nrm, u))
            wide = 9.0 + 11.0 * math.sin(math.pi * min(1.0, 0.10 + 0.95 * i / m)) ** 0.8
            if i % 4 == 3:                                       # a notch in each band
                f.plate(p, nrm, u, (wide * 0.45, 3.6, 7.4), "lyre")
            else:
                for g in (-0.5, 0.5):
                    f.plate(p + w * wide * g, nrm, u, (wide * 0.92, 3.6, 7.8), "lyre")
    for k in range(13):                                          # the threads between
        a = -0.50 + 1.0 * k / 12
        L = 138.0 - 34.0 * abs(a)
        tip = r0 + (UP * math.cos(a) + side * math.sin(a)) * L
        mid = r0 + (UP * math.cos(a) + side * math.sin(a)) * L * 0.55 + side * 3.0 * math.sin(k * 2.0)
        string(f, [r0 + UP * 6.0 + side * 9.0 * a, mid, tip - nrm * 9.0], [2.6, 2.4, 2.2], 0.95, "thread", step=10.0)
        for y in (0.45, 0.62, 0.79, 0.94):
            for g in (-1.0, 1.0):
                f.plate(r0 + (UP * math.cos(a) + side * math.sin(a)) * L * y + (side * g * 0.8 + UP * 0.6) * 4.0 - nrm * 5.0 * y, nrm, W.unit(side * g * 0.8 + UP * 0.6), (2.2, 2.4, 8.0), "thread")
    for i in range(5):                                           # its mound of raked earth
        r = 14.0 + 16.0 * i
        m = max(6, int(TAU * r * 0.9 / 17.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.80
            f.plate(P(4.0, foot - 5.0 - 1.1 * i * i) + v * r, W.unit(UP + v * 0.09 * i), W.unit(np.cross(UP, v)), (15.0, 6.0, TAU * r * 0.9 / m * 0.84), "mound")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "CobraStandoff": (cobra_standoff, "bare ground, coils, and a reared hood with two rings on it, and facing it something low with its back up and its tail like a brush",
        "Neither has blinked. Each element is its own plant."),
    "OctopusDoor": (octopus_door, "boulders and empty shells, and in the gap a soft tall bag with two barred eyes and eight arms already on their way out",
        "Somebody has been tidying. Each element is its own plant."),
    "Lyrebird": (lyrebird, "a raked mound, a plain brown singer on it, and a tail over its back like a harp with the strings gone to mist",
        "Every song but its own. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
