#!/usr/bin/env python3
"""Each with a knack: a beluga and its bubble ring, a sea star opening a mussel, and a silverback on his knuckles."""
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


def beluga_ring():
    """A beluga blowing a bubble ring: a smooth white whale with a great round forehead, a smiling mouth, no fin on its back, small paddle flippers and a tail with curved flukes, and in front of its lips a perfect ring of bubbles with small ones rising."""
    f = Figure()
    way = [P(-116.0, 18.0), P(-92.0, 6.0), P(-54.0, -4.0), P(-10.0, -6.0), P(26.0, 0.0), P(50.0, 8.0)]
    body(f, way, [6.0, 13.0, 27.0, 33.0, 28.0, 21.0], [7.0, 12.0, 24.0, 30.0, 26.0, 20.0], 30, 23, "beluga", thick=3.2)
    h = P(54.0, 18.0)
    for i in range(12):                                          # the forehead, a ball, over a short smiling beak
        q = (i + 0.5) / 12
        a = -10.0 + 40.0 * q
        r = 25.0 * math.sqrt(max(0.03, 1.0 - max(0.0, (a - 2.0) / 28.0) ** 2))
        m = max(7, int(math.tau * r / 7.4))
        for k in range(m):
            b = math.tau * (k + 0.5 * (i % 2)) / m
            u = UP * math.sin(b) + NEAR * math.cos(b)
            p = h + RIGHT * a + u * r
            if math.sin(b) < -0.62 or math.hypot(a - 1.0, float((p - h) @ UP) + 9.0) < 3.8:
                continue
            f.plate(p, W.unit(u * r + RIGHT * max(0.0, a - 2.0) * 0.8), W.unit(RIGHT * r - u * max(0.0, a) * 0.8), (math.tau * r / m * 0.94, 3.2, 4.4), "head")
    for lip, y0, s in ((1.0, -3.0, 1.0), (-1.0, -10.0, 0.86)):      # the lips: two shelves, turned up behind
        for i in range(6):
            q = (i + 0.5) / 6
            x = 54.0 + 42.0 * q * s
            wide = 17.0 * (1.0 - 0.55 * q)
            for k in range(6):
                z = wide * ((k + 0.5) / 3 - 1.0)
                f.plate(P(x, y0 + 4.0 * (1.0 - q) ** 2 + lip * 4.0 * math.sqrt(max(0.0, 1.0 - (z / wide) ** 2)), z), W.unit(UP * lip + NEAR * z / wide * 0.8), RIGHT, (wide / 3 * 0.95, 3.0, 7.0 * s * 0.95), "lip")
    for g in (-1.0, 1.0):
        r = P(18.0, -20.0, 22.0 * g)
        for k in range(4):
            v = W.unit(P(-0.55 + 0.22 * k, -0.80) + NEAR * 0.55 * g)
            string(f, [r + RIGHT * (2.0 * k), r + RIGHT * 2.0 * k + v * 20.0, r + RIGHT * 2.0 * k + v * (36.0 - 3.0 * abs(k - 1.5))], [6.0, 7.0, 5.0], 0.3, "flipper", step=7.0)
        t0 = P(-114.0, 20.0)                                       # flukes, tipped so they are seen
        for k in range(5):
            q = k / 4
            r = t0 + (NEAR * 0.72 + UP * 0.62) * g * (5.0 + 34.0 * q) - RIGHT * 10.0 * q * q
            v = W.unit(-RIGHT + (NEAR * 0.72 + UP * 0.62) * g * 0.35)
            L = 30.0 - 15.0 * q
            for i in range(3):
                f.plate(r + v * L * (i + 0.5) / 3, W.unit(UP * 0.72 - NEAR * 0.62), v, (8.0, 3.0, L / 3 * 0.94), "fluke")
    c = P(138.0, 6.0)                                            # the ring, turned three quarters to the eye
    ax = W.unit(P(0.72, 0.0, 0.70))
    e1 = UP
    e2 = W.unit(np.cross(ax, e1))
    n = 40
    for i in range(n):
        a = math.tau * i / n
        u = e1 * math.sin(a) + e2 * math.cos(a)
        t_ = -e2 * math.sin(a) + e1 * math.cos(a)
        for k in range(6):
            b = math.tau * (k + 0.5 * (i % 2)) / 6
            v = u * math.cos(b) + ax * math.sin(b)
            f.plate(c + u * 40.0 + v * 5.4, v, t_, (5.2, 2.8, 6.0), "ring")
    for k in range(13):                                          # bubbles going up
        x, z = 118.0 + 34.0 * math.sin(k * 2.1), 16.0 * math.cos(k * 1.3)
        shell(f, P(x, 58.0 + 8.6 * k, z), UP, RIGHT, NEAR, 5.4 - 0.18 * k, 5.4 - 0.18 * k, 5.4 - 0.18 * k, 3, 7, "bubble", thick=2.2)
    foot = -72.0
    for k in range(54):                                          # the bottom, rippled
        a = k * 2.39996
        r = 15.6 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.2, math.sin(a) * r * 0.70
        f.plate(P(x, foot + 4.0 * math.sin(x * 0.09), z), W.unit(UP - RIGHT * 0.36 * math.cos(x * 0.09)), RIGHT, (13.0, 4.0, 13.0), "sand")
    lit(f, clear=26.0, far=165.0)
    return f.finish(38.0, heart=ROOM)


def star_mussel():
    """A sea star opening a mussel: a five-armed star with a studded back, arched over a mussel, two arms pulling on one shell and three on the other, and the mussel's two long blue-black shells just parted, on a rock with a few more shut."""
    f = Figure()
    ca, sa = math.cos(math.radians(50.0)), math.sin(math.radians(50.0))
    U, N = P(0.0, ca, sa), P(0.0, -sa, ca)
    at = lambda x, y, z: RIGHT * x + U * y + N * z
    c = at(0.0, 34.0, 0.0)
    for k in range(5):
        a = math.tau * k / 5 + math.pi / 2 * 3 + 0.16
        u = RIGHT * math.cos(a) + N * math.sin(a)
        w = W.unit(np.cross(U, u))
        n = 18
        for i in range(n):                                       # an arm: humped, tapering, its end curling down to grip
            q = (i + 0.5) / n
            x = 14.0 + 112.0 * q
            y = 6.0 * math.sin(math.pi * min(1.0, 1.5 * q)) - 50.0 * max(0.0, q - 0.35) ** 1.5
            r = 23.0 * (1.0 - 0.74 * q)
            slope = -75.0 * max(0.0, q - 0.35) ** 0.5 / 112.0
            v = W.unit(u + U * slope)
            nn = W.unit(np.cross(v, w))
            nn = nn if float(nn @ U) > 0 else -nn
            m = max(3, int(math.pi * r / 8.4))
            for j in range(m):
                b = math.pi * (j + 0.5) / m
                s = w * math.cos(b) + nn * math.sin(b) * 0.70
                p = c + u * x + U * y + s * r
                f.plate(p, W.unit(w * math.cos(b) * 0.7 + nn * math.sin(b)), v, (math.pi * r * 0.87 / m * 0.92, 3.4, 5.8), "star")
            if i % 2 == 0:                                       # knobs down the middle and out along the sides
                for j in ((0.0,) if r < 12.0 else (-0.55, 0.0, 0.55)):
                    p = c + u * x + U * y + w * r * j + nn * (r * 0.70 * math.sqrt(1.0 - j * j) + 5.0)
                    f.plate(p, nn, v, (4.6, 5.0, 4.6), "knob")
    for k in range(26):                                          # the middle of the back
        a = k * 2.39996
        r = 5.6 * math.sqrt(k + 0.5)
        f.plate(c + RIGHT * r * math.cos(a) + N * r * math.sin(a) + U * (18.0 - 0.012 * r * r), W.unit(U + (RIGHT * math.cos(a) + N * math.sin(a)) * r * 0.02), RIGHT, (8.4, 3.6, 8.4), "star")
    f.plate(c + at(9.0, 23.0, 7.0), U, RIGHT, (7.0, 5.0, 7.0), "knob")

    def mussel(m0, d, o, L, gape):                               # two long valves, pointed at the hinge
        w = W.unit(np.cross(d, o))
        for g in (-1.0, 1.0):
            v = W.unit(d + w * gape * g)
            ww = W.unit(w - v * float(w @ v))
            for i in range(9):
                q = (i + 0.5) / 9
                hh = L * 0.25 * math.sin(math.pi * (0.10 + 0.74 * q)) ** 0.8
                for j in range(5):
                    t_ = -1.0 + 0.5 * j
                    f.plate(m0 + v * L * (q - 0.5) + o * hh * t_ + ww * g * L * 0.13 * math.sqrt(max(0.04, 1.0 - 0.9 * t_ * t_)) * math.sin(math.pi * (0.12 + 0.76 * q)), W.unit(ww * g + o * 0.8 * t_), v, (hh * 0.47, 3.0, L / 9 * 0.94), "mussel")
    mussel(at(0.0, -10.0, 92.0), RIGHT, U, 92.0, 0.16)
    mussel(at(-88.0, -26.0, 40.0), W.unit(at(0.5, 0.3, 0.8)), U, 54.0, 0.0)
    mussel(at(104.0, -26.0, 34.0), W.unit(at(-0.5, 0.3, 0.8)), U, 54.0, 0.0)
    mussel(at(92.0, -26.0, -60.0), W.unit(at(0.7, 0.2, 0.4)), U, 50.0, 0.0)
    for k in range(66):                                          # the rock, dark where the star lies
        a = k * 2.39996
        r = 17.0 * math.sqrt(k + 0.5)
        if r < 104.0 and k % 3:
            continue
        x, z = math.cos(a) * r * 1.05, 14.0 + math.sin(a) * r * 0.86
        f.plate(at(x, -46.0 + 5.0 * math.sin(k * 1.9), z), W.unit(U + RIGHT * 0.25 * math.sin(k * 1.3)), W.unit(RIGHT * math.cos(k) + N * math.sin(k)), (13.0, 6.0, 15.0), "rock")
    lit(f, clear=24.0, far=160.0)
    return f.finish(38.0, heart=ROOM)


def gorilla_silver():
    """A silverback gorilla on his knuckles: a huge pointed head on no neck, a heavy brow over a flat nose, very long thick arms down to folded fists, shoulders far higher than the hips, short bent legs, and the saddle of his back marked off from the rest."""
    f = Figure()
    foot = -122.0
    way = [P(-78.0, -44.0), P(-66.0, -30.0), P(-30.0, -4.0), P(10.0, 24.0), P(40.0, 36.0)]

    def saddle(p):                                               # a dark line round the silver of the back
        x, y = float(p @ RIGHT), float(p @ UP)
        return (abs(x + 4.0 - 0.3 * y) < 3.4 or abs(y - 0.55 * x - 2.0) < 3.0 and x < -4.0) and y > 0.55 * x - 6.0
    body(f, way, [18.0, 31.0, 40.0, 48.0, 32.0], [17.0, 28.0, 36.0, 42.0, 30.0], 19, 25, "gorilla", thick=3.8, skip=saddle)
    h = P(62.0, 50.0, 6.0)
    d = W.unit(P(0.86, -0.10) + NEAR * 0.50)
    w = W.unit(np.cross(UP, d))
    o = W.unit(np.cross(d, w))
    for i in range(13):                                          # the head: a cone with a crest, wide at the jaw
        q = (i + 0.5) / 13
        y = -24.0 + 58.0 * q
        r = float(np.interp(q, [0, 0.25, 0.5, 0.8, 1.0], [23.0, 29.0, 26.0, 16.0, 6.0]))
        m = max(6, int(math.tau * r / 7.4))
        for k in range(m):
            a = math.tau * (k + 0.5 * (i % 2)) / m
            u = d * math.cos(a) + w * math.sin(a)
            p = h + o * y - d * (6.0 * q) + u * r
            if math.cos(a) > 0.45 and -4.0 < y < 9.0 and 4.0 < abs(float((p - h) @ w)) < 15.0:
                continue                                         # the eyes, deep
            f.plate(p, W.unit(u + o * (0.75 * q)), W.unit(o - u * 0.75 * q), (math.tau * r / m * 0.94, 3.4, 5.0), "head")
    for k in range(9):                                           # the brow, a shelf
        z = -18.0 + 4.5 * k
        f.plate(h + d * (24.0 - 0.018 * z * z) + w * z + o * 12.0, W.unit(d + o * 0.6), w, (7.0, 7.0, 4.6), "brow")
    shell(f, h + d * 27.0 - o * 11.0, d, w, o, 13.0, 15.0, 12.0, 6, 15, "muzzle", thick=3.0, skip=lambda p: abs(float((p - h) @ o) + 16.0) < 1.2)
    for g in (-1.0, 1.0):
        for k in range(5):
            a = math.tau * k / 5
            f.plate(h + d * 40.0 + w * (5.0 * g + 3.4 * math.cos(a)) + o * (-5.0 + 3.0 * math.sin(a)), d, w, (3.4, 3.0, 3.4), "nose")
        for k in range(4):
            a = math.pi * k / 3
            f.plate(h - d * 4.0 + w * 25.0 * g + o * (2.0 + 5.0 * math.sin(a)) - d * 5.0 * math.cos(a), w * g, o, (4.4, 3.0, 4.6), "ear")
        sh = P(26.0 + 5.0 * g, 24.0, 37.0 * g)                       # arm
        el = P(34.0 + 14.0 * g, -40.0, 50.0 * g)
        fs = P(40.0 + 20.0 * g, foot + 13.0, 42.0 * g)
        hose(f, [sh, el, fs], 23.0, 13.0, 21, "arm", around=13)
        shell(f, fs + RIGHT * 4.0 - UP * 4.0, RIGHT, UP, NEAR, 14.0, 10.0, 14.0, 6, 13, "fist", thick=3.4)
        hp = P(-62.0 - 5.0 * g, -48.0, 24.0 * g)                    # leg
        kn = P(-46.0 - 8.0 * g, -80.0, 38.0 * g)
        ft = P(-64.0 - 8.0 * g, foot + 9.0, 34.0 * g)
        hose(f, [hp, kn, ft], 22.0, 12.0, 12, "leg", around=12)
        for v in (-0.5, -0.15, 0.2):
            string(f, [ft - UP * 3.0, ft - UP * 5.0 + W.unit(RIGHT + NEAR * v * g) * 27.0], [7.0, 5.4], 0.8, "leg", step=7.0)
    for k in range(80):
        a = k * 2.39996
        r = 15.2 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.08, math.sin(a) * r * 0.74
        f.plate(P(x - 4.0, foot - 4.0 + 3.0 * math.sin(x * 0.05), z), W.unit(UP + RIGHT * 0.15 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (10.0, 4.0, 15.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "BelugaRing": (beluga_ring, "rippled sand, a smooth round-browed thing smiling over it, and in front of its lips a perfect ring with small ones rising",
        "It made that itself, and is pleased. Each element is its own plant."),
    "StarMussel": (star_mussel, "a rock with shut shells on it, and over one shell just parted a studded star with five gripping arms",
        "All it has to do is not get tired. Each element is its own plant."),
    "GorillaSilver": (gorilla_silver, "a clearing, and in it a mountain of shoulders on two long arms and two fists, with a peaked head and a marked-off back",
        "He would rather have celery. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
