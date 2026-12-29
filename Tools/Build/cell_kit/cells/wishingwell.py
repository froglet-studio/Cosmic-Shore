"""A well in a wood, and the thing at the bottom of it that takes the pennies.

Nobody has looked over the edge for some time. It is not at the bottom any more.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir as _fir

KEY = "wishingwell"
SEED = 1459
NAME = "The Wishing Well"
DESCRIPTION = "Everybody who ever threw a penny down here got told to wish quietly, and this is what was listening. The core has come up as far as the brim. Drop in past the bucket, go down round it between the stones, and see the money shining on the water. Stones have fallen out, so leave by a gap and come up through the roots of the wood."
ORIGIN = {
    "maker": "a village, one stone from each house",
    "today": "whatever a pilot takes from a cell, nothing asks them what they wanted",
    "needs": "a dead flora that keeps small bright things given to it, and gives one back now and then",
}
U = W.unit(np.array([0.06, 0.99, 0.1]))
G = W.unit(np.array([0.86, 0.0, 0.5]) - U * (np.array([0.86, 0.0, 0.5]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


R = 560
LAND = -190.0


def land(s, g):
    r = math.hypot(s, g)
    return LAND + 34 * math.sin(s / 190 + 1) * math.cos(g / 170) + 40 * max(0, (r - 640) / 460) ** 2


def build(w):
    green, red, stone = W.TEAMS
    rng = np.random.default_rng(SEED)
    # the shaft, stone by stone, with the ones that have dropped out
    w.part = "stone"
    gaps = [(0.6, -470, 150), (2.6, -330, 130), (4.4, -560, 170), (5.5, -60, 105), (1.75, 40, 100)]
    n = 26
    for j in range(15):
        v = -745 + 64 * j
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            o = P(math.cos(a), 0, math.sin(a))
            r = R + 9 * math.sin(i * 7.3 + j * 3.1)
            if any(math.hypot(((a - b + math.pi) % math.tau - math.pi) * R, v - h) < q for b, h, q in gaps):
                continue
            mossy = v < -120 and math.sin(i * 1.3 + j * 0.9) + math.cos(i * 0.6 - j) > 1.15
            w.plate(o * r + U * v, o, np.cross(U, o), (57, 38, math.tau * R / n * (0.90 + 0.05 * math.sin(i * 5 + j))), green if mossy else stone)
    w.part = "coping"
    for i in range(20):
        a = math.tau * (i + 0.5) / 20
        o = P(math.cos(a), 0, math.sin(a))
        w.plate(o * (R + 14) + U * 222, U, np.cross(U, o), (150, 48, math.tau * (R + 14) / 20 * 0.93), red)
    # water, the rings on it, and what people have thrown in
    w.part = "water"
    for k in range(8):
        r = 60 + 66 * k
        w.ring(P(0, -770 + 7 * math.sin(k * 2.0), 0), U, r, 46, 11, max(8, int(r / 11)), green if k % 2 else red, face="axis", fill=0.9)
    w.part = "penny"
    for k in range(60):
        a, r = k * W.GOLDEN, 500 * math.sqrt((k + 0.5) / 60)
        c = P(r * math.cos(a), -722 + 60 * abs(math.sin(k * 2.7)) ** 3, r * math.sin(a))
        m = W.unit(U + T.round_about(U, k * 1.9) * (0.3 + 0.8 * abs(math.sin(k))))
        w.plate(c, m, T.round_about(m, k), (36, 9, 36), stone)
    for k in range(9):                                          # the last one thrown, still on its way
        t = k / 8
        c = P(-480 + 60 * math.sin(2 * t), 420 - 1000 * t * t, 140 + 40 * t)
        m = T.round_about(S, k * 1.1)
        w.plate(c, m, T.round_about(m, 0.4), (40, 10, 40), stone)
    # posts, windlass, rope and bucket
    w.part = "frame"
    for z in (-1, 1):
        for g in (-70, 70):
            w.rod([P(z * 600, v, g * (1.6 - (v - 240) / 700)) for v in np.linspace(250, 800, 12)], 52, 46, 48, red)
        w.plate(P(z * 600, 470, 0), S, G, (44, 36, 180), red)
        w.plate(P(z * 600, 660, 0), S, G, (60, 40, 130), red)
    w.rod([P(s, 660, 0) for s in np.linspace(-690, 540, 26)], 44, 44, 48, stone)
    for s in np.linspace(-230, 230, 12):
        w.ring(P(s, 660, 0), S, 52, 28, 22, 9, red, face="axis")
    w.rod([P(-700, 660 - 170 * t, 0) for t in np.linspace(0.1, 1, 5)], 30, 26, 36, stone)
    w.rod([P(-700 - 120 * t, 490, 0) for t in np.linspace(0, 1, 4)], 34, 34, 36, red)
    w.part = "bucket"
    c = P(250, 560, 330)
    w.rod(W.resample([P(220, 640, 50), P(240, 690, 210), c + U * 170], 34), 14, 14, 34, stone)
    d = W.unit(U + S * 0.25 + G * 0.12)
    T.turned(w, c, d, lambda v: (82 + 34 * v, 170 * (v - 0.5)), 13, 5, lambda i, j: stone if j in (1, 3) else red, thick=13)
    w.ring(c - d * 82, d, 42, 60, 12, 7, red, face="axis")
    x = W.unit(np.cross(d, G))
    w.rod(W.resample([c + d * 80 + x * 114 * math.cos(a) + d * 100 * math.sin(a) for a in np.linspace(0, math.pi, 30)], 30), 12, 12, 30, stone)
    # the roof, short of a few shingles
    w.part = "roof"
    for z in (-1, 1):
        f = lambda s, t: P(s, 955 - 215 * t - 30 * math.sin(math.pi * t) + 14 * math.cos(s / 170), z * (18 + 440 * t))
        lost = {(3, 2), (4, 2), (9, 4), (12, 1), (12, 2), (7, 5)} if z > 0 else {(5, 3), (6, 3), (10, 1)}
        T.sheet(w, f, np.linspace(-590, 590, 17), np.linspace(0, 1, 8), lambda i, j: green if (i * 5 + j * 3) % 11 < 3 and j > 2 else red, thick=17, skip=lambda i, j: (i, j) in lost)
    w.rod([P(s, 985, 0) for s in np.linspace(-560, 560, 22)], 44, 24, 54, stone)
    for z in (-1, 1):
        for g in (-1, 1):
            w.rod([P(z * 600, 930 - 200 * t, g * (20 + 400 * t)) for t in np.linspace(0, 1, 9)], 34, 26, 50, stone)
    # the floor of the wood, and what is under it
    w.part = "land"
    for r in range(9):
        q = 650 + 54 * r
        m = int(math.tau * q / 62)
        for i in range(m):
            a = math.tau * (i + 0.5 * (r % 2)) / m
            s, g = q * math.cos(a), q * math.sin(a)
            path = abs(math.atan2(g, s) - 1.05 - 0.10 * math.sin(q / 90)) < 0.13
            p = P(s, land(s, g), g)
            if np.linalg.norm(p) < 1150:
                w.plate(p, W.unit(U + 0.10 * T.round_about(U, a * 3 + r)), P(-math.sin(a), 0, math.cos(a)), (50, 22, math.tau * q / m * 0.93), stone if path else green)
    w.part = "fir"
    placed = []
    k = m = 0
    while m < 22 and k < 500:
        a = k * W.GOLDEN
        r = 850 + 170 * ((k * 0.7549) % 1)
        k += 1
        s, g = r * math.cos(a), r * math.sin(a)
        p = P(s, land(s, g), g)
        if any(np.linalg.norm(p - q) < 190 for q in placed) or not all(np.linalg.norm(p - np.array(z["pos"]) - U * ((p - np.array(z["pos"])) @ U)) > 330 for z in SHOTS.values()) or abs(math.atan2(g, s) - 1.05) < 0.55:
            continue
        placed.append(p)
        m += 1
        H = min(math.sqrt(1120 ** 2 - (r + 30) ** 2) - land(s, g), 720) * (0.86 + 0.14 * math.sin(m * 2.3))
        _fir(w, p + U * 14, H, 165, green, 8, 9)
        w.part = "root"                                         # and as much again below
        for q in range(6):
            o = T.round_about(U, q * math.tau / 6 + m)
            L = 210 + 190 * abs(math.sin(m * 1.7 + q))
            pts = [p - U * (24 + L * t) + o * (150 * t ** 0.7 + 22 * math.sin(6 * t + q)) for t in np.linspace(0, 1, 9)]
            pts = [x for x in pts if np.linalg.norm(x) < 1140 and math.hypot(x @ S, x @ G) > R + 60]
            if len(pts) > 3:
                w.rod(W.resample(pts, 44), 26, 22, 44, red, taper=lambda t: 1.2 - 0.85 * t)
        w.part = "fir"
        if m % 3 == 0:
            w.sow(p * 0.9 + U * 20, U, W.BED)
    # ferns out of the joints, and ivy going up one post
    w.part = "fern"
    for k in range(16):
        a, v = k * W.GOLDEN + 0.3, -640 + 47 * k * 0.9
        o = P(math.cos(a), 0, math.sin(a))
        for q in range(5):
            h = W.unit(o * 0.8 + np.cross(U, o) * (q - 2) * 0.35 + U * 0.55)
            pts = [o * (R + 34) + U * v + h * 130 * t - U * 90 * t * t for t in np.linspace(0, 1, 5)]
            w.rod(pts, 24, 8, 34, green, normal=lambda p: U, taper=lambda t: 1.1 - 0.8 * t)
    w.part = "ivy"
    for k in range(34):
        t = k / 33
        a = 9 * t
        o = P(math.cos(a), 0, math.sin(a))
        c = P(600, 250 + 560 * t, 0) + o * (78 + 40 * (1 - t))
        T.leaf(w, c, W.unit(o + U * 0.6), W.unit(o - U * 0.4), 62, 50, green, fold=0.3, thick=9)
    w.part = "bird"
    bird(w, P(-330, 1040, 0), W.unit(S + G * 0.4), U, 120, stone, red, -0.6)
    for d in T.spread(14, 141, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(560, 330, 930).tolist(), "target": P(0, 70, 0).tolist(), "fov": 112},
    "brim": {"pos": P(-420, 640, 640).tolist(), "target": P(20, 60, 0).tolist(), "fov": 104},
    "roots": {"pos": P(720, -660, 520).tolist(), "target": P(0, -250, 0).tolist(), "fov": 108},
    "water": {"pos": P(-250, -560, 330).tolist(), "target": P(160, -700, -180).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Winepress", "membrane": "Woodgrain", "cytoplasm": ("Coin", "layers"), "sky": "Nearlythrough"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "LanternCap", "element": "Charge", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("TreeFrog", "Time"), ("Dragonfly", "Space"), ("Wisp", "Charge"), ("Beetle", "Mass"), ("Butterfly", "Space"))]
HIVES = []
