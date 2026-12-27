"""A dolphin going down past the core with a sponge on the end of her nose.

It's for the stones.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spongenose"
SEED = 1416
NAME = "It Was Her Mother's Idea"
DESCRIPTION = "She's got a sponge on her nose. She went and chose it. There's a fish down there that hides in the gravel and hasn't got a swim bladder, so you can't hear it, you have to go along the bottom shoving with your face, and the stones are sharp and there are things with spines. So she tears a sponge off and wears it. She can't squeak through it, so she does it by feel. When it gets worn out she goes and finds another. Her mother does it, and her grandmother did, and it goes back to one dolphin about a hundred and eighty years ago who'd had enough. The sons mostly can't be bothered. There are forty or so of them in the bay who do it and they tend to be friends with one another."
SUBJECT = "A bottlenose dolphin carrying a sponge as a tool (sponging, Shark Bay)."
PARTS = {"nucleus": "Scaffold", "membrane": "Whales", "cytoplasm": ("Bathtime", "streams"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "living dolphins, and something soft for them to pick",
    "today": "a tool that gets handed down",
    "needs": "a bay with a rough floor",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPONGE, SEABED, DOLPHIN = W.TEAMS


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


def dolphin(w):
    P = curve([at(330, 830, -60), at(20, 860, -40), at(-330, 760, 0), at(-620, 530, 30), at(-760, 200, 60), at(-740, -120, 100), at(-650, -340, 150)], 660, 940, 27); tube_(w, P, [(0, 34), (0.2, 84), (0.5, 160), (0.75, 164), (1, 116)], "dolphin", 38, 11, lambda t, f, i, q: SPONGE if abs(f) > 2.0 else W.BLUE if i % 7 == 6 else DOLPHIN)
    g = W.unit(P[0] - P[2]); s = W.unit(Y * 0.80 + Z * 0.55); s = W.unit(s - g * (s @ g)); n = np.cross(g, s)
    for m in (-1, 1):
        for j in range(4):
            w.part = "fluke"; w.rod([hold(P[0] + g * (14 + 25 * j + 3 * (8 - i) - 26) + s * m * (18 + 26 * i), 474, 1125) for i in range(9 - 2 * j)], 28, 17, 26, lambda i, *_, j=j: W.BLUE if i > 6 - 2 * j else DOLPHIN, normal=n)
    i0 = int(0.46 * len(P)); o = W.unit(P[i0]); g0 = W.unit(P[i0 + 1] - P[i0 - 1]); w.part = "fin"
    for j in range(5):
        w.rod([hold(P[i0] + g0 * (60 - 28 * j - 11 * i) + o * (150 + 22 * i), 474, 1130) for i in range(6 - abs(j - 3))], 29, 18, 22, lambda i, *_: W.BLUE if i > 3 else DOLPHIN, normal=Z)
    c = at(-585, -455, 190); f = W.unit(at(0.42, -0.86, 0.26)); s = W.unit(np.cross(f, X)); u = np.cross(s, f); u = u if u @ X < 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (112, 116, 122), 106, (33, 18, 33), lambda i, d: SPONGE if d[1] < -0.35 else W.BLUE if i % 11 == 0 else DOLPHIN)
    for g1, h in ((14, 34), (-26, 22)):
        w.part = "beak"; w.rod([hold(c + f * (116 + 23 * i) + u * g1, 474, 1130) for i in range(6)], 60, h, 22, lambda i, *_, g1=g1: SPONGE if g1 < 0 else DOLPHIN, normal=u, taper=lambda t: 1.15 - 0.35 * t)
    q0 = c + f * 262                                                       # the sponge, which she chose
    for i, d in enumerate(W.fibonacci(90)):
        d = at(*d); r = 98 + 14 * math.sin(5 * d @ X + 3 * i % 7); w.part = "sponge"
        if d @ f > -0.62:
            w.plate(hold(q0 + d * [1, 1, 1] * r, 474, 1125), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (28, 26, 28), W.BLUE if i % 5 == 0 else SPONGE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.92 - u * 0.02 + f * 0.30) * 120; w.part = "eye"; w.plate(hold(e, 474, 1135), W.unit(e - c), f, (32, 22, 32), SPONGE); w.plate(hold(e + W.unit(e - c) * 21, 474, 1135), W.unit(e - c), f, (16, 17, 16), W.BLUE)
        k0 = P[int(0.84 * len(P))] + Z * m * 140; d = W.unit(at(0.42, 0.10, 0.75 * m) + Y * 0.45)
        for j in range(3):
            w.part = "flipper"; w.rod([hold(k0 + Y * (28 * j - 28) + d * 24 * i, 474, 1120) for i in range(8 - 2 * j)], 28, 18, 24, lambda i, *_, j=j: W.BLUE if i > 5 - 2 * j else DOLPHIN, normal=W.unit(np.cross(d, Y)))


def friend(w):
    P = curve([at(900, 260, -340), at(800, 440, -300), at(660, 560, -250), at(520, 620, -200)], 720, 1050, 22); tube_(w, P, [(0, 22), (0.5, 74), (0.85, 62), (1, 40)], "friend", 27, 15, lambda t, f, i, q: SPONGE if abs(f) > 2.0 else W.BLUE if i % 5 == 4 else DOLPHIN); w.part = "friend beak"; g = W.unit(P[-1] - P[-3]); w.rod([hold(P[-1] + g * (22 + 21 * i), 474, 1120) for i in range(3)], 32, 26, 20, DOLPHIN); d = P[-1] + g * 104
    for i, v in enumerate(W.fibonacci(22)):
        v = at(*v); w.part = "friend sponge"; w.plate(hold(d + v * 40, 474, 1120), v, W.unit(np.cross(v, at(0.3, 0.5, 0.8))), (24, 22, 24), W.BLUE if i % 5 == 0 else SPONGE)
    for m in (-1, 1):
        w.part = "friend tail"; w.rod([hold(P[0] - W.unit(P[2] - P[0]) * (12 + 8 * i) + W.unit(at(0.5, 0.5, 0.7)) * m * (10 + 21 * i), 474, 1120) for i in range(4)], 30, 14, 20, DOLPHIN)


def floor(w):
    for i in range(230):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 230); x, z = r * math.cos(a), r * math.sin(a); c = at(x, -800 - 0.00020 * r * r + 26 * math.sin(0.011 * x) * math.cos(0.01 * z), z); w.part = "gravel"
        if np.linalg.norm(c) < 1085:
            k = 1 + 0.5 * ((i * 0.7549) % 1)
            for d in W.fibonacci(5):
                d = at(d[0], abs(d[1]) + 0.12, d[2]); d = W.unit(d); w.plate(hold(c + d * 26 * k, 480, 1112), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (36 * k, 20, 36 * k), W.BLUE if i % 8 == 0 else SEABED)
    for q in range(13):                                                    # more sponges, not chosen
        a = 0.3 + q * 0.483; r = 520 + 150 * (q % 3); c = at(r * math.cos(a), -770 - 0.0002 * r * r, r * math.sin(a) * 0.95); w.part = "tube sponge"
        for j in range(3):
            o = at(42 * math.cos(2.1 * j + q), 0, 42 * math.sin(2.1 * j + q))
            for h in range(3 + (q + j) % 3):
                for t in range(6):
                    b = t / 6 * math.tau; d = at(math.cos(b), 0, math.sin(b)); p = c + o + Y * (24 + 27 * h) + d * (25 + 3 * h)
                    if np.linalg.norm(p) < 1105:
                        w.plate(hold(p, 480, 1110), d, Y, (22, 12, 25), W.BLUE if h == 2 + (q + j) % 3 else SPONGE)


def build(w):
    dolphin(w)
    friend(w)
    floor(w)
    B.first(w, "eye", "sponge", "beak", "head", "fin", "fluke", "flipper", "dolphin", "friend beak", "friend sponge", "friend", "friend tail", "tube sponge", "gravel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, -300, 1080).tolist(), "target": at(-540, -520, 220).tolist(), "fov": 80},
    "friend": {"pos": at(520, 560, 700).tolist(), "target": at(680, 460, -260).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Crab", "Charge"), ("Krill", "Space"))]
HIVES = []
