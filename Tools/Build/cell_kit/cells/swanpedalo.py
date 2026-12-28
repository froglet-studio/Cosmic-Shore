"""A black swan on one side of the core and a pedal boat shaped like a swan on the other, with their heads together over the top.

It's never answered. It's never gone off with anybody else, either.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swanpedalo"
SEED = 1566
NAME = "He Does Not Say Much"
DESCRIPTION = "She'd been on that lake on her own, and one May there he was. He was very white. He was twice the size of anybody else, he was tied up at the end of the jetty, and he looked straight ahead. They called her Petra. She went round him and round him, and she put her neck out, and she sang to him, and if anybody hired him by the hour she went with them, all the way round, looking at the people. He'd got a steering wheel. She didn't mind that. And it was winter and all the others went south, and he didn't go, so she didn't go. The zoo had to have them both, they towed him up there with her swimming alongside. There was a real one, for a bit, in the spring. He was all right. He didn't come back. And the boat was there, where she'd left him, looking straight ahead. He'd waited."
SUBJECT = "Petra the black swan in love with a swan shaped pedal boat, Munster, Cygnus atratus"
PARTS = {"nucleus": "Halfanhourround", "membrane": "Marshdawn", "cytoplasm": ("Swanlake", "even"), "sky": "Cygnets"}
ORIGIN = {
    "maker": "a living black swan, and a pedal boat",
    "today": "somebody who's met somebody",
    "needs": "the lake at Munster, in 2006",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAKE, SWAN, BOAT = W.TEAMS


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


def petra(w):
    P = curve([at(840, -330, -240), at(800, -420, -60), at(740, -440, 130), at(690, -380, 300)], 780, 960, 20); tube_(w, P, [(0, 56), (0.3, 156), (0.7, 168), (1, 88)], "petra", 30, 16, lambda t, f, i, q: W.BLUE if i % 6 == 5 else SWAN, Y)
    N = curve([at(700, -340, 300), at(790, -120, 330), at(740, 180, 280), at(560, 430, 210), at(330, 590, 170), at(190, 560, 200)], 600, 900, 20); tube_(w, N, [(0, 84), (0.3, 58), (0.8, 46), (1, 48)], "neck", 25, 16, lambda t, f, i, q: W.BLUE if i % 7 == 6 else SWAN, Z)
    c = at(150, 545, 230); f = W.unit(at(-0.66, -0.52, 0.54)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (72, 68, 86), 120, (24, 15, 24), lambda i, d: W.BLUE if i % 11 == 0 else SWAN)
    w.part = "bill"; w.rod([hold(c + f * (86 + 17 * i) - u * 5 * i, 484, 1100) for i in range(5)], 48, 32, 17, lambda i, *_: W.BLUE if i == 3 else BOAT, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.80 + u * 0.36 + f * 0.46); w.part = "eye"; w.plate(c + o * 82, o, u, (30, 20, 30), BOAT); w.plate(c + o * 102, o, u, (15, 16, 15), W.BLUE)
    for k in range(3):                                                     # she'd got her best on
        for i in range(10):
            t = i / 9; b = P[int(3 + t * (len(P) - 8))]; o = W.unit(at(0.75, 0.62 + 0.18 * k, 0)); V = [b + o * (150 - 14 * k) + Y * 34 * k + at(0.35, 0.35 + 0.2 * math.sin(3 * t), -0.85) * 27 * j for j in range(5)]; V = [v for v in V if 560 < np.linalg.norm(v) < 1108]; w.part = "frill"
            if len(V) > 2:
                w.rod(V, 38, 13, 27, lambda j, *_: W.BLUE if j == len(V) - 1 else SWAN, normal=X, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))


def pedalo(w):                                                             # he looked straight ahead
    n = 15
    for i in range(n):
        t = i / (n - 1); z = -330 + 660 * t; hw = 176 * math.sin(math.pi * (0.10 + 0.80 * t)) ** 0.6
        for j in range(13):
            b = math.pi * (1 + j / 12); p = at(-740 + hw * math.cos(b), -330 + 170 * math.sin(b), z); w.part = "hull"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(math.cos(b), math.sin(b), 0)), Z, (math.pi * hw / 12 * 0.9 + 6, 14, 42), W.BLUE if j in (0, 12) or i in (4, 10) else BOAT)
    N = curve([at(-690, -330, 330), at(-810, -120, 330), at(-770, 180, 280), at(-600, 440, 210), at(-370, 600, 170), at(-210, 570, 200)], 600, 900, 24); tube_(w, N, [(0, 110), (0.3, 84), (0.8, 66), (1, 66)], "boatneck", 34, 13, lambda t, f, i, q: W.BLUE if i % 9 == 8 else BOAT, Z)
    c = at(-160, 550, 240); f = W.unit(at(0.62, -0.40, 0.67)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "boathead"; ball(w, c, (s, u, f), (88, 84, 100), 120, (32, 14, 32), lambda i, d: BOAT)
    w.part = "boatbill"; w.rod([hold(c + f * (98 + 19 * i) - u * 7 * i, 484, 1100) for i in range(5)], 62, 40, 19, lambda i, *_: W.BLUE if i == 4 else SWAN, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):                                                      # painted on
        o = W.unit(s * m * 0.80 + u * 0.36 + f * 0.46); w.part = "boateye"; w.plate(c + o * 98, o, u, (50, 18, 50), W.BLUE); w.plate(c + o * 116, o, u, (24, 16, 24), SWAN)
    for z in (-60, 110):                                                   # he'd got a steering wheel
        for i in range(4):
            w.part = "seat"; w.plate(at(-740, -300 + 40 * i, z - 50 - 8 * i), Z, X, (190, 16, 36), W.BLUE if i == 3 else SWAN)
    for i in range(14):
        a = i / 14 * math.tau; w.part = "wheel"; w.plate(at(-740 + 52 * math.cos(a), -150 + 52 * math.sin(a), 230), Z, at(-math.sin(a), math.cos(a), 0), (15, 16, 21), W.BLUE if i % 7 == 0 else SWAN)
    w.part = "wheel"; w.rod([at(-740, -240 + 20 * i, 236) for i in range(3)], 16, 16, 20, SWAN)


def lake(w):
    for cx, seed in ((-740, 0), (740, 2)):
        for k in range(5):
            n = 34 + 9 * k
            for i in range(n):
                a = i / n * math.tau; r = 240 + 78 * k; p = at(cx + r * math.cos(a), -560 + 9 * math.sin(6 * a), r * math.sin(a)); w.part = "ripple"
                if 520 < np.linalg.norm(p) < 1102 and p @ X * cx > -30 * k:
                    w.plate(p, W.unit(Y + at(math.cos(a), 0, math.sin(a)) * 0.3), at(-math.sin(a), 0, math.cos(a)), (40, 12, math.tau * r / n * 0.86), W.BLUE if i % 6 == 0 else LAKE)


def build(w):
    petra(w)
    pedalo(w)
    lake(w)
    B.first(w, "eye", "boateye", "bill", "boatbill", "head", "boathead", "neck", "boatneck", "wheel", "seat", "petra", "frill", "hull", "ripple")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "heads": {"pos": at(0, 760, 980).tolist(), "target": at(0, 540, 240).tolist(), "fov": 80},
    "boat": {"pos": at(-1010, 120, 480).tolist(), "target": at(-720, -260, 80).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Gull", "Charge"), ("Heron", "Space"))]
HIVES = []
