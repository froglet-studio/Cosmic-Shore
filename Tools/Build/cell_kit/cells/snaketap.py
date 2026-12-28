"""A carpet python wound round the core and up a pipe, drinking from a garden tap in a dry year.

Somebody turned it on for it, and went and stood over there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snaketap"
SEED = 1486
NAME = "It Asked Very Nicely"
DESCRIPTION = "It hasn't rained since the winter. The creek's a row of stones. There's a tap on a post by the water tank, and it drips, and one evening there's somebody at it, all the way round the tank, twice, with its mouth held up. It's nine feet long. It isn't doing anything. It's having a drop, and then it's waiting for the next one, with its eyes open because it hasn't got any other way of having them. So what do you do. You've come out to fill the kettle. She went round the back of the tank with a rake and turned it on a bit from there, with the end of the rake. And it had a good long drink, you could see it going down, all the way down, it took ages to get there. Then it undid itself. It comes on Thursdays."
SUBJECT = "A carpet python drinking from a dripping garden tap."
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Sewers", "cytoplasm": ("Bailing", "even"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "living pythons, and a tap that drips",
    "today": "somebody long who's thirsty",
    "needs": "a dry place with one wet spot in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, POST, SNAKE = W.TEAMS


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


def snake(w):
    P = []
    for i in range(170):                                                   # twice round, and up
        t = i / 169; a = -0.6 - t * 4.7 * math.pi; r = 700 - 90 * t; y = -560 + 1000 * t; q = math.sqrt(max(0.0, 1 - (y / 760) ** 2)); rr = max(r * q, 300 if abs(y) > 500 else 0); P.append(at(rr * math.cos(a), y, rr * math.sin(a)) * 1.0)
    P = [p * max(1, 600 / np.linalg.norm(p)) for p in P]
    e = P[-1]; P = P + [e + (at(330, 520, 330) - e) * k / 6 for k in range(1, 7)] + [at(330, 600, 420)]
    P = curve(P[::5] + [P[-1]], 590, 860, 22); n = len(P)
    tube_(w, P, [(0, 22), (0.08, 52), (0.35, 92), (0.7, 86), (0.93, 56), (1, 60)], "snake", 28, 14, lambda t, f, i, q: W.BLUE if q == 0 else WATER if (i % 7 in (2, 3) and q % 4 != 1) else SNAKE, Y)
    c = at(330, 650, 500); f = W.unit(at(0.10, 0.62, 0.78)); s = X; u = np.cross(f, s); w.part = "head"
    for i in range(10):
        wd = (62, 88, 104, 108, 104, 96, 86, 74, 60, 42)[i]
        for m, lift in ((1, 24 + 3.2 * i), (-1, -14 - 2.0 * i)):
            for j in range(-2, 3):
                w.plate(hold(c + f * (22 * i - 60) + s * wd * j * 0.42 + u * (lift * m * m if m > 0 else lift) - u * 5 * j * j * m, 484, 1150), W.unit(u * m + s * 0.2 * j), f, (wd * 0.40, 20, 20), W.BLUE if i == 8 else SNAKE)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(c + f * 60 + s * m * 116 + u * 26, 484, 1150), W.unit(s * m + u * 0.4), f, (32, 24, 32), W.BLUE)


def tap(w):
    w.part = "pipe"; w.rod([at(-20, -900 + 40 * i, 640) for i in range(6)], 1, 1, 1, POST) if False else None
    for m in (0,):                                                         # the post, up the back, and over
        V = [v for v in [at(885, -640 + 44 * i, 60) for i in range(29)] if np.linalg.norm(v) < 1100]; w.part = "post"; w.rod(V, 104, 104, 44, lambda i, *_: W.BLUE if i % 6 == 5 else POST)
        K = curve([at(870, 610, 80), at(790, 730, 160), at(600, 860, 300), at(410, 900, 460), at(330, 850, 570)], 700, 1085, 24); w.part = "pipe"; w.rod(list(K), 72, 72, 24, lambda i, *_: W.BLUE if i % 7 == 6 else POST)
    e = at(330, 830, 575)
    for i in range(14):                                                    # and the wheel on it
        a = i / 14 * math.tau; w.part = "wheel"; w.plate(at(470 + 74 * math.cos(a), 945, 260 + 74 * math.sin(a)), Y, at(math.cos(a), 0, math.sin(a)), (34, 22, 30), W.BLUE if i % 4 == 0 else WATER)
    w.part = "spout"; ball(w, e, (X, Y, Z), (56, 50, 56), 50, (27, 16, 27), lambda i, d: POST)
    for q in range(4):
        w.part = "drop"; ball(w, e + at(0, -74 - 30 * q, 8 + 4 * q), (X, Y, Z), (17 + 2 * q, 22, 17 + 2 * q), 7, (15, 12, 15), lambda i, d: WATER)


def ground(w):
    for i in range(330):                                                   # cracked. it's been that long
        a = i * W.GOLDEN; r = 58 * math.sqrt(i) + 30; p = at(r * math.cos(a), -800 - 0.00006 * r * r, r * math.sin(a)); w.part = "ground"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Y + at(math.sin(3.1 * i), 0, math.cos(2.3 * i)) * 0.12), at(math.cos(2 * i), 0, math.sin(2 * i)), (82, 18, 74), W.BLUE if i % 11 == 0 else POST)
    for i in range(70):                                                    # one wet spot
        a = i * W.GOLDEN; r = 21 * math.sqrt(i); w.part = "wet"; w.plate(at(420 + r * math.cos(a), -748, 420 + r * math.sin(a)), Y, at(math.cos(a), 0, math.sin(a)), (34, 13, 34), W.BLUE if i % 6 == 0 else WATER)
    for q in range(22):
        a = q * W.GOLDEN; r = 420 + 300 * ((q * 0.7549) % 1); b = at(r * math.cos(a), -780, r * math.sin(a))
        for j in range(4):
            w.part = "tuft"; d = W.unit(at(0.5 * math.cos(1.6 * j + q), 1, 0.5 * math.sin(1.6 * j + q))); w.rod([v for v in [b + d * (12 + 24 * i) for i in range(5)] if 500 < np.linalg.norm(v) < 1100] or [b, b], 17, 11, 24, WATER, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    snake(w)
    tap(w)
    ground(w)
    B.first(w, "eye", "head", "drop", "spout", "wheel", "pipe", "snake", "post", "wet", "tuft", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "drink": {"pos": at(700, 760, 1080).tolist(), "target": at(330, 780, 460).tolist(), "fov": 80},
    "low": {"pos": at(620, -420, 1040).tolist(), "target": at(200, -500, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Bee", "Time"), ("Macaw", "Charge"), ("Mouse", "Space"))]
HIVES = []
