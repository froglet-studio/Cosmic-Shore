"""Looking down on a green turtle having its shell cleaned by yellow fish, with the core for the middle of its back.

It has shut its eyes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turtleclean"
SEED = 1430
NAME = "A Bit Further Up"
DESCRIPTION = "It's come a long way for this. There's a corner of the reef where you go, everybody knows it, and you hang there with your arms and legs out and don't do anything, and they come. It's yellow ones mostly. They do the shell, it gets green on it, it gets so that you're carrying a garden about. They're very quick, and they've each got their own bit, and one of them does behind the neck, and she's stretched it right out so as not to miss any. There are two more waiting over there. They're pretending to look at some coral. There's no money in it, the fish think that they're having lunch. When it's done she'll have a scratch against a rock and go up for one breath, and it'll last her till teatime."
SUBJECT = "A green sea turtle having its shell cleaned by surgeonfish (yellow tang) at a cleaning station."
PARTS = {"nucleus": "Turtlereef", "membrane": "Airyinhere", "cytoplasm": ("Reef", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "living turtles, and living fish that like to clean",
    "today": "a shop where nobody pays and everybody's pleased",
    "needs": "a corner of a reef with a queue at it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, REEF, TURTLE = W.TEAMS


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


def turtle(w):
    for k in range(9):                                                     # a shell in scutes, falling away from the core
        r = 468 + 38 * k; z = 130 - 3.6 * k * k; n = 60 + 3 * k
        for q in range(n):
            a = (q + 0.5) / n * math.tau; e = 1.0 + 0.10 * math.sin(a) ** 2 * (1 if math.sin(a) > 0 else 1.6); s13 = (a / math.tau * 13) % 1; seam = min(s13, 1 - s13) < 0.07 or k == 4; p = ring(a, r * e, z); w.part = "shell"
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Z + W.unit(ring(a, 1)) * (0.10 + 0.11 * k)), ring(a, 1), (math.tau * r / n * 0.88, 20, 30), W.BLUE if k == 4 and q % 2 else REEF if seam else FISH if k == 8 else TURTLE)
    for k in range(5):
        r = 480 + 62 * k; n = 40
        for q in range(n):
            w.part = "underneath"; a = (q + 0.5) / n * math.tau; w.plate(ring(a, r, -60 - 3 * k), -Z, ring(a, 1), (math.tau * r / n * 0.86, 13, 52), W.BLUE if q % 8 == 0 else REEF)
    N = curve([ring(math.pi / 2, 800, 90), ring(math.pi / 2, 880, 110), ring(math.pi / 2, 930, 130)], 740, 1060, 22); tube_(w, N, [(0, 96), (1, 74)], "neck", 28, 15, lambda t, f, i, q: W.BLUE if i % 3 == 2 else FISH if (i + q) % 4 == 0 else TURTLE, Z)
    c = at(0, 975, 150); f = Y; s = X; w.part = "head"; ball(w, c, (s, Z, f), (76, 66, 92), 86, (29, 16, 29), lambda i, d: REEF if i % 6 == 0 else W.BLUE if i % 11 == 0 else TURTLE)
    for m in (-1, 1):
        w.part = "eye"; w.rod([hold(c + W.unit(X * m * 0.80 + Z * 0.60) * 78 + Y * (13 * i + 20), 474, 1140) for i in range(-1, 2)], 13, 20, 13, W.BLUE)
        F = curve([ring(math.pi / 2 - m * 0.72, 760, 60), at(m * 720, 720, 90), at(m * 860, 520, 110), at(m * 930, 280, 90), at(m * 950, 90, 60)], 740, 1080, 22); n = len(F)
        for i in range(n):                                                 # front flippers like oars
            t = i / (n - 1); g = W.unit(F[min(n - 1, i + 1)] - F[max(0, i - 1)]); s1 = W.unit(np.cross(Z, g)); hw = 40 + 74 * math.sin(math.pi * min(1, 0.22 + 0.72 * t)); c0 = max(2, int(2 * hw / 33)); w.part = "flipper"
            for j in range(c0):
                v = -1 + 2 * (j + 0.5) / c0; p = F[i] + s1 * v * hw
                if np.linalg.norm(p) < 1118:
                    w.plate(hold(p, 474, 1125), Z, g, (2 * hw / c0 * 0.88, 26, 20), W.BLUE if i % 5 == 4 and j % 2 else FISH if (i + j) % 5 == 0 else TURTLE)
        for j in range(5):
            w.part = "back flipper"; d = W.unit(at(m * (0.45 + 0.17 * j), -1.0 + 0.10 * j, 0)); w.rod([hold(ring(-math.pi / 2 + m * (0.52 + 0.07 * j), 800, 30) + d * 23 * i, 474, 1120) for i in range(9 - abs(j - 2))], 30, 22, 23, lambda i, *_, j=j: W.BLUE if i == 6 else FISH if (i + j) % 4 == 0 else TURTLE, normal=Z)
    w.part = "tail"; w.rod([ring(-math.pi / 2, 860 + 21 * i, 10) for i in range(4)], 30, 22, 20, TURTLE, taper=lambda t: 1.2 - 0.6 * t)


def fish(w, c, f, k, q):
    """A thin yellow disc with a small mouth, doing its bit."""
    f = W.unit(f); s = W.unit(Z + f * 0.0 + at(0.15 * math.sin(q), 0.15 * math.cos(q), 0)); s = W.unit(s - f * (s @ f)); u = np.cross(f, s)
    for i in range(6):
        x = (i - 2.5) * 23 * k; h = (22, 44, 58, 60, 48, 24)[i] * k; m0 = max(2, int(2 * h / 27)); w.part = "fish"
        for j in range(m0):
            v = -1 + 2 * (j + 0.5) / m0
            w.plate(hold(c + f * x + u * v * h, 474, 1135), s, f, (2 * h / m0 * 0.88, 26, 21 * k), W.BLUE if i == 4 and j == m0 // 2 else FISH)
    w.part = "fish tail"
    for m in (-1, 1):
        w.rod([hold(c - f * (78 + 16 * i) * k + u * m * (6 + 13 * i) * k, 474, 1135) for i in range(3)], 20 * k, 15, 16 * k, FISH, normal=s)


def reef(w):
    for i in range(190):
        a = i * W.GOLDEN; r = 960 * math.sqrt((i + 0.5) / 190); c = ring(a, r, -640 - 0.00026 * r * r - 40 * math.sin(0.02 * r + 2 * a)); w.part = "reef"
        if np.linalg.norm(c) < 1100:
            w.plate(c, W.unit(Z + ring(3.1 * i, 0.18)), ring(1.7 * i, 1), (104, 15, 88), W.BLUE if i % 8 == 0 else REEF)
    for q in range(16):                                                    # knobs of coral
        a = 0.2 + q * 0.3927; r = 830 + 60 * (q % 2); c = ring(a, r, -520); w.part = "coral"
        for d in W.fibonacci(26):
            p = c + d * (74 + 10 * (q % 3))
            if 480 < np.linalg.norm(p) < 1108:
                w.plate(p, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (44, 16, 42), W.BLUE if q % 5 == 0 else REEF)


def build(w):
    turtle(w)
    for q, (a, r) in enumerate(((0.5, 640), (1.2, 610), (2.3, 660), (2.9, 600), (3.6, 690), (4.3, 620), (5.0, 680), (5.8, 630))):
        s1 = 1 if q % 2 else -1; fish(w, ring(a, r, 285), ring(a + 1.9 * s1, 1), 1.0, q)               # each to its own bit
    for q, (x, y, z, dx, dy) in enumerate(((170, 1010, 330, -1, -0.5), (-600, 830, 330, 1, -0.2), (900, -120, 260, -1, 0.3), (-930, -180, 260, 1, 0.3), (640, -780, 200, -1, 0.7), (-640, -790, 200, 1, 0.6))):
        fish(w, at(x, y, z), at(dx, dy, 0), 1.1, q)
    reef(w)
    B.first(w, "eye", "head", "fish", "fish tail", "neck", "flipper", "back flipper", "tail", "shell", "underneath", "coral", "reef")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 860, 820).tolist(), "target": at(0, 900, 120).tolist(), "fov": 78},
    "shell": {"pos": at(620, -360, 900).tolist(), "target": at(420, -260, 120).tolist(), "fov": 86},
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
