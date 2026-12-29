"""A dugong curved right over the core with her face in the sea grass, and a calf riding on her back.

You can see where she's been.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dugongmow"
SEED = 1413
NAME = "She Is Doing the Lawn"
DESCRIPTION = "She's been doing it since before breakfast, but then it's all breakfast. She goes along the bottom at a slow walk with her face down, and her face is made for it, it's got a flap on the front like a doormat with whiskers, and behind her there's a stripe with no grass in it. Then she turns round at the end and does the next one. From an aeroplane it looks as if somebody's been paid. Sailors who'd been away too long used to see her sitting up holding her baby and write home about it. The baby's on her back now, where it's out of the way of the dust. Two yellow fish go along in front of her nose in case anything jumps. It's a very big garden and she's got seventy years."
SUBJECT = "A dugong (sea cow) with her calf grazing sea grass, leaving feeding trails."
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Bigtank", "cytoplasm": ("Eelgrass", "swell"), "sky": "Cowherd"}
ORIGIN = {
    "maker": "living dugongs, and a meadow under the sea for them to mow",
    "today": "an animal that's also a gardener",
    "needs": "a pale green field with stripes in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, GRASS, HIDE = W.TEAMS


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


def cow(w):
    P = curve([at(-700, 110, -60), at(-660, 420, -50), at(-360, 700, -20), at(60, 800, 0), at(450, 700, 40), at(690, 420, 90)], 620, 935, 28); tube_(w, P, [(0, 52), (0.25, 116), (0.55, 186), (0.8, 178), (1, 124)], "dugong", 40, 10, lambda t, f, i, q: W.BLUE if i % 6 == 5 else FISH if abs(f) > 2.3 else HIDE)
    g = W.unit(P[0] - P[2]); s = Z                                         # a tail like a dolphin's, tipped so that it's seen
    s = W.unit(s * 0.55 + np.cross(g, Z) * 0.85); n = W.unit(np.cross(g, s))
    for m in (-1, 1):
        for j in range(4):
            w.part = "fluke"; w.rod([hold(P[0] + g * (16 + 24 * j) + s * m * (20 + 27 * i) + g * (0.055 * (27 * i) ** 2 / 27 if False else 7 * i - 4 * j), 474, 1115) for i in range(9 - j)], 27, 17, 27, lambda i, *_, j=j: W.BLUE if i > 6 - j else HIDE, normal=n)
    N = curve([P[-1], at(765, 230, 130), at(760, 60, 170)], 700, 980, 25); tube_(w, N, [(0, 124), (1, 118)], "neck", 35, 15, lambda t, f, i, q: W.BLUE if i % 4 == 3 else HIDE)
    c = at(752, -30, 190); f = W.unit(at(-0.22, -0.95, 0.22)); s = W.unit(np.cross(X, f)); u = np.cross(f, s); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (118, 116, 132), 110, (34, 18, 34), lambda i, d: W.BLUE if i % 10 == 0 else HIDE)
    for k in range(5):                                                     # the doormat
        r = 82 + 9 * k; n = int(math.tau * r / 38); w.part = "muzzle"
        for q in range(n):
            a = q / n * math.tau; o = s * math.cos(a) * 1.15 + u * math.sin(a) * 0.9; w.plate(hold(c + f * (118 + 24 * k) + o * r, 474, 1125), W.unit(o - f * 0.2), f, (33, 17, 23), W.BLUE if (q + k) % 7 == 0 else FISH if k > 2 else HIDE)
    for q in range(16):
        a = q / 16 * math.tau; o = s * math.cos(a) * 1.15 + u * math.sin(a) * 0.9; w.part = "whisker"; w.rod([hold(c + f * (222 + 12 * i) + o * (122 + 19 * i), 474, 1130) for i in range(3)], 12, 12, 19, FISH)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.8 + u * 0.5 + f * 0.15) * 122; w.part = "eye"; w.plate(hold(e, 474, 1130), W.unit(e - c), f, (34, 22, 34), FISH); w.plate(hold(e + W.unit(e - c) * 21, 474, 1130), W.unit(e - c), f, (16, 17, 16), W.BLUE)
        q0 = P[int(0.80 * len(P))] + Z * m * 150 - Y * 40; d = W.unit(at(0.45, -0.75, 0.5 * m))
        for j in range(3):
            w.part = "flipper"; w.rod([hold(q0 + X * (-30 + 27 * j) + d * 25 * i, 474, 1110) for i in range(10 - j)], 28, 20, 25, lambda i, *_, j=j: W.BLUE if i > 7 - j else HIDE, normal=Z * m)


def calf(w):
    K = [at(-560, 830, 40), at(-440, 935, 45), at(-300, 1000, 50), at(-160, 1010, 60)]; P = curve(K, 900, 1030, 22); tube_(w, P, [(0, 18), (0.5, 60), (0.85, 56), (1, 42)], "calf", 28, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else HIDE)


def fish(w):
    for q, (x, y, z) in enumerate(((610, -300, 420), (820, -240, 380), (520, -170, 460), (700, -400, 480), (420, -300, 540))):
        f = W.unit(at(0.25, -0.5, 0.6)); u = W.unit(np.cross(np.cross(f, Y), f)); s = np.cross(u, f); c = at(x, y, z); w.part = "fish"; w.rod([hold(c + f * 18 * i, 474, 1110) for i in range(-2, 3)], 44, 24, 17, lambda i, *_: W.BLUE if i % 2 else FISH, normal=s, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * min(1, t + 0.1))); w.rod([hold(c - f * (56 + 15 * i), 474, 1110) for i in range(2)], 38, 13, 15, FISH, normal=s)


def lawn(w):
    for i in range(-14, 15):                                               # sand, and grass where she hasn't been
        for j in range(-12, 13):
            x, z = 72 * i, 76 * j; p = at(x, -640 - 0.00022 * (x * x + z * z), z); mown = j % 6 in (0, 1, 2) and x < 640 - 0 * j
            if np.linalg.norm(p) > 1100:
                continue
            if (i + j) % 2 == 0:
                w.part = "sand"; w.plate(p, Y, X, (70, 13, 72), W.BLUE if (3 * i + j) % 9 == 0 else FISH if mown else GRASS)
            if not mown and np.linalg.norm(p + Y * 60) < 1090:
                h = 4 + (i * 7 + j * 3) % 4; sw = 0.25 * math.sin(0.4 * i + 0.3 * j); w.part = "grass"; w.rod([p + at(sw * 4 * k * k + 14 * math.sin(3 * i + j), 24 + 25 * k, 0) for k in range(h)], 27, 14, 25, lambda k, *_, h=h: W.BLUE if k == h - 1 else GRASS, normal=Z, taper=lambda t: 1.15 - 0.6 * t)
    for q in range(24):                                                    # the dust she makes
        a = q * W.GOLDEN; r = 40 + 150 * ((q * 0.7549) % 1); c = at(680 + r * math.cos(a), -500 + 90 * ((q * 0.5698) % 1), 250 + r * math.sin(a)); w.part = "dust"
        for d in W.fibonacci(6):
            w.plate(hold(c + d * 20, 474, 1110), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (22, 15, 22), W.BLUE if q % 4 == 0 else FISH)


def build(w):
    cow(w)
    calf(w)
    fish(w)
    lawn(w)
    B.first(w, "eye", "whisker", "muzzle", "head", "flipper", "neck", "fluke", "calf", "dugong", "fish", "grass", "sand", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, -60, 980).tolist(), "target": at(740, -120, 200).tolist(), "fov": 84},
    "lawn": {"pos": at(-160, -160, 1080).tolist(), "target": at(-100, -560, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Crab", "Charge"), ("Krill", "Space"))]
HIVES = []
