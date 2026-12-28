"""Toads crossing a road in the rain past a warning sign, with the core in the middle of the sign.

One of them has got a lift.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "toadcrossing"
SEED = 1309
NAME = "They Were Here Before the Road"
DESCRIPTION = "It is the first warm wet night of the year, and every toad in the wood has got up and is walking to the pond where it was born. The road was put in afterwards. Nobody asked them. So eleven people have come out in the rain with torches and buckets, and they pick them up on this side and put them down on that side, and write down how many. It was four hundred and six last night. Some of them are carrying another one, and those count as two."
SUBJECT = "A toad patrol: common toads migrating over a road to their breeding pond, helped by volunteers with buckets, past a toad crossing warning sign."
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Riverbank", "cytoplasm": ("Leapyear", "streams"), "sky": "Croakers"}
ORIGIN = {
    "maker": "living toads on their way to a pond",
    "today": "a creature that walks to where it was born, whatever is in the way",
    "needs": "a road that somebody has to be carried over",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SIGN, ROAD, TOAD = W.TEAMS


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


def sign(w):
    V = [at(0, 1010, 0), at(-875, -505, 0), at(875, -505, 0)]                # a red triangle, and the core for what is in it
    for z in (-34, 34):
        for a, b in zip(V, V[1:] + V[:1]):
            g = W.unit(b - a); L = np.linalg.norm(b - a); n = W.unit(at(0, 0, 1)); inn = W.unit(-(a + b) / 2)
            for row in range(4):
                e0 = 40 + 50 * row; k = int((L - 2 * e0) / 47)
                for i in range(k + 1):
                    p = a + g * (e0 + (L - 2 * e0) * i / k) + inn * (4 + 34 * row) - inn * 40; w.part = "sign" if row else "rim"
                    if np.linalg.norm(p) > 446:
                        w.plate(p + Z * z, n * (1 if z > 0 else -1), g, (32, 22, 44), W.BLUE if row in (0, 3) else SIGN)
    for m in (-1, 1):
        w.part = "post"
        w.rod([at(560 * m, -570 - 31 * i, -30) for i in range(5)], 52, 52, 31, lambda i, *_: W.BLUE if i % 2 else SIGN)


def road(w):
    for i in range(-15, 16):
        for j in range(-9, 13):
            p = at(62 * i, -640 - 0.00010 * (62 * i) ** 2, 62 * j); line = abs(i) < 14 and j in (-7, 11); dash = j == 2 and i % 4 < 2
            if 480 < np.linalg.norm(p) < 1130:
                w.part = "line" if line or dash else "road"
                w.plate(p, Y, X, (57, 24, 57), W.BLUE if line or dash else ROAD)
    for q in range(26):                                                    # puddles, with rings in them where it is raining
        a = q * W.GOLDEN; r = 300 + 600 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -605, 60 + 0.6 * r * math.sin(a)); w.part = "ripple"
        for k in range(10):
            t = k / 10 * math.tau; x = p + at(math.cos(t), 0, math.sin(t)) * 44
            if 480 < np.linalg.norm(x) < 1120:
                w.plate(x, Y, at(-math.sin(t), 0, math.cos(t)), (13, 16, 25), W.BLUE)


def toad(w, o, yaw, k, C, q=0, legs=True):
    f, u = at(math.sin(yaw), 0, math.cos(yaw)), Y; s = np.cross(u, f); P = lambda x, y, z: o + (s * x + u * y + f * z) * k
    f2 = W.unit(f + u * 0.32); u2 = np.cross(f2, s); u2 = u2 if u2 @ Y > 0 else -u2; w.part = "toad"
    ball(w, P(0, 128, -50), (s, u2, f2), (168 * k, 112 * k, 196 * k), int(330 * k * k), (34, 22, 34), lambda i, d: W.BLUE if d[1] < -0.45 or i % 11 == 0 else C)
    for i in range(22):                                                    # warts
        a = i * W.GOLDEN; e = W.unit(s * math.cos(a) * 0.8 + f2 * math.sin(a) + u2 * (0.7 + 0.5 * ((i * 0.7549) % 1))); w.part = "wart"
        w.plate(hold(P(0, 128, -50) + (s * (e @ s) * 180 + u2 * (e @ u2) * 124 + f2 * (e @ f2) * 208) * k, 470, 1150), e, W.unit(np.cross(e, f)), (24, 24, 24), W.BLUE if i % 3 == 0 else C)
    c = P(0, 196, 118); w.part = "head"
    ball(w, c, (s, u, f), (142 * k, 84 * k, 112 * k), int(190 * k * k), (31, 22, 31), lambda i, d: W.BLUE if d[1] < -0.35 else C)
    for i in range(-6, 7):                                                 # a long flat mouth, turned down at the ends
        t = i / 6 * 1.25; w.part = "mouth"
        w.plate(hold(c + (s * math.sin(t) * 154 + f * math.cos(t) * 124 - u * (14 + 16 * (i / 6) ** 2)) * k, 470, 1155), s * math.sin(t) + f * math.cos(t), s * math.cos(t) - f * math.sin(t), (15, 20, 27 * k), SIGN)
    for m in (-1, 1):
        e = W.unit(s * m * 0.62 + f * 0.62 + u * 0.35); a_ = W.unit(np.cross(u, e)); b_ = np.cross(e, a_); c2 = c + (s * m * 92 + u * 76 + f * 42) * k
        for r_, cnt, wd in ((52, 11, 20), (32, 8, 18)):
            for i in range(cnt):
                t = i / cnt * math.tau; w.part = "iris"
                w.plate(hold(c2 + e * (32 if r_ == 52 else 42) * k + (a_ * math.cos(t) + b_ * math.sin(t)) * r_ * k, 470, 1158), e, -a_ * math.sin(t) + b_ * math.cos(t), (wd, 22, math.tau * r_ * k / cnt * 0.88), C if r_ == 52 else SIGN)
        w.part = "pupil"
        w.plate(hold(c2 + e * 48 * k, 470, 1160), e, a_, (17 * k, 24, 38 * k), W.BLUE)
        if not legs:
            w.part = "arm"
            w.rod([hold(P(m * (150 - 12 * i), 118 - 24 * i, 90 + 16 * i), 474, 1140) for i in range(4)], 30 * k, 32 * k, 28, C)
            continue
        st = 34 * m * (1 if q % 2 else -1); w.part = "arm"
        w.rod([hold(x, 474, 1140) for x in W.resample(np.array([P(m * 130, 150, 78), P(m * 196, 96, 110 + st), P(m * 186, 14, 128 + st)]), 27)], 52 * k, 50 * k, 27, lambda i, *_: W.BLUE if i == 3 else C)
        w.part = "thigh"
        ball(w, P(m * 178, 86, -118), (s, u, f), (62 * k, 78 * k, 112 * k), int(74 * k * k), (30, 21, 30), lambda i, d: W.BLUE if i % 6 == 0 else C)
        for a, zf in ((186, 128 + st), (214, -30)):
            for t in (-0.6, 0, 0.6):
                w.part = "toe"
                w.rod([hold(P(m * a, 4, zf) + W.unit(f * math.cos(t) + s * (math.sin(t) + 0.25 * m)) * (26 + 25 * i) * k, 474, 1140) for i in range(3)], 20, 20, 25, C)


def bucket(w):
    c = at(-690, -605, 330)
    for h in range(8):
        r = 118 + 7 * h
        for i in range(22):
            t = i / 22 * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "bucket"
            w.plate(hold(c + o * r + Y * 33 * h, 474, 1140), o, Y, (math.tau * r / 22 * 0.92, 20, 31), W.BLUE if h in (0, 7) else SIGN)
    w.part = "handle"
    w.rod([hold(c + Y * (250 + 150 * math.sin(t)) + X * 176 * math.cos(t) - Z * 40 * math.sin(t), 474, 1140) for t in np.linspace(0.05, math.pi - 0.05, 17)], 18, 20, 30, lambda i, *_: W.BLUE if 6 < i < 10 else SIGN)


def build(w):
    toad(w, at(470, -605, 330), -0.30, 1.22, TOAD)
    toad(w, at(462, -370, 230), -0.30, 0.66, TOAD, legs=False)             # one of them has got a lift
    toad(w, at(-150, -605, 510), 0.12, 0.98, TOAD, 1)
    toad(w, at(-420, -605, -420), -0.4, 0.95, TOAD)
    toad(w, at(300, -605, -470), 0.3, 0.90, TOAD, 1)
    toad(w, at(-685, -500, 330), 0.45, 0.70, TOAD, legs=False)
    bucket(w)
    sign(w)
    road(w)
    B.first(w, "pupil", "iris", "mouth", "wart", "head", "toe", "arm", "thigh", "toad", "handle", "bucket", "rim", "sign", "post", "line", "ripple", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, -230, 1060).tolist(), "target": at(420, -450, 400).tolist(), "fov": 84},
    "bucket": {"pos": at(-900, -160, 680).tolist(), "target": at(-640, -500, 300).tolist(), "fov": 84},
    "behind": {"pos": at(420, 300, -1040).tolist(), "target": at(0, -100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Mass"), ("TreeFrog", "Time"), ("Hedgehog", "Space"), ("Moth", "Charge"))]
HIVES = []
