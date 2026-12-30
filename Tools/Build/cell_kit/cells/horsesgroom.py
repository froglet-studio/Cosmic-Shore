"""Two horses standing nose to tail over the core, each one scratching the other's back with its teeth.

Neither of them can stop first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsesgroom"
SEED = 1467
NAME = "Now You Have to Do Mine"
DESCRIPTION = "It's got an itch and it's on the top, just behind the neck, and there's nothing that a horse can do about that. It hasn't got the arms. So it goes over to its friend and has a nibble at the same place on him, and he thinks, oh, that's nice, and starts on hers. It's how you ask. They'll do it for twenty minutes, with their eyes half shut and their top lips going out sideways. If he moves along a bit then she moves along a bit. Their hearts slow down, somebody's measured it. It isn't just anybody, they've each got about one or two that they'll do it with. She'll do it with you, if you scratch her there, and you've got to remember to stand to one side, she's got teeth like piano keys and she means it kindly."
SUBJECT = "Two horses scratching each other's withers (mutual grooming)."
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Horseshoes", "cytoplasm": ("Luck", "even"), "sky": "Nowherefast"}
ORIGIN = {
    "maker": "living horses with a friend each",
    "today": "a favour going both ways at once",
    "needs": "an arch made of two horses",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MARE, FIELD, FRIEND = W.TEAMS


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


def box(a, r, z=0.0, k=0.34):
    """Round a corner that's nearly square."""
    c, s = math.cos(a), math.sin(a); q = (abs(c) ** (2 / k) + abs(s) ** (2 / k)) ** (-k / 2)
    return at(r * q * c, r * q * s, z)


def horse(w, m, C, M):
    """m is which side it's on. M's the mane."""
    z = 130 * m
    P = curve([at(1000 * m, 60, z * 0.6), at(860 * m, 190, z * 0.6), at(660 * m, 260, z), at(500 * m, 330, z)], 560, 1040, 24); tube_(w, P, [(0, 128), (0.3, 170), (0.7, 160), (1, 146)], "horse", 34, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else C, Z)
    N = curve([at(520 * m, 330, z), at(400 * m, 560, 1.25 * z), at(160 * m, 740, 1.5 * z), at(-90 * m, 770, 1.6 * z)], 560, 840, 23); tube_(w, N, [(0, 150), (0.5, 112), (1, 82)], "neck", 32, 15, lambda t, f, i, q: W.BLUE if i % 6 == 5 else C, Z)
    for i in range(1, len(N) - 1):                                         # manes, blowing about
        o = W.unit(N[i]); w.part = "mane"; r = np.interp(i / len(N), [0, 0.5, 1], [150, 112, 82])
        for j in range(2):
            w.rod([v for v in [N[i] + o * (r + 14 + 22 * q) + Z * (24 * j - 12) + at(m * 2.4 * q * q, 0, 0) for q in range(6)] if np.linalg.norm(v) < 1120], 20, 14, 22, lambda q, *_: W.BLUE if q == 4 else M)
    f = W.unit(at(-0.80 * m, -0.60, 0.0)); s = np.array([0.0, 0.0, 1.0]) if False else Z; u = np.cross(f, s) * -m; c = N[-1] + f * 70; w.part = "head"
    H = [c + f * 27 * i for i in range(12)]; tube_(w, [hold(h, 500, 1100) for h in H], [(0, 104), (0.35, 96), (0.75, 62), (1, 70)], "head", 29, 15, lambda t, f1, i, q: M if q % 11 == 0 else W.BLUE if i == 8 else C, Z)
    for q in (-1, 1):
        e = c + f * 50 + Z * q * 104 + u * 18; w.part = "eye"; w.rod([hold(e + f * 15 * i - u * 3 * i * i, 474, 1130) for i in range(-2, 3)], 20, 24, 15, W.BLUE, normal=Z); w.part = "ear"; g = W.unit(u * 0.95 - f * 0.45 + Z * q * 0.25); w.rod([hold(c + g * (96 + 22 * i) + Z * q * 44, 474, 1140) for i in range(4)], 48, 24, 22, lambda i, *_: W.BLUE if i == 3 else C, normal=Z, taper=lambda t: 1.15 - 0.65 * t)
    for j in range(4):                                                     # piano keys
        w.part = "teeth"; w.plate(hold(H[-1] + f * 48 + u * (j - 1.5) * 27, 474, 1130), Z, f, (23, 60, 30), W.BLUE)
    for x, zz in ((560, 92), (520, -70), (960, 80), (900, -70)):
        L = curve([at(x * m, 190, z + zz), at((x + 22) * m, -60, z + zz), at((x - 14) * m, -260, z + zz), at((x - 20) * m, -520, z + zz)], 540, 1080, 23); tube_(w, L, [(0, 90), (0.35, 52), (0.55, 48), (0.7, 32), (0.9, 40), (1, 54)], "leg", 27, 14, lambda t, f1, i, q: M if t > 0.90 else W.BLUE if i % 7 == 6 else C, Z)
    T = [at((1030 + 5 * i) * m, 90 - 27 * i, 0.6 * z) for i in range(20)]; w.part = "tail"
    for j in range(-2, 3):
        w.rod([v for v in [p + at(j * 13 * math.sin(math.pi * min(1, 0.1 + i / 22)), 0, j * 24) for i, p in enumerate(T)] if np.linalg.norm(v) < 1125], 24, 18, 27, lambda i, *_: W.BLUE if i % 6 == 5 else M)


def field(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, zz = 76 * i + 38 * (j % 2), 78 * j; p = at(x, -600 - 0.00016 * (x * x + zz * zz) + 14 * math.sin(0.013 * x + 0.02 * zz), zz); w.part = "field"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (70, 13, 72), W.BLUE if (i + 2 * j) % 9 == 0 else FIELD)
                if (3 * i + 7 * j) % 5 == 0:
                    w.part = "grass"; w.rod([p + W.unit(Y + X * 0.4 * math.sin(3 * i + j)) * (20 + 22 * q) for q in range(4)], 22, 12, 22, FIELD, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    horse(w, 1, MARE, FRIEND)
    horse(w, -1, FRIEND, MARE)
    field(w)
    B.first(w, "eye", "teeth", "ear", "head", "mane", "neck", "horse", "leg", "tail", "field", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, 820, 1000).tolist(), "target": at(-200, 680, 150).tolist(), "fov": 78},
    "teeth": {"pos": at(260, 920, -900).tolist(), "target": at(300, 640, -150).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Hare", "Space"))]
HIVES = []
