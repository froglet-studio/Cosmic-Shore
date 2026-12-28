"""An osprey going home with a fish held in both feet, nose to the wind, and the core hung between the two of them.

The fish has never been this high up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "osprey"
SEED = 1282
NAME = "It Likes Them Facing the Front"
DESCRIPTION = "It goes in feet first, all the way under, and comes up with a fish, and shakes itself in the air like a dog. Then it does a thing that nobody else does. It turns the fish round. One foot in front, one foot behind, so that its nose is pointing the way that they're going. It goes through the air much better like that. The fish gets a very good view of the whole lake, for the first time, and has a lot of questions."
PARTS = {"nucleus": "Sidecar", "membrane": "Kelpforest", "cytoplasm": ("Guidinglight", "streams"), "sky": "Moonroad"}
ORIGIN = {
    "maker": "a living osprey over a lake",
    "today": "a creature that carries what it has caught with care",
    "needs": "a fish who has been up in the air and has something to tell",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, FISH, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(500, 640, -140), at(300, 720, -60), at(0, 760, 40), at(-270, 730, 140), at(-380, 700, 200)], 640, 1040, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 86), (0.35, 166), (0.7, 164), (1, 112)], [(0, 80), (0.35, 150), (0.7, 156), (1, 110)], back=Y)
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 1.9 else BIRD))      # dark above and clean below
    c = at(-500, 690, 300); f = W.unit(at(-0.64, -0.30, 0.70)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (140, 136, 158), 240, (37, 24, 37), lambda q, d: BIRD if abs(d[1] - 0.08) < 0.24 and d[2] < 0.75 else W.BLUE)      # a white head and a burglar's mask
    U = [c + f * 146 + u * 18, c + f * 210 + u * 14, c + f * 262 - u * 26, c + f * 274 - u * 92]; w.part = "bill"
    w.rod([hold(p, 474, 1145) for p in W.resample(np.array(U), 25)], 60, 46, 25, lambda i, *_: BIRD, normal=u, taper=lambda t: 1.15 - 0.85 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.78 + f * 0.58 + u * 0.16); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 142, 474, 1140), (a_, b_, n_), (44, 44, 28), 22, (27, 20, 27), WATER)
        A = curve([at(-90, 780, m * 90 + 40), at(20, 880, 40 + 230 * m), at(-40, 930, 40 + 420 * m), at(240, 860, 40 + 640 * m)] if m > 0 else [at(-60, 820, -40), at(-190, 930, -120), at(-520, 930, -170), at(-840, 680, -160)], 700, 1100, 28); k = len(A)
        w.part = "wrist"
        w.rod([hold(p, 560, 1130) for p in A], 62, 50, 28, lambda i, *_: W.BLUE if i % 6 == 5 else BIRD)
        for row in range(2):
            for j in range(16):
                t = j / 15; p = A[int(t * (k - 1))]; g = W.unit(at(0.94 - 0.2 * t, -0.18, 0.55 * t) if m > 0 else at(0.62 - 1.15 * t, -0.74 + 0.1 * t, -0.18)); L = int([10, 5][row] - 3 * abs(t - 0.75) * (row == 0)); w.part = "wing"
                w.rod([hold(p + g * (28 + 32 * i) + (Y if m > 0 else Z) * 26 * row, 560, 1140) for i in range(L)], 42, 17, 32, lambda i, *_, row=row, L=L: W.BLUE if row == 0 and i % 3 == 1 else BIRD, normal=Y if m > 0 else W.unit(at(0, 0.25, 1)), taper=lambda t: 1.1 - 0.4 * t)
    for j in range(9):
        a = (j - 4) * 0.17; w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(math.cos(a), -0.12, math.sin(a) - 0.2)) * (20 + 32 * i), 560, 1140) for i in range(9)], 38, 17, 32, lambda i, *_: W.BLUE if i % 3 == 1 else BIRD, normal=Y)
    for x0, x1, z in ((-60, -470, 150), (260, 470, 60)):                   # one foot in front, and one foot behind
        L = curve([at(x0, 640, z), at(x1 * 0.95, 480, z + 130), at(x1 * 1.18, 180, z + 90), at(x1 * 1.16, -120, z + 40), at(x1 * 1.0, -330, z + 20)], 500, 1000, 27); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 104), (0.4, 62), (1, 36)], [(0, 100), (0.4, 60), (1, 36)], back=Z), k, 28, 19, lambda s_, f_, i, q, k=k: ("leg", W.BLUE if i < k * 0.55 else BIRD))
        for d in range(4):
            sd = 1 if d % 2 else -1; w.part = "talon"
            w.rod([hold(L[-1] + at(30 * (d // 2 * 2 - 1), -12 - 27 * j, sd * (34 + 92 * math.sin(min(math.pi, 0.52 * j)))), 474, 1140) for j in range(7)], 26, 28, 27, lambda j, *_: W.BLUE if j > 4 else BIRD)


def fish(w):
    P = curve([at(-730, -300, 90), at(-480, -540, 100), at(-80, -660, 100), at(330, -590, 60), at(600, -400, 20)], 640, 1040, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 60), (0.18, 118), (0.45, 158), (0.8, 90), (1, 44)], [(0, 46), (0.18, 84), (0.45, 104), (0.8, 54), (1, 26)], back=Y)
    skin(w, b, n, 36, 19, lambda s, f, i, q: ("fish", W.BLUE if abs(f) > 2.2 or (i + q) % 6 == 0 else FISH))
    for m in (-1, 1):
        p, o = b.at(0.13, m * 1.25, 16), b.out(0.13, m * 1.25); w.part = "fisheye"
        ball(w, hold(p, 480, 1140), (W.unit(np.cross(Y, o)), Y, o), (46, 46, 28), 24, (27, 20, 27), WATER)
        for q in range(12):
            t = q / 12 * math.tau; e = W.unit(np.cross(Y, o)) * math.cos(t) + W.unit(np.cross(o, np.cross(Y, o))) * math.sin(t); w.part = "eyering"
            w.plate(hold(p + e * 66, 480, 1140), o, e, (32, 22, 20), W.BLUE)
        for d in range(5):
            w.part = "fin"
            w.rod([hold(b.at(0.30, m * 1.9, 14) + W.unit(at(0.7, -0.5 - 0.12 * d, m * 0.6)) * (16 + 27 * j) + X * 14 * d, 520, 1140) for j in range(5)], 18, 14, 27, lambda j, *_: W.BLUE if j == 4 else FISH)
    g = W.unit(P[-1] - P[-4])
    for d in range(-5, 6):
        w.part = "fin"
        w.rod([hold(P[-1] + W.unit(g + Y * d * 0.19 - X * 0.05 * abs(d)) * (18 + 30 * j), 520, 1140) for j in range(5 + abs(d) // 2)], 28, 15, 30, lambda j, *_, d=d: W.BLUE if j == 4 + abs(d) // 2 else FISH, normal=Z)
    for d in range(12):
        s = 0.40 + d * 0.022; p = b.at(s, 0, 10); w.part = "fin"
        w.rod([hold(p + W.unit(at(0.5, 1, 0)) * (10 + 25 * j), 474, 1140) for j in range(3 if d < 8 else 2)], 20, 14, 25, lambda j, *_: W.BLUE if j == 2 else FISH, normal=Z)


def lake(w):
    """The place in the lake where it came out, still open, and the drops coming after it."""
    for r in range(15):
        R = 70 + 56 * r; k = int(math.tau * R / 54)
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; h = 90 * math.cos(r * 1.15) * math.exp(-r / 6); p = at(R * math.cos(a) + 130, -930 + h, R * math.sin(a) - 60)
            if not 560 < np.linalg.norm(p) < 1138:
                p = p * (1130 / np.linalg.norm(p)) if np.linalg.norm(p) >= 1138 else p
            w.part = "lake"
            w.plate(p, W.unit(at(0.5 * math.sin(r * 1.15) * math.cos(a) * math.exp(-r / 6), 1, 0.5 * math.sin(r * 1.15) * math.sin(a) * math.exp(-r / 6))), W.unit(at(-math.sin(a), 0, math.cos(a))), (50, 18, 48), W.BLUE if r % 3 == 0 else WATER)
    for q in range(90):
        t = ((q * 0.7549) % 1); a = q * 2.39996; R = (60 + 300 * ((q * 0.5698) % 1)) * (0.5 + 0.8 * math.sin(math.pi * t)); p = at(180 + 330 * t + R * math.cos(a), -880 + 640 * t, -40 + R * math.sin(a)); r = 30 - 14 * t; w.part = "drop"
        if np.linalg.norm(p) < 640:
            continue
        w.rod([hold(p + Y * 24 * j, 600, 1138) for j in range(2 + q % 2)], r, r, 24, lambda j, *_, q=q: W.BLUE if q % 3 == 0 else WATER)


def build(w):
    bird(w)
    fish(w)
    lake(w)
    B.first(w, "eye", "bill", "head", "fisheye", "talon", "eyering", "wrist", "leg", "wing", "tail", "body", "fish", "fin", "drop", "lake")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 500, 820).tolist(), "target": at(-440, 640, 260).tolist(), "fov": 96},
    "fish": {"pos": at(-820, -260, 800).tolist(), "target": at(-300, -460, 80).tolist(), "fov": 98},
    "behind": {"pos": at(520, 380, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Mass"), ("Minnow", "Time"), ("Midge", "Charge"), ("Tadpole", "Space"))]
HIVES = []
