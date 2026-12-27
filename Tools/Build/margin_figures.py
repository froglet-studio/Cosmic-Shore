#!/usr/bin/env python3
"""Margins: a crocodile with a plover in its mouth, a white bear on a floe, and a moose in a pond."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from nursery_figures import lit, shell
from plains_figures import hose
from wild_figures import ROOM, UP
import world as W

np = W.np


def P(x, y, z=0.0):
    return RIGHT * x + UP * y + NEAR * z


def body(f, way, high, wide, n, m, part, skip=None, thick=3.6):
    """A closed trunk along `way`, lofted: half heights and half widths given at each point of it."""
    way = [np.asarray(p, float) for p in way]
    L = [0.0]
    for a, b in zip(way, way[1:]):
        L.append(L[-1] + float(np.linalg.norm(b - a)))
    at = lambda q, v: np.array([np.interp(q * L[-1], L, [float(x[k]) for x in v]) for k in range(3)])
    for i in range(n):
        q = (i + 0.5) / n
        p = at(q, way)
        d = W.unit(at(min(1.0, q + 0.06), way) - at(max(0.0, q - 0.06), way))
        h, w = np.interp(q * L[-1], L, high), np.interp(q * L[-1], L, wide)
        o = W.unit(np.cross(NEAR, d))
        o = o if o @ UP > 0 else -o
        g = max(5, int(round(m * ((h + w) / (max(high) + max(wide))) ** 0.6)))
        for k in range(g):
            a = TAU * (k + 0.5 * (i % 2)) / g
            c = p + o * math.cos(a) * h + NEAR * math.sin(a) * w
            if skip and skip(c):
                continue
            f.plate(c, W.unit(o * math.cos(a) * w + NEAR * math.sin(a) * h), d, (TAU * math.sqrt((h * h + w * w) / 2) / g * 0.86, thick, L[-1] / n * 0.93), part)


def croc_plover():
    """A crocodile with its mouth wide open on a mud bank, and a plover walking about inside it picking its teeth: a long low body with a saw of scutes down the back, four short legs, and one small bird."""
    f = Figure()
    for i in range(14):                                          # the bank
        x = -136.0 + 21.0 * i
        for j in range(5):
            z = -46.0 + 23.0 * j
            f.plate(P(x + 10.0 * (j % 2), -92.0 - 0.003 * z * z, z), UP, RIGHT, (21.0, 5.0, 19.0), "mud")
    body(f, [P(-26.0, -44.0), P(0.0, -48.0), P(34.0, -50.0), P(66.0, -56.0), P(100.0, -68.0), P(150.0, -80.0)], [18.0, 21.0, 25.0, 20.0, 11.0, 4.0], [17.0, 24.0, 29.0, 22.0, 10.0, 4.0], 25, 15, "body")
    for i in range(17):                                          # the saw down its back
        x = -18.0 + 10.0 * i
        y = np.interp(x, [-26, 0, 34, 66, 100, 150], [-26, -27, -25, -36, -57, -76]) + 7.0
        f.plate(P(x, y), NEAR, W.unit(UP + RIGHT * 0.5), (8.4, 4.0, 11.0), "scute")
    hinge = P(-28.0, -48.0)

    def eye(p):
        return math.hypot(float((p - hinge) @ RIGHT) + 4.0, float((p - hinge) @ UP) - 20.0) < 5.4
    up, low = W.unit(P(-0.80, 0.62)), W.unit(P(-0.985, -0.17))
    for d, side, high in ((up, 1.0, (20.0, 6.0)), (low, -1.0, (15.0, 6.0))):      # the two jaws
        o = W.unit(np.cross(NEAR, d))
        o = o if (o @ UP) * side > 0 else -o
        for i in range(12):
            q = (i + 0.5) / 12
            c = hinge + d * (4.0 + 104.0 * q)
            w = 20.0 - 9.0 * q + 3.5 * math.exp(-((q - 0.9) / 0.09) ** 2)
            h = high[0] + (high[1] - high[0]) * min(1.0, q * 1.5) + 3.0 * math.exp(-((q - 0.92) / 0.08) ** 2) * (side > 0)
            for k in range(3):
                f.plate(c + o * h + NEAR * (k - 1.0) * w * 0.66, W.unit(o + NEAR * (k - 1.0) * 0.35), d, (w * 0.60, 3.4, 8.2), "jaw")
            for e in (-1.0, 1.0):
                p = c + o * h * 0.46 + NEAR * e * w
                if not eye(p):
                    f.plate(p, W.unit(NEAR * e + o * 0.2), d, (h * 0.92, 3.4, 8.2), "jaw")
                if i % 2 and i > 1:                               # the teeth
                    f.plate(c - o * 6.6 + NEAR * e * (w - 2.0), NEAR, -o, (4.6, 3.6, 8.6), "tooth")
    for e in (-1.0, 1.0):
        shell(f, hinge + UP * 25.0 - RIGHT * 4.0 + NEAR * e * 11.0, RIGHT, UP, NEAR, 8.0, 7.0, 6.0, 4, 8, "eye", thick=2.4)
        for x0 in (4.0, 72.0):
            string(f, [P(x0, -58.0, 25.0 * e), P(x0 + 9.0, -68.0, 39.0 * e), P(x0 - 4.0, -84.0, 42.0 * e)], [15.0, 12.0, 9.0], 0.95, "leg", step=8.0)
            for i in range(3):
                f.plate(P(x0 - 13.0, -86.0, 42.0 * e + 7.0 * (i - 1.0)), UP, W.unit(-RIGHT + NEAR * 0.3 * (i - 1.0)), (4.6, 4.0, 11.0), "leg")
    b = hinge + low * 78.0 + P(6.0, 33.0)                         # the plover, standing on the lower jaw
    shell(f, b, W.unit(RIGHT - UP * 0.25), W.unit(UP + RIGHT * 0.25), NEAR, 16.0, 10.6, 10.0, 6, 12, "bird", thick=2.6)
    shell(f, b + P(-15.0, 13.0), RIGHT, UP, NEAR, 8.0, 7.4, 7.0, 5, 9, "bird", thick=2.4)
    f.plate(b + P(-28.0, 12.0), UP, W.unit(-RIGHT - UP * 0.2), (3.4, 3.4, 11.0), "bird")
    f.plate(b + P(21.0, -5.0), UP, W.unit(RIGHT - UP * 0.25), (9.0, 3.0, 12.0), "bird")
    for e in (-1.0, 1.0):
        string(f, [b + P(-1.0, -11.0, 4.6 * e), b + P(1.0, -26.0, 5.0 * e)], [3.6, 3.4], 0.95, "bird", step=7.6)
    lit(f)
    return f.finish(38.0, heart=ROOM)


def bear_floe():
    """A white bear at the edge of an ice floe: long neck stretched out and down over the water, humped rump higher than its shoulders, four pillar legs, on a thick broken slab of ice with two small pieces adrift."""
    f = Figure()
    for i in range(11):                                          # the floe
        x = -92.0 + 21.0 * i
        for j in range(5):
            z = -46.0 + 23.0 * j
            if (i, j) in ((0, 0), (10, 4), (0, 4)):
                continue
            f.plate(P(x + 8.0 * (j % 2), -92.0, z), UP, RIGHT, (21.0, 7.0, 19.4), "ice")
            if j in (0, 4) or i in (0, 10):
                f.plate(P(x + 8.0 * (j % 2), -110.0 - 3.0 * ((i * 7 + j) % 3), z * 0.96), NEAR if j in (0, 4) else RIGHT, UP, (18.0, 8.0, 21.0), "ice")
    for x, z, w in ((-122.0, 2.0, 22.0), (-114.0, 30.0, 15.0)):    # adrift
        f.plate(P(x, -98.0, z), W.unit(UP + RIGHT * 0.12), RIGHT, (w, 8.0, w), "ice")
    way = [P(92.0, -26.0), P(74.0, -16.0), P(40.0, -14.0), P(2.0, -20.0), P(-30.0, -20.0), P(-58.0, -26.0), P(-76.0, -32.0)]
    body(f, way, [14.0, 31.0, 35.0, 33.0, 25.0, 17.0, 15.0], [12.0, 26.0, 31.0, 29.0, 22.0, 15.0, 14.0], 23, 18, "body")
    h = P(-88.0, -35.0)

    def eye(p):
        return math.hypot(float((p - h) @ RIGHT) + 4.0, float((p - h) @ UP) - 4.0) < 3.9
    shell(f, h, RIGHT, UP, NEAR, 19.0, 16.0, 15.0, 8, 15, "head", thick=2.8, skip=eye)
    for i in range(4):                                           # a deep square muzzle
        w = 13.6 - 0.8 * i
        for k in range(8):
            v = UP * math.cos(TAU * k / 8) + NEAR * math.sin(TAU * k / 8)
            f.plate(h + P(-17.0 - 5.0 * i, -4.0 - 0.8 * i) + v * w * 0.84, W.unit(v), RIGHT, (w * 0.70, 2.8, 4.7), "muzzle")
    f.plate(h + P(-36.6, -3.0), RIGHT, UP, (11.0, 4.6, 9.0), "muzzle")
    for e in (-1.0, 1.0):
        for g in range(2):
            f.plate(h + P(12.0, 17.0 + 6.4 * g, 9.0 * e), W.unit(NEAR + RIGHT * 0.2), UP, (13.0 - 4.0 * g, 4.0, 6.2), "ear")
        for x0, x1, x2 in ((76.0, 80.0 + 9.0 * e, 74.0 + 10.0 * e), (-8.0, -10.0 - 10.0 * e, -14.0 - 11.0 * e)):
            top, mid, foot = P(x0, -36.0, 17.0 * e), P(x1, -60.0, 19.0 * e), P(x2, -84.0, 19.0 * e)
            hose(f, [top, mid, foot], 17.0, 12.0, 7, "leg", around=9)
            f.plate(P(x2 - 13.0, -86.0, 19.0 * e), UP, RIGHT, (18.0, 5.0, 12.0), "leg")
    lit(f)
    return f.finish(38.0, heart=ROOM)


def moose_pond():
    """A moose feeding in a pond: knee deep, the great shovel antlers up, the long drooping nose and the bell under the throat, a water weed hanging from its mouth, rings on the water and lily pads."""
    f = Figure()
    for i, r in enumerate((44.0, 70.0, 96.0, 122.0)):             # rings on the water
        m = int(TAU * r / 22.0)
        for k in range(m):
            a = TAU * k / m
            o = RIGHT * math.cos(a) + NEAR * math.sin(a) * 0.55
            f.plate(P(14.0, -104.0) + o * r, UP, W.unit(-RIGHT * math.sin(a) + NEAR * 0.55 * math.cos(a)), (6.4, 3.4, 18.4), "water")
    way = [P(98.0, -10.0), P(82.0, 0.0), P(50.0, 0.0), P(18.0, 8.0), P(-10.0, 12.0), P(-32.0, 10.0), P(-50.0, 6.0)]
    body(f, way, [9.0, 25.0, 28.0, 33.0, 28.0, 18.0, 15.0], [9.0, 19.0, 24.0, 25.0, 19.0, 13.0, 12.0], 21, 16, "body")
    h = P(-62.0, 2.0)
    d = W.unit(P(-0.86, -0.50))
    o = W.unit(P(-0.50, 0.86))

    def eye(p):
        return math.hypot(float((p - h) @ d) - 4.0, float((p - h) @ o) - 6.0) < 4.4
    body(f, [h - d * 12.0, h + d * 4.0, h + d * 22.0, h + d * 42.0, h + d * 56.0, h + d * 62.0], [13.0, 15.5, 12.0, 13.0, 14.0, 8.0], [11.0, 12.0, 9.6, 10.0, 11.0, 7.0], 14, 12, "head", skip=eye, thick=2.8)
    string(f, [h + P(8.0, -16.0), h + P(10.0, -42.0)], [9.0, 4.0], 0.95, "bell", step=7.4)
    for i in range(5):                                           # leafy weed, both sides of its lips
        for e in (-1.0, 1.0):
            v = W.unit(RIGHT * (0.42 * (i - 2.0)) - UP + NEAR * 0.2 * e)
            for g in range(2 + (i % 2)):
                f.plate(h + d * 54.0 + P(3.4 * (i - 2.0), -15.0, 5.0 * e) + v * (5.0 + 8.4 * g), NEAR, v, (5.0, 2.6, 8.0), "weed")
    for e in (-1.0, 1.0):
        v = W.unit(NEAR * e * 0.9 + RIGHT * 0.6 + UP * 0.1)
        for i in range(2):
            f.plate(h + P(8.0, 13.0, 10.0 * e) + v * (6.0 + 8.0 * i), W.unit(UP - RIGHT * 0.5), v, (9.0 - 3.0 * i, 3.0, 7.6), "ear")
        root = h + P(2.0, 17.0, 7.0 * e)
        s = W.unit(RIGHT * 0.66 + NEAR * e * 0.75)                  # along the shovel
        n = W.unit(np.cross(s, UP))
        string(f, [root, root + s * 10.0 + UP * 14.0], [8.0, 8.0], 0.95, "antler", step=7.0)
        base = root + s * 10.0 + UP * 24.0
        for i in range(7):                                       # the palm, cupped, with fingers off its upper edge
            for j in range(3):
                u, t = i * 9.6 - 10.0, j * 9.6
                f.plate(base + s * u + UP * (t + 0.26 * u) + n * e * 0.006 * u * u, W.unit(n), s, (9.2, 4.0, 9.2), "antler")
            u = i * 9.6 - 10.0
            v = W.unit(UP + s * (i - 2.6) * 0.20)
            for g in range(2):
                f.plate(base + s * u + UP * (30.0 + 0.26 * u) + v * 9.4 * g, W.unit(n), v, (5.4 - 1.4 * g, 4.0, 9.0), "antler")
        for g in range(3):                                       # the brow fingers, reaching forward
            v = W.unit(-RIGHT + UP * (0.25 + 0.4 * g) + NEAR * e * 0.3)
            string(f, [base - s * 15.0 + UP * 7.0 * g + v * 5.0, base - s * 15.0 + UP * 7.0 * g + v * 25.0], [5.0, 3.4], 0.95, "antler", step=7.0)
        for x0, x1 in ((82.0, 84.0 + 9.0 * e), (4.0, 2.0 - 9.0 * e)):
            string(f, [P(x0, -18.0, 13.0 * e), P(x1 + 6.0, -52.0, 14.0 * e), P(x1, -98.0, 14.0 * e)], [17.0, 10.0, 8.0], 0.95, "leg", step=8.4)
    for x, z, r in ((-86.0, 34.0, 17.0), (-118.0, -8.0, 14.0), (112.0, 40.0, 16.0)):   # lily pads, each with its slit
        for k in range(8):
            a = TAU * (k + 0.5) / 9
            v = RIGHT * math.cos(a) + NEAR * math.sin(a)
            f.plate(P(x, -100.0, z) + v * r * 0.56, UP, v, (r * 0.62, 3.0, r * 0.94), "pad")
    lit(f)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "CrocPlover": (croc_plover, "a long low beast on a bank with its jaws wide open, and one small bird walking about inside them",
        "An arrangement. Each element is its own plant."),
    "BearFloe": (bear_floe, "a heavy long-necked animal at the edge of a thick slab of ice, reaching out over the water",
        "The ground is on loan. Each element is its own plant."),
    "MoosePond": (moose_pond, "a tall beast knee deep in ringed water, with shovels for antlers and weed hanging from its mouth",
        "It heard you a while ago. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
