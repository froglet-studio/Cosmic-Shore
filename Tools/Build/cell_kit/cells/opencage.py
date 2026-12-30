"""Somebody opened the door and went away. The bird thought about it for a day.

The vine had been waiting for the bird to stop pecking it.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "opencage"
SEED = 1249
NAME = "The Open Cage"
DESCRIPTION = "A birdcage as big as a palace, with the door left open and nobody home but the core. A trumpet vine has climbed every bar and is looking for the way out at the top. Slip between the bars, loop the swing, and leave by the door the way the birds did. They have not gone far."
ORIGIN = {
    "maker": "whoever left the door open",
    "today": "flora climb what is there and never know what it was for",
    "needs": "a vine that takes the shape of whatever it is given, and fauna that nest where they are not kept",
}
U = W.unit(np.array([0.20, 0.96, 0.18]))
G = W.unit(np.array([-0.62, 0.10, 0.78]) - U * (np.array([-0.62, 0.10, 0.78]) @ U))
S = np.cross(U, G)
R, FOOT, SHOULDER = 640.0, -640.0, 330.0
N = 32


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def wall(a, t, r=0.0):
    """A point of the cage: up the straight side for t under 0.55, then over the dome, swept like an onion."""
    if t < 0.55:
        return out(a) * (R + r) + U * (FOOT + (SHOULDER - FOOT) * t / 0.55)
    q = (t - 0.55) / 0.45
    k = (R + r) * max(0.055, math.cos(q * math.pi / 2) ** 0.9 * (1 + 0.10 * math.sin(math.pi * q)))
    return out(a) * k + U * (SHOULDER + (655 + r) * math.sin(q * math.pi / 2) ** 1.05)


DOOR = 3                                                        # bars either side of the middle that are the door
LOW, HIGH = 0.16, 0.44


def build(w):
    leafy, flower, wire = W.TEAMS
    w.part = "bar"
    for i in range(N):
        a = i * math.tau / N
        off = min(i, N - i)
        ts = np.linspace(0, 0.985 if i % 2 == 0 else 0.90, 90)
        path = np.array([wall(a, t) for t in ts])
        if off < DOOR:
            low, high = path[ts <= LOW], path[ts >= HIGH]
            w.rod(low, 22, 22, 56, wire)
            w.rod(high, 22, 22, 56, wire)
        else:
            w.rod(path, 22, 22, 56, wire)
    w.part = "hoop"
    for t, wide in ((0.012, 44), (0.10, 26), (LOW, 26), (0.30, 26), (HIGH, 26), (0.55, 44), (0.70, 26), (0.84, 26)):
        r = np.linalg.norm(wall(0, t, 26) - U * (wall(0, t, 26) @ U))
        c = U * (wall(0, t) @ U)
        n = max(20, int(math.tau * r / 62))
        for k in range(n):
            a = (k + 0.5) * math.tau / n
            if t == 0.30 and min(a, math.tau - a) < DOOR * math.tau / N:
                continue
            w.plate(c + out(a) * r, out(a), np.cross(U, out(a)), (wide, 14, math.tau * r / n * 0.93), wire)
    w.part = "scroll"                                           # wirework between the two low hoops and at the shoulder
    for i in range(N):
        a = (i + 0.5) * math.tau / N
        for t, r in ((0.056, 38), (0.60, 36)):
            c = wall(a, t)
            n = W.unit(out(a) + U * (0.35 if t > 0.5 else 0))
            w.ring(c, n, r, 9, 13, 12, wire, face="axis")
    w.part = "door"                                             # swung right back on its hinge
    a0 = DOOR * math.tau / N
    hinge = lambda t: wall(a0, t, 30)
    d = W.unit(out(a0) * 0.22 + np.cross(U, out(a0)) * 0.97)
    wide = 2 * R * math.sin(a0) * 0.97
    for q in range(2 * DOOR + 1):
        o = 20 + (wide - 20) * q / (2 * DOOR)
        w.rod([hinge(t) + d * o for t in np.linspace(LOW + 0.004, HIGH - 0.004, 8)], 20, 20, 60, wire)
    for t in (LOW, 0.30, HIGH):
        n = 8
        for q in range(n):
            w.plate(hinge(t) + d * (20 + (wide - 20) * (q + 0.5) / n) + np.cross(d, U) * 20, np.cross(d, U), d, (26, 14, (wide - 20) / n * 0.9), wire)
    # the ring it hangs by
    w.part = "crown"
    T.turned(w, U * (SHOULDER + 655), U, lambda v: (62 * math.sin(math.pi * (0.12 + 0.76 * v)), -36 + 72 * v), 10, 4, flower, thick=14)
    w.ring(U * 1094, W.unit(G + S * 0.4), 52, 18, 18, 14, wire)
    # the tray, deep, with sand and a skirt
    w.part = "tray"
    rs = [60, 170, 280, 390, 500, 600, 690]
    T.sheet(w, lambda a, r: out(a) * r + U * (FOOT - 34), [i * math.tau / 40 for i in range(41)], rs, lambda i, j: flower, thick=18, skip=lambda i, j: j < 2 and i % 2)
    T.sheet(w, lambda a, v: out(a) * (704 + 46 * math.sin(v * math.pi)) + U * (FOOT - 20 - 120 * v), [i * math.tau / 40 for i in range(41)], np.linspace(0, 1, 4), lambda i, j: wire if j == 1 and i % 2 else flower, thick=16)
    w.part = "foot"
    for k in range(5):
        a = (k + 0.5) * math.tau / 5
        T.turned(w, out(a) * 560 + U * (FOOT - 150), U, lambda v: (76 * math.sin(math.pi * (0.08 + 0.84 * v)), -140 * v), 10, 5, flower, thick=14)
    # the swing, and two perches
    w.part = "swing"
    for z in (-1, 1):
        a, b = P(z * 150, 880, 0), P(z * 190, 500, 170)
        w.rod([a + (b - a) * t for t in np.linspace(0, 1, 9)], 13, 13, 50, flower)
    w.rod([P(s, 494, 170) for s in np.linspace(-240, 240, 11)], 34, 34, 48, flower)
    w.part = "perch"
    for v, ang in ((-470, 0.4), (450, 1.9)):
        o = out(ang)
        q = np.cross(U, o)
        c = U * v + o * (0 if v < 0 else 330)
        L = 590 if v < 0 else 470
        w.rod([c + q * t for t in np.linspace(-L, L, 24)], 32, 32, 50, flower)
    w.part = "cup"                                              # seed and water, hooked on the bars
    for i in (9, 15, 23):
        c = wall(i * math.tau / N, 0.20, -74)
        T.turned(w, c, U, lambda v: (20 + 50 * v ** 0.6, -40 + 86 * v), 10, 3, flower, thick=12)
    # the vine: six stems that climb by winding, each up its own bar, then over the top and out
    for k in range(5):
        b0 = (9, 13, 18, 23, 28)[k]
        a0 = b0 * math.tau / N
        end = (0.92, 0.66, 0.97, 0.78, 0.97, 0.70, 0.93)[k]

        def climb(t, k=k, a0=a0, end=end):
            q = 0.02 + (end - 0.02) * t
            a = a0 + 0.42 * math.sin(3.2 * t + k) * t
            r = 44 + 14 * math.sin(26 * t + k)
            return wall(a + 0.055 * math.sin(31 * t + 2 * k), q, r)
        w.part = "vine"
        path = W.resample([climb(t) for t in np.linspace(0, 1, 120)], 46)
        w.rod(path, 27, 21, 46, leafy, normal=W.unit, taper=lambda t: 1.35 - 0.80 * t)
        for j in range(2, len(path) - 1):
            p = path[j]
            o = W.unit(p - U * (p @ U)) if abs(p @ U) < 700 else W.unit(p)
            go = W.unit(path[j + 1] - path[j - 1])
            x = np.cross(o, go)
            w.part = "leaf"
            for z in (-1, 1):
                if (j * 3 + k + z) % 4 == 0:
                    continue
                d_ = W.unit(x * z + go * 0.45 + o * (0.35 + 0.2 * math.sin(j)))
                n = W.unit(o - d_ * (o @ d_))
                T.leaf(w, p + d_ * 20, d_, n, 104, 68, leafy, fold=0.25, thick=9)
            if j % 6 == 3 + k % 3:                              # a spray of trumpets, mouths outward
                w.part = "trumpet"
                for q in range(2):
                    ax = W.unit(o * 0.9 + x * (q - 0.5) * 1.5 - U * 0.25)
                    T.turned(w, p + o * 30 + ax * 14, ax, lambda v: (12 + 12 * v + 44 * v ** 4, 150 * v), 6, 3, flower, thick=7)
            if j % 5 == 1 and np.linalg.norm(p) < 1000:
                w.sow(p + o * 26, o, W.BED)
    # the birds: gone, but not far
    w.part = "bird"
    for k in range(9):
        a = 0.30 + 0.17 * k + 0.12 * math.sin(k * 2.6)
        r = 850 + 80 * math.sin(k * 1.7)
        v = -330 + 95 * k + 60 * math.sin(k * 3.1)
        c = out(a) * r + U * v
        if np.linalg.norm(c) > 1070:
            c = W.unit(c) * 1070
        go = W.unit(np.cross(U, out(a)) * (0.9 if k % 2 else 0.6) + U * 0.45 + out(a) * 0.15)
        up = W.unit(out(a) * 0.5 + U - go * ((out(a) * 0.5 + U) @ go))
        bird(w, c, go, up, 122 + 14 * (k % 3), flower if k % 3 else leafy, leafy if k % 3 else flower, 0.55 * math.cos(k * 2.0))
    bird(w, P(60, 548, 170), S, U, 120, flower, leafy, -0.35)   # except one
    for d in T.spread(18, 79, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": (out(-0.12) * 1130 + U * 60).tolist(), "target": P(0, 20, 0).tolist(), "fov": 108},
    "door": {"pos": (out(-0.30) * 1010 + U * -260).tolist(), "target": P(0, -40, 300).tolist(), "fov": 98},
    "swing": {"pos": P(-430, 640, -200).tolist(), "target": P(80, 560, 330).tolist(), "fov": 104},
    "vine": {"pos": (out(2.2) * 930 + U * 480).tolist(), "target": (out(1.5) * 500 + U * 180).tolist(), "fov": 94},
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Everyeye", "cytoplasm": ("Key", "layers"), "sky": "Nextcounty"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Charge", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hummingbird", "Time"), ("Hummingbird", "Charge"), ("Butterfly", "Space"), ("Butterfly", "Mass"), ("Beetle", "Time"), ("Wisp", "Space"))]
HIVES = []
