"""A wasps' nest cut away at the front with the core in the middle of it, and a trogon at the door with a bit of the wall in its beak.

The wasps are still in.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "trogonnest"
SEED = 1540
NAME = "The Neighbours Are Already Furious"
DESCRIPTION = "She wants somewhere nobody'd come. And there's a wasps' nest up in the tree, it's a good big one, it's grey, it's all in layers like a cabbage, and there's about two thousand of them in there and they're all in a temper. That'll do. So she flies at it, and she takes a bite out of the wall, and she goes away with it. And he has a go. They do that for a week, in turns, first thing in the morning when it's cold and nobody in there can get their legs going. He's green, and he's got a red front, and he's got a wasp in his beak as well, he has those for his lunch. And they've made a room. It's round, it's papered, it's right in the middle. There's two eggs in it. Nothing's going to come up here for those. You'd have to be out of your mind."
SUBJECT = "A trogon digging its nest hole in a live wasps' nest."
PARTS = {"nucleus": "Pollen", "membrane": "Hivehall", "cytoplasm": ("Bee", "even"), "sky": "Skeps"}
ORIGIN = {
    "maker": "living trogons, and wasps to live with",
    "today": "somebody who wants to be left alone",
    "needs": "high up in a wet forest in Costa Rica",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WASP, PAPER, TROGON = W.TEAMS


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


def songbird(w, K, radii, hc, hf, k, col, bill, tag="bird"):
    """a bird in profile: K its back to its neck, hc the head, hf where it looks"""
    P = curve([at(*p) for p in K], 560, 1000, 20); tube_(w, P, radii, tag, 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else col(t, f, i, q), Z)
    c = at(*hc); f = W.unit(at(*hf)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (k, k * 0.96, k * 1.08), 210, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 14 == 0 else col(1, 0, 1, 1))
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.30 + f * 0.40) * k * 1.04; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 38), bill); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    return P, c, f, s, u


def nest(w):
    for k in range(5):                                                     # all in layers like a cabbage
        r = 520 + 62 * k
        for j in range(-8, 9):
            y = j * r / 8.6; q = math.sqrt(max(0, r * r - y * y)); n = max(6, int(math.tau * q / 74))
            for i in range(n):
                a = (i + 0.37 * (j % 3)) / n * math.tau; p = at(q * math.cos(a), y * 1.04, q * math.sin(a)); cut = 430 + 58 * k + 26 * math.sin(5 * math.atan2(y, q * math.cos(a)) + k)
                if (p @ Z) > 0 and math.hypot(p @ X, p @ Y) < cut + (0 if k else -25) or (k in (1, 2, 3) and (p @ Z) < 120):
                    continue
                w.part = "paper"
                if 500 < np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(p + Y * 90 * math.sin(a * 3)), W.unit(at(-math.sin(a), 0.22 * math.sin(2 * a + j), math.cos(a))), (r / 8.6 * 0.84, 3, math.tau * q / n * 0.86), W.BLUE if (j + k + int(3 * math.sin(2 * a))) % 5 == 0 else PAPER)
    for q in range(26):                                                    # about two thousand of them
        a = q * W.GOLDEN; r = 880 + 150 * ((q * 0.7549) % 1); z = -120 + 560 * ((q * 0.5698) % 1); c = ring(a, r, z); d = ring(a + 1.8 + math.sin(q), 1); s = np.cross(Z, d)
        if np.linalg.norm(c) < 1070 and not (0.15 < (a % math.tau) / math.pi < 0.75 and r < 990):
            w.part = "wasp"; w.rod([c + d * 21 * i for i in range(-2, 3)], 36, 34, 21, lambda i, *_: W.BLUE if i % 2 else WASP, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * min(1, t + 0.15)))
            for m in (-1, 1):
                w.part = "wing"; w.plate(c + s * m * 40 - d * 16 + Z * 10, W.unit(Z + s * m * 0.3), W.unit(s * m - d * 0.6), (24, 10, 56), W.BLUE)


def trogon(w):
    look = lambda t, f, i, q: WASP if math.sin(f) > 0.25 else TROGON
    P = curve([at(620, -60, 420), at(640, 160, 430), at(600, 380, 420), at(500, 520, 420)], 640, 1000, 20); tube_(w, P, [(0, 86), (0.35, 142), (0.75, 128), (1, 100)], "trogon", 30, 13, lambda t, f, i, q: W.BLUE if abs(t - 0.72) < 0.05 else WASP if t > 0.74 else TROGON, X)
    c = at(430, 590, 440); f = W.unit(at(-0.80, -0.42, 0.42)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (124, 118, 128), 230, (30, 15, 30), lambda i, d: W.BLUE if i % 14 == 0 else WASP)
    for m in (-1, 1):
        o = W.unit(s * m + u * 0.32 + f * 0.42); w.part = "eye"; w.plate(c + o * 134, o, u, (48, 22, 48), TROGON); w.plate(c + o * 156, o, u, (24, 17, 24), W.BLUE)
        for i in range(5):
            w.part = "bill"; w.plate(c + f * (128 + 18 * i) + u * (m * (15 + 2 * i) - 10 - (9 * i if m > 0 else 0)), u * m, f, (72 - 11 * i, 24, 17), W.BLUE if i == 4 else TROGON)
        w.part = "scrap"; w.plate(c + f * (236 + 20 * m) - u * (32 + 12 * m) + s * 20 * m, W.unit(Z + u * 0.3), s, (50, 13, 46), PAPER)
        w.part = "foot"; w.rod([at(500 - 22 * i, 170 - 30 * m + 50 * m, 440 + 5 * i) for i in range(4)], 24, 22, 21, lambda i, *_: W.BLUE if i == 3 else PAPER)
    for j in range(-2, 3):                                                 # and a long square tail
        w.part = "tail"; w.rod([v for v in [at(650 + 7 * i + 36 * j, -130 - 38 * i, 420 - 13 * i) for i in range(15)] if np.linalg.norm(v) < 1110], 32, 15, 38, lambda i, *_: W.BLUE if i in (4, 9, 14) else WASP, normal=Z)
    for i in range(9):
        for j in range(3):
            v = at(745 - 5 * abs(i - 4) + 0 * j, 330 - 46 * i, 470 - 52 * j); w.part = "wing"; w.plate(v, W.unit(X + Z * 0.5), Y, (44, 14, 40), W.BLUE if (i + j) % 3 == 0 else WASP)


def build(w):
    trogon(w)
    nest(w)
    P = curve([at(-900, 640, -300), at(-420, 850, -250), at(120, 900, -200), at(700, 740, -260)], 840, 1080, 24); w.part = "bough"; w.rod(list(P), 96, 90, 24, lambda i, *_: W.BLUE if i % 7 == 6 else WASP)
    for q in range(26):
        v = P[(q * 7) % len(P)]; d = W.unit(at(math.cos(2.4 * q), math.sin(2.4 * q) + 0.1, 0.4 * math.sin(q))); w.part = "leaf"
        for i in range(5):
            p = v + d * (84 + 36 * i)
            if 860 < np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Z + d * 0.2), d, (72 * math.sin(math.pi * (i + 0.9) / 5.7) + 6, 12, 36), W.BLUE if i == 4 else WASP)
    B.first(w, "eye", "bill", "scrap", "head", "foot", "tail", "trogon", "wing", "wasp", "bough", "leaf", "paper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 680, 1090).tolist(), "target": at(420, 560, 430).tolist(), "fov": 78},
    "wall": {"pos": at(-760, -420, 860).tolist(), "target": at(-360, -120, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("TreeFrog", "Time"), ("Beetle", "Charge"), ("Macaw", "Space"))]
HIVES = []
