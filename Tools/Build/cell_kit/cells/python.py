"""A python that has swallowed the core, and is lying very still until it has thought about it.

Its jaw comes undone at both ends and in the middle. It seemed like a good idea.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "python"
SEED = 1201
NAME = "It Has Eaten Something Round"
DESCRIPTION = "It has no arms, so it does everything with its face, and this time it has gone too far. The thing went in, and the jaw went back together, and now there is a snake with a ball in the middle, wondering how long it is going to be. It might be six months. It has stretched until you can see between the scales, and what you can see is the core. Come in where the scales have parted, round the core inside the snake, out behind, along the thin part to the tail, and back up to its face, which is not saying anything."
PARTS = {"nucleus": "Eggtooth", "membrane": "Snakesladders", "cytoplasm": ("Snakegrass", "even"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living python after a meal",
    "today": "a creature eats something smaller than itself",
    "needs": "a creature that takes on more than it can manage and then has to lie down",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, SNAKE, PATTERN = W.TEAMS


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


def snake(w):
    """One long body: thin, then as big as a room round the core, then thin again."""
    # the stretched part, a cage of scales about a line through the core
    G = W.unit(at(0.93, 0.10, -0.35)); u = W.unit(np.cross(G, Y)); v = np.cross(u, G)
    m = 34
    for i in range(-15, 16):
        t = i / 15
        R = 575 * math.cos(t * 1.36) ** 0.80
        c = G * 640 * math.sin(t * 1.36)
        n = max(10, round(m * (R / 575) ** 0.5 / 2) * 2)
        for q in range(n):
            a = (q + 0.5 * (i % 2)) / n * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            p = c + o * R
            if o @ W.unit(at(-0.10, 0.20, 1)) > 0.60 and abs(t) < 0.62:   # where they have parted, toward you
                continue
            if np.linalg.norm(p) < 474:
                continue
            nn = W.unit(o * 1.0 + G * math.sin(t * 1.36) * 0.9)
            k = (i * 2 + q * 2) % 12; k2 = (i * 2 - q * 2) % 12
            net = k in (0, 1) or k2 in (0, 1)
            w.part = "stretched"
            w.plate(hold(p, 474, 1130), nn, W.unit(np.cross(nn, np.cross(G, nn))), (math.tau * R / n * 0.74, 22, 41), PATTERN if net else W.BLUE if (i + q) % 7 == 0 else SNAKE)
    for m_, T, r in ((-1, [G * -650, at(-800, -110, 120), at(-850, -330, 280), at(-700, -590, 380), at(-370, -800, 400), at(20, -850, 420), at(300, -740, 470), at(420, -570, 500)], [(0, 150), (0.2, 96), (0.6, 92), (0.88, 74), (1, 84)]),
                     (1, [G * 650, at(790, 200, -250), at(850, 440, -90), at(760, 640, 160), at(500, 800, 330), at(150, 860, 380), at(-200, 830, 330), at(-430, 760, 150), at(-470, 740, -80), at(-300, 780, -190)], [(0, 150), (0.12, 92), (0.6, 62), (1, 14)])):
        P = curve(T, 560, 1060, 33); n = len(P)

        def scale(s, f, i, q):
            if i % 9 in (0, 1) or (i % 9 in (2, 8) and abs(f) > 1.2):
                return "band", PATTERN
            return "snake", W.BLUE if (i + q) % 6 == 0 else SNAKE
        skin(w, B.Body(B.path(P), r, r, back=Y), n, 38, 22, scale)
        if m_ == -1:
            head(w, P[-1], W.unit(at(0.90, 0.30, 0.24)))


def head(w, o, g):
    s_ = W.unit(np.cross(g, Y)); u = np.cross(s_, g)
    if s_ @ Z < 0:
        s_ = -s_
    c = o + g * 130
    w.part = "head"
    ball(w, c, (s_, u, g), (118, 84, 190), 150, (36, 24, 40), lambda q, d: W.BLUE if q % 8 == 0 else SNAKE, keep=lambda d: abs(d[1] + 0.12) > 0.10 or d[2] < 0.1)
    for m in (-1, 1):
        e = c + s_ * m * 104 + u * 46 + g * 60
        n_ = W.unit(s_ * m + u * 0.5)
        w.part = "eye"
        w.plate(hold(e + n_ * 22, 480, 1134), n_, g, (52, 26, 52), PATTERN)
        w.plate(hold(e + n_ * 50, 480, 1134), n_, g, (14, 24, 44), W.BLUE)
        w.part = "tongue"
        w.rod([hold(c + g * (212 + 30 * j) - u * (16 + 1.5 * j * j) + s_ * m * (0 if j < 4 else 9 * (j - 3) ** 1.3), 480, 1130) for j in range(0 if m > 0 else 4, 8)], 20, 20, 27, PATTERN)


def floor(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.80 + 0.05 * math.sin(3 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "floor"
        w.plate(d * (1106 + 12 * math.sin(9 * (d @ X) + 3 * (d @ Z))), -d, W.unit(np.cross(d, X)), (60, 30, 60), W.BLUE if q % 6 == 0 else FLOOR)
    for q in range(60):                                                    # fallen leaves, and grass
        a = q * W.GOLDEN; r = 0.62 * math.sqrt((q * 0.7549) % 1)
        d = at(math.cos(a) * r, -math.sqrt(1 - r * r), math.sin(a) * r); g = W.unit(np.cross(d, at(math.sin(q), 0.2, math.cos(q)))); s_ = np.cross(d, g)
        for j in range(5):
            wd = (30, 60, 74, 56, 26)[j]
            for m in (-1, 1):
                w.part = "leaf"
                w.plate(hold(d * (1040 - 10 * abs(j - 2)) + g * 33 * (j - 2) + s_ * m * wd / 4, 560, 1100), W.unit(-d + s_ * m * 0.35), g, (wd / 2 * 0.92, 21, 30), W.BLUE if j == 2 else FLOOR)


def build(w):
    snake(w)
    floor(w)
    B.first(w, "eye", "tongue", "head", "stretched", "band", "snake", "floor", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(260, -380, 1080).tolist(), "target": at(520, -520, 520).tolist(), "fov": 100},
    "back": {"pos": at(520, 420, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 114},
    "top": {"pos": at(-300, 1080, 260).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "NestFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("BoneSnake", "Mass"), ("TreeFrog", "Charge"), ("Rootvole", "Time"), ("Monitor", "Space"))]
HIVES = []
