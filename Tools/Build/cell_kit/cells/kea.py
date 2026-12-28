"""A kea standing on the front of somebody's car with one of the wipers in its beak, and the core for the headlamp.

It has already done the rubber round the windscreen.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kea"
SEED = 1274
NAME = "You Left It at the Bottom of the Mountain"
DESCRIPTION = "It is a parrot that lives in the snow, and there's nothing to do in the snow. So it is always so pleased when somebody comes. You went off up the path with your sandwiches. It has had the wipers, and the rubber from round the window, and the aerial, and it has let down one of the tyres to hear the noise. It doesn't want any of it. When you come back it'll be on the roof, looking after things."
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Whatkeptyou", "cytoplasm": ("Snowflake", "even"), "sky": "Pumpjacks"}
ORIGIN = {
    "maker": "a living kea at a car park in the mountains",
    "today": "a creature that lives where it is cold and empty",
    "needs": "a creature that is clever and has nothing to do",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, SNOW, KEA = W.TEAMS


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


def kea(w):
    P = curve([at(-560, 600, -120), at(-380, 700, -40), at(-60, 760, 60), at(230, 800, 150), at(330, 800, 220)], 650, 1040, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 96), (0.35, 178), (0.7, 160), (1, 116)], [(0, 90), (0.35, 160), (0.7, 156), (1, 116)], back=Y)
    skin(w, b, n, 40, 28, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 7 == 0 else KEA))
    c = at(430, 730, 330); f = W.unit(at(0.50, -0.60, 0.62)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (140, 140, 150), 200, (38, 24, 38), lambda q, d: W.BLUE if q % 12 == 0 else KEA)
    U = [c + f * 120 + u * 26, c + f * 210 + u * 24, c + f * 285 - u * 26, c + f * 320 - u * 105, c + f * 312 - u * 170]; w.part = "bill"
    w.rod([hold(p, 474, 1145) for p in W.resample(np.array(U), 25)], 62, 46, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SNOW, normal=u, taper=lambda t: 1.15 - 0.8 * t)
    w.rod([hold(c + f * (120 + 24 * i) - u * (62 + 5 * i), 474, 1145) for i in range(4)], 50, 34, 24, SNOW, normal=u)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.84 + f * 0.48 + u * 0.24); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 136, 474, 1140), (a_, b_, n_), (42, 42, 26), 20, (27, 20, 27), W.BLUE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 138 + (a_ * math.cos(t) + b_ * math.sin(t)) * 62, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), SNOW)
        for row in range(5):                                               # wings half shut, scalloped
            for j in range(11 - row):
                s_ = 0.86 - 0.075 * j - 0.02 * row; f_ = m * (0.45 + 0.36 * row); p = b.at(max(0.02, s_), f_, 28 + 6 * (5 - row)); o = b.out(max(0.02, s_), f_); g = W.unit(b.path(max(0, s_ - 0.04)) - b.path(max(0.04, s_))); w.part = "wing"
                w.plate(hold(p, 560, 1130), o, g, (56, 17, 60), KEA)
                w.plate(hold(p + g * 40 + o * 9, 560, 1130), o, g, (50, 17, 16), W.BLUE)
        L = curve([at(-150, 620, m * 90), at(-120, 560, m * 210 + 30), at(-60, 500, m * 260 + 60)], 560, 1000, 27); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 80), (1, 34)], [(0, 80), (1, 34)], back=Z), k, 28, 19, lambda s_, f_, i, q: ("leg", KEA if i < k * 0.6 else SNOW))
        for a in (-0.35, 0.35, math.pi - 0.35, math.pi + 0.35):
            g = at(math.cos(a), -0.12, math.sin(a)); w.part = "toe"
            w.rod([hold(L[-1] + g * (18 + 26 * j) - Y * (8 + 4 * j * (j > 2)), 474, 1130) for j in range(5)], 28, 28, 25, lambda j, *_: W.BLUE if j == 4 else SNOW)
    for j in range(7):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(-0.86, -0.42, (j - 3) * 0.10)) * (16 + 32 * i), 560, 1130) for i in range(10 - abs(j - 3) // 2)], 36, 17, 32, lambda i, *_: W.BLUE if i in (7, 8) else KEA, normal=W.unit(Y * 0.86 - X * 0.42))
    o = c + f * 262 - u * 60; g = W.unit(at(0.78, 0.42, 0.10)); w.part = "wiper"          # one wiper, crossways, still trying
    w.rod([hold(o + g * 30 * i + Y * 0.7 * i * i * (1 if i > 0 else -1), 474, 1140) for i in range(-9, 12)], 22, 26, 29, lambda i, *_: W.BLUE if i % 4 == 3 else CAR, normal=Z)
    w.rod([hold(o + g * 30 * i + Y * (0.7 * i * abs(i)) - u * 34, 474, 1140) for i in range(-8, 11)], 12, 34, 28, SNOW, normal=Z)


def car(w):
    """The front corner of a small car, with the core for one of its eyes."""
    for r in range(4):                                                     # the chrome
        R = 500 + 40 * r; k = int(math.tau * R / 46)
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; w.part = "rim"
            w.plate(at(math.sin(a) * R, math.cos(a) * R - 20, 170 - 34 * r), W.unit(at(math.sin(a) * (0.1 + 0.3 * r), math.cos(a) * (0.1 + 0.3 * r), 1)), W.unit(at(math.cos(a), -math.sin(a), 0)), (35, 24, 41), W.BLUE if r == 1 or q % 9 == 0 else SNOW)
    for i in range(-15, 24):                                               # the wing, the grille and the bumper
        for j in range(-19, 7):
            x, y = 50 * i, 48 * j - 30; d_ = math.hypot(x, y + 20)
            if d_ < 660:
                continue
            z = 60 - 0.00034 * (x + 260) ** 2 * (1 if x < -260 else 0.12) - (0.0011 * (y - 60) ** 2 if y > 60 else 0); p = at(x, y, z); r = np.linalg.norm(p)
            if r > 1110 or r < 560 or y > 330:
                continue
            grille = x > 640 and -520 < y < 60; bump = -780 < y < -640
            if grille and j % 2:
                continue
            w.part = "grille" if grille else "bumper" if bump else "panel"
            w.plate(p + (Z * 70 if bump else -Z * 30 if grille else 0), W.unit(at(-0.35 if x < -260 else 0, 0.25 if y > 60 else 0, 1)), X, (43, 24 if bump or grille else 16, 46), SNOW if bump or grille else W.BLUE if i == -6 or j == 3 else CAR)
    for i in range(-16, 20):                                               # the bonnet, going back under its feet
        for j in range(1, 14):
            x, z = 50 * i, 40 - 58 * j; y = 470 + 0.09 * (40 - z) - 0.00016 * x * x; p = at(x, y, z); r = np.linalg.norm(p)
            if not 520 < r < 1090:
                continue
            w.part = "bonnet"
            w.plate(p, W.unit(at(0.0003 * x, 1, 0.12)), X, (46, 24, 52), W.BLUE if i in (-1, 8) else CAR)
    c = at(-700, -760, -60); w.part = "tyre"                               # flat
    for r in range(3):
        for q in range(26):
            a = q / 26 * math.tau; e = at(math.cos(a), max(-0.62, math.sin(a)), 0); p = c + e * (230 - 44 * r) + Z * 40 * (r == 0)
            if np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(Z + e * (0.6 if r == 0 else 0)), W.unit(np.cross(Z, e)), (40, 26, 46), W.BLUE if r == 1 and q % 2 else SNOW)


def snow(w):
    for q, d in enumerate(W.fibonacci(2700)):
        if d @ Y > -0.70 + 0.06 * math.sin(3 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "snow"
        w.plate(d * (1146 - 20 * (math.sin(9 * (d @ X)) > 0.3)), -d, W.unit(np.cross(d, Z)), (55, 12, 55), W.BLUE if q % 7 == 0 else SNOW)
    for q, (x, z, h) in enumerate(((-420, -860, 620), (120, -960, 780), (560, -820, 540))):                                # what you came for
        for j in range(12):
            t = j / 11; wd = 260 * (1 - t) + 14; k = max(1, int(wd / 40))
            for i in range(-k, k + 1):
                p = at(x + i * 42, -480 + h * t * 1.35, z + 10 * abs(i)); w.part = "mountain"
                w.plate(hold(p, 860, 1125), W.unit(at(0.3 * np.sign(i), 0.3, 1)), Y, (38, 18, h * 0.11), W.BLUE if t > 0.62 or (i + j) % 4 == 0 else SNOW)


def build(w):
    kea(w)
    car(w)
    snow(w)
    B.first(w, "eye", "ring", "bill", "wiper", "head", "toe", "leg", "wing", "body", "tail", "rim", "grille", "bumper", "panel", "bonnet", "tyre", "snow", "mountain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 560, 1000).tolist(), "target": at(480, 660, 380).tolist(), "fov": 94},
    "lamp": {"pos": at(-360, -120, 1100).tolist(), "target": at(-120, 0, 200).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 620, -840).tolist(), "target": at(0, 240, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ram", "Mass"), ("Weta", "Charge"), ("Siskin", "Time"), ("Hobby", "Space"))]
HIVES = []
