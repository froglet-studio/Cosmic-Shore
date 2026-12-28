"""Two burying beetles putting the core in the ground with their children on the top of it.

They are very good parents. It is best not to ask about the ball.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "buryingbeetle"
SEED = 1324
NAME = "It Is Best Not to Ask About the Ball"
DESCRIPTION = "They can smell one from two miles off. They get there in the dark, and if it is the right size they lie on their backs underneath and carry it along on their feet to somewhere soft, and dig, and it goes down. By the morning there is nothing on the top. Then they tidy it up and roll it into a ball, and make a little dip in the top, and call the children. They call them by squeaking. The children sit up and beg like birds, and are fed by mouth, by both parents, which hardly any beetle does. It was a mouse."
SUBJECT = "A pair of burying beetles, Nicrophorus, sexton beetles, feeding begging larvae on a buried carrion ball."
PARTS = {"nucleus": "Holdstillsir", "membrane": "Thirdonedown", "cytoplasm": ("Antsforsupper", "even"), "sky": "Fairyring"}
ORIGIN = {
    "maker": "living burying beetles and somewhere soft",
    "today": "a creature that takes what has died and gives it to its young",
    "needs": "a floor that things can be put under",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YOUNG, BLACK, BAND = W.TEAMS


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


def beetle(w, m):
    """One each side, heads up, with their feet on it."""
    P = curve([at(m * 760, -640, 90), at(m * 850, -420, 130), at(m * 840, -160, 170), at(m * 760, 90, 190), at(m * 660, 270, 190)], 640, 1080, 29); n = len(P)
    W_ = [(0, 70), (0.22, 170), (0.55, 190), (0.72, 178), (0.80, 150), (0.95, 128), (1, 92)]
    b = B.Body(B.path(P), W_, [(s, 0.78 * v) for s, v in W_], back=W.unit(at(m * 0.62, 0.05, 0.80)))
    def look(s, f, i, q):                                                  # two orange bands across, with a wavy edge
        v = s + 0.022 * math.sin(3 * f) ; band = (0.18 < v < 0.38 or 0.47 < v < 0.68) and abs(f) < 1.9
        return ("body", BAND if band else W.BLUE if abs(f) < 0.10 and s < 0.7 or 0.70 < s < 0.73 else BLACK)
    skin(w, b, n, 39, 8, look)
    c = P[-1] + at(-m * 34, 78, 10); f = W.unit(at(-m * 0.72, 0.42, 0.45)); u = W.unit(at(m * 0.4, 1, 0)); u = W.unit(u - f * (u @ f)); s_ = np.cross(u, f); w.part = "head"
    ball(w, c, (s_, u, f), (92, 78, 92), 110, (30, 21, 30), lambda i, d: BAND if d[1] > 0.55 and d[2] > 0 else W.BLUE if i % 9 == 0 else BLACK)
    for j in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + s_ * j * 92 + f * 26, 474, 1140), s_ * j, f, (30, 24, 30), YOUNG)
        w.part = "jaw"
        w.rod([hold(c + f * (96 + 24 * i) + s_ * j * (52 - 13 * i), 474, 1140) for i in range(4)], 28, 24, 25, lambda i, *_: W.BLUE if i == 3 else BLACK)
        A = [c + s_ * j * (70 + 27 * i) + f * (80 + 14 * i) + u * (34 + 16 * i - 1.6 * i * i) for i in range(7)]; w.part = "feeler"
        w.rod([hold(p, 474, 1145) for p in A], 18, 18, 29, BLACK)
        w.part = "club"
        ball(w, hold(A[-1] + s_ * j * 32, 474, 1140), (s_, u, f), (38, 32, 32), 16, (27, 30, 27), lambda i, d: BAND)
        for k, s in enumerate((0.44, 0.62, 0.80)):
            q0 = b.at(s, j * 1.5, 6); e0 = W.unit(q0 - P[int(s * (n - 1))]); tip = W.unit(at(m * 0.86, [-0.55, -0.12, 0.42][k], 0.30 + 0.25 * j)) * 462
            K = [q0, q0 + e0 * 105 + at(-m * 26, 34, 40 * j), (q0 + tip) / 2 + e0 * 90, tip]; L = curve(K, 455, 1130, 27)
            w.part = "leg"
            w.rod(L, 34, 30, 27, lambda i, *_: W.BLUE if i % 5 == 4 else BLACK, taper=lambda t: 1.15 - 0.45 * t)
            for i in range(2, len(L) - 1, 2):
                w.part = "spur"
                w.plate(hold(L[i] + e0 * 30, 450, 1140), e0, W.unit(L[i + 1] - L[i]), (13, 27, 14), BAND)


def larva(w, c, up, lean, k, q):
    """Fat, white, curled, and hungry."""
    g = W.unit(lean); s = np.cross(up, g); P = [c + (up * 27 * i + g * (-26 * math.sin(i / 7 * math.pi) + 2.6 * i * i * 0.4)) * k for i in range(8)]
    for i in range(7):
        r = [30, 38, 42, 42, 38, 34, 26][i] * k; a = W.unit(P[i + 1] - P[i]); x = W.unit(np.cross(a, s)); m = 9
        for j in range(m):
            t = j / m * math.tau; e = s * math.cos(t) + x * math.sin(t); w.part = "larva" if i < 6 else "gape"
            w.plate(hold(P[i] + e * r, 446, 1130), W.unit(e + a * (0.8 if i == 6 else 0)), a, (r * 0.62, 20, 25 * k), W.BLUE if i in (2, 4) else BAND if i == 6 else YOUNG)
    for m in (-1, 1):
        for i in (3, 4, 5):
            w.part = "hand"
            w.rod([hold(P[i] + s * m * (34 + 18 * h) * k + g * 24 * k + up * 9 * h, 446, 1130) for h in range(2)], 14, 14, 19, YOUNG)


def children(w):
    for q in range(17):                                                    # in the dip in the top, all with their mouths open
        a = q * W.GOLDEN; r = 0.10 + 0.86 * math.sqrt((q + 0.5) / 17); d = W.unit(at(math.sin(r) * math.cos(a), math.cos(r), 0.72 * math.sin(r) * math.sin(a) + 0.15)); up = W.unit(d * 0.6 + Y)
        larva(w, d * 462, up, np.cross(up, at(math.cos(q * 1.9), 0.1, math.sin(q * 1.9))), 1.0 + 0.18 * math.sin(q * 2.2), q)


def pit(w):
    for ring_ in range(9):                                                 # the hole, in crumbs, with roots in it
        e = -1.48 + 0.125 * ring_; r = 780 + 24 * ring_; R = r * math.cos(e); k = max(5, int(math.tau * R / 66))
        for q in range(k):
            t = (q + 0.5 * (ring_ % 2)) / k * math.tau; p = at(R * math.cos(t), r * math.sin(e), R * math.sin(t)) * (1 + 0.03 * math.sin(q * 3.1 + ring_)); w.part = "earth"
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(-p + 160 * at(math.sin(q * 2.0), math.cos(q * 1.3), 0)), at(-math.sin(t), 0, math.cos(t)), (56, 15, 56), W.BLUE if (q * 3 + ring_) % 10 == 0 else BLACK if (q + ring_) % 3 == 0 else YOUNG)
    for q in range(9):
        a = q * W.GOLDEN; w.part = "root"
        w.rod([hold(at((880 - 24 * i) * math.cos(a) + 24 * math.sin(i * 0.8 + q), -640 - 22 * i, (820 - 24 * i) * math.sin(a)), 520, 1130) for i in range(9)], 24, 24, 31, lambda i, *_: W.BLUE if i % 4 == 3 else YOUNG, taper=lambda t: 1.2 - 0.7 * t)
    for q in range(80):                                                    # what they have dug out, heaped at the back
        a = math.pi * (1.08 + 0.84 * ((q * 0.618) % 1)); r = 780 + 230 * ((q * 0.7549) % 1); p = at(r * math.cos(a), 60 - 420 * ((q * 0.5698) % 1), r * math.sin(a)); w.part = "crumb"
        if np.linalg.norm(p) < 1110:
            ball(w, p, (X, Y, Z), (38, 32, 38), 7, (34, 14, 34), lambda i, d: (BLACK if q % 3 == 0 else YOUNG) if i else W.BLUE)


def build(w):
    beetle(w, 1)
    beetle(w, -1)
    children(w)
    pit(w)
    B.first(w, "eye", "jaw", "club", "feeler", "head", "gape", "larva", "hand", "leg", "spur", "body", "root", "earth", "crumb")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 520, 1040).tolist(), "target": at(560, 320, 190).tolist(), "fov": 84},
    "young": {"pos": at(-240, 900, 700).tolist(), "target": at(0, 520, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 620, -900).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Earwig", "Charge"), ("Mouse", "Space"))]
HIVES = []
