"""A lynx crossing deep snow, with the core under it, on feet that do not go in.

They look as though they belong to something larger. That is the idea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lynx"
SEED = 1172
NAME = "The Feet Are the Right Size"
DESCRIPTION = "Each foot is as wide as its face, with fur between the toes, and it walks about on top of the snow, and everything else that lives there falls in up to the middle. It has black tufts on its ears that may be for hearing with, and no tail to speak of. It can see a mouse from the far side of a football field. Go under one great foot, past the core, along the belly, and up over the shoulders to the ears."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Herds", "cytoplasm": ("Treeline", "even"), "sky": "Holdeverything"}
ORIGIN = {
    "maker": "a living lynx in a northern winter",
    "today": "a creature sinks as far as it weighs",
    "needs": "a creature on snowshoes that it grew itself",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PINE, SHADE, LYNX = W.TEAMS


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


F = W.unit(at(-0.26, -0.26, 0.90))
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)
H = at(470, 600, 400)


def face(w):
    """A broad face with whiskers down to its chest, looking at whoever is coming."""
    w.part = "head"
    ball(w, H - F * 30, (S_, V, F), (158, 148, 140), 190, (42, 22, 42), lambda q, d: LYNX if d[1] > -0.35 or d[2] < 0.3 else W.BLUE, keep=lambda d: d[2] > -0.8)
    for k in range(3):                                                     # muzzle, nose and chin
        w.part = "muzzle"
        for m in (-1, 1):
            w.plate(hold(H + F * (118 + 16 * k) + S_ * m * (36 - 6 * k) - V * (46 + 4 * k), 480, 1138), W.unit(F + S_ * m * 0.4), V, (60 - 10 * k, 24, 50 - 8 * k), W.BLUE)
    w.plate(hold(H + F * 176 - V * 22, 480, 1140), F, V, (52, 24, 32), SHADE)
    for m in (-1, 1):
        o = W.unit(F + S_ * m * 0.52 + V * 0.20)
        c = H - F * 30 + S_ * m * 74 + V * 36 + F * 116
        s_ = W.unit(np.cross(V, o)); v_ = np.cross(o, s_)
        w.part = "eye"
        w.plate(hold(c + o * 14, 480, 1138), o, W.unit(s_ + v_ * 0.25 * m), (44, 24, 72), SHADE)
        w.plate(hold(c + o * 36, 480, 1138), o, W.unit(s_ + v_ * 0.25 * m), (32, 24, 40), PINE)
        w.plate(hold(c + o * 56, 480, 1138), o, v_, (12, 18, 32), W.BLUE)
        e = W.unit(V + S_ * m * 0.52)
        t_ = W.unit(np.cross(e, F))
        for r in range(5):                                                 # ears, and the tufts on them
            wd = 104 * (1 - r / 5.4)
            for x in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(H - F * 40 + e * (150 + 34 * r) + t_ * x * wd * 0.36 - F * 24 * abs(x), 480, 1138), W.unit(F + t_ * x * 0.5), e, (wd * 0.36, 18, 32), W.BLUE if x == 0 else LYNX if r < 3 else SHADE)
        w.part = "tuft"
        w.rod([hold(H - F * 40 + e * (322 + 30 * j) + V * 3 * j * j, 480, 1140) for j in range(4)], 20, 16, 29, SHADE, normal=F)
        for r in range(6):                                                 # the ruff
            d = W.unit(S_ * m * (1 - 0.10 * r) - V * (0.35 + 0.22 * r))
            w.part = "ruff"
            w.rod([hold(H - F * 30 + d * (142 + 34 * j) + S_ * -m * 8 * r, 480, 1136) for j in range(4 + (r > 1))], 38, 18, 33, lambda j, *_, r=r: SHADE if r in (2, 4) and j else W.BLUE if j > 2 else LYNX, normal=F)


def body(w):
    P = curve([H - F * 150 - V * 20, at(340, 660, 60), at(60, 640, -200), at(-280, 600, -340), at(-600, 480, -340), at(-740, 290, -280)], 660, 960, 44)
    k = [(0, 135), (0.18, 195), (0.45, 185), (0.75, 215), (1, 120)]
    b = B.Body(B.path(P), k, [(s, r * 1.05) for s, r in k], back=Y)
    skin(w, b, len(P), 54, 13, lambda s, f, i, q: ("body", SHADE if (i * 3 + q * 5) % 11 == 0 and abs(f) < 2.0 else W.BLUE if abs(f) > 2.3 else LYNX))
    e = b.path(1.0)
    w.part = "tail"
    w.rod([hold(e + W.unit(at(-0.7, -0.5, 0.2)) * (90 + 34 * j), 480, 1120) for j in range(5)], 66, 54, 33, lambda j, *_: SHADE if j > 2 else LYNX, normal=Z)
    # shoulder, elbow, wrist, and the foot; one is still on its way down
    for a, c, d, foot in ((at(430, 520, 230), at(640, 230, 330), at(690, -120, 420), at(660, -330, 560)),
                          (at(300, 520, -210), at(480, 120, -300), at(520, -310, -180), at(520, -640, -60)),
                          (at(-560, 400, -140), at(-560, 40, 60), at(-780, -250, 30), at(-640, -640, 160)),
                          (at(-600, 380, -480), at(-420, 20, -560), at(-640, -290, -620), at(-470, -650, -500))):
        q0 = 0
        for p, q, t0, t1 in ((a, c, 190, 130), (c, d, 124, 92), (d, foot, 92, 96)):
            g = W.unit(q - p); L = np.linalg.norm(q - p); n = max(2, int(L / 38))
            s_ = W.unit(np.cross(g, X)); f_ = np.cross(g, s_)
            for i in range(n):
                t = t0 + (t1 - t0) * i / n; q0 += 1
                for h in range(6):
                    an = h / 6 * math.tau
                    o = s_ * math.cos(an) + f_ * math.sin(an)
                    w.part = "leg"
                    w.plate(hold(p + g * (i + 0.5) * L / n + o * t * 0.5, 480, 1130), o, g, (t * 0.52, 13, L / n * 0.88), SHADE if (q0 + 2 * h) % 7 == 0 else LYNX)
        up = W.unit(foot - d); g = -up                                     # a foot like a plate
        n_ = Y if foot[1] < -500 else W.unit(Y * 0.7 - Z * 0.6)
        x_ = W.unit(np.cross(n_, W.unit(X * 0.35 + Z))); f_ = np.cross(x_, n_)
        for r in range(4):
            m = (1, 7, 13, 18)[r]
            for i in range(m):
                a_ = (i + 0.5 * (r % 2)) / m * math.tau
                o = x_ * math.cos(a_) + f_ * math.sin(a_)
                w.part = "foot"
                w.plate(hold(foot - n_ * 40 + o * 54 * r - n_ * 5 * r * r, 480, 1130), W.unit(n_ + o * 0.18 * r), o, (min(54, math.tau * 54 * max(r, 0.7) / m * 0.88), 24, 48), W.BLUE if r == 3 and i % 2 else LYNX)


def snow(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.60:
            continue
        p = d * (1060 + 26 * math.sin(q * 0.13))
        w.part = "snow"
        w.plate(p, -d, W.unit(np.cross(d, X)), (80, 22, 80), W.BLUE if q % 2 else SHADE)
    for x, z, h in ((-930, 200, 1), (900, -330, 1), (-330, -960, 1), (430, -940, 1), (-820, -560, 1), (990, 130, 0)):      # firs, loaded
        f = math.hypot(x, z)
        base = at(x, -math.sqrt(max(0, 1075 ** 2 - f * f)), z)
        for r in range(9):
            c = base + Y * (60 + 78 * r); rr = 150 * (1 - r / 9.5)
            if np.linalg.norm(c) > 1090:
                continue
            m = max(4, int(math.tau * rr / 62))
            for i in range(m):
                a_ = (i + 0.5 * (r % 2)) / m * math.tau
                o = at(math.cos(a_), 0, math.sin(a_))
                p = c + o * rr * 0.62
                if 700 < np.linalg.norm(p) < 1125:
                    w.part = "fir"
                    w.plate(p, W.unit(Y + o * 0.9), W.unit(o - Y * 0.9), (math.tau * rr * 0.62 / m * 0.9, 34, rr * 0.8), W.BLUE if (i + r) % 4 == 0 else PINE)


def build(w):
    face(w)
    body(w)
    snow(w)
    B.first(w, "eye", "muzzle", "tuft", "ear", "head", "ruff", "foot", "leg", "body", "tail", "fir", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 380, 980).tolist(), "target": at(470, 620, 380).tolist(), "fov": 100},
    "feet": {"pos": at(-480, -360, 860).tolist(), "target": at(0, -40, -60).tolist(), "fov": 112},
    "back": {"pos": at(-880, 640, -300).tolist(), "target": at(100, 160, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FrostFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Waxwing", "Charge"), ("Owl", "Time"), ("Moose", "Space"))]
HIVES = []
