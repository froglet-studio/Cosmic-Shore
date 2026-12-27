"""A budgie on its perch talking to the one in the mirror, and the core is the mirror.

They have a lot in common.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "budgie"
SEED = 1319
NAME = "He Comes Here Every Day As Well"
DESCRIPTION = "There is another one. He lives in there, behind the bell. He is very good-looking and he never interrupts. When I am at the seed he is at the seed, and when I come over here for a chat he always seems to have just got here himself. I have told him everything. I bring up a bit of breakfast for him, out of politeness, and he always brings a bit up for me, and we both say no, no, you have it. I have asked him round. He asked me at the same time."
SUBJECT = "A pet budgerigar in a cage talking to its own reflection in a mirror with a bell."
PARTS = {"nucleus": "Barberschair", "membrane": "Palazzo", "cytoplasm": ("Repeatafterme", "hourglass"), "sky": "Window"}
ORIGIN = {
    "maker": "living budgies and something shiny",
    "today": "a creature that answers its own reflection",
    "needs": "a wall that shows the round the other way about",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MIRROR, CAGE, BUDGIE = W.TEAMS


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


def budgie(w, m, C, D):
    """The one on the left is him. The other one is exactly the same only not there."""
    S = lambda x, y, z=0: at(m * x, y, z + 60)
    P = curve([S(850, -500), S(800, -330), S(770, -130), S(745, 70), S(690, 230)], 560, 1080, 27); n = len(P)
    b = B.Body(B.path(P), [(0, 60), (0.30, 142), (0.68, 164), (1, 118)], [(0, 58), (0.30, 138), (0.68, 156), (1, 116)], back=at(m, 0.1, 0))
    skin(w, b, n, 35, 18, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 9 == 0 else C))
    c = S(655, 345, 20); f = W.unit(at(-m * 0.90, -0.06, 0.42)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (140, 146, 142), 250, (33, 21, 33), lambda i, d: (W.BLUE if int((d[1] + 1) * 9) % 2 else C) if d[2] < 0.25 else D)
    for i in range(5):                                                     # hardly any bill at all, tucked in
        w.part = "bill"
        for j in (-1, 0, 1):
            w.plate(hold(c + f * (146 + 12 * i - 5.0 * i * i) - u * (4 + 23 * i) + s * 24 * j * (1 - i / 6), 474, 1140), W.unit(f + u * (0.5 - 0.3 * i) + s * 0.5 * j), u, (27 - 3 * i, 24, 23), MIRROR if C is not MIRROR else BUDGIE)
    for j in (-1, 1):
        w.part = "cere"
        w.plate(hold(c + f * 152 + u * 30 + s * 17 * j, 474, 1140), f, u, (26, 24, 24), W.BLUE)
        n_ = W.unit(s * j * 0.86 + f * 0.48 + u * 0.12); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        w.plate(hold(c + n_ * 156, 474, 1145), n_, b_, (28, 24, 28), W.BLUE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 152 + (a_ * math.cos(t) + b_ * math.sin(t)) * 38, 474, 1145), n_, -a_ * math.sin(t) + b_ * math.cos(t), (18, 21, 22), CAGE)
        for q in range(4):                                                 # spots on the bib
            w.part = "spot"
            w.plate(hold(c + W.unit(f * math.cos(0.32 + 0.30 * q) + s * j * math.sin(0.32 + 0.30 * q)) * 142 - u * 92, 474, 1140), W.unit(f * math.cos(0.32 + 0.3 * q) + s * j * math.sin(0.32 + 0.3 * q)), u, (25, 24, 25), CAGE)
        for row in range(4):                                               # scallops all down the wing
            for k in range(7 - row // 2):
                q0 = b.at(0.86 - 0.095 * k - 0.03 * row, j * (0.75 + 0.27 * row), 24); w.part = "wing"
                w.plate(hold(q0, 474, 1140), W.unit(q0 - P[int(0.6 * n)]), Y, (36, 17, 46), W.BLUE if (k + row) % 2 else CAGE)
        for k in range(3):
            w.part = "quill"
            w.rod([hold(b.at(0.26, j * (0.85 + 0.25 * k), 24) + at(m * 0.16, -1, 0) * (10 + 29 * i), 474, 1140) for i in range(7 - k)], 26, 15, 29, lambda i, *_: W.BLUE if i % 3 == 2 else CAGE)
        for d in (-0.35, 0.35):
            w.part = "toe"
            w.rod([hold(S(700 - 26 * i, -236 + 14 * math.sin(i * 0.9), 60 * j + 60 * d) , 474, 1130) for i in range(4)], 18, 21, 25, MIRROR if C is not MIRROR else BUDGIE)
    for k in (-1, 0, 1):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(m * 0.10, -1, 0.05 * k)) * (6 + 30 * i) + Z * 26 * k, 500, 1140) for i in range(13 - 2 * abs(k))], 28, 16, 30, lambda i, *_: W.BLUE if i % 4 == 3 else D)


def mirror(w):
    for r, C, th in ((452, MIRROR, 44), (500, W.BLUE, 30)):                # the frame
        k = int(math.tau * r / 40)
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "frame"
            for z in (-28, 28):
                w.plate(hold(o * r + Z * z, 446, 1130), o, at(-math.sin(t), math.cos(t), 0), (50, th, 36), C if (q // 3) % 4 else W.BLUE)
    for i in range(17):                                                    # hung from the roof on a chain with a bell under it
        w.part = "chain"
        w.plate(at(0, 545 + 31 * i, 0), Z if i % 2 else X, Y, (30, 14, 34), W.BLUE if i % 2 else MIRROR)
    for i in range(3):
        w.part = "chain"
        w.plate(at(0, -545 - 31 * i, 0), Z if i % 2 else X, Y, (30, 14, 34), MIRROR)
    for h in range(8):
        r = [26, 50, 66, 76, 84, 92, 104, 122][h]; k = int(math.tau * r / 34)
        for q in range(k):
            t = q / k * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "bell"
            w.plate(hold(at(0, -650 - 27 * h, 0) + o * r, 474, 1130), W.unit(o + Y * (0.6 if h < 2 else 0.1)), Y, (math.tau * r / k * 0.92, 21, 26), W.BLUE if h == 6 else MIRROR)
    w.part = "clapper"
    ball(w, at(0, -880, 0), (X, Y, Z), (38, 38, 38), 18, (25, 21, 25), lambda i, d: BUDGIE)
    for m in (-1, 1):
        for i in range(17):                                                # a perch each
            for q in range(6):
                t = q / 6 * math.tau; w.part = "perch"
                x = 480 + 36 * i
                w.plate(hold(at(m * x, -262 + 24 * math.sin(t), 60 + 24 * math.cos(t)), 474, 1130), at(0, math.sin(t), math.cos(t)), X, (24, 18, 33), W.BLUE if i % 4 == 0 else CAGE)


def cage(w):
    for q in range(26):                                                    # bars, behind and at the sides
        a = q / 26 * math.tau; fr = math.cos(a)
        if fr > 0.35:
            continue
        for h in range(30):
            e = -0.80 + 2.36 * h / 29; r = 1078; p = at(r * math.cos(e) * math.sin(a), r * math.sin(e), r * math.cos(e) * math.cos(a)); g = at(-math.sin(e) * math.sin(a), math.cos(e), -math.sin(e) * math.cos(a)); w.part = "bar"
            if r * math.cos(e) > 120:
                w.plate(p, W.unit(p), W.unit(g), (17, 17, 80), W.BLUE if h % 5 == 0 else CAGE)
    for e in (-0.80, 0.0, 0.62):
        r = 1050; R = r * math.cos(e); k = int(math.tau * R / 62)
        for q in range(k):
            a = q / k * math.tau; p = at(R * math.sin(a), r * math.sin(e), R * math.cos(a)); w.part = "hoop"
            if math.cos(a) < 0.35 or e < -0.5:
                w.plate(p, W.unit(p), at(math.cos(a), 0, -math.sin(a)), (24, 20, 56), CAGE)


def build(w):
    budgie(w, 1, BUDGIE, MIRROR)
    budgie(w, -1, MIRROR, BUDGIE)
    mirror(w)
    cage(w)
    B.first(w, "eye", "ring", "cere", "bill", "spot", "head", "toe", "wing", "quill", "body", "tail", "frame", "chain", "bell", "clapper", "perch", "hoop", "bar")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 420, 1060).tolist(), "target": at(660, 280, 100).tolist(), "fov": 84},
    "line": {"pos": at(-1010, 300, 560).tolist(), "target": at(-500, 200, 0).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Swallow", "Space"))]
HIVES = []
