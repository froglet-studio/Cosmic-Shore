"""Two tigers standing up on their back legs and hitting each other over the core.

It was about a path.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tigersbox"
SEED = 1400
NAME = "He Was on My Side of the Path"
DESCRIPTION = "There's a path through the long grass, and it's his, he does it every evening, he's sprayed all the trees. And there on the path is another one. They've both sat down for a bit. They looked at something else. One of them yawned, to show how little he minded, and all his teeth were in it. Now they've gone up on their back legs like two people trying to get the same coat on, and they're slapping. There's an enormous noise. You could hear it in the village. It'll be over in four seconds, and nobody will be bleeding, and one of them is going to lie down on his back and say all right. They'll still both use the path. It'll be Tuesdays and Thursdays."
SUBJECT = "Two male tigers standing up on their hind legs and fighting with their paws."
PARTS = {"nucleus": "Ark", "membrane": "Astride", "cytoplasm": ("Highkicks", "even"), "sky": "Backbackhesaid"}
ORIGIN = {
    "maker": "living tigers, and long grass with a path in it",
    "today": "two very large people who can't both go first",
    "needs": "a jungle that's been divided up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BELLY, GRASS, TIGER = W.TEAMS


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


def tiger(w, m):
    STR = lambda t, f, i, q: W.BLUE if i % 4 == 3 else GRASS if i % 4 == 1 and abs(f) < 1.7 and q % 3 else BELLY if abs(f) > 2.0 else TIGER
    P = curve([at(m * 540, -560, -80), at(m * 740, -380, -60), at(m * 840, -90, -20), at(m * 800, 230, 20), at(m * 690, 480, 50)], 640, 930, 27); n = len(P); tube_(w, P, [(0, 142), (0.2, 160), (0.55, 142), (0.82, 164), (1, 122)], "tiger", 38, 14, STR, X * m)
    c = at(m * 590, 640, 110); f = W.unit(at(-m * 0.80, 0.02, 0.60)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (140, 128, 124), 130, (34, 18, 34), lambda i, d: BELLY if d[1] < -0.30 else GRASS if i % 6 == 1 and d[1] > 0.1 else W.BLUE if i % 10 == 0 else TIGER)
    w.part = "muzzle"; w.rod([hold(c + f * (116 + 22 * i) + u * 14, 474, 1145) for i in range(3)], 100, 46, 21, lambda i, *_: TIGER if i < 2 else BELLY, taper=lambda t: 1.05 - 0.2 * t); w.part = "nose"; w.plate(hold(c + f * 186 + u * 34, 474, 1145), f, s, (22, 20, 38), GRASS); d = W.unit(f * 0.72 - u * 0.69); w.part = "jaw"; w.rod([hold(c + d * (112 + 22 * i), 474, 1145) for i in range(4)], 78, 26, 21, BELLY, taper=lambda t: 1.05 - 0.3 * t)
    for j in (-1, 1):
        w.part = "tooth"; w.rod([hold(c + f * 178 + s * j * 32 - u * (26 + 19 * i), 474, 1145) for i in range(3)], 15, 17, 18, BELLY, taper=lambda t: 1.3 - 0.8 * t)
        e = c + W.unit(s * j * 0.52 + u * 0.42 + f * 0.72) * 132; o = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), o, u, (34, 22, 44), BELLY); w.plate(hold(e + o * 21, 474, 1145), o, u, (17, 17, 17), W.BLUE)
        for r in (0, 27):
            for q in range(1 if r == 0 else 6):
                a = q / 6 * math.tau; w.part = "ear"; w.plate(hold(c + s * j * (98 + r * math.cos(a)) + u * (128 + r * math.sin(a)) - f * 20, 474, 1145), W.unit(f - u * 0.1), s, (26, 18, 26), GRASS if r == 0 else TIGER)
        hi = (j * m > 0); A = curve([at(m * 700, 400, 90 * j), at(m * 520, 480 if hi else 330, 170 * j + 40), at(m * 330, 600 if hi else 430, 170 * j + 90), at(m * 190, 690 if hi else 520, 140 * j + 120)], 560, 1050, 25); tube_(w, A, [(0, 104), (0.4, 72), (0.85, 60), (1, 82)], "arm", 29, 15, lambda t, f_, i, q: BELLY if t > 0.88 else W.BLUE if i % 4 == 3 else GRASS if i % 4 == 1 and q % 2 else TIGER); g = W.unit(A[-1] - A[-3])
        for k in range(-2, 3):
            w.part = "claw"; w.rod([hold(A[-1] + W.unit(g + Y * 0.24 * k) * (78 + 20 * i), 474, 1100) for i in range(3)], 15, 17, 19, lambda i, *_: W.BLUE if i == 2 else BELLY)
        L = curve([at(m * 590, -470, 110 * j - 60), at(m * 440, -500, 190 * j - 20), at(m * 560, -680, 190 * j), at(m * 470, -830, 200 * j + 40)], 560, 1040, 25); tube_(w, L, [(0, 122), (0.35, 96), (0.7, 54), (1, 66)], "leg", 30, 15, lambda t, f_, i, q: BELLY if t > 0.88 else W.BLUE if i % 4 == 3 else GRASS if i % 4 == 1 and q % 2 else TIGER)
    T = curve([P[0] + at(m * 40, -90, -30), at(m * 700, -760, -80), at(m * 860, -620, -110), at(m * 940, -420, -120), at(m * 1010, -300, -100)], 640, 1085, 25); w.part = "tail"; w.rod(T, 44, 44, 23, lambda i, *_: W.BLUE if i % 4 == 3 else GRASS if i % 4 == 1 else TIGER)


def jungle(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; path = abs(x - 110 * math.sin(0.004 * z)) < 120; p = at(x, -890 - 0.00005 * (x * x + z * z), z); w.part = "ground"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (66, 20, 66), W.BLUE if (i * 2 + j) % 9 == 0 else BELLY if path else GRASS)
    for q in range(150):                                                   # grass, taller than you'd like
        a = q * W.GOLDEN; r = 330 + 520 * math.sqrt((q * 0.7549) % 1); x, z = r * math.cos(a), r * math.sin(a); L = 5 + (q * 3) % 9; w.part = "grass"
        if abs(x) < 170 or (z > 100 and abs(x) < 620):
            L = 3
        K = [v for v in [at(x + 1.1 * i * i * math.sin(q), -870 + 25 * i, z + 0.8 * i * i * math.cos(q)) for i in range(L)] if 520 < np.linalg.norm(v) < 1110]
        if len(K) > 1:
            w.rod(K, 22, 13, 24, lambda i, *_, q=q: W.BLUE if i % 6 == 5 else BELLY if q % 4 == 0 else GRASS, taper=lambda t: 1.3 - 0.7 * t)
    c = at(0, -620, -820)                                                  # somebody who's glad it isn't him
    for i in range(-1, 2):
        w.part = "peacock"; w.rod([v for v in [c + at(60 * i + 18 * i * k, 24 * k, 0) for k in range(9)] if 560 < np.linalg.norm(v) < 1110], 30, 14, 22, lambda k, *_: TIGER if k == 8 else GRASS, normal=Z)


def build(w):
    for m in (-1, 1):
        tiger(w, m)
    jungle(w)
    B.first(w, "eye", "tooth", "nose", "muzzle", "jaw", "claw", "ear", "head", "arm", "tiger", "leg", "tail", "peacock", "ground", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "faces": {"pos": at(60, 760, 1080).tolist(), "target": at(120, 600, 120).tolist(), "fov": 88},
    "one": {"pos": at(980, 420, 820).tolist(), "target": at(640, 420, 80).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Gecko", "Charge"), ("Beetle", "Space"))]
HIVES = []
