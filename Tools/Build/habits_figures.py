#!/usr/bin/env python3
"""Habits: a raccoon washing its supper, a gorilla sitting in the nettles, and a pufferfish at its ring of sand."""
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


def raccoon_wash():
    """A raccoon at the edge of a stream, washing a crab apple: hunched on its haunches, both hands in ringed water, a pointed face with the black mask cut through it, and a fat tail in rings behind."""
    f = Figure()
    for i, r in enumerate((16.0, 36.0, 56.0, 76.0)):               # the water
        m = max(6, int(TAU * r * 0.85 / 18.0))
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            v = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.62
            f.plate(P(-64.0, -100.0) + v * r, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.62 * math.cos(a)), (5.6, 3.4, 15.0), "water")
    for k in range(30):                                          # the bank, in round stones
        a = k * 2.39996
        d = 11.6 * math.sqrt(k + 0.5)
        x, z = 62.0 + 1.25 * d * math.cos(a), 0.8 * d * math.sin(a)
        f.plate(P(x, -98.0 + 3.0 * math.sin(k * 1.9), z), W.unit(UP + P(0.2 * math.sin(k), 0.0, 0.2 * math.cos(k))), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (16.0, 9.0, 18.0), "bank")
    body(f, [P(94.0, -64.0), P(80.0, -50.0), P(54.0, -34.0), P(26.0, -28.0), P(4.0, -32.0), P(-8.0, -36.0)], [15.0, 32.0, 40.0, 33.0, 23.0, 17.0], [14.0, 28.0, 34.0, 28.0, 20.0, 16.0], 21, 19, "body")
    h = P(-22.0, -34.0)
    d = W.unit(P(-0.88, -0.48))
    o = W.unit(P(-0.48, 0.88))

    def mask(p):
        u, v = float((p - h) @ d), float((p - h) @ o)
        return abs(u - 9.0 + 0.25 * v) < 9.0 and -9.0 < v < 15.0
    shell(f, h, d, o, NEAR, 29.0, 27.0, 28.0, 12, 23, "head", thick=2.8, skip=mask)
    for e in (-1.0, 1.0):
        b = h - d * 9.0 + o * 21.0 + NEAR * e * 18.0
        v = W.unit(o - d * 0.35 + NEAR * 0.55 * e)
        for i, wide in enumerate((19.0, 14.0)):
            f.plate(b + v * (4.0 + 6.4 * i), W.unit(NEAR + d * 0.5), W.unit(v), (wide, 4.0, 6.2), "ear")
    for i in range(4):                                           # the snout, drawn to a point
        q = (i + 0.5) / 4
        r = 12.6 - 6.0 * q
        for k in range(8):
            a = TAU * k / 8
            v = o * math.cos(a) + NEAR * math.sin(a)
            f.plate(h + d * (25.0 + 15.0 * q) - o * 4.0 + v * r * 0.9, W.unit(v + d * 0.3), d, (TAU * r / 8 * 0.84, 2.8, 4.0), "snout")
    shell(f, h + d * 44.0 - o * 3.0, d, o, NEAR, 5.4, 5.4, 5.4, 3, 7, "nose", thick=2.6)
    for e in (-1.0, 1.0):                                        # arms down into the water, fingers round the apple
        string(f, [P(2.0, -50.0, 15.0 * e), P(-20.0, -78.0, 19.0 * e), P(-48.0, -90.0, 13.0 * e)], [15.0, 11.0, 8.0], 0.95, "arm", step=8.0)
        for g in range(4):
            v = W.unit(P(-0.85, 0.30 * (g - 1.5), -0.35 * e))
            f.plate(P(-54.0, -90.0 + 3.6 * (g - 1.5), 13.0 * e) + v * 7.0, NEAR, v, (3.0, 4.0, 12.0), "hand")
        for g in range(5):
            f.plate(P(78.0 - 9.0 * g, -90.0, 27.0 * e), UP, RIGHT, (15.0 - 1.4 * g, 6.0, 8.0), "foot")
    shell(f, P(-66.0, -88.0), RIGHT, UP, NEAR, 9.6, 9.6, 9.6, 5, 10, "apple", thick=2.8)
    tw = [P(100.0, -62.0), P(120.0, -52.0), P(130.0, -26.0), P(124.0, 6.0), P(108.0, 34.0)]
    for i in range(20):                                          # the tail: fat rings and thin ones, no gap between
        q = (i + 0.5) / 20 * 4
        j = min(3, int(q))
        p, u = tw[j] + (tw[j + 1] - tw[j]) * (q - j), W.unit(tw[j + 1] - tw[j])
        thin = i % 4 > 1
        r = 19.0 * math.sin(math.pi * (0.24 + 0.62 * i / 19)) ** 0.7 * (0.52 if thin else 1.0)
        s = W.unit(np.cross(NEAR, u))
        n = 6 if thin else 11
        for k in range(n):
            a = TAU * (k + 0.5 * (i % 2)) / n
            v = s * math.cos(a) + NEAR * math.sin(a)
            f.plate(p + v * r, v, u, (TAU * r / n * 0.86, 3.6, 6.2), "tail")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def gorilla_sit():
    """A silverback sitting in the nettles, side on: a great wedge of a back, the high crest of the skull, brow like a shelf, one fist knuckled on the ground, and the other hand bringing a stem to its mouth."""
    f = Figure()
    body(f, [P(66.0, -84.0), P(64.0, -58.0), P(54.0, -24.0), P(34.0, 10.0), P(14.0, 28.0)], [38.0, 46.0, 45.0, 38.0, 24.0], [34.0, 42.0, 44.0, 42.0, 27.0], 17, 23, "body", thick=4.4,
         skip=lambda p: float(p @ RIGHT) > 74.0 and abs(float(p @ UP) + 32.0) < 3.4)
    h = P(-8.0, 44.0)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 14.0, float((p - h) @ UP) - 1.0) < 5.0
    shell(f, h, RIGHT, UP, NEAR, 27.0, 25.0, 22.0, 10, 18, "head", thick=3.4, skip=eye)
    for i in range(5):                                           # the crest
        q = (i + 0.5) / 5
        a = 0.62 + 1.30 * q
        v = P(math.cos(a), math.sin(a))
        for z in (-1.0, 1.0):
            f.plate(h + v * (31.0 + 5.0 * math.sin(math.pi * q)) + NEAR * 5.0 * z, W.unit(v + NEAR * 0.5 * z), W.unit(np.cross(NEAR, v)), (10.0, 10.0, 8.0), "crest")
    for k in range(5):                                           # the brow and the muzzle
        z = 7.4 * (k - 2)
        f.plate(h + P(-27.0 + 0.03 * z * z, 9.0, z), W.unit(P(-1.0, 0.25)), NEAR, (6.4, 7.0, 7.0), "brow")
    m0 = h + P(-25.0, -13.0)
    shell(f, m0, RIGHT, UP, NEAR, 16.0, 13.0, 16.0, 7, 13, "muzzle", thick=3.0, skip=lambda p: abs(float((p - m0) @ UP) + 3.0) < 1.8 and float((p - m0) @ RIGHT) < 2.0)
    for e in (-1.0, 1.0):
        f.plate(h + P(5.0, 3.0, 23.0 * e), W.unit(NEAR * e - RIGHT * 0.2), UP, (8.0, 3.6, 10.0), "ear")
        f.plate(m0 + P(-13.0, 8.0, 4.4 * e), W.unit(P(-1.0, 0.6)), UP, (6.0, 4.0, 5.0), "muzzle")
    hose(f, [P(22.0, 12.0, 40.0), P(2.0, -28.0, 52.0), P(-10.0, -62.0, 50.0), P(-24.0, -96.0, 46.0)], 21.0, 13.0, 15, "arm", around=10)      # the near arm, straight down
    for g in range(4):
        f.plate(P(-32.0, -104.0, 46.0 + 7.4 * (g - 1.5)), W.unit(P(-0.7, 0.7)), W.unit(P(0.7, 0.7)), (6.6, 7.0, 12.0), "hand")
    hose(f, [P(10.0, 14.0, -38.0), P(-34.0, -30.0, -44.0), P(-66.0, -10.0, -26.0), P(-70.0, 22.0, -10.0)], 20.0, 11.0, 16, "arm", around=9)      # the far arm, up to the mouth
    for g in range(4):
        f.plate(P(-70.0 + 1.0 * g, 26.0 + 6.4 * (g - 1.5) + 4.0, 0.0), UP, NEAR, (7.0, 5.4, 16.0), "hand")
    stem = [P(-90.0, -34.0, 2.0), P(-76.0, 4.0, 2.0), P(-66.0, 34.0, 2.0), P(-60.0, 66.0, 2.0)]
    string(f, stem, [5.0, 5.0, 4.6, 4.0], 0.95, "stem", step=9.0)
    for y, e, L in ((-24.0, -1.0, 26.0), (-12.0, 1.0, 20.0), (58.0, -1.0, 28.0), (64.0, 1.0, 26.0), (72.0, -1.0, 18.0)):
        v = W.unit(P(0.9 * e, 0.45))
        x = -88.0 + 0.30 * (y + 34.0)
        for g in range(3):
            f.plate(P(x, y, 2.0) + v * (5.0 + L * (g + 0.5) / 3), NEAR, v, ((9.0, 12.0, 6.0)[g], 3.0, L / 3 * 0.94), "leaf")
    hose(f, [P(52.0, -80.0, 36.0), P(16.0, -72.0, 48.0), P(8.0, -100.0, 44.0)], 21.0, 13.0, 9, "leg", around=9)
    for g in range(5):
        f.plate(P(0.0 - 7.4 * g, -106.0, 43.0), UP, RIGHT, (17.0 - 1.4 * g, 6.0, 6.6), "leg")
    for k in range(44):                                          # the ground
        a = k * 2.39996
        d = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(20.0, -114.0) + RIGHT * math.cos(a) * d * 1.1 + NEAR * math.sin(a) * d * 0.72, UP, RIGHT, (20.0, 5.0, 18.0), "ground")
    for x, z, tall in ((-96.0, 26.0, 60.0), (-74.0, -44.0, 92.0), (-40.0, -56.0, 78.0), (112.0, 30.0, 66.0), (118.0, -14.0, 96.0), (98.0, -46.0, 110.0), (60.0, 62.0, 42.0)):     # nettles
        string(f, [P(x, -110.0, z), P(x + 3.0, -110.0 + tall, z)], [4.6, 3.4], 0.95, "stem", step=10.0)
        for i in range(int(tall / 16.0)):
            y = -98.0 + 16.0 * i
            for e in (-1.0, 1.0):
                v = W.unit(P(0.85 * e, 0.40, 0.4 * (1 if i % 2 else -1)))
                for g in range(2):
                    f.plate(P(x, y, z) + v * (7.0 + 8.0 * g), W.unit(np.cross(v, np.cross(UP, v))), v, (10.0 - 4.0 * g, 3.0, 8.0), "leaf")
    lit(f, far=120.0)
    return f.finish(38.0, heart=ROOM)


def puffer_ring():
    """The pufferfish's ring: a great wheel ploughed in the sand of the sea bed, two banks of ridges like the rays of a sun round a smooth middle, and the small fish that made it still working at the edge."""
    f = Figure()
    c = P(0.0, -44.0)
    up = W.unit(UP * 0.86 + NEAR * 0.51)                            # tipped up to be looked at
    x = RIGHT
    y = W.unit(np.cross(up, x))
    y = y if y @ UP > 0 else -y

    def polar(r, a, h):
        return c + (x * math.cos(a) + y * math.sin(a)) * r + up * h
    n = 26
    for k in range(n):                                           # the rays: a ridge in the inner bank and one in the outer
        a = TAU * k / n
        d = x * math.cos(a) + y * math.sin(a)
        s = np.cross(up, d)
        for r0, r1, m, high in ((52.0, 80.0, 3, 9.0), (88.0, 124.0, 4, 13.0)):
            for i in range(m):
                q = (i + 0.5) / m
                r = r0 + (r1 - r0) * q
                w = TAU * r / n * 0.40
                H = high * math.sin(math.pi * (0.15 + 0.70 * q))
                for e in (-1.0, 1.0):                            # both sides of the ridge, like a roof
                    f.plate(polar(r, a, H * 0.5) + s * e * w * 0.50, W.unit(up * w + s * e * H), d, (math.hypot(w, H) * 0.80, 3.4, (r1 - r0) / m * 0.93), "ridge")
    for i, r in enumerate((10.0, 23.0, 36.0)):                     # the smooth middle, finely lined
        m = int(TAU * r / 12.0)
        for k in range(m):
            a = TAU * (k + 0.5 * (i % 2)) / m
            f.plate(polar(r, a, -3.0), up, x * math.cos(a) + y * math.sin(a), (TAU * r / m * 0.86, 3.4, 11.4), "middle")
    m = 46
    for k in range(m):                                           # the low outside lip
        a = TAU * k / m
        f.plate(polar(133.0, a, -2.0), up, x * math.cos(a) + y * math.sin(a), (16.4, 4.0, 9.0), "lip")
    b = P(20.0, 78.0, 10.0)                                       # the fish, side on, nose down to its work
    fwd = W.unit(P(-0.94, -0.26))
    o = W.unit(P(-0.26, 0.94))
    tail = b - fwd * 58.0
    e0 = b + fwd * 25.0 + o * 11.0
    body(f, [tail, b - fwd * 40.0, b - fwd * 20.0, b, b + fwd * 20.0, b + fwd * 36.0, b + fwd * 44.0], [6.0, 13.0, 29.0, 36.0, 32.0, 19.0, 10.0], [5.0, 10.0, 24.0, 30.0, 27.0, 17.0, 9.0], 19, 21, "fish", thick=3.2,
         skip=lambda p: math.hypot(float((p - e0) @ fwd), float((p - e0) @ o)) < 9.6)
    for k in range(10):                                          # the round mouth
        a = TAU * k / 10
        v = o * math.cos(a) + NEAR * math.sin(a)
        f.plate(b + fwd * 50.0 + v * 7.4, fwd, v, (4.0, 4.6, 6.0), "fish")
    shell(f, e0 + NEAR * 9.0, fwd, o, NEAR, 4.4, 4.4, 3.4, 3, 7, "eye", thick=2.2)
    for g in range(6):                                           # the tail fan
        v = W.unit(-fwd + o * 0.26 * (g - 2.5))
        for i in range(3):
            f.plate(tail + v * (6.0 + 9.0 * i), NEAR, v, (4.6 + 2.2 * i, 3.4, 8.6), "fin")
    for e in (-1.0, 1.0):                                        # fins above and below, far back
        for g in range(4):
            v = W.unit(-fwd * (1.1 - 0.2 * g) + o * e)
            f.plate(b - fwd * (38.0 - 5.0 * g) + o * e * (15.0 + 3.6 * g) + v * 9.0, NEAR, v, (5.6, 3.4, 18.0), "fin")
    for g in range(5):                                           # the near side fin, fanning the sand
        v = W.unit(-fwd * 0.9 + o * 0.34 * (g - 2.6) + NEAR * 0.35)
        f.plate(b + fwd * 6.0 + NEAR * 31.0 + v * 12.0, W.unit(NEAR + fwd * 0.3), v, (5.4, 3.4, 20.0), "fin")
    for k in range(14):                                          # sand it has just thrown up
        f.plate(P(-54.0 + 15.0 * (k % 7) + 5.0 * (k // 7), 26.0 - 12.0 * (k // 7) + 7.0 * math.sin(k * 2.1), 14.0 * math.cos(k * 1.7)), UP, NEAR, (5.0, 5.0, 5.0), "sand")
    for i in range(5):                                           # prickles
        for k in range(12):
            a = TAU * (k + 0.5 * (i % 2)) / 12
            x0 = -26.0 + 13.0 * i
            R = 36.0 * math.sqrt(max(0.0, 1.0 - ((x0 + 2.0) / 52.0) ** 2))
            v = o * math.cos(a) + NEAR * 0.84 * math.sin(a)
            c0 = b + fwd * x0 + v * (R + 6.0)
            if math.hypot(float((c0 - e0) @ fwd), float((c0 - e0) @ o)) < 13.0:
                continue
            if x0 > 20.0:
                continue
            f.plate(c0, W.unit(np.cross(fwd, v)), W.unit(v), (3.0, 3.0, 9.0), "prickle")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "RaccoonWash": (raccoon_wash, "a stony bank and ringed water, and a masked animal with a fat ringed tail washing something round in both hands",
        "Clean enough. One more rinse. Each element is its own plant."),
    "GorillaSit": (gorilla_sit, "tall nettles, and sitting among them a great high-crowned animal on one fist, a leafy stem at its mouth",
        "It has seen you. It is eating. Each element is its own plant."),
    "PufferRing": (puffer_ring, "a wheel of ridges ploughed in sand like the rays of a sun, and one small round fish still at work on it",
        "Nine days, with its fins. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
