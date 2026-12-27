"""Straight down on a burrow in the sand, with a shrimp that digs and a goby that looks out, and the core is the hole.

The shrimp is nearly blind.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goby"
SEED = 1364
NAME = "He Does the Looking"
DESCRIPTION = "The shrimp can dig and it can't see. The fish can see and it can't dig. So they've got one house. All day long the shrimp comes up with a load of sand in its arms, like a small bulldozer, and pushes it out of the door, and goes back for some more, because it keeps falling in. And the fish sits on the step. The whole time that it's outside the shrimp keeps one feeler on his tail. If he sees something he gives it a flick, just one, and if it's very bad he goes in head first. They go to bed at the same time. The shrimp shuts the door. They've never had a conversation. I don't know how you would put it to somebody."
SUBJECT = "A watchman goby and its partner shrimp sharing a burrow in the sand."
PARTS = {"nucleus": "Mousetrap", "membrane": "Deeptime", "cytoplasm": ("Seabed", "even"), "sky": "Fancorals"}
ORIGIN = {
    "maker": "living gobies and the shrimps they lodge with",
    "today": "two creatures that share a house and each do half",
    "needs": "a hole that falls in unless somebody keeps digging it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, SHRIMP, GOBY = W.TEAMS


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


def goby(w):
    P = curve([at(360, 640, 250), at(560, 480, 260), at(690, 230, 260), at(730, -60, 250), at(680, -330, 240), at(560, -560, 230)], 640, 1060, 27); n = len(P); W_ = [(0, 92), (0.10, 128), (0.30, 130), (0.65, 92), (1, 48)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 34, 22, lambda t, f, i, q: ("goby", W.BLUE if i % 5 in (3, 4) else GOBY))
    f = W.unit(P[0] - P[3]); s = np.cross(Z, f)
    for i in range(4):                                                     # a big mouth, turned down
        for q in range(10):
            r = 82 - 15 * i; t = q / 10 * math.tau; o = s * math.cos(t) + Z * math.sin(t) * 0.8; w.part = "nose"; w.plate(hold(P[0] + f * (18 + 25 * i) + o * r, 474, 1130), W.unit(o + f * 0.5), f, (math.tau * r / 10 * 0.88, 18, 24), W.BLUE if i == 2 else GOBY)
    for m in (-1, 1):
        c = P[2] + s * m * 62 + Z * 126; w.part = "eye"                      # eyes on the top, both busy
        for r, z, C in ((0, 34, W.BLUE), (28, 26, SAND), (54, 6, SAND)):
            k = max(1, int(math.tau * r / 29))
            for q in range(k):
                t = q / k * math.tau; o = f * math.cos(t) + s * math.sin(t); w.plate(hold(c + o * r + Z * z, 474, 1140), W.unit(Z + o * r / 50), f, (26, 24, 26), C)
        q0 = b.at(0.24, m * 1.9, 8); w.part = "fin"
        for j in range(6):
            d = W.unit(s * m - f * (0.15 + 0.26 * j)); w.rod([hold(q0 + d * (8 + 25 * i), 474, 1130) for i in range(6)], 24, 14, 24, lambda i, *_: W.BLUE if i > 3 else GOBY, normal=Z)
    for t0, t1, H in ((0.26, 0.48, 6), (0.54, 0.86, 4)):                    # two fins along its back
        for j in range(9):
            q0 = b.at(t0 + (t1 - t0) * j / 8, 0, 8); w.part = "fin"; L = max(2, int(H * (1 - 0.06 * j)))
            w.rod([hold(q0 + (Z + (P[int((t0 + 0.05) * n) + 1] - P[int((t0 + 0.05) * n)]) / 27 * 0.45) * 23 * i, 474, 1130) for i in range(L)], 17, 21, 22, lambda i, *_, L=L: W.BLUE if i == L - 1 else GOBY)
    g = W.unit(P[-1] - P[-3]); e = np.cross(Z, g)
    for j in range(-3, 4):
        d = W.unit(g + e * 0.20 * j); w.part = "tail"; w.rod([hold(P[-1] + d * (14 + 26 * i), 474, 1130) for i in range(6)], 25, 14, 25, lambda i, *_: W.BLUE if i > 4 else GOBY, normal=Z)
    return P[-1] + g * 150


def shrimp(w, tail_):
    """Half out of the hole, with its arms full, and one feeler on him."""
    P = curve([at(-560, -330, 330), at(-590, -120, 340), at(-600, 110, 320), at(-560, 330, 250), at(-430, 500, 130), at(-240, 560, -20)], 560, 1050, 26); n = len(P); W_ = [(0, 58), (0.12, 88), (0.40, 92), (0.8, 70), (1, 44)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 29, 24, lambda t, f, i, q: ("shrimp", W.BLUE if i % 4 == 3 else SHRIMP))
    f = W.unit(P[0] - P[3]); s = np.cross(Z, f)
    for m, k_ in ((-1, 1.0), (1, 1.3)):                                    # one claw bigger than the other
        A = curve([P[1] + s * m * 70, P[0] + s * m * 150 + f * 40, P[0] + s * m * 110 + f * 190], 500, 1085, 24); w.part = "claw"
        w.rod(A, 38, 34, 23, lambda i, *_: W.BLUE if i % 5 == 4 else SHRIMP)
        for q in (-1, 1):
            w.rod([hold(A[-1] + f * (16 + 24 * i) * k_ + s * q * (24 + 10 * math.sin(i * 0.8)) * k_, 474, 1130) for i in range(6)], 38 * k_, 32 * k_, 24 * k_, lambda i, *_: W.BLUE if i == 5 else SHRIMP, taper=lambda t: 1.2 - 0.6 * t)
        w.part = "eye"; w.plate(hold(P[0] + s * m * 26 + f * 30 + Z * 56, 474, 1130), Z, f, (18, 20, 18), W.BLUE)
        for j in range(4):
            q0 = b.at(0.26 + 0.09 * j, m * 1.8, 6); w.part = "leg"; w.rod([hold(q0 + s * m * 23 * i - Z * (5 * i * i - 12 * i), 474, 1130) for i in range(5)], 15, 15, 22, lambda i, *_: W.BLUE if i == 4 else SHRIMP)
    for i in range(24):                                                    # the load
        a = i * W.GOLDEN; r = 15 * math.sqrt(i); w.part = "load"; w.plate(hold(P[0] + f * (150 + r * math.cos(a) * 0.9) + s * r * 1.3 * math.sin(a) + Z * (66 - 0.012 * r * r), 474, 1130), W.unit(Z + f * 0.2 * math.cos(a)), f, (25, 24, 25), W.BLUE if i % 5 == 0 else SAND)
    Q = curve([P[0] + f * 40 + Z * 50, at(-330, -700, 430), at(60, -790, 420), tail_ + at(-60, -60, 60), tail_], 480, 1100, 26); w.part = "feeler"
    w.rod(Q, 17, 17, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SHRIMP)
    w.rod(curve([P[0] + f * 40 + Z * 40, at(-900, -560, 300), at(-1000, -240, 200)], 480, 1100, 26), 15, 15, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SHRIMP)


def burrow(w):
    for ring_ in range(6):                                                 # the hole, going down past the core
        k = 40; z = 90 - 92 * ring_
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; r = 500 + 10 * math.sin(5 * t + ring_); p = at(r * math.cos(t), r * math.sin(t), z); w.part = "wall"
            if (q + 2 * ring_) % 9 and np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(t), math.sin(t), 0), Z, (math.tau * r / k * 0.9, 10, 74), W.BLUE if (q + ring_) % 6 == 0 else SAND)
    for ring_ in range(10):                                                # and the sand, in a heap round the door
        r = 520 + 56 * ring_; k = int(math.tau * r / 68); z = 110 + 60 * math.exp(-((ring_ - 1.2) / 1.3) ** 2) - 0.00012 * r * r + 12 * math.sin(ring_ * 1.8)
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = at(r * math.cos(t), r * math.sin(t), z); w.part = "sand"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(Z + at(math.cos(t), math.sin(t), 0) * 0.25 * math.cos(ring_ * 1.8)), at(-math.sin(t), math.cos(t), 0), (50, 8, math.tau * r / k * 0.88), W.BLUE if (q * 3 + ring_ * 7) % 13 == 0 or ring_ % 4 == 3 else SAND)


def build(w):
    shrimp(w, goby(w))
    burrow(w)
    B.first(w, "eye", "nose", "claw", "load", "fin", "tail", "feeler", "leg", "goby", "shrimp", "wall", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "goby": {"pos": at(680, 560, 900).tolist(), "target": at(560, 340, 250).tolist(), "fov": 84},
    "shrimp": {"pos": at(-560, -620, 920).tolist(), "target": at(-560, -160, 320).tolist(), "fov": 84},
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
