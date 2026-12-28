"""A baby hippo asleep against a very old tortoise, and the core inside the tortoise's shell.

It had only been told to wait there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hippotortoise"
SEED = 1316
NAME = "He Was a Hundred and Thirty at the Time"
DESCRIPTION = "There was a wave, the big one, and it left a baby hippo on a reef by itself. It took all day to get it off, with a net for sharks. They put it in a park, and it got out of the lorry and looked round for something large and round and grey, and there was one, so it went and hid behind him. He was a tortoise. He was a hundred and thirty. He hissed at it and walked away, and it walked after him, and by the end of the week he had given up. They ate together, and slept in a heap. He never said that he liked it. He did stop walking away."
SUBJECT = "Owen and Mzee, a baby hippopotamus orphaned by the 2004 tsunami who adopted a giant Aldabra tortoise in Kenya."
PARTS = {"nucleus": "Heathasgonein", "membrane": "Hurdles", "cytoplasm": ("Firstswim", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "a living tortoise that is older than everybody",
    "today": "a creature that will follow the nearest thing its own shape",
    "needs": "something large that doesn't mind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, HIPPO, TORTOISE = W.TEAMS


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


def dome(a, h, k=1.0):
    """The shell by turn and by height, longer than it is wide."""
    c, s = math.cos(h), math.sin(h); return at(640 * c * math.cos(a) * k, -170 + 690 * s * k, 560 * c * math.sin(a) * k)


def strip(w, P, wide, thick, C, part):
    for p, q in zip(P, P[1:]):
        L = np.linalg.norm(q - p); c = (p + q) / 2; w.part = part
        w.plate(hold(c, 446, 1120), W.unit(c + Y * 120), W.unit(q - p), (wide, thick, L * 0.9), C)


def tortoise(w):
    LAT = [0.10, 0.52, 0.94, 1.27]; NUM = [12, 10, 6]
    for r, h in enumerate(LAT):                                            # scutes, with the core showing in the middle of each like a lamp
        k = [66, 58, 42, 20][r]; strip(w, [dome(i / k * math.tau, h) for i in range(k + 1)], 50, 34, TORTOISE, "ridge")
    for r, m in enumerate(NUM):
        for i in range(m):
            a = (i + 0.5 * (r % 2)) / m * math.tau; h0, h1 = LAT[r], LAT[r + 1]; k = 7 if r < 2 else 6
            strip(w, [dome(a, h0 + (h1 - h0) * j / k) for j in range(k + 1)], 48, 34, TORTOISE, "ridge")
            ac = a + math.pi / m; hc = (h0 + h1) / 2
            front = math.sin(ac) > 0.35
            for s_ in ((0.70,) if front else (0.70, 0.42)):                # and a ring for every so many years
                Q = [dome(ac + s_ * math.pi / m * math.cos(t) * 1.0, hc + s_ * (h1 - h0) / 2 * math.sin(t), 0.985) for t in np.linspace(0, math.tau, 15 if s_ > 0.5 else 10)]
                strip(w, Q, 24, 20, HIPPO if s_ > 0.5 else W.BLUE, "year")
    for i in range(44):                                                    # the skirt of it, turned up at the edge
        a = i / 44 * math.tau; o = W.unit(at(math.cos(a), 0, math.sin(a))); p = dome(a, 0.0)
        for j in range(3):
            w.part = "skirt"
            w.plate(hold(p + o * (22 + 34 * j) + Y * (-14 + 5 * j * j), 474, 1130), W.unit(Y + o * 0.5), o, (72, 24, 32), W.BLUE if i % 4 == 0 else TORTOISE)
    N = curve([at(-560, -260, 90), at(-740, -190, 150), at(-850, -30, 210), at(-890, 100, 260)], 540, 1060, 29); k = len(N)
    b = B.Body(B.path(N), [(0, 118), (0.5, 84), (1, 72)], [(0, 110), (0.5, 80), (1, 72)], back=W.unit(at(0.6, 1, 0)))
    skin(w, b, k, 33, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 3 == 0 else TORTOISE))
    c = at(-920, 190, 300); f = W.unit(at(-0.35, -0.18, 0.92)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "face"
    ball(w, c, (s, u, f), (98, 86, 118), 128, (31, 21, 31), lambda i, d: W.BLUE if i % 8 == 0 else TORTOISE)
    for i in range(-5, 6):                                                 # a mouth that has seen most things
        t = i / 5 * 1.4; w.part = "mouth"
        w.plate(hold(c + s * math.sin(t) * 98 + f * math.cos(t) * 122 - u * (20 - 12 * (i / 5) ** 2), 474, 1140), s * math.sin(t) + f * math.cos(t), s * math.cos(t) - f * math.sin(t), (14, 22, 26), GRASS)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.55 + u * 0.18); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); p = c + s * m * 82 + f * 62 + u * 24; w.part = "eye"
        w.plate(hold(p + n_ * 12, 474, 1145), n_, a_, (24, 24, 24), GRASS)
        for q in range(7):
            t = q / 6 * math.pi; w.part = "lid"
            w.plate(hold(p + (a_ * math.cos(t) + b_ * math.sin(t)) * 38, 474, 1145), n_, -a_ * math.sin(t) + b_ * math.cos(t), (22, 22, 19), W.BLUE)
    for x, z, dx in ((-430, 420, -60), (-420, -420, -60), (450, -420, 50), (470, 380, 60)):
        L = curve([at(x, -300, z), at(x + dx, -480, z * 1.08), at(x + dx * 1.2, -690, z * 1.05)], 500, 1080, 28)
        skin(w, B.Body(B.path(L), [(0, 104), (1, 96)], [(0, 104), (1, 96)], back=X), len(L), 36, 16, lambda s_, f_, i, q: ("leg", W.BLUE if (i + 2 * q) % 7 == 0 else TORTOISE))
        for j in range(5):
            t = math.pi + (j - 2) * 0.5; w.part = "nail"
            w.plate(hold(L[-1] + at(math.cos(t), -0.05, -math.sin(t)) * 118 - Y * 6, 474, 1120), Y, at(math.cos(t), 0, -math.sin(t)), (25, 26, 33), W.BLUE)


def hippo(w):
    o = at(270, -640, 560); k = 0.80; f = W.unit(at(-0.96, 0, 0.10)); u = Y; s = np.cross(u, f); P = lambda x, y, z: o + (s * x + u * y + f * z) * k
    w.part = "tummy"
    ball(w, P(0, 40, -60), (s, u, f), (120, 117, 181), 216, (36, 22, 36), lambda i, d: W.BLUE if d[1] < -0.45 or i % 13 == 0 else HIPPO)
    c = P(0, 54, 232); w.part = "skull"
    ball(w, c, (s, u, f), (85, 80, 98), 102, (33, 21, 33), lambda i, d: W.BLUE if i % 13 == 0 else HIPPO)
    c2 = P(0, 14, 372); w.part = "snout"
    ball(w, c2, (s, u, f), (93, 61, 67), 75, (31, 21, 31), lambda i, d: W.BLUE if d[1] < -0.3 else HIPPO)
    for m in (-1, 1):
        w.part = "nostril"
        for q in range(7):
            t = q / 7 * math.tau
            w.plate(hold(c2 + (s * m * (48 + 24 * math.cos(t)) + u * 78 + f * (24 + 24 * math.sin(t))) * k, 474, 1130), W.unit(u + f * 0.3), s * -math.sin(t) + f * math.cos(t), (15, 22, 19), W.BLUE)
        for q in range(5):                                                 # eyes shut
            w.part = "asleep"
            w.plate(hold(c + (s * m * (92 - 2 * (q - 2) ** 2) + u * (52 - 4 * (q - 2) ** 2 + 8) + f * (24 * (q - 2) + 20)) * k, 474, 1130), W.unit(s * m + u * 0.5), f, (15, 24, 22), W.BLUE)
        for q in range(8):
            t = q / 8 * math.tau; w.part = "ear"
            w.plate(hold(c + (s * m * 82 + u * 112 - f * 48 + (s * math.cos(t) + u * math.sin(t)) * 27) * k, 474, 1130), f, -s * math.sin(t) + u * math.cos(t), (20, 26, 20), W.BLUE if q % 2 else HIPPO)
        for z in (-190, 110):
            w.part = "stump"
            ball(w, P(m * 112, -84, z), (s, u, f), (45, 46, 67), 29, (29, 20, 29), lambda i, d: W.BLUE if d[2] > 0.7 else HIPPO)


def field(w):
    for i in range(-15, 16):
        for j in range(-13, 14):
            p = at(63 * i, -785 + 14 * math.sin(i * 1.1 + j * 0.7), 63 * j)
            if np.linalg.norm(p) < 1125:
                w.part = "field"
                w.plate(p, Y, X, (56, 22, 56), W.BLUE if (i * 3 + j * 5) % 12 == 0 else HIPPO if j < 1 and (i + j) % 2 else GRASS)
    for q in range(110):
        a = q * W.GOLDEN; r = 340 + 520 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -768, r * math.sin(a)); L = 2 + q % 3; e = W.unit(at(0.35 * math.sin(3 * a), 1, 0.35 * math.cos(2 * a))); w.part = "tuft"
        Q = [p + e * (18 + 29 * h) for h in range(L)]
        if all(480 < np.linalg.norm(x) < 1120 for x in Q):
            w.rod(Q, 18, 15, 29, lambda h, *_, L=L: W.BLUE if h == L - 1 else GRASS, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    hippo(w)
    tortoise(w)
    field(w)
    B.first(w, "eye", "lid", "mouth", "face", "asleep", "nostril", "ear", "snout", "skull", "stump", "tummy", "neck", "nail", "leg", "ridge", "skirt", "year", "field", "tuft")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "hippo": {"pos": at(-60, -330, 1100).tolist(), "target": at(130, -600, 520).tolist(), "fov": 86},
    "face": {"pos": at(-820, 420, 900).tolist(), "target": at(-880, 120, 240).tolist(), "fov": 84},
    "behind": {"pos": at(420, 520, -940).tolist(), "target": at(0, -100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hippo", "Mass"), ("Butterfly", "Time"), ("Dragonfly", "Charge"), ("Egret", "Space"))]
HIVES = []
