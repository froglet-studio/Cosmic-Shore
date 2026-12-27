"""A robin standing on the core, which is a clod of earth, beside somebody's spade.

It's been supervising.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "robinspade"
SEED = 1403
NAME = "It Was Its Garden First"
DESCRIPTION = "You've dug for ten minutes and you've gone in to look for a hat. It's on the spade before the door has shut. It's got the reddest front in the county and legs like two bits of wire, and it's looking into the hole that you've made with its head on one side, very much as a builder does. It thinks you're a pig. It isn't being rude. There used to be big pigs in the woods that turned the ground over, and robins went about behind them, and now there's you. There's a worm. It has had it. If another robin comes over the wall there'll be a fight and somebody may be killed, but it doesn't mind you at all, you're slow, and you do get the worms up. It's singing. That means get off."
SUBJECT = "A European robin perched beside a gardener's spade, waiting for worms."
PARTS = {"nucleus": "Hedgehogs", "membrane": "Deeptime", "cytoplasm": ("Kitchengarden", "even"), "sky": "Hamlet"}
ORIGIN = {
    "maker": "living robins, and ground that somebody turns over",
    "today": "a very small landlord",
    "needs": "a garden with one row dug",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROBIN, EARTH, BREAST = W.TEAMS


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


def robin(w):
    c = at(20, 730, 60); w.part = "robin"
    for i, d in enumerate(W.fibonacci(500)):                               # nearly all of it is front
        d = np.array(d); r = np.array([300, 236, 262]); p = c + at(*(d * r)); front = d[2] > 0.12 and d[1] > -0.62; w.plate(hold(p, 474, 1130), W.unit(at(*(d / r))), W.unit(np.cross(at(*d), at(0.3, 0.5, 0.8))), (44, 26, 40), W.BLUE if i % 13 == 0 else BREAST if front else EARTH if d[1] < -0.45 else ROBIN)
    h = at(-20, 915, 210); f = W.unit(at(-0.46, -0.32, 0.83)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (146, 116, 134), 132, (32, 18, 32), lambda i, d: BREAST if d[2] > 0.25 and d[1] < 0.50 else W.BLUE if i % 10 == 0 else ROBIN)
    for g in (-0.06, 0.08):
        w.part = "bill"; w.rod([hold(h + W.unit(f + u * g) * (126 + 21 * i), 474, 1150) for i in range(4)], 28, 18, 20, EARTH, taper=lambda t: 1.3 - 0.9 * t)
    for m in (-1, 1):
        e = h + W.unit(s * m * 0.80 + u * 0.28 + f * 0.52) * 122; o = W.unit(e - h); w.part = "eye"; w.plate(hold(e, 474, 1150), o, u, (46, 22, 46), EARTH); w.plate(hold(e + o * 21, 474, 1150), o, u, (22, 17, 22), W.BLUE)
        for j in range(7):                                                 # wings, folded
            w.part = "wing"; q0 = c + at(m * (304 + 8 * math.sin(j)), 110 - 34 * j, 40 - 20 * j); w.rod([hold(q0 + W.unit(at(-m * 0.12, -0.42, -0.90)) * 25 * i, 474, 1112) for i in range(8 + j // 2)], 32, 15, 24, lambda i, *_, j=j: W.BLUE if i == 7 else ROBIN if j % 3 else EARTH, normal=X * m)
        L = curve([at(20 + m * 74, 545, 110), at(20 + m * 92, 500, 160)], 474, 700, 20); w.part = "leg"; w.rod([at(20 + m * 84, 500 + 0 * i, 130) + at(0, 21 * i, -6 * i) for i in range(2)], 20, 20, 20, EARTH)
        for a in (-0.5, 0, 0.5):
            w.part = "toe"; w.rod([hold(at(20 + m * 84, 440, 200) + at(math.sin(a) * (10 + 21 * i), -7 * i, 14 + 21 * i), 480, 1110) for i in range(4)], 14, 14, 20, EARTH)
    for j in range(-3, 4):
        w.part = "tail"; w.rod([hold(c + at(16 * j, -30 + 10 * i, -270 - 24 * i), 474, 1112) for i in range(8)], 24, 14, 23, lambda i, *_: W.BLUE if i == 7 else ROBIN, normal=Y)
    Q = curve([h + f * 200 - u * 6, h + f * 226 + s * 70 - u * 40, h + f * 190 + s * 120 - u * 110], 474, 1140, 20); w.part = "worm"; w.rod(Q, 20, 20, 19, lambda i, *_: BREAST if i % 3 else W.BLUE); Q = [h + f * 200 - s * (22 + 20 * i) - u * (8 + 9 * i) for i in range(5)]; w.rod([hold(v, 474, 1140) for v in Q], 20, 20, 19, lambda i, *_: BREAST if i % 3 else W.BLUE)


def spade(w):
    b = at(-690, -700, 60); d = W.unit(at(-0.05, 1, -0.10)); s = W.unit(at(0.95, 0.05, 0.30)); n = np.cross(s, d)
    for i in range(12):
        for j in range(-3, 4):
            if i > 0 or abs(j) < 3:
                w.part = "blade"; w.plate(hold(b + d * 26 * i + s * 36 * j + n * 5 * abs(j), 480, 1115), n, d, (32, 15, 24), W.BLUE if i == 11 or j == 0 and i > 5 else EARTH)
    w.part = "shaft"; w.rod([hold(b + d * (318 + 25 * i), 480, 1108) for i in range(36)], 46, 46, 24, lambda i, *_: W.BLUE if i % 8 == 7 else EARTH if i < 6 else ROBIN); q0 = b + d * (318 + 25 * 36)
    for m in (-1, 1):
        w.part = "handle"; w.rod([hold(q0 + (s * m * 78 * math.sin(a) + d * 110 * (1 - math.cos(a)) * 0.5), 480, 1112) for a in np.linspace(0.15, 1.9, 7)], 34, 34, 22, ROBIN)
    w.rod([hold(q0 + s * 24 * i + d * 78, 480, 1114) for i in range(-3, 4)], 32, 32, 23, lambda i, *_: W.BLUE if i % 3 == 0 else ROBIN)


def garden(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i, 74 * j; dug = -430 < z - 0.1 * x < 330; p = at(x, -720 - 0.00015 * (x * x + z * z) + (46 * math.sin(0.052 * z) if dug else 0), z); w.part = "bed"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(0.22 * math.sin(3 * i + j), 1, -0.75 * math.cos(0.052 * z))) if dug else Y, X, (62, 13, 58), W.BLUE if (i + 3 * j) % 9 == 0 else EARTH if dug else ROBIN)
    for q in range(13):                                                    # who's been turned up
        a = 0.4 + q * W.GOLDEN; r = 200 + 520 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -640 - 0.00015 * r * r, r * math.sin(a) * 0.5 + 60); w.part = "worm"; w.rod([v for v in [c + at(20 * i, 16 * math.sin(0.9 * i + q), 12 * math.cos(1.1 * i)) for i in range(8)] if 500 < np.linalg.norm(v) < 1110], 20, 20, 20, lambda i, *_: W.BLUE if i == 4 else BREAST)
    for q in range(22):                                                    # onions, that weren't in the way
        x = -960 + 88 * q; w.part = "onion"; c = at(x, -650 - 0.00015 * (x * x + 250000), 520)
        for h in range(5):
            for m in (-1, 1):
                p = c + at(m * (8 + 4 * h * h * 0.8), 22 * h, 0)
                if 500 < np.linalg.norm(p) < 1112:
                    w.plate(p, Z, Y, (14, 13, 23), W.BLUE if h == 4 else ROBIN)


def build(w):
    robin(w)
    spade(w)
    garden(w)
    B.first(w, "eye", "bill", "worm", "head", "leg", "toe", "robin", "wing", "tail", "handle", "shaft", "blade", "bed", "onion")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-300, 860, 1080).tolist(), "target": at(0, 780, 140).tolist(), "fov": 78},
    "spade": {"pos": at(-520, 120, 1000).tolist(), "target": at(-690, -180, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Allium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Earwig", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
