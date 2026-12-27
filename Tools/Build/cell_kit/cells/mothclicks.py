"""A bat and a moth going round the core in the dark, and the moth is shouting back.

He thought there were eleven of them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mothclicks"
SEED = 1362
NAME = "It Can Do His Voice"
DESCRIPTION = "He can't see it, he can hear it. He shouts, and listens to what comes back, and that's how big it is and that is how far away, and in a moment he'll have it. He's shouting faster and faster. Then the moth starts. It has a little drum in its side, and it clicks, about four thousand times a second, all over the top of him, and now he can hear eleven moths. Or a wall. Or nothing. He goes straight past with his mouth open and gets a mouthful of dark. They've been having this argument for sixty-five million years, up there, over your garden, at the tops of their voices. You can't hear any of it."
SUBJECT = "A bat echolocating at a tiger moth which jams its sonar with ultrasonic clicks."
PARTS = {"nucleus": "Vampire", "membrane": "Underthebed", "cytoplasm": ("Lamplight", "even"), "sky": "Nearmoon"}
ORIGIN = {
    "maker": "a living bat and a tiger moth, both out late",
    "today": "a creature that hunts by shouting and one that shouts back",
    "needs": "a dark that is full of a noise nobody else can hear",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SOUND, MOTH, BAT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


def bat(w):
    """Coming down over the top of the core with both arms out, which is what his wings are."""
    c = at(40, 720, 130); w.part = "bat"
    for i in range(12):
        r = [46, 84, 104, 112, 112, 108, 100, 90, 78, 62, 46, 26][i]; k = max(8, int(math.tau * r / 40))
        for q in range(k):
            t = q / k * math.tau; o = X * math.cos(t) + Z * math.sin(t) * 0.8; w.plate(hold(c + Y * (30 * i - 60) + o * r, 474, 1130), o, Y, (math.tau * r / k * 0.88, 16, 27), W.BLUE if (q + 3 * i) % 10 == 0 else BAT)
    h = c + at(0, -120, 40); w.part = "head"; ball(w, h, (X, Y, Z), (82, 74, 78), 80, (27, 19, 27), lambda i, d: W.BLUE if i % 9 == 0 else BAT)
    for m in (-1, 1):
        for i in range(8):                                                 # ears nearly as long as he is
            hw = [1, 2, 2, 2, 2, 1, 1, 0][i]
            for j in range(-hw, hw + 1):
                w.part = "ear"; w.plate(hold(h + at(m * (70 + 21 * i), 40 + 17 * i, 50 - 3 * i) + W.unit(at(-0.6 * m, 0.8, 0)) * 23 * j, 474, 1130), Z, W.unit(at(0.78 * m, 0.62, 0)), (21, 17, 23), W.BLUE if j == 0 and i % 2 else BAT)
        w.part = "eye"; w.plate(hold(h + at(34 * m, 16, 84), 474, 1130), Z, Y, (17, 22, 17), SOUND)
        for j in range(3):
            w.part = "tooth"; w.plate(hold(h + at(m * (10 + 17 * j), -52 + 4 * j, 78), 474, 1130), Z, Y, (13, 19, 26), SOUND)
        S = c + at(100 * m, 150, 0); W1 = c + at(430 * m, 190, -30); tips = [at(m * 930, 520, 0), at(m * 960, 130, 30), at(m * 800, -140, 60), at(m * 590, 150, 90)]; root = c + at(80 * m, -20, 30)
        w.part = "arm"; w.rod([hold(v, 474, 1125) for v in W.resample(np.array([S, W1]), 27)], 38, 34, 26, lambda i, *_: W.BLUE if i % 5 == 4 else BAT)
        F = [curve([W1, (W1 + T_) / 2 + at(m * 44, 56, 0), T_], 480, 1118, 27) for T_ in tips]
        for Q in F:                                                        # four fingers, and the skin between them
            w.rod(Q, 25, 23, 26, lambda i, *_: W.BLUE if i % 5 == 4 else BAT)
        edges = F + [np.array([hold(S + (root - S) * t, 474, 1125) for t in np.linspace(0, 1, 14)])]
        for a, b_ in zip(edges[:-1], edges[1:]):
            for s in np.arange(0.10, 0.99, 0.085):
                p0, p1 = a[int(s * (len(a) - 1))], b_[int(s * (len(b_) - 1))]; d = np.linalg.norm(p1 - p0); k = int(d / 40)
                for j in range(1, k):
                    p = p0 + (p1 - p0) * j / k; w.part = "skin"
                    if 480 < np.linalg.norm(p) < 1122:
                        w.plate(p - Z * 12, Z, W.unit(p1 - p0), (30, 12, 35), W.BLUE if (j + int(s * 12)) % 4 == 0 else BAT)


def moth(w):
    """Underneath, wings open, with its eyespots and its drum."""
    c = at(-60, -650, 180)
    for i in range(11):
        r = [40, 54, 62, 62, 60, 56, 50, 43, 35, 26, 16][i]; k = max(7, int(math.tau * r / 30)); w.part = "moth"
        for q in range(k):
            t = q / k * math.tau; o = Y * math.cos(t) + Z * math.sin(t); w.plate(hold(c + X * (130 - 30 * i) + o * r, 474, 1130), o, X, (math.tau * r / k * 0.88, 19, 27), W.BLUE if i % 3 == 2 else MOTH)
    for m in (-1, 1):
        w.part = "feeler"; w.rod([hold(c + at(140 + 21 * i, 40 + 5 * i, m * (22 + 15 * i)), 474, 1130) for i in range(9)], 36, 13, 20, lambda i, *_: W.BLUE if i % 2 else MOTH)
        w.part = "eye"; w.plate(hold(c + at(146, 22, 34 * m), 474, 1130), W.unit(at(1, 0.5, m)), Y, (26, 22, 26), SOUND)
        for L, a0, h in ((390, 0.42, 128), (300, -0.62, 128)):               # fore wing and hind wing
            d = W.unit(at(math.sin(a0), 0.30, m * math.cos(a0))); e = W.unit(np.cross(d, Y)); n = int(L / 30)
            for i in range(n):
                t = (i + 0.5) / n; hw = h * (0.30 + 0.70 * math.sin(math.pi * min(1, 0.15 + 0.75 * t))); k = max(2, int(2 * hw / 32))
                for j in range(k):
                    y = -hw + 2 * hw * (j + 0.5) / k; p = c + d * (54 + 30 * i) + e * y; r_ = math.hypot(30 * i - L * 0.62, y); w.part = "wing"
                    if 480 < np.linalg.norm(p) < 1125:
                        w.plate(p, W.unit(np.cross(d, e)), d, (2 * hw / k * 0.88, 15, 27), SOUND if r_ < 34 else W.BLUE if r_ < 62 or j in (0, k - 1) else MOTH)


def noise(w):
    for q in range(5):                                                     # his, in rings, getting closer together
        r = 150 + 80 * q; c = at(40, 640 - 26 * q, 330 + 40 * q); k = int(math.tau * r / 40); w.part = "shout"
        for i in range(k):
            t = i / k * math.tau; p = c + X * r * math.cos(t) + Z * 0.4 * r * math.sin(t) + Y * 0.45 * r * math.sin(t)
            if 480 < np.linalg.norm(p) < 1122 and i % 5 < 4 and math.sin(t) < -0.25:
                w.plate(p, Z, at(-math.sin(t), 0.45 * math.cos(t), 0), (17, 17, 35), W.BLUE if i % 5 == 0 else SOUND)
    for q in range(190):                                                   # and its, all over the place
        a = math.pi * (1.02 + 0.96 * ((q * 0.618) % 1)); r = 500 + 560 * ((q * 0.7549) % 1); z = -300 + 800 * ((q * 0.5698) % 1); p = at(r * math.cos(a), r * math.sin(a) * 0.9 + 60, z); w.part = "click"
        if 490 < np.linalg.norm(p) < 1115:
            w.plate(p, W.unit(at(math.sin(q), math.cos(q), 1)), W.unit(at(math.cos(q * 2.0), math.sin(q * 2.0), 0)), (17, 17, 44), W.BLUE if q % 4 == 0 else SOUND)
    for q in range(15):                                                    # the garden
        x = -910 + 130 * q; Q = [at(x + 12 * math.sin(i * 0.8 + q), -1010 + 28 * i, -430) for i in range(9 + q % 5)]; Q = [v for v in Q if 500 < np.linalg.norm(v) < 1118]; w.part = "hedge"
        if len(Q) > 3:
            w.rod(Q, 25, 23, 27, lambda i, *_: W.BLUE if i % 4 == 3 else BAT)
            for i in range(1, len(Q)):
                for m in (-1, 1):
                    w.plate(hold(Q[i] + X * m * 38, 474, 1125), Z, W.unit(at(m, 0.5, 0)), (30, 14, 44), W.BLUE if i % 3 == 0 else BAT)


def build(w):
    bat(w)
    moth(w)
    noise(w)
    B.first(w, "eye", "tooth", "head", "ear", "feeler", "moth", "wing", "bat", "arm", "skin", "shout", "click", "hedge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bat": {"pos": at(-160, 520, 1100).tolist(), "target": at(40, 680, 150).tolist(), "fov": 84},
    "moth": {"pos": at(160, -360, 1000).tolist(), "target": at(-60, -640, 180).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
