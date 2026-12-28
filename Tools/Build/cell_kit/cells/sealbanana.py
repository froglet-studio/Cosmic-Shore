"""A grey seal lying on a rock with both ends in the air, and the core's on its stomach.

The tide's coming in and it isn't going to discuss it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sealbanana"
SEED = 1481
NAME = "It Does Not Want to Get Its Feet Wet"
DESCRIPTION = "It lives in the sea. It's a seal. It's been in there since Tuesday and it's come out for a lie down, and it's got the good rock, and now the water's coming up round the edge of it. So it lifts up its feet. Then a bit more comes, and it lifts up its head. It's like a banana. It'd be the easiest thing in the world to get in, it's got to in a minute, it's what it's for. It's dry on top and it's warm and it likes it. The one on the next rock's had to go and it shouted. It'll hold that till it shakes. Every now and then a wave gets it right in the middle and it looks at you as if you'd done that. There's about ten minutes left in this rock."
SUBJECT = "A grey seal on a rock in the banana pose with head and tail flippers up out of the tide."
PARTS = {"nucleus": "Walrus", "membrane": "Fishofthedayagain", "cytoplasm": ("Tropics", "even"), "sky": "Everybodysball"}
ORIGIN = {
    "maker": "living seals, and a tide to come in under them",
    "today": "somebody who's not getting up",
    "needs": "the last dry rock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, ROCK, SEAL = W.TEAMS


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


def seal(w):
    A = np.linspace(-0.02, -3.12, 58); P = [at(r * math.cos(a) * 1.04, r * math.sin(a), 0) for a, r in ((a, 720 + 40 * abs(math.cos(a))) for a in A)]; P = [at(870, 260, 40), at(850, 170, 30), at(815, 80, 16)] + P + [at(-830, 90, 0), at(-860, 180, 0), at(-890, 250, 0)]; P = curve(P[::6] + [P[-1]], 690, 960, 21)
    tube_(w, P, [(0, 96), (0.10, 122), (0.28, 196), (0.52, 226), (0.78, 150), (0.94, 70), (1, 54)], "seal", 34, 15, lambda t, f, i, q: W.BLUE if i % 8 == 7 else SPOT if (5 * i + 3 * q) % 13 < 3 else SEAL, Z)
    c = at(850, 385, 90); f = W.unit(at(0.18, 0.05, 0.98)); s = W.unit(np.cross(at(0.2, 1, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (160, 148, 158), 320, (31, 16, 31), lambda i, d: W.BLUE if i % 14 == 0 else SEAL)
    for m in (-1, 1):
        w.part = "cheek"; ball(w, c + f * 122 + s * m * 48 - u * 44, (s, u, f), (62, 54, 54), 60, (26, 16, 26), lambda i, d: SPOT if i % 4 else SEAL)
        e = c + W.unit(s * m * 0.56 + u * 0.26 + f * 0.78) * 158; w.part = "eye"; w.plate(hold(e, 480, 1150), W.unit(e - c), u, (54, 24, 54), SPOT); w.plate(hold(e + W.unit(e - c) * 19, 480, 1150), W.unit(e - c), u, (32, 17, 32), W.BLUE)
        for j in range(4):
            w.part = "whisker"; w.rod([hold(c + f * (160 - 3 * i) + s * m * (90 + 21 * i) - u * (24 + 17 * j + 2 * j * i * 0.5), 480, 1150) for i in range(7)], 10, 10, 21, SPOT)
    w.part = "nose"; w.rod([hold(c + f * 178 - u * 4 + s * 15 * i, 480, 1150) for i in (-1, 0, 1)], 32, 26, 16, W.BLUE, normal=f)
    e = P[-1]
    for m in (-1, 1):                                                      # feet. dry
        for j in range(5):
            d = W.unit(at(-0.20 - 0.10 * j, 0.95, m * (0.25 + 0.26 * j))); w.part = "flipper"; w.rod([v for v in [e + d * (30 + 24 * i) for i in range(9 - abs(j - 2))] if np.linalg.norm(v) < 1122], 38, 18, 24, lambda i, *_: W.BLUE if i == 5 else SEAL, normal=X)
        L = [hold(at(520 - 12 * i, -260 - 24 * i + 0, m * (190 + 8 * i) + 60) + at(-18 * i, 0, 0), 500, 1100) for i in range(9)]; w.part = "arm"; w.rod(L, 88, 30, 27, lambda i, *_: W.BLUE if i == 6 else SEAL, normal=Z, taper=lambda t: 1.15 - 0.4 * t)


def rock(w):
    for k in range(6):
        r = 330 + 62 * k; y = -955 - 0 * k + (-10) * k; n = int(math.tau * r / 60)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(r * math.cos(a), y + 24 * math.sin(3 * a + k), r * math.sin(a) * 0.9); w.part = "rock"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + at(math.cos(a), 0, math.sin(a)) * 0.5), at(math.cos(a), 0, math.sin(a)), (54, 26, 58), W.BLUE if (i + k) % 9 == 0 else ROCK)
    for q in range(34):                                                    # weed, on its way up
        a = q * W.GOLDEN; r = 520 + 90 * (q % 3); b = at(r * math.cos(a), -880, r * math.sin(a)); w.part = "weed"; w.rod([v for v in [b + at(math.cos(a) * 9 * i + 12 * math.sin(0.8 * i + q), 24 * i, math.sin(a) * 9 * i) for i in range(6 + q % 6)] if np.linalg.norm(v) < 1108], 30, 13, 25, lambda i, *_: W.BLUE if i % 4 == 3 else ROCK, taper=lambda t: 1.2 - 0.6 * t)
    for k in range(3):                                                     # and here it comes
        for i in range(74):
            a = i / 74 * math.tau; r = 760 + 74 * k; p = at(r * math.cos(a), -690 + 26 * math.sin(5 * a + 2 * k) + 14 * k, r * math.sin(a)); w.part = "tide"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + at(math.cos(a), 0, math.sin(a)) * 0.3), at(math.cos(a), 0, math.sin(a)), (math.tau * r / 74 * 0.9, 14, 66), W.BLUE if k == 0 or i % 6 == 0 else SPOT)


def build(w):
    seal(w)
    rock(w)
    B.first(w, "eye", "nose", "whisker", "cheek", "flipper", "arm", "head", "seal", "weed", "tide", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 360, 1080).tolist(), "target": at(850, 370, 100).tolist(), "fov": 72},
    "feet": {"pos": at(-960, 520, 820).tolist(), "target": at(-850, 320, 0).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Minnow", "Space"))]
HIVES = []
