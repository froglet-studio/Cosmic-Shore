#!/usr/bin/env python3
"""Alarm: a frilled lizard with its frill open, a porcupine with its quills up, and a platypus that has already gone under."""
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


def frilled_lizard():
    """A frilled lizard with its frill open: up on its hind legs on a log, mouth agape, a great pleated ruff standing out all round its head like an umbrella, forelegs hanging and a long whip of a tail behind."""
    f = Figure()
    hose(f, [P(-150.0, -112.0), P(-60.0, -118.0), P(30.0, -112.0), P(120.0, -120.0)], 17.0, 15.0, 27, "log", around=11)
    way = [P(-66.0, -86.0), P(-72.0, -62.0), P(-76.0, -26.0), P(-68.0, 12.0), P(-54.0, 40.0), P(-44.0, 58.0)]
    body(f, way, [13.0, 18.0, 20.0, 17.0, 11.0, 10.0], [12.0, 17.0, 19.0, 16.0, 11.0, 10.0], 25, 19, "lizard", thick=2.8)
    d = W.unit(RIGHT * 0.80 + NEAR * 0.58 + UP * 0.12)             # it faces the viewer's right shoulder
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    c = P(-40.0, 70.0, 2.0)
    n = 40
    for k in range(n):                                           # the frill: pleats, all round but for the nape
        a = math.radians(-196.0 + 392.0 * 0.915 * k / (n - 1) + 17.0)
        v = W.unit(o * -math.cos(a) + s * math.sin(a))
        z = 3.0 * (1 if k % 2 else -1)
        R = 76.0 if k % 4 else 82.0
        for i in range(5):
            r = 21.0 + (R - 21.0) * (i + 0.5) / 5
            w = 2.0 * math.pi * r / n * 1.02
            f.plate(c + v * r - d * (4.0 + 0.10 * r) + d * z * r / R, W.unit(d + v * 0.15), v, (w, 3.0, (R - 21.0) / 5 * 0.92), "frill")
    h = c + d * 24.0 + o * 6.0
    shell(f, h, d, o, s, 34.0, 13.0, 15.0, 14, 17, "head", thick=2.8, skip=lambda p: float((p - h) @ o) < -3.0 and float((p - h) @ d) > -8.0)
    for g in (-1.0, 1.0):
        shell(f, h + d * 6.0 + o * 9.0 + s * 9.0 * g, d, o, s, 5.0, 4.6, 4.0, 4, 8, "eye", thick=2.2)
    jd = W.unit(d * 0.72 - o * 0.70)                               # lower jaw, dropped
    jo = W.unit(o * 0.72 + d * 0.70)
    for i in range(7):
        q = (i + 0.5) / 7
        wide = 15.0 * math.cos(q * 1.15)
        for g in (-0.5, 0.5):
            f.plate(c - o * 6.0 + d * 4.0 + jd * 46.0 * q + s * wide * g, jo, jd, (wide * 0.94, 3.4, 6.0), "head")
    for g, back in ((1.0, 0.0), (-1.0, -14.0)):                  # hind legs, sprung
        z = 17.0 * g
        hose(f, [P(-70.0, -74.0, z * 0.7), P(-34.0 + back, -70.0, z * 1.5), P(-58.0 + back, -96.0, z * 1.4)], 11.0, 6.4, 9, "leg", around=8)
        for a in (-0.7, -0.25, 0.2, 0.65):
            v = W.unit(RIGHT * math.cos(a) + NEAR * math.sin(a))
            string(f, [P(-58.0 + back, -98.0, z * 1.3), P(-58.0 + back, -99.0, z * 1.3) + v * 27.0], [5.0, 3.0], 0.95, "leg", step=7.0)
        hose(f, [P(-62.0, 26.0, 12.0 * g), P(-40.0, 4.0, 19.0 * g), P(-30.0, -18.0, 18.0 * g)], 7.4, 4.6, 8, "leg", around=7)
        for a in (-0.6, 0.0, 0.6):
            v = W.unit(-UP + RIGHT * (0.3 + a))
            string(f, [P(-30.0, -18.0, 18.0 * g), P(-30.0, -18.0, 18.0 * g) + v * 15.0], [3.8, 2.6], 0.95, "leg", step=6.0)
    hose(f, [P(-66.0, -84.0, -4.0), P(-104.0, -88.0, -10.0), P(-146.0, -66.0, -12.0), P(-168.0, -22.0, -12.0), P(-160.0, 26.0, -10.0)], 9.0, 3.4, 26, "tail", around=6)
    for x, L, lean in ((92.0, 84.0, 0.25), (104.0, 66.0, 0.7), (80.0, 60.0, -0.3)):       # dry grass at the end of the log
        string(f, [P(x, -106.0, -6.0), P(x + L * lean * 0.4, -106.0 + L * 0.6, -6.0), P(x + L * lean, -106.0 + L, -4.0)], [5.0, 4.0, 2.6], 0.95, "grass", step=9.0)
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


def porcupine_quills():
    """A porcupine with its quills up: a low heavy animal side on, blunt face with small round ears and whiskers, and from its nape to its tail a great fan of long stiff quills, each banded light and dark."""
    f = Figure()
    foot = -124.0
    way = [P(-92.0, -76.0), P(-72.0, -68.0), P(-30.0, -62.0), P(14.0, -68.0), P(46.0, -74.0), P(66.0, -78.0)]
    body(f, way, [12.0, 27.0, 34.0, 29.0, 22.0, 18.0], [12.0, 26.0, 33.0, 28.0, 21.0, 17.0], 25, 25, "porcupine", thick=3.0)
    d = W.unit(RIGHT * 0.94 - UP * 0.18 + NEAR * 0.28)
    o = W.unit(UP - d * float(UP @ d))
    s = W.unit(np.cross(d, o))
    h = P(84.0, -80.0, 3.0)
    shell(f, h, d, o, s, 27.0, 20.0, 18.0, 13, 20, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 6.0, float((p - h) @ o) - 5.0) < 4.0)
    shell(f, h + d * 25.0 - o * 4.0, d, o, s, 9.0, 11.0, 11.0, 6, 13, "head", thick=2.6)
    for g in (-1.0, 1.0):
        shell(f, h - d * 13.0 + o * 13.0 + s * 14.0 * g, s, o, d, 3.0, 8.0, 7.0, 4, 10, "ear", thick=2.2)
        for k in range(4):
            v = W.unit(d * (0.35 - 0.2 * k) + s * g - o * (0.10 + 0.12 * k))
            string(f, [h + d * 27.0 - o * 4.0 + s * 9.0 * g, h + d * 27.0 - o * 4.0 + s * 9.0 * g + v * 27.0], [2.4, 1.6], 0.95, "whisker", step=8.0)
        for x in (-62.0, 34.0):
            hose(f, [P(x, -92.0, 17.0 * g), P(x + 3.0, foot + 8.0, 18.0 * g)], 11.0, 8.0, 5, "leg", around=9)
            shell(f, P(x + 9.0, foot + 5.0, 18.0 * g), RIGHT, UP, NEAR, 13.0, 5.6, 8.0, 6, 10, "leg", thick=2.6)
    for row in range(5):                                         # quills in rows across the back, each row a fan from nape to rump
        e = (row - 2) / 2.0
        m = 17 - 3 * abs(row - 2)
        for k in range(m):
            q = k / (m - 1)
            x = 38.0 - 128.0 * q
            y = -70.0 + 32.0 * math.sin(math.pi * (0.16 + 0.72 * q))
            a = math.radians(28.0 - 128.0 * q)
            v = W.unit(UP * math.cos(a) + RIGHT * math.sin(a) + NEAR * e * 0.62)
            L = (66.0 + 58.0 * math.sin(math.pi * (0.12 + 0.70 * q))) * (1.0 - 0.10 * abs(e))
            p0 = P(x, y * (1.0 - 0.02 * abs(e)) - 9.0 * e * e, 24.0 * e)
            bands = 6
            for i in range(bands):
                r = (i + 0.5) / bands
                wide = 5.4 * (1.0 - 0.62 * r)
                f.plate(p0 + v * L * r, W.unit(NEAR - v * float(NEAR @ v)), v, (wide, wide * 0.8, L / bands * (0.78 if i % 2 else 0.86)), "quill")
    for k in range(7):                                           # rattle quills on the tail
        v = W.unit(P(-1.0, -0.25 + 0.16 * k) + NEAR * 0.5 * math.sin(k * 2.2))
        string(f, [P(-98.0, -76.0), P(-98.0, -76.0) + v * 30.0], [4.6, 5.4], 0.95, "quill", step=8.0)
    for k in range(80):                                          # the ground
        a = k * 2.39996
        r = 14.0 * math.sqrt(k + 0.5)
        f.plate(P(-4.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.22 + NEAR * math.sin(a) * r * 0.60, UP, W.unit(RIGHT * math.cos(k * 0.8) + NEAR * math.sin(k * 0.8)), (13.0, 4.6, 16.0), "ground")
    lit(f, clear=26.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def platypus_dive():
    """A platypus under water: seen from above and a little behind, a long flat furry body, a broad flat bill like a duck's, two great webbed hands spread wide, small hind feet and a beaver's paddle of a tail, over a stony bed with weed, a string of bubbles going up."""
    f = Figure()
    d = W.unit(P(0.86, -0.18) + NEAR * 0.10)                      # swimming right, its back tipped to the viewer
    up = W.unit(UP * 0.62 + NEAR * 0.78)
    o = W.unit(up - d * float(up @ d))
    s = W.unit(np.cross(d, o))                                   # across the body
    if s @ UP < 0:
        s = -s
    c = P(-36.0, 76.0)
    stations = [(-62.0, 13.0, 9.0), (-44.0, 24.0, 16.0), (-12.0, 31.0, 21.0), (20.0, 28.0, 19.0), (42.0, 21.0, 16.0), (62.0, 16.0, 12.0)]
    rows = 27
    for i in range(rows):
        q = i / (rows - 1) * (len(stations) - 1)
        k = min(int(q), len(stations) - 2)
        e = q - k
        x, w, t_ = [a * (1 - e) + b * e for a, b in zip(stations[k], stations[k + 1])]
        n = max(9, int(round((w + t_) * 0.52)))
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            u = s * math.cos(b) * w + o * math.sin(b) * t_
            p = c + d * x + u
            nn = W.unit(s * math.cos(b) / w + o * math.sin(b) / t_)
            if math.hypot(x - 50.0, (abs(math.cos(b)) * w - 9.0)) < 4.0 and math.sin(b) > 0:
                continue                                         # its eyes
            f.plate(p, nn, d, (math.pi * (w + t_) / n * 0.92, 3.0, 124.0 / rows * 1.02), "platypus")
    for i in range(7):                                           # the bill: wide, flat, rounded at the end
        q = (i + 0.5) / 7
        wide = 19.0 + 8.0 * math.sin(math.pi * (0.05 + 0.75 * q)) - 13.0 * max(0.0, q - 0.75) * 2.0
        m = 5
        for j in range(m):
            u = (j + 0.5) / m - 0.5
            f.plate(c + d * (66.0 + 52.0 * q) + s * wide * 2.0 * u * 0.9 + o * (2.0 - 9.0 * u * u), W.unit(o - s * u * 0.5), d, (wide * 2.0 / m * 0.88, 3.6, 7.0), "bill")
    for g in (-1.0, 1.0):
        f.plate(c + d * 108.0 + s * 5.0 * g + o * 5.0, o, d, (3.4, 3.4, 4.6), "bill")
        f_ = c + d * 26.0 + s * 24.0 * g                          # hands: five fingers and the web between and beyond them
        w0 = f_ + s * 20.0 * g + d * 4.0
        string(f, [f_, w0], [13.0, 11.0], 0.95, "hand", step=7.0)
        for k in range(9):
            a = -0.95 + 1.9 * k / 8
            v = W.unit(s * g * math.cos(a) + d * (math.sin(a) + 0.10))
            for i in range(5):
                r = 7.0 + 9.4 * i
                f.plate(w0 + v * r, o, v, (3.0 + r * 0.19, 4.6 if k % 2 == 0 else 2.8, 8.6), "hand")
        h_ = c - d * 48.0 + s * 20.0 * g                          # hind foot, trailing
        v = W.unit(s * g * 0.55 - d)
        for k in range(4):
            vv = W.unit(v + s * g * (k - 1.5) * 0.22)
            string(f, [h_, h_ + vv * 30.0], [5.4, 4.0], 0.95, "hand", step=7.0)
    for i in range(9):                                           # the tail
        q = (i + 0.5) / 9
        wide = 13.0 + 13.0 * math.sin(math.pi * (0.10 + 0.72 * q))
        m = 4
        for j in range(m):
            u = (j + 0.5 + 0.5 * (i % 2 - 0.5) * 0.4) / m - 0.5
            f.plate(c - d * (62.0 + 56.0 * q) + s * wide * 2.0 * u, W.unit(o - s * u * 0.4), d, (wide * 2.0 / m * 0.88, 5.0, 5.8), "tail")
    foot = -124.0
    for k in range(76):                                          # the bed
        a = k * 2.39996
        r = 14.4 * math.sqrt(k + 0.5)
        big = 11.0 + 7.0 * ((k * 0.618) % 1.0)
        f.plate(P(0.0, foot) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.70, W.unit(UP + RIGHT * 0.25 * math.sin(k * 1.3)), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (big, 7.0, big * 1.2), "stone")
    for x, z, L, ph in ((-126.0, 10.0, 130.0, 0.0), (-108.0, -14.0, 104.0, 1.4), (-92.0, 22.0, 80.0, 2.4), (112.0, -10.0, 92.0, 0.7), (130.0, 14.0, 70.0, 2.0)):       # weed
        pts = [P(x + 9.0 * math.sin(ph + 5.0 * q) * q, foot + L * q, z) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
        string(f, pts, [8.0, 8.0, 7.0, 5.4, 3.4], 0.6, "weed", step=9.0)
    b0 = c + d * 116.0
    for k in range(7):                                           # breath
        f.plate(b0 + UP * (13.0 + 13.0 * k) + RIGHT * 7.0 * math.sin(k * 1.9) + d * 4.0, NEAR, UP, (4.4 + 0.6 * k, 4.4, 4.4 + 0.6 * k), "bubble")
    for k in range(8):                                           # and the silt it has stirred up
        q = (k + 0.5) / 8
        f.plate(P(66.0 + 12.0 * math.sin(k * 2.0), foot + 8.0 + q * 150.0, 12.0 * math.cos(k * 2.0)), NEAR, UP, (4.0, 4.0, 4.0), "silt")
    lit(f, clear=26.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "FrilledLizard": (frilled_lizard, "a log, and on it a thin long-tailed animal stood up on its hind legs with its mouth open and an umbrella round its neck",
        "It is much smaller than it says. Each element is its own plant."),
    "PorcupineQuills": (porcupine_quills, "a low heavy animal with a blunt face, and a fan of long banded spines standing up from its neck to its tail",
        "Come and say that again. Each element is its own plant."),
    "PlatypusDive": (platypus_dive, "a stony bed with weed, and over it something furry and flat with a bill, two webbed hands and a paddle for a tail",
        "The first one sent home was taken for a joke. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
