"""No, honestly, you go.
"""
import math

import numpy as np

import land
import world as W

KEY = "gofirst"
SEED = 2417
NAME = "Somebody Has to Go First"
DESCRIPTION = "Seven tall towers stand round the core, and a wire runs from the top of each one down to the foot of the next, so that you could go the whole way round without once touching the ground. People are coming down the wires with their legs out in front of them. At the top of every tower there is a platform, and on every platform there are three more being very polite about whose turn it is. Get on to a wire at the top and follow it down."
ORIGIN = {
    "maker": "somebody with a lot of wire and a good view",
    "today": "getting about here is all flying, and nobody has ever had to let go of a platform first",
    "needs": "towers, wires, and one person who will go first",
}
G0 = 456.0
H = W.frame([0.30, 0.64, 0.70], [0.90, -0.42, 0.06])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS                                                # wires, riders, towers
N = 7
HIGH, FOOT = 1010.0, 545.0
FEET = [W.unit(Y * (0.40 * (1 if k % 2 else -1) if k < 6 else 0.0) + X * math.cos(math.tau * k / N) + Z * math.sin(math.tau * k / N)) for k in range(N)]


def frame(k):
    d = FEET[k % N]
    f = FEET[(k + 1) % N]
    f = W.unit(f - d * (f @ d))                                  # toward the next
    return d, f, np.cross(d, f)


def ground(w):
    """Meadows, hedged off from each other."""
    w.part = "core"
    spots = [W.unit(np.array(d)) for d in W.fibonacci(26)]
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, round(math.tau * r / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            near = sorted((-(d @ s), k) for k, s in enumerate(spots))
            edge = near[1][0] - near[0][0] < 0.035
            w.plate(d * (G0 - 14 + (9 if edge else 0)), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / m * 0.94, 9 if not edge else 13, math.tau * r / n * 0.94), B if edge else W.BLUE)
            if (3 * i + 5 * j) % 11 == 0:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def tower(w, k):
    d, f, s = frame(k)
    w.part = "tower"
    wide = lambda h: 74 - 40 * (h - G0) / (HIGH - G0)
    n = 10
    top = HIGH - 46
    for x in (-1, 1):
        for z in (-1, 1):
            for i in range(n):
                h0, h1 = G0 - 16 + (top - G0 + 16) * i / n, G0 - 16 + (top - G0 + 16) * (i + 1) / n
                p, q = d * h0 + (f * x + s * z) * wide(h0), d * h1 + (f * x + s * z) * wide(h1)
                w.plate((p + q) / 2, W.unit(f * x + s * z), q - p, (19, 17, np.linalg.norm(q - p) * 0.96), C)
    for i in range(n):
        h0, h1 = G0 + (top - G0) * i / n, G0 + (top - G0) * (i + 1) / n
        for o, t in ((f, s), (-f, s), (s, f), (-s, f)):
            z = 1 if i % 2 else -1
            p, q = d * h0 + o * wide(h0) + t * z * (wide(h0) - 15), d * h1 + o * wide(h1) - t * z * (wide(h1) - 15)
            w.plate((p + q) / 2, o, q - p, (10, 8, np.linalg.norm(q - p) * 0.86), W.BLUE)
    w.part = "deck"
    for i in range(4):
        for j in range(2):
            w.plate(d * (top + 6) + f * (i - 1.5) * 41 + s * (j - 0.5) * 78, d, s, (39, 10, 75), W.BLUE)
    w.part = "roof"
    for x in (-1, 1):
        for z in (-1, 1):
            w.plate(d * (top + 62) + f * x * 34 + s * z * 62, f, d, (10, 10, 100), C)
    for z in (-1, 1):
        for i in range(3):
            w.plate(d * (top + 126) + s * z * 36 + f * (i - 1) * 44, W.unit(d + s * z * 0.42), s, (42, 9, 78), C if i % 2 else B)
    w.part = "people"
    person(w, d * (top + 11) + f * 56 - s * 26, d, W.unit(s - f * 0.4), (A, B)[k % 2], C, (0.2, 1.5), 0.98)
    person(w, d * (top + 11) + f * 50 + s * 30, d, W.unit(-s - f * 0.3), (B, A)[k % 2], W.BLUE, (1.5, 0.2), 0.98)
    person(w, d * (top + 11) - f * 26 + s * 2, d, f, A, B, (0.4, 0.4), 0.98)


def wire(w, k):
    """Down to the next one's foot, with a sag in it."""
    d, f, s = frame(k)
    e, g, t = frame(k + 1)
    a = d * (HIGH + 58) + f * 40
    b = e * (FOOT + 34) - W.unit(d * -1 + e * (d @ e)) * -96
    n = 34
    f3 = lambda x: a * (1 - x) + b * x + W.unit(a + b) * (330 * x * (1 - x) - 55 * math.sin(math.pi * x))
    w.part = "wire"
    for i in range(n):
        p, q = f3(i / n), f3((i + 1) / n)
        v = q - p
        u = W.unit(np.cross(v, np.cross(p, v)))
        c = np.cross(u, W.unit(v))
        for z in (-1, 1):
            w.plate((p + q) / 2 + c * z * 7, c * z, v, (14, 7, np.linalg.norm(v) * 0.97), A)
    w.part = "post"
    end = f3(1.0)
    foot = W.unit(end) * (G0 - 14)
    for j in range(3):
        w.plate(foot * (1 - (j + 0.5) / 3) + end * (j + 0.5) / 3, f, end - foot, (24, 22, np.linalg.norm(end - foot) / 3 * 0.95), C)
    for i, x in enumerate((0.22, 0.50, 0.80) if k % 2 else (0.36, 0.68)):
        p, v = f3(x), W.unit(f3(x + 0.01) - f3(x - 0.01))
        u = W.unit(W.unit(p) - v * (v @ W.unit(p)))
        c = np.cross(v, u)
        K = 1.25
        P = lambda q, y, h: p + (c * q + v * y + u * h) * K
        w.part = "rider"
        for y in (-10, 10):                                      # the wheels it runs on
            for m in range(6):
                q = math.tau * m / 6
                r = v * math.cos(q) + u * math.sin(q)
                w.plate(P(0, y, 17) + r * 8 * K, r, np.cross(c, r), (9 * K, 5 * K, 8 * K), C)
        hue = B
        for z in (-1, 1):
            w.plate(P(z * 14, 0, -34), c, W.unit(u - c * z * 0.12), (8 * K, 8 * K, 58 * K), hue)
            w.plate(P(z * 10, 52 + (4 * z if i % 2 else 0), -98 + 6 * z), u, W.unit(v + u * 0.28), (12 * K, 11 * K, 66 * K), W.BLUE)
        w.plate(P(0, 1, -52), v, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 1, -40), u, v, (24 * K, 6 * K, 24 * K), C)
        w.plate(P(0, 6, -82), W.unit(v + u * 0.2), W.unit(u - v * 0.2), (28 * K, 16 * K, 36 * K), hue)


def build(w):
    for k in range(N):
        tower(w, k)
        wire(w, k)
    ground(w)
    land.first(w, "rider", "people", "wire", "roof", "deck", "post", "tower", "core")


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




def mid(k, x, up, side):
    d, f, s = frame(k)
    e = FEET[(k + 1) % N]
    p = d * (HIGH + 58) * (1 - x) + e * (FOOT + 34) * x
    return p + W.unit(p) * up + s * side


SHOTS = {
    "whole": look(Y * 1010 + X * 250, Y * 0.0, 98, Z),
    "top": look(mid(1, -0.12, 90, 150), mid(1, 0.35, 10, 0), 90, FEET[1]),
    "rider": look(mid(2, 0.42, 60, 270), mid(2, 0.45, 40, 0), 84, W.unit(FEET[2] + FEET[3])),
    "down": look(mid(3, 0.20, 175, 34), mid(3, 0.80, 0, 0), 92, FEET[3]),
    "under": look(FEET[4] * 510 + frame(4)[1] * 220 + frame(4)[2] * 130, FEET[4] * 900, 92, frame(4)[1] * -1),
    "round": look(W.unit(FEET[5] + FEET[6]) * 1090 + Y * 160, W.unit(FEET[5] + FEET[6]) * 300 - Y * 60, 98, Y),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Balloonmorning", "cytoplasm": ("Leaf", "streams"), "sky": "Blackboard"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Willow", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Hare", "Time", 3), ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
