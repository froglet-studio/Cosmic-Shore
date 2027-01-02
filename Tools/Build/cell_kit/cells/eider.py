"""An eider sitting on her nest with the core in it, up to her neck in her own feathers.

She pulled them out herself. It's the warmest thing that there is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "eider"
SEED = 1289
NAME = "She Took It Out of Her Own Coat"
DESCRIPTION = "There's nothing up there to make a nest of except stones, and the wind comes straight off the ice. So she takes it out of her own front, a bit at a time, until there's a bald patch, and she puts it all round in a ring. It weighs nothing, and you can't feel the cold through it at all. When she goes for a drink she pulls the edge of it over the top, like you would. After they have hatched and gone, somebody comes round and gathers it up, and says thank you."
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Seacliff", "cytoplasm": ("Nesting", "even"), "sky": "Aurora"}
ORIGIN = {
    "maker": "a living eider on a cold island",
    "today": "a creature that makes a bed out of itself",
    "needs": "something soft to fly through",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOWN, SHORE, DUCK = W.TEAMS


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


def nest(w):
    """A ring of down, deep enough to lose things in."""
    rng = np.random.default_rng(12)
    for r in range(7):
        ph = -1.15 + r * 0.42; R = 700 + 150 * math.sin(ph); y = -330 + 190 * -math.cos(ph) + 120; k = int(math.tau * R / 96)
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * R + Y * (-430 + 210 * math.sin(ph * 0.9)) ; out = W.unit(o * math.sin(ph) - Y * math.cos(ph) * (1 if r < 3 else -1) + rng.normal(size=3) * 0.22)
            if np.linalg.norm(p) > 1040:
                continue
            a_ = W.unit(np.cross(out, Y + X * 0.3)); b_ = np.cross(out, a_)
            for j in range(6):                                             # a tuft: everything out from one point, and curling
                t = j / 6 * math.tau + r; g = W.unit(out * 0.9 + (a_ * math.cos(t) + b_ * math.sin(t)) * 0.85); L = 2 + (q + j) % 3; w.part = "down"
                w.rod([hold(p + g * (20 + 27 * i) + out * 3.0 * i * i, 474, 1135) for i in range(L)], 19, 15, 27, lambda i, *_, L=L, j=j: W.BLUE if i == L - 1 and j % 2 else DOWN, normal=out, taper=lambda t: 1.1 - 0.5 * t)


def duck(w):
    P = curve([at(620, 330, -150), at(500, 470, -160), at(180, 620, -170), at(-190, 640, -80), at(-430, 560, 90), at(-520, 640, 230)], 640, 1000, 29); n = len(P)
    b = B.Body(B.path(P), [(0, 60), (0.25, 190), (0.55, 232), (0.80, 176), (1, 106)], [(0, 56), (0.25, 180), (0.55, 220), (0.80, 170), (1, 104)], back=Y)
    skin(w, b, n, 42, 19, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 0 and abs(f) < 2.4 else DUCK))      # barred all over, like bark
    c = at(-560, 700, 330); f = W.unit(at(-0.34, -0.36, 0.86)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (138, 134, 172), 260, (38, 24, 38), lambda q, d: W.BLUE if q % 9 == 0 else DUCK)
    for i in range(9):                                                     # a face like a wedge: the bill goes right up to the eyes
        r = 1 - 0.055 * i; o = c + f * (104 + 24 * i) + u * (40 - 13 * i)
        for j in range(-1, 2):
            w.part = "bill"
            w.plate(hold(o + s * j * 40 * r - u * 9 * abs(j), 474, 1145), W.unit(u + s * j * 0.5 + f * 0.35), f, (38 * r, 26, 24), W.BLUE if i == 4 and j == 0 else SHORE)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.84 + f * 0.36 + u * 0.28); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 136, 474, 1140), (a_, b_, n_), (38, 38, 26), 18, (25, 20, 25), SHORE)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 138 + (a_ * math.cos(t) + b_ * math.sin(t)) * 57, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), W.BLUE)
        for row in range(4):
            for j in range(12 - row):
                s_ = 0.74 - 0.062 * j - 0.02 * row; f_ = m * (0.45 + 0.36 * row); p = b.at(max(0.02, s_), f_, 26 + 6 * (4 - row)); w.part = "wing"
                w.plate(hold(p, 560, 1130), b.out(max(0.02, s_), f_), W.unit(b.path(max(0, s_ - 0.04)) - b.path(max(0.04, s_))), (60, 17, 56), W.BLUE if j == 11 - row or row == 3 and j % 2 else DUCK)
    for j in range(7):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.80, 0.34, 0.30 * (j - 3))) * (50 + 30 * i), 560, 1130) for i in range(5)], 32, 17, 30, lambda i, *_: W.BLUE if i == 4 else DUCK, normal=Y)
    for q in range(3):                                                     # one more bit, for the edge
        w.part = "tuft"; o = c + f * 312 - u * 70
        for j in range(5):
            w.rod([hold(o + W.unit(s * (j - 2) * 0.5 - u * 0.5 + f * 0.4 * (q - 1)) * (16 + 24 * i), 474, 1145) for i in range(3)], 14, 14, 24, DOWN)


def shore(w):
    """Stones, and more stones."""
    for q in range(120):
        a = q * 2.39996; R = 300 + 700 * math.sqrt((q + 0.5) / 120); y = -math.sqrt(max(0, 1060 ** 2 - R * R)); r = 44 + 42 * ((q * 0.7549) % 1); c = at(R * math.cos(a), min(y, -560) if R > 700 else y, R * math.sin(a))
        if np.linalg.norm(c) > 1050:
            c = c * (1050 / np.linalg.norm(c))
        e = W.unit(at(math.cos(q * 1.9), 0.1, math.sin(q * 1.9))); w.part = "stone"
        ball(w, c, (e, W.unit(np.cross(np.cross(e, Y), e)), W.unit(np.cross(e, Y))), (r * 1.25, r * 0.7, r), 16 + int(r / 7), (r * 0.62, 22, r * 0.62), lambda i, d: W.BLUE if i % 9 == 0 else SHORE)


def build(w):
    duck(w)
    nest(w)
    shore(w)
    B.first(w, "eye", "bill", "ring", "head", "tuft", "tail", "wing", "body", "down", "stone")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 820, 820).tolist(), "target": at(-560, 640, 360).tolist(), "fov": 84},
    "nest": {"pos": at(560, 120, 1000).tolist(), "target": at(120, -420, 300).tolist(), "fov": 100},
    "behind": {"pos": at(420, 460, -980).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "ReindeerLichen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "CottonGrass", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Midge", "Time"), ("Wisp", "Charge"), ("Seal", "Space"))]
HIVES = []
