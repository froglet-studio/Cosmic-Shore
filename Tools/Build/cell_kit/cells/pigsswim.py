"""Looking down on six pigs swimming round the core in very clear water, with their noses up.

There's a boat. A boat's got a sandwich on it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigsswim"
SEED = 1583
NAME = "It Will Be the Man With the Sandwiches"
DESCRIPTION = "Nobody knows how they got here. There's nobody on the island, it's an hour in a boat, and there's pigs on the beach. Somebody says it was sailors, they put them down there for later and they forgot to come back. Somebody says there was a ship. Well, they're not asking. It's very nice. They lie on the sand and they've got a bit of shade, and they've got their own water. And then you hear it. You hear an engine. And they're up. They go down the beach like they're late for a train, and straight in, and they swim out to it. They're very good. You wouldn't think it. They've got their noses in the air and their ears going up and down, and their legs are doing about ninety, and there's a tiny one at the back going like a sewing machine. There's a lady on the boat in a hat. She's come all the way from Denver to swim with the pigs. She's holding an apple. She's not holding it now."
SUBJECT = "The swimming pigs of the Exumas in the Bahamas, Big Major Cay, swimming out to a tourist boat for food."
PARTS = {"nucleus": "Hangingten", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Stiffbreeze", "even"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "living pigs, and nobody knows",
    "today": "somebody who heard an engine",
    "needs": "Big Major Cay in the Bahamas, at eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, BOAT, PIG = W.TEAMS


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


def pig(w, a, r, k, z=60):
    """k its length: a pig on the go, seen from above"""
    f = W.unit(ring(a + math.pi / 2, 1) - ring(a, 0.12)); c = ring(a, r, z); s = np.cross(Z, f); P = curve([c - f * k * 0.50 + ring(a, -k * 0.06), c - f * k * 0.2, c + f * k * 0.12, c + f * k * 0.34 + ring(a, -k * 0.05)], 500, 1080, max(16, k * 0.075)); tube_(w, P, [(0, k * 0.13), (0.35, k * 0.235), (0.7, k * 0.22), (1, k * 0.15)], "pig", max(24, k * 0.10), 5, lambda t, g, i, q: W.BLUE if i % 5 == 4 else PIG, Z)
    h = c + f * k * 0.52 + Z * k * 0.16; n = W.unit(f * 0.70 + Z * 0.72); u = W.unit(Z - n * (Z @ n)); w.part = "head"; ball(w, h, (s, u, n), (k * 0.175, k * 0.165, k * 0.17), 40 if k > 250 else 26, (k * 0.10, 9, k * 0.10), lambda i, d: W.BLUE if i % 9 == 0 else PIG)
    w.part = "snout"; w.rod([h + n * k * (0.16 + 0.055 * i) for i in range(3)], k * 0.20, k * 0.12, k * 0.055, lambda i, *_: W.BLUE if i == 1 else PIG); T = h + n * k * 0.32
    for m in (-1, 1):
        w.part = "nostril"; w.plate(T + s * m * k * 0.045, n, u, (k * 0.05, 20, k * 0.08), SEA); w.part = "eye"; o = W.unit(s * m * 0.72 + n * 0.45 + u * 0.52); w.plate(h + o * k * 0.19, o, u, (k * 0.07, 18, k * 0.08), W.BLUE); w.part = "ear"; rd(w, [h + s * m * k * (0.11 + 0.045 * i) + u * k * (0.12 + 0.06 * i) - n * k * (0.05 + 0.03 * i) for i in range(4)], k * 0.13, 15, k * 0.08, lambda i, *_: W.BLUE if i == 3 else PIG, normal=W.unit(n + Z * 0.5), taper=lambda t: 1.25 - 0.8 * t)
        for x, kick in ((0.24, 0.10 * m), (-0.34, -0.10 * m)):             # their legs are doing about ninety
            w.part = "leg"; rd(w, [c + f * k * (x + kick * i * 0.7) + s * m * k * (0.22 + 0.075 * i) - Z * k * 0.03 * i for i in range(4)], k * 0.095, k * 0.05, k * 0.075, lambda i, *_: W.BLUE if i == 3 else PIG)
    w.part = "curl"; rd(w, [c - f * k * (0.57 + 0.028 * i) + s * k * 0.05 * math.sin(1.5 * i) + Z * k * (0.05 + 0.05 * math.cos(1.5 * i)) for i in range(7)], 17, 17, k * 0.06, W.BLUE)
    for m in (-1, 1):                                                      # and what they leave behind them
        w.part = "wake"; rd(w, [c - f * k * (0.30 + 0.13 * i) + s * m * k * (0.36 + 0.05 * i) - Z * 50 for i in range(7)], 26, 15, k * 0.12, lambda i, *_: W.BLUE if i % 2 else BOAT, normal=Z)


def sea(w):
    for k in range(9):
        r = 452 + 76 * k; n = int(math.tau * r / 92)
        for i in range(n):
            a = (i + 0.5 * k) / n * math.tau; p = ring(a, r, -120 + 14 * math.sin(6 * a + 1.3 * k)); w.part = "sea"
            if np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(Z + ring(a, 0.26 * math.cos(1.3 * k + 6 * a))), ring(a + math.pi / 2, 1), (54, 5.5, math.tau * r / n * 0.85), W.BLUE if (i + 3 * k) % 9 == 0 else SEA)


def build(w):
    for q in range(4):
        pig(w, math.radians(104 + 73 * q), 740, 540)
    pig(w, math.radians(20), 690, 230)
    c = ring(math.radians(58), 965, 40); f = ring(math.radians(58 + 90), 1); s = np.cross(Z, f)   # a boat's got a sandwich on it
    for i in range(-5, 6):
        for j in range(-2, 3):
            hw = 96 * (1 - (max(0, i) / 6.2) ** 2); p = c + f * 38 * i + s * j * hw / 2.2 + Z * 26 * (abs(j) == 2); w.part = "boat"
            if np.linalg.norm(p) < 1140:
                w.plate(p, W.unit(Z + s * 0.5 * (j / 2 if abs(j) == 2 else 0)), f, (hw / 2.5, 40, 35), W.BLUE if abs(j) == 2 else BOAT)
    w.part = "hat"; disc_(w, c + Z * 120 - f * 30, Z, 46, BOAT, "hat", 9, 20); w.part = "lady"; w.rod([c - f * 30 + Z * (44 + 21 * i) for i in range(3)], 46, 46, 20, BOAT); w.part = "apple"; ball(w, c + f * 40 - ring(math.radians(58), 90) + Z * 90, (X, Y, Z), (24, 24, 24), 12, (22, 16, 22), lambda i, d: BOAT)
    sea(w)
    B.first(w, "nostril", "eye", "ear", "snout", "head", "pig", "leg", "curl", "hat", "lady", "apple", "boat", "wake", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pig": {"pos": at(-760, -560, 800).tolist(), "target": at(-560, -420, 60).tolist(), "fov": 84},
    "boat": {"pos": at(900, 300, 720).tolist(), "target": at(640, 560, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Crab", "Space"))]
HIVES = []
