"""Waves that have to fit round a ring, from two of them to seven.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "comesouteven"
SEED = 3350
NAME = "It Has to Come Out Even"
DESCRIPTION = "You can put a wave on a ring, but it has to come out even. If you go once round and you do not arrive at the same height that you left at, then it runs into itself, and very soon there is not a wave there any more. So there can be two, or three, or four, but there can not be two and a half. The small ring has two, and the next has three, and so on up to seven, and there is nothing in between them, ever, at all. This is why anything is hard, and why a table holds up a cup. Somebody is trying for two and a half anyway, on the core, with a skipping rope. Ride the big one all the way round, seven up and seven down, and see that you come back to where you were."
ORIGIN = {
    "maker": "a ring that will only take whole numbers",
    "today": "six rings that fit, and one that never will",
    "needs": "to meet its own tail",
}
G0 = 456.0
H = W.frame([0.30, 0.90, 0.31], [0.93, -0.22, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


# how many waves, how big the ring is, how high the waves go, and which way the ring lies
RINGS = ((2, 545, 96, 0.00, 0.0), (3, 640, 100, 0.16, 0.9), (4, 735, 100, -0.14, 2.2), (5, 830, 98, 0.15, 3.6), (6, 925, 92, -0.13, 4.6), (7, 1020, 84, 0.12, 5.6))


def lying(lean, turn):
    """Three directions for a ring that is tipped by lean about a line at turn."""
    o, t = frame(turn)
    n = Y * math.cos(lean) + t * math.sin(lean)
    return o, np.cross(n, o), n


def ring(w, k, many, r, high, lean, turn):
    """The wave as a ribbon with the wave's other half ghosted behind it, crossing at every still place."""
    a, b, n = lying(lean, turn)
    count = round(math.tau * r * (1 + (many * high / r) ** 2 / 4) / 44)
    hue = (B, C, A)[k % 3]

    def p(q, s):
        return (a * math.cos(q) + b * math.sin(q)) * r + n * s * high * math.sin(many * q)
    w.part = "ring%d" % k
    for s in (1, -1):
        for i in range(count):
            q0, q1 = math.tau * i / count, math.tau * (i + 1) / count
            qm = (q0 + q1) / 2
            if s < 0 and abs(math.sin(many * qm)) < 0.42:
                continue
            c, v = (p(q0, s) + p(q1, s)) / 2, p(q1, s) - p(q0, s)
            o = a * math.cos(qm) + b * math.sin(qm)
            w.plate(c, np.cross(o, v), v, (80 if s > 0 else 34, 12, np.linalg.norm(v) * 0.98), hue if s > 0 else W.BLUE)
    w.part = "knot"                                               # a bead at each place that keeps still
    for i in range(2 * many):
        q = math.pi * i / many
        o = a * math.cos(q) + b * math.sin(q)
        t = b * math.cos(q) - a * math.sin(q)
        for z in (-1, 1):
            w.plate(o * (r + z * 36), o, t, (24, 16, 24), (C, A, B)[k % 3])


def rope(w):
    """Two people with a rope, trying for two and a half."""
    w.part = "people"
    q0, q1 = -0.36, 0.36
    for q, f in ((q0, 1), (q1, -1)):
        p = at(q, G0 + 3, 0.62)
        person(w, p, W.unit(p), frame(q)[1] * f, (B, A)[f > 0], C, (1.5, 1.5), 1.5)
    w.part = "rope"
    m = 26
    P = [at(q0 + 0.09 + (q1 - q0 - 0.18) * i / m, G0 + 105 + 34 * math.sin(math.tau * 2.5 * i / m), 0.62) for i in range(m + 1)]
    for i in range(m):
        c, v = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
        w.plate(c, W.unit(c), v, (9, 9, np.linalg.norm(v) * 0.98), C)


def table(w):
    """And a table, holding up a cup."""
    c = at(3.1, G0 + 2, 0.2)
    u = W.unit(c)
    a, b = W.tangent_pair(u)
    w.part = "table"
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + a * i * 56 + b * j * 34 + u * 30, a, u, (11, 11, 58), W.BLUE)
    for j in range(3):
        w.plate(c + u * 65 + b * (j - 1) * 31, u, a, (29, 9, 146), C)
    for i in range(8):
        q = math.tau * i / 8
        o = a * math.cos(q) + b * math.sin(q)
        w.plate(c + u * 87 + o * 17, o, u, (12, 5, 28), A)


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
    ball(w, 32, 12, lambda lat, q: (A, 0) if abs(lat - 0.5 * math.sin(2 * q)) < 0.05 or abs(lat + 0.5 * math.sin(2 * q)) < 0.05 else (W.BLUE, 0))


def build(w):
    rope(w)
    table(w)
    people(w, ((2.75, 0.2, (1.5, 0.3)), (4.4, -0.2, (0.3, 2.6)), (5.3, 0.1, (2.6, 0.3))))
    for k, x in enumerate(RINGS):
        ring(w, k, *x)
    core(w)
    air.fill(w, "button", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "rope", "table", "knot", *("ring%d" % k for k in range(6)), "core")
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
    "whole": look(at(0.5, 1165, 0.50), at(0.5, 0, 0.0), 106, Y),
    "pole": look(at(1.8, 1150, 1.15), at(1.8, 0, 0.0), 108, Y),
    "ride": look(at(5.75, 1060, 0.20), at(6.5, 1000, 0.02), 104, at(6.0, 1, 0)),
    "rope": look(at(0.0, 700, 0.98), at(0.0, 520, 0.6), 100, at(0.0, 1, 0.6)),
    "table": look(at(2.7, 640, 0.42), at(3.1, 520, 0.2), 98, at(3.0, 1, 0.2)),
    "between": look(at(4.2, 780, -0.4), at(3.4, 760, 0.1), 108, Y),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Spacestation", "cytoplasm": ("Lastpiece", "even"), "sky": "Threehumps"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "MermaidCup", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Charge", 4), ("Murex", "Time", 4), ("Delphinapterus", "Space", 2), ("SpiderCrab", "Mass", 4), ("BoxJelly", "Time", 4))]
HIVES = []
