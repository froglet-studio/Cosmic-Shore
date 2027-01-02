#!/usr/bin/env python3
"""Known by their marks: an okapi reaching for a leaf, a badger coming out of its hole, and a yak in the wind."""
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


def okapi_leaf():
    """An okapi reaching for a leaf: a horse-shaped forest beast with a sloping back and a longish neck, big ears, two short horns, a long tongue out round a twig, and white stockings and bars like a zebra's on its rump and legs only."""
    f = Figure()
    foot = -140.0
    q0 = lambda x, y, w=0.0: P(x, y, w)

    def bars(p):                                                 # bars on the rump, left out of the near flank; the far flank there is left open
        x, y, z = float(p @ RIGHT), float(p @ UP), float(p @ NEAR)
        if x > -66.0 or y > 30.0:
            return False
        if z < -8.0:
            return True
        return (y + 0.35 * x + 400.0) % 13.4 < 5.6
    body(f, [q0(-104, -10), q0(-92, -6), q0(-58, -2), q0(-16, 6), q0(20, 16), q0(38, 26)], [15.0, 32.0, 36.0, 36.0, 35.0, 24.0], [12.0, 24.0, 28.0, 28.0, 24.0, 16.0], 31, 24, "okapi", skip=bars, thick=3.2)
    hose(f, [q0(28, 34), q0(52, 66), q0(70, 100)], 23.0, 12.0, 13, "neck", around=13)
    h = q0(82, 110)
    d = W.unit(P(0.95, 0.10))
    o = W.unit(P(-0.10, 0.95))
    shell(f, h, d, o, NEAR, 27.0, 13.4, 11.4, 14, 15, "head", thick=2.9, skip=lambda p: math.hypot(float((p - h) @ d) + 5.0, float((p - h) @ o) - 4.0) < 3.8)
    shell(f, h + d * 27.0 - o * 2.0, d, o, NEAR, 9.0, 9.0, 8.4, 5, 12, "muzzle", thick=2.9)
    for g in (-1.0, 1.0):
        e = h - d * 19.0 + o * 8.0 + NEAR * 8.0 * g
        v = W.unit(P(-0.75, 0.45) + NEAR * 0.65 * g)
        string(f, [e, e + v * 13.0, e + v * 28.0], [10.0, 14.0, 5.0], 0.4, "ear", step=6.0)
        r = h - d * 8.0 + o * 12.0 + NEAR * 5.0 * g
        string(f, [r, r + o * 10.0 - d * 5.0, r + o * 18.0 - d * 11.0], [6.4, 5.4, 3.4], 0.95, "horn", step=5.0)
    t0 = h + d * 35.0 - o * 3.0                                   # the tongue, long and curled about a twig
    string(f, [t0, t0 + d * 14.0 + o * 3.0, t0 + d * 24.0 + o * 13.0, t0 + d * 18.0 + o * 22.0], [5.4, 5.0, 4.4, 3.0], 0.6, "tongue", step=6.0)
    for g, x, fx, hind in ((1.0, 18.0, 10.0, 0), (-1.0, 6.0, -6.0, 0), (1.0, -88.0, -12.0, 1), (-1.0, -74.0, 10.0, 1)):
        pts = [q0(x, -14.0, 15.0 * g), q0(x + fx * 0.2, -48.0, 15.0 * g), q0(x + (-9.0 if hind else 2.0) + fx * 0.5, -84.0, 14.0 * g), q0(x + fx, foot + 8.0, 14.0 * g)]
        rs = [18.0 if hind else 13.4, 10.4, 7.0, 5.4]
        m = 23
        for i in range(m):
            q = (i + 0.5) / m * 3
            k0 = min(int(q), 2)
            if i % 3 == 1 and i < (15 if hind else 13):
                continue                                         # barred above, white stockings below
            p = pts[k0] * (1 - q + k0) + pts[k0 + 1] * (q - k0)
            r = rs[k0] * (1 - q + k0) + rs[k0 + 1] * (q - k0)
            vv = W.unit(pts[k0 + 1] - pts[k0])
            ww = W.unit(np.cross(NEAR, vv))
            for k in range(8):
                t_ = math.tau * (k + 0.5 * (i % 2)) / 8
                f.plate(p + ww * r * math.cos(t_) + NEAR * r * math.sin(t_), W.unit(ww * math.cos(t_) + NEAR * math.sin(t_)), vv, (math.tau * r / 8 * 0.92, 3.0, 5.4), "leg")
        shell(f, q0(x + fx + 1.0, foot + 4.0, 14.0 * g), UP, RIGHT, NEAR, 5.0, 8.0, 7.4, 3, 9, "hoof", thick=3.2)
    string(f, [q0(-106, 2), q0(-118, -14), q0(-118, -46)], [5.4, 5.0, 6.4], 0.9, "tail", step=7.0)
    br = [P(156.0, foot + 2.0, -22.0), P(152.0, -60.0, -18.0), P(158.0, 20.0, -12.0), P(148.0, 92.0, -4.0), P(134.0, 132.0, 0.0)]      # a sapling to browse
    hose(f, br, 7.0, 3.6, 26, "bark", around=7)
    for x, y, z, a, L in ((134.0, 132.0, 0.0, 2.6, 34.0), (136.0, 128.0, 0.0, 1.3, 32.0), (146.0, 96.0, -4.0, 0.3, 32.0), (156.0, 40.0, -10.0, 2.7, 34.0), (156.0, 30.0, -12.0, 0.2, 30.0), (153.0, -14.0, -15.0, 2.9, 34.0), (152.0, -48.0, -18.0, 0.4, 32.0)):
        p, v = P(x, y, z), P(math.cos(a), math.sin(a))
        w = W.unit(np.cross(NEAR, v))
        for i in range(5):
            q = (i + 0.5) / 5
            wide = 18.0 * math.sin(math.pi * (0.12 + 0.80 * q))
            for g in (-0.5, 0.5):
                f.plate(p + v * (5.0 + L * q) + w * wide * 0.52 * g, W.unit(NEAR + w * 0.6 * g), v, (wide * 0.48, 3.0, L / 5 * 0.92), "leaf")
    for k in range(84):
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        f.plate(P(12.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.12 + NEAR * math.sin(a) * r * 0.66, W.unit(UP + RIGHT * 0.15 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 16.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def badger_door():
    """A badger at its door, from in front: a white face with two broad black stripes from the ears through the eyes to the nose, small white-tipped ears, a low broad body behind, and strong forefeet with long claws on a heap of dug earth."""
    f = Figure()
    foot = -92.0
    h = P(0.0, 14.0, 36.0)
    d = W.unit(NEAR * 0.66 - UP * 0.75)                          # the face looks out and a little down
    o = W.unit(UP * 0.66 + NEAR * 0.75)
    n = 19
    for i in range(n):                                           # a long wedge: broad at the cheeks, narrow at the nose
        q = (i + 0.5) / n
        a = -34.0 + 92.0 * q
        ww = float(np.interp(q, [0, 0.30, 0.62, 1.0], [50.0, 56.0, 38.0, 13.0]))
        hh = float(np.interp(q, [0, 0.30, 0.62, 1.0], [36.0, 38.0, 22.0, 10.0]))
        m = 2 * max(3, int(round(ww / 6.4))) + 1
        for k in range(m):                                       # a mask, bowed only a little, so the cheeks still face the eye
            s = -1.0 + 2.0 * k / (m - 1)
            if 0.20 < abs(s) < 0.52 and q < 0.93:
                continue                                         # the black stripes: open sky
            f.plate(h + d * a + RIGHT * ww * s + o * hh * (0.95 - 0.55 * s * s), W.unit(o + RIGHT * 0.75 * s + d * 0.15), d, (2.0 * ww / (m - 1) * 0.94, 3.4, 4.7), "face")
    shell(f, h + d * 60.0 + o * 1.0, d, RIGHT, o, 6.0, 9.4, 7.4, 4, 11, "nose", thick=3.4)
    for g in (-1.0, 1.0):
        e = h + d * 17.0 + RIGHT * 17.0 * g + o * 25.0             # an eye in the middle of each stripe
        for u, v in ((-2.6, 0.0), (2.6, 0.0)):
            f.plate(e + RIGHT * u + d * v, W.unit(o), d, (4.8, 4.0, 8.0), "eye")
        ear = h - d * 26.0 + RIGHT * 47.0 * g + o * 16.0
        for k in range(7):
            a = math.pi * k / 6
            f.plate(ear + RIGHT * 12.0 * math.cos(a) + UP * (6.0 + 13.0 * math.sin(a)) + NEAR * 10.0, W.unit(NEAR), W.unit(P(-math.sin(a), math.cos(a))), (8.4, 4.0, 6.6), "ear")
    for i in range(5):                                           # long grey hair standing round the shoulders, dark sky between it and the face
        for k in range(25):
            t_ = -2.15 + 4.3 * (k + 0.5 * (i % 2)) / 24.5
            u = RIGHT * math.sin(t_) + UP * math.cos(t_)
            R = 70.0 + 9.5 * i
            f.plate(P(0.0, -14.0, 6.0 - 8.0 * i) + RIGHT * R * 1.05 * math.sin(t_) + UP * R * 0.90 * math.cos(t_), W.unit(NEAR + u * 0.5), u, (7.6, 3.6, 13.0), "hair")
    for g in (-1.0, 1.0):                                        # forelegs out over the heap
        ft = P(52.0 * g, foot + 11.0, 60.0)
        hose(f, [P(50.0 * g, -44.0, 22.0), P(55.0 * g, -64.0, 40.0), ft], 13.0, 11.0, 6, "leg", around=9)
        for k in range(5):
            a = math.radians(-36.0 + 18.0 * k)
            v = W.unit(NEAR * math.cos(a) + RIGHT * math.sin(a) - UP * 0.10)
            string(f, [ft + v * 8.0, ft + v * 24.0 + UP * 2.0, ft + v * 38.0 - UP * 6.0], [6.4, 5.4, 2.8], 0.95, "claw", step=7.0)
    for k in range(104):                                         # the spoil heap, spilling toward the eye
        a = k * 2.39996
        r = 13.0 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.12, 34.0 + math.sin(a) * r * 0.86
        f.plate(P(x, foot - 4.0 - 0.0016 * (x * x + (z - 34.0) ** 2), z), W.unit(UP + RIGHT * 0.004 * x + NEAR * 0.004 * (z - 34.0)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (11.0, 4.6, 13.0), "earth")
    lit(f, clear=8.0, far=140.0)
    return f.finish(38.0, heart=8.0)


def yak_wind():
    """A yak in the wind: a great high-shouldered ox under a skirt of hair that hangs almost to the ground and blows to one side, horns out and up in a wide lyre, a broad low muzzle and a tail like a horse's."""
    f = Figure()
    foot = -112.0
    way = [P(-104.0, 14.0), P(-90.0, 16.0), P(-54.0, 14.0), P(-10.0, 22.0), P(24.0, 28.0), P(50.0, 14.0)]
    body(f, way, [16.0, 31.0, 35.0, 42.0, 47.0, 31.0], [13.0, 27.0, 31.0, 33.0, 31.0, 23.0], 19, 24, "yak", thick=3.3)
    for g in (-1.0, 1.0):                                        # the skirt: two tiers of long locks, blown back
        for tier, y0, L, off in ((0, 14.0, 62.0, 33.0), (1, -14.0, 78.0, 28.0)):
            for k in range(17):
                x = -100.0 + 9.6 * k
                sway = 13.0 + 6.0 * math.sin(k * 0.9 + tier)
                r0 = P(x, y0, off * g)
                L1 = L + 7.0 * math.sin(k * 1.7 + tier)
                string(f, [r0, r0 + P(-sway * 0.35, -L1 * 0.5, 4.0 * g), r0 + P(-sway, -L1, 2.0 * g)], [9.0, 8.6, 3.6], 0.45, "hair", step=10.0)
    h = P(84.0, -2.0, 4.0)
    d = W.unit(P(0.62, -0.70) + NEAR * 0.36)
    o = W.unit(P(0.72, 0.66) + NEAR * 0.05)
    side = W.unit(np.cross(d, o))
    shell(f, h, d, o, side, 38.0, 21.0, 21.0, 16, 21, "head", thick=3.2, skip=lambda p: math.hypot(float((p - h) @ d) + 3.0, float((p - h) @ o) - 8.0) < 4.8)
    shell(f, h + d * 34.0, d, o, side, 13.0, 15.0, 17.0, 6, 15, "muzzle", thick=3.2)
    for k in range(7):                                           # a fringe between the horns
        z = -15.0 + 5.0 * k
        r0 = h - d * 32.0 + o * 13.0 + side * z
        string(f, [r0, r0 + d * 14.0 + o * 9.0, r0 + d * 32.0 + o * 7.0], [6.4, 6.0, 3.4], 0.5, "hair", step=8.0)
    for g in (-1.0, 1.0):
        r0 = h - d * 25.0 + side * 17.0 * g
        lat = W.unit(NEAR * 0.52 * g + RIGHT * 0.85 * -g)
        hose(f, [r0 - lat * 4.0, r0 + lat * 24.0 + UP * 2.0, r0 + lat * 44.0 + UP * 20.0, r0 + lat * 42.0 + UP * 48.0, r0 + lat * 30.0 + UP * 68.0], 7.4, 2.4, 17, "horn", around=6)
        e = h - d * 14.0 + side * 21.0 * g
        string(f, [e, e + lat * 14.0 - UP * 7.0, e + lat * 24.0 - UP * 16.0], [8.0, 9.4, 4.0], 0.5, "ear", step=7.0)
        for x in (34.0, -80.0):
            hose(f, [P(x + 3.0 * g, -58.0, 18.0 * g), P(x + 7.0 * g, foot + 6.0, 18.0 * g)], 11.0, 8.4, 6, "leg", around=9)
            shell(f, P(x + 7.0 * g + 1.0, foot + 4.0, 18.0 * g), UP, RIGHT, NEAR, 5.4, 11.0, 10.0, 3, 11, "leg", thick=3.4)
    for k in range(7):                                           # tail, a horse's, streaming
        z = 3.0 * (k - 3)
        string(f, [P(-108.0, 24.0, z * 0.5), P(-128.0, 8.0 - 2.0 * k, z), P(-146.0 - 1.5 * k, -26.0 - 4.0 * k, z * 1.5)], [7.0, 9.0, 8.0], 0.5, "tail", step=9.0)
    for k in range(92):                                          # snow
        a = k * 2.39996
        r = 15.2 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.12, math.sin(a) * r * 0.66
        f.plate(P(x, foot - 4.0 + 3.0 * math.sin(x * 0.05), z), UP, RIGHT, (14.0, 4.0, 14.0), "snow")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "OkapiLeaf": (okapi_leaf, "a sapling in a clearing, and a tall-eared beast with its tongue round a leaf, barred behind and plain in front",
        "Made of three other animals, people said. Each element is its own plant."),
    "BadgerDoor": (badger_door, "a heap of dug earth, and coming over it a ruff of grey hair and a long white face with two broad dark stripes",
        "The house is older than the wood. Each element is its own plant."),
    "YakWind": (yak_wind, "snow, and on it something high-shouldered in a skirt of hair that all blows one way, with wide horns",
        "It finds this mild. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
