"""The front of a red-lipped batfish, and the core is what it's saying.

It isn't very good at swimming.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batfish"
SEED = 1363
NAME = "It Got Dressed for Something"
DESCRIPTION = "It lives at the bottom of the sea round the Galapagos, in the sand, in the gloom, and it has bright red lipstick on. Nobody knows who for. It has given up swimming and it walks, on its fins, on its elbows, very slowly, like somebody crossing a room in new shoes. It's got a horn on its forehead with a little light on it that it lets down in front, to make small things curious. It has a beard. It looks at you as if you'd said something, and you're about to say sorry, and then it goes on past. There was obviously a party. It was a long time ago or it's a long way off. It's going anyway."
SUBJECT = "A red-lipped batfish, Ogcocephalus darwini, from the Galapagos, walking on its fins."
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Goodevening", "cytoplasm": ("Seabed", "even"), "sky": "Thatisabigone"}
ORIGIN = {
    "maker": "living batfish, walking about on the bottom",
    "today": "a creature that has stopped swimming and gone for a walk",
    "needs": "a sea floor that somebody walks on instead of swimming over",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LIPS, SAND, SKIN = W.TEAMS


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


def mouth(w):
    for ring_ in range(4):                                                 # two lips, and they meet at the corners
        for q in range(64):
            t = (q + 0.5 * (ring_ % 2)) / 64 * math.tau; bow = 1 + 0.10 * math.exp(-((t - math.pi / 2 - 0.30) / 0.20) ** 2) + 0.10 * math.exp(-((t - math.pi / 2 + 0.30) / 0.20) ** 2); fat = math.sin(math.pi * (ring_ + 0.5) / 4); r = (372 + 52 * ring_ * (0.55 + 0.45 * abs(math.sin(t)))) * (bow if ring_ > 1 and math.sin(t) > 0 else 1); p = at(r * 1.10 * math.cos(t), r * 0.98 * math.sin(t), 330 + 90 * fat); w.part = "lip"
            w.plate(hold(p, 480, 1130), W.unit(at(math.cos(t) * (ring_ - 1.5), math.sin(t) * (ring_ - 1.5), 1.6)), at(-math.sin(t), math.cos(t), 0), (50, 26, math.tau * r / 64 * 0.94), W.BLUE if (q % 16 == 0) else LIPS)


def face(w):
    """A flat wide body like a dropped kite, going back behind the mouth."""
    for i in range(-17, 18):
        for j in range(-9, 13):
            x, y = 60 * i + (30 if j % 2 else 0), 58 * j; e = abs(x) / 1010 + max(0, y) / 900 + max(0, -y) / 640; r = math.hypot(x / 1.10, y / 0.98); w.part = "skin"
            if r < 556 or (abs(x) / 1060) ** 1.6 + (abs(y) / (900 if y > 0 else 640)) ** 1.6 > 1.0:
                continue
            p = at(x, y, 200 - 170 * min(e, 1.2) ** 2)
            if 480 < np.linalg.norm(p) < 1122:
                w.plate(p, W.unit(at(0.0012 * x, 0.0012 * y, 1)), X, (52, 20, 54), W.BLUE if (i * 5 + j * 3) % 11 == 0 else SAND if (i * i + 5 * j) % 9 == 0 else SKIN)
    for m in (-1, 1):
        c = at(m * 330, 690, 260)
        for r, z, C in ((0, 60, W.BLUE), (30, 54, W.BLUE), (60, 38, LIPS), (90, 14, SKIN), (118, -16, SKIN)):
            k = max(1, int(math.tau * r / 32))
            for q in range(k):
                t = q / k * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "eye"; w.plate(hold(c + o * r + Z * z, 474, 1140), W.unit(Z + o * r / 90), at(-math.sin(t), math.cos(t), 0), (28, 24, 28), C)
        A = curve([at(m * 720, -60, 60), at(m * 960, -180, 160), at(m * 900, -480, 280), at(m * 760, -700, 320)], 560, 1085, 27); k = len(A)      # it walks on these
        V = [(0, 92), (0.35, 66), (0.7, 54), (1, 66)]; a = B.Body(B.path(A), V, V, back=Z); skin(w, a, k, 29, 17, lambda t, f, i, q: ("arm", W.BLUE if i % 5 == 4 else SKIN))
        for j in range(-3, 4):
            d = W.unit(at(m * 0.10 + 0.24 * j, -0.75, 0.55)); w.part = "toe"; w.rod([hold(A[-1] + d * (24 + 25 * i), 474, 1130) for i in range(5)], 24, 16, 24, lambda i, *_: W.BLUE if i == 4 else SKIN)
    for i in range(8):                                                     # horn
        r = 74 - 8 * i
        for q in range(9 if i < 5 else 6):
            k = 9 if i < 5 else 6; t = q / k * math.tau; o = X * math.cos(t) + Z * math.sin(t); w.part = "horn"; w.plate(hold(at(0, 800 + 27 * i, 230 + 12 * i) + o * r, 474, 1140), W.unit(o + Y * 0.3), Y, (math.tau * r / k * 0.88, 18, 26), W.BLUE if i % 3 == 2 else SKIN)
    L = curve([at(0, 860, 340), at(0, 830, 480), at(0, 740, 560), at(0, 690, 570)], 480, 1130, 22); w.part = "lure"      # and the light it lets down
    w.rod(L, 20, 20, 21, lambda i, *_: W.BLUE if i % 3 == 2 else SKIN); ball(w, L[-1] - Y * 48, (X, Y, Z), (36, 36, 36), 20, (24, 22, 24), lambda i, d: W.BLUE if i % 5 == 0 else LIPS)
    for q in range(27):                                                    # a beard
        t = math.pi * (1.16 + 0.68 * q / 26); r = 700; L = 4 + (q * 5) % 4; w.part = "beard"; c = at(r * 1.08 * math.cos(t), r * 0.94 * math.sin(t), 290)
        w.rod([hold(c + W.unit(at(math.cos(t) * 0.4, -1, 0.25)) * 25 * i, 474, 1130) for i in range(L)], 21, 14, 24, lambda i, *_, L=L: W.BLUE if i == L - 1 else SAND)


def floor(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 76 * i, 76 * j; p = at(x, -960 + 20 * math.sin(0.02 * z + 0.4 * math.sin(0.5 * i)), z); w.part = "sand"
            if np.linalg.norm(p) < 1122:
                w.plate(p, W.unit(at(0, 1, -0.3 * math.cos(0.02 * z))), X, (71, 15, 68), W.BLUE if j % 4 == 0 else SAND)
    for q in range(9):                                                     # where it has walked
        m = 1 if q % 2 else -1
        for h in range(3):
            w.part = "step"; w.plate(hold(at(m * 330 + 24 * (h - 1), -915, 330 - 110 * q), 474, 1120), Y, Z, (18, 20, 52), W.BLUE if h == 1 else LIPS)


def build(w):
    mouth(w)
    face(w)
    floor(w)
    B.first(w, "eye", "lure", "horn", "lip", "toe", "arm", "beard", "skin", "step", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "eyes": {"pos": at(-260, 860, 1080).tolist(), "target": at(0, 720, 300).tolist(), "fov": 84},
    "walking": {"pos": at(900, -300, 900).tolist(), "target": at(700, -460, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Isopod", "Space"))]
HIVES = []
