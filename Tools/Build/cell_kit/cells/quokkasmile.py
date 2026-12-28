"""A quokka sitting up behind the core with both hands on it, smiling at whoever has come.

That's just how its face goes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "quokkasmile"
SEED = 1408
NAME = "It Is Not Actually Pleased to See You"
DESCRIPTION = "Look at that. It's so pleased. It's come right up and it's got its hands on your thing and it's smiling. It isn't, though. That's just the way its mouth goes round the corners. It could be furious. It could've been up all night. The first sailors who saw one wrote down that the island was full of rats as big as cats, and named the island after that, and went away again, so nobody's any good at this. It's never met a fox. There aren't any here, and that's the whole reason for it. It thinks that everybody who comes is somebody who's come. There's a small one in the front pocket who's got the same face on, and it's only been out twice, and it's already got the hang of not being frightened of you."
SUBJECT = "A quokka, a small wallaby of Rottnest Island, smiling, with a joey in her pouch."
PARTS = {"nucleus": "Neutralexpression", "membrane": "Sunflowers", "cytoplasm": ("Sweethearts", "even"), "sky": "Seaside"}
ORIGIN = {
    "maker": "living quokkas, and an island with nobody nasty on it",
    "today": "an animal that never learned to be frightened",
    "needs": "an island that people visit to have their picture taken",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PALE, SCRUB, FUR = W.TEAMS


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


def quokka(w):
    """Behind and above the core: a round body, a round face over the top of it, and its arms down each side."""
    B0 = at(0, 60, -640); s, u, f = X, Y, Z
    for i, d in enumerate(W.fibonacci(700)):                                # a big soft back half, all round the core
        d = at(*d); p = at(0, -70, -230) + X * (d @ X) * 690 + Y * (d @ Y) * 620 + Z * (d @ Z) * 480
        if np.linalg.norm(p) > 500 and p @ Z < 60 and np.linalg.norm(p) < 1100:
            n = W.unit(X * (d @ X) / 690 + Y * (d @ Y) / 620 + Z * (d @ Z) / 480); w.part = "body"; w.plate(p, n, W.unit(np.cross(n, at(0.2, 1, 0.1))), (66, 9, 66), W.BLUE if i % 9 == 0 else FUR)
    c = at(0, 668, 120); f = W.unit(at(0, -0.22, 1.0)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    for i, d in enumerate(W.fibonacci(380)):                               # wide at the cheeks
        p = c + s * d[0] * (268 - 34 * max(0, d[1])) + u * d[1] * 214 + f * d[2] * 186; n = W.unit(s * d[0] / 232 + u * d[1] / 190 + f * d[2] / 170)
        front = d[2] > 0.25; cheek = front and d[1] < -0.02 and abs(d[0]) > 0.28; w.part = "head"
        if np.linalg.norm(p) > 470:
            w.plate(hold(p, 474, 1130), n, W.unit(np.cross(n, at(0.2, 1, 0.1))), (44, 17, 44), PALE if cheek else W.BLUE if i % 10 == 0 and not front else FUR)
    m0 = c + f * 184 - u * 30                                              # a short nose, and the famous corners
    for k in range(4):
        r = 74 - 11 * k; n = max(6, int(math.tau * r / 34)); w.part = "muzzle"
        for q in range(n):
            a = q / n * math.tau; o = s * math.cos(a) * 1.15 + u * math.sin(a) * 0.85; w.plate(hold(m0 + f * (8 + 23 * k) + o * r, 474, 1140), W.unit(o + f * 0.5), f, (31, 17, 24), FUR)
    for x, y in ((0, 14), (-24, 26), (24, 26), (0, 38)):
        w.part = "nose"; w.plate(hold(m0 + f * 104 + s * x + u * y, 474, 1142), f, u, (25, 22, 13 if y == 14 else 24), SCRUB)
    for m in (-1, 1):
        K = [m0 + f * (92 - 0.9 * j * j - 3 * j) + s * m * (14 + 19 * j) + u * (-36 - 6 * j + 1.75 * j * j) for j in range(8)]; w.part = "smile"; w.rod([hold(v, 474, 1142) for v in K], 19, 26, 21, SCRUB)
        e = c + s * m * 122 + u * 58 + f * 166; o = W.unit(f + s * m * 0.42 + u * 0.1); w.part = "eye"
        for r, n in ((0, 1), (27, 7)):
            for q in range(n):
                a = q / n * math.tau; t = W.unit(np.cross(Y, o)); b = np.cross(o, t); w.plate(hold(e + (t * math.cos(a) + b * math.sin(a)) * r, 474, 1142), o, b, (24, 26, 24), W.BLUE if r == 0 else SCRUB)
        for k in range(1, 5):                                              # round ears
            r = 25 * k; n = 6 * k
            for q in range(n):
                a = q / n * math.tau; w.part = "ear"; w.plate(hold(c + s * m * (176 + r * math.cos(a) * 0.8) + u * (214 + r * math.sin(a)) - f * 6, 474, 1140), f, W.unit(s * math.cos(a) + u * math.sin(a)), (24, 15, 22), W.BLUE if k == 4 and q % 3 == 0 else PALE if k < 3 else FUR)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(m0 + f * (60 - 6 * i) + s * m * (92 + 24 * i) + u * (-6 + 20 * (j - 1) + (j - 1) * 5 * i), 474, 1142) for i in range(6)], 10, 12, 21, PALE)
        A = curve([at(m * 270, 500, -40), at(m * 470, 360, 150), at(m * 520, 120, 300), at(m * 430, -40, 440), at(m * 250, -90, 530)], 540, 900, 25); tube_(w, A, [(0, 96), (0.5, 60), (1, 40)], "arm", 30, 9, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else FUR, Z)
        for j in range(-2, 3):
            d = W.unit(at(-m * 0.8, 0.30 * j, 0.12)); w.part = "finger"; w.rod([hold(A[-1] + d * (26 + 18 * i) + Y * 9 * j, 474, 1100) for i in range(4)], 18, 18, 18, lambda i, *_: W.BLUE if i == 3 else SCRUB)
        F = curve([at(m * 470, -560, -60), at(m * 480, -640, 170), at(m * 430, -650, 420), at(m * 370, -620, 620)], 640, 1000, 25); tube_(w, F, [(0, 84), (0.6, 66), (1, 44)], "foot", 31, 9, lambda t, f1, i, q: SCRUB if t > 0.88 else W.BLUE if i % 6 == 5 else FUR)
    T = curve([at(0, -620, -560), at(-330, -760, -480), at(-660, -740, -260), at(-820, -640, 60)], 700, 1050, 25); tube_(w, T, [(0, 62), (1, 20)], "tail", 28, 9, lambda t, f1, i, q: W.BLUE if i % 5 == 4 else FUR)


def small(w):
    c = at(0, -520, 420); f = W.unit(at(0, -0.05, 1.0)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "joey"; ball(w, c, (s, u, f), (104, 88, 82), 96, (28, 17, 28), lambda i, d: PALE if d[2] > 0.3 and d[1] < 0 and abs(d[0]) > 0.3 else W.BLUE if i % 11 == 0 else FUR)
    w.part = "small nose"; w.rod([hold(c + f * (86 + 18 * i) - u * 10, 474, 1140) for i in range(3)], 40, 34, 18, lambda i, *_: SCRUB if i == 2 else FUR)
    for m in (-1, 1):
        w.part = "small smile"; w.rod([hold(c + f * (104 - 7 * j) + s * m * (28 + 14 * j) + u * (-36 + 1.8 * j * j), 474, 1140) for j in range(4)], 13, 17, 16, SCRUB); w.part = "small eye"; w.plate(hold(c + s * m * 46 + u * 24 + f * 86, 474, 1140), W.unit(f + s * m * 0.4), u, (24, 22, 24), SCRUB); w.plate(hold(c + s * m * 49 + u * 25 + f * 107, 474, 1140), W.unit(f + s * m * 0.4), u, (13, 15, 13), W.BLUE)
        for k in (1, 2):
            for q in range(6 * k):
                a = q / (6 * k) * math.tau; w.part = "small ear"; w.plate(hold(c + s * m * (76 + 22 * k * math.cos(a)) + u * (92 + 22 * k * math.sin(a)), 474, 1140), f, W.unit(s * math.cos(a) + u * math.sin(a)), (20, 14, 19), PALE if k == 1 else FUR)
    for k in range(3):                                                     # the front pocket
        for q in range(15):
            a = math.pi * (q + 0.5) / 15; p = at((215 + 12 * k) * math.cos(a), -590 - (170 + 40 * k) * math.sin(a) * 0.62, 400 + 60 * math.sin(a)); w.part = "pocket"; w.plate(hold(p, 474, 1105), W.unit(at(0.5 * math.cos(a), -0.2, 0.9)), W.unit(at(-math.sin(a), -0.6 * math.cos(a), 0)), (38, 16, 32), W.BLUE if q % 5 == 0 else PALE)


def island(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 72 * i + 36 * (j % 2), 74 * j; p = at(x, -800 + 18 * math.sin(0.5 * i) * math.cos(0.45 * j) - 0.00012 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (66, 18, 68), W.BLUE if (2 * i + j) % 9 == 0 else PALE if j % 3 == 0 else SCRUB)
    for q in range(34):                                                    # low bushes
        a = q * W.GOLDEN; r = 560 + 330 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -760 - 0.00012 * r * r, r * math.sin(a)); w.part = "bush"
        if abs(c @ X) > 330 or c @ Z < 0:
            for d in W.fibonacci(12):
                d = at(d[0], abs(d[1]) + 0.05, d[2]); d = W.unit(d); p = c + d * (46 + 14 * math.sin(q))
                if np.linalg.norm(p) < 1105:
                    w.plate(p, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (36, 22, 34), W.BLUE if q % 5 == 0 else SCRUB)


def build(w):
    quokka(w)
    small(w)
    island(w)
    B.first(w, "small eye", "eye", "nose", "smile", "small nose", "small smile", "whisker", "muzzle", "finger", "ear", "small ear", "head", "joey", "arm", "pocket", "foot", "tail", "body", "bush", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 640, 1120).tolist(), "target": at(0, 690, 100).tolist(), "fov": 76},
    "small": {"pos": at(160, -420, 1140).tolist(), "target": at(0, -520, 400).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Butterfly", "Time"), ("Tern", "Charge"), ("Beetle", "Space"))]
HIVES = []
