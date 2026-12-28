"""A panda with all four legs in the air behind the core and a face like a shock, and a very small one at the bottom that's just sneezed.

It's sorry. It didn't know that was in there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pandasneeze"
SEED = 1577
NAME = "It Was Only a Small Sneeze"
DESCRIPTION = "She's having her lunch. She's got her back against the wall and her legs out and she's got a bit of bamboo, and it's very quiet. She's eating it like a man eating toast. And there's the baby, it's asleep on the floor, it's about as big as a loaf. And nothing happens. That goes on for a good minute, she has another bit. And then it sneezes. It's only a small sneeze. It's a very small panda. And she goes straight up in the air. She's got her arms out, there's bamboo everywhere, she's looking all round for who did that. And the baby's lying there with its eyes shut. It did it in its sleep. Somebody'd put a camera up in there to see how they were getting on. Two hundred million people have watched it. She sits back. She has a look at the baby, and a look at the bamboo. And she goes on chewing, but she doesn't take her eyes off it."
SUBJECT = "The sneezing baby panda video, giant panda mother startled by her cub's sneeze while eating bamboo."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Zoogarden", "cytoplasm": ("Highkicks", "even"), "sky": "Bambootime"}
ORIGIN = {
    "maker": "living pandas, and a small sneeze",
    "today": "somebody who was having their lunch",
    "needs": "a den in Wolong, on a quiet afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAMBOO, BLACK, PANDA = W.TEAMS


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


def mother(w):
    P = curve([at(0, -500, -400), at(0, -150, -590), at(0, 220, -570), at(0, 500, -330), at(0, 620, -130)], 580, 760, 21); tube_(w, P, [(0, 280), (0.35, 310), (0.75, 262), (1, 170)], "panda", 44, 7, lambda t, f, i, q: BLACK if 0.62 < t < 0.86 else W.BLUE if i % 8 == 7 else PANDA, X)
    c = at(0, 690, 170); f = W.unit(at(0.04, -0.24, 0.97)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (300, 250, 220), 560, (38, 14, 38), lambda i, d: W.BLUE if i % 19 == 0 else PANDA)
    w.part = "muzzle"; ball(w, c + f * 190 - u * 80, (s, u, f), (96, 72, 74), 74, (27, 15, 27), lambda i, d: W.BLUE if i % 8 == 0 else PANDA); w.part = "nose"; w.plate(c + f * 276 - u * 52, f, s, (32, 22, 54), BLACK)
    for i in range(12):                                                    # a face like a shock
        e = i / 12 * math.tau; w.part = "mouth"; w.plate(c + f * 264 - u * 122 + (s * math.cos(e) + u * math.sin(e) * 0.8) * 30, f, s * -math.sin(e) + u * math.cos(e), (13, 22, 16), BLACK)
    for m in (-1, 1):
        o = W.unit(s * m * 0.42 + u * 0.10 + f * 0.90); g = W.unit(np.cross(u, o)); h = np.cross(o, g)
        for rr, n, col, hh in ((88, 17, BLACK, 0), (54, 11, W.BLUE, 14), (18, 4, BLACK, 26)):
            for i in range(n):
                e = i / n * math.tau; w.part = "eye"; d = g * math.cos(e) + h * math.sin(e); w.plate(c + o * (236 + hh) + d * rr, o, d, (math.tau * rr / n * 0.88, 18, 26 if rr > 20 else 20), col)
        for k in range(9):
            a = math.pi * (-0.1 + 1.2 * k / 8)
            for rr in (30, 74):
                w.part = "ear"; w.plate(hold(c + s * m * 232 + u * 196 - f * 20 + (s * math.cos(a) + u * math.sin(a)) * rr, 484, 1150), f, s * -math.sin(a) + u * math.cos(a), (32, 18, rr * 0.38), W.BLUE if rr > 40 and k % 4 == 0 else BLACK)
        A = curve([at(230 * m, 470, -300), at(560 * m, 480, -160), at(790 * m, 560, 40), at(820 * m, 690, 190)], 560, 1090, 21); tube_(w, A, [(0, 180), (0.5, 146), (0.9, 128), (1, 90)], "arm", 30, 14, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BLACK, X)   # she's got her arms out
        L = curve([at(250 * m, -520, -300), at(560 * m, -480, -60), at(740 * m, -380, 220), at(780 * m, -250, 420)], 580, 960, 21); tube_(w, L, [(0, 200), (0.5, 164), (0.9, 146), (1, 116)], "leg", 34, 14, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BLACK, X)
        e = L[-1]; d = W.unit(L[-1] - L[-4]); g = W.unit(np.cross(d, Y)); h = np.cross(g, d)
        for j in range(5):
            a = math.pi * (0.1 + 0.2 * j); w.part = "pad"; w.plate(hold(e + d * 34 + (g * math.cos(a) + h * math.sin(a)) * 66, 484, 1110), d, h, (26, 20, 28), W.BLUE)
        w.plate(hold(e + d * 36 - h * 14, 484, 1110), d, h, (62, 20, 46), W.BLUE)


def baby(w):
    P = curve([at(-190, -610, 420), at(-50, -630, 450), at(110, -610, 460)], 660, 860, 17); tube_(w, P, [(0, 60), (0.5, 88), (1, 62)], "baby", 26, 14, lambda t, f, i, q: BLACK if 0.62 < t < 0.88 else W.BLUE if i % 6 == 5 else PANDA, Y); c = at(190, -580, 500); f = W.unit(at(0.50, 0.12, 0.86)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "babyhead"; ball(w, c, (s, u, f), (78, 70, 70), 120, (24, 14, 24), lambda i, d: W.BLUE if i % 13 == 0 else PANDA)
    for m in (-1, 1):
        o = W.unit(s * m * 0.46 + u * 0.16 + f * 0.86); w.part = "babyeye"; w.rod([c + o * 78 + np.cross(u, o) * 15 * k - u * (3 * k * k) for k in (-1, 0, 1)], 26, 20, 15, BLACK, normal=o); w.part = "babyear"; w.plate(c + s * m * 62 + u * 66, f, u, (42, 18, 38), BLACK); w.part = "babyleg"; w.rod([at(-150 + 190 * (m > 0), -690, 470 + 22 * i) for i in range(4)], 46, 40, 22, BLACK)
    w.part = "babynose"; w.plate(c + f * 80 - u * 12, f, s, (18, 20, 28), BLACK)
    for i in range(46):                                                    # it's only a small sneeze
        a = i * W.GOLDEN; r = 0.42 * math.sqrt((i + 0.5) / 46); t = 110 + 190 * ((i * 0.7549) % 1); d = W.unit(f + s * r * math.cos(a) + u * r * math.sin(a)); p = c + d * t; w.part = "sneeze"
        if np.linalg.norm(p) < 1085:
            w.rod([p, p + d * 20], 12, 12, 20, W.BLUE)


def lunch(w):
    for q in range(26):                                                    # there's bamboo everywhere
        a = q * W.GOLDEN; r = 620 + 330 * ((q * 0.7549) % 1); p = at(r * math.cos(a), r * math.sin(a) * 0.9, -220 + 520 * ((q * 0.5698) % 1)); d = W.unit(at(math.sin(3 * q), math.cos(2 * q), 0.5 * math.sin(q))); w.part = "bamboo"; rd(w, [p + d * 31 * i for i in range(-3, 4)], 26, 26, 30, lambda i, *_: W.BLUE if i == 3 else BAMBOO)
        for m in (-1, 1):
            g = W.unit(np.cross(d, Z) * m + d * 0.7); w.part = "leaf"; rd(w, [p + d * 40 + g * (24 + 25 * i) for i in range(4)], 28, 12, 25, BAMBOO, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    for i in range(280):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 280); p = at(r * math.cos(a), -800, r * math.sin(a)); b = 2.2 * a; w.part = "floor"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(at(0.12 * math.cos(b), 1, 0.12 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (28, 16, 84), W.BLUE if i % 9 == 0 else BAMBOO)


def build(w):
    mother(w)
    baby(w)
    lunch(w)
    B.first(w, "nose", "mouth", "eye", "muzzle", "ear", "head", "pad", "arm", "leg", "panda", "babynose", "babyeye", "babyear", "babyhead", "babyleg", "baby", "sneeze", "bamboo", "leaf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 760, 1080).tolist(), "target": at(0, 660, 180).tolist(), "fov": 82},
    "baby": {"pos": at(420, -420, 1060).tolist(), "target": at(110, -590, 460).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
