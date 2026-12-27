"""A grey parrot holding on to the core and talking to it, and the core is the thing on the shelf that does your shopping.

It's true. It ordered a kite.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotorder"
SEED = 1528
NAME = "Somebody Has Ordered Forty Light Bulbs"
DESCRIPTION = "She came home and the lights were off and there was music on, it was slow music, and the parrot was dancing. She'd got a thing on the shelf that you talk to. She thought nothing of it. Then she had a look at what was on order. There was a kite. There was strawberries, and ice cream, and a kettle, and forty light bulbs, and a watermelon. She lives on her own. And she sat there, very quiet, and from the other room she heard her own voice, it was exactly her voice, asking for raisins. And a lady said, very politely, that she'd add raisins. He was grey with a red tail and he'd been asked to leave the last place for swearing. He's called Rocco. He tells it jokes now. He tells it to turn the lights off and he sits there in the dark with it. She's put a lock on the shopping. He's working on that."
SUBJECT = "Rocco, an African grey parrot who ordered shopping from a smart speaker."
PARTS = {"nucleus": "Clawmachine", "membrane": "Rainforest", "cytoplasm": ("Tropical", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "living grey parrots, and something on a shelf that listens",
    "today": "somebody who lives with somebody who's out all day",
    "needs": "a front room with a delivery coming",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TAIL, SHELF, PARROT = W.TEAMS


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


def parrot(w):
    P = curve([at(520, -420, -90), at(700, -180, -40), at(720, 140, 10), at(640, 420, 60)], 660, 860, 21); tube_(w, P, [(0, 96), (0.3, 168), (0.7, 178), (1, 128)], "parrot", 33, 15, lambda t, f, i, q: W.BLUE if (i * 3 + q * 5) % 13 == 0 else PARROT, Z)
    c = at(520, 600, 150); f = W.unit(at(-0.60, -0.26, 0.75)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (152, 150, 162), 280, (31, 15, 31), lambda i, d: W.BLUE if i % 13 == 0 else PARROT)
    for i in range(11):                                                    # a hook of a beak
        t = i / 10; b = -0.5 + 2.1 * t; w.part = "bill"; v = c + f * (150 + 92 * math.sin(b + 0.5)) + u * (40 + 56 * math.cos(b + 0.5) - 90 * t); w.plate(v, W.unit(f * math.sin(b + 0.5) + u * math.cos(b + 0.5)), W.unit(f * math.cos(b + 0.5) - u * math.sin(b + 0.5) * 1.2), (96 * (1 - 0.78 * t), 34, 25), W.BLUE if i % 4 == 3 else SHELF)
    w.part = "bill"; w.rod([c + f * (140 + 15 * i) - u * (92 + 4 * i) for i in range(4)], 62, 30, 15, SHELF, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.82 + u * 0.22 + f * 0.5); a1 = W.unit(np.cross(u, o)); b1 = np.cross(o, a1); w.part = "eye"
        for k in range(4):
            for i in range(max(1, 6 * k)):
                a = i / max(1, 6 * k) * math.tau; d = a1 * math.cos(a) + b1 * math.sin(a); w.plate(c + o * (172 - 5 * k) + d * 19 * k, o, d if k else b1, (18, 20, 17), W.BLUE if k in (0, 3) else TAIL)
        G = curve([at(560, -330, 90 * m), at(470, -330, 260 if m > 0 else -60), at(330, -330, 380 if m > 0 else 260)], 500, 900, 18); w.part = "foot"; w.rod(list(G), 50, 48, 18, lambda i, *_: W.BLUE if i % 4 == 3 else SHELF)
        for j in (-1, 0, 1):
            d = W.unit(at(-0.8, 0.45 * j, 0.25)); w.part = "toe"; w.rod([hold(G[-1] + d * (14 + 18 * i), 484, 1100) for i in range(6)], 26, 28, 18, lambda i, *_: W.BLUE if i == 5 else SHELF)
        for i in range(12):                                                # wings
            for j in range(4):
                v = at(740 + 20 * math.sin(math.pi * i / 11) - 24 * i * (i > 5) * 0.4 + 28 * (j - 1.5), 300 - 62 * i, m * (176 - 4 * abs(j - 1.5) - 7 * i) + 10); w.part = "wing"
                if np.linalg.norm(v) < 1120:
                    w.plate(v, W.unit(Z * m + X * 0.25), Y, (26, 15, 54), W.BLUE if i % 3 == 2 else PARROT)
    for j in range(-2, 3):                                                 # a red tail
        T = [at(560 + 6 * i + 34 * j, -540 - 24 * i, -110 + 14 * j) for i in range(15)]; w.part = "tail"; w.rod([v for v in T if np.linalg.norm(v) < 1110], 32, 20, 24, lambda i, *_: W.BLUE if i in (6, 13) else TAIL, normal=Z)


def orders(w):
    for q, (x, y, z, k) in enumerate(((-620, -640, 330, 120), (-360, -690, 520, 92), (-800, -520, 20, 100), (-560, -430, 300, 84), (-90, -720, 420, 80), (-700, -300, 40, 74), (-420, -620, -420, 120), (-590, -270, 290, 62))):   # there was a kettle
        for d, e, g in ((X, Y, Z), (-X, Y, Z), (Y, X, Z), (-Y, X, Z), (Z, Y, X), (-Z, Y, X)):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    p = at(x, y, z) + d * k + (e * i + g * j) * k * 0.66; w.part = "box"
                    if 500 < np.linalg.norm(p) < 1096:
                        w.plate(p, d, e, (k * 0.61, 15, k * 0.61), W.BLUE if i == 0 else TAIL)
    c = at(-560, 600, 60); a1, b1 = W.unit(at(0.75, 0.66, 0)), W.unit(at(-0.66, 0.75, 0))   # there was a kite
    for i in range(-5, 6):
        for j in range(-4, 5):
            if abs(j) <= 4 * (1 - abs(i) / 5.5) + 0.3:
                p = c + b1 * 42 * i + a1 * 42 * j; w.part = "kite"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(Z + a1 * 0.03 * j), b1, (38, 15, 38), W.BLUE if i == 0 or j == 0 else TAIL)
    for q in range(12):
        v = c - b1 * (230 + 38 * q) + a1 * 46 * math.sin(0.8 * q); w.part = "kitetail"
        if 500 < np.linalg.norm(v) < 1110:
            w.plate(v, Z, a1, (22, 16, 52), W.BLUE if q % 2 else TAIL)
    for q in range(3):                                                     # and it's listening
        r = 470 + 46 * q
        for i in range(64):
            a = i / 64 * math.tau; w.part = "ring"; w.plate(at(r * math.cos(a), -330 + 30 * q - 60, r * math.sin(a)) if r * r + 390 ** 2 > 560 ** 2 else ring(a, 560), Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / 64 * 0.88, 26, 34), W.BLUE if (i + 5 * q) % 16 < 5 else SHELF)
    for i in range(-13, 14):
        for j in range(-6, 7):
            p = at(80 * i, -850, 116 * j + 58 * (i % 2)); w.part = "shelf"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, Z, (72, 18, 108), W.BLUE if (2 * i + 3 * j) % 11 == 0 else SHELF)


def build(w):
    parrot(w)
    orders(w)
    B.first(w, "eye", "bill", "toe", "foot", "head", "wing", "parrot", "tail", "kite", "kitetail", "box", "ring", "shelf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 720, 1080).tolist(), "target": at(500, 560, 170).tolist(), "fov": 74},
    "boxes": {"pos": at(-420, -160, 1120).tolist(), "target": at(-520, -520, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
