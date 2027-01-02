#!/usr/bin/env python3
"""Plain to see and not: a baboon with her baby aboard, a fire salamander from above, and a stick insect on a rose stem."""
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


def baboon_ride():
    """A baboon walking with her baby riding on her back: a long square dog's muzzle, a mane over the shoulders, a back that slopes to the rump, four long straight legs, a tail that goes up and then hangs down like a broken stick, and a small one sitting upright on her back."""
    f = Figure()
    foot = -126.0
    body(f, [P(-74.0, -6.0), P(-62.0, 0.0), P(-24.0, 4.0), P(18.0, 14.0), P(40.0, 24.0)], [13.0, 26.0, 27.0, 33.0, 22.0], [12.0, 22.0, 22.0, 26.0, 18.0], 16, 21, "baboon", thick=3.4)
    for k in range(44):                                          # the mane
        q = (k * 0.618034) % 1.0
        b = -0.2 + 1.9 * ((k * 0.381966 * 2.7) % 1.0)
        g = 1.0 if k % 2 else -1.0
        u = UP * math.sin(b) + NEAR * g * math.cos(b)
        s0 = P(2.0 + 40.0 * q, 13.0 + 8.0 * q) + UP * 31.0 * math.sin(b) + NEAR * g * 25.0 * math.cos(b)
        string(f, [s0, s0 + u * 7.0 - RIGHT * 9.0 - UP * 2.0, s0 + u * 7.0 - RIGHT * 19.0 - UP * 10.0], [6.0, 5.0, 2.6], 0.45, "mane", step=8.0)
    hose(f, [P(34.0, 24.0), P(56.0, 42.0)], 19.0, 15.0, 5, "baboon", around=13)
    h = P(68.0, 52.0)
    d = W.unit(P(0.93, -0.34))
    o = W.unit(P(0.34, 0.93))
    shell(f, h, d, o, NEAR, 19.0, 18.0, 16.0, 11, 17, "head", thick=3.0, skip=lambda p: math.hypot(float((p - h) @ d) - 10.0, float((p - h) @ o) - 6.0) < 3.8)
    for i in range(8):                                           # the muzzle: long, square, blunt
        q = (i + 0.5) / 8
        for k in range(12):
            b = math.tau * (k + 0.5) / 12
            y, z = math.sin(b), math.cos(b)
            r = 11.4 - 1.6 * q
            u = o * r * np.sign(y) * abs(y) ** 0.6 + NEAR * r * 0.9 * np.sign(z) * abs(z) ** 0.6
            if -5.4 < float(u @ o) < -1.6 and q > 0.5:
                continue
            f.plate(h + d * (13.0 + 35.0 * q) - o * 5.0 + u, W.unit(o * y + NEAR * z), d, (math.tau * r / 12 * 0.98, 3.0, 4.1), "muzzle")
    for k in range(5):
        a = math.tau * k / 5
        f.plate(h + d * 49.0 - o * 3.0 + (o * math.sin(a) + NEAR * math.cos(a)) * 5.4, d, o, (6.0, 3.0, 6.0), "muzzle")
    for g in (-1.0, 1.0):
        for k in range(5):                                       # ears
            a = math.pi * k / 4
            f.plate(h - d * 5.0 + o * (4.0 + 6.0 * math.sin(a)) + NEAR * 17.0 * g - d * 6.0 * math.cos(a), NEAR * g, W.unit(o * math.cos(a) + d * math.sin(a)), (4.4, 3.0, 5.4), "ear")
        for x, step, hind in ((26.0, 17.0 * g, 0), (-56.0, -17.0 * g, 1)):
            z = 14.0 * g
            pts = [P(x, 0.0, z), P(x + step * 0.4 + (9.0 if hind else -4.0), -48.0, z), P(x + step + (-7.0 if hind else 0.0), foot + 12.0, z)]
            hose(f, pts, 15.0 if hind else 12.0, 6.0, 17, "leg", around=9)
            ft = P(x + step + (-5.0 if hind else 2.0), foot + 5.0, z)
            for v in (-1.0, 0.0, 1.0):
                string(f, [ft, ft + RIGHT * 19.0 + NEAR * 5.0 * v], [6.0, 5.0], 0.8, "foot", step=6.0)
    hose(f, [P(-76.0, 8.0), P(-94.0, 32.0), P(-108.0, 38.0), P(-118.0, 20.0), P(-124.0, -36.0), P(-122.0, -56.0)], 6.0, 4.4, 24, "tail", around=7)
    b0 = P(-34.0, 42.0)                                          # the baby, upright like a jockey
    shell(f, b0 + UP * 8.0, UP, RIGHT, NEAR, 20.0, 13.0, 12.0, 10, 13, "baby", thick=2.8)
    hb = b0 + UP * 36.0 + RIGHT * 6.0
    shell(f, hb, RIGHT, UP, NEAR, 12.0, 12.4, 11.0, 8, 13, "baby", thick=2.8, skip=lambda p: math.hypot(float((p - hb) @ RIGHT) - 6.0, float((p - hb) @ UP) - 3.0) < 3.0)
    hose(f, [hb + RIGHT * 9.0 - UP * 4.0, hb + RIGHT * 21.0 - UP * 7.0], 6.4, 4.6, 4, "baby", around=8)
    for g in (-1.0, 1.0):
        for k in range(4):
            a = math.pi * k / 3
            f.plate(hb - RIGHT * 2.0 + UP * (3.0 + 5.0 * math.sin(a)) + NEAR * 12.4 * g - RIGHT * 5.0 * math.cos(a), NEAR * g, UP, (4.6, 2.8, 4.6), "ear")
        hose(f, [b0 + UP * 18.0 + NEAR * 9.0 * g, b0 + RIGHT * 17.0 + UP * 8.0 + NEAR * 13.0 * g, b0 + RIGHT * 27.0 - UP * 5.0 + NEAR * 10.0 * g], 5.4, 3.6, 6, "baby", around=7)
        hose(f, [b0 + NEAR * 10.0 * g, b0 + RIGHT * 14.0 - UP * 7.0 + NEAR * 20.0 * g, b0 + RIGHT * 6.0 - UP * 26.0 + NEAR * 25.0 * g], 6.4, 4.0, 6, "baby", around=7)
    string(f, [b0 - RIGHT * 11.0 - UP * 6.0, b0 - RIGHT * 28.0 + UP * 9.0, b0 - RIGHT * 37.0 + UP * 1.0, b0 - RIGHT * 40.0 - UP * 16.0], [4.4, 4.0, 3.6, 3.0], 0.9, "baby", step=6.0)
    for k in range(80):
        a = k * 2.39996
        r = 15.2 * math.sqrt(k + 0.5)
        x, z = math.cos(a) * r * 1.12, math.sin(a) * r * 0.70
        f.plate(P(x - 8.0, foot - 4.0 + 3.0 * math.sin(x * 0.05), z), W.unit(UP + RIGHT * 0.12 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.0, 15.0), "ground")
    lit(f, clear=24.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


P0 = P


def fire_salamander():
    """A fire salamander on wet leaves, seen from above: a stout shiny body in a slow S with a round tail, a broad flat head with two big eyes and bean-shaped glands behind them, four short legs with stubby toes, and bold blotches in two rows down the back."""
    f = Figure()
    ca, sa = math.cos(math.radians(66.0)), math.sin(math.radians(66.0))
    UP = P0(0.0, ca) + P0(0.0, 0.0, sa)                          # tipped to the eye
    NEAR = P0(0.0, -sa) + P0(0.0, 0.0, ca)
    P = lambda x, y=0.0, z=0.0: RIGHT * x + UP * y + NEAR * z
    way = [P(-150.0, -8.0, 38.0), P(-116.0, -6.0, 52.0), P(-76.0, -3.0, 40.0), P(-36.0, 0.0, 6.0), P(6.0, 2.0, -16.0), P(44.0, 2.0, -14.0), P(68.0, 4.0, -2.0)]
    rad = [3.4, 10.0, 17.0, 27.0, 31.0, 26.0, 19.0]
    n = 50
    for i in range(n):
        q = (i + 0.5) / n * 6
        j = min(int(q), 5)
        t_ = q - j
        a, b, c0, c1 = way[max(0, j - 1)], way[j], way[j + 1], way[min(6, j + 2)]
        p = 0.5 * (2 * b + (c0 - a) * t_ + (2 * a - 5 * b + 4 * c0 - c1) * t_ ** 2 + (3 * b - a - 3 * c0 + c1) * t_ ** 3)
        v = W.unit(0.5 * ((c0 - a) + 2 * (2 * a - 5 * b + 4 * c0 - c1) * t_ + 3 * (3 * b - a - 3 * c0 + c1) * t_ ** 2))
        w = W.unit(np.cross(UP, v))
        r = rad[j] * (1 - t_) + rad[j + 1] * t_
        m = max(9, int(math.tau * r / 6.6))
        for k in range(m):
            ang = math.tau * (k + 0.5) / m
            y, x = math.sin(ang), math.cos(ang)
            if y < -0.35:
                continue                                         # the belly is on the leaves
            s = i * 5.6
            if 0.20 < abs(x) < 0.74 and ((s + (15.0 if x > 0 else 0.0)) / 34.0) % 1.0 < 0.46:
                continue                                         # the blotches, two rows of them, out of step
            f.plate(p + w * r * x + UP * r * 0.74 * y, W.unit(w * x + UP * y * 1.3), v, (math.tau * r * 0.88 / m * 0.96, 3.2, 5.2), "skin")
    d = W.unit(way[6] - way[5])
    w = W.unit(np.cross(UP, d))
    h = way[6] + d * 20.0
    eyes = [h + d * 6.0 + w * 13.0 * g + UP * 10.0 for g in (-1.0, 1.0)]
    for i in range(9):                                           # head, flat and broad
        q = (i + 0.5) / 9
        wide = float(np.interp(q, [0, 0.3, 0.65, 1.0], [17.0, 24.0, 21.0, 9.0]))
        for k in range(13):
            x = -1.0 + 2.0 * k / 12
            pt = h + d * (-20.0 + 46.0 * q) + w * wide * x + UP * 11.0 * math.sqrt(max(0.0, 1.0 - x * x))
            if min(np.linalg.norm(pt - e) for e in eyes) < 7.0:
                continue
            f.plate(pt, W.unit(UP + w * 0.9 * x), d, (2.0 * wide / 12 * 0.96, 3.2, 4.8), "head")
    for e in eyes:
        shell(f, e + UP * 3.0, UP, d, w, 5.4, 5.4, 5.4, 3, 8, "eye", thick=2.8)
    for g in (-1.0, 1.0):
        for at, vx, sgn in ((way[5] - d * 2.0, 0.55, 1.0), (way[3], -0.45, -1.0)):
            side = w if sgn > 0 else W.unit(np.cross(UP, W.unit(way[4] - way[2])))
            fw = d if sgn > 0 else W.unit(way[4] - way[2])
            s0 = at + side * 19.0 * g
            el = s0 + side * 22.0 * g + fw * 20.0 * vx + UP * 3.0
            ft = el + side * 13.0 * g + fw * (20.0 if sgn > 0 else -16.0) - UP * 8.0
            hose(f, [s0, el, ft], 9.0, 6.4, 8, "leg", around=8)
            for k in range(4):
                a = math.radians(-48.0 + 32.0 * k)
                u = W.unit(W.unit(ft - el) * math.cos(a) + np.cross(UP, W.unit(ft - el)) * math.sin(a))
                string(f, [ft, ft + u * 17.0], [5.4, 4.6], 0.8, "toe", step=5.6)
    for k, (x, z) in enumerate(((-104.0, -36.0), (14.0, 66.0), (-60.0, 112.0), (18.0, -84.0), (-128.0, 102.0), (110.0, -84.0))):      # fallen leaves, none under the body or a foot: one would fill the blotches, the other is a bigger foot
        c = P(x, -20.0, z)
        b = k * 1.7
        v = RIGHT * math.cos(b) + NEAR * math.sin(b)
        e = RIGHT * -math.sin(b) + NEAR * math.cos(b)
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 34.0 * math.sin(math.pi * (0.10 + 0.82 * q))
            for g in (-1.0, 1.0):
                f.plate(c + v * (56.0 * q - 28.0) + e * wide * 0.26 * g, W.unit(UP + e * 0.4 * g), W.unit(v + e * 0.5 * g), (wide * 0.46, 2.6, 8.0), "leaf")
    lit(f, clear=20.0, far=140.0)
    return f.finish(38.0, heart=8.0)


def stick_insect():
    """A stick insect on a bramble stem: a body as thin and jointed as a twig, longer than the leaves, six long thin legs held out at angles, two feelers stretched forward, and the thorny stem with its toothed leaves."""
    f = Figure()
    stem = [P(-60.0, -146.0, -8.0), P(-46.0, -84.0, -6.0), P(-44.0, -20.0, -4.0), P(-62.0, 44.0, -4.0), P(-94.0, 100.0, -4.0)]
    hose(f, stem, 7.4, 4.4, 34, "stem", around=8)
    for k in range(13):                                          # thorns
        q = (k + 0.5) / 13 * 4
        j = min(int(q), 3)
        p = stem[j] * (1 - q + j) + stem[j + 1] * (q - j)
        g = 1.0 if k % 2 else -1.0
        u = W.unit(RIGHT * g + NEAR * 0.4 * math.sin(k * 2.0) - UP * 0.35)
        string(f, [p + u * 6.0, p + u * 17.0], [6.4, 2.6], 0.95, "thorn", step=5.6)
    for x, y, a, L in ((-46.0, -84.0, 2.7, 58.0), (-60.0, 38.0, 2.95, 52.0), (-94.0, 100.0, 2.1, 50.0), (-82.0, 78.0, 0.75, 58.0), (-48.0, -100.0, -0.25, 58.0)):
        r, v = P(x, y, -5.0), P(math.cos(a), math.sin(a))
        hose(f, [r, r + v * 22.0], 3.0, 2.4, 4, "stem", around=6)
        for t0, da, sz in ((22.0, 0.0, 1.0), (15.0, 1.15, 0.74), (15.0, -1.15, 0.74)):
            b = a + da
            u = P(math.cos(b), math.sin(b))
            e = W.unit(np.cross(NEAR, u))
            m = 6
            for i in range(m):
                q = (i + 0.5) / m
                wide = 34.0 * sz * math.sin(math.pi * (0.14 + 0.78 * q))
                for g in (-1.0, 1.0):
                    f.plate(r + v * t0 + u * (3.0 + (L - 14.0) * sz * q) + e * wide * 0.27 * g, W.unit(NEAR + e * 0.45 * g), W.unit(u + e * 0.55 * g), (wide * 0.44, 2.6, (L - 14.0) * sz / m * 0.98), "leaf")
    tail, hd = P(-20.0, -98.0, 16.0), P(66.0, 100.0, 18.0)          # the insect, leaning out from the stem like one more twig
    v = W.unit(hd - tail)
    w = W.unit(np.cross(NEAR, v))
    L = float(np.linalg.norm(hd - tail))
    knots = [0.0, 0.10, 0.20, 0.30, 0.40, 0.50, 0.60, 0.78, 0.93, 1.0]
    for a, b in zip(knots[:-1], knots[1:]):
        hose(f, [tail + v * L * (a + 0.006), tail + v * L * (b - 0.006)], 5.4, 5.0, max(2, int((b - a) * L / 6.4)), "insect", around=7)
        p = tail + v * L * b
        for k in range(8):                                       # a swollen joint
            t_ = math.tau * k / 8
            u = w * math.cos(t_) + NEAR * math.sin(t_)
            f.plate(p + u * 6.4, u, v, (4.8, 3.0, 4.6), "insect")
    shell(f, hd + v * 9.0, v, w, NEAR, 10.0, 7.0, 7.0, 6, 10, "head", thick=2.6)
    for g in (-1.0, 1.0):
        e = hd + v * 15.0 + w * 3.0 * g
        string(f, [e, e + v * 24.0 + w * 9.0 * g, e + v * 50.0 + w * 13.0 * g], [2.8, 2.6, 2.0], 0.95, "feeler", step=6.4)
        for q, out, fwd in ((0.93, 46.0, 38.0), (0.76, 58.0, 8.0), (0.60, 54.0, -40.0)):
            r = tail + v * L * q + w * 5.0 * g
            kn = r + w * out * 0.86 * g + v * fwd + NEAR * 14.0
            ft = kn + w * out * 0.30 * g + v * (fwd * 0.9 - 26.0) - NEAR * 16.0
            string(f, [r, kn], [4.8, 4.4], 0.95, "leg", step=6.4)
            string(f, [kn, ft], [3.8, 3.0], 0.95, "leg", step=6.4)
            string(f, [ft, ft + W.unit(ft - kn) * 9.0 + w * 7.0 * g], [3.4, 2.6], 0.95, "leg", step=5.6)
    lit(f, clear=22.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "BaboonRide": (baboon_ride, "dry ground, and a long-muzzled thing walking over it with a broken-looking tail and a small one sitting on its back",
        "The view is better from the second row. Each element is its own plant."),
    "FireSalamander": (fire_salamander, "fallen leaves, and across them a stout slow curve with a broad flat head and two rows of blotches down its back",
        "People said it was born in the log fire. Each element is its own plant."),
    "StickInsect": (stick_insect, "a thorny stem with toothed leaves, and leaning from it one twig that has six legs",
        "There is nobody here. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
