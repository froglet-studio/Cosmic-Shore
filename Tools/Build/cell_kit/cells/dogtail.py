"""A dog going round the core after its own tail, seen from above.

It's gaining on it. So's the tail.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogtail"
SEED = 1520
NAME = "It Had It a Minute Ago"
DESCRIPTION = "Nothing's happened. It was lying on the rug and it looked round, and there was something behind it. So it's up, and it's after it, and whatever it is it's quick. It goes when the dog goes. It's round the table, it's had the lamp, it's gone round eleven times that way with all its feet going in different directions and its ears straight out, and then it stops dead, and has a think, and goes the other way. You can see that. It'd be expecting it to come from there. And it gets it. It's got it. It bites it, and there's a yelp, and it lets go, and it looks at everybody in the room to see which of them did that. And then it lies down. It puts its chin on its paws. And very slowly, over there at the far end, there's something moving on the rug."
SUBJECT = "A dog chasing its own tail."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Whosearethose", "cytoplasm": ("Walkies", "even"), "sky": "Weleftonmonday"}
ORIGIN = {
    "maker": "living dogs, and enough floor",
    "today": "somebody who nearly had it that time",
    "needs": "a front room with the chairs pushed back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EAR, RUG, DOG = W.TEAMS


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


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def dog(w):
    P = curve([ring(math.radians(150 - 232 * t), 700 - 24 * math.sin(math.pi * t), 40) for t in np.linspace(0, 1, 18)], 600, 800, 21)
    tube_(w, P, [(0, 124), (0.12, 158), (0.35, 170), (0.7, 150), (0.9, 156), (1, 112)], "dog", 33, 13, lambda t, f, i, q: W.BLUE if i % 9 == 8 else EAR if (0.36 < t < 0.62 and math.sin(f) > -0.2) else DOG, Z)
    a = math.radians(163); g = ring(a + math.pi / 2, 1); f = W.unit(g + ring(a, -0.14) + Z * 0.12); c = ring(math.radians(168), 706, 130); s = W.unit(np.cross(Z, f)); u = np.cross(f, s)
    w.part = "head"; ball(w, c, (s, u, f), (140, 122, 158), 260, (32, 15, 32), lambda i, d: W.BLUE if i % 14 == 0 else EAR if d[2] > 0.4 and abs(d[0]) < 0.35 else DOG)
    for q in (-1, 1):                                                      # it's gaining on it
        w.part = "jaw"; w.rod([c + f * (146 + 22 * i) + u * q * (22 + 9 * i) for i in range(7)], 92 if q > 0 else 74, 34, 22, lambda i, *_: W.BLUE if i == 6 else DOG, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    w.part = "nose"; w.plate(c + f * 300 + u * 112, f, s, (40, 30, 52), W.BLUE); V = [c + f * (170 + 23 * i) - s * 14 * math.sin(0.7 * i) + u * 4 for i in range(8)]; w.part = "tongue"; w.rod(V, 46, 13, 23, EAR, normal=u)
    for m in (-1, 1):
        o = W.unit(s * m * 0.56 + u * 0.66 + f * 0.50); w.part = "eye"; w.plate(c + o * 150, o, f, (48, 22, 48), W.BLUE); w.plate(c + o * 172, o, f, (22, 17, 22), EAR)
        for i in range(8):                                                 # ears straight out
            for j in (-1, 0, 1):
                w.part = "ear"; w.plate(c + s * m * (120 + 24 * i) + u * (70 + 5 * i) - f * (30 + 9 * i) + f * j * 34 * (1 - i / 11), W.unit(u + s * m * -0.1), s, (31 * (1 - i / 13), 16, 22), W.BLUE if i == 7 else EAR)
    T = [ring(math.radians(-86 - 3.6 * i), 716 + 26 * math.sin(0.55 * i), 70 + 5 * i) for i in range(20)]; w.part = "tail"; w.rod(T, 74, 66, 45, lambda i, *_: EAR if i > 15 else W.BLUE if i % 5 == 4 else DOG, taper=lambda t: 1.2 - 0.55 * t)
    for d0, side, sw in ((128, 1, 34), (112, 1, -20), (-54, 1, 30), (-68, 1, -26), (126, -1, 14), (-56, -1, -10)):   # all its feet going in different directions
        a = math.radians(d0); n = 13 if side > 0 else 5; V = [ring(a + math.radians(sw) * (i / 12) ** 1.4, 700 + side * (150 + 23 * i), 0 - 13 * i) for i in range(n)]; w.part = "leg"; V = [v for v in V if 500 < np.linalg.norm(v) < 1110]; w.rod(V, 74, 62, 24, lambda i, *_: W.BLUE if i == len(V) - 1 else EAR if i > len(V) - 4 else DOG, taper=lambda t: 1.3 - 0.45 * t)


def floor(w):
    for k in range(8):                                                     # it's gone round eleven times
        r = 460 + 78 * k; n = int(math.tau * r / 74)
        for i in range(n):
            a = (i + 0.37 * k) / n * math.tau; p = ring(a, r, -260 - 10 * k); w.part = "rug"
            if np.linalg.norm(p) < 1098:
                w.plate(p, W.unit(Z + ring(a, 0.12)), ring(a, 1), (math.tau * r / n * 0.90, 10, 68), W.BLUE if k in (2, 6) and i % 3 else RUG)
    for q in range(30):
        a0 = q * W.GOLDEN; r = 905 + 130 * ((q * 0.7549) % 1); z = 150 - 260 * ((q * 0.5698) % 1); w.part = "whirl"; V = [ring(a0 + 0.045 * i, r, z) for i in range(5 + q % 5)]
        if np.linalg.norm(V[0]) < 1090:
            w.rod(V, 17, 17, 0.045 * r, lambda i, *_: W.BLUE if q % 2 else RUG, taper=lambda t: 0.5 + 0.8 * t)


def build(w):
    dog(w)
    floor(w)
    B.first(w, "nose", "eye", "tongue", "jaw", "head", "ear", "tail", "leg", "dog", "whirl", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, -360, 820).tolist(), "target": at(-690, 20, 120).tolist(), "fov": 78},
    "tail": {"pos": at(-300, -900, 760).tolist(), "target": at(-160, -680, 60).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
