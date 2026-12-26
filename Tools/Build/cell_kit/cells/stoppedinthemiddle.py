"""It looked much shorter from the other end.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "stoppedinthemiddle"
SEED = 2861
NAME = "Somebody Has Stopped in the Middle"
DESCRIPTION = "Six towers stand round the core with long wires between them, and people are coming down the wires very fast indeed. You are told to keep your legs up and lean back, and nobody does either. One has both arms out. One has both eyes shut. One has gone over backwards and is seeing it all the other way up. And on the longest wire somebody rather light has come to a stop right in the middle, at the lowest part, where the wire sags, and is turning slowly round. The next one has already been let go. Follow a wire from the top of a tower and see if you can catch anybody up."
ORIGIN = {
    "maker": "somebody at the top saying off you go",
    "today": "everybody here flies, and nobody has to be hung up first",
    "needs": "towers, wire, a harness, and a short talk about safety",
}
G0 = 456.0
H = W.frame([0.24, 0.50, 0.83], [-0.42, 0.82, -0.38])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
# round, up, how high the platform is
TOWERS = ((0.0, 0.42, 470), (1.12, -0.36, 430), (2.05, 0.34, 520), (3.10, -0.46, 420), (4.25, 0.30, 500), (5.25, -0.30, 440))
LONG = 3


def base(k):
    a, e, h = TOWERS[k % 6]
    d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
    return d, h


def wire(k, t):
    """From the top of tower k down and along to the next one, with a sag."""
    (d0, h0), (d1, h1) = base(k), base(k + 1)
    ang = math.acos(np.clip(d0 @ d1, -1, 1))
    d = (d0 * math.sin(ang * (1 - t)) + d1 * math.sin(ang * t)) / math.sin(ang)
    sag = 4 * t * (1 - t) * (170 if k == LONG else 95)
    return W.unit(d) * (G0 + (h0 + 78) * (1 - t) + (h1 + 34) * t - sag)


def towers(w):
    for k in range(6):
        d, h = base(k)
        out = W.unit(wire(k, 0.04) - wire(k, 0))
        f = W.unit(out - d * (out @ d))
        s = np.cross(d, f)
        w.part = "tower"
        rows = round(h / 62)
        hue = (A, B, C)[k % 3]
        for i in range(rows):
            t = i / rows
            g = 66 - 32 * t
            y = G0 - 6 + h * (i + 0.5) / rows
            for x in (-1, 1):
                for z in (-1, 1):
                    w.plate(d * y + (s * x + f * z) * g, s, W.unit(d - (s * x + f * z) * 0.07), (17, 17, h / rows * 0.95), hue)
                q, r = (s, f) if (i % 2) else (f, s)
                v = W.unit(d * (h / rows) + r * 2 * g * (1 if x > 0 else -1))
                w.plate(d * y + q * x * g, q, v, (8, 7, math.hypot(h / rows, 2 * g) * 0.80), W.BLUE)
        w.part = "deck"
        top = d * (G0 + h)
        for i in range(-2, 3):
            w.plate(top + s * i * 30, d, f, (27, 10, 150), C if hue != C else A)
        for x in (-1, 1):
            w.plate(top + s * x * 72 + d * 52, s, f, (10, 7, 150), W.BLUE)
            for z in (-1, 1):
                w.plate(top + s * x * 72 + f * z * 66 + d * 26, s, d, (7, 7, 44), W.BLUE)
        for i in range(2):                                          # a little roof on a post, that the wire comes out of
            w.plate(top - f * 62 + d * (28 + 50 * i), f, d, (15, 12, 48), hue)
        for x in (-1, 1):
            w.plate(top - f * 30 + s * x * 40 + d * 128, W.unit(d + s * x * 0.7), f, (92, 9, 130), hue)
        w.part = "people"
        person(w, top - f * 22 + s * 40 + d * 6, d, f, W.BLUE if hue == B else B, C, (1.5, 0.3), 0.85)     # off you go
        if k != LONG:
            person(w, top - f * 34 - s * 34 + d * 6, d, f, (C, A, B)[k % 3], (A, B, C)[k % 3], (0.3, 0.3), 0.85)


def wires(w):
    w.part = "wire"
    for k in range(6):
        n = 34 if k == LONG else 26
        for i in range(n):
            p0, p1 = wire(k, i / n), wire(k, (i + 1) / n)
            for z in (-1, 1):
                up = W.unit(p0)
                q = np.cross(W.unit(p1 - p0), up)
                w.plate((p0 + p1) / 2 + q * z * 7, up, p1 - p0, (6, 6, np.linalg.norm(p1 - p0) * 0.98), A if k % 2 else W.BLUE)


def rider(w, k, t, hue, hat, arms, way=0.0, tip=0.0, big=1.25):
    p = wire(k, t)
    up = W.unit(p)
    v = W.unit(wire(k, t + 0.01) - wire(k, t - 0.01))
    v = W.unit(v - up * (v @ up))
    s = np.cross(up, v)
    w.part = "pulley"
    for x in (-1, 1):
        w.plate(p + s * x * 17 + up * 6, s, v, (26, 7, 52), C)
    w.plate(p - up * 32, s, up, (9, 9, 50), W.BLUE)
    w.part = "people"
    f = W.unit(v * math.cos(way) + s * math.sin(way))
    head = W.unit(up * math.cos(tip) - f * math.sin(tip))
    face = W.unit(f * math.cos(tip) + up * math.sin(tip))
    drop = 58 + 100 * big * max(0.0, math.cos(tip)) + 26 * abs(math.sin(tip))
    person(w, p - up * drop, head, face, hue, hat, arms, big)
    if way == 0.0:                                                  # the air going past
        w.part = "whoosh"
        for j in range(6):
            a = math.tau * j / 6
            q = s * math.cos(a) + up * math.sin(a)
            for i in range(2):
                w.plate(p - up * 96 + q * (74 + 8 * (j % 2)) - v * (78 + 64 * i + 18 * (j % 3)), q, v, (7, 6, 48), A if j % 2 else W.BLUE)


def riders(w):
    rider(w, 0, 0.30, C, A, (1.57, 1.57), 0, 0.5)
    rider(w, 0, 0.72, B, C, (2.8, 2.8), 0, 0.3)
    rider(w, 1, 0.48, A, C, (2.9, 1.3), 0, 2.75)                     # the other way up
    rider(w, 2, 0.34, B, A, (0.5, 0.5), 0, 0.6)
    rider(w, 2, 0.76, C, B, (1.9, 2.8), 0, 0.2)
    rider(w, LONG, 0.52, C, A, (0.3, 0.3), 2.4, 0.0, 1.45)            # turning slowly round
    rider(w, LONG, 0.15, B, C, (2.7, 2.7), 0, -0.35)                 # already let go
    rider(w, 4, 0.40, A, B, (1.57, 1.57), 0, 0.9)
    rider(w, 4, 0.80, C, W.BLUE, (2.8, 0.3), 0, 0.4)
    rider(w, 5, 0.55, B, A, (0.4, 2.6), 0, 0.5)


def trees(w):
    """A long way down."""
    w.part = "tree"
    for k, o in enumerate(W.fibonacci(96)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if max(d @ base(i)[0] for i in range(6)) > 0.965:
            continue
        s, f = W.tangent_pair(d)
        tall = 62 + 34 * abs(math.sin(2.3 * k))
        for i in range(3):
            r = (34, 25, 14)[i]
            for j in range(5):
                a = math.tau * (j + 0.5 * i) / 5 + k
                q = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + tall * (0.22 + 0.30 * i)) + q * r * 0.72, W.unit(q + d * 0.45), W.unit(d - q * 0.45), (r * 0.95, 7, tall * 0.33), (B, B, A)[k % 3])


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    riders(w)
    towers(w)
    wires(w)
    trees(w)
    core(w)
    land.first(w, "people", "pulley", "deck", "tower", "wire", "whoosh", "tree", "core")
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


def beside(k, t, x, h, fov=92, ahead=0.0):
    p = wire(k, t)
    up = W.unit(p)
    v = W.unit(wire(k, t + 0.01) - wire(k, t - 0.01))
    s = np.cross(up, v)
    return look(p + s * x + up * h - v * 60, wire(k, t + ahead) - up * 90, fov, up)


SHOTS = {
    "whole": look(W.unit(X * math.cos(3.7) + Z * math.sin(3.7) + Y * 0.25) * 1130, X * 0, 98, Y),
    "stopped": beside(LONG, 0.52, 260, -60),
    "next": beside(LONG, 0.02, 60, 70, 98, 0.25),
    "over": beside(1, 0.48, 240, -70),
    "tower": look(base(2)[0] * (G0 + 330) + W.unit(np.cross(base(2)[0], Y)) * 430, base(2)[0] * (G0 + 400), 94, base(2)[0]),
    "along": beside(4, 0.14, -80, 50, 100, 0.35),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Pawprints", "cytoplasm": ("Endgame", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
