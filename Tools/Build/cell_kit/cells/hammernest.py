"""A hammerkop putting one more stick on an enormous nest, with the core indoors.

It's a brown bird about as big as a duck.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hammernest"
SEED = 1417
NAME = "It Only Needs One More Stick"
DESCRIPTION = "That's a nest. It's taller than you are and a man could stand on the roof, and one has. It's got eight thousand sticks in it, and mud on the inside walls, and one front door, underneath, so that nobody can get in who can't fly up a drain. The two of them made it in six weeks. They're the size of a duck. They've put things on it, there's a bone, and a bicycle inner tube, and somebody's sock. When it's finished an owl will come and look at it and move in, and they'll go and build another one. There'll be a snake downstairs, and bees. They build four a year whether they need them or not. He's brought a stick. She's looking at the stick. She's going to move it."
SUBJECT = "A pair of hammerkops (hamerkop) building their enormous stick nest."
PARTS = {"nucleus": "Isthistheone", "membrane": "Treetown", "cytoplasm": ("Bee", "even"), "sky": "Oasis"}
ORIGIN = {
    "maker": "living hammerkops, and a tree that can take the weight",
    "today": "a house that's too big for whoever built it",
    "needs": "a tree with a roof on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ODDS, STICK, BIRD = W.TEAMS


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


def nest(w):
    D = W.unit(at(0.0, -0.16, 1.0))                                        # the front door
    for k in range(4):
        n = (300, 330, 330, 260)[k]
        for i, d in enumerate(W.fibonacci(n)):
            r = 550 + 62 * k + 24 * math.sin(4.1 * i); open_ = d @ D
            if open_ > 0.70 - 0.035 * k or (d @ Y < -0.80):
                continue
            t = W.unit(np.cross(d, Y if abs(d @ Y) < 0.94 else X)); b = np.cross(d, t); a = 0.45 * math.sin(2.7 * i + k) + (0.5 if k % 2 else -0.5); g = t * math.cos(a) + b * math.sin(a) * 0.8; L = 3 + (i * 5 + k) % 3; w.part = "stick"; w.rod([hold(d * r + g * 40 * (j - (L - 1) / 2) + d * 13 * (j - (L - 1) / 2) * (1 if i % 2 else -1), 500, 930) for j in range(L)], 21, 19, 40, lambda j, *_, i=i, L=L: W.BLUE if j == L - 1 and i % 2 else (ODDS, BIRD, STICK, STICK)[k], taper=lambda t: 1.2 - 0.4 * t)
    t = W.unit(np.cross(Y, D)); b = np.cross(D, t)                         # mud, smoothed by hand, if they had one
    for k in range(3):
        th = 0.70 - 0.012 * k; r = 590 + 58 * k; n = int(math.tau * r * math.sin(th) / 58)
        for q in range(n):
            a = q / n * math.tau; d = W.unit(D * math.cos(th) + (t * math.cos(a) + b * math.sin(a)) * math.sin(th)); w.part = "mud"; w.plate(hold(d * r, 480, 1000), W.unit(D * math.sin(th) - (t * math.cos(a) + b * math.sin(a)) * math.cos(th)), D, (52, 17, 50), W.BLUE if (q + k) % 9 == 0 else ODDS)


def bird(w, c, f, k, stick):
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); g = W.unit(f * 0.88 + u * 0.36); w.part = "bird"
    b = B.Body(B.path([c - g * 130 * k, c - g * 50 * k, c + g * 40 * k, c + g * 116 * k]), [(0, 26 * k), (0.4, 76 * k), (0.75, 74 * k), (1, 44 * k)], [(0, 22 * k), (0.4, 72 * k), (0.75, 74 * k), (1, 44 * k)], back=u); skin(w, b, 11, 28, 15, lambda t, f, i, q: ("bird", W.BLUE if i % 4 == 3 else BIRD))
    N = [c + g * 116 * k + (u * 24 * i + f * 6 * i) * k for i in range(4)]; w.part = "neck"; w.rod([hold(v, 474, 1130) for v in N], 58 * k, 54 * k, 24 * k, BIRD); h = N[-1] + (u * 44 + f * 12) * k; w.part = "head"; ball(w, h, (s, u, f), (46 * k, 50 * k, 58 * k), 30, (28, 16, 28), lambda i, d: W.BLUE if i % 9 == 0 else BIRD)
    w.part = "hammer"; w.rod([hold(h + f * (62 + 21 * i) * k - u * (4 + 3 * i) * k, 474, 1140) for i in range(6)], 36 * k, 26 * k, 21 * k, lambda i, *_: W.BLUE if i == 5 else ODDS, normal=s, taper=lambda t: 1.25 - 0.8 * t); w.rod([hold(h - f * (52 + 21 * i) * k + u * (12 + 7 * i) * k, 474, 1140) for i in range(6)], 38 * k, 24 * k, 21 * k, lambda i, *_: W.BLUE if i == 5 else BIRD, normal=s, taper=lambda t: 1.25 - 0.7 * t)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(h + f * 20 * k + s * m * 52 * k + u * 12 * k, 474, 1140), s * m, u, (20, 20, 20), ODDS)
        for j in range(4):
            w.part = "wing"; w.rod([hold(c + g * (66 - 14 * j) * k + s * m * (100 - 7 * j) * k + u * (22 - 17 * j) * k - g * 23 * i * k, 474, 1130) for i in range(8)], 26 * k, 14, 22 * k, lambda i, *_, j=j: W.BLUE if (i + j) % 5 == 4 else BIRD, normal=s * m)
        w.part = "foot"; w.rod([hold(c + s * m * 30 * k - u * (76 + 21 * i) * k, 474, 1130) for i in range(4)], 16, 16, 20, ODDS); w.rod([hold(c + s * m * 30 * k - u * 148 * k + f * 18 * i, 474, 1130) for i in range(-1, 3)], 15, 13, 17, ODDS)
    w.part = "tail"; w.rod([hold(c - g * (142 + 22 * i) * k, 474, 1130) for i in range(5)], 62 * k, 18, 22 * k, lambda i, *_: W.BLUE if i % 2 else BIRD, normal=u)
    if stick:
        w.part = "new stick"; q = h + f * 128 * k - u * 24 * k; w.rod([hold(q + W.unit(s + u * 0.2) * 30 * i, 474, 1140) for i in range(-6, 7)], 24, 24, 29, lambda i, *_: W.BLUE if i in (0, 12) else ODDS)


def odds(w):
    c = at(-560, 560, 330); w.part = "tyre"; o = W.unit(c); t = W.unit(np.cross(o, Y)); b = np.cross(o, t)   # an inner tube, a sock and a bone
    for q in range(26):
        a = q / 26 * math.tau; w.plate(hold(W.unit(c) * 905 + (t * math.cos(a) + b * math.sin(a)) * 118, 474, 1100), o, -t * math.sin(a) + b * math.cos(a), (30, 26, 27), W.BLUE if q % 6 == 0 else ODDS)
    o = W.unit(at(0.72, 0.35, 0.60)); t = W.unit(np.cross(o, Y)); b = np.cross(o, t); q0 = o * 900; w.part = "sock"; w.rod([hold(q0 - Y * 25 * i, 474, 1100) for i in range(7)], 62, 25, 24, lambda i, *_: W.BLUE if i in (1, 3) else ODDS, normal=o); w.rod([hold(q0 - Y * 158 + t * (34 + 25 * i), 474, 1100) for i in range(4)], 58, 25, 24, ODDS, normal=o)
    o = W.unit(at(-0.86, -0.05, 0.50)); t = W.unit(np.cross(o, Y) + Y * 0.5); w.part = "bone"; w.rod([hold(o * 905 + t * 25 * i, 474, 1100) for i in range(-4, 5)], 27, 27, 24, ODDS)
    for e in (-1, 1):
        for g in (-1, 1):
            w.plate(hold(o * 905 + t * e * 128 + np.cross(o, t) * g * 24, 474, 1100), o, t, (36, 32, 36), ODDS)


def tree(w):
    for q, K in enumerate(([at(-60, -1080, -60), at(-170, -960, -80), at(-430, -820, -120), at(-700, -600, -160), at(-900, -340, -180)], [at(60, -1080, -60), at(190, -960, -60), at(460, -800, -60), at(720, -590, -40), at(930, -300, -20)], [at(0, -1080, -120), at(-40, -930, -330), at(-100, -760, -620), at(-120, -480, -880)])):
        P = curve(K, 960, 1090, 28); tube_(w, P, [(0, 78), (0.5, 58), (1, 22)], "tree", 30, 12, lambda t, f, i, q: W.BLUE if i % 6 == 5 else BIRD)


def build(w):
    bird(w, at(270, 845, 90), W.unit(at(-0.95, -0.03, 0.30)), 1.05, True); bird(w, at(-300, 830, 90), W.unit(at(0.93, 0.0, 0.36)), 1.0, False)
    odds(w)
    tree(w)
    nest(w)
    B.first(w, "eye", "new stick", "hammer", "head", "neck", "bird", "wing", "foot", "tail", "tyre", "sock", "bone", "mud", "tree", "stick")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "birds": {"pos": at(-40, 860, 900).tolist(), "target": at(-60, 920, 200).tolist(), "fov": 84},
    "side": {"pos": at(-900, 240, 700).tolist(), "target": at(-500, 200, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Kestrel", "Charge"), ("Beetle", "Space"))]
HIVES = []
