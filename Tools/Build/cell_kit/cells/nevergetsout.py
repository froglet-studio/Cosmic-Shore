"""Light going round in a thread of glass, bouncing off the inside of it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "nevergetsout"
SEED = 3410
NAME = "It Has Never Once Got Out"
DESCRIPTION = "This is a thread of glass, and it is thinner than a hair, and there is a word going along it. The word is made of light. Light would always rather go straight on, and the glass does not, it goes round corners. So the light runs into the side. But it runs into it at such a slant that the side might as well be a mirror, and it bounces, and goes straight on again, and runs into the other side. It has done that some millions of times since breakfast and it has never once got out. There are three words in here at the same time, in different colours, and they go through each other and do not mind. Get in at the gap, choose one, and follow it round every bend."
ORIGIN = {
    "maker": "a slant, and a side that will not let it by",
    "today": "three words, all on their way somewhere",
    "needs": "never to turn too sharply",
}
G0 = 456.0
H = W.frame([0.30, 0.88, 0.36], [0.93, -0.22, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


TUBE = 104.0


def way(n=2400):
    """The middle of the thread: once round, up and down and in and out, and back to where it began."""
    q = np.linspace(0, math.tau, n, endpoint=False)
    r = 800 + 105 * np.sin(3 * q + 0.4)
    y = 330 * np.sin(2 * q) + 60 * np.sin(5 * q)
    return (X[None] * np.cos(q)[:, None] + Z[None] * np.sin(q)[:, None]) * r[:, None] + Y[None] * y[:, None]


def trace(P, start, lean, turn, laps=1.0):
    """Follow one ray: straight on, until it meets the side, and off it again. Returns the places where it bounced."""
    n = len(P)
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    i = start
    a, b = W.tangent_pair(T[i])
    v = W.unit(T[i] + (a * math.cos(turn) + b * math.sin(turn)) * lean)
    p = P[i] + b * 8.0
    out, gone, inside = [p.copy()], 0, TUBE - 25
    for _ in range(9000):
        p = p + v * 4.0
        w = np.arange(i - 2, i + 9) % n                           # the nearest bit of the middle, always going on
        k = int(np.argmin(np.linalg.norm(P[w] - p, axis=1)))
        step = (int(w[k]) - i + n // 2) % n - n // 2
        gone += step
        i = int(w[k])
        off = p - P[i]
        off = off - T[i] * (off @ T[i])
        d = np.linalg.norm(off)
        if d > inside and v @ off > 0:
            m = off / d
            p = p - m * (d - inside)
            out.append(p.copy())
            v = W.unit(v - 2 * (v @ m) * m)
        if gone >= n * laps:
            break
    out.append(p.copy())
    return out


def light(w):
    P = way()
    for k, (start, lean, turn) in enumerate(((0, 0.30, 0.4), (800, 0.24, 2.6), (1600, 0.34, 4.4))):
        w.part = "light%d" % k
        pts = trace(P, start, lean, turn, 0.985)
        for a, b in zip(pts[:-1], pts[1:]):
            L = np.linalg.norm(b - a)
            if L < 14:
                continue
            m = max(1, round(L / 52))
            v = (b - a) / L
            u = W.tangent_pair(v)[0]
            for g in range(m):
                w.plate(a + (b - a) * (g + 0.5) / m, u, v, (30, 30, L / m * 0.98), (C, A, B)[k])


def glass(w):
    """Hoops and ribs, and no panes, so that it can be seen into."""
    P = way()
    T = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    L = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).sum()
    many = round(L / 104)
    x = W.tangent_pair(T[0])[0]
    X_ = []
    for i in range(len(P)):                                       # carry one side direction along, so the ribs run straight
        x = W.unit(x - T[i] * (x @ T[i]))
        X_.append(x)
    for h in range(many):
        i = round(h * len(P) / many) % len(P)
        j = round((h + 1) * len(P) / many) % len(P)
        if 3 < h % 23 < 6:
            continue                                              # a gap to get in by
        a, t = X_[i], T[i]
        b = np.cross(t, a)
        w.part = "hoop"
        for g in range(12):
            q = math.tau * g / 12
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(P[i] + o * TUBE, o, b * math.cos(q) - a * math.sin(q), (13, 8, math.tau * TUBE / 12 * 0.95), W.BLUE if h % 4 else (B, A, C)[h // 4 % 3])
        w.part = "rib"
        a2, b2 = X_[j], np.cross(T[j], X_[j])
        for g in range(4):
            q = math.tau * (g + 0.5) / 4
            p0 = P[i] + (a * math.cos(q) + b * math.sin(q)) * TUBE + t * 14
            p1 = P[j] + (a2 * math.cos(q) + b2 * math.sin(q)) * TUBE - T[j] * 14
            if np.linalg.norm(p1 - p0) < 160:
                w.plate((p0 + p1) / 2, a * math.cos(q) + b * math.sin(q), p1 - p0, (8, 6, np.linalg.norm(p1 - p0) * 0.96), W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: ((C, A, B)[int(q * 9 / math.tau) % 3], 0) if abs(lat - 0.3 * math.sin(3 * q)) < 0.07 else (W.BLUE, 0))


def build(w):
    people(w, ((0.4, 0.5, (2.8, 0.3)), (1.9, -0.3, (0.3, 2.8)), (3.4, 0.4, (1.5, 1.5)), (5.0, -0.4, (2.8, 2.8))))
    light(w)
    glass(w)
    core(w)
    air.fill(w, "star", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="drop")
    land.first(w, "people", "light0", "light1", "light2", "hoop", "rib", "core")
    room.open_starts(w)


P_ = way()


def along(f, off=0.0):
    i = int(f * len(P_)) % len(P_)
    t = W.unit(P_[(i + 1) % len(P_)] - P_[i - 1])
    a, b = W.tangent_pair(t)
    return P_[i] + a * off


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
    "whole": look(eye(0.7, 900, 720), Y * 0, 106, Y),
    "inside": look(along(0.10, 20), along(0.135), 108, Y),
    "bend": look(along(0.42) * 0.72, along(0.47), 104, Y),
    "gap": look(along(0.31) * 1.22, along(0.335), 100, Y),
    "under": look(eye(3.8, 760, -820), Y * 0, 106, Y),
    "side": look(eye(5.4, 1140, 60), eye(5.4, 200, 0), 104, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Pinball", "cytoplasm": ("Splinter", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Peanut", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Pteridophora", "Mass", 4), ("Peafowl", "Time", 4), ("Caprella", "Space", 4), ("Dytiscus", "Charge", 4), ("Ailurus", "Charge", 4))]
HIVES = []
