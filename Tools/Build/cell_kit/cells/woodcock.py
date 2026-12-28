"""A woodcock flying low through a wood in the evening with one of her chicks held between her legs, and the core under them both like the moon in a puddle.

She will be back for the other three.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "woodcock"
SEED = 1279
NAME = "She Is Coming Back for the Other Three"
DESCRIPTION = "For about four hundred years people said that they had seen it, and other people said that they hadn't. It is always just after the sun has gone. Something the shape of a flying teapot comes down between the trees with a baby held between its knees, puts it down on the other side of the ditch, and goes back. She has eyes so far round her head that she can see behind her. There are four chicks and she can count."
PARTS = {"nucleus": "Totempole", "membrane": "Moonvillage", "cytoplasm": ("Nesting", "even"), "sky": "Moonrise"}
ORIGIN = {
    "maker": "a living woodcock moving house",
    "today": "a creature that carries its young one at a time",
    "needs": "a wood at dusk where something has just gone by",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BRACKEN, WOOD, BIRD = W.TEAMS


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


def small(w, c, look, r, tag):
    """One chick, all fluff and feet, with a bill that it has still to grow into."""
    f = W.unit(look); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = tag
    ball(w, c, (s, u, f), (r, r * 0.92, r * 1.12), int(r * r / 82), (32, 24, 32), lambda q, d: W.BLUE if q % 6 == 0 else BRACKEN)
    h = c + u * r * 1.05 + f * r * 0.75
    ball(w, h, (s, u, f), (r * 0.66, r * 0.62, r * 0.66), int(r * r / 150), (28, 22, 28), lambda q, d: W.BLUE if q % 6 == 0 else BRACKEN)
    w.part = tag + "bill"
    w.rod([hold(h + f * (r * 0.72 + 23 * i) - u * 3 * i, 474, 1140) for i in range(4)], 18, 22, 22, WOOD, normal=u)
    for m in (-1, 1):
        n_ = W.unit(f * 0.55 + s * m * 0.80 + u * 0.2); w.part = tag + "eye"
        w.plate(hold(h + n_ * r * 0.76, 474, 1140), n_, u, (25, 24, 25), WOOD)
        w.part = tag + "foot"
        w.rod([hold(c - u * (r + 16 + 23 * i) + s * m * r * 0.4 + f * 9 * i, 474, 1140) for i in range(3)], 16, 20, 22, W.BLUE)


def hen(w):
    P = curve([at(440, 640, -90), at(260, 700, -40), at(0, 740, 30), at(-240, 730, 120), at(-340, 730, 180)], 640, 1040, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 90), (0.35, 178), (0.7, 176), (1, 124)], [(0, 84), (0.35, 168), (0.7, 172), (1, 122)], back=Y)
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (abs(f) > 1.9 and i % 3 == 0) or (abs(f) < 1.9 and (i + 2 * q) % 8 == 0) else BIRD))
    c = at(-450, 720, 290); f = W.unit(at(-0.60, -0.36, 0.71)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (132, 140, 142), 210, (37, 24, 37), lambda q, d: W.BLUE if d[1] > 0.35 and abs((d[2] * 2.6) % 1 - 0.5) < 0.2 else BIRD)      # barred across the crown
    w.part = "bill"
    w.rod([hold(c + f * (138 + 26 * i) - u * (22 + 7 * i), 474, 1150) for i in range(13)], 34, 32, 26, lambda i, *_: W.BLUE if i % 4 == 3 else WOOD, normal=u, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.90 - f * 0.05 + u * 0.36); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 130, 474, 1140), (a_, b_, n_), (48, 48, 30), 26, (27, 20, 27), BRACKEN)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 130 + (a_ * math.cos(t) + b_ * math.sin(t)) * 70, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), W.BLUE)
        A = curve([at(-60, 760, 140), at(190, 880, 360), at(400, 940, 480), at(680, 780, 560)] if m > 0 else [at(-40, 800, -60), at(-190, 930, -130), at(-460, 980, -150), at(-800, 740, -190)], 700, 1100, 28); k = len(A)
        for row in range(3):                                               # broad round wings, barred like dead leaves
            for j in range(15):
                t = j / 14; p = A[int(t * (k - 1))]; g = W.unit(at(0.72 + 0.25 * t, -0.34 + 0.1 * row, 0.12 + 0.75 * t) if m > 0 else at(0.80 - 0.95 * t, -0.62, -0.30)); L = [9, 6, 3][row] - int(2 * (1 - t) * (row == 0)); w.part = "wing"
                w.rod([hold(p + g * (24 + 32 * i) + (Y if m > 0 else Z) * 24 * row, 560, 1140) for i in range(L)], 44, 17, 32, lambda i, *_, row=row: W.BLUE if i % 3 == 2 else BIRD, normal=Y if m > 0 else W.unit(at(0, 0.35, 1)), taper=lambda t: 1.1 - 0.35 * t)
        w.part = "wrist"
        w.rod([hold(p, 560, 1130) for p in A], 58, 48, 28, lambda i, *_: W.BLUE if i % 5 == 4 else BIRD)
        L_ = curve([at(150, 560, m * 90), at(250, 440, m * 150 + 40), at(230, 300, m * 150 + 390), at(130, 390, m * 100 + 480)], 480, 1040, 26); k = len(L_)      # knees together
        skin(w, B.Body(B.path(L_), [(0, 70), (0.5, 34), (1, 26)], [(0, 70), (0.5, 34), (1, 26)], back=Y), k, 24, 19, lambda s_, f_, i, q: ("leg", BIRD if i < k * 0.5 else WOOD))
    for j in range(9):
        a = (j - 4) * 0.19; w.part = "tail"
        w.rod([hold(P[0] + at(math.cos(a), -0.24, math.sin(a)) * (20 + 31 * i), 560, 1140) for i in range(7)], 36, 17, 31, lambda i, *_: W.BLUE if i in (4, 6) else BIRD, normal=Y)
    small(w, at(90, 390, 540), at(-0.5, -0.12, 0.85), 104, "chick")


def ditch(w):
    """The ditch, and the bracken on both sides of it, and the ones who are still waiting."""
    H = lambda x, z: -640 - 150 * math.exp(-((x - 60 - 0.2 * z) / 210) ** 2) + 40 * math.sin(0.006 * z + 0.004 * x)
    for i in range(-20, 21):
        for j in range(-20, 21):
            x, z = 53 * (i + 0.5 * (j % 2)), 53 * j; y = H(x, z); p = at(x, y, z); r = np.linalg.norm(p)
            if not 580 < r < 1125:
                continue
            n_ = W.unit(at(-(H(x + 8, z) - H(x - 8, z)) / 16, 1, 0)); w.part = "ground"
            w.plate(p, n_, W.unit(X - n_ * (X @ n_)), (47, 18, 47), W.BLUE if y < -745 else BRACKEN if (i * 3 + j) % 9 == 0 else WOOD)
    for q in range(3):
        small(w, at(-600 + 130 * q, -450 - 25 * (q % 2), 330 + 60 * (q == 1)), at(0.55 - 0.1 * q, 0.75, 0.45), 74, "waiting")
    for q in range(34):                                                    # fronds
        a = q * 2.39996; R = 640 + 250 * ((q * 0.7549) % 1); x, z = R * math.cos(a), R * math.sin(a)
        if z > 420 and x < 160 or abs(x - 60 - 0.2 * z) < 170:
            continue
        o = at(x, H(x, z) + 10, z); g = W.unit(at(-math.cos(a + 1.1), 0, -math.sin(a + 1.1))); e = np.cross(Y, g); L = 9 + q % 5
        for i in range(L):
            t = i / L; p = o + Y * (31 * i - 1.35 * i * i) + g * 1.9 * i * i; w.part = "stem"
            w.plate(hold(p, 560, 1135), W.unit(g - Y * t), W.unit(Y + g * 2 * t), (18, 20, 32), W.BLUE); w.part = "frond"
            if i > 1:
                for m in (-1, 1):
                    k = 2 + int(2.6 * (1 - t))
                    w.rod([hold(p + e * m * (24 + 31 * j) + g * 7 * j - Y * 3 * j * j, 560, 1138) for j in range(k)], 24, 15, 31, lambda j, *_, k=k: W.BLUE if j == k - 1 and k > 2 else BRACKEN, normal=W.unit(g - Y * t + Y * 0.4))


def trees(w):
    for q, (x, z, r) in enumerate(((-760, -520, 70), (-330, -900, 56), (380, -880, 74), (840, -420, 60), (960, 60, 48), (-980, 20, 52))):
        A = curve([at(x, -560, z), at(x * 1.02, 0, z), at(x * 0.86, 520, z * 0.9), at(x * 0.62, 830, z * 0.72)], 700, 1090, 34); n = len(A)
        skin(w, B.Body(B.path(A), [(0, r), (1, r * 0.4)], [(0, r), (1, r * 0.4)], back=Z), n, 38, 18, lambda s, f, i, q_: ("tree", W.BLUE if (i * 2 + q_ * 3) % 11 == 0 else WOOD))


def build(w):
    hen(w)
    trees(w)
    ditch(w)
    B.first(w, "eye", "ring", "bill", "head", "chickeye", "chickbill", "chick", "chickfoot", "waitingeye", "waitingbill", "waiting", "waitingfoot", "leg", "wrist", "wing", "tail", "body", "tree", "stem", "frond", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 560, 840).tolist(), "target": at(-380, 640, 260).tolist(), "fov": 96},
    "chick": {"pos": at(260, 360, 1120).tolist(), "target": at(40, 520, 420).tolist(), "fov": 92},
    "waiting": {"pos": at(-700, -120, 900).tolist(), "target": at(-420, -460, 260).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FallFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Firefly", "Charge"), ("Tadpole", "Space"))]
HIVES = []
