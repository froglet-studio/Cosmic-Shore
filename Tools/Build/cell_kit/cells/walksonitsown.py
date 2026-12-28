"""Beasts made of pipes and sails that walk along a beach when the wind blows.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "walksonitsown"
SEED = 3370
NAME = "There Is Nobody Inside It"
DESCRIPTION = "Somebody used to be an engineer, and moved to the beach, and began to make animals out of yellow pipe. Each one has a long back that turns, with bends in it, and every bend pushes a pair of legs, and the legs are eleven sticks each and always the same eleven lengths. It took a year to find the lengths. When the sticks are right the foot goes flat along the sand and then up and over, and the back does not go up and down at all, so it does not look like a machine. It looks like something that is going somewhere. The wind gets into the sails and off they go. There are four, and they have never met before. Go underneath one, between the legs, and keep up."
ORIGIN = {
    "maker": "eleven sticks, and a year of trying",
    "today": "four that walk, and one person running after them",
    "needs": "a bit more wind",
}
G0 = 456.0
H = W.frame([0.20, 0.93, 0.31], [0.95, -0.12, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


K = 3.35                          # how big the beasts are
# the eleven lengths
SA, SB, SC, SD, SE, SF, SG, SH, SI, SJ, SK, SL, SM = 38.0, 41.5, 39.3, 40.1, 55.8, 39.4, 36.7, 65.7, 49.0, 50.0, 61.9, 7.8, 15.0


def meet(p, a, q, b, side):
    """Where a stick a long from p meets a stick b long from q."""
    v = q - p
    d = np.linalg.norm(v)
    x = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(0.0, a * a - x * x))
    e = v / d
    return p + e * x + np.array([-e[1], e[0]]) * h * side


def leg(turn):
    """The sticks of one leg, as pairs of places, when the back has turned this far."""
    o, m = np.zeros(2), SM * np.array([math.cos(turn), math.sin(turn)])
    p = np.array([-SA, -SL])
    n = meet(m, SJ, p, SB, 1)
    if n[1] < p[1]:
        n = meet(m, SJ, p, SB, -1)
    q = meet(m, SK, p, SC, 1)
    if q[1] > p[1]:
        q = meet(m, SK, p, SC, -1)
    s = max((meet(p, SD, n, SE, z) for z in (1, -1)), key=lambda x: -x[0])
    t = max((meet(s, SF, q, SG, z) for z in (1, -1)), key=lambda x: -x[0])
    f = min((meet(t, SH, q, SI, z) for z in (1, -1)), key=lambda x: x[1])
    return ((o, m), (m, n), (n, p), (m, q), (p, q), (p, s), (n, s), (s, t), (q, t), (t, f), (q, f)), f


LOW = min(leg(a)[1][1] for a in np.linspace(0, math.tau, 60))


def put(q0, x, y, z):
    """A place in a beast at q0: x along the way it goes, y up from the sand, z across."""
    return at(q0 + x / 640, G0 + 6 + y, z / 640)


def beast(w, q0, k, frames, start):
    hue, sail, back = ((A, C, B), (C, B, A), (A, B, C), (B, C, A))[k]
    wide = 66.0
    for g in range(frames):
        z = (g - (frames - 1) / 2) * wide
        for side in (1, -1):
            turn = start + math.tau * ((g * 2) % 3) / 3 + g * 0.35
            sticks, f = leg(turn if side > 0 else math.pi - turn)
            for i, (a, b) in enumerate(sticks):
                if i == 0 and side < 0:
                    continue
                pa, pb = (put(q0, side * c[0] * K, (c[1] - LOW) * K, z + side * 9) for c in (a, b))
                L = np.linalg.norm(pb - pa)
                m = max(1, round(L / 58))
                w.part = "leg"
                for h in range(m):
                    c = pa + (pb - pa) * (h + 0.5) / m
                    w.plate(c, W.unit(c), pb - pa, (13, 13, L / m * 0.97), hue)
            p = put(q0, side * f[0] * K, (f[1] - LOW) * K + 5, z + side * 9)
            w.part = "foot"
            w.plate(p, W.unit(p), frame(q0)[1], (26, 9, 34), W.BLUE)
    w.part = "back"
    m = 2 * frames
    for h in range(m):                                            # the back, and the beam over it
        z = ((h + 0.5) / m - 0.5) * frames * wide
        for x, y in ((0, 0), (-SA, -SL), (SA, -SL)):
            p = put(q0, x * K, (y - LOW) * K, z)
            w.plate(p, W.unit(p), Y, (17, 17, wide / 2 * 0.97), back)
    top = -LOW * K + 52
    for g in range(frames + 1):                                   # the sails, all leaning the way that the wind goes
        z = (g - frames / 2) * wide
        w.part = "mast"
        for h in range(4):
            p = put(q0, 0, top + 58 * h - 20, z)
            w.plate(p, Y, W.unit(p), (10, 10, 56), W.BLUE)
        w.part = "sail"
        for h in range(5):
            y = top + 8 + 42 * h
            if np.linalg.norm(put(q0, 0, y, z)) > 1085:
                break
            for j in range(4 - (h + 1) // 2):
                x = -14 - 41 * j - 9 * h
                p = put(q0, x, y, z + 12 * math.sin(0.8 * j + 0.5 * h))
                w.plate(p, Y + frame(q0)[1] * 0.35 * math.cos(0.8 * j), W.unit(p), (39, 7, 40), sail if (h + j) % 4 else W.BLUE)


def folk(w):
    w.part = "people"
    for k, (q, lat, arms, big) in enumerate(((0.80, 0.0, (2.9, 2.9), 1.35), (2.45, 0.55, (0.3, 2.6), 1.2), (2.62, 0.62, (0.3, 0.3), 0.9), (4.0, -0.5, (1.5, 1.5), 1.2))):
        p = at(q, G0 + 3, lat)
        person(w, p, W.unit(p), frame(q)[1] * (1 if k == 0 else -1), (B, A, C)[k % 3], (C, B, A)[k % 3], arms, big)
    c = at(3.95, G0 + 2, 0.62)                                    # a heap of pipe, for the next one
    u = W.unit(c)
    a, b = W.tangent_pair(u)
    w.part = "pipes"
    for i in range(12):
        w.plate(c + b * ((i % 5) * 17 - 34 + 8 * (i // 5)) + u * (8 + 15 * (i // 5)), u, a, (13, 13, 150), (A, C)[i % 2])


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
    ball(w, 34, 12, lambda lat, q: (A, 0) if abs(lat) > 1.12 + 0.07 * math.sin(5 * q) else (B, 0) if math.sin(30 * lat + 2.2 * math.sin(4 * q)) > 0.72 else (W.BLUE, 0))


def build(w):
    folk(w)
    for k, (q, n, start) in enumerate(((0.0, 6, 0.0), (1.62, 5, 1.1), (3.2, 6, 2.3), (4.75, 5, 3.6))):
        beast(w, q, k, n, start)
    core(w)
    air.fill(w, "feather", "trail", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "people", "pipes", "foot", "leg", "back", "mast", "sail", "core")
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
    "whole": look(at(0.75, 1150, 0.62), at(0.4, 300, 0.0), 104, Y),
    "beast": look(at(0.42, 1000, 0.62), at(0.0, 700, 0.0), 94, at(0.1, 1, 0)),
    "legs": look(at(0.55, 620, 0.05), at(0.0, 630, 0.0), 100, at(0.2, 1, 0)),
    "under": look(at(1.62, 560, -0.44), at(1.62, 640, 0.3), 104, at(1.6, 1, 0)),
    "chase": look(at(1.1, 760, -0.20), at(0.3, 640, 0.0), 100, at(0.8, 1, 0)),
    "top": look(Y * 1130 + frame(0.8)[0] * 200, Y * 0, 106, frame(0.0)[0]),
}
PARTS = {"nucleus": "Boots", "membrane": "Weatherworks", "cytoplasm": ("Promenade", "streams"), "sky": "Parasols"}
FLORA = [
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Haliclystus", "Space", 4), ("Remora", "Mass", 4), ("Fregata", "Time", 4), ("Puffer", "Charge", 4), ("Amphiprion", "Time", 4))]
HIVES = []
