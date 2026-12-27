"""A black rhino standing in a pond over the core with five terrapins on it, doing its feet.

It hasn't been this happy since it was small.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rhinospa"
SEED = 1440
NAME = "It Is Usually Very Cross"
DESCRIPTION = "This is somebody who once charged a train. It charged it twice. It can't see much past the end of its horn, so it charges first and then goes and has a look at what it was, and it's been a bush, quite often, and a wall. And here it is in the pond with its eyes shut. The terrapins come up from the bottom as soon as they feel it get in. They do ticks. They pull, with both arms, and it must hurt, because every so often it opens one eye. But it doesn't charge anybody. One of them's having its lunch out of its ear. It moves its foot so that they can get at the other side of it. If you were to tell the other rhinos they wouldn't believe you, and then they'd charge you."
SUBJECT = "A black rhino (rhinoceros) in a waterhole with terrapins eating its ticks."
PARTS = {"nucleus": "Rubberduck", "membrane": "Lilypads", "cytoplasm": ("Bathtime", "even"), "sky": "Oasis"}
ORIGIN = {
    "maker": "living rhinos, and living terrapins with strong arms",
    "today": "the crossest animal there is, being looked after",
    "needs": "a warm pond with somebody big in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TERRAPIN, POND, RHINO = W.TEAMS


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


def rhino(w):
    P = curve([at(-600, 380, 0), at(-420, 590, 0), at(-60, 650, 0), at(290, 640, 0), at(540, 490, 30)], 620, 860, 24); tube_(w, P, [(0, 150), (0.2, 200), (0.5, 205), (0.8, 195), (1, 150)], "rhino", 42, 8, lambda t, f, i, q: W.BLUE if i % 9 == 8 else RHINO, Z)
    N = curve([P[-1], at(690, 330, 90), at(760, 150, 150)], 640, 960, 23); tube_(w, N, [(0, 148), (0.6, 120), (1, 104)], "neck", 36, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else RHINO, Z)
    H = curve([N[-1], at(750, -20, 200), at(690, -190, 240)], 640, 1000, 21); n = len(H); tube_(w, H, [(0, 104), (0.5, 86), (1, 66)], "head", 32, 14, lambda t, f, i, q: POND if i > n - 3 else W.BLUE if i % 6 == 5 else RHINO, Z)
    for t, L, r in ((0.90, 15, 46), (0.55, 9, 38)):                        # two horns, and it's proud of the front one
        i = int(t * (n - 1)); o = W.unit(at(0.86, -0.20, 0.42)); w.part = "horn"; w.rod([hold(H[i] + o * (66 + 21 * j) + Y * (1.5 * j * j), 474, 1150) for j in range(L)], r * 1.5, r * 1.5, 21, lambda j, *_, L=L: W.BLUE if j == L - 1 else TERRAPIN, taper=lambda t: 1.2 - 0.95 * t)
    for m in (-1, 1):
        c = N[-1]; w.part = "ear"; g = W.unit(at(0.42, 0.75, 0.55 * m)); w.rod([hold(c + g * (106 + 20 * j) + Z * 34 * m, 474, 1145) for j in range(6)], 56, 18, 20, lambda j, *_: W.BLUE if j == 5 else RHINO, normal=W.unit(Z + X * 0.3), taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, 0.15 + 0.75 * t)))
        i = int(0.34 * (n - 1)); e = H[i] + W.unit(at(0.45, 0.1, m)) * 104; w.part = "eye"; w.rod([hold(e + Y * 13 * j, 474, 1145) for j in range(-1, 2)], 15, 20, 13, W.BLUE)
    for K in ([at(470, 380, 110), at(500, 90, 160), at(470, -190, 170), at(490, -440, 180)], [at(440, 380, -120), at(490, 90, -160), at(520, -190, -170), at(500, -440, -170)], [at(-500, 380, 120), at(-560, 110, 160), at(-500, -170, 170), at(-540, -440, 180)], [at(-470, 380, -130), at(-520, 110, -170), at(-560, -170, -180), at(-520, -440, -180)]):
        leg_(w, K, [(0, 128), (0.4, 84), (0.8, 66), (1, 84)], "leg", RHINO, POND, 33, 7)
    w.part = "tail"; w.rod([hold(P[0] + at(-80 - 13 * i, 20 - 24 * i, 0), 474, 1120) for i in range(11)], 24, 24, 24, lambda i, *_: W.BLUE if i > 8 else RHINO)


def terrapin(w, c, up, f, k, q):
    up = W.unit(up); f = W.unit(f - up * (f @ up)); s = np.cross(up, f)
    for i, d in enumerate(W.fibonacci(90)):
        if d[2] > -0.15:
            p = c + (s * d[0] * 78 + f * d[1] * 96 + up * d[2] * 58) * k; w.part = "terrapin"; w.plate(hold(p, 474, 1140), W.unit(s * d[0] / 78 + f * d[1] / 96 + up * d[2] / 58), f if abs(d[1]) < 0.9 else s, (31 * k, 16, 31 * k), W.BLUE if i % 7 == 0 else TERRAPIN)
    w.part = "terrapin head"; w.rod([hold(c + (f * (100 + 17 * i) + up * (6 + 5 * i)) * k, 474, 1145) for i in range(5)], 36 * k, 32 * k, 17 * k, lambda i, *_: W.BLUE if i == 3 else TERRAPIN)
    for m in (-1, 1):
        for g in (0.75, -0.75):
            d = W.unit(s * m + f * g - up * 0.25); w.part = "terrapin foot"; w.rod([hold(c + d * (80 + 16 * i) * k, 474, 1145) for i in range(4)], 32 * k, 16, 16 * k, TERRAPIN, normal=up)


def pond(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 76 * j; r = math.hypot(x, z); p = at(x, -500 + 14 * math.sin(0.045 * r) - 0.0002 * r * r, z); w.part = "pond"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + ring(0, 0.0) + at(x, 0, z) / (r + 1) * 0.3 * math.cos(0.045 * r)), X, (68, 9, 66), W.BLUE if int(r / 60) % 4 == 0 else POND)
    for q in range(28):                                                    # reeds, at the edge
        a = q / 28 * math.tau; r = 850 + 40 * math.sin(3 * q); b = at(r * math.cos(a), -620, r * math.sin(a)); w.part = "reed"
        if b @ Z > 350:
            continue
        for e in range(3):
            d = W.unit(at(0.16 * math.sin(q + 2 * e), 1, 0.16 * math.cos(3 * q + e))); V = [v for v in [b + at(24 * e, 0, 12 * e) + d * 25 * j for j in range(12 + 3 * e)] if np.linalg.norm(v) < 1110]; w.rod(V, 15, 13, 25, lambda j, *_, N=len(V): TERRAPIN if j > N - 4 else POND)


def build(w):
    rhino(w)
    for q, (c, u, f, k) in enumerate(((at(-120, 885, 40), at(-0.1, 1, 0.45), at(1, 0.1, 0.2), 1.25), (at(-470, 640, 190), at(-0.6, 0.6, 0.6), at(0.7, 0.6, 0.1), 1.1), (at(330, 700, 215), at(0.2, 0.55, 0.85), at(0.8, -0.5, 0.2), 1.1), (at(-440, -430, 380), at(0, 1, 0.35), at(-0.7, 0.2, -0.8), 1.2), (at(330, -460, 460), at(0, 1, 0.35), at(0.8, 0.2, -0.8), 1.25))):
        terrapin(w, c, u, f, k, q)
    pond(w)
    B.first(w, "eye", "horn", "ear", "terrapin head", "terrapin", "terrapin foot", "head", "neck", "leg", "tail", "rhino", "reed", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, -20, 860).tolist(), "target": at(740, 20, 220).tolist(), "fov": 78},
    "back": {"pos": at(-260, 860, 700).tolist(), "target": at(-240, 780, 100).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rhino", "Mass"), ("Dragonfly", "Time"), ("Egret", "Charge"), ("Apalone", "Space"))]
HIVES = []
