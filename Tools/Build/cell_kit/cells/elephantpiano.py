"""The front of an elephant, listening, with its ears out and its trunk round the core, and somebody playing the piano to it.

It's blind. It's sixty-one. It's never heard this one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantpiano"
SEED = 1630
NAME = "Play the Slow One Again"
DESCRIPTION = "He'd got a truck to bring it up the mountain. It's an upright, it's a bit damp, it's not been the same since. And he's put it down in the grass and he's sat down at it. They've had a hard time, these ones, they pulled logs for fifty years, there's one can't see at all. And she's come up behind him. You don't hear them. There's a sort of a warm wind on your neck. And he thought, well, he'd start with something quiet. So it's the Beethoven, the slow one. And she'd been eating, and she stopped. She's got it in her mouth, there's a bit of bamboo sticking out and she isn't chewing it. She's put her ears out. She's brought her trunk round, ever so slowly, and she's put the end of it on the wood, at the side, where it hums. He can't look round. He's got to the end and nobody's moved. There's a whole valley with nobody saying a word. So he goes back to the start."
SUBJECT = "A living blind elephant listening to a man playing an upright piano outdoors in Thailand."
PARTS = {"nucleus": "Itusedtobecolder", "membrane": "Zoogarden", "cytoplasm": ("Concerto", "even"), "sky": "Readyornotthen"}
ORIGIN = {
    "maker": "a living elephant, and an old upright",
    "today": "a man who'd brought a piano up a mountain",
    "needs": "a clearing beside the river Kwai, in the late afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MEADOW, PIANO, ELEPHANT = W.TEAMS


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
    c = at(0, 680, 130); f = W.unit(at(0, -0.05, 1)); s, u = hd(w, c, f, (260, 220, 190), 430, (46, 11, 46), lambda i, d: W.BLUE if i % 13 == 0 else ELEPHANT)
    for m in (-1, 1):                                                      # she's put her ears out
        for r in range(8):
            n = 6 + r
            for i in range(n):
                a = math.radians(64 - 138 * i / (n - 1)); R = 60 + 56 * r; p = c + at(m * (270 + R * math.cos(a) * 1.05), 50 + R * math.sin(a) * 0.98, -30 - 8 * r); w.part = "ear"
                if 488 < np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(Z + X * m * 0.15), at(m * math.cos(a), math.sin(a), 0), (math.radians(138) * R / n * 0.84, 12, 49), W.BLUE if r == 7 or (r == 3 and i % 2) else ELEPHANT)
        eye_(w, c + at(m * 150, 20, 170), W.unit(at(m * 0.45, 0, 0.9)), Y, 54, PIANO)
        T = [at(m * (120 + 8 * i), 540 - 24 * i, 350 + 20 * i) for i in range(5)]; w.part = "tusk"; rd(w, T, 34, 34, 28, W.BLUE)
        L = curve([at(m * 640, 330, -60), at(m * 690, 60, -40), at(m * 680, -300, -20), at(m * 670, -620, 0)], 600, 1000, 26); tube_(w, L, [(0, 150), (0.6, 112), (1, 124)], "leg", 42, 7, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
        for g in (-1, 0, 1):
            w.part = "nail"; w.plate(L[-1] + at(54 * g, 0, 118 - 12 * abs(g)), Z, Y, (42, 24, 40), W.BLUE)
    K = curve([at(0, 580, 330), at(160, 540, 300), at(400, 420, 230), at(580, 120, 240), at(560, -210, 280), at(400, -430, 340), at(250, -520, 400)], 560, 760, 20); tube_(w, K, [(0, 88), (0.4, 62), (1, 38)], "trunk", 32, 9, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z)


def piano(w):
    b = at(0, -640, 520)
    for i in range(-4, 5):
        for j in range(5):
            p = b + at(58 * i, -20 + 54 * j, -110); w.part = "piano"; w.plate(p, Z, Y, (55, 70, 51), W.BLUE if j == 4 else PIANO)
        w.part = "key"; w.plate(b + at(58 * i, 92, -40), Y, Z, (52, 18, 74), W.BLUE if i % 2 else MEADOW); w.part = "top"; w.plate(b + at(58 * i, 226, -110), Y, X, (70, 18, 55), PIANO)
    for m in (-1, 1):
        w.part = "side"; rd(w, [b + at(m * 270, -20 + 50 * j, -70) for j in range(5)], 50, 130, 48, PIANO)
    h, s = man_(w, at(0, -770, 660), 200, W.unit(at(0, 0.4, -0.9)), MEADOW, ELEPHANT, "man"); w.part = "arm"
    for m in (-1, 1):
        rd(w, [h + at(m * (60 + 14 * i), -70 - 8 * i, -20 - 26 * i) for i in range(5)], 28, 28, 27, MEADOW)
    for i in range(520):
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 520); q = at(r * math.cos(a), -760 + 12 * math.sin(i), r * math.sin(a) - 40); w.part = "grass"
        if np.linalg.norm(q) < 1104:
            w.plate(q, W.unit(Y + X * 0.2 * math.sin(2 * i)), X, (56, 12, 56), W.BLUE if i % 7 == 0 else MEADOW)


def build(w):
    elephant(w)
    piano(w)
    B.first(w, "eye", "tusk", "trunk", "nail", "head", "ear", "manface", "man", "arm", "key", "top", "side", "piano", "leg", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 620, 1200).tolist(), "target": at(0, 560, 240).tolist(), "fov": 88},
    "man": {"pos": at(-420, -420, 1080).tolist(), "target": at(0, -600, 480).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Moth", "Space"))]
HIVES = []
