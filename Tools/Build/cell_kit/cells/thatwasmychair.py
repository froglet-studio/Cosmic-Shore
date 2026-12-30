"""It was only a game.
"""
import math

import numpy as np

import land
import world as W

KEY = "thatwasmychair"
SEED = 2447
NAME = "That Was My Chair"
DESCRIPTION = "A dance floor goes out from the core like a brim, with a ring of chairs on it and one more person than there are chairs. The music has just stopped. Most of them have got one, two of them have got the same one, and somebody is sitting on the floor where a chair used to be. Turn over and look at the other side of the floor, where there is another ring and another party, and the music has not stopped yet and they are all still running. Lamps hang over both. Fly round between the chairs and the runners."
ORIGIN = {
    "maker": "somebody's birthday",
    "today": "there is always enough of everything here, and it all grows back",
    "needs": "chairs, all but one",
}
G0 = 456.0
H = W.frame([0.80, 0.24, 0.54], [-0.20, 0.96, -0.12])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 13                                                           # chairs, and there are N + 1 of them
RING, RUN = 760.0, 925.0


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


def floor(w):
    """Boards laid round, with a line where you have to stay outside."""
    w.part = "floor"
    rows = 10
    for j in range(rows):
        r = 508 + (1080 - 508) * (j + 0.5) / rows
        n = round(math.tau * r / 82)
        for i in range(n):
            p, g, f = at(math.tau * (i + 0.5 * (j % 2)) / n, r)
            w.plate(p, Y, f, (572 / rows * 0.95, 12, math.tau * r / n * 0.96), B if j == 6 else W.BLUE)
            if j == 9 and i % 5 == 2:
                w.sow(p + Y * 7, Y, W.BED)
                w.sow(p - Y * 7, -Y, W.LEDGE)
    w.part = "edge"
    for i in range(96):
        p, g, f = at(math.tau * (i + 0.5) / 96, 1086)
        w.plate(p, g, f, (34, 9, math.tau * 1086 / 96 * 0.95), (A, B, C)[i % 3])


def chair(w, c, u, f, hue, K):
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    for a in (-1, 1):
        for b in (-1, 1):
            w.plate(P(a * 22, b * 20, 20), s * a, u, (8 * K, 8 * K, 38 * K), hue)
        w.plate(P(a * 22, -24, 72), s * a, u, (8 * K, 8 * K, 54 * K), hue)
    w.plate(P(0, 0, 43), u, f, (52 * K, 7 * K, 50 * K), hue)
    for j in range(3):
        w.plate(P(0, -24, 58 + 17 * j), f, s, (10 * K, 6 * K, 34 * K), hue)


def seated(w, c, u, f, hue, hat, K, low=0.0):
    """On something, with both feet on the ground."""
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * (h - low)) * K
    for z in (-1, 1):
        w.plate(P(z * 8, 14, 53), u, f, (12 * K, 12 * K, 44 * K), W.BLUE)
        if not low:
            w.plate(P(z * 8, 38, 26), f, u, (11 * K, 11 * K, 46 * K), W.BLUE)
        else:
            w.plate(P(z * 10, 55, 53), u, W.unit(f + s * z * 0.3), (11 * K, 11 * K, 40 * K), W.BLUE)
        w.plate(P(z * 19, 8, 76), s, W.unit(f - u * 0.9), (8 * K, 8 * K, 36 * K), hue)
    w.plate(P(0, -7, 78), f, u, (30 * K, 17 * K, 38 * K), hue)
    w.plate(P(0, -5, 107), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    for j in range(3):                                           # a paper hat
        w.plate(P(0, -5, 121 + 10 * j), f, u, ((22 - 7 * j) * K, (20 - 6 * j) * K, 9 * K), hat)


def runner(w, c, u, f, hue, hat, K, step):
    s = np.cross(u, f)
    v = W.unit(u + f * 0.38)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    for z in (-1, 1):
        k = z * step
        w.plate(P(z * 7, 15 * k, 40), s, W.unit(u - f * k * 0.75), (12 * K, 12 * K, 34 * K), W.BLUE)
        w.plate(P(z * 7, 20 * k - 12, 15 + 7 * (k < 0)), s, W.unit(u + f * (0.35 if k > 0 else 1.3)), (11 * K, 11 * K, 30 * K), W.BLUE)
        w.plate(P(z * 19, 17 - 13 * k, 74), s, W.unit(f * -k - u * 0.4), (8 * K, 8 * K, 36 * K), hue)
    w.plate(P(0, 7, 74), np.cross(s, v), v, (29 * K, 17 * K, 36 * K), hue)
    w.plate(P(0, 18, 102), np.cross(s, v), v, (18 * K, 18 * K, 18 * K), W.BLUE)
    for j in range(3):
        w.plate(P(0, 21 + 2 * j, 116 + 10 * j), np.cross(s, v), v, ((22 - 7 * j) * K, (20 - 6 * j) * K, 9 * K), hat)


def party(w):
    K = 1.95
    for up in (1, -1):
        u = Y * up
        for i in range(N):
            e = math.tau * i / N
            p, g, f = at(e, RING, 7 * up)
            w.part = "chair"
            if up > 0 and i == 5:                                # gone over
                chair(w, p + u * 34 - g * 30, W.unit(g * 0.9 + u * 0.25), W.unit(u - g * 0.28), B, K)
                w.part = "people"
                seated(w, p + g * 44, u, g, A, C, K, 44)
                continue
            chair(w, p, u, g, B, K)
            if up > 0:
                w.part = "people"
                hue, hat = (A, C)[i % 2], (C, A)[i % 2]
                if i == 6:                                       # both of these
                    seated(w, p - f * 31, u, W.unit(g - f * 0.25), A, C, K)
                    seated(w, p + f * 32, u, W.unit(g + f * 0.25), C, A, K)
                    continue
                seated(w, p, u, g, hue, hat, K)
        w.part = "people"
        if up < 0:
            for i in range(N + 1):                               # still going
                e = math.tau * (i + 0.4) / (N + 1)
                p, g, f = at(e, RUN, 7 * up)
                runner(w, p, u, f, (A, C)[i % 2], (C, A)[i % 2], K, 1 if i % 2 else -1)
        else:
            p, g, f = at(math.tau * 9.5 / N, RUN + 20, 7)        # and one too late
            runner(w, p, u, W.unit(-g + f * 0.4), C, A, K, 1)


def lamps(w):
    """Paper ones, in two rings, on their strings."""
    for up in (1, -1):
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            r, h = 700, 425 + 40 * (i % 2)
            c, g, f = at(e, r, h * up)
            hue = W.TEAMS[i % 3]
            w.part = "lamp"
            for j in range(7):
                b = math.pi * (j + 0.5) / 7 - math.pi / 2
                q = 46 * math.cos(b)
                n = max(5, round(math.tau * q / 24))
                for k in range(n):
                    a = math.tau * k / n
                    d = g * math.cos(a) + f * math.sin(a)
                    w.plate(c + d * q + Y * 40 * math.sin(b), W.unit(d * math.cos(b) + Y * math.sin(b)), np.cross(Y, d), (15, 6, math.tau * q / n * 0.90), hue if j % 2 == 0 else W.BLUE)
            w.part = "string"
            e2 = math.tau * (i + 1.5) / 12
            top0, top1 = at(e, r, h * up + 62 * up)[0], at(e2, r, (425 + 40 * ((i + 1) % 2)) * up + 62 * up)[0]
            m = 9
            fn = lambda x: top0 * (1 - x) + top1 * x + at((e + e2) / 2, 1.0)[0] * 48 * math.sin(math.pi * x) + Y * up * 30 * math.sin(math.pi * x)
            for k in range(m):
                p0, p1 = fn(k / m), fn((k + 1) / m)
                w.plate((p0 + p1) / 2, Y, p1 - p0, (8, 7, np.linalg.norm(p1 - p0) * 0.95), W.BLUE)


def cake(w):
    """The core, iced."""
    w.part = "core"
    m = 30
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(6, 12 * max(1, round(math.tau * r / 56 / 12)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            drip = 0.62 + 0.20 * math.cos(12 * q) - abs(lat)
            hue = C if drip < 0 else W.BLUE
            w.plate(d * (G0 - 14 + (7 if hue == C else 0)), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / m * 0.94, 9, math.tau * r / n * 0.94), hue)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "candle"
    for up in (1, -1):
        for i in range(7):
            a = math.tau * i / 6
            d = W.unit(Y * up + (X * math.cos(a) + Z * math.sin(a)) * (0.34 if i < 6 else 0))
            s, f = W.tangent_pair(Y * up)
            c = d * (G0 - 6)
            for j in range(5):
                w.plate(c + Y * up * (14 + 27 * j), s, Y * up, (19, 19, 25), A if j % 2 else W.BLUE)
            for j in range(3):
                w.plate(c + Y * up * (150 + 13 * j), s, Y * up, (15 - 4 * j, 15 - 4 * j, 12), C)


def build(w):
    party(w)
    cake(w)
    lamps(w)
    floor(w)
    land.first(w, "people", "chair", "candle", "lamp", "core", "string", "edge", "floor")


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
    "whole": look(Y * 760 + at(1.0, 760)[0], at(1.0, 120)[0], 94, Y),
    "stopped": look(at(math.tau * 5.5 / N - 0.10, 1070, 300)[0], at(math.tau * 5.5 / N, 740, 60)[0], 86, Y),
    "running": look(at(2.0, 1060, -190)[0], at(2.7, 860, -80)[0], 92, -Y),
    "round": look(at(4.0, 840, 95)[0], at(4.6, 850, 70)[0], 94, Y),
    "late": look(at(math.tau * 9.5 / N + 0.32, 1010, 170)[0], at(math.tau * 9.5 / N, 850, 60)[0], 88, Y),
    "lamps": look(at(5.4, 540, 600)[0], at(6.0, 780, 200)[0], 92, Y),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Chesswar", "cytoplasm": ("Twouponeacross", "streams"), "sky": "Backbackhesaid"}
FLORA = [
    {"species": "Rose", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
