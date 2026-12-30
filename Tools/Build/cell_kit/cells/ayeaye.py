"""An aye-aye on a bough at night, tapping on the core with the one long finger and listening to what comes back.

It finds grubs in wood by the sound. The finger is as thin as a wire, and goes in after them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "ayeaye"
SEED = 839
NAME = "Knock, Knock"
DESCRIPTION = "An aye-aye has one finger that is longer and thinner than all the rest, and it is tapping on the core with it. It is listening for a hollow place, with something in it. Fly along the finger to the tip, up the arm to the ears, which you could land in, and away down the tail, which is bigger than the rest of it put together."
PARTS = {"nucleus": "Chameleon", "membrane": "Goodevening", "cytoplasm": ("Tracks", "even"), "sky": "Storyontopofstory"}
ORIGIN = {
    "maker": "a living aye-aye and a grub that ought to keep quiet",
    "today": "a creature finds a crystal by seeing it",
    "needs": "a listener: a creature that taps on things, and finds what is hidden inside by how they ring",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARK, FUR, EAR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def fluff(w, part, body, rows, pane, dom, sd, thick=7):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=1, out=0.12, long=1.5, thick=thick, seed=sd)



def head(w):
    c = at(-440, 420, 370)
    w = Bigger(w, c, 1.16)
    look = W.unit(X * 0.42 - Y * 0.42 + Z * 0.80)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    ax = (s_, up, look)
    for m in (-1, 1):
        e = c + s_ * m * 86 + up * 30 + look * 136
        o = W.unit(s_ * m * 0.45 + look * 0.92 + up * 0.1)
        w.part = "eye"
        w.plate(e + o * 40, o, up, (24, 14, 26), W.BLUE)
        w.ring(e + o * 28, o, 40, 34, 20, 10, EAR, face="axis")
        w.part = "patch"
        w.ring(e + o * 8, o, 76, 30, 18, 14, FUR, face="axis")
        w.part = "ear"                                                     # big enough to land in
        q = c + s_ * m * 140 + up * 96 - look * 30
        d = W.unit(s_ * m * 0.80 + up * 0.72)
        n = W.unit(look + s_ * m * 0.15)
        n = W.unit(n - d * (n @ d))
        v = np.cross(d, n)
        for i in range(7):
            wd = 128 * math.sin(math.pi * (0.20 + 0.72 * (i + 0.5) / 7)) ** 0.7
            for j in range(5):
                t = (j + 0.5) / 5 * 2 - 1
                w.plate(q + d * (24 + 31 * i) + v * t * wd + n * (46 * t * t), W.unit(n - v * t * 0.7), d, (wd * 0.36, 44, 28), FUR if j in (0, 4) or i == 6 else W.BLUE if j == 2 else EAR)
        w.part = "whisker"
        for j in range(3):
            g = W.unit(s_ * m + up * 0.3 * (j - 1) + look * 0.2)
            w.rod([hold(c + look * 190 - up * 70 + s_ * m * 50 + g * e_, 480, 1130) for e_ in (10, 58, 106)], 9, 8, 44, W.BLUE, normal=look)
    w.part = "nose"
    ball(w, c + look * 226 - up * 56, ax, (34, 26, 26), 22, (23, 12, 21), EAR, lambda d: d[2] > -0.4)
    w.part = "tooth"
    w.rod([hold(c + look * 214 - up * (92 + e), 480, 1130) for e in (6, 34)], 34, 20, 27, BARK, normal=look)
    k = w.k
    skin(w.w, B.Body(B.path([c + (look * 100 - up * 40) * k, c + (look * 160 - up * 54) * k, c + (look * 210 - up * 58) * k], 20), [(0, 80 * k), (0.6, 54 * k), (1, 36 * k)], [(0, 68 * k), (0.6, 46 * k), (1, 30 * k)], back=up), 6, 32, 16, lambda s, f, i, q: ("snout", W.BLUE if q % 3 == 0 else BARK))
    w.part = "face"
    ball(w, c, ax, (166, 154, 150), 230, (33, 17, 34), lambda q, d: W.BLUE if q % 9 == 0 else FUR if d[2] < 0.35 or abs(d[0]) < 0.12 and d[1] > 0.2 else BARK, lambda d: d[2] > -0.8)


def animal(w):
    coat = lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else FUR
    fluff(w, "body", B.Body(B.path(B.bezier([at(-600, 430, 60), at(-420, 640, -480), at(300, 640, -640), at(640, 60, -560)], 40), 30), [(0, 130), (0.3, 176), (0.75, 226), (1, 150)], [(0, 120), (0.3, 150), (0.75, 186), (1, 120)], back=Y), 25, 54, coat, 5)
    T = B.bezier([at(660, 0, -560), at(980, -120, -420), at(1000, 560, 60), at(700, 860, 200), at(560, 700, 520)], 60)
    fluff(w, "tail", B.Body(B.path([hold(p, 600, 960) for p in T], 50), [(0, 70), (0.3, 150), (0.7, 168), (1, 40)], [(0, 70), (0.3, 150), (0.7, 168), (1, 40)], back=Z), 30, 52, lambda s, f, i, q: W.BLUE if i % 7 == 0 else FUR, 7)
    def hand(p, d, n, long):
        """Four thin fingers and a thumb. One of them, if asked, much too long."""
        s_ = np.cross(n, d)
        w.part = "palm"
        ball(w, p, (s_, n, d), (54, 36, 60), 34, (31, 24, 31), EAR)
        for j in range(5):
            t = (j - 2) * 0.34
            g = W.unit(d * math.cos(t) + s_ * math.sin(t))
            if long is not None and j == 2:
                continue
            L = (150, 215, 0, 230, 190)[j] if j != 2 else 240
            R = [hold(p + g * (44 + L * u) + n * (52 * math.sin(math.pi * 0.8 * u) - 64 * u * u), 478, 1125) for u in np.linspace(0, 1, 10)]
            w.part = "finger"
            w.rod(W.resample(np.array(R), 34), 38, 40, 33, EAR, normal=n, taper=lambda u: 1.15 - 0.45 * u)
        if long is not None:
            R = B.bezier([p + d * 44, p + d * 190 + n * 170, long + W.unit(long) * 210, long], 24)
            w.part = "the finger"
            R = W.resample(np.array([hold(x, 486, 1125) for x in R]), 32)
            w.rod(R, 27, 27, 31, BARK, normal=n)
            for i in (len(R) // 3, 2 * len(R) // 3):
                w.part = "joint"
                w.ring(R[i], W.unit(R[i + 1] - R[i - 1]), 22, 18, 13, 6, W.BLUE)
            w.part = "ring"                                                # tap, tap
            u = W.unit(long)
            for k in range(4):
                r = 62 + 48 * k
                w.ring(u * (512 - r * r / 1100), u, r, 13, 13, int(math.tau * r / 36), BARK if k % 2 == 0 else W.BLUE)
    limb = lambda name: (lambda s, f, i, q: (name, W.BLUE if i % 5 == 4 else FUR))
    tube(w, (at(-520, 420, -60), at(-900, 300, 160), at(-980, -60, 330), at(-800, -160, 560)), [(0, 84), (0.5, 56), (1, 36)], [(0, 84), (0.5, 56), (1, 36)], 21, 36, limb("arm"), lo=560, thick=9)
    hand(hold(at(-760, -150, 620), 500, 1060), W.unit(X * 0.95 + Z * 0.1 + Y * 0.12), W.unit(Z * 0.8 - X * 0.2 - Y * 0.1), at(-150, 30, 478))
    tube(w, (at(-440, 480, -160), at(-560, 200, -560), at(-620, -260, -560), at(-520, -560, -330)), [(0, 80), (0.5, 52), (1, 36)], [(0, 80), (0.5, 52), (1, 36)], 24, 36, limb("arm"), lo=560, thick=9)
    hand(at(-480, -600, -250), W.unit(X * 0.2 - Y * 0.35 + Z * 0.9), Y, None)
    for m, foot in ((-1, at(240, -640, 170)), (1, at(560, -560, -260))):
        tube(w, (at(560, 60, -500), at(860, -60, -180 + 120 * m), at(900, -460, -100 - 140 * m), foot + X * 60), [(0, 120), (0.4, 78), (1, 40)], [(0, 120), (0.4, 78), (1, 40)], 21, 38, limb("leg"), lo=560, thick=9)
        hand(foot, W.unit(-X * 0.5 - Y * 0.3 + Z * 0.8), Y, None)


def bough(w):
    P = [hold(p, 700, 1000) for p in B.bezier([at(-1000, -500, -160), at(-500, -860, -60), at(300, -860, 0), at(1000, -520, -80)], 40)]
    b = B.Body(B.path(P, 50), [(0, 150), (0.5, 128), (1, 90)], [(0, 150), (0.5, 128), (1, 90)], back=Y)
    skin(w, b, 38, 50, 16, lambda s, f, i, q: ("hole", W.BLUE) if (i * 5 + q * 3) % 23 == 0 else ("bough", BARK))
    for k in range(7):                                                     # leaves, off the ends
        s = 0.05 + 0.15 * k
        p = b.path(s)
        d = W.unit(Z * (1 if k % 2 else -1) * 0.8 - W.unit(p) * -0.4 + X * 0.3 * math.sin(k))
        n = W.unit(np.cross(d, X))
        for i in range(5):
            w.part = "leaf"
            q = p + d * (170 + 50 * i)
            if np.linalg.norm(q) < 1125:
                w.plate(q, n, d, ((44, 76, 86, 66, 30)[i], 14, 46), BARK if i else W.BLUE)


def build(w):
    animal(w)
    head(w)
    bough(w)
    B.first(w, "eye", "nose", "tooth", "patch", "the finger", "joint", "ring", "ear", "whisker", "snout", "face", "finger", "palm", "arm", "leg", "tail", "body", "hole", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-60, 230, 1140).tolist(), "target": at(-20, 0, 0).tolist(), "fov": 114},
    "face": {"pos": at(-280, 380, 1040).tolist(), "target": at(-540, 420, 330).tolist(), "fov": 82},
    "finger": {"pos": at(-620, -420, 900).tolist(), "target": at(-360, 0, 380).tolist(), "fov": 92},
    "tail": {"pos": at(1010, 160, 560).tolist(), "target": at(300, 160, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Baobab", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TravellersPalm", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Longhorn", "Mass"), ("Moth", "Space"), ("Flittermouse", "Time"), ("Lemur", "Charge"))]
HIVES = []
