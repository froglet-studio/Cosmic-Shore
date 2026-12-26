"""Ninety-eight, ninety-nine.
"""
import math

import numpy as np

import land
import world as W

KEY = "readyornothide"
SEED = 2467
NAME = "Ready or Not"
DESCRIPTION = "Somebody is standing with their face against the biggest tree on the core, counting to a hundred and not cheating very much. Everybody else has hidden. One is behind a lamp post. One is behind a curtain with both feet showing, and one has got into a barrel and put the lid on top of their own head. One is lying behind a very small bush. One has simply put both hands over their eyes. Fly round and find all nine of them before the counting stops."
ORIGIN = {
    "maker": "ten people and a long afternoon",
    "today": "creatures here hide by looking like something else, and they are good at it",
    "needs": "places to hide, and optimism",
}
G0 = 456.0
H = W.frame([0.24, 0.72, 0.65], [0.93, -0.36, 0.06])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
TREE = W.unit(H @ np.array((0.20, 0.10, 0.97)))
S0, F0 = W.tangent_pair(TREE)
PLACE = [W.unit(H @ np.array(d)) for d in ((0.86, 0.10, 0.50), (0.10, 0.90, 0.42), (-0.80, 0.25, 0.55), (0.15, -0.88, 0.45), (0.72, 0.62, -0.32), (-0.52, 0.72, -0.46), (-0.62, -0.66, -0.42), (0.55, -0.66, -0.52), (0.05, 0.08, -0.99))]


def frame(k):
    """(up, toward the one who is counting, right)"""
    d = PLACE[k]
    f = TREE - d * (TREE @ d)
    f = W.unit(f)
    return d, f, np.cross(d, f)


def grass(w):
    w.part = "grass"
    m = 34
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(5, round(math.tau * r / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            stripe = math.floor((math.acos(max(-1, min(1, float(d @ TREE)))) + 0.10 * math.sin(5 * q)) / 0.19) % 2
            w.plate(d * (G0 - 14), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / m * 0.94, 7, math.tau * r / n * 0.94), A if stripe else W.BLUE)
            if (3 * i + 5 * j) % 13 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def pipe(w, line, rad, n, m, hue):
    """A trunk or a post along a line."""
    for j in range(n):
        p, q = line(j / n), line((j + 1) / n)
        v = W.unit(q - p)
        s, f = W.tangent_pair(v)
        r = rad((j + 0.5) / n)
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            g = s * math.cos(a) + f * math.sin(a)
            w.plate((p + q) / 2 + g * r, g, v, (math.tau * r / m * 0.94, 9, np.linalg.norm(q - p) * 0.95), hue(j, i) if callable(hue) else hue)


def ball(w, c, r, hue, squash=1.0, up=None, m=7):
    up = Y if up is None else up
    s, f = W.tangent_pair(up)
    for j in range(m):
        b = math.pi * (j + 0.5) / m
        q = r * math.sin(b)
        n = max(5, round(math.tau * q / 34))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            g = s * math.cos(a) + f * math.sin(a)
            w.plate(c + up * r * squash * math.cos(b) + g * q, W.unit(up * math.cos(b) + g * math.sin(b) * squash), np.cross(up, g), (math.pi * r / m * 0.93, 8, math.tau * q / n * 0.92), hue(j, i) if callable(hue) else hue)


def tree(w):
    """With somebody's face in it."""
    base = TREE * (G0 - 20)
    w.part = "tree"
    pipe(w, lambda t: base + TREE * 330 * t + S0 * 16 * math.sin(3 * t), lambda t: 50 - 16 * t + 34 * max(0, 0.16 - t) * 6, 9, 10, B)
    top = base + TREE * 330
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        g = S0 * math.cos(a) + F0 * math.sin(a)
        pipe(w, lambda t, g=g: top - TREE * 30 + g * (20 + 150 * t) + TREE * 130 * t ** 0.8, lambda t: 15 - 6 * t, 4, 5, B)
        w.part = "leaves"
        ball(w, top + g * 178 + TREE * (120 + 24 * (k % 2)), 84, lambda j, i: A if (i + 2 * j) % 5 else W.BLUE, 0.8, TREE)
        w.part = "tree"
    w.part = "leaves"
    ball(w, top + TREE * 205, 98, lambda j, i: A if (i + 2 * j) % 5 else W.BLUE, 0.8, TREE)
    w.part = "counting"
    person(w, base + TREE * 18 + S0 * 88, TREE, -S0, C, B, (2.1, 2.1), 1.75)


def one(w, c, u, f, hue=C, hat=B, K=1.45, arms=(0.1, 0.1)):
    w.part = "hider"
    person(w, c, u, f, hue, hat, arms, K)


def hiding(w):
    # behind a lamp post, breathing in
    d, f, s = frame(0)
    w.part = "prop"
    c = d * (G0 - 10)
    pipe(w, lambda t: c + d * 270 * t, lambda t: 10 + 10 * max(0, 0.2 - t) * 5, 7, 5, B)
    for i in range(6):
        a = math.tau * i / 6
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(c + d * 300 + g * 27, W.unit(g - d * 0.2), d, (24, 7, 48), A)
        w.plate(c + d * 336 + g * 17, W.unit(d + g * 0.6), np.cross(d, g), (30, 7, 22), B)
    one(w, c - f * 42, d, f)
    # behind a curtain
    d, f, s = frame(1)
    w.part = "prop"
    c = d * (G0 - 10)
    for z in (-1, 1):
        pipe(w, lambda t, z=z: c + s * z * 140 + d * 250 * t, lambda t: 9, 5, 5, B)
    w.plate(c + d * 254, d, s, (17, 15, 300), B)
    for i in range(17):
        z = 1 if i % 2 else -1
        for j in range(3):
            push = 34 * math.exp(-((i - 8) / 2.6) ** 2) * (1 if j < 2 else 0.4)
            w.plate(c + s * (i - 8) * 15 + f * (push + 3 * z) + d * (74 + 66 * j), W.unit(f + s * 0.5 * z), d, (17, 7, 63), W.BLUE if i % 4 else C)
    w.part = "hider"
    for z in (-1, 1):
        w.plate(c + s * z * 17 + f * 34 + d * 9, d, f, (22, 16, 52), C)
    # in a barrel
    d, f, s = frame(2)
    w.part = "prop"
    c = d * (G0 - 10)
    pipe(w, lambda t: c + d * 132 * t, lambda t: 52 + 15 * math.sin(math.pi * t), 6, 13, lambda j, i: B if j in (1, 4) else W.BLUE)
    w.part = "hider"
    w.plate(c + d * 148, f, d, (32, 32, 30), W.BLUE)
    for z in (-1, 1):
        w.plate(c + d * 154 + f * 18 + s * z * 8, f, d, (7, 6, 10), A)
    w.part = "prop"
    for i in range(5):
        x = (i - 2) * 25
        w.plate(c + d * (170 + 0.16 * x) + s * x, W.unit(d - s * 0.16), f, (23, 9, 2 * math.sqrt(66 ** 2 - x * x)), B)
    # flat out behind a small bush
    d, f, s = frame(3)
    w.part = "prop"
    c = d * (G0 - 4)
    ball(w, c + d * 24, 38, A, 0.9, d, 5)
    w.part = "hider"
    p = c - f * 62
    w.plate(p + d * 16, d, s, (34, 24, 58), C)
    w.plate(p + d * 17 + s * 48, d, s, (27, 27, 27), W.BLUE)
    w.plate(p + d * 17 + s * 70, s, d, (34, 11, 34), B)
    for z in (-1, 1):
        w.plate(p + d * 13 - s * 64 + f * z * 11, d, s, (17, 17, 66), W.BLUE)
        w.plate(p + d * 12 + s * 62 + f * z * 30, d, s, (12, 12, 56), C)
    # hands over the eyes, and out in the open
    d, f, s = frame(4)
    one(w, d * (G0 - 8), d, f, K=1.8, arms=(2.55, 2.55))
    # up a ladder, inside a tall hat
    d, f, s = frame(5)
    w.part = "prop"
    c = d * (G0 - 10)
    pipe(w, lambda t: c + d * (34 + 210 * t), lambda t: 58 - 4 * math.sin(math.pi * t), 6, 13, lambda j, i: C if j == 0 else B)
    for i in range(20):
        a = math.tau * i / 20
        g = s * math.cos(a) + f * math.sin(a)
        w.plate(c + d * 30 + g * 88, W.unit(d + g * 0.12), np.cross(d, g), (44, 9, 26), B)
    w.part = "hider"
    for z in (-1, 1):
        w.plate(c + d * 12 + s * z * 16 + f * 4, f, d, (17, 17, 26), W.BLUE)
        w.plate(c + d * 4 + s * z * 16 + f * 22, d, f, (20, 12, 36), C)
    # in a row of statues
    d, f, s = frame(6)
    c = d * (G0 - 10)
    for i in range(5):
        p = c + s * (i - 2) * 92
        u = W.unit(p)
        w.part = "prop"
        w.plate(p + u * 14, u, f, (62, 26, 62), B)
        if i == 3:
            one(w, p + u * 27, u, f, C, A, 1.45, (0.5, 2.0))
        else:
            w.part = "prop"
            q = p + u * 27
            g = np.cross(u, f)
            for h, a, b, t in ((29, 35, 22, 55), (80, 44, 25, 42), (118, 26, 26, 26)):
                w.plate(q + u * h, f, u, (a, b, t), W.BLUE)
            w.plate(q + u * 92 - g * 34 + f * 14, g, W.unit(f - u * 0.3), (13, 13, 46), W.BLUE)
            w.plate(q + u * 116 + g * 34, g, u, (13, 13, 50), W.BLUE)
    # under a table with the cloth too short
    d, f, s = frame(7)
    w.part = "prop"
    c = d * (G0 - 10)
    for i in range(5):
        w.plate(c + d * 124 + s * (i - 2) * 44, d, f, (42, 9, 150), C if i % 2 else W.BLUE)
    for z in (-1, 1):
        for i in range(5):
            w.plate(c + d * 98 + s * (i - 2) * 44 + f * z * 79, f * z, d, (42, 7, 42), C if i % 2 else W.BLUE)
        for y in (-1, 1):
            w.plate(c + d * 58 + s * z * 98 + f * y * 62, s, d, (15, 15, 116), B)
    w.part = "hider"
    w.plate(c + d * 30 + s * 10, d, s, (36, 27, 62), C)
    w.plate(c + d * 34 + s * 58, s, d, (27, 25, 27), W.BLUE)
    for z in (-1, 1):
        w.plate(c + d * 14 + s * 46 + f * z * 20, d, s, (13, 13, 46), C)
        w.plate(c + d * 14 - s * 40 + f * z * 13, d, s, (17, 17, 48), W.BLUE)
    # and right round the back, much too good a place, fast asleep on a bench
    d, f, s = frame(8)
    w.part = "prop"
    c = d * (G0 - 10)
    for i in range(3):
        w.plate(c + d * 46 + f * (i - 1) * 24, d, s, (21, 9, 260), B)
        w.plate(c + d * (72 + 25 * i) - f * 44, f, s, (21, 9, 260), B)
    for z in (-1, 1):
        w.plate(c + d * 21 + s * z * 106, s, f, (40, 13, 74), W.BLUE)
    w.part = "hider"
    w.plate(c + d * 68, d, s, (38, 25, 66), C)
    w.plate(c + d * 68 + s * 56, s, d, (28, 26, 28), W.BLUE)
    w.plate(c + d * 88 + s * 60, d, s, (32, 9, 36), B)
    for z in (-1, 1):
        w.plate(c + d * 64 - s * 70 + f * z * 11, d, s, (17, 17, 70), W.BLUE)


def numbers(w):
    """The counting: rings going out over everybody's heads."""
    w.part = "count"
    for k in range(7):
        a = 0.40 + 0.36 * k
        r = (G0 + 300 + 30 * k)
        n = max(12, round(math.tau * r * math.sin(a) / 62))
        for i in range(n):
            if i % 4 == 3:
                continue
            q = math.tau * (i + 0.4 * k) / n
            g = S0 * math.cos(q) + F0 * math.sin(q)
            p = TREE * math.cos(a) + g * math.sin(a)
            w.plate(p * r, W.unit(p + (g * math.cos(a) - TREE * math.sin(a)) * 0.8), np.cross(TREE, g), (22 - k, 7, math.tau * r * math.sin(a) / n * 0.93), (C, W.BLUE)[k % 2])


def hedges(w):
    w.part = "bush"
    rng = np.random.default_rng(SEED)
    done = []
    for d in W.fibonacci(90):
        d = W.unit(H @ np.array(d))
        if d @ TREE > 0.86 or any(d @ p > 0.93 for p in PLACE) or any(d @ e > 0.955 for e in done):
            continue
        done.append(d)
        r = rng.uniform(38, 74)
        ball(w, d * (G0 + r * 0.45), r, A if len(done) % 2 else B, 0.85, d, 5)


def build(w):
    hiding(w)
    tree(w)
    hedges(w)
    numbers(w)
    grass(w)
    land.first(w, "hider", "counting", "prop", "tree", "leaves", "bush", "count", "grass")


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def near(k, out, up, side, aim=80, fov=84):
    d, f, s = frame(k)
    return look(d * (G0 + up) + f * out + s * side, d * (G0 + aim), fov, d)


SHOTS = {
    "whole": look(TREE * 640 + S0 * 720 + F0 * 330, TREE * 220, 94, TREE),
    "counting": look(TREE * (G0 + 170) + S0 * 330 + F0 * 210, TREE * (G0 + 150), 88, TREE),
    "post": near(0, 330, 150, 130, 140),
    "curtain": near(1, 330, 130, -80, 120),
    "barrel": near(2, 280, 190, 110, 100),
    "statues": near(6, 340, 150, 40, 70),
}
PARTS = {"nucleus": "Rootball", "membrane": "Pawprints", "cytoplasm": ("Key", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Willow", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 3), ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
