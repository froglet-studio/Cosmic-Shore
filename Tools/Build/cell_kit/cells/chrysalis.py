"""A chrysalis with the core inside it, split down the front, and the new wings just starting to unfold.

It hangs by a hook from a pad of silk. The lower half is ringed like the body it was; the upper half is wing cases, each
with the veins of the wing showing through and a row of gilt studs. Through the split come two crumpled, veined sails, and
from the head two feathered antennae and a tongue still tightly coiled.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import world as W

KEY = "chrysalis"
SEED = 63
NAME = "Chrysalis"
DESCRIPTION = "Something is hatching with the core still inside it. Dive in at the split, slide round between the case and the core, and come out through the folds of two wet new wings."
PARTS = {"nucleus": "Windings", "membrane": "Butterflies", "cytoplasm": ("Pappus", "streams"),
         "sky": "Vigil"}
ORIGIN = {
    "maker": "a living moth, at the hour it leaves its case: the core was the heart it changed round",
    "today": "a shapeshifter passes from one body to another (ECOSYSTEM 71), never through a still stage",
    "needs": "a creature that shuts itself in a shell, waits, and comes out as something else",
}
UP = W.unit(np.array([0.22, 0.95, 0.21]))
_F, _S = W.tangent_pair(UP)
_prof = G.smooth(np.array([(-1080, 26, 0), (-960, 175, 0), (-760, 365, 0), (-500, 520, 0), (-200, 612, 0), (100, 645, 0), (360, 610, 0), (560, 500, 0), (720, 330, 0), (830, 150, 0), (885, 40, 0)], float), 500)


def radius(h):
    return float(np.interp(h, _prof[:, 0], _prof[:, 1]))


def around(a):
    return _F * math.cos(a) + _S * math.sin(a)


def case(a, h, out=0.0):
    """h from the tail (low, at the top of its thread: the thing hangs head down) to the head."""
    r = radius(h) * (1 + 0.045 * math.cos(2 * a)) + out
    if h < -120:
        r += 15 * abs(math.sin((h + 120) / 118 * math.pi)) ** 0.6 - 9
    return -UP * h + around(a) * r


def split(a, h):
    """The crack: wide at the head, closing to a point past the middle, its edge broken along the plates."""
    if h < -330:
        return False
    x = (a + math.pi) % math.tau - math.pi
    half = 0.80 * min(1, (h + 330) / 700) ** 0.75
    return abs(x) < half + 0.05 * math.sin(h / 31) + 0.03 * math.sin(h / 13)


def shell(w):
    h = -1050.0
    j = 0
    while h < 860:
        slope = (radius(h + 10) - radius(h - 10)) / 20
        dh = 38 / math.sqrt(1 + slope * slope)
        n = max(6, int(round(math.tau * radius(h + dh / 2) / 46)))
        for k in range(n):
            a = (k + 0.5 * (j % 2)) * math.tau / n
            hh = h + dh / 2
            if split(a, hh):
                continue
            x, y = case(a + math.pi / n, hh) - case(a - math.pi / n, hh), case(a, hh + dh / 2) - case(a, hh - dh / 2)
            g = abs((a + math.pi) % math.tau - math.pi)
            if hh < -120:                                        # the rings of its body
                w.part = "ring"
                ring = int((hh + 1120) / 118)
                dom = W.BLUE if (hh + 120) % 118 < 30 else W.TEAMS[ring % 3]
            else:                                                # the wing cases, lined where the veins press
                w.part = "wingcase"
                fan = math.atan2(g - 0.55, (hh + 260) / 640) * 5.2 + 0.25 * math.sin(hh / 90)
                if g > 2.35:
                    dom = W.TEAMS[(j // 4) % 3]                  # the back, plated across
                else:
                    dom = W.BLUE if fan % 1 < 0.17 else W.TEAMS[int(fan + 20) % 3]
            w.plate(case(a, hh), np.cross(x, y), x, (np.linalg.norm(y) * 0.86, 5, np.linalg.norm(x) * 0.87), dom)
        h += dh
        j += 1
    w.part = "stud"                                              # gilt studs in a belt, and a pair on every ring
    for k in range(34):
        a, h = (k + 0.5) * math.tau / 34, -96
        if split(a, h):
            continue
        p, o = case(a, h, 11), around(a)
        w.ring(p, o, 14, 7, 8, 6, W.TEAMS[k % 3], face="axis")
        w.add(p + o * 10, W.frame(o, UP), (13, 13, 14), W.BLUE)
    for r in range(8):
        for m in (-1, 1):
            for b in (0.7, 1.8, 2.7):
                h = -200 - 108 * r
                p = case(m * b, h, 14)
                w.plate(p + around(m * b) * 9, UP, around(m * b) - UP * 0.5, (9, 9, 34), W.BLUE if r % 2 else W.TEAMS[r % 3])
                if r % 3 == 1 and b > 1:
                    w.sow(p, around(m * b), W.LEDGE)
    w.part = "edge"                                              # the broken edge has sprung outward
    for m in (-1, 1):
        for k in range(40):
            h = -300 + 1110 * (k + 0.5) / 40
            half = 0.80 * min(1, (h + 330) / 700) ** 0.75
            p, o = case(m * (half + 0.05), h, 8), around(m * half)
            t = np.cross(UP, o) * m
            w.plate(p - t * 14 + o * 15, t + o * 0.8, UP, (34, 5, 25), W.BLUE if k % 4 == 0 else W.TEAMS[(k // 4 + (m > 0)) % 3])


def silk(w):
    w.part = "silk"
    top = UP * 1050
    rng = np.random.default_rng(SEED)
    for k in range(44):                                          # a pad of loose loops the hook is caught in
        a = k * W.GOLDEN
        r = 40 + 210 * math.sqrt((k + 0.5) / 44)
        b = a + rng.uniform(0.7, 1.5)
        P = [UP * (1105 - 0.00055 * (r * (1 + 0.2 * math.sin(3 * t))) ** 2 * 1.4) + around(a + (b - a) * t) * r * (1 + 0.2 * math.sin(3 * t)) for t in np.linspace(0, 1, 9)]
        w.rod(P, 6, 5, 29, W.TEAMS[k % 3] if k % 5 else W.BLUE, normal=UP)
    for k in range(5):
        a = k * math.tau / 5
        w.rod([top + around(a) * 20 - UP * 10, top + UP * 34 + around(a) * 30, top + UP * 52 + around(a) * 52, top + UP * 38 + around(a) * 68], 13, 10, 20, W.TEAMS[k % 3], normal=around(a + 1.57))


def wing(w, m):
    """A sail that has come out crumpled: deep folds near the case, smoother toward the hem, eyespots still small."""
    def at(u, v):
        fold = (1 - 0.75 * v) * 46
        h = -190 + 960 * u + 70 * math.sin(math.pi * u) * v
        a0 = m * (0.60 * min(1, max(0.05, (h + 330) / 700)) ** 0.75)
        root = case(a0, min(h, 760), -34)
        go = W.unit(around(m * 0.30) + around(m * math.pi / 2) * (0.35 + 0.95 * v) - UP * 0.22 * (u - 0.4))
        side = W.unit(np.cross(go, UP))
        reach = 485 * v * (0.62 + 0.52 * math.sin(math.pi * (0.12 + 0.76 * u)))
        return root + go * reach + side * (fold * math.sin(17 * u + 5 * v) + 14 * math.sin(9 * v + 20 * u)) - UP * 60 * v * v
    nu, nv = 40, 14
    w.part = "wing"
    for i in range(nu):
        for j in range(nv):
            u, v = (i + 0.5) / nu, (j + 0.5) / nv
            p = at(u, v)
            if np.linalg.norm(p) > 1150:
                continue
            x, y = at(u + 0.5 / nu, v) - at(u - 0.5 / nu, v), at(u, v + 0.5 / nv) - at(u, v - 0.5 / nv)
            eye = min(math.hypot((u - c) * 7.0, (v - 0.68) * 3.1) for c in (0.24, 0.52, 0.80))
            if eye < 1:
                dom = W.BLUE if eye < 0.33 else W.TEAMS[(int(eye * 3) + (m > 0)) % 3]
            elif i % 5 == 0 or j == nv - 1:
                dom = W.BLUE
            else:
                dom = W.TEAMS[(i // 5 + (j > 9) + (m > 0)) % 3]
            w.plate(p, np.cross(x, y), y, (np.linalg.norm(x) * 0.86, 4, np.linalg.norm(y) * 0.86), dom)
    for u in (0.2, 0.5, 0.8):
        p = at(u, 0.5)
        w.sow(p + UP * 14, UP, W.WATER if u == 0.5 else W.LEDGE)


def feelers(w):
    """Two feathered antennae sweeping up past the split, a coiled tongue between them, and the first dust off the wings."""
    for m in (-1, 1):
        P = []
        for t in np.linspace(0, 1, 60):
            th = 0.10 + 1.42 * t
            side = _F * math.cos(m * (0.30 + 0.62 * t)) + _S * math.sin(m * (0.30 + 0.62 * t))
            P.append((-UP * math.cos(th) + side * math.sin(th)) * (880 + 215 * math.sin(math.pi * min(1, t * 0.62))))
        P = np.array(P)
        w.part = "antenna"
        w.rod(P, 15, 13, 30, lambda i, n: W.BLUE if i % 3 == 0 else W.TEAMS[1 + (m > 0)], normal=lambda p: p)
        w.part = "barb"
        for k in range(2, 58):
            p, t = P[k], W.unit(P[k + 1] - P[k - 1])
            out = W.unit(p)
            across = W.unit(np.cross(t, out))
            long = 125 * math.sin(math.pi * (0.10 + 0.86 * k / 58)) ** 0.8
            for b in (-1, 1):
                q = [p + across * b * (10 + long * s) + t * long * 0.42 * s - out * 24 * s * s for s in np.linspace(0, 1, 5)]
                w.rod(q, 7, 6, 25, W.TEAMS[(k // 8 + (b > 0) + (m > 0)) % 3], normal=out)
    w.part = "tongue"
    c = -UP * 905 + _F * 150
    P = [c + (_F * math.cos(a) - UP * math.sin(a)) * (14 + 8.2 * a) for a in np.linspace(0.6, 6.1 * math.pi, 170)]
    P = [p for p in P if np.linalg.norm(p) < 1130]
    w.rod(P, 30, 11, 24, lambda i, n: W.BLUE if i % 6 == 5 else W.TEAMS[(i // 6) % 3], normal=_S)
    w.part = "dust"
    rng = np.random.default_rng(SEED + 1)
    for k in range(210):                                         # scales shaken loose, drifting off in two curling veils
        m, t = (-1, 1)[k % 2], (k + 0.5) / 210
        a = m * (0.95 + 2.05 * t)
        p = around(a) * (770 + 170 * math.sin(7 * t)) + UP * (-420 + 900 * t + 90 * math.sin(11 * t + m)) + rng.normal(0, 34, 3)
        if 470 < np.linalg.norm(p) < 1140:
            w.plate(p, W.unit(rng.normal(size=3)), W.unit(rng.normal(size=3)), (13, 4, 21), W.TEAMS[(k // 14) % 3] if k % 7 else W.BLUE)


def within(w):
    """Old threads and spent skin on the core, wound the way it turned as it worked itself free."""
    w.part = "winding"
    for arm in range(6):
        P = []
        for t in np.linspace(0, 1, 120):
            th = 0.22 + 2.70 * t
            a = arm * math.tau / 6 + 5.2 * t + 0.25 * math.sin(9 * t + arm)
            P.append((UP * math.cos(th) + around(a) * math.sin(th)) * (452 + 7 * math.sin(20 * t + arm)))
        w.rod(P, 17, 5, 29, lambda i, n, arm=arm: W.BLUE if i % 8 == 7 else W.TEAMS[(arm + i // 24) % 3], normal=lambda p: p)
    w.part = "strut"
    for k in range(30):                                          # threads that still tie the case to the core
        a, h = k * W.GOLDEN, -560 + 38 * k
        if split(a, h):
            continue
        q = case(a, h, -14)
        d = W.unit(q)
        if np.linalg.norm(q) < 500:
            continue
        w.rod([d * 440, (d * 440 + q) / 2 + np.cross(d, UP) * 16, q], 7, 6, 27, W.TEAMS[k % 3], normal=UP)
        w.sow(q - d * 6 + UP * 40, -d, W.BASKET)
    for k, d in enumerate(W.fibonacci(48)):
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def build(w):
    shell(w)
    silk(w)
    for m in (-1, 1):
        wing(w, m)
    feelers(w)
    within(w)
    a, b, c = W.TEAMS
    # the old body, the wing cases and what is coming out of them
    D.paint(w, ring=c, wingcase=b, wing=a, barb=a, antenna=a, tongue=a, winding=a, strut=a, silk=a, dust=a, edge=c, stud=c)
    B.plots(w, W.WATER, 8, air=(960, 1090))


SHOTS = {
    "whole": {"pos": (_F * 1900 + _S * 1150 + UP * 150).tolist(), "target": (UP * 60).tolist(), "fov": 56},
    "split": {"pos": (_F * 1360 - UP * 420 + _S * 120).tolist(), "target": (-UP * 230).tolist(), "fov": 70},
    "within": {"pos": (around(1.9) * 525 - UP * 60).tolist(), "target": (around(0.8) * 560 - UP * 160).tolist(), "fov": 92},
    "back": {"pos": (-_F * 1450 + _S * 700 + UP * 520).tolist(), "target": (UP * 120).tolist(), "fov": 60},
}
FLORA = [
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.8},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.7},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "MapLichen", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Willow", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Space"), ("Dragonfly", "Time"), ("Beetle", "Mass"), ("Wisp", "Time"), ("Weaver", "Charge"))]
HIVES = []
