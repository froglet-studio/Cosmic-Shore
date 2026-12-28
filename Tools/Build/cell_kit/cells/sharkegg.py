"""A horn shark's egg, which is a screw, with the core for the yolk and somebody small asleep round it.

His mother put it in with her mouth.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sharkegg"
SEED = 1441
NAME = "Lefty Loosey"
DESCRIPTION = "It's an egg, and it's got a thread on it. She laid it on the sand and it was soft, and she'd got about a day. So she picked it up in her mouth and took it to a crack in the rock, and pushed, and turned it, and pushed, and it went in a bit further. When it set it was in there for good. Nobody's going to get that out. Crabs have had a go and seals have had a go, and people who study them have to bring the rock. There's somebody in it, he's got a year in there. He's about as long as a pencil, with a spike on each fin and a face like a small pig. When he's done he comes out of the wide end. He doesn't have to turn it. Nobody knows who showed her about screws, and she can't have seen one."
SUBJECT = "A horn shark (Port Jackson shark) spiral egg case with its embryo."
PARTS = {"nucleus": "Rhino", "membrane": "Vikinghall", "cytoplasm": ("Eelgrass", "twine"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "living horn sharks, and an egg that can be screwed into a rock",
    "today": "an egg with a thread on it",
    "needs": "a crack in a rock with something very firmly in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHARK, ROCK, EGG = W.TEAMS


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


def girth(y):
    """How fat the egg is at a height, wide at the top and a point at the bottom."""
    t = (y + 1010) / 1960; return 60 + 440 * math.sin(math.pi * min(1, max(0, t)) ** 0.82) ** 0.72


def egg(w):
    for m in (0, 1):                                                       # the thread, two of them, like a good screw
        n = 330
        for i in range(n):
            t = i / (n - 1); y = 940 - 1920 * t; a = m * math.pi + t * math.tau * 2.6; r = girth(y); o = at(math.cos(a), 0, math.sin(a)); g = W.unit(at(-math.sin(a) * r, -1920 / (math.tau * 2.6), math.cos(a) * r)); up = np.cross(o, g)
            for j in range(6):
                rr = max(r, 60) + 24 + 34 * j * (0.45 + 0.55 * math.sin(math.pi * min(1, 0.12 + 0.8 * t))); p = o * rr + Y * (y + 13 * j + 0.8 * j * j); w.part = "thread"
                if 474 < np.linalg.norm(p) < 1128:
                    w.plate(p, W.unit(up + o * 0.2), g, (30, 5, 30), W.BLUE if j == 5 else ROCK if (i // 3) % 9 == 0 and j < 4 else EGG)
    for i in range(26):                                                    # the case, open enough to see in
        a = i / 26 * math.tau; V = []
        for k in range(80):
            y = 930 - 24 * k; r = girth(y); aa = a + 0.0013 * (930 - y); p = at(r * math.cos(aa), y, r * math.sin(aa))
            if 474 < np.linalg.norm(p) < 1120:
                V.append(p)
        seg = []
        for v in V + [None]:
            if v is None or (seg and np.linalg.norm(v - seg[-1]) > 60):
                if len(seg) > 2:
                    w.part = "case"; w.rod(seg, 20, 12, 24, lambda k, *_: W.BLUE if k % 9 == 8 else EGG)
                seg = []
            if v is not None:
                seg.append(v)


def pup(w):
    """Asleep, and going all the way round."""
    P = [ring(0.55 - 0.036 * i, 498, 130 + 40 * math.sin(0.05 * i)) for i in range(118)]; n = len(P); w.part = "pup"
    for i in range(n):
        t = i / (n - 1); r = 34 * math.sin(math.pi * min(1, 0.22 + 0.78 * (1 - t))) + 9; g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); o = W.unit(P[i])
        for d in (Z, W.unit(Z * 0.4 + o), W.unit(Z * 0.4 - o * 0.4)):
            w.plate(hold(P[i] + d * r * 0.8, 474, 1120), d, g, (r * 1.25, 15, 16), W.BLUE if i % 9 == 4 else SHARK)
    c = P[0] + Z * 20 + ring(0.62, 26)
    for i, d in enumerate(W.fibonacci(46)):
        w.part = "pup head"; w.plate(hold(c + d * 56, 474, 1130), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (28, 15, 28), W.BLUE if i % 11 == 0 else SHARK)
    for m in (-1, 1):
        g = ring(0.55 + math.pi / 2, 1); w.part = "pup eye"; w.plate(hold(c + Z * 48 + ring(0.55, 30 * m) + g * 16, 474, 1135), Z, g, (17, 22, 17), ROCK)
    for q, i in enumerate((30, 62)):                                       # a fin with a spike on it, twice
        w.part = "pup fin"; o = W.unit(P[i])
        for j in range(4):
            w.rod([hold(P[i + 3 * j] + o * (34 + 17 * k) + Z * 8, 474, 1130) for k in range(5 - j)], 26, 13, 17, lambda k, *_, j=j: W.BLUE if j == 0 and k == 4 else SHARK, normal=Z)


def rock(w):
    for i in range(520):                                                   # the crack it's been screwed into
        a = i * W.GOLDEN; y = -430 - 560 * ((i * 0.7549) % 1); r = girth(y) + 250 + 130 * abs(math.sin(2.5 * a + 0.004 * y)); p = at(r * math.cos(a), y, r * math.sin(a)); w.part = "rock"
        if math.sin(a) > 0.35 and y > -700 or not 500 < np.linalg.norm(p) < 1105:
            continue
        w.plate(p, W.unit(-at(math.cos(a), -0.3, math.sin(a)) + ring(3 * i, 0.4)), Y, (92, 8, 84), W.BLUE if i % 10 == 0 else ROCK)
    for q in range(30):                                                    # weed, waving about
        a = q * W.GOLDEN; b = at(820 * math.cos(a), -560, 820 * math.sin(a) - 60); V = [b + Y * 25 * j + at(26 * math.sin(0.35 * j + q), 0, 18 * math.cos(0.3 * j + 2 * q)) for j in range(16 + q % 8)]; V = [v for v in V if 520 < np.linalg.norm(v) < 1105]; w.part = "weed"
        if b @ Z < 420 and len(V) > 4:
            w.rod(V, 26, 12, 25, lambda j, *_: W.BLUE if j % 6 == 5 else SHARK, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    pup(w)
    egg(w)
    rock(w)
    B.first(w, "pup eye", "pup head", "pup fin", "pup", "thread", "case", "weed", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pup": {"pos": at(420, 300, 960).tolist(), "target": at(400, 240, 160).tolist(), "fov": 78},
    "top": {"pos": at(300, 880, 740).tolist(), "target": at(0, 560, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Shark", "Mass"), ("Seahorse", "Time"), ("Crab", "Charge"), ("Scyliorhinus", "Space"))]
HIVES = []
