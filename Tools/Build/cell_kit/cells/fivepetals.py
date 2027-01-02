"""The way Venus goes round us in eight years, drawn with one line that never lifts.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "fivepetals"
SEED = 3260
NAME = "She Comes Back on the Same Day"
DESCRIPTION = "If you stay where you are, and look at Venus every evening, and put down a dot, then for most of the year she goes one way, and then she stops, and thinks about it, and goes back. She is not lost. She is going round something else, and so are you. Keep putting down dots for eight years, which is long enough for most people to give up, and the dots have made a flower with five petals, and she is back where she started to within a day. It was done with sticks and a flat roof by somebody whose name we do not have, on a wet piece of clay. Follow the line. Each time it comes in close it makes a loop, and there are five of them, and then it is the first one again."
ORIGIN = {
    "maker": "two roads round one sun, thirteen times to eight",
    "today": "eight years of it, all still up there",
    "needs": "somebody who will look every evening",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.31], [0.94, -0.15, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)

FAR, NEAR = 1062.0, 0.723


def path(f):
    """Where she is, seen from here, a part f of the way through the eight years."""
    a, b = math.tau * 8 * f, math.tau * 13 * f
    x, y = math.cos(a) + NEAR * math.cos(b), math.sin(a) + NEAR * math.sin(b)
    r = math.hypot(x, y)                                          # 0.277 at the nearest and 1.723 at the farthest
    q = math.atan2(y, x)
    out = 520 + (FAR - 520) * ((r - 0.277) / 1.446) ** 0.8
    lift = 215 * math.sin(math.tau * 5 * f + 0.6) * (0.35 + 0.65 * (out - 540) / (FAR - 540)) * 0.9 + 150 * math.sin(math.tau * f)
    o = X * math.cos(q) + Z * math.sin(q)
    p = o * out + Y * lift
    return p * min(1.0, 1085 / np.linalg.norm(p))


def road(w):
    fs = np.linspace(0, 1, 3001)
    P = np.array([path(f) for f in fs])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = round(d[-1] / 46)
    e = np.linspace(0, d[-1], n + 1)
    Q = np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)
    F = np.interp(e, d, fs)
    for i in range(n):
        c, v = (Q[i] + Q[i + 1]) / 2, Q[i + 1] - Q[i]
        L = np.linalg.norm(v)
        u = Y - W.unit(v) * (Y @ W.unit(v))
        u = W.unit(u)
        s = W.unit(np.cross(u, v))
        hue = (A, B, C, A, B)[int(F[i] * 5 + 0.5) % 5]            # one colour to a petal, from one loop to the next
        near = np.linalg.norm(c) < 700                            # when she is close she is bright, and going backwards
        for z in (-1, 0, 1):
            w.part = "line" if z == 0 else "edge"
            w.plate(c + s * z * 25, u, v, (38 if z == 0 else 9, 15, L * 0.98), W.BLUE if z or near and i % 2 else hue)
        if i % 9 == 0:                                            # one dot for every tenth evening
            w.part = "dot"
            for g in range(6):
                q = math.tau * g / 6
                o = s * math.cos(q) + W.unit(v) * math.sin(q)
                w.plate(c + u * 22 + o * 11, u + o, np.cross(u, o), (11, 6, 11), C)


def venus(w):
    f = 0.0
    c = path(0.043)
    w.part = "venus"
    for d in W.fibonacci(90):
        d = np.asarray(d, float)
        w.plate(c + d * 62, d, W.tangent_pair(d)[0], (25, 11, 25), C if abs(d @ Y + 0.3 * math.sin(4 * math.atan2(d @ X, d @ Z))) < 0.3 else W.BLUE)


def roof(w):
    """A flat roof with a wall round it, sticks to look along, and the one with the clay."""
    u = Y
    s, f = X, Z
    P = lambda x, y, z: Y * (G0 + 8) + X * x + Z * y + Y * z
    w.part = "roof"
    for a in range(-2, 3):
        for b in range(-2, 3):
            w.plate(P(a * 52, b * 52, 62), Y, X, (49, 9, 49), W.BLUE if (a + b) % 2 else B)
    for k in range(4):
        o, t = frame(k * math.pi / 2)
        for a in range(-2, 3):
            w.plate(P(0, 0, 32) + o * 131 + t * a * 52, o, Y, (49, 9, 52), W.BLUE)
            if a % 2 == 0:
                w.plate(P(0, 0, 80) + o * 131 + t * a * 52, o, Y, (30, 9, 26), C)
    w.part = "stick"
    v = W.unit(path(0.043) - P(0, 0, 130))
    for z in (0, 1, 2):
        q = math.tau * z / 3
        o, t = frame(q)
        w.plate(P(0, 0, 100) + o * 17, t, Y - o * 0.3, (6, 6, 72), W.BLUE)
    for g in range(4):
        w.plate(P(0, 0, 140) + v * (46 * g - 60), W.tangent_pair(v)[0], v, (10, 10, 44), C if g % 2 else A)
    w.part = "people"
    person(w, P(0, 0, 66) - W.unit(v - Y * (v @ Y)) * 84, Y, v, B, C, (1.6, 1.6), 0.9)
    person(w, P(86, -84, 66), Y, Z - X, A, B, (1.2, 1.4), 0.9)
    w.part = "clay"
    w.plate(P(86, -84, 66) + W.unit(Z - X) * 32 + Y * 52, Y - W.unit(Z - X) * 0.5, X + Z, (32, 8, 40), C)
    w.part = "people"
    for k in range(5):                                            # their children, and theirs, who carried on
        o, t = frame(0.6 + 1.25 * k)
        d = W.unit(Y * 0.62 + o)
        person(w, d * (G0 + 3), d, Y, (C, A, B)[k % 3], (B, C, A)[k % 3], ((2.7, 0.3), (1.3, 1.3))[k % 2], 1.2)




def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    """Our own world, with its middle marked and the twelve parts of the sky."""
    ball(w, 34, 12, lambda lat, q: (A, 0) if abs(lat) < 0.1 and int(q / math.tau * 24) % 2 else (W.BLUE, 0))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    roof(w)
    venus(w)
    road(w)
    core(w)
    air.fill(w, "flower", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "people", "clay", "stick", "roof", "venus", "line", "edge", "dot", "core")
    beds(w, G0 - 4)
    room.open_starts(w)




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




SHOTS = {
    "whole": look(Y * 1080 + X * 330, X * 30, 108, X * -1),
    "side": look(eye(1.0, 900, 560), eye(1.0, 200, 30), 108, Y),
    "loop": look(eye(0.35, 880, 330), eye(math.pi / 5 + 0.1, 620, 30), 100, Y),
    "roof": look(Y * 800 + X * 330 - Z * 180, Y * 560 + Z * 20, 92, Y),
    "along": look(path(0.255) + Y * 62, path(0.268), 104, Y),
    "under": look(eye(4.1, 520, -780), eye(4.1, 330, 0), 108, Y),
}
PARTS = {"nucleus": "Satellites", "membrane": "Planets", "cytoplasm": ("Petal", "even"), "sky": "Blackboard"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SolomonsSeal", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Time", 4), ("Colinus", "Charge", 4), ("Owl", "Space", 2), ("Hedgehog", "Mass", 2), ("Lemur", "Mass", 3))]
HIVES = []
