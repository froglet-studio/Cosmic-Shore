"""A ring-tailed lemur sitting in the sun, which is the core, with its arms open.

They do this every morning, all in a row, before anything else. It is called sun worship. It is being cold.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import Bigger, ball, skin
import room
import world as W

KEY = "lemur"
SEED = 701
NAME = "Ten More Minutes"
DESCRIPTION = "A lemur has sat down in front of the sun with its arms out and its stomach showing, and nothing is going to happen until it is warm. The sun is the core. Fly along the striped tail, which goes right round everything, over the soles of its feet, and up into its face. Do not stand in the light."
PARTS = {"nucleus": "Washer", "membrane": "Walkingthedog", "cytoplasm": ("Swingby", "even"), "sky": "Warmerbynow"}
ORIGIN = {
    "maker": "a living lemur and a cold night",
    "today": "no creature is any different in the morning",
    "needs": "a warm up: a creature that is slow until it has sat close to the core with its arms open for a while, and very quick for the rest of the day",
}
Y = W.unit(np.array([0.0, 0.99, 0.10]))
Z = W.unit(np.array([-0.10, 0.0, -0.99]) - Y * (np.array([-0.10, 0.0, -0.99]) @ Y))
X = np.cross(Y, Z)
PALE, DARK, FUR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


def fluff(w, part, body, rows, pane, dom, sd, thick=17):
    w.part = part
    B.tufts(w, body, rows, pane, dom, along=1, out=0.12, long=1.5, thick=thick, seed=sd)


def head(w):
    c = at(0, 672, 210)
    w = Bigger(w, c, 1.24)
    look = W.unit(Z * 0.76 - Y * 0.65)
    up = W.unit(Y - look * (Y @ look))
    ax = (X, up, look)
    for m in (-1, 1):
        e = c + X * m * 108 + up * 34 + look * 170
        o = W.unit(X * m * 0.42 + look * 0.95 + up * 0.08)
        w.part = "eye"
        w.plate(e + o * 44, o, up, (24, 15, 26), W.BLUE)
        w.ring(e + o * 32, o, 38, 32, 20, 10, FUR, face="axis")
        w.part = "patch"
        w.ring(e + o * 14, o, 74, 34, 20, 14, DARK, face="axis")
        w.part = "ear"
        q = c + X * m * 200 + up * 170 - look * 20
        d = W.unit(X * m * 0.62 + up * 0.8)
        n = W.unit(look + X * m * 0.25)
        n = W.unit(n - d * (n @ d))
        s_ = np.cross(d, n)
        for i in range(4):
            wd = (120, 132, 104, 56)[i]
            for t in (-1, 1):
                w.plate(q + d * (10 + 46 * i) + s_ * t * wd / 4, W.unit(n + s_ * t * 0.4), d, (wd / 2 * 0.9, 17, 42), PALE)
        w.part = "whisker"
        for j in range(3):
            g = W.unit(X * m + up * 0.3 * (j - 1) + look * 0.1)
            w.rod([hold(c + look * 222 - up * 90 + X * m * 58 + g * e_, 480, 1130) for e_ in (10, 58, 106, 150)], 10, 9, 44, W.BLUE, normal=look)
    w.part = "nose"
    ball(w, c + look * 276 - up * 84, ax, (36, 28, 28), 24, (23, 12, 21), DARK, lambda d: d[2] > -0.4)
    k = w.k
    snout = B.Body(B.path([c + (look * 120 - up * 62) * k, c + (look * 196 - up * 80) * k, c + (look * 256 - up * 86) * k], 20), [(0, 92 * k), (0.6, 58 * k), (1, 40 * k)], [(0, 76 * k), (0.6, 48 * k), (1, 32 * k)], back=up)
    skin(w.w, snout, 7, 33, 16, lambda s, f, i, q: ("snout", DARK if s > 0.8 else PALE))
    w.part = "mask"
    for q, d in enumerate(W.fibonacci(330)):
        if d[2] < -0.75 or d[1] < -0.86:
            continue
        out = W.unit(X * d[0] / 212 + up * d[1] / 196 + look * d[2] / 186)
        cap = d[1] > 0.62 or d[2] < -0.05
        w.part = "cap" if cap else "mask"
        w.plate(c + X * d[0] * 212 + up * d[1] * 196 + look * d[2] * 186, out, W.unit(up - out * (up @ out) + X * 1e-3), (33, 17, 34), FUR if cap else PALE)


def limbs(w):
    for m in (-1, 1):
        # arms open, and resting on the knees
        arm = B.Body(B.path([hold(p, 520, 1090) for p in B.bezier([at(m * 230, 540, -160), at(m * 700, 520, -60), at(m * 960, 230, 160), at(m * 800, -100, 470)], 40)], 30), [(0, 116), (0.4, 78), (1, 50)], [(0, 116), (0.4, 78), (1, 46)], back=Z)
        fluff(w, "arm", arm, 22, 42, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else FUR, 3 + m)
        c, g = arm.path(1.0), W.unit(arm.path(1.0) - arm.path(0.94))
        up = W.unit(Y * 0.8 + Z * 0.5 - g * ((Y * 0.8 + Z * 0.5) @ g))
        s_ = np.cross(up, g)
        w.part = "hand"
        ball(w, c + g * 46, (s_, up, g), (58, 28, 58), 34, (30, 14, 30), DARK)
        for j in range(5):
            a = (j - 2) * 0.42 if j < 4 else -1.35
            d = W.unit(g * math.cos(a) + s_ * m * math.sin(a))
            w.rod([hold(c + g * 46 + d * e + up * 0.0016 * e * e, 480, 1125) for e in (74, 106, 138, 168)], 22, 21, 31, DARK, normal=up)
        # legs apart, soles to the front
        leg = B.Body(B.path([hold(p, 560, 1080) for p in B.bezier([at(m * 210, -640, -260), at(m * 800, -640, -140), at(m * 950, -420, 330), at(m * 470, -760, 520)], 40)], 30), [(0, 170), (0.4, 122), (1, 58)], [(0, 170), (0.4, 122), (1, 54)], back=Z)
        fluff(w, "leg", leg, 22, 46, lambda s, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else FUR, 7 + m)
        c = at(m * 420, -760, 600)
        n = W.unit(Z * 0.9 + Y * 0.45)
        g = W.unit(Y * 0.7 + X * m * 0.55 - n * ((Y * 0.7 + X * m * 0.55) @ n))
        s_ = np.cross(n, g)
        w.part = "sole"
        ball(w, c, (s_, n, g), (72, 34, 128), 80, (32, 14, 34), DARK)
        for j in range(5):
            a = (j - 2) * 0.24 if j < 4 else -1.0 * m
            d = W.unit(g * math.cos(a) + s_ * math.sin(a))
            w.rod([hold(c + d * e, 480, 1125) for e in (146, 176, 204)], 25, 22, 28, DARK, normal=n)
    chest = B.Body(B.path(B.bezier([at(0, 600, -120), at(0, 420, -560), at(0, -260, -640), at(0, -700, -340)], 30), 24), [(0, 190), (0.4, 330), (0.8, 380), (1, 250)], [(0, 130), (0.5, 150), (1, 130)], back=-Z)
    def front(s, f, i, q):
        return PALE if abs(f) > 1.5 else W.BLUE if (3 * i + 5 * q) % 13 == 0 else FUR
    fluff(w, "chest", chest, 25, 54, front, 11)


def tail(w):
    """Thirteen dark rings and thirteen pale ones. It is longer than the lemur."""
    P = [at(-60, -760, -470)]
    for a in np.linspace(-2.7, 2.2, 60):
        r = 985 - 30 * math.sin(2 * a)
        z = -330 + 120 * math.sin(a * 0.9)
        P.append(at(r * math.sin(-a), r * math.cos(a), z))
    path = B.path([hold(p, 560, 1050) for p in P], 80)
    t = B.Body(path, [(0, 58), (0.2, 78), (0.8, 84), (0.97, 60), (1, 26)], [(0, 58), (0.2, 78), (0.8, 84), (0.97, 60), (1, 26)], back=Z)
    fluff(w, "tail", t, 104, 44, lambda s, f, i, q: (PALE if i // 4 % 2 else DARK) if i < 100 else DARK, 17, 18)


def build(w):
    head(w)
    limbs(w)
    tail(w)
    B.first(w, "eye", "patch", "nose", "ear", "snout", "whisker", "mask", "cap", "hand", "sole", "arm", "leg", "tail", "chest")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1160).tolist(), "target": at(0, 20, 0).tolist(), "fov": 110},
    "face": {"pos": at(110, 700, 1050).tolist(), "target": at(0, 700, 200).tolist(), "fov": 84},
    "tail": {"pos": at(900, 560, 480).tolist(), "target": at(300, 300, -200).tolist(), "fov": 104},
    "feet": {"pos": at(-160, -420, 1090).tolist(), "target": at(0, -640, 300).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Baobab", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lemur", "Mass"), ("Lemur", "Time"), ("Chameleon", "Charge"), ("Moth", "Space"))]
HIVES = []
