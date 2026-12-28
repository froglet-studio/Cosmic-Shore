"""A herring gull with somebody's chips, going over the core with its wings out, and the chips coming out of the bottom.

They weren't even its chips.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gullchips"
SEED = 1483
NAME = "You Only Looked Away for a Second"
DESCRIPTION = "You were told. There's a sign. You'd walked all the way along to the end for them and you'd sat down on the wall with the paper open and they were too hot. There wasn't a gull anywhere. There was one on a lamp-post looking the other way, whistling. It came from behind, they do, it came over your shoulder with its feet down and it's six foot across and it's got the lot. If you look at them they don't. Somebody did a study, with a bag of chips and a stopwatch, and they take longer if you're staring at them. So you've got to eat your chips and never look at your chips. There's thirty others behind it now. It's dropped most of them in the harbour. It never shares. It's laughing, you can hear it all along the front."
SUBJECT = "A herring gull stealing a bag of chips at the seaside."
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Doorstomanual", "cytoplasm": ("Quayside", "even"), "sky": "Seaside"}
ORIGIN = {
    "maker": "living gulls who've read the sign",
    "today": "a robbery that everybody was warned about",
    "needs": "a seaside with a thief as big as a pier",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHIPS, FRONT, GULL = W.TEAMS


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


def gull(w):
    P = curve([at(-330, 690, -120), at(-190, 690, -60), at(0, 700, 20), at(150, 730, 110), at(250, 750, 190)], 640, 840, 21); tube_(w, P, [(0, 62), (0.3, 142), (0.65, 164), (0.9, 112), (1, 92)], "gull", 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GULL, Z)
    c = at(360, 730, 270); f = W.unit(at(0.80, -0.42, 0.42)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (122, 116, 132), 240, (29, 15, 29), lambda i, d: W.BLUE if i % 13 == 0 else GULL)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.82 + u * 0.36 + f * 0.40) * 130; w.part = "eye"; w.plate(hold(e, 484, 1140), W.unit(e - c), u, (42, 24, 38), CHIPS); w.plate(hold(e + W.unit(e - c) * 19, 484, 1140), W.unit(e - c), u, (17, 17, 17), W.BLUE)
    for q in (-1, 1):                                                      # laughing
        w.part = "bill"; w.rod([hold(c + f * (132 + 21 * i) + u * q * (22 + 2 * i) - u * (1.1 * i * i if q > 0 else 0), 484, 1140) for i in range(8 if q > 0 else 7)], 52, 36, 21, lambda i, *_, q=q: W.BLUE if q < 0 and i == 5 else CHIPS, normal=u, taper=lambda t: 1.2 - 0.45 * t)
    for m, K in ((1, [at(120, 860, 0), at(430, 960, -60), at(800, 700, -90), at(960, 330, -90), at(980, -40, -80)]), (-1, [at(-110, 860, 0), at(-430, 960, -60), at(-800, 700, -90), at(-960, 330, -90), at(-980, -40, -80)])):
        A = curve(K, 640, 1090, 22); n = len(A)                            # six foot across
        for i, p in enumerate(A):
            g = W.unit(A[min(i + 1, n - 1)] - A[max(i - 1, 0)]); t = i / (n - 1); nn = Z; s2 = W.unit(np.cross(g, nn)); s2 = s2 if s2 @ p < 0 else -s2; L = int(8 + 5 * math.sin(math.pi * min(1, 0.25 + 0.8 * t)) - 4 * t)
            for j in range(L):
                v = p + s2 * 24 * j; w.part = "wing"
                if 492 < np.linalg.norm(v) < 1124:
                    w.plate(v, nn, s2, (20, 15, 22), W.BLUE if j == 3 else CHIPS if t > 0.86 and j > 2 and False else FRONT if t > 0.84 else GULL)
    for j in range(-4, 5):
        d = W.unit(at(-1, -0.06, 0.07 * j)); w.part = "tail"; w.rod([hold(P[0] + Z * 38 * j + d * (40 + 23 * i), 484, 1120) for i in range(8)], 34, 16, 23, lambda i, *_: W.BLUE if i == 6 else GULL, normal=Y)


def chips(w):
    b = at(600, 250, 470); a0 = W.unit(at(0.10, 1, -0.10))                  # the paper, by one corner
    for k in range(10):
        r = 46 + 17 * k; c = b - a0 * (-150 + 0) + a0 * (30 * k - 190); n = max(8, int(math.tau * r / 34))
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "paper"
            if k == 0 and i % 2:
                continue
            w.plate(hold(c + o * r * (1 + 0.10 * math.sin(3 * a)), 484, 1130), W.unit(o - Y * 0.4), Y, (math.tau * r / n * 0.88, 13, 28), W.BLUE if (i + k) % 6 == 0 else FRONT)
    for m in (-1, 1):
        w.part = "foot"; w.rod([hold(at(40 + 24 * i, 560 - 21 * i, 190 + 60 * m + 14 * i), 484, 1100) for i in range(10)], 26, 26, 28, lambda i, *_: W.BLUE if i == 5 else CHIPS)
    for q in range(74):                                                    # in the harbour, most of them
        t = (q + 0.5) / 74; a = q * W.GOLDEN; y = 330 - 1130 * t; r = 50 + 250 * t; c = at(600 - 150 * t + r * math.cos(a), y, 470 + r * math.sin(a)); d = W.unit(at(math.sin(2.1 * q), math.cos(1.7 * q), math.sin(3.3 * q))); V = [c + d * 22 * i for i in range(-2, 3)]; w.part = "chip"
        if all(486 < np.linalg.norm(v) < 1118 for v in V):
            w.rod(V, 27, 27, 22, lambda i, *_: W.BLUE if i == 4 else CHIPS, normal=W.unit(np.cross(d, at(0.3, 0.5, 0.8))))


def front(w):
    for i in range(-14, 15):
        for j in range(-10, 11):
            x, z = 78 * i + 39 * (j % 2), 80 * j; p = at(x, -720 + 22 * math.sin(0.02 * x + 0.03 * z), z); w.part = "sea"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (70, 13, 72), W.BLUE if (i + 3 * j) % 7 == 0 else FRONT)
    c = at(-560, -640, 250); w.part = "you"                                # you, on the wall
    w.rod([c + Y * 24 * i for i in range(5)], 52, 46, 24, lambda i, *_: W.BLUE if i == 2 else CHIPS); ball(w, c + Y * 150, (X, Y, Z), (38, 42, 38), 34, (24, 15, 24), lambda i, d: GULL)
    for m in (-1, 1):
        w.part = "you"; w.rod([c + at(18 * i + 24, 84 + 16 * i * (m > 0), 40 * m) for i in range(4)], 20, 20, 20, GULL)
    for i in range(9):
        w.part = "wall"; w.plate(hold(c + at(66 * (i - 4), -36, 0), 484, 1100), Y, X, (60, 40, 90), W.BLUE if i % 4 == 0 else FRONT)


def build(w):
    gull(w)
    chips(w)
    front(w)
    B.first(w, "eye", "bill", "head", "foot", "paper", "chip", "tail", "gull", "wing", "tail", "you", "wall", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 700, 1060).tolist(), "target": at(380, 640, 250).tolist(), "fov": 78},
    "chips": {"pos": at(640, -200, 1130).tolist(), "target": at(560, -220, 350).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Crab", "Charge"), ("Minnow", "Space"))]
HIVES = []
