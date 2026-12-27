"""A macaque on a temple wall in somebody's glasses, with its arms round the core, and it isn't giving either of them back yet.

It knows what they're worth.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "macaquespecs"
SEED = 1462
NAME = "What Have You Got for Them"
DESCRIPTION = "Those are yours. You had them on. It came along the wall, and it had a look at a person's sandwich and a person's hat and then it leaned over and took your glasses off your face, quite carefully, by the arm. It doesn't want them. It's trying them on. It wants what you've got in your bag, and it'll wait. The small ones'll snatch anything, they'll take a flip-flop, and they get a biscuit. The old ones look for who's got the good phone, and they know it's more than a biscuit. They'll turn down a biscuit. They'll turn down a banana. There's a man who does it for a living, with a bag of eggs, he does the talking. It's bitten one end, just a bit, to help you decide."
SUBJECT = "A temple macaque monkey stealing glasses to trade for food."
PARTS = {"nucleus": "PuzzleBall", "membrane": "Lampions", "cytoplasm": ("Reading", "even"), "sky": "Pagodas"}
ORIGIN = {
    "maker": "living macaques, and a temple with visitors",
    "today": "a shopkeeper with one thing in the shop",
    "needs": "a wall that you can't put anything down on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPECS, TEMPLE, MONKEY = W.TEAMS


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


def monkey(w):
    P = curve([at(0, -430, -470), at(0, -120, -580), at(0, 230, -540), at(0, 480, -330)], 560, 700, 24); tube_(w, P, [(0, 270), (0.4, 300), (0.8, 250), (1, 170)], "monkey", 40, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else MONKEY)
    c = at(0, 690, -40); w.part = "head"; ball(w, c, (X, Y, Z), (250, 235, 200), 460, (34, 16, 34), lambda i, d: W.BLUE if i % 14 == 0 else MONKEY)
    for i in range(170):                                                   # the bit without fur
        a = i * W.GOLDEN; r = math.sqrt((i + 0.5) / 170); x, y = 168 * r * math.cos(a), 176 * r * math.sin(a) - 30; w.part = "face"; w.plate(hold(c + at(x, y, 212 - 60 * r * r), 474, 1130), W.unit(at(0.5 * x / 168, 0.4 * y / 176, 1)), Y, (26, 16, 26), TEMPLE if i % 7 else W.BLUE)
    for i in range(3):
        w.part = "muzzle"; w.rod([hold(c + at(38 * (j - 2), -132 - 22 * i + 5 * (j - 2) ** 2 * (1 if i == 2 else 0), 224), 474, 1140) for j in range(5)], 20, 30, 38, lambda j, *_, i=i: W.BLUE if i == 1 else TEMPLE, normal=Z)
    for m in (-1, 1):
        for i in range(34):                                                # yours
            a = i / 34 * math.tau; q = max(abs(math.cos(a)), abs(math.sin(a))) ** -0.35; w.part = "specs"; w.plate(hold(c + at(m * 122 + 104 * q * math.cos(a), 36 + 88 * q * math.sin(a), 262), 474, 1150), Z, W.unit(at(math.cos(a), math.sin(a), 0)), (21, 32, 27), W.BLUE if i % 9 == 0 else SPECS)
        w.part = "eye"; w.plate(hold(c + at(m * 96, 34, 236), 474, 1150), Z, Y, (52, 24, 52), SPECS); w.plate(hold(c + at(m * 90, 30, 256), 474, 1150), Z, Y, (24, 17, 24), W.BLUE)
        w.part = "specs"; w.rod([hold(c + at(m * (238 + 9 * i), 52 + 6 * i, 236 - 32 * i), 474, 1150) for i in range(6)], 24, 24, 32, SPECS)
        for i in range(24):
            a = i / 24 * math.tau; w.part = "ear"; w.plate(c + at(m * (278 + 50 * math.cos(a)), 20 + 74 * math.sin(a), 0), Z, W.unit(at(math.cos(a), math.sin(a), 0)), (19, 24, 34), W.BLUE if i % 6 == 0 else TEMPLE)
        Q = curve([at(260 * m, 420, -300), at(560 * m, 330, -120), at(640 * m, 40, 160), at(480 * m, -120, 400), at(200 * m, -190, 510)], 540, 760, 24); tube_(w, Q, [(0, 118), (0.4, 84), (0.85, 58), (1, 62)], "arm", 30, 14, lambda t, f, i, q: TEMPLE if t > 0.90 else W.BLUE if i % 6 == 5 else MONKEY, Z)
        for j in range(5):
            w.part = "finger"; w.rod([hold(Q[-1] + at(-m * (34 + 21 * i), (2 - j) * 30 + (12 if j == 0 else 0), 24 - 2 * i), 500, 1100) for i in range(5)], 25, 25, 21, lambda i, *_: W.BLUE if i == 4 else TEMPLE)
        L = curve([at(260 * m, -400, -330), at(700 * m, -210, -40), at(620 * m, -430, 240), at(430 * m, -500, 420)], 600, 830, 24); tube_(w, L, [(0, 138), (0.5, 100), (1, 62)], "leg", 32, 14, lambda t, f, i, q: TEMPLE if t > 0.90 else W.BLUE if i % 6 == 5 else MONKEY, Z)
        for j in range(4):
            w.part = "finger"; w.rod([hold(L[-1] + at(m * (j - 1.5) * 27, -8 * i, 40 + 21 * i), 500, 1100) for i in range(4)], 24, 24, 21, lambda i, *_: W.BLUE if i == 3 else TEMPLE)
    w.part = "specs"; w.rod([hold(c + at(18 * i, 62 + 8 * (1 - abs(i)), 266), 474, 1150) for i in (-1, 0, 1)], 24, 30, 18, SPECS, normal=Z)
    T = curve([at(120, -480, -560), at(560, -560, -480), at(880, -420, -160), at(930, -100, 60), at(860, 160, 140)], 700, 1000, 22); w.part = "tail"; w.rod(list(T), 58, 58, 22, lambda i, *_: W.BLUE if i % 6 == 5 else MONKEY)


def wall(w):
    for j in range(6):
        for i in range(-9, 10):
            for z in range(-3, 5):
                x = 112 * i + 56 * (j % 2); p = at(x, -640 - 74 * j, 112 * z); w.part = "wall"
                if np.linalg.norm(p) < 1096 and (z in (-3, 4) or abs(i) > 6 - j or j == 0):
                    w.plate(p, Y, X, (100, 21, 100), W.BLUE if (i + 2 * j + z) % 8 == 0 else SPECS if j % 2 else TEMPLE)
    for q in range(4):                                                     # what other people have paid
        x = -760 + 95 * q; w.part = "shop"; w.rod([at(x, -570 + 6 * (i - 1.5) ** 2, 260 + 24 * i - 40 * q % 60) for i in range(5)], 40, 38, 24, lambda i, *_: W.BLUE if i == 4 else SPECS, normal=Y, taper=lambda t: 0.8 + 0.4 * math.sin(math.pi * t))


def build(w):
    monkey(w)
    wall(w)
    B.first(w, "eye", "specs", "muzzle", "finger", "face", "ear", "head", "arm", "leg", "monkey", "tail", "shop", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 700, 1080).tolist(), "target": at(0, 680, 100).tolist(), "fov": 74},
    "hands": {"pos": at(420, -160, 1100).tolist(), "target": at(100, -180, 480).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Gecko", "Charge"), ("Moth", "Space"))]
HIVES = []
