#!/usr/bin/env python3
"""Fathers and others: a cassowary with its chicks, a grasshopper on a bent stem, and a hoopoe with its crest up."""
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


def cassowary_chicks():
    """A cassowary walking with its chicks: a hunched haystack of long hanging feathers on two thick bare legs, a bare neck with two wattles, a tall blade of a helmet on its head, dagger toes, and three small striped young at its feet."""
    f = Figure()
    foot = -134.0
    c = P(-62.0, 6.0)
    d = W.unit(P(0.94, 0.10))
    o = W.unit(P(-0.10, 0.94))
    for i in range(15):                                          # a hanging coat: hairs laid down and back, in rows
        a = math.pi * (i + 0.5) / 15
        r = math.sin(a) ** 0.8
        n = max(5, int(round(29 * r)))
        for k in range(n):
            b = math.tau * (k + 0.5 * (i % 2)) / n
            u = o * math.cos(b) * 42.0 + NEAR * math.sin(b) * 38.0
            p = c + d * math.cos(a) * 66.0 + u * r
            nn = W.unit(d * math.cos(a) / 66.0 + o * math.cos(b) * r / 42.0 + NEAR * math.sin(b) * r / 38.0)
            back = W.unit(-d * 0.7 - UP * 0.75 + nn * 0.30)
            f.plate(p, W.unit(nn - back * float(nn @ back)), back, (7.0, 3.2, 19.0), "feather")
    neck = [P(-20.0, 40.0), P(-2.0, 62.0), P(0.0, 90.0), P(12.0, 110.0)]
    hose(f, neck, 16.0, 8.0, 14, "neck", around=9)
    h = P(20.0, 116.0)
    hd = W.unit(P(0.97, -0.14))
    ho = W.unit(P(0.14, 0.97))
    shell(f, h, hd, ho, NEAR, 18.0, 12.0, 11.0, 10, 15, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ hd) - 4.0, float((p - h) @ ho) - 2.0) < 3.6)
    for g in (1.0, -1.0):                     # bill
        string(f, [h + hd * 15.0 + ho * 2.0 * g, h + hd * 38.0 - ho * (3.0 - 1.6 * g)], [8.0, 4.0], 0.6, "bill", step=6.0)
    for i in range(7):                                           # the helmet: a tall blade, leaning back
        q = (i + 0.5) / 7
        wide = 34.0 * (1.0 - q ** 2.2) ** 0.7 + 3.0
        m = max(1, int(round(wide / 9.0)))
        for j in range(m):
            for z in (-3.0, 3.0):
                f.plate(h + ho * (10.0 + 36.0 * q) + hd * (wide * ((j + 0.5) / m - 0.5) - 6.0 * q) + NEAR * z, NEAR * (1.0 if z > 0 else -1.0), UP, (wide / m * 0.92, 3.4, 6.0), "helmet")
    for g in (-1.0, 1.0):                                        # wattles
        string(f, [P(12.0, 92.0, 5.0 * g), P(16.0, 76.0, 8.0 * g), P(14.0, 58.0, 9.0 * g)], [5.0, 7.0, 9.0], 0.7, "wattle", step=7.0)
    for g, x, fx in ((1.0, -46.0, 24.0), (-1.0, -66.0, -34.0)):     # legs, in mid stride
        kn = P(x - 13.0 + fx * 0.2, -66.0, 14.0 * g)
        hose(f, [P(x, -30.0, 15.0 * g), kn, P(x + fx, foot + 9.0, 14.0 * g)], 14.0, 7.4, 12, "leg", around=9)
        for a, L in ((-0.5, 25.0), (0.0, 34.0), (0.5, 27.0)):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a))
            t0 = P(x + fx, foot + 5.0, 14.0 * g)
            string(f, [t0, t0 + v * L * 0.65, t0 + v * L - UP * 2.0], [8.4, 7.0, 3.6], 0.95, "leg", step=7.0)

    def chick(x, z, s, look):
        b = P(x, foot + 25.0 * s, z)
        v = W.unit(P(look, 0.18))
        w = W.unit(np.cross(NEAR, v))
        w = w if w @ UP > 0 else -w
        shell(f, b, v, w, NEAR, 20.0 * s, 13.0 * s, 12.0 * s, 9, 15, "chick", thick=2.6, skip=lambda p: abs(abs(float((p - b) @ w)) - 5.0 * s) < 1.8 * s and abs(float((p - b) @ NEAR)) > 4.0)
        hh = b + v * 19.0 * s + UP * 17.0 * s
        string(f, [b + v * 14.0 * s + UP * 5.0, hh], [9.0 * s, 7.0 * s], 0.95, "chick", step=6.0)
        shell(f, hh + UP * 4.0 * s, RIGHT * look, UP, NEAR, 8.4 * s, 7.0 * s, 6.4 * s, 5, 9, "chick", thick=2.4)
        string(f, [hh + UP * 3.0 * s + RIGHT * look * 7.0 * s, hh + UP * 1.0 * s + RIGHT * look * 16.0 * s], [4.0, 2.6], 0.95, "chick", step=5.0)
        for g in (-1.0, 1.0):
            string(f, [b + NEAR * 5.0 * s * g - UP * 10.0 * s, P(x + 4.0 * g * look, foot + 3.0, z + 5.0 * s * g)], [4.0, 3.6], 0.95, "chick", step=6.0)
            string(f, [P(x + 4.0 * g * look, foot + 3.0, z + 5.0 * s * g), P(x + 4.0 * g * look + 11.0 * look, foot + 3.0, z + 6.0 * s * g)], [4.0, 3.0], 0.95, "chick", step=6.0)
    chick(66.0, 26.0, 1.25, 1.0)
    chick(136.0, 10.0, 1.20, 1.0)
    chick(-128.0, 26.0, 1.20, 1.0)
    for k in range(86):                                          # leaf litter
        a = k * 2.39996
        r = 15.0 * math.sqrt(k + 0.5)
        f.plate(P(0.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.34 + NEAR * math.sin(a) * r * 0.62, W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.7)), W.unit(RIGHT * math.cos(k * 0.9) + NEAR * math.sin(k * 0.9)), (12.0, 4.4, 17.0), "ground")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def grasshopper_stem():
    """A grasshopper on a bent stem: side on, a blunt horse's face with short feelers, a saddle over its shoulders, long folded wings, a ringed belly, and one huge hind leg folded up in a high sharp knee above its back."""
    f = Figure()
    stem = [P(-150.0, -128.0), P(-96.0, -100.0), P(-30.0, -84.0), P(50.0, -84.0), P(120.0, -108.0), P(158.0, -146.0)]
    hose(f, stem, 6.4, 5.0, 38, "stem", around=7)
    d = W.unit(P(0.98, 0.16))
    o = W.unit(P(-0.16, 0.98))
    c = P(-22.0, -40.0)
    at = lambda x, y, z=0.0: c + d * x + o * y + NEAR * z
    st = [(-112.0, 0.0, 5.0, 4.0), (-88.0, 0.0, 10.0, 9.0), (-40.0, -1.0, 14.0, 13.0), (4.0, 0.0, 17.0, 16.0), (34.0, 3.0, 21.0, 18.0), (58.0, 5.0, 22.0, 18.0)]
    rows = 21
    for i in range(rows):
        q = i / (rows - 1) * (len(st) - 1)
        k = min(int(q), len(st) - 2)
        e = q - k
        x, y, h_, w = [a * (1 - e) + b * e for a, b in zip(st[k], st[k + 1])]
        n = max(7, int(round((h_ + w) * 0.50)))
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            f.plate(at(x, y + math.sin(b) * h_, math.cos(b) * w), W.unit(o * math.sin(b) / h_ + NEAR * math.cos(b) / w), d, (math.pi * (h_ + w) / n * 0.92, 3.2, 170.0 / rows * (0.80 if x < 0 else 0.94)), "hopper")
    for i in range(6):                                           # the saddle
        for j in range(9):
            a = -1.35 + 2.7 * j / 8
            f.plate(at(32.0 + 7.0 * i, 4.0 + 25.0 * math.cos(a), 22.0 * math.sin(a)), W.unit(o * math.cos(a) + NEAR * math.sin(a)), d, (7.4, 4.0, 6.6), "saddle")
    hc = at(80.0, 1.0)                                           # the face: tall and slanted
    fd = W.unit(d * 0.42 - o * 0.90)
    fo = W.unit(d * 0.90 + o * 0.42)
    shell(f, hc, fd, fo, NEAR, 29.0, 17.0, 17.0, 14, 20, "head", thick=3.0)
    for g in (-1.0, 1.0):
        e = hc - fd * 13.0 + NEAR * 16.0 * g + fo * 2.0
        shell(f, e, fd, fo, NEAR, 10.0, 7.4, 5.4, 6, 12, "eye", thick=2.8)
        string(f, [hc - fd * 21.0 + fo * 13.0 + NEAR * 6.0 * g, hc - fd * 40.0 + fo * 30.0 + NEAR * 11.0 * g, hc - fd * 50.0 + fo * 54.0 + NEAR * 16.0 * g], [4.6, 4.0, 3.0], 0.95, "feeler", step=7.0)
        for k in range(2):
            string(f, [hc + fd * 24.0 + NEAR * 7.0 * g - fo * 3.0 * k, hc + fd * 38.0 + NEAR * 9.0 * g - fo * (4.0 + 8.0 * k)], [3.8, 2.8], 0.95, "head", step=5.0)
        for i in range(11):                                      # folded wing, past the tail
            q = (i + 0.5) / 11
            wide = 17.0 - 7.0 * q
            for u in (-0.5, 0.5):
                f.plate(at(30.0 - 164.0 * q, 11.0 + 3.0 * q + wide * u * 0.9, (20.0 - 9.0 * q) * g), W.unit(NEAR * g + o * 0.35), d, (wide * 0.48, 3.2, 13.6), "wing")
        # the jumping leg: fat thigh up and back to a knee above the back, thin shin down again
        hip = at(4.0, -8.0, 21.0 * g)
        knee = at(-62.0, 78.0, 30.0 * g)
        heel = at(-92.0, -44.0, 24.0 * g)
        v = W.unit(knee - hip)
        w_ = W.unit(np.cross(NEAR, v))
        L = float(np.linalg.norm(knee - hip))
        for i in range(12):
            q = (i + 0.5) / 12
            half = 15.0 * math.sin(math.pi * min(1.0, 0.22 + 0.62 * q)) ** 1.1 * (1.15 - 0.55 * q) + 2.4
            m = 7
            for j in range(m):
                b = math.tau * (j + 0.5 * (i % 2)) / m
                f.plate(hip + v * L * q + w_ * half * math.cos(b) + NEAR * half * 0.55 * math.sin(b), W.unit(w_ * math.cos(b) * 0.55 + NEAR * math.sin(b)), v, (math.tau * half * 0.78 / m * 0.92, 3.2, L / 12 * 0.94), "thigh")
        shell(f, knee, v, w_, NEAR, 7.4, 6.4, 6.0, 5, 9, "thigh", thick=2.8)
        string(f, [knee, heel], [6.4, 5.0], 0.95, "shin", step=8.0)
        sv = W.unit(heel - knee)
        sw = W.unit(np.cross(NEAR, sv))
        sw = sw if sw @ RIGHT < 0 else -sw
        for k in range(6):                                       # its row of spines
            p = knee + (heel - knee) * (0.30 + 0.12 * k)
            string(f, [p + sw * 3.0, p + sw * 11.0 + sv * 5.0], [3.0, 2.0], 0.95, "shin", step=5.0)
        string(f, [heel, heel - d * 4.0 - o * 7.0, heel + d * 17.0 - o * 8.0], [4.6, 4.0, 3.4], 0.95, "shin", step=6.0)
        for x, fx in ((40.0, 20.0), (18.0, -14.0)):               # the four small legs
            r0 = at(x, -15.0, 15.0 * g)
            kn = at(x + fx * 0.7, -2.0 - 6.0, 38.0 * g)
            ft = at(x + fx, -44.0, 8.0 * g)
            string(f, [r0, kn, ft], [6.4, 5.4, 3.6], 0.95, "leg", step=7.0)
    for x, y, a, L in ((-120.0, -112.0, 1.9, 74.0), (102.0, -98.0, 1.0, 82.0), (132.0, -118.0, 0.2, 50.0)):       # blades off the stem
        p = P(x, y)
        pts = [p, p + P(math.cos(a), math.sin(a)) * L * 0.6, p + P(math.cos(a - 0.35), math.sin(a - 0.35)) * L]
        string(f, pts, [9.0, 8.0, 3.4], 0.4, "blade", step=9.0)
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def hoopoe_door():
    """A hoopoe at its nest hole: clinging to an old trunk beside a round dark door with two open beaks in it, a long thin curved bill, a great fan of a crest standing up with a tip at the end of every feather, and broad wings barred like a zebra."""
    f = Figure()
    foot = -158.0
    hx, hy = 78.0, 4.0                                           # the door
    for i in range(20):                                          # the trunk, on the right
        y = foot + 16.2 * i
        R = 46.0 + 9.0 * max(0.0, (-90.0 - y) / 68.0) - 5.0 * (y > 100.0)
        n = 15
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            p = P(92.0 + R * math.cos(a), y, R * math.sin(a) - 12.0)
            if math.hypot(float(p @ RIGHT) - hx, float(p @ UP) - hy) < 27.0:
                continue
            f.plate(p, W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a)), UP, (math.tau * R / n * 0.90, 5.0, 14.4), "bark")
    for k in range(18):
        a = math.tau * k / 18
        f.plate(P(hx + 28.0 * math.cos(a), hy + 28.0 * math.sin(a), 34.0), NEAR, W.unit(P(-math.sin(a), math.cos(a))), (8.0, 7.0, 9.0), "bark")
    for x, y, v in ((hx - 6.0, hy - 20.0, P(-0.5, 0.86)), (hx + 11.0, hy - 19.0, P(-0.2, 0.98))):       # beaks in the dark
        v = W.unit(v)
        w = W.unit(np.cross(NEAR, v))
        for g in (-1.0, 1.0):
            string(f, [P(x, y, 22.0), P(x, y, 30.0) + v * 15.0 + w * 7.0 * g], [5.0, 3.0], 0.8, "chick", step=5.0)
    way = [P(-34.0, -104.0), P(-34.0, -84.0), P(-46.0, -52.0), P(-56.0, -20.0), P(-60.0, 8.0), P(-56.0, 26.0)]
    way = [p + NEAR * 14.0 for p in way]
    body(f, way, [8.0, 17.0, 24.0, 23.0, 15.0, 12.0], [8.0, 16.0, 22.0, 21.0, 14.0, 12.0], 25, 20, "hoopoe", thick=3.0, skip=lambda p: abs(float(p @ NEAR) - 14.0) > 7.0 and any(abs(float(p @ UP) + 2.0 + 84.0 * (i + 0.5) / 8) < 4.6 for i in (0, 2, 4, 6)))
    h = P(-54.0, 40.0, 14.0)
    d = W.unit(P(0.94, -0.10))
    o = W.unit(P(0.10, 0.94))
    shell(f, h, d, o, NEAR, 19.0, 15.0, 14.0, 11, 17, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 5.0, float((p - h) @ o) - 2.0) < 3.8)
    string(f, [h + d * 17.0, h + d * 42.0 + o * 1.0, h + d * 66.0 - o * 5.0, h + d * 86.0 - o * 16.0], [7.0, 5.4, 4.4, 3.0], 0.95, "bill", step=7.0)
    for k in range(11):                                          # the crest
        a = math.radians(38.0 + 13.5 * k)
        v = W.unit(d * math.cos(a) + o * math.sin(a))
        L = 66.0 - 0.72 * abs(k - 4.5) ** 2
        root = h + v * 14.0
        for i in range(5):
            q = (i + 0.5) / 5
            if i == 3:
                continue                                         # a gap, then the dark tip standing by itself
            f.plate(root + v * L * q + NEAR * (2.0 if k % 2 else -2.0), NEAR, v, (4.4 + 8.4 * q, 3.2, L / 5 * 0.92), "crest")
    for g in (-1.0, 1.0):                                        # barred wings: a bar, a gap, a bar
        for i in range(8):
            q = (i + 0.5) / 8
            if i in (0, 2, 4, 6):
                continue
            for j in range(6):
                u = (j + 0.5) / 6
                p = P(-66.0 - 4.0 * q, -2.0 - 84.0 * q, 14.0) + RIGHT * (-20.0 * u * (1.0 - 0.3 * q) + 12.0) + NEAR * g * (24.0 - 13.0 * u)
                f.plate(p, W.unit(NEAR * g - RIGHT * 0.45), W.unit(P(0.10, -1.0)), (6.4, 3.4, 10.4), "wing")
    for k in range(5):                                           # tail, with one pale band
        v = W.unit(P(0.10 + 0.10 * (k - 2), -1.0))
        for i in range(6):
            if i == 3:
                continue
            f.plate(P(-32.0, -108.0, 14.0) + v * (4.0 + 8.6 * i), NEAR, v, (7.4, 3.2, 8.0), "tail")
    for g in (-1.0, 1.0):                                        # feet, reaching to the bark
        string(f, [P(-32.0, -66.0, 14.0 + 9.0 * g), P(-4.0, -70.0, 16.0 + 9.0 * g), P(24.0, -64.0, 12.0 + 9.0 * g), P(44.0, -60.0, 8.0 + 9.0 * g)], [6.4, 5.4, 5.0, 4.0], 0.95, "foot", step=7.0)
    hose(f, [P(56.0, 96.0, -6.0), P(16.0, 118.0, -4.0), P(-32.0, 150.0, 0.0)], 9.0, 5.0, 10, "bark", around=8)
    for x, y, a in ((-34.0, 150.0, 2.7), (-28.0, 150.0, 1.7), (2.0, 128.0, 1.9), (-8.0, 134.0, 3.9)):
        p, v = P(x, y), P(math.cos(a), math.sin(a))
        w = W.unit(np.cross(NEAR, v))
        for i in range(5):
            q = (i + 0.5) / 5
            wide = 20.0 * math.sin(math.pi * (0.12 + 0.80 * q))
            for g in (-0.5, 0.5):
                f.plate(p + v * (4.0 + 34.0 * q) + w * wide * 0.52 * g, W.unit(NEAR + w * 0.5 * g), v, (wide * 0.48, 3.0, 6.2), "leaf")
    lit(f, clear=24.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "CassowaryChicks": (cassowary_chicks, "leaf litter, and a walking haystack with a bare neck and a helmet, with three small striped ones about its feet",
        "The father does it all, and he is in a mood. Each element is its own plant."),
    "GrasshopperStem": (grasshopper_stem, "a bent stem, and on it a long-faced thing with folded wings and its knees higher than its back",
        "Any moment now. Each element is its own plant."),
    "HoopoeDoor": (hoopoe_door, "an old trunk with a round door and two open mouths in it, and beside it a barred bird with a fan on its head",
        "It says its own name all day. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
