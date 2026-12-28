"""A puma lying right round the core with three spotted kittens inside her, seen from above, and a purr going out from the lot of them.

It's the biggest thing that purrs. The lion can't.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pumapurr"
SEED = 1558
NAME = "You Can Feel It Through the Floor"
DESCRIPTION = "She weighs as much as you do and she can jump over a van, and she goes prrr. That's all she's got. She can't roar, she's not got the throat for it, a lion's got a bit of string in there that wobbles and she's just got the bone. So she's never frightened anybody by post. She's got a squeak. But she can do that, in and out, without stopping, and she's got the three of them in there with their eyes not open, and they can't hear it yet, they can only feel it. That's how they find her. They've got spots, she hasn't, they'll go off. And one of them's started. It's about as big as a slipper, and it's going like a very small fridge. She's got forty different names, she's in the book for it, puma and cougar and catamount and painter, and she doesn't answer to any of them. She's asleep. It hasn't stopped."
SUBJECT = "puma mother purring with spotted kittens in a den, cougar, mountain lion, catamount, large cat that purrs"
PARTS = {"nucleus": "Knittingball", "membrane": "Catasleep", "cytoplasm": ("Paw", "even"), "sky": "Catwatch"}
ORIGIN = {
    "maker": "living pumas, and somewhere out of the wind",
    "today": "somebody who can't roar and doesn't mind",
    "needs": "a cave under a rock in Idaho",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEDGE, SPOT, PUMA = W.TEAMS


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


def puma(w):
    P = curve([ring(math.radians(128 - 244 * t), 800 - 20 * math.sin(math.pi * t), 40) for t in np.linspace(0, 1, 18)], 700, 900, 21); tube_(w, P, [(0, 112), (0.12, 146), (0.45, 158), (0.8, 164), (1, 88)], "puma", 35, 9, lambda t, f, i, q: W.BLUE if i % 9 == 8 else PUMA, Z)
    c = ring(math.radians(150), 800, 170); f = W.unit(ring(math.radians(150 + 70), 0.8) + Z * 0.75); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (156, 132, 146), 280, (32, 15, 32), lambda i, d: W.BLUE if i % 15 == 0 else PUMA)
    w.part = "muzzle"; ball(w, c + f * 124 - u * 34, (s, u, f), (82, 60, 66), 80, (27, 15, 27), lambda i, d: SPOT if abs(d[0]) > 0.6 else W.BLUE if i % 8 == 0 else PUMA); w.part = "nose"; w.plate(c + f * 196 - u * 8, f, s, (28, 24, 44), SPOT)
    for m in (-1, 1):                                                      # she's asleep
        o = W.unit(s * m * 0.58 + u * 0.30 + f * 0.76); g = W.unit(np.cross(u, o)); w.part = "eye"; w.rod([c + o * 158 + g * 20 * k - u * (9 - 3 * k * k) for k in range(-2, 3)], 22, 22, 20, SPOT, normal=o)
        for k in range(8):
            a = math.pi * k / 7
            for rr in (22, 50):
                w.part = "ear"; w.plate(c + s * m * 116 + u * 104 - f * 20 + (s * math.cos(a) + u * math.sin(a)) * rr, W.unit(f + u * 0.3), s * -math.sin(a) + u * math.cos(a), (26, 18, rr * 0.38), SPOT if rr < 40 else W.BLUE if k == 3 else PUMA)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 160 + s * m * (86 + 24 * i) - u * (36 - 14 * j - 4 * i * j) for i in range(6)], 11, 11, 24, W.BLUE)
    T = [ring(math.radians(-116 - 4.4 * i), 830 + 34 * math.sin(0.35 * i), 40 + 5 * i) for i in range(17)]; w.part = "tail"; w.rod(T, 78, 72, 63, lambda i, *_: SPOT if i > 13 else W.BLUE if i % 5 == 4 else PUMA)
    for d0, sw, n in ((112, 30, 11), (92, -22, 9), (-66, 28, 11), (-88, -20, 9)):
        a = math.radians(d0); V = [ring(a + math.radians(sw) * i / n, 920 + 14 * i - 2.2 * i * i * 0.3, -10 - 11 * i) for i in range(n)]; w.part = "leg"; w.rod([v for v in V if np.linalg.norm(v) < 1100], 84, 74, 40, lambda i, *_: W.BLUE if i in (n - 1, n - 2) else PUMA, taper=lambda t: 1.2 - 0.3 * t)


def kitten(w, a, q):
    P = curve([ring(a - 0.26, 596, 70), ring(a, 590, 90), ring(a + 0.22, 600, 100)], 560, 680, 18); tube_(w, P, [(0, 54), (0.4, 80), (1, 56)], "kitten", 26, 13, lambda t, f, i, q1: PUMA if (i * 2 + int(f * 2.2)) % 4 == 0 else SPOT, Z)   # they've got spots
    c = ring(a + 0.36, 610, 130); f = W.unit(ring(a + math.pi / 2 + 0.3, 1) + Z * 0.5); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); C = SPOT; w.part = "kithead"; ball(w, c, (s, u, f), (64, 58, 60), 80, (24, 14, 24), lambda i, d: W.BLUE if i % 9 == 0 else C)
    for m in (-1, 1):
        w.part = "kitear"; w.rod([c + s * m * 40 + u * (52 + 13 * i) for i in range(3)], 34, 15, 13, PUMA, normal=f, taper=lambda t: 1.2 - 0.6 * t); o = W.unit(s * m * 0.6 + u * 0.25 + f * 0.75); w.part = "kiteye"; w.plate(c + o * 70, o, s, (12, 16, 26), W.BLUE)


def purr(w):
    for k in range(4):                                                     # in and out, without stopping
        r = 640 + 118 * k; n = 60 + 10 * k; w.part = "purr"
        for i in range(n):
            a = i / n * math.tau; p = ring(a, r + 17 * math.sin(20 * a), 330 - 20 * k)
            if i % 6 < 4 and np.linalg.norm(p) < 1112:
                w.plate(p, Z, ring(a + math.pi / 2, 1), (15 + 2 * k, 13, math.tau * r / n * 0.84), W.BLUE if i % 6 == 0 else SPOT)
    for i in range(330):
        a = i * W.GOLDEN; r = 470 + 570 * math.sqrt((i + 0.5) / 330); p = ring(a, r, -250 - 0.12 * (r - 470)); b = 2.3 * a; w.part = "ledge"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.12)), ring(b, 1), (54, 14, 60), W.BLUE if i % 10 == 0 else LEDGE)


def build(w):
    puma(w)
    for q, a in enumerate((-0.2, 0.75, 1.7)):
        kitten(w, a - 0.9, q)
    purr(w)
    B.first(w, "nose", "eye", "ear", "whisker", "muzzle", "head", "kiteye", "kitear", "kithead", "kitten", "tail", "leg", "puma", "purr", "ledge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 120, 980).tolist(), "target": at(-660, 360, 160).tolist(), "fov": 78},
    "kits": {"pos": at(520, -320, 820).tolist(), "target": at(460, -60, 80).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Vulture", "Charge"), ("Mouse", "Space"))]
HIVES = []
