"""A horn of eight petals. Whoever made it had been looking at a morning glory, and never hid it.

Left on a tree stump after a picnic, and wound once a year by the wind.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "gramophone"
SEED = 1327
NAME = "The Gramophone"
DESCRIPTION = "Somebody brought it to the clearing for one afternoon of dancing and did not carry it home. The horn is a flower with the core in its throat, and something is still coming out of it, mostly birds. Dive in past the petals, round the core, down the neck to the needle, and out along the groove."
ORIGIN = {
    "maker": "a person who could not dance without music",
    "today": "a sound in the HyperSea is over when it is over",
    "needs": "a dead flora that keeps the last song sung near it, and gives it back when it is wound",
}
U = W.unit(np.array([0.04, 0.99, 0.1]))
G = W.unit(np.array([0.4, 0.0, 0.92]) - U * (np.array([0.4, 0.0, 0.92]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



A = W.unit(G * 0.84 + U * 0.54)                                  # the way the horn looks
B = np.cross(S, A) * (1 if np.cross(S, A) @ U > 0 else -1)
Q0, Q1 = -640.0, 520.0


def horn(a, q, r=0.0):
    """`a` round the axis from the top, q along it. Eight lobes that deepen toward the lip and turn back there."""
    k = float(np.interp(q, [-640, -520, -380, -200, 0, 160, 300, 400, 470, 520], [110, 180, 320, 445, 520, 560, 625, 700, 765, 810])) + r
    open_ = max(0.0, (q + 200) / 720)
    lobe = abs(math.cos(4 * a))
    k *= 1 - 0.13 * open_ * (1 - lobe) ** 1.5
    back = -150 * max(0.0, (q - 300) / 220) ** 2 * lobe
    return A * (q + back) + (B * math.cos(a) + S * math.sin(a)) * k


def build(w):
    leafy, lac, brass = W.TEAMS
    an = np.linspace(0, math.tau, 65)
    qs = np.r_[np.linspace(Q0, -100, 10), np.linspace(-20, Q1, 11)]
    tear = lambda i, j: 34 <= i <= 38 and 12 <= j <= 15 and (i + j) % 7 > 0
    w.part = "horn"
    T.sheet(w, horn, an, qs, lambda i, j: brass if i % 8 in (3, 4) or j == 19 else lac, thick=10, fill=0.95, skip=tear)
    w.part = "seam"                                             # a rolled rib at the join of every petal, and the rolled lip
    for k in range(8):
        a = (k + 0.5) * math.pi / 4
        w.rod(W.resample([horn(a, q, 16) for q in np.linspace(-560, 512, 60)], 48), 24, 18, 48, brass)
    lip = inside([horn(a, Q1, 0) for a in np.linspace(0, math.tau, 240)], 1160)
    w.rod(W.resample(lip, 40), 30, 26, 40, brass)
    w.part = "bloom"                                            # painted in the throat of each petal
    for k in range(8):
        a = k * math.pi / 4
        for t in np.linspace(120, 430, 6):
            for z in (-1, 1):
                c = horn(a + z * 0.10 * (t / 430), t, -20)
                h = W.unit(horn(a + z * 0.18, t + 60, -20) - c)
                w.plate(c, W.unit(np.cross(h, S * math.cos(a) - B * math.sin(a))), h, (26, 9, 60), leafy)
    # the case, on a stump
    HI, LO = -720.0, -930.0
    MID = -270.0
    hs, hg = 330.0, 330.0
    w.part = "case"
    n = 10
    for k in range(4):
        c = math.pi / 2 * k
        o, x = S * math.cos(c) + G * math.sin(c), -S * math.sin(c) + G * math.cos(c)
        T.sheet(w, lambda s, v: G * MID + o * (hs + 10 * math.sin(math.pi * v)) + x * hs * s + U * (LO + (HI - LO) * v), np.linspace(-1, 1, n + 1), np.linspace(0, 1, 5), lambda i, j: brass if j in (0, 3) or i in (0, n - 1) else leafy, thick=16, fill=0.95)
    T.sheet(w, lambda s, g: P(s * 350, HI + 14, MID + g * 350), np.linspace(-1, 1, 12), np.linspace(-1, 1, 12), lambda i, j: brass if i in (0, 10) or j in (0, 10) else leafy, thick=16, fill=0.96)
    w.part = "record"
    rc = P(0, HI + 48, MID)
    for r in range(4, 13):
        m = max(10, int(math.tau * r * 25 / 50))
        w.ring(rc + U * 5 * math.sin(r), U, 25 * r, 21, 10, m, lac if r != 5 else brass, face="axis", fill=0.94)
    T.turned(w, rc, U, lambda v: (22 - 14 * v, 44 * v), 8, 2, brass, thick=9)
    # the neck: from the small end of the horn, over and down to the needle
    w.part = "neck"
    e = horn(0, Q0) - B * 120
    p1, p2, p3 = e - A * 110, P(330, -560, -800), P(240, HI + 130, -420)
    bez = lambda t: e * (1 - t) ** 3 + p1 * 3 * t * (1 - t) ** 2 + p2 * 3 * t * t * (1 - t) + p3 * t ** 3
    T.stem(w, inside([bez(t) for t in np.linspace(0, 1, 30)], 1100), lambda t: 108 - 66 * t, 10, 46, lambda k, i: brass if k % 5 == 0 else lac, thick=11, fill=0.95)
    T.turned(w, p3 - U * 60, U, lambda v: (62 * math.sin(math.pi * (0.14 + 0.8 * v)), 96 * v), 12, 4, brass, thick=11)
    w.plate(p3 - U * 66, G, U, (10, 10, 40), brass)
    w.part = "crank"
    a = P(350, -830, MID)
    w.rod(W.resample([a, a + S * 110, a + S * 120 + U * 130, a + S * 210 + U * 134], 40), 26, 26, 40, brass)
    # the stump, its roots and rings
    w.part = "stump"
    T.sheet(w, lambda b, v: P(math.cos(b) * (470 + 40 * math.cos(5 * b)) * (1 + 0.10 * (1 - v)), -1040 + 92 * v, MID * 0.75 + math.sin(b) * (430 + 40 * math.cos(5 * b)) * (1 + 0.10 * (1 - v))), np.linspace(0, math.tau, 41), np.linspace(0, 1, 3), leafy, thick=22)
    for r in range(7, 10):
        w.ring(P(0, -962, MID * 0.75), U, 48 * r, 38, 18, 6 * r, brass if r % 2 else leafy, face="axis")
    # what comes out: birds on rising lines, each line a stave with leaves for notes
    w.part = "song"
    for k in range(5):
        a = -1.5 + 0.75 * k
        o = B * math.cos(a) + S * math.sin(a)
        go = lambda t: A * (470 + 400 * t - 330 * t * t) + o * (190 + 640 * t) + np.cross(A, o) * 130 * math.sin(4.2 * t + k)
        pts = inside([go(t) for t in np.linspace(0, 1, 60)], 1130)
        pts = W.resample(pts, 42)
        w.rod(pts, 13, 9, 42, brass)
        for q in range(2, len(pts) - 1, 2):
            t = W.unit(pts[q + 1] - pts[q - 1])
            h = W.unit(np.cross(A, t) * (-1) ** (q // 2) + t * 0.6)
            T.leaf(w, pts[q] + h * 10, h, A, 70, 44, leafy, fold=0.3, thick=10)
    w.part = "bird"
    for k in range(13):
        a = k * W.GOLDEN
        t = (k + 1) / 13
        o = B * math.cos(a) + S * math.sin(a)
        c = A * (560 + 300 * t - 330 * t * t) + o * (150 + 620 * t)
        if np.linalg.norm(c) > 1010 or any(np.linalg.norm(c - np.array(s["pos"])) < 300 for s in SHOTS.values()):
            continue
        go = W.unit(o + A * (0.8 - 0.7 * t) + np.cross(A, o) * 0.5)
        up = W.unit(U - go * (U @ go))
        bird(w, c, go, up, 110 + 60 * t, brass if k % 3 else lac, leafy, 0.55 * math.sin(k * 2.1))
    # a morning glory has found the horn and thinks it a relation
    w.part = "vine"
    for q, (a0, tw) in enumerate(((2.2, 1.9),)):
        pts = [horn(a0 + tw * t, -560 + 1010 * t, 46 + 10 * math.sin(16 * t)) for t in np.linspace(0, 1, 90)]
        pts = W.resample(inside(pts, 1130), 44)
        w.rod(pts, 18, 14, 44, leafy)
        for k in range(1, len(pts) - 1):
            ax = A * (pts[k] @ A)
            o, t = W.unit(pts[k] - ax), W.unit(pts[k + 1] - pts[k - 1])
            h = W.unit(np.cross(o, t) * (-1) ** k + t * 0.4)
            if k % 5 == 2:
                T.turned(w, pts[k] + o * 14, W.unit(o + t * 0.4), lambda v: (12 + 64 * v ** 1.9, 96 * v), 10, 4, lambda i, j: brass if i % 2 else lac, thick=9)
            else:
                T.leaf(w, pts[k] + h * 12, h, o, 84, 66, leafy, fold=0.25, thick=10)
    # the clearing: grass, and young trees standing round in a ring to listen
    w.part = "tree"
    for k in range(15):
        a = 0.5 + k * (math.tau - 1.0) / 14 + math.pi / 2 - 0.0
        R = 800 + 50 * math.sin(k * 2.3)
        foot = P(R * math.cos(a), -760 + 40 * math.sin(k), R * math.sin(a))
        if foot @ S > 120 and foot @ G < 640 or foot @ G > 500 and foot @ S > -300:   # the side the dancing was on
            continue
        H = 330 + 170 * abs(math.sin(k * 1.3))
        lean = W.unit(foot - U * (foot @ U))
        pts = inside([foot + U * H * t - lean * 60 * t * t for t in np.linspace(0, 1, 9)], 1120)
        if len(pts) < 5 or any(np.linalg.norm(foot + U * 200 - np.array(s["pos"])) < 330 for s in SHOTS.values()):
            continue
        w.rod(pts, 24, 24, H / 8, leafy)
        for j in range(20):
            o = T.round_about(U, j * W.GOLDEN + k)
            d = W.unit(o + U * 0.4)
            T.leaf(w, foot + U * H * (0.36 + 0.032 * j) - lean * 40 * (0.36 + 0.032 * j) + d * 14, d, W.unit(U - d * (U @ d)), 104 - 3 * j, 54, leafy, fold=0.3, thick=11)
        w.sow(foot + U * 10, U, W.BED)
    for d in T.spread(14, 97, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(1080, -270, -240).tolist(), "target": P(0, -190, -20).tolist(), "fov": 114},
    "needle": {"pos": P(620, -430, -860).tolist(), "target": P(60, -640, -330).tolist(), "fov": 100},
    "side": {"pos": P(1000, 90, 470).tolist(), "target": P(0, -130, -60).tolist(), "fov": 108},
    "throat": {"pos": (A * 1080 + S * 120).tolist(), "target": (A * -100).tolist(), "fov": 104},
}
PARTS = {"nucleus": "MusicBox", "membrane": "PaperChains", "cytoplasm": ("Latenightjazz", "layers"), "sky": "Notfinished"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("TreeFrog", "Mass"))]
HIVES = []
