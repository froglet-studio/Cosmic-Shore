"""The front of somebody's car with the lid up, and the core's the engine, and two marmots eating it.

They've come for the pipe. It tastes of something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "marmotcar"
SEED = 1632
NAME = "They Have Started on the Brakes"
DESCRIPTION = "There's a car park at the top of the valley, and there's a notice, and people think it's a joke. It says, wrap your car up. And you look, and there's all these cars, great big shiny ones, and they've all got chicken wire round them. There's one in a tarpaulin like a parcel. So he laughed. He'd gone up the hill with his sandwiches. And he came back and it went for about nine feet. So he's put the lid up. And there's two of them looking at him. They're like a hot water bottle with teeth. They've got a bit of hose each. They've had the washers, they've had the wiring, it's quite warm in there, one of them's brought some grass in. They like the taste. It's something in the rubber. And he says, excuse me. And the one with the hose, it looked at him, and it just went on, sort of slower. The man from the garage came up. He'd brought six. He always brings six."
SUBJECT = "Two living marmots chewing the hoses in a car engine with the bonnet open."
PARTS = {"nucleus": "Whoiswalkingwho", "membrane": "Firestation", "cytoplasm": ("Grain", "even"), "sky": "Hehasntgotalicence"}
ORIGIN = {
    "maker": "living marmots, and the brake pipe",
    "today": "a man with some sandwiches",
    "needs": "the car park at Mineral King, in June",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, HOSE, MARMOT = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def marmot(w, m, dy):
    P = curve([at(880 * m, -430, 120), at(800 * m, -260, 160), at(690 * m, 0, 190), at(600 * m, 240 + dy, 220)], 620, 960, 21); tube_(w, P, [(0, 150), (0.35, 210), (0.75, 165), (1, 120)], "marmot", 38, 7, lambda t, f, i, q: W.BLUE if i % 6 == 5 else MARMOT, Z)
    c = at(530 * m, 400 + dy, 280); f = W.unit(at(-0.62 * m, -0.22, 0.75)); s, u = hd(w, c, f, (136, 118, 150), 230, (36, 14, 36), lambda i, d: W.BLUE if i % 11 == 0 else MARMOT); w.part = "snout"; w.rod([c + f * (134 + 20 * i) - u * (14 + 3 * i) for i in range(4)], 116, 84, 20, lambda i, *_: W.BLUE if i == 0 else MARMOT, normal=u, taper=lambda t: 1.15 - 0.4 * t); w.part = "nose"; w.plate(c + f * 216 + u * 4, f, s, (46, 20, 34), HOSE); w.part = "tooth"
    for g in (-1, 1):
        w.plate(c + f * 206 + s * g * 17 - u * 66, f, u, (28, 18, 56), W.BLUE); eye_(w, c + s * g * 104 + u * 46 + f * 78, W.unit(s * g + u * 0.3 + f * 0.5), u, 48, HOSE); w.part = "ear"; rd(w, [c + s * g * (104 + 13 * i) + u * (78 + 20 * i) - f * 26 for i in range(4)], 58, 20, 22, lambda i, *_: W.BLUE if i == 1 else MARMOT, normal=f)
        w.part = "whisker"
        for q in (-1, 1):
            w.rod([c + f * 176 + s * g * (54 + 24 * i) + u * (10 * q * (1 + i) - 20) for i in range(4)], 9, 9, 23, W.BLUE)
        A = curve([at((640 + 20 * g) * m, 130 + dy, 330), at((520 + 40 * g) * m, 0 + dy, 450), at((390 + 40 * g) * m, 110 + dy, 500)], 560, 860, 20); w.part = "arm"; w.rod(list(A), 62, 56, 20, lambda i, *_: W.BLUE if i > len(A) - 4 else MARMOT)
    H = curve([c + f * 230 - u * 70 - s * 0, at(300 * m, 90 + dy, 580), at(420 * m, -170, 560), at(560 * m, -420, 420), at(380 * m, -560, 380)], 560, 800, 22); w.part = "hose"; w.rod(list(H), 62, 60, 22, lambda i, *_: W.BLUE if i % 4 == 3 else HOSE)


def car(w):
    for i in range(-10, 11):                                               # with the lid up
        for j in range(9):
            x = 80 * i * (1 - 0.018 * j); p = at(x, 380 + 66 * j, -430 + 22 * j - 0.00012 * x * x); w.part = "lid"
            if 484 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(at(0, -0.3, 1)), Y, (75, 10, 61), W.BLUE if abs(i) in (4, 9) or j == 8 else CAR)
        for j in range(4):
            p = at(74 * i, -560 - 58 * j, 470 - 0.00036 * (74 * i) ** 2); w.part = "grille"
            if 484 < np.linalg.norm(p) < 1112:
                w.plate(p, Z, X, (68, 30, 30 if j < 3 else 52), W.BLUE if j == 3 or i % 4 == 0 else CAR)
        for j in range(6):
            p = at(74 * i, -530, 400 - 74 * j); w.part = "tray"
            if 500 < np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (70, 14, 68), HOSE if (i + j) % 3 == 0 else CAR)
    for m in (-1, 1):
        for r, col in ((118, CAR), (74, W.BLUE), (32, HOSE)):
            for i in range(max(5, int(r / 6))):
                a = i / max(5, int(r / 6)) * math.tau; w.part = "lamp"; w.plate(at(m * 640 + r * math.cos(a), -640 + r * math.sin(a), 520), Z, at(math.cos(a), math.sin(a), 0), (math.tau * r / max(5, int(r / 6)) * 0.86, 28, 38), col)
        w.part = "stay"; rd(w, [at(m * (840 - 8 * i), -300 + 70 * i, -120 - 30 * i) for i in range(11)], 24, 24, 74, W.BLUE)
    for i in range(-3, 4):
        w.part = "number"; w.plate(at(52 * i, -820, 540), Z, Y, (48, 24, 70), HOSE if i % 2 else W.BLUE)


def build(w):
    marmot(w, 1, 0)
    marmot(w, -1, 70)
    car(w)
    B.first(w, "nose", "tooth", "eye", "whisker", "snout", "ear", "hose", "head", "arm", "marmot", "lamp", "number", "stay", "grille", "tray", "lid")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 520, 1190).tolist(), "target": at(460, 360, 300).tolist(), "fov": 76},
    "lamp": {"pos": at(-600, -520, 1050).tolist(), "target": at(-540, -520, 360).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
