"""Looking down on a lobster with both its arms round the core, on the end of a long blue ribbon.

It's being taken for a walk. He says it doesn't bark.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lobsterwalk"
SEED = 1637
NAME = "It Is No More Ridiculous Than a Dog"
DESCRIPTION = "There's a poet, he's got a bit of money this week, and he's coming through the gardens of the palace, very slowly. People go round him. He's got a hat on, and he's got a ribbon in his hand, it's blue, it's silk, and it goes down, and there's a lobster on the end. It's having a look at a pigeon. So they've come over. There's a man with a stick and he says, sir, really. And he says, why? He says, I like them. They're quiet, they're serious, they know what's at the bottom of the sea, and they don't bark. Well, there's no answer to that. He'd got it out of a net. He'd bought it, they were going to eat it. And it goes along, it goes tick tick tick on the gravel, it's got a lot of feet to think about. A little girl gave it a biscuit. Some people say it never happened, there wasn't any lobster. There's a lady wrote it down, though, and she said it was him and he held the ribbon ever so loosely."
SUBJECT = "A living lobster walked on a blue ribbon in Paris by the poet Gerard de Nerval."
PARTS = {"nucleus": "Lobstercatch", "membrane": "Fishingvillage", "cytoplasm": ("Petal", "even"), "sky": "Notontheboilnow"}
ORIGIN = {
    "maker": "a living lobster, and a poet with a bit of money",
    "today": "a man with a stick",
    "needs": "the gardens of the Palais-Royal, one afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRAVEL, POET, LOBSTER = W.TEAMS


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


def lobster(w):
    for q in range(9):                                                     # down the back
        t = q / 8; c = at(0, -500 - 62 * q, 110 + 60 * math.sin(math.pi * t) - 40 * t); k = 190 - 84 * t if q else 180; w.part = "back"
        for i in range(11):
            a = math.pi * (i + 0.5) / 11; o = at(math.cos(a), -0.12, math.sin(a) * 0.8); p = c + at(math.cos(a) * k, 0, math.sin(a) * k * 0.72 - 40)
            if 488 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o), Y, (math.pi * k / 11 * 0.92, 20, 54), W.BLUE if q % 3 == 2 else LOBSTER)
    for j in range(-2, 3):
        w.part = "fan"; a = math.radians(-90 + 25 * j); rd(w, [at(0, -950, 60) + ring(a, 40 + 34 * i) for i in range(4)], 62, 20, 33, lambda i, *_: W.BLUE if i == 3 else LOBSTER, normal=Z)
    w.part = "face"; w.rod([at(0, -508 + 0 * i, 150 + 25 * i) for i in range(3)], 130, 90, 25, LOBSTER)
    for m in (-1, 1):
        A = curve([at(m * 130, -520, 130), at(m * 380, -560, 150), at(m * 640, -400, 160), at(m * 740, -90, 160)], 540, 880, 24); w.part = "arm"; w.rod(list(A), 110, 56, 24, lambda i, *_: W.BLUE if i % 5 == 4 else LOBSTER, taper=lambda t: 0.75 + 0.5 * t)
        for i, d in enumerate(W.fibonacci(230)):                           # both its arms round
            g = np.array([d @ X, d @ Y, d @ Z]); q = at(m * 690, 190, 170) + at(-0.30 * m, 0.95, 0) * g[1] * 300 + at(0.95 * m, 0.30, 0) * g[0] * (150 if m > 0 else 175) + Z * g[2] * 120; o = W.unit(at(-0.30 * m, 0.95, 0) * g[1] / 300 + at(0.95 * m, 0.30, 0) * g[0] / 160 + Z * g[2] / 120); w.part = "claw"
            if 488 < np.linalg.norm(q) < 1112 and not (g[1] > 0.25 and abs(g[0] + 0.25) < 0.17 + 0.12 * g[1]):
                w.plate(q, o, Y if abs(o @ Y) < 0.9 else X, (48, 14, 48), LOBSTER)
        T = curve([at(m * 630, 380, 200), at(m * 500, 500, 230), at(m * 330, 590, 230), at(m * 130, 620, 220)], 620, 860, 24); w.part = "finger"; w.rod(list(T), 140, 36, 24, lambda i, *_: LOBSTER, taper=lambda t: 1.25 - 0.95 * t); O = curve([at(m * 800, 400, 180), at(m * 740, 620, 180), at(m * 560, 800, 180), at(m * 300, 880, 180)], 860, 1010, 24); w.rod(list(O), 150, 36, 24, lambda i, *_: LOBSTER, taper=lambda t: 1.25 - 0.95 * t)
        w.part = "tooth"
        for i in range(2, len(T) - 1, 2):
            w.plate(T[i] + W.unit(T[i]) * 62 * (1.1 - 0.7 * i / len(T)), W.unit(T[i]), Z, (22, 22, 44), W.BLUE)
        F = curve([at(m * 50, -500, 220), at(m * 340, -470, 300), at(m * 560, -240, 360), at(m * 540, 150, 380), at(m * 380, 470, 380)], 570, 760, 26); w.part = "feeler"; w.rod(list(F), 17, 17, 26, lambda i, *_: W.BLUE); w.part = "eye"; w.rod([at(m * 62, -496, 230 + 20 * i) for i in range(3)], 34, 34, 20, lambda i, *_: POET if i == 2 else W.BLUE)
        for q in range(4):                                                 # a lot of feet to think about
            V = [at(m * (170 + 52 * i), -580 - 74 * q + (34 - 30 * q) * math.sin(math.pi * i / 7) - 5 * i * q, 120 + 60 * math.sin(math.pi * i / 6) - 14 * i) for i in range(8)]; w.part = "leg"; rd(w, V, 32, 28, 50, lambda i, *_: W.BLUE if i in (3, 7) else LOBSTER)


def walk(w):
    R = curve([at(0, -760, 250), at(-240, -800, 320), at(-560, -640, 420), at(-820, -340, 360), at(-860, 60, 330), at(-800, 380, 300)], 700, 1060, 26); w.part = "ribbon"; w.rod(list(R), 56, 40, 26, lambda i, *_: POET if i % 2 else W.BLUE); w.part = "bow"
    for m in (-1, 1):
        rd(w, [at(m * (24 + 22 * i), -760 + m * 6 * i, 240 + 14 * math.sin(i)) for i in range(5)], 50, 16, 23, POET, normal=Z, taper=lambda t: 0.5 + 0.8 * t)
    c = at(-880, 470, 180); w.part = "hat"; disc_(w, c + Z * 60, Z, 140, POET, "hat", 16, 22); w.part = "crown"; ball(w, c + Z * 90, (X, Y, Z), (82, 82, 84), 60, (36, 24, 36), lambda i, d: W.BLUE if d[2] < 0.15 else POET); w.part = "coat"; ball(w, c - Z * 40, (X, Y, Z), (150, 96, 70), 90, (38, 34, 38), lambda i, d: W.BLUE if i % 9 == 0 else POET); w.part = "stick"; rd(w, [c + at(120 + 6 * i, 100 + 22 * i, 60) for i in range(7)], 18, 18, 23, W.BLUE)
    for i in range(470):
        a = i * W.GOLDEN; r = math.sqrt(440 ** 2 + (1040 ** 2 - 440 ** 2) * (i + 0.5) / 470); p = ring(a, r, -330 + 14 * math.sin(3 * i)); w.part = "gravel"
        if 486 < np.linalg.norm(p) < 1112:
            w.plate(p, W.unit(Z + ring(2.1 * i, 0.3)), ring(1.7 * i, 1), (46, 26, 50), POET if i % 3 == 0 else GRAVEL)


def build(w):
    lobster(w)
    walk(w)
    B.first(w, "eye", "tooth", "bow", "feeler", "ribbon", "stick", "crown", "hat", "coat", "finger", "claw", "face", "arm", "leg", "fan", "back", "gravel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, -420, 1080).tolist(), "target": at(0, -560, 160).tolist(), "fov": 84},
    "poet": {"pos": at(-760, 200, 980).tolist(), "target": at(-820, 340, 220).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
