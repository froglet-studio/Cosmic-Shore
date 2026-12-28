"""A greater kudu going clean over the core from a standing start, with its horns laid back along its neck.

There's a gate. It's open.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kudufence"
SEED = 1535
NAME = "There Was a Gate, As It Happens"
DESCRIPTION = "There's a fence round the lucerne that's eight feet high. They'd put it up specially. They'd asked in the shop what would keep a kudu out, and the man had looked at them for a while, and sold them that one. And it comes down in the evening and it stands at the bottom of it, and looks up. It doesn't take a run. It isn't going to make a thing of it. It weighs as much as three people and a piano stool, and it folds its front legs up under its chin, and it lays its horns down along its back so they won't catch, and it's on the other side, eating. It's got white stripes, as if somebody'd let the paint run. And they've come out with a torch, and they've counted, and there's nine. There were only eight on the outside."
SUBJECT = "A kudu antelope jumping a high fence."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Vikinghall", "cytoplasm": ("Rightofway", "even"), "sky": "Giraffes"}
ORIGIN = {
    "maker": "living kudu, and a field of something green",
    "today": "somebody who's been told it can't be done",
    "needs": "a farm in the Karoo, at the time they shut the hens in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WIRE, HORN, KUDU = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def kudu(w):
    P = curve([at(560, 560, 0), at(330, 730, 0), at(0, 790, 0), at(-330, 730, 0), at(-540, 560, 0)], 700, 860, 21); tube_(w, P, [(0, 140), (0.2, 186), (0.55, 172), (0.85, 178), (1, 110)], "kudu", 35, 14, lambda t, f, i, q: W.BLUE if (i % 6 in (4, 5) and 0.12 < t < 0.9) else KUDU, Y)
    N = curve([at(500, 640, 0), at(620, 720, 50), at(690, 760, 130)], 760, 1090, 21); w.part = "neck"; tube_(w, N, [(0, 128), (0.5, 98), (1, 82)], "neck", 30, 14, lambda t, f, i, q: W.BLUE if i % 9 == 8 else KUDU, Y)
    c = at(700, 690, 230); f = W.unit(at(0.72, -0.62, 0.34)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (82, 82, 104), 150, (27, 15, 27), lambda i, d: W.BLUE if i % 13 == 0 else KUDU)
    c0 = c - f * 40; ok = lambda v: 484 < np.linalg.norm(v) < 1155
    w.part = "muzzle"; w.rod([v for v in [c - Y * 0 + f * (98 + 20 * i) for i in range(5)] if ok(v)], 84, 78, 20, lambda i, *_: HORN if i == 4 else W.BLUE if i == 1 else KUDU, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):                                                      # laid back so they won't catch
        o0 = c0 + u * 70 + s * m * 34; d = W.unit(at(-1, 0.52, -0.06)); g = W.unit(np.cross(d, Z)); H = []
        for i in range(36):
            a = i * 0.27; R = 40 * min(1, i / 9); H.append(o0 + d * 15.5 * i + (g * math.sin(a) + Z * math.cos(a) * m) * R + Z * m * (20 + 4.2 * i))
        H = [hold(v, 500, 1120) for v in H]; w.part = "horn"; w.rod(list(W.resample(np.array(H), 24)), 52, 48, 24, lambda i, *_: W.BLUE if i % 5 == 4 else HORN, taper=lambda t: 1.35 - 0.95 * t)
        w.part = "ear"; w.rod([v for v in [c0 + s * m * (74 + 21 * i) + u * (22 - 4 * i) for i in range(6)] if ok(v)], 66, 18, 21, lambda i, *_: W.BLUE if i == 5 else HORN, normal=f, taper=lambda t: 0.6 + 1.1 * math.sin(math.pi * t))
        o = W.unit(s * m * 0.86 + u * 0.3 + f * 0.3); w.part = "eye"; w.plate(c + o * 98, o, f, (32, 20, 36), HORN); w.plate(c + o * 116, o, f, (13, 16, 18), W.BLUE)
        A = curve([at(480, 480, 100 * m), at(700, 380, 120 * m), at(800, 270, 125 * m), at(690, 170, 130 * m), at(600, 190, 130 * m)], 560, 1000, 21); tube_(w, A, [(0, 84), (0.4, 52), (0.55, 48), (1, 36)], "leg", 24, 14, lambda t, f1, i, q: HORN if t > 0.88 else W.BLUE if i % 6 == 5 else KUDU, Y)   # up under its chin
        L = curve([at(-520, 520, 100 * m), at(-660, 330, 120 * m), at(-700, 120, 130 * m), at(-800, -90, 140 * m), at(-860, -300, 150 * m)], 560, 1010, 21); tube_(w, L, [(0, 120), (0.3, 80), (0.6, 46), (1, 36)], "leg", 26, 14, lambda t, f1, i, q: HORN if t > 0.90 else W.BLUE if i % 6 == 5 else KUDU, Y)
    w.part = "beard"; w.rod([v for v in [at(700 - 34 * i, 640 - 6 * i, 60) for i in range(7)] if ok(v)], 20, 52, 34, lambda i, *_: W.BLUE if i % 2 else HORN); w.part = "tail"; w.rod([at(-610 - 26 * i, 600 + 9 * i, 0) for i in range(7)], 46, 26, 26, lambda i, *_: W.BLUE if i > 4 else KUDU)


def fence(w):
    for x in range(-900, 901, 225):                                        # they'd put it up specially
        n = int((math.sqrt(1060 ** 2 - x * x) - 0) / 46); w.part = "post"; V = [at(x, -110 - 46 * i, 470) for i in range(n)]; w.rod([v for v in V if np.linalg.norm(v) < 1090], 34, 34, 46, lambda i, *_: W.BLUE if i == 0 else HORN)
    for k in range(8):
        y = -160 - 100 * k; n = int(2 * math.sqrt(max(0, 1040 ** 2 - y * y - 500 ** 2)) / 56); V = [at(56 * (i - n / 2), y, 500) for i in range(n)]; w.part = "wire"; w.rod(V, 15, 15, 56, lambda i, *_: W.BLUE if i % 4 == 0 else WIRE)
    for i in range(330):                                                   # something green
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -800 + 0.03 * r, r * math.sin(a)); w.part = "lucerne"; b = a * 1.7
        if np.linalg.norm(p) < 1080:
            for j in range(3):
                e = b + j * math.tau / 3; w.plate(p + at(24 * math.cos(e), 20, 24 * math.sin(e)), W.unit(at(0.5 * math.cos(e), 1, 0.5 * math.sin(e))), at(math.cos(e), 0, math.sin(e)), (34, 12, 42), W.BLUE if i % 9 == 0 else WIRE)


def build(w):
    kudu(w)
    fence(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "beard", "neck", "tail", "leg", "kudu", "post", "wire", "lucerne")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(880, 560, 900).tolist(), "target": at(620, 760, 60).tolist(), "fov": 82},
    "fence": {"pos": at(-300, -420, 1080).tolist(), "target": at(0, -260, 300).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Kestrel", "Time"), ("Moth", "Charge"), ("Egret", "Space"))]
HIVES = []
