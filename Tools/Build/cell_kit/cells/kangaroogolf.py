"""Two kangaroos standing on a golf green with the core between them, and it's the ball, and they're looking at it.

They live on the fourteenth. There's a man would like to play through.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kangaroogolf"
SEED = 1622
NAME = "Do You Think It Is Going to Do Anything"
DESCRIPTION = "He's on in two. He's never been on in two. He's got a little putter, he's had a lesson, and there's a hole about nine feet away and there's a hush come down. And he's looked up. There's two of them. They're as big as he is, they've got shoulders, they've got their arms folded. They've come over from the trees. They're not doing anything, they're looking at the ball. One of them's looked at him and then it's looked at the ball. It's worse than people. There's about three hundred live here, they were here before it was golf, they do the grass. So he says, excuse me. They've got lovely ears, and one of them turned one round. Well, he putted it. It went right between them. They watched it go, their heads went round both together, and it went in. And neither of them said a word to anybody, and he's got to go back in there and tell them that he had witnesses."
SUBJECT = "Two living kangaroos standing on a golf course green looking at the ball."
PARTS = {"nucleus": "Herturn", "membrane": "Cupfinal", "cytoplasm": ("Fore", "even"), "sky": "Hewastoldawallaby"}
ORIGIN = {
    "maker": "living kangaroos, and somebody's best shot",
    "today": "a man with a putter",
    "needs": "the fourteenth green, at Anglesea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, GOLF, KANGAROO = W.TEAMS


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


def roo(w, m, dy):
    look = lambda t, f, i, q: W.BLUE if i % 7 == 6 else KANGAROO
    P = curve([at(720 * m, -440, -10), at(760 * m, -200, 40), at(700 * m, 90, 90), at(600 * m, 350 + dy, 130), at(560 * m, 540 + dy, 160)], 620, 860, 22); tube_(w, P, [(0, 170), (0.25, 210), (0.6, 140), (0.85, 88), (1, 70)], "roo", 38, 7, look, Z)
    c = at(530 * m, 640 + dy, 200); f = W.unit(at(-0.80 * m, -0.42, 0.42)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (112, 108, 140), 210, (33, 10, 33), lambda i, d: W.BLUE if i % 12 == 0 else KANGAROO); w.part = "snout"; w.rod([c + f * (124 + 21 * i) - u * (12 + 3 * i) for i in range(6)], 84, 72, 21, lambda i, *_: KANGAROO, taper=lambda t: 1.12 - 0.4 * t); w.part = "nose"; w.plate(c + f * 254 - u * 22, f, s, (48, 20, 36), GOLF)
    for g in (-1, 1):
        eye_(w, c + s * g * 104 + u * 34 + f * 44, W.unit(s * g + u * 0.2), f, 50, GOLF); w.part = "ear"; rd(w, [hold(c - f * (30 + 5 * i) + s * g * (44 + 14 * i) + u * (84 + 27 * i), 500, 1120) for i in range(7)], 62, 18, 28, lambda i, *_: W.BLUE if 1 < i < 5 else KANGAROO, normal=W.unit(f * 0.6 + s * g * 0.5), taper=lambda t: 0.65 + 0.7 * math.sin(math.pi * (0.15 + 0.75 * t)))
        A = curve([at(650 * m, 290 + dy, 130 + 90 * g), at(520 * m, 150 + dy, 260 + 90 * g), at(420 * m, 190 + dy * 0.5, 380 + 60 * g)], 530, 900, 20); w.part = "arm"; w.rod(list(A), 50, 46, 20, lambda i, *_: W.BLUE if i > len(A) - 4 else KANGAROO, taper=lambda t: 1.3 - 0.5 * t)
        H = curve([at(770 * m, -230, 40 + 150 * g), at(620 * m, -400, 90 + 170 * g), at(790 * m, -590, 60 + 170 * g)], 600, 1000, 22); w.part = "thigh"; w.rod(list(H), 120, 60, 22, lambda i, *_: W.BLUE if i % 6 == 5 else KANGAROO, taper=lambda t: 1.35 - 0.85 * t); w.part = "foot"; rd(w, [at((800 - 34 * i) * m, -630 - 2 * i, 60 + 170 * g) for i in range(10)], 62, 40, 34, lambda i, *_: W.BLUE if i > 7 else KANGAROO)
    T = curve([at(800 * m, -430, -90), at(900 * m, -480, -150), at(860 * m, -560, -330), at(640 * m, -600, -480)], 700, 1090, 24); w.part = "tail"; w.rod(list(T), 110, 60, 24, lambda i, *_: W.BLUE if i % 6 == 5 else KANGAROO, taper=lambda t: 1.3 - 0.9 * t)


def green(w):
    for i in range(560):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 560); p = at(r * math.cos(a), -700, r * math.sin(a) + 60); w.part = "green"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (62, 28, 62), GOLF if int((p @ X + 2000) / 130) % 2 else GREEN)
    b = at(-190, -690, -480); w.part = "pole"; rd(w, [b + Y * 52 * i for i in range(28)], 24, 24, 50, lambda i, *_: W.BLUE if i % 4 < 2 else GOLF); w.part = "flag"
    for i in range(8):
        for j in range(5 - i // 2):
            p = b + at(40 + 50 * i, 1320 - 54 * j - 20 * i, 30 * math.sin(0.9 * i)); 
            if np.linalg.norm(p) < 1118:
                w.plate(p, W.unit(Z + X * 0.4 * math.cos(0.9 * i)), X, (50, 26, 47), GOLF)
    h, s = man_(w, at(-60, -680, 560), 250, W.unit(at(0.2, 0.3, 0.9)), GOLF, KANGAROO, "man"); w.part = "putter"; rd(w, [at(40 + 10 * i, -500 - 26 * i, 640) for i in range(7)], 14, 14, 24, W.BLUE); w.part = "bag"; rd(w, [at(-250, -660 + 34 * i, 560) for i in range(6)], 82, 76, 32, lambda i, *_: W.BLUE if i == 4 else GOLF); w.part = "club"
    for q in range(5):
        rd(w, [at(-250 + 20 * (q - 2) + 4 * (q - 2) * i, -470 + 26 * i, 560) for i in range(4)], 12, 12, 24, W.BLUE)


def build(w):
    roo(w, 1, 0)
    roo(w, -1, 50)
    green(w)
    B.first(w, "nose", "eye", "ear", "snout", "head", "arm", "foot", "thigh", "roo", "tail", "manface", "putter", "club", "man", "bag", "pole", "flag", "green")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "faces": {"pos": at(0, 660, 1170).tolist(), "target": at(0, 520, 200).tolist(), "fov": 92},
    "man": {"pos": at(60, -300, 1160).tolist(), "target": at(-60, -560, 480).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Swallow", "Space"))]
HIVES = []
