"""Paper chains, made at the kitchen table by people who did not know when to stop.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "rightroundtheroom"
SEED = 3132
NAME = "It Goes Right Round the Room"
DESCRIPTION = "You take a strip of coloured paper and stick the ends together, and that is one. Then you put the next strip through it and stick that, and that is two. It was only going to go across the window. Now it goes right round the room and back, up to every hook and down again, and there are four of them, and every link is big enough to fly through. They have run out of glue twice. On the table there is still a pile of strips. Somebody small has made the last one round their own arm and is part of the chain until bedtime."
ORIGIN = {
    "maker": "two children, a wet afternoon and a pot of glue",
    "today": "what hangs here grows, and is all one piece",
    "needs": "rings that hold each other by going through",
}
G0 = 456.0
H = W.frame([0.32, 0.38, 0.87], [-0.24, 0.89, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

GAP = 122.0


def even(Q, step):
    Q = np.vstack([Q, Q[:1]])
    g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    n = 2 * max(2, round(g[-1] / step / 2))
    at = np.linspace(0, g[-1], n, endpoint=False)
    return np.stack([np.interp(at, g, Q[:, k]) for k in range(3)], 1)


def garland(k):
    """Up to a hook and down in a swag, all the way round, each one leaning its own way."""
    n = ((0.0, 1.0, 0.12), (0.92, 0.30, 0.25), (-0.62, 0.40, 0.68), (0.30, 0.25, -0.92))[k]
    n = W.unit(X * n[0] + Y * n[1] + Z * n[2])
    s = W.unit(np.cross(n, X * 0.4 + Z))
    f = np.cross(n, s)
    hooks = (7, 5, 6, 5)[k]
    out = []
    for i in range(420):
        q = math.tau * i / 420
        x = (hooks * q / math.tau + 0.2 * k) % 1
        sag = 4 * x * (1 - x)
        r = 1040 - (330, 250, 390, 300)[k] * sag
        out.append(W.unit(s * math.cos(q) + f * math.sin(q) + n * 0.10 * math.sin(2 * q + k)) * r)
    return even(np.array(out), GAP)


CHAINS = [garland(k) for k in range(4)]


def link(w, c, v, n, hue, r=84.0, wide=42.0, gap=0.0, m=16):
    """One strip of paper with its ends stuck together; the overlap shows."""
    b = W.unit(np.cross(v, n))
    n = W.unit(np.cross(b, v))
    for j in range(m):
        q = math.tau * (j + 0.5) / m
        if q > math.tau * (1 - gap):
            continue
        o = v * math.cos(q) + n * math.sin(q) * 0.86
        t = -v * math.sin(q) + n * math.cos(q) * 0.86
        w.plate(c + o * r, np.cross(b, t), t, (wide, 6, math.tau * r / m * 0.96), hue if j != 4 else W.BLUE)


def chain(w, k):
    P = CHAINS[k]
    m = len(P)
    for i in range(m):
        v = W.unit(P[(i + 1) % m] - P[i - 1])
        u = W.unit(P[i] - v * (P[i] @ v))
        w.part = "chain"
        link(w, P[i], v, u if i % 2 else np.cross(u, v), (A, C, B)[(i + k) % 3])
        x = np.linalg.norm(P[i])
        if x > np.linalg.norm(P[i - 1]) and x >= np.linalg.norm(P[(i + 1) % m]) and x > 990:
            w.part = "hook"
            for g in range(3):
                w.plate(u * (x + 40 + 22 * g), v, u, (11, 11, 22), W.BLUE)


def table(w):
    """The top of the core is the kitchen table."""
    w.part = "strip"
    for i in range(64):                                           # the pile
        r = 26 + 17 * math.sqrt(i)
        q = 2.39996 * i
        d = W.unit(Y * G0 + (X * math.cos(q) + Z * math.sin(q)) * r)
        a = 1.7 * i
        f = X * math.cos(a) + Z * math.sin(a)
        w.plate(d * (G0 + 8 + 8 * (i % 5) + max(0, 40 - r / 3)), W.unit(d + f * 0.12 * math.sin(3 * i)), f, (24, 5, 108), (A, B, C)[i % 3])
    c = W.unit(Y * G0 + X * 235 + Z * 40)
    w.part = "glue"
    s, f = W.tangent_pair(c)
    for g in range(4):
        for j in range(10):
            q = math.tau * (j + 0.5 * (g % 2)) / 10
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(c * (G0 + 14 + 24 * g) + o * 42, o, c, (26, 8, 23), C if g in (1, 2) else W.BLUE)
    w.plate(c * (G0 + 92) + s * 12, f, c + s * 0.4, (11, 11, 112), A)
    w.plate(c * (G0 + 145) + s * 36, f, c + s * 0.4, (17, 14, 20), B)
    w.part = "scissors"
    c = W.unit(Y * G0 - X * 205 + Z * 110)
    s, f = W.tangent_pair(c)
    for z in (-1, 1):
        w.plate(c * (G0 + 9) + f * 44 + s * z * 9, c, f + s * z * 0.22, (13, 6, 96), W.BLUE)
        for j in range(8):
            q = math.tau * j / 8
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(c * (G0 + 9) - f * 36 - s * z * 25 + o * 21, c, np.cross(c, o), (8, 8, 17), C)


def cast(w):
    w.part = "people"
    for k in range(7):
        q = math.tau * k / 7 + 0.3
        d = W.unit(Y * G0 + (X * math.cos(q) + Z * math.sin(q)) * 290)
        person(w, d * (G0 + 2), d, Y - d * (Y @ d), (A, B, C)[k % 3], (C, A, B)[k % 3], ((1.6, 1.2), (0.6, 2.7), (1.4, 1.4))[k % 3], 1.15)
    d = W.unit(X * 0.5 - Y * 0.2 + Z * 0.85)                       # the small one, in the last link
    s, f = W.tangent_pair(d)
    person(w, d * (G0 + 2), d, f, C, B, (1.6, 0.3), 1.05)
    w.part = "tail"
    p = d * (G0 + 70) + f * 34
    for i in range(7):
        t = i / 6
        v = W.unit(f * (1 - 0.3 * t) + d * (0.15 + 0.9 * t) + s * 0.4 * math.sin(2 * t))
        link(w, p, v, d if i % 2 else s, (A, B, C)[i % 3], 34, 19, 0.0 if i else 0.0, 10)
        p = p + v * 50
    for k in range(5):                                            # and the ones up ladders
        P = CHAINS[k % 4]
        i = int(np.argmin(np.linalg.norm(P, axis=1) + 60 * np.sin(np.arange(len(P)) * 1.3 + k)))
        e = W.unit(P[i])
        s, f = W.tangent_pair(e)
        h = np.linalg.norm(P[i]) - G0 - 150
        w.part = "ladder"
        for z in (-1, 1):
            for g in range(3):
                w.plate(e * (G0 + 4 + h * (g + 0.5) / 3) + s * z * 19, f, e, (8, 10, h / 3 * 0.96), W.BLUE)
        for g in range(int(h / 24)):
            w.plate(e * (G0 + 14 + 24 * g), f, s, (7, 7, 34), C if k % 2 else A)
        w.part = "people"
        person(w, e * (G0 + h - 6), e, f, (B, A, C)[k % 3], (A, C, B)[k % 3], (2.8, 2.6), 1.0)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """A checked cloth on the table, and floorboards everywhere else."""
    def hue(lat, q):
        if lat > 0.92:
            return (B if (int(q / (math.tau / 12)) + int(lat / 0.09)) % 2 else W.BLUE), 0
        return W.BLUE, 0
    ball(w, 34, 12, hue)


def build(w):
    cast(w)
    table(w)
    for k in range(4):
        chain(w, k)
    core(w)
    land.first(w, "people", "tail", "glue", "scissors", "ladder", "hook", "chain", "strip", "core")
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




def along(k, i, j, fov, up=0.0):
    P = CHAINS[k]
    p, q = P[i % len(P)], P[j % len(P)]
    return look(p + W.unit(p) * up, q, fov, p)


_d = W.unit(X * 0.5 - Y * 0.2 + Z * 0.85)
SHOTS = {
    "whole": look(Z * 1050 + Y * 330 + X * 200, X * 0, 110, Y),
    "through": along(0, 3, 6, 108),
    "table": look(Y * 780 + X * 330 + Z * 200, Y * 480, 96, Y),
    "swag": along(2, 1, 5, 100, -190),
    "small": look(_d * 610 + W.tangent_pair(_d)[1] * 300 + W.tangent_pair(_d)[0] * 130, _d * 560 + W.tangent_pair(_d)[1] * 60, 92, _d),
    "cross": look(-X * 880 + Y * 420 - Z * 330, -Z * 300 + Y * 200, 104, Y),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Teapots", "cytoplasm": ("Movingday", "clumps"), "sky": "Whosnext"}
FLORA = [
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pollen", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Pomegranate", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.58},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tapejara", "Charge", 2), ("Spoonwing", "Time", 4), ("Owlfly", "Mass", 4), ("Rhamphorhynchus", "Space", 4), ("Draco", "Time", 4))]
HIVES = []
