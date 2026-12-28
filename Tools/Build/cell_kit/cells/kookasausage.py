"""A kookaburra on a branch over the core with a string of sausages in its beak, and the barbecue they came off.

It was one sausage. The others came with it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "kookasausage"
SEED = 1608
NAME = "It Only Wanted the End One"
DESCRIPTION = "You've got to keep moving. That's what he tells people. You stand there with your tongs and you keep looking round. So he's got the onions on, and he's got a beer, and somebody says something to him about the cricket. That's all it took. It doesn't make a noise, it comes in from behind, it's got a run at it from the gum tree. And it's gone. And he looks down, and there's a gap. It's up on the branch, it's got hold of the end one. Well, he'd not cut them up. So there's nine of them, they're all coming out of its mouth, they go right round and down, one's still on the grill. And it bangs it on the branch. It does that with a snake, it thinks it's a snake, it's making sure. It's giving it a proper whack. And everybody's stood there with a bit of bread. And then it starts laughing. And there's another one across the road starts, and there's one on the roof. He says, that's not at me, it's territorial."
SUBJECT = "Kookaburra stealing sausages from a barbecue, string of sausages in its bill, gum tree, Australia."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Elevenofthem", "cytoplasm": ("Leaf", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living kookaburra, and somebody who looked round",
    "today": "a man with some tongs",
    "needs": "a back garden in Wollongong, on Boxing Day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, SAUSAGE, KOOK = W.TEAMS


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


def kook(w):
    c = at(700, 330, 120); a = W.unit(at(-0.30, 0.92, 0.10)); f = W.unit(at(-0.86, -0.28, 0.42)); f = W.unit(f - a * (f @ a)); s = np.cross(a, f); w.part = "body"
    P = curve([c - a * 210 - f * 60, c - a * 90 - f * 10, c + a * 40 + f * 14, c + a * 170 + f * 4], 560, 1000, 21); tube_(w, P, [(0, 78), (0.3, 150), (0.65, 160), (1, 120)], "body", 34, 14, lambda t, g, i, q: W.BLUE if i % 5 == 4 else KOOK, Z)
    h = c + a * 280 + f * 20; h = hold(h, 560, 900); g = W.unit(at(-0.93, 0.05, 0.36)); r = W.unit(np.cross(Y, g)); u = np.cross(g, r); w.part = "head"; ball(w, h, (r, u, g), (168, 146, 178), 250, (36, 16, 36), lambda i, d: W.BLUE if d[1] < -0.25 or i % 12 == 0 else KOOK)
    for m in (-1, 1):
        o = r * m; eye_(w, h + o * 166 + u * 30 + g * 40, o, u, 46, SAUSAGE); w.part = "mask"; rd(w, [h + o * (150 - 9 * i) + g * (0 - 40 * i) + u * (20 - 3 * i) for i in range(4)], 62, 22, 38, SAUSAGE, normal=o)
        w.part = "wing"
        for i in range(4):
            for j in range(8 - i):
                p = c + s * m * (154 - 6 * i) + a * (120 - 48 * j) - f * (54 * i - 50); 
                if 484 < np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(s * m), a, (50, 16, 44), W.BLUE if i in (1, 3) and j % 2 else KOOK)
    for k, t in ((0.10, 8), (-0.12, 8)):                                   # a beak like a pair of tongs
        d = W.unit(g + u * k); w.part = "bill"; w.rod([h + g * 150 + d * (20 + 33 * i) for i in range(t)], 132, 62, 33, lambda i, *_: W.BLUE if i == t - 1 else SAUSAGE if k > 0 else KOOK, taper=lambda t1: 1.15 - 0.75 * t1)
    for i in range(4):
        w.part = "tuft"; rd(w, [h + u * (140 + 24 * j) - g * (30 + 38 * i + 14 * j) for j in range(3)], 30, 18, 25, KOOK)
    w.part = "tail"; rd(w, [c - a * (260 + 38 * i) - f * (70 + 13 * i) for i in range(7)], 124, 20, 38, lambda i, *_: W.BLUE if i % 2 else KOOK, normal=f)


def links(w):
    K = curve([at(270, 690, 330), at(-40, 720, 330), at(-330, 650, 290), at(-570, 440, 240), at(-650, 130, 230), at(-590, -200, 270), at(-430, -430, 330), at(-200, -520, 380)], 600, 800, 11); L = len(K); n = 9
    for q in range(n):                                                     # he'd not cut them up
        a, b = int(L * q / n), int(L * (q + 1) / n) - 1; S = K[a:b]; m = len(S)
        for i in range(0, m, 3):
            t = i / (m - 1); r = 58 * math.sqrt(max(0.05, 1 - (2 * t - 1) ** 4)); d = W.unit(S[min(i + 1, m - 1)] - S[max(i - 1, 0)]); g = W.unit(np.cross(d, W.unit(S[i]))); h = np.cross(g, d); w.part = "sausage"
            for j in range(9):
                e = j / 9 * math.tau; o = g * math.cos(e) + h * math.sin(e); w.plate(S[i] + o * r, o, d, (math.tau * r / 9 * 0.86, 17, 30), W.BLUE if (j + i // 3) % 7 == 0 else SAUSAGE)


def garden(w):
    B0 = curve([at(1010, 40, 60), at(860, 70, 110), at(660, 60, 130), at(480, 110, 140)], 500, 1080, 24); w.part = "bough"; w.rod(list(B0), 84, 76, 24, lambda i, *_: W.BLUE if i % 6 == 5 else TREE)
    for q in range(30):                                                    # gum leaves
        t = (q * 0.7549) % 1; b = B0[int(t * (len(B0) - 1))]; a = 2.4 * q; V = [b + at(0.5 * math.cos(a), -0.8, 0.6 * math.sin(a)) * (60 + 27 * i) for i in range(6)]; w.part = "leaf"; rd(w, V, 40, 14, 28, lambda i, *_: W.BLUE if i % 3 == 2 else TREE, taper=lambda t1: 0.5 + 0.9 * math.sin(math.pi * t1))
    for i in range(-7, 8):                                                 # the barbecue
        w.part = "grill"; rd(w, [at(-60 + 56 * i, -640, 130 + 62 * j) for j in range(8)], 24, 14, 60, lambda j, *_: W.BLUE if j % 4 == 0 else TREE)
    for i in range(-8, 9):
        for z in (110, 620):
            for j in range(3):
                p = at(-60 + 56 * i, -690 - 56 * j, z - 16 * j); w.part = "pan"
                if np.linalg.norm(p) < 1112:
                    w.plate(p, Z, Y, (52, 10, 52), W.BLUE if j == 0 else TREE)
    for q in range(4):
        w.part = "sausage"; c = at(120 + 64 * (q % 2) + 60 * q - 40, -590, 300 + 60 * (q % 2)); w.rod([c + at(0, 0, 27 * i) for i in range(-3, 4)], 46, 44, 26, lambda i, *_: W.BLUE if i % 3 == 0 else SAUSAGE)
    for q in range(5):
        w.part = "smoke"; rd(w, [at(-260 + 130 * q + 26 * math.sin(0.8 * i + q), -570 + 30 * i, 470) for i in range(5)], 18, 14, 27, W.BLUE)
    b = at(-560, -760, 420); h, s = man_(w, b, 250, W.unit(at(0.5, 0.55, 0.66)), TREE, KOOK, "man"); w.part = "tongs"; rd(w, [h + at(80 + 12 * i, -60 + 24 * i, 60) for i in range(7)], 16, 16, 25, W.BLUE)
    for i in range(320):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 320); b1 = 2.3 * i; p = at(r * math.cos(a), -850 + 10 * math.sin(i), r * math.sin(a)); w.part = "lawn"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(at(math.cos(b1), 0.5, math.sin(b1))), W.unit(Y + at(math.cos(b1), 0, math.sin(b1)) * -0.5), (30, 6, 50), W.BLUE if i % 8 == 0 else TREE)


def build(w):
    kook(w)
    links(w)
    garden(w)
    B.first(w, "eye", "mask", "bill", "head", "tuft", "wing", "tail", "body", "sausage", "bough", "leaf", "manface", "man", "tongs", "smoke", "grill", "pan", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 760, 1100).tolist(), "target": at(480, 560, 180).tolist(), "fov": 82},
    "grill": {"pos": at(-160, -300, 1140).tolist(), "target": at(-160, -520, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Bee", "Space"))]
HIVES = []
