"""A vinegaroon walking round the core with its claws out in front and its whip up over the top.

It looks like the worst thing there is. It is vinegar.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "vinegaroon"
SEED = 1325
NAME = "It Smells Like a Chip Shop in Here"
DESCRIPTION = "It has two enormous claws, and feelers for front legs, and a whip on the end where a scorpion would keep something nasty. People scream. It hasn't got a sting. It hasn't got any poison at all. What it does have is a small tap on either side of its tail, and if you pick it up it turns round and squirts you with vinegar, about as strong as it comes, quite a long way and without looking. So it isn't dangerous. But you do smell of chips all day, and everybody asks, and then you have to explain."
SUBJECT = "A vinegaroon, whip scorpion, Uropygi, spraying acetic acid."
PARTS = {"nucleus": "Lobstercatch", "membrane": "Scrollwork", "cytoplasm": ("Drop", "streams"), "sky": "Hearth"}
ORIGIN = {
    "maker": "living whip scorpions that nobody has been nice to",
    "today": "a creature that looks far worse than it is",
    "needs": "a spray that marks whoever it lands on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPRAY, SAND, SHELL = W.TEAMS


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


def polar(d, r, z=0):
    """Round the core by degrees, a little nearer to whoever is looking."""
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 120)


def beast(w):
    P = curve([polar(d, r) for d, r in ((-22, 800), (-44, 780), (-68, 765), (-92, 760), (-114, 765), (-132, 770))], 600, 1080, 30); n = len(P)
    W_ = [(0, 52), (0.16, 124), (0.40, 158), (0.58, 120), (0.64, 128), (0.86, 138), (1, 84)]
    b = B.Body(B.path(P), W_, [(s, v * 0.72) for s, v in W_], back=W.unit(at(0, 1, 0.55)))
    skin(w, b, n, 38, 13, lambda s, f, i, q: ("body", W.BLUE if (s < 0.6 and i % 3 == 0) or 0.6 < s < 0.64 else SHELL))
    T = curve([polar(d, r, z) for d, r, z in ((-18, 800, 0), (4, 830, 10), (28, 850, 20), (54, 860, 30), (80, 850, 40), (106, 850, 50), (130, 890, 60))], 600, 1100, 27)   # the whip
    w.part = "whip"
    w.rod(T, 34, 32, 27, lambda i, *_: W.BLUE if i % 3 == 2 else SHELL, taper=lambda t: 1.2 - 0.75 * t)
    f = W.unit(P[-1] - P[-3]); u = W.unit(Z * 0.7 + Y * 0.4 - f * ((Z * 0.7 + Y * 0.4) @ f)); s_ = np.cross(u, f)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(P[-1] + u * 78 + s_ * m * 30 - f * 20, 474, 1130), u, f, (27, 24, 27), SPRAY)
        K = [P[-2] + s_ * m * 90, P[-1] + s_ * m * 210 + f * 70, P[-1] + s_ * m * 235 + f * 215, P[-1] + s_ * m * 120 + f * 330]       # claws, with everything on them
        A = curve(K, 480, 1120, 28); k = len(A); a_ = [(0, 62), (0.35, 76), (0.7, 84), (1, 62)]
        skin(w, B.Body(B.path(A), a_, a_, back=u), k, 32, 13, lambda s, f_, i, q: ("claw", W.BLUE if i % 5 == 0 else SHELL))
        g = W.unit(A[-1] - A[-3])
        for side in (-1, 1):
            e = W.unit(g + s_ * side * 0.55); w.part = "nipper"
            w.rod([hold(A[-1] + e * (22 + 27 * i) - s_ * side * 2.6 * i * i, 474, 1130) for i in range(5 if side == -m else 4)], 38, 36, 27, lambda i, *_: W.BLUE if i >= 3 else SHELL, taper=lambda t: 1.15 - 0.7 * t)
        for i in range(2, k - 1, 2):
            w.part = "thorn"
            w.rod([hold(A[i] - s_ * m * (76 + 21 * h), 474, 1130) for h in range(2)], 20, 20, 22, lambda h, *_: W.BLUE if h else SAND)
        q0 = b.at(0.93, m * 1.3, 6); F = curve([q0, q0 + s_ * m * 190 + f * 60 + u * 60, q0 + s_ * m * 330 + f * 290 + u * 90, q0 + s_ * m * 300 + f * 520], 480, 1130, 28); w.part = "feeler"
        w.rod(F, 22, 22, 28, lambda i, *_: W.BLUE if i % 4 == 3 else SHELL, taper=lambda t: 1.2 - 0.6 * t)
        for j, s in enumerate((0.70, 0.78, 0.87)):
            q0 = b.at(s, m * 1.55, 4); t = W.unit(P[min(n - 1, int(s * n) + 2)] - P[int(s * n) - 2]); o = W.unit(q0 - P[int(s * (n - 1))]); w.part = "leg"
            L = curve([q0, q0 + o * 150 + u * 60 + t * 40 * (j - 1), q0 + o * 290 + t * 90 * (j - 1), q0 + o * 360 - u * 120 + t * 120 * (j - 1)], 500, 1130, 28)
            w.rod(L, 32, 30, 28, lambda i, *_: W.BLUE if i % 5 == 4 else SHELL, taper=lambda t_: 1.2 - 0.55 * t_)


def spray(w):
    o = polar(-14, 815, 10); g0 = W.unit(at(0.10, 1.0, 0.25))
    for q in range(74):                                                    # both taps at once
        t = ((q * 0.7549) % 1); a = q * W.GOLDEN; r = 40 + 210 * t; g = W.unit(g0 + X * 0.30 * (1 if q % 2 else -1) * 0.4)
        p = o + g * (90 + 620 * t) + (X * math.cos(a) + Z * math.sin(a)) * r * ((q * 0.5698) % 1) + X * 90 * t; w.part = "drop"
        if 480 < np.linalg.norm(p) < 1110:
            e = W.unit(p - o)
            for h in range(2 + q % 2):
                v = p + e * 24 * h
                if np.linalg.norm(v) < 1130:
                    w.plate(v, W.unit(np.cross(e, Z)), e, (38 - 8 * h, 34 - 5 * h, 23), W.BLUE if h == 1 and q % 2 else SPRAY)


def sand(w):
    for i in range(-15, 16):
        for j in range(-15, 16):
            x, z = 63 * i, 63 * j; r = math.hypot(x, z); y = -965 + 0.00016 * r * r + 16 * math.sin(i * 0.7 + 1.2 * math.sin(j * 0.5)); p = at(x, y, z)
            if np.linalg.norm(p) < 1115:
                w.part = "sand"
                w.plate(p, W.unit(at(-0.3 * x / 1000, 1, -0.3 * z / 1000)), X, (57, 11, 57), W.BLUE if (i + 2 * j) % 8 == 0 else SAND)
    for q in range(22):
        a = q * W.GOLDEN; r = 560 + 300 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -820, r * math.sin(a)); k = 0.7 + 0.6 * ((q * 0.5698) % 1); w.part = "stone"
        if 560 < np.linalg.norm(c) < 1040:
            ball(w, c, (X, Y, Z), (74 * k, 52 * k, 66 * k), int(34 * k), (36, 27, 36), lambda i, d: W.BLUE if i % 6 == 0 else SPRAY)


def build(w):
    beast(w)
    spray(w)
    sand(w)
    B.first(w, "eye", "nipper", "thorn", "claw", "feeler", "whip", "leg", "body", "drop", "stone", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, -280, 900).tolist(), "target": at(-640, -520, 200).tolist(), "fov": 88},
    "tap": {"pos": at(960, 360, 640).tolist(), "target": at(700, 60, 120).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vinegaroon", "Mass"), ("Solifuge", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
