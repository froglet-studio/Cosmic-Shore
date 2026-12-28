"""A cow in a children's swing, over the core, with all four feet off the ground.

The fire brigade are on their way. They've been before.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowswing"
SEED = 1504
NAME = "She Only Wanted a Go"
DESCRIPTION = "The gate was open. There's a park, it's got a slide, it's got a thing you go round on, and in the morning there was a cow in the swing. It's one of the ones for babies, with the holes for your legs. She's got it on her like a skirt. Nobody knows how. You can see how she'd get her head in, you can see her thinking, that's odd, and going on walking, but that doesn't get you off the ground. She's quite calm. She's going very slightly. There's a little boy with his mother and he's waiting for his turn. He isn't surprised, he's three, he thinks that's who it's for today. Then there's the fire engine, and eight men, and a big pair of cutters, and somebody holding her tail. When she's down she stands there. Then she goes round and has a look at the slide."
SUBJECT = "A cow stuck in a garden swing or tyre swing."
PARTS = {"nucleus": "Itisgreener", "membrane": "Mindthecandles", "cytoplasm": ("Milking", "ladder"), "sky": "Ithastolookright"}
ORIGIN = {
    "maker": "living cows, and a park with the gate left open",
    "today": "somebody who's never been on one",
    "needs": "a playground first thing in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FIRE, PARK, COW = W.TEAMS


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


def cow(w):
    look = lambda t, f, i, q: W.BLUE if i % 8 == 7 else FIRE if math.sin(5.0 * t + 1.6 * math.sin(f + 1)) * math.cos(1.5 * f - 3 * t) > 0.35 else COW
    P = curve([at(-560, 540, 0), at(-300, 640, 0), at(0, 660, 0), at(300, 640, 0), at(500, 620, 20)], 580, 800, 23); tube_(w, P, [(0, 150), (0.3, 196), (0.65, 204), (1, 130)], "cow", 37, 15, look, Z)
    for x, z, k in ((430, 120, 1), (370, -120, 0), (-480, 130, 1), (-430, -130, 0)):                    # off the ground
        L = curve([at(x, 480, z), at(x * 1.18 + 20, 250, z * 1.1), at(x * 1.24 - 20, 10, z * 1.2), at(x * 1.16 + 24, -230 - 40 * k, z * 1.25)], 500, 900, 21); tube_(w, L, [(0, 104), (0.5, 58), (1, 50)], "leg", 27, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else COW, Z); w.part = "hoof"; w.rod([hold(L[-1] - Y * (22 + 20 * i), 500, 1100) for i in range(2)], 88, 80, 21, W.BLUE)
    c = at(690, 620, 140); f = W.unit(at(0.60, -0.42, 0.68)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (120, 122, 150), 250, (30, 15, 30), lambda i, d: FIRE if abs(d[0]) < 0.28 and d[1] > 0 else COW); tube_(w, [c + f * (120 + 21 * i) - u * (12 + 2 * i) for i in range(6)], [(0, 92), (0.6, 96), (1, 80)], "muzzle", 28, 14, lambda t, f1, i, q: W.BLUE if i == 5 and q % 3 == 0 else FIRE, u)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.84 + u * 0.30 + f * 0.40) * 130; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (44, 24, 40), W.BLUE); w.part = "ear"; w.rod([hold(c + s * m * (112 + 22 * i) + u * (60 - 5 * i) - f * 30, 484, 1150) for i in range(6)], 62, 18, 22, lambda i, *_: W.BLUE if i == 3 else COW, normal=f, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t)); w.part = "horn"; w.rod([hold(c + s * m * (56 + 12 * i) + u * (112 + 17 * i) - f * 20, 484, 1150) for i in range(4)], 32, 32, 20, lambda i, *_: W.BLUE if i == 3 else FIRE, taper=lambda t: 1.2 - 0.5 * t)
    w.part = "udder"; ball(w, at(-280, 455, 0), (X, Y, Z), (92, 66, 82), 50, (30, 16, 30), lambda i, d: FIRE)
    T = [hold(at(-690 - 9 * i, 560 - 26 * i, 0), 484, 1110) for i in range(17)]; w.part = "tail"; w.rod(T, 28, 28, 26, lambda i, *_: W.BLUE if i > 14 else COW)


def swing(w):
    for i in range(30):                                                    # like a skirt
        a = i / 30 * math.tau
        for k in range(-2, 3):
            v = at(30 + 48 * k, 652 + 232 * math.sin(a), 232 * math.cos(a)); w.part = "seat"
            if 484 < np.linalg.norm(v) < 1140:
                w.plate(v, W.unit(at(0, math.sin(a), math.cos(a))), X, (44, 22, 43), W.BLUE if abs(k) == 2 else PARK)
    for z in (-250, 250):                                                  # chains, and the bar
        w.part = "chain"; w.rod([v for v in [at(30, 700 + 27 * i, z * (1 + 0.012 * i)) for i in range(13)] if np.linalg.norm(v) < 1105], 24, 24, 24, lambda i, *_: W.BLUE if i % 2 else PARK)
    for i in range(-8, 9):
        w.part = "bar"; w.plate(at(30, 1010, 40 * i), X, Z, (48, 48, 37), W.BLUE if i % 4 == 0 else PARK) if np.linalg.norm(at(30, 1010, 40 * i)) < 1085 else None
    for i in range(-12, 13):
        for j in range(-10, 11):
            p = at(82 * i + 41 * (j % 2), -760, 80 * j); w.part = "park"
            if np.linalg.norm(p) < 1100:
                w.plate(p, Y, X, (75, 15, 73), W.BLUE if (i * i + j * j) % 7 == 0 else PARK)
    for i in range(20):                                                    # the slide
        p = at(-420 - 21 * i, -740 + 19 * i, 420 - 6 * i); w.part = "slide"
        if np.linalg.norm(p) < 1100:
            for j in (-1, 0, 1):
                w.plate(p + Z * 46 * j + Y * 22 * abs(j), W.unit(at(0.67, 0.74, 0)), Z, (27, 18, 42), W.BLUE if j == 0 and i % 4 == 0 else PARK)


def brigade(w):
    b = at(470, -640, 470)                                                 # eight men, and it's red
    for i in range(-4, 5):
        for j in range(4):
            for m in (-1, 1):
                w.part = "engine"; w.plate(b + at(44 * i, 42 * j - 40, 82 * m), Z, X, (40, 20, 38), W.BLUE if (j == 2 and i > 0) or j == 0 else FIRE)
        for z in (-1, 0, 1):
            w.part = "engine"; w.plate(b + at(44 * i, 112, 52 * z), Y, X, (40, 18, 48), FIRE)
    for i in range(12):                                                    # ladder
        w.part = "ladder"; v = b + at(-190 - 0 * i + 17 * i, 150 + 17 * i, 0)
        w.plate(v, W.unit(at(-1, 1, 0)), Z, (12, 14, 74), W.BLUE)
        for m in (-1, 1):
            w.plate(v + Z * 44 * m, Z, W.unit(at(1, 1, 0)), (16, 14, 23), FIRE)
    for i in (-3, 3):
        for q in range(10):
            a = q / 10 * math.tau; w.part = "tyre"; w.plate(b + at(44 * i, -74, 104) + ring(a, 32), Z, ring(a, 1), (20, 26, 20), W.BLUE)
    for q in range(8):
        p = at(60 - 74 * q, -735, 500 + 30 * math.sin(2 * q)); w.part = "man"; w.rod([p + Y * 19 * i for i in range(6)], 38, 34, 19, lambda i, *_: W.BLUE if i == 3 else FIRE); w.plate(p + Y * 124, Y, X, (46, 26, 46), COW)


def build(w):
    cow(w)
    brigade(w)
    swing(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "seat", "chain", "bar", "cow", "udder", "hoof", "leg", "tail", "ladder", "engine", "tyre", "man", "slide", "park")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 640, 860).tolist(), "target": at(690, 560, 160).tolist(), "fov": 78},
    "brigade": {"pos": at(360, -380, 1160).tolist(), "target": at(330, -600, 470).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
