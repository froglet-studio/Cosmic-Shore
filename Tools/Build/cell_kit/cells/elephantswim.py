"""An elephant swimming over the core, from underneath, with its trunk up out of the top.

It's going to the next island. It's only six miles.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantswim"
SEED = 1631
NAME = "It Has Brought Its Own Snorkel"
DESCRIPTION = "There's a man in a boat and he sees a sort of a pipe, going along. It's going along quite nicely, it's got a bit of a wake. And it breathes out. So he puts his mask on and he has a look, and there's an elephant on the end of it. There's all of it. It's enormous, and it's doing a little run, it's running along on nothing, its feet are going round and round, and it's got its eyes shut. It's as light as anything. It's never been light. It's four tons and it's bobbing. There's some small fish come to live under it. And they used to do it all the time, there, he'd carry timber from one island to the next, and then the timber stopped, and he was the last one who still went in. He was sixty-something. He'd come down the beach in the morning and go in up to his ears. Nobody told him to. He'd got a man who swam with him, and they'd come out at the other end and stand there and drip."
SUBJECT = "A living Asian elephant swimming in the sea, using its trunk as a snorkel, seen from under water."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Waterpark", "cytoplasm": ("Notgoneyet", "ripples"), "sky": "Notseenyou"}
ORIGIN = {
    "maker": "a living elephant, and six miles of sea",
    "today": "a man in a boat",
    "needs": "the Andaman Islands, about nine feet down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SWIMMER, ELEPHANT = W.TEAMS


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


def elephant(w):
    P = curve([at(-740, 380, 0), at(-520, 600, 20), at(-160, 700, 40), at(190, 670, 60)], 620, 860, 24); tube_(w, P, [(0, 120), (0.3, 215), (0.75, 225), (1, 160)], "elephant", 48, 6, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
    c = at(440, 610, 180); f = W.unit(at(0.90, 0.02, 0.44)); s, u = hd(w, c, f, (176, 180, 170), 330, (42, 7, 42), lambda i, d: W.BLUE if i % 13 == 0 else ELEPHANT)
    K = curve([c + f * 160, at(730, 560, 270), at(850, 610, 230), at(850, 760, 190), at(690, 920, 160)], 700, 1110, 20); tube_(w, K, [(0, 90), (0.5, 62), (1, 42)], "trunk", 30, 14, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z)
    for m in (-1, 1):
        w.part = "eyelid"; w.rod([c + s * m * 168 + f * (40 + 15 * i) + u * (30 - 5 * abs(i - 2)) for i in range(5)], 18, 22, 16, SWIMMER); w.part = "tusk"; rd(w, [c + s * m * 84 + f * (130 + 25 * i) - u * (90 + 14 * i) for i in range(5)], 30, 30, 26, W.BLUE)
    for i in range(6):                                                     # the ear goes with it
        for j in range(6):
            a = math.radians(110 + 30 * j); R = 50 + 40 * i; p = c + at(-40 + R * math.cos(a), -10 + R * math.sin(a), 190 + 12 * math.sin(i + j)); w.part = "ear"
            if 488 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(Z + X * 0.2), at(math.cos(a), math.sin(a), 0), (R * 0.46, 26, 36), W.BLUE if i == 5 else SWIMMER if i < 4 else ELEPHANT)
    for K in ([at(300, 540, 200), at(560, 300, 250), at(640, 20, 240), at(500, -240, 260)], [at(220, 540, -120), at(600, 240, -120), at(820, 60, -110), at(900, -170, -90)], [at(-420, 480, 180), at(-600, 230, 220), at(-560, -60, 230), at(-700, -290, 210)], [at(-560, 420, -130), at(-780, 180, -130), at(-900, -60, -110), at(-840, -310, -90)]):
        L = curve(K, 560, 1040, 25); tube_(w, L, [(0, 126), (0.5, 92), (1, 100)], "leg", 40, 6, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else ELEPHANT, Z); d = W.unit(L[-1] - L[-3]); w.part = "nail"
        for g in (-1, 0, 1):
            w.plate(L[-1] + d * 20 + X * 60 * g + Z * 60, W.unit(d + Z), X, (40, 20, 34), W.BLUE)
    w.part = "tail"; rd(w, [at(-740 - 16 * i, 420 - 40 * i, -10) for i in range(7)], 26, 26, 40, lambda i, *_: W.BLUE if i > 4 else ELEPHANT)


def sea(w):
    for i in range(420):                                                   # that's the top of it
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 420); x, z = r * math.cos(a), r * math.sin(a); p = at(x, 905 + 16 * math.sin(x / 90) + 12 * math.cos(z / 70) - 0.00022 * r * r, z - 60); w.part = "top"
        if np.linalg.norm(p) < 1112 and math.hypot(x - 690, z - 220) > 110:
            w.plate(p, W.unit(Y + X * 0.25 * math.cos(x / 90)), X, (52, 14, 50), W.BLUE if i % 4 == 0 else SEA)
    c = at(60, -760, 330); w.part = "swimmer"; rd(w, [c + at(-150 + 34 * i, 4 * i, 0) for i in range(7)], 130, 100, 33, lambda i, *_: W.BLUE if i == 3 else SWIMMER); h = c + at(130, 40, 0); w.part = "face"; ball(w, h, (X, Y, Z), (70, 70, 66), 54, (36, 30, 36), lambda i, d: ELEPHANT if d[0] > -0.2 else SWIMMER); w.part = "mask"; w.plate(h + at(54, 12, 54), W.unit(X + Z), Y, (62, 20, 36), W.BLUE)
    for m in (-1, 1):
        w.part = "limb"; rd(w, [c + at(60 - 30 * i, -40 - 24 * i, 40 * m) for i in range(6)], 44, 44, 36, SWIMMER); rd(w, [c + at(-190 - 34 * i, -6 + 20 * m * math.sin(0.8 * i), 34 * m) for i in range(6)], 56, 44, 34, lambda i, *_: W.BLUE if i > 3 else SWIMMER)
    for q in range(46):                                                    # and some small fish
        a = 2.39996 * q; r = 640 + 240 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -330 - 300 * ((q * 0.5698) % 1), r * math.sin(a) * 0.8); w.part = "fish"
        if 500 < np.linalg.norm(p) < 1080:
            w.rod([p + X * 22 * i for i in range(4)], 40, 36, 21, lambda i, *_: W.BLUE if i == 0 else SWIMMER, taper=lambda t: 0.6 + 0.8 * t)


def build(w):
    elephant(w)
    sea(w)
    B.first(w, "eyelid", "tusk", "trunk", "ear", "nail", "head", "leg", "elephant", "tail", "mask", "face", "limb", "swimmer", "fish", "top")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 420, 1040).tolist(), "target": at(560, 620, 180).tolist(), "fov": 84},
    "swimmer": {"pos": at(120, -560, 1120).tolist(), "target": at(40, -720, 300).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Crab", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
