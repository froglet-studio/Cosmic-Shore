"""Two elephants with their trunks down to a calf that's got itself stuck in the mud under the core.

It had been told.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mudcalf"
SEED = 1415
NAME = "He Was Told Not to Go In That Far"
DESCRIPTION = "He was told not to go in, and then he was told not to go in that far. It's up to his chin. He's stopped shouting, which is worse. So his mother's got down on her elbows on one side, and his aunt's got down on the other, though she isn't really his aunt, and they've each got a trunk round him. One of them's kicking the edge of the hole in to make a ramp. Somebody taught her that. Somebody must have fallen in once. It'll take about an hour and nobody will let go to have a drink. When he comes out he'll make a noise like a boot. Then they'll all stand round him and touch him all over, on the face mostly, and then his mother will give him such a smack."
SUBJECT = "Elephants rescuing a calf stuck in a mud hole."
PARTS = {"nucleus": "Rhino", "membrane": "Palacebyelephant", "cytoplasm": ("Splashing", "even"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "living elephants, a family of them, and some mud",
    "today": "a crowd that won't go on without the smallest",
    "needs": "a water hole with a deep end",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUSK, MUD, HIDE = W.TEAMS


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


def elephant(w, m):
    """One each side, faces in, and their trunks going down."""
    P = curve([at(m * 500, 560, -640), at(m * 640, 600, -400), at(m * 690, 560, -120), at(m * 690, 470, 80)], 700, 960, 30); tube_(w, P, [(0, 150), (0.5, 206), (1, 168)], "elephant", 44, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else HIDE)
    c = at(m * 655, 390, 260); f = W.unit(at(-m * 0.42, -0.40, 0.82)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (150, 176, 148), 165, (39, 14, 39), lambda i, d: W.BLUE if i % 10 == 0 else HIDE)
    for e in (-1, 1):                                                      # ears, in rows, flat to you
        o0 = c + s * e * 140 + u * 40 - f * 20; back = W.unit(s * e * 0.97 - f * 0.10)
        for k in range(1, 10):
            r = 33 * k; n = 3 + int(2.7 * r / 38)
            for q in range(n):
                a = -1.35 + 2.7 * (q + 0.5) / n; p = o0 + back * math.cos(a) * r * 0.92 + u * (math.sin(a) * r * 1.12 - 0.10 * r); w.part = "ear"
                if np.linalg.norm(p) < 1118:
                    w.plate(hold(p, 474, 1130), W.unit(np.cross(back, u)) * (1 if np.cross(back, u) @ f > 0 else -1), W.unit(back * math.cos(a) + u * math.sin(a)), (35, 26 if k in (3, 4, 5, 6) else 8, 29), W.BLUE if k == 9 else TUSK if k in (3, 4, 5, 6) else HIDE)
        w.part = "eye"; q0 = c + W.unit(s * e * 0.72 + u * 0.18 + f * 0.62) * 158; w.plate(hold(q0, 474, 1140), W.unit(q0 - c), u, (34, 24, 30), TUSK); w.plate(hold(q0 + W.unit(q0 - c) * 22, 474, 1140), W.unit(q0 - c), u, (16, 17, 16), W.BLUE)
        K = [c + f * (120 + 21 * i) + s * e * (78 + 3 * i) - u * (96 + 22 * i - 1.7 * i * i) for i in range(9)]; w.part = "tusk"; w.rod([hold(v, 474, 1135) for v in K], 32, 30, 23, lambda i, *_: W.BLUE if i == 0 else TUSK, taper=lambda t: 1.2 - 0.75 * t)
    T = curve([c + f * 130 - u * 30, at(m * 540, 120, 470), at(m * 500, -140, 500), at(m * 420, -390, 500), at(m * 270, -540, 480), at(m * 120, -545, 590), at(m * 40, -520 - 30 * m, 680)], 560, 960, 25); tube_(w, T, [(0, 74), (0.3, 46), (0.7, 32), (1, 24)], "trunk", 27, 8, lambda t, f, i, q: W.BLUE if i % 5 == 4 else HIDE, X)
    for x, z, y0 in ((m * 800, 130, 330), (m * 560, 60, 330), (m * 690, -330, 420), (m * 480, -520, 420)):
        Q = leg_(w, [at(x, y0, z), at(x * 1.02, 60, z), at(x * 0.99, -230, z + 10), at(x * 0.96, -470, z + 10)], [(0, 100), (0.5, 76), (1, 88)], "leg", HIDE, None, 50, 5)


def baby(w):
    c = at(0, -640, 560); f = W.unit(at(0.10, 0.35, 0.93)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "calf"; ball(w, c, (s, u, f), (124, 132, 116), 128, (32, 30, 32), lambda i, d: W.BLUE if i % 10 == 0 else TUSK)
    for e in (-1, 1):
        for k in range(1, 5):
            r = 29 * k; n = 2 + int(2.5 * r / 31)
            for q in range(n):
                a = -1.2 + 2.4 * (q + 0.5) / n; w.part = "small ear"; w.plate(hold(c + s * e * (112 + math.cos(a) * r) + u * (20 + math.sin(a) * r) - f * 14, 474, 1125), f, W.unit(s * e * math.cos(a) + u * math.sin(a)), (29, 14, 25), W.BLUE if k == 4 else TUSK)
        q0 = c + W.unit(s * e * 0.62 + u * 0.36 + f * 0.70) * 124; w.part = "small eye"; w.plate(hold(q0, 474, 1135), W.unit(q0 - c), u, (30, 22, 30), MUD); w.plate(hold(q0 + W.unit(q0 - c) * 21, 474, 1135), W.unit(q0 - c), u, (15, 17, 15), W.BLUE)
    w.part = "small trunk"; w.rod([hold(c + f * (112 + 17 * i) + u * (-26 + 15 * i + 1.5 * i * i) + s * 9 * math.sin(i), 474, 1140) for i in range(8)], 38, 34, 23, lambda i, *_: W.BLUE if i % 3 == 2 else TUSK, taper=lambda t: 1.25 - 0.65 * t)


def hole(w):
    for k in range(17):
        r = 30 + 64 * k; n = max(5, int(math.tau * r / 66))
        for q in range(n):
            a = q / n * math.tau + 0.05 * k; x, z = r * math.cos(a), 330 + r * math.sin(a); wet = r < 430; p = at(x, (-735 + 11 * math.cos(1.6 * k) if wet else -590 - 0.00026 * (r - 430) ** 2) - 0.00008 * x * x, z); w.part = "mud" if wet else "bank"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, at(-math.sin(a), 0, math.cos(a)), (36 if wet and k % 2 else 56, 13, 58), W.BLUE if (q + 2 * k) % (5 if wet else 10) == 0 else MUD)
    for q in range(46):
        a = q / 46 * math.tau; p = at(440 * math.cos(a), -650 - 0.00008 * 190000 * math.cos(a) ** 2, 330 + 440 * math.sin(a)); w.part = "edge"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(-at(math.cos(a), 0, math.sin(a))), Y, (54, 24, 74), W.BLUE if q % 7 == 0 else MUD)


def build(w):
    elephant(w, 1); elephant(w, -1)
    baby(w)
    hole(w)
    B.first(w, "eye", "small eye", "small trunk", "tusk", "trunk", "calf", "small ear", "head", "ear", "elephant", "leg", "edge", "bank", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "baby": {"pos": at(0, -420, 1140).tolist(), "target": at(0, -640, 500).tolist(), "fov": 84},
    "aunt": {"pos": at(180, 420, 1080).tolist(), "target": at(640, 380, 260).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
