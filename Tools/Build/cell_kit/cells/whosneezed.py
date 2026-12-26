"""Bless you.
"""
import math

import numpy as np

import land
import world as W

KEY = "whosneezed"
SEED = 2341
NAME = "Who Was That"
DESCRIPTION = "The core is a mountain covered in snow, and there were signs up asking everybody to be quiet. Somebody has sneezed on the summit. The rings of it are still going out, and all the way round the mountain the snow has let go and is coming down in one enormous rolling cloud. The skiers in front of it are doing very well. The trees are not. Fly round just ahead of it, and look up at the person with the handkerchief."
ORIGIN = {
    "maker": "a little pepper, probably",
    "today": "snow lies here and there, and it has always stayed where it was put",
    "needs": "a steep mountain, a deep winter, and one loud noise",
}
G0 = 456.0
H = W.frame([0.22, 0.90, 0.38], [0.94, -0.10, -0.32])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is the summit
A, B, C = W.TEAMS                                                # trees and tracks, the snow that is moving, people


def down(a, q):
    """The direction a down from the summit, q round it."""
    return Y * math.cos(a) + (X * math.cos(q) + Z * math.sin(q)) * math.sin(a)


def high(a, q):
    ridge = 0.5 + 0.5 * math.cos(6 * q + 1.1 * math.sin(3 * a))
    top = 400 * max(0.0, 1 - a / 1.25) ** 1.35
    return G0 + top + 46 * ridge * math.sin(min(math.pi, a * 1.9)) * (a < 1.65) + 14 * math.sin(4 * q) * math.sin(3 * a) ** 2


def on(a, q, h=0.0):
    """(place, up off the slope, straight down it, across it)"""
    f = lambda i, j: down(i, j) * high(i, j)
    c = f(a, q)
    v, s = f(a + 0.02, q) - f(a - 0.02, q), f(a, q + 0.02) - f(a, q - 0.02)
    u = W.unit(np.cross(v, s))
    u = u if u @ c > 0 else -u
    v = W.unit(v)
    return c + u * h, u, v, np.cross(u, v)


def front(q):
    """How far down it has got."""
    return 1.02 + 0.10 * math.sin(3 * q + 0.6) + 0.05 * math.sin(7 * q)


def mountain(w):
    w.part = "snow"
    m = 42
    for j in range(m):
        a = math.pi * (j + 0.5) / m
        r = G0 * math.sin(a)
        n = max(5, round(math.tau * r / 54))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            c, u, v, s = on(a, q)
            step = np.linalg.norm(on(a + math.pi / m / 2, q)[0] - on(a - math.pi / m / 2, q)[0])
            w.plate(c - u * 6, u, s, (step * 0.93, 9, math.tau * np.linalg.norm(c) * math.sin(a) / n * 0.93), W.BLUE)
            if a > 1.25 and (3 * i + 5 * j) % 9 == 0:
                w.sow(c, u, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def billows(w):
    """Great balls of it, all joined together, biggest in front."""
    balls = []
    n = 30
    for i in range(n):
        q = math.tau * i / n
        r = 66 + 12 * math.sin(i * 2.3)
        balls.append((on(front(q), q, 34)[0], r))
        balls.append((on(front(q + 0.1) - 0.13, q + 0.1, 66)[0], r * 0.92))
    for i in range(20):
        q = math.tau * (i + 0.3) / 20
        balls.append((on(front(q) - 0.29, q, 48)[0], 52 + 9 * math.sin(i * 1.7)))
    w.part = "billow"
    for k, (c, r) in enumerate(balls):
        up = W.unit(c)
        s, f = W.tangent_pair(up)
        near = [(d, t) for i, (d, t) in enumerate(balls) if i != k and np.linalg.norm(d - c) < r + t]
        m = 8
        for j in range(m):
            b = math.pi * (j + 0.5) / m
            n = max(4, round(math.tau * r * math.sin(b) / 31))
            for i in range(n):
                t = math.tau * (i + 0.5 * (j % 2)) / n
                g = up * math.cos(b) + (s * math.cos(t) + f * math.sin(t)) * math.sin(b)
                p = c + g * r
                if any(np.linalg.norm(p - d) < t2 + 5 for d, t2 in near):
                    continue
                e = W.unit(p)
                a = math.acos(max(-1, min(1, float(e @ Y))))
                if np.linalg.norm(p) < high(a, math.atan2(e @ Z, e @ X)) + 6:
                    continue
                w.plate(p, g, np.cross(up, g), (math.pi * r / m * 0.95, 8, math.tau * r * math.sin(b) / n * 0.93), B if j in (2, 3, 4, 5) else W.BLUE)
    w.part = "spray"
    rng = np.random.default_rng(SEED)
    for i in range(210):
        q = math.tau * i / 210
        c, u, v, s = on(front(q) + rng.uniform(0.0, 0.16), q, rng.uniform(70, 170))
        t = W.unit(v * rng.uniform(0.4, 1) + u * rng.uniform(0.1, 0.9) + s * rng.uniform(-0.5, 0.5))
        w.plate(c, W.unit(np.cross(t, s)), t, (8, 6, 27), W.BLUE if i % 3 else B)


def pine(w, a, q, tall, lean=0.0):
    c, u, v, s = on(a, q, -4)
    d = W.unit(W.unit(c) + v * lean)
    e1, e2 = W.tangent_pair(d)
    w.part = "pine"
    w.plate(c + d * tall * 0.12, e1, d, (10, 10, tall * 0.24), W.BLUE)
    for j in range(4):
        r = tall * 0.30 * (1 - j / 4.6)
        n = 6 - j // 2
        for i in range(n):
            t = math.tau * (i + 0.5 * (j % 2)) / n
            g = e1 * math.cos(t) + e2 * math.sin(t)
            w.plate(c + d * tall * (0.30 + 0.20 * j) + g * r * 0.55, W.unit(g + d * 0.45), W.unit(d - g * 0.45), (math.tau * r * 0.55 / n * 0.80, 11, tall * 0.19), A)


def forest(w):
    rng = np.random.default_rng(7)
    done = []
    for i in range(400):
        if len(done) >= 74:
            break
        q, a = rng.uniform(0, math.tau), rng.uniform(1.18, 2.1)
        d = down(a, q)
        if a < front(q) + 0.17 or any(d @ e > 0.982 for e in done) or any(abs(math.remainder(q - s, math.tau)) < 0.15 and a < 1.7 for s in SKIERS):
            continue
        done.append(d)
        near = a - front(q)
        pine(w, a, q, rng.uniform(80, 122), 0.55 if near < 0.27 else 0.0)


SKIERS = tuple(math.tau * i / 8 + 0.12 * math.sin(3 * i) for i in range(8))


def skiers(w):
    """In order of how sorry they are."""
    for k, q0 in enumerate(SKIERS):
        def line(a):
            return q0 + 0.055 * math.sin(22 * a + k)
        a1 = front(q0) + 0.30 + 0.07 * (k % 3)
        w.part = "track"
        for i in range(13):
            a = a1 - 0.028 * (i + 1.4)
            p0, p1 = on(a - 0.013, line(a - 0.013), 4)[0], on(a + 0.013, line(a + 0.013), 4)[0]
            c, u, v, s = on(a, line(a), 4)
            t = W.unit(p1 - p0)
            for x in (-1, 1):
                w.plate(c + np.cross(u, t) * x * 9, u, t, (10, 7, np.linalg.norm(p1 - p0) * 0.92), A)
        c, u, v, s = on(a1, line(a1), 5)
        t = W.unit(on(a1 + 0.01, line(a1 + 0.01))[0] - on(a1 - 0.01, line(a1 - 0.01))[0])
        s = np.cross(u, t)
        K = 1.35
        w.part = "skier"
        for x in (-1, 1):
            w.plate(c + s * x * 13 + u * 3, u, W.unit(t + u * 0.05), (9, 5, 112), C)
        P = lambda i, j, h: c + (s * i + t * j + u * h) * K
        w.plate(P(0, -3, 17), W.unit(t + u * 0.5), W.unit(u - t * 0.4), (22 * K, 14 * K, 28 * K), W.BLUE)
        w.plate(P(0, 4, 43), W.unit(t - u * 0.5), W.unit(u + t * 0.6), (26 * K, 16 * K, 32 * K), C)
        w.plate(P(0, 19, 64), t, u, (17 * K, 17 * K, 16 * K), W.BLUE)
        w.plate(P(0, 19, 77), u, t, (12 * K, 9 * K, 14 * K), C)
        for x in (-1, 1):
            w.plate(P(x * 21, 0, 42), s, W.unit(-t + u * 0.25), (6 * K, 6 * K, 34 * K), C)
            w.plate(P(x * 25, -36, 38), s, W.unit(-t + u * 0.3), (4 * K, 4 * K, 60 * K), A)
        for i in range(4):                                       # a scarf
            w.plate(P(5, -4 - 15 * i, 58 + 3 * math.sin(2 * i + k)), W.unit(u + t * 0.2 * math.cos(2 * i)), -t, (9 * K, 4 * K, 14 * K), B)


def culprit(w):
    w.part = "culprit"
    top = Y * (high(0.001, 0) - 4)
    f = W.unit(X + Z * 0.3)
    s = np.cross(Y, f)
    K = 1.5
    person(w, top, Y, f, C, A, (1.9, 1.9), K)
    w.plate(top + (Y * 76 + f * 27) * K, f, s, (22 * K, 4 * K, 26 * K), W.BLUE)
    w.part = "noise"
    m = top + Y * 118
    for k in range(5):
        r = 80 + 52 * k
        n = 12 + 6 * k
        for i in range(n):
            t = math.tau * (i + 0.5) / n
            g = f * math.cos(t) + s * math.sin(t)
            if k and i % 6 == 5:
                continue
            w.plate(m + g * r - Y * (0.0016 * r * r), W.unit(g + Y * 0.3), np.cross(Y, g), (13 - k, 6, math.tau * r / n * 0.72), C)
    w.part = "sign"                                              # there were signs
    for i, (a, q) in enumerate(((0.52, 0.3), (0.60, 2.5), (0.56, 4.5), (1.72, 1.2), (1.8, 3.9))):
        c, u, v, t = on(a, q, -3)
        d = W.unit(c)
        o = W.unit(v - d * (v @ d))
        t = np.cross(d, o)
        w.plate(c + d * 34, o, d, (8, 8, 68), W.BLUE)
        w.plate(c + d * 88, o, t, (52, 7, 84), C)
        w.plate(c + d * 88 + o * 7, o, d, (9, 5, 30), W.BLUE)    # a finger to the lips


def chalets(w):
    w.part = "chalet"
    for k, (a, q) in enumerate(((2.02, 0.5), (1.94, 1.9), (2.25, 2.9), (2.1, 4.2), (1.98, 5.4), (2.6, 1.0), (2.65, 4.9))):
        c, u, v, s = on(a, q, -4)
        w.plate(c + u * 22, u, s, (72, 40, 84), W.BLUE)
        w.plate(c + u * 52, u, s, (76, 14, 88), C)
        for x in (-1, 1):
            w.plate(c + u * 78 + v * x * 24, W.unit(u + v * x * 0.7), s, (64, 9, 112), B)
            w.plate(c + u * 24 + s * x * 22 - v * 39, v, u, (14, 5, 16), C)
        w.plate(c + u * 100 + s * 26, u, s, (13, 34, 13), W.BLUE)


def build(w):
    culprit(w)
    skiers(w)
    billows(w)
    forest(w)
    chalets(w)
    mountain(w)
    land.first(w, "culprit", "skier", "sign", "chalet", "billow", "pine", "track", "snow", "noise", "spray")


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




def near(a, q, h, da, dq, dh, fov=86):
    c = on(a, q)[0]
    return look(c + W.unit(c) * h, on(a + da, q + dq)[0] + W.unit(on(a + da, q + dq)[0]) * dh, fov, W.unit(c))


SHOTS = {
    "whole": look(X * 820 + Y * 760, Y * 330, 88, Y),
    "ahead": near(1.62, SKIERS[1] + 0.22, 190, -0.50, -0.28, 40, 88),
    "culprit": look(Y * 1090 + X * 270 + Z * 60, Y * 900, 86, Y),
    "along": near(1.30, 2.2, 240, 0.0, 0.55, 90, 92),
    "under": near(1.50, 3.6, 60, -0.36, 0.05, 110, 90),
    "back": near(0.62, 5.2, 190, 0.40, 0.10, 60, 88),
}
PARTS = {"nucleus": "Cone", "membrane": "Lightning", "cytoplasm": ("Snowflake", "streams"), "sky": "Murk"}
FLORA = [
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 3), ("Ram", "Mass", 2), ("Firefly", "Charge", 4), ("Swallow", "Time", 5))]
HIVES = []
