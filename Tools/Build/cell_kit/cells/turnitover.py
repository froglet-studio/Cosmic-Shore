"""Arches over the core, and under them the same arches made of chain, hanging.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "turnitover"
SEED = 3420
NAME = "Turn It Over and It Will Stand"
DESCRIPTION = "Take a chain by the two ends and let it hang. It does not have to be told what shape to be. Every link pulls on the next one, and nothing pushes. Now suppose that you could freeze it, and turn it over. Every pull would be a push, and every push would go straight down the middle of the stone, and it would stand up by itself for two thousand years. Somebody built a whole church like that. First they hung it from a ceiling, with string and small bags of sand, and then they lay down on the floor underneath with a mirror. The top half here is the church. The bottom half is the string. Fly down through the floor, and see that it is the same all over again."
ORIGIN = {
    "maker": "a chain that only knows how to hang",
    "today": "a church on top, and underneath it the string that thought of it",
    "needs": "a mirror on the floor",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.94, -0.16, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


FOOT, TOP, K = 952.0, 1020.0, 2.15
SIDES = 8


def hang(x):
    """How high the arch is, at x from 0 in the middle to 1 at the foot. It is a chain, the other way up."""
    return 1 - (math.cosh(K * x) - 1) / (math.cosh(K) - 1)


def rib(q, high=TOP, foot=FOOT, m=26, start=0.0):
    """Places along one arch from the middle to the foot, evenly."""
    xs = np.linspace(start, 1, 400)
    o, _ = frame(q)
    P = np.stack([o * foot * x + Y * high * hang(x) for x in xs])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    e = np.linspace(0, d[-1], m + 1)
    return np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)


def between(q0, q1, high, m):
    """An arch from the foot of one rib to the foot of the next."""
    a, b = frame(q0)[0] * FOOT, frame(q1)[0] * FOOT
    xs = np.linspace(-1, 1, 400)
    P = np.stack([(a + b) / 2 * (1 + 0.05 * (1 - x * x)) + (b - a) / 2 * x * 0.93 + Y * high * hang(abs(x)) for x in xs])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    e = np.linspace(0, d[-1], m + 1)
    return np.stack([np.interp(e, d, P[:, i]) for i in range(3)], 1)


def church(w):
    for k in range(SIDES):
        q = math.tau * k / SIDES
        t = frame(q)[1]
        P = rib(q, start=0.075)
        w.part = "rib"
        for i in range(26):
            c, v = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
            w.plate(c, np.cross(v, t), v, (58 + 1.2 * i, 34, np.linalg.norm(v) * 0.97), C if i % 2 else W.BLUE)
        w.part = "arch"
        for high, hue in ((470, B), (330, A)):
            P = between(q, q + math.tau / SIDES, high, 26)
            n = W.unit(frame(q + math.pi / SIDES)[0])
            for i in range(26):
                c, v = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
                w.plate(c - n * (26 if hue == A else 0), n, v, (40, 26, np.linalg.norm(v) * 0.97), hue if i % 6 else W.BLUE)
        w.part = "web"                                            # stone between the ribs, with a window left in it
        R0, R1 = rib(q, start=0.075), rib(q + math.tau / SIDES, start=0.075)
        for i in range(1, 20):
            a, b = (R0[i] + R0[i + 1]) / 2, (R1[i] + R1[i + 1]) / 2
            m = max(1, round((np.linalg.norm(b - a) - 62) / 44))
            for j in range(m):
                s = (j + 0.5) / m
                if 7 < i < 17 and abs(s - 0.5) < 0.27 * math.sin(math.pi * (i - 7) / 10):
                    continue
                f = 0.5 + (s - 0.5) * (1 - 64 / np.linalg.norm(b - a))
                c = a + (b - a) * f
                qq = q + math.tau / SIDES * f
                c = frame(qq)[0] * np.linalg.norm(a - Y * (a @ Y)) + Y * (a @ Y)
                v = R0[i + 1] - R0[i]
                down = frame(qq)[0] * np.linalg.norm(v - Y * (v @ Y)) + Y * (v @ Y)
                tt = frame(qq)[1]
                w.plate(c, np.cross(down, tt), tt, (np.linalg.norm(v) * 0.93, 12, (np.linalg.norm(b - a) - 62) / m * 0.93), (B if i % 3 == 0 else A if i % 3 == 1 else W.BLUE))


def string(w):
    """The same, hanging: chain, and little bags."""
    for k in range(SIDES):
        q = math.tau * k / SIDES
        t = frame(q)[1]
        P = rib(q, m=34) * 1.0
        P = P - 2 * (P @ Y)[:, None] * Y[None]
        w.part = "chain"
        for i in range(34):
            c, v = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
            L = np.linalg.norm(v)
            s = t if i % 2 else W.unit(np.cross(v, t))
            for z in (-1, 1):
                w.plate(c + s * z * 9, s, v, (8, 7, L * 0.93), C if i % 5 else A)
        for high, hue in ((470, B), (330, A)):
            Q = between(q, q + math.tau / SIDES, high, 26)
            Q = Q - 2 * (Q @ Y)[:, None] * Y[None]
            w.part = "chain"
            for i in range(26):
                c, v = (Q[i] + Q[i + 1]) / 2, Q[i + 1] - Q[i]
                w.plate(c, frame(q + math.pi / SIDES)[0], v, (9, 9, np.linalg.norm(v) * 0.93), hue)
            w.part = "bag"
            for i in range(4, 24, 4):
                c = Q[i]
                w.plate(c - Y * 24, t, Y, (5, 5, 40), W.BLUE)
                w.plate(c - Y * 58, t, Y, (25, 25, 27), hue)


def floor_(w):
    """The line that it all turns over on."""
    w.part = "floor"
    n = 128
    for i in range(n):
        o, t = frame(math.tau * i / n)
        for r, wide in ((FOOT + 6, 74), (FOOT + 62, 26)):
            w.plate(o * r, Y, t, (wide, 14, math.tau * r / n * 0.95), W.BLUE if (i // 2) % 2 else B)


def people(w, spots, K=1.35):
    w.part = "people"
    for k, (q, lat, arms) in enumerate(spots):
        p = at(q, G0 + 3, lat)
        person(w, p, W.unit(p), frame(q)[1] * (1 if k % 2 else -1), (B, A, C)[k % 3], (C, B, A)[k % 3], arms, K)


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
    ball(w, 32, 12, lambda lat, q: ((C if lat > 0 else A), 0) if int((abs(lat)) * 10) % 4 == 1 else (W.BLUE, 0))


def build(w):
    people(w, ((0.4, 0.5, (2.8, 0.3)), (0.62, 0.5, (0.3, 0.3)), (2.6, 0.35, (1.5, 1.5)), (4.4, 0.7, (2.6, 2.6))))
    floor_(w)
    church(w)
    string(w)
    core(w)
    land.first(w, "people", "floor", "rib", "arch", "chain", "bag", "web", "core")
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
    "whole": look(eye(0.6, 1150, 180), Y * 60, 108, Y),
    "inside": look(eye(1.1, 640, 80), eye(3.6, 420, 700), 112, Y),
    "church": look(eye(2.1, 860, 760), Y * 260, 104, Y),
    "string": look(eye(3.0, 900, -720), Y * -300, 104, Y),
    "hanging": look(eye(4.3, 560, -330), eye(5.0, 760, -420), 108, Y),
    "through": look(eye(5.5, 700, -160), eye(5.7, 760, 300), 108, Y),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Wrongwayround", "cytoplasm": ("Overthebar", "even"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Llareta", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.9},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SlipperLobster", "Mass", 4), ("Peafowl", "Time", 4), ("Casuarius", "Charge", 2), ("Bison", "Space", 2), ("Hammerhead", "Mass", 2))]
HIVES = []
