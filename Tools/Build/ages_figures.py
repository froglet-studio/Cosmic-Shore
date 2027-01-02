#!/usr/bin/env python3
"""Ages: a mammoth in the snow, an axolotl over its pond floor, and a rhinoceros hornbill with a fig."""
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


def mammoth_snow():
    """A woolly mammoth in the snow: a high domed head with a dip behind it, a hump, a back that slopes away, a coat hanging in long locks almost to the ground, a trunk curled at its tip, and two huge tusks that sweep down, out and up again until they nearly meet."""
    f = Figure()
    foot = -138.0
    way = [P(-150.0, -34.0), P(-134.0, -22.0), P(-104.0, -8.0), P(-70.0, 6.0), P(-38.0, 14.0), P(-18.0, 10.0)]
    way = [p + UP * 8.0 for p in way]
    body(f, way, [14.0, 34.0, 44.0, 50.0, 47.0, 30.0], [12.0, 28.0, 36.0, 38.0, 34.0, 24.0], 19, 26, "mammoth", thick=3.4)
    h = P(-4.0, 62.0)
    shell(f, h, RIGHT, UP, NEAR, 32.0, 40.0, 30.0, 16, 27, "head", thick=3.2, skip=lambda p: math.hypot(float((p - h) @ RIGHT) - 15.0, float((p - h) @ UP) + 4.0) < 4.6)
    for k in range(11):                                          # topknot
        a = -0.9 + 0.18 * k
        v = W.unit(P(math.sin(a) - 0.3, math.cos(a)) + NEAR * 0.5 * math.sin(k * 2.0))
        string(f, [h + P(32.0 * math.sin(a), 38.0 * math.cos(a)), h + P(32.0 * math.sin(a), 38.0 * math.cos(a)) + v * 17.0], [5.0, 3.0], 0.95, "hair", step=7.0)
    for g in (-1.0, 1.0):
        shell(f, h + P(-15.0, 0.0) + NEAR * 32.0 * g, UP, RIGHT, NEAR, 13.0, 9.0, 3.4, 6, 10, "ear", thick=2.6)
        tusk = [h + P(20.0, -20.0) + NEAR * 13.0 * g, P(48.0, -4.0) + NEAR * 24.0 * g, P(82.0, -40.0) + NEAR * 40.0 * g, P(126.0, -36.0) + NEAR * 38.0 * g, P(148.0, 6.0) + NEAR * 22.0 * g, P(136.0, 46.0) + NEAR * 7.0 * g]
        hose(f, tusk, 8.4, 3.4, 27, "tusk", around=8)
    trunk = [h + P(24.0, -12.0), P(40.0, 8.0), P(56.0, -44.0), P(54.0, -92.0), P(66.0, -118.0), P(84.0, -112.0), P(84.0, -98.0)]
    hose(f, trunk, 14.0, 5.0, 25, "trunk", around=9)
    for x, z in ((-28.0, 22.0), (-40.0, -22.0), (-116.0, 21.0), (-126.0, -21.0)):
        hose(f, [P(x, -36.0, z), P(x + 2.0, -88.0, z), P(x, foot + 3.0, z)], 19.0, 17.0, 10, "leg", around=11)
    for g in (-1.0, 1.0):                                        # the coat: locks off the flank, in three tiers
        for tier, (y0, L, z0) in enumerate(((10.0, 50.0, 47.0), (-24.0, 48.0, 53.0), (-60.0, 52.0, 50.0))):
            for k in range(15):
                x = -138.0 + 9.4 * k + 4.0 * (tier % 2)
                z = z0 * math.sqrt(max(0.05, 1.0 - ((x + 72.0) / 88.0) ** 2)) + 3.0
                lean = 0.10 * math.sin(k * 1.7)
                for i in range(3):
                    f.plate(P(x + lean * L * i / 3, y0 - 10.0 * (abs(x + 66.0) / 70.0) ** 2 - L * (i + 0.5) / 3, (z - 1.6 * i) * g), W.unit(NEAR * g + UP * 0.16), W.unit(-UP + RIGHT * lean), (9.0 - 2.4 * i, 3.4, L / 3 * 0.94), "coat")
    string(f, [P(-150.0, -20.0), P(-160.0, -48.0), P(-158.0, -76.0)], [6.0, 4.6, 7.0], 0.95, "hair", step=8.0)
    for k in range(86):                                          # snow
        a = k * 2.39996
        r = 15.4 * math.sqrt(k + 0.5)
        f.plate(P(-14.0, foot - 5.0) + RIGHT * math.cos(a) * r * 1.18 + NEAR * math.sin(a) * r * 0.64, UP, W.unit(RIGHT * math.cos(k * 0.8) + NEAR * math.sin(k * 0.8)), (16.0, 5.0, 19.0), "snow")
    lit(f, clear=26.0, far=150.0)
    return f.finish(38.0, heart=ROOM)


def axolotl_drift():
    """An axolotl seen from above as it drifts over its pond floor: a wide blunt head with two small eyes set far apart, three feathery gills swept back like plumes from each side of its neck, four thin legs with spread toes, and a long tail with a fin all round it, bent to one side."""
    f = Figure()
    foot = -118.0
    d = W.unit(P(0.97, -0.12) + NEAR * 0.10)
    up = W.unit(UP * 0.55 + NEAR * 0.83)
    o = W.unit(up - d * float(up @ d))
    s = W.unit(np.cross(d, o))
    if s @ UP < 0:
        s = -s
    c = P(-14.0, 80.0)
    # along, sideways bend, half width, half thickness
    st = [(-150.0, 26.0, 2.6, 2.6), (-124.0, 8.0, 5.0, 5.0), (-92.0, -5.0, 9.0, 8.0), (-56.0, -5.0, 14.0, 12.0), (-22.0, 0.0, 20.0, 15.0), (10.0, 2.0, 21.0, 15.0), (32.0, 1.0, 20.0, 14.0), (50.0, 0.0, 33.0, 15.0), (72.0, 0.0, 40.0, 15.0), (94.0, 0.0, 34.0, 12.0), (106.0, 0.0, 17.0, 8.0)]
    at = lambda x, y: c + d * x + s * y
    rows = 46
    for i in range(rows):
        q = i / (rows - 1) * (len(st) - 1)
        k = min(int(q), len(st) - 2)
        e = q - k
        x, y, w, t_ = [a * (1 - e) + b * e for a, b in zip(st[k], st[k + 1])]
        v = W.unit(at(*st[k + 1][:2]) - at(*st[k][:2]))
        x2 = W.unit(np.cross(o, v))
        n = max(6, int(round((w + t_) * 0.46)))
        gap = float(np.linalg.norm(at(*st[k + 1][:2]) - at(*st[k][:2]))) * (len(st) - 1) / (rows - 1)
        for j in range(n):
            b = math.tau * (j + 0.5 * (i % 2)) / n
            if math.hypot(x - 84.0, abs(math.cos(b) * w) - 24.0) < 7.0:
                continue                                         # eyes
            nn = W.unit(x2 * math.cos(b) / w + o * math.sin(b) / t_)
            f.plate(at(x, y) + x2 * math.cos(b) * w + o * math.sin(b) * t_, nn, v, (math.pi * (w + t_) / n * 0.90, 3.0, gap * 0.94), "axolotl")
        if x < -38.0:                                            # the fin, on both sides of the tail
            H = 19.0 * math.sin(math.pi * min(1.0, 0.12 + (-38.0 - x) / 118.0))
            for g in (-1.0, 1.0):
                f.plate(at(x, y) + x2 * g * (w + H * 0.55), o, W.unit(x2 * g - v * 0.5), (gap * 0.94, 2.8, H), "fin")
    for g in (-1.0, 1.0):
        for k in range(3):                                       # gills: plumes swept back
            a = math.radians(74.0 - 31.0 * k)
            v0 = W.unit(-d * math.cos(a) + s * g * math.sin(a) + o * 0.20)
            root = at(47.0 - 7.0 * k, (31.0 - 4.0 * k) * g) + o * 3.0
            L = 72.0 - 5.0 * k
            for i in range(8):
                q = (i + 0.5) / 8
                v = W.unit(v0 - d * 0.55 * q)
                p = root + v0 * L * q - d * 17.0 * q * q
                f.plate(p, o, v, (7.0 - 3.4 * q, 5.0, L / 8 * 0.92), "gill")
                side = W.unit(np.cross(o, v))
                for e in (-1.0, 1.0):
                    if i == 0:
                        continue
                    hair = W.unit(side * e + v * 0.8)
                    f.plate(p + hair * (6.0 + 8.0 * (1.0 - 0.5 * q)), o, hair, (4.0, 2.8, 15.0 * (1.0 - 0.45 * q)), "gill")
        for x, back in ((14.0, 1.0), (-34.0, -1.0)):             # legs
            r0 = at(x, 17.0 * g)
            kn = r0 + s * 24.0 * g + d * 9.0 * back
            hd = kn + s * 19.0 * g - d * 12.0
            string(f, [r0, kn, hd], [9.0, 7.0, 5.4], 0.95, "leg", step=7.0)
            for m in range(4):
                v = W.unit(s * g * 1.0 + d * (-0.9 + 0.55 * m))
                string(f, [hd, hd + v * 15.0], [3.8, 2.8], 0.95, "leg", step=6.0)
    for k in range(80):                                          # the floor
        a = k * 2.39996
        r = 14.8 * math.sqrt(k + 0.5)
        big = 10.0 + 6.0 * ((k * 0.618) % 1.0)
        f.plate(P(0.0, foot) + RIGHT * math.cos(a) * r * 1.16 + NEAR * math.sin(a) * r * 0.68, W.unit(UP + RIGHT * 0.2 * math.sin(k * 1.3)), W.unit(RIGHT * math.cos(k) + NEAR * math.sin(k)), (big, 6.0, big * 1.2), "stone")
    for x, z, L, ph in ((-132.0, 10.0, 118.0, 0.0), (-116.0, -14.0, 92.0, 1.4), (118.0, -8.0, 100.0, 0.7), (134.0, 14.0, 74.0, 2.0)):       # plain ribbons of weed
        pts = [P(x + 9.0 * math.sin(ph + 5.0 * q) * q, foot + L * q, z) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
        string(f, pts, [8.0, 8.0, 7.0, 5.4, 3.4], 0.6, "weed", step=9.0)
    for k in range(9):                                           # breath
        f.plate(P(92.0 + 9.0 * math.sin(k * 1.9), foot + 10.0 + 17.0 * k, 9.0 * math.cos(k * 1.9)), NEAR, UP, (4.4, 4.4, 4.4), "bubble")
    lit(f, clear=26.0, far=140.0)
    return f.finish(38.0, heart=ROOM)


def hornbill_fig():
    """A rhinoceros hornbill tossing a fig: a big bird on a bough, an enormous down-curved bill held open, a second horn curling up off the top of it like a banana, a fig in the air between the tips, and a long banded tail."""
    f = Figure()
    hose(f, [P(-160.0, -84.0, -6.0), P(-70.0, -92.0, -6.0), P(20.0, -88.0, -6.0), P(110.0, -100.0, -6.0), P(156.0, -84.0, -6.0)], 13.0, 9.0, 30, "bough", around=9)
    way = [P(-96.0, -74.0), P(-90.0, -52.0), P(-80.0, -18.0), P(-66.0, 16.0), P(-54.0, 42.0), P(-46.0, 62.0)]
    body(f, way, [11.0, 23.0, 30.0, 26.0, 16.0, 13.0], [11.0, 21.0, 27.0, 24.0, 15.0, 13.0], 20, 24, "hornbill", thick=3.2)
    h = P(-40.0, 74.0)
    d = W.unit(P(0.95, 0.30))
    o = W.unit(P(-0.30, 0.95))
    shell(f, h, d, o, NEAR, 23.0, 20.0, 18.0, 12, 21, "head", thick=2.8, skip=lambda p: math.hypot(float((p - h) @ d) - 4.0, float((p - h) @ o) - 3.0) < 4.4)
    b0 = h + d * 18.0

    def beak(up_, L, drop, w0, part):
        n = 15
        for i in range(n):
            q = (i + 0.5) / n
            p = b0 + W.unit(d + o * up_) * L * q - o * drop * q * q
            v = W.unit(W.unit(d + o * up_) * L - o * drop * 2.0 * q)
            x = W.unit(np.cross(v, NEAR))
            w = w0 * (1.0 - q) ** 0.7 + 2.6
            m = 8 if w > 7.0 else 5
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                u = x * math.cos(a) + NEAR * math.sin(a) * 0.72
                f.plate(p + u * w, W.unit(x * math.cos(a) * 0.72 + NEAR * math.sin(a)), v, (math.tau * w / m * 0.86, 3.2, L / n * 1.0), part)
    beak(0.20, 128.0, 46.0, 18.0, "bill")
    beak(-0.34, 108.0, 12.0, 13.0, "bill")
    # the casque
    q0 = b0 + d * 6.0 + o * 22.0
    hose(f, [q0 - d * 14.0, q0 + d * 16.0 + o * 9.0, q0 + d * 44.0 + o * 16.0, q0 + d * 66.0 + o * 34.0, q0 + d * 68.0 + o * 60.0], 15.0, 5.0, 14, "casque", around=9)
    fig = b0 + d * 134.0 - o * 14.0
    shell(f, fig, UP, RIGHT, NEAR, 11.0, 10.0, 10.0, 6, 11, "fig", thick=2.8)
    for g in (-1.0, 1.0):                                        # wing, in three lengths
        for row, (n, L, y0) in enumerate(((6, 24.0, 20.0), (6, 30.0, -4.0), (5, 52.0, -28.0))):
            for k in range(n):
                a = (k - (n - 1) / 2) * 0.36
                f.plate(P(-82.0 - 10.0 * row * 0.4 - 25.0 * math.sin(a + 0.45), y0 - L * 0.35, (10.0 + 20.0 * math.cos(a)) * g), W.unit(P(-math.sin(a + 0.45), 0.0) + NEAR * g * math.cos(a)), W.unit(P(-0.22, -1.0)), (10.4, 3.4, L), "wing")
        for a in (-0.5, 0.0, 0.5):
            string(f, [P(-84.0 + 12.0 * a, -70.0, 10.0 * g), P(-80.0 + 22.0 * a, -76.0, 13.0 * g), P(-80.0 + 24.0 * a, -100.0, 7.0 * g)], [6.0, 5.0, 4.0], 0.95, "foot", step=7.0)
    for k in range(5):                                           # tail: long, with one broad dark band
        v = W.unit(P(-0.24 + 0.10 * (k - 2), -1.0))
        for i in range(8):
            if i in (4, 5) and k in (1, 2, 3):
                continue
            f.plate(P(-100.0, -84.0, 3.0 * (1 - abs(k - 2))) + v * (6.0 + 78.0 * (i + 0.5) / 8), NEAR, v, (11.4, 3.2, 9.0), "tail")
        for i in (4, 5):
            if k in (1, 2, 3):
                f.plate(P(-100.0, -84.0) + v * (6.0 + 78.0 * (i + 0.5) / 8), NEAR, v, (2.6, 2.6, 9.0), "tail")
    for x, y, lean, L in ((132.0, -88.0, 0.5, 56.0), (108.0, -92.0, -0.1, 50.0), (148.0, -84.0, 1.3, 46.0), (-150.0, -80.0, -0.7, 50.0)):       # broad leaves, and figs below them
        p, v = P(x, y, -4.0), W.unit(P(lean, 1.0))
        w = W.unit(np.cross(NEAR, v))
        for i in range(6):
            q = (i + 0.5) / 6
            wide = 27.0 * math.sin(math.pi * (0.10 + 0.84 * q))
            for g in (-0.5, 0.5):
                f.plate(p + v * L * q * 1.1 + w * wide * 0.52 * g, W.unit(NEAR + w * 0.5 * g), v, (wide * 0.48, 3.0, L / 6), "leaf")
    for x, y in ((94.0, -122.0), (116.0, -128.0), (134.0, -118.0)):
        shell(f, P(x, y, 0.0), UP, RIGHT, NEAR, 11.0, 10.0, 10.0, 6, 11, "fig", thick=2.8)
    lit(f, clear=26.0, far=130.0)
    return f.finish(38.0, heart=ROOM)


SPECIES = {
    "MammothSnow": (mammoth_snow, "snow, and a hill of long hair standing in it with a high domed head, a trunk and two tusks that go all the way round",
        "Somebody should have told it. Each element is its own plant."),
    "AxolotlDrift": (axolotl_drift, "a pond floor with weed, and over it a long soft animal with a wide blunt head, a finned tail and three plumes on each side of its neck",
        "It never did grow up, and look how well that went. Each element is its own plant."),
    "HornbillFig": (hornbill_fig, "a bough of figs, and a big bird on it with a horn on top of its bill and a fig in the air",
        "It has not missed one yet. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
