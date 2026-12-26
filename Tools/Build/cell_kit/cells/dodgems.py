"""The sign says no bumping. It has said so since 1951.
"""
import math

import numpy as np

import land
import world as W

KEY = "dodgems"
SEED = 2111
NAME = "It Says No Bumping"
DESCRIPTION = "Four dodgem floors under four humming ceilings, with lamps all round the edge. Every car has a pole up to the wire mesh and a spark at the top of it, and every driver has seen somebody they know. Drive in between the posts, weave through the poles, and find the one car that is going round and round backwards and the man who is walking across to sort it out."
ORIGIN = {
    "maker": "a travelling fair, one field at a time",
    "today": "current runs through things here, but nobody has been allowed to steer it",
    "needs": "a floor and a ceiling that will not do anything until they are joined",
}
G0 = 456.0
H = W.frame([0.30, 0.86, 0.42], [0.92, -0.36, 0.05])
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]
WIDE = 0.68                                                      # how far each floor goes, in radians
HIGH = 262.0                                                     # from the floor to the mesh


def spot(k, r, e, h=0.0):
    """(place, up, outward) on floor k, r radians out and e round."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    o = a * math.cos(e) + b * math.sin(e)
    u = d * math.cos(r) + o * math.sin(r)
    return u * (G0 + h), u, W.unit(o * math.cos(r) - d * math.sin(r))


def car(w, p, u, f, A, C, k, driver=True):
    """An egg on a rubber ring, with a pole."""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: p + s * x + f * y + u * z
    w.part = "bumper"
    m = 16
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        x, y = 44 * math.cos(e), 64 * math.sin(e)
        t = W.unit(-s * 44 * math.sin(e) + f * 64 * math.cos(e))
        w.plate(P(x, y, 17), np.cross(u, t), t, (19, 13, math.hypot(44 * math.sin(e), 64 * math.cos(e)) * math.tau / m * 0.90), W.BLUE)
    w.part = "car"
    for j, (q, z, lean, deep) in enumerate(((0.80, 38, 0.35, 25), (0.60, 54, 0.95, 21))):
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            if j == 1 and math.sin(e) < 0.2:
                continue                                         # open, where the seat is
            x, y = 44 * q * math.cos(e), 64 * q * math.sin(e)
            t = W.unit(-s * 44 * math.sin(e) + f * 64 * math.cos(e))
            n = np.cross(t, u)
            w.plate(P(x, y, z), W.unit(n * math.cos(lean) + u * math.sin(lean)), t, (deep, 6, math.hypot(44 * q * math.sin(e), 64 * q * math.cos(e)) * math.tau / 12 * 0.90), A)
    w.plate(P(0, 39, 62), W.unit(u + f * 0.3), f, (13, 6, 38), C)
    for z in (-1, 1):
        w.plate(P(z * 17, 55, 47), W.unit(f + u * 0.2 + s * z * 0.3), u, (13, 7, 13), W.TEAMS[2])
        w.plate(P(z * 26, -44, 58), W.unit(s * z - f * 0.3), W.unit(u - f * 0.6), (30, 5, 40), C)       # fins
    w.plate(P(0, -40, 55), W.unit(f + u * 0.2), u, (44, 8, 36), C)
    w.part = "pole"
    for i in range(6):
        w.plate(P(0, -56, 42 + (HIGH - 52) * (i + 0.5) / 6), f, u, (7, 7, (HIGH - 52) / 6 * 0.95), W.BLUE if i % 2 else W.TEAMS[2])
    w.part = "spark"
    for i in range(7):
        a = math.tau * i / 7 + k
        v = W.unit(s * math.cos(a) + f * math.sin(a) - u * (0.25 + 0.3 * (i % 2)))
        w.plate(P(0, -56, HIGH - 9) + v * 25, np.cross(v, u), v, (5, 5, 25 + 11 * (i % 3)), W.TEAMS[2])
    if driver:
        w.part = "driver"
        w.plate(P(0, -14, 63), f, u, (29, 16, 34), W.TEAMS[(k * 5 + k // 3) % 3])
        w.plate(P(0, -12, 92), f, u, (19, 19, 20), W.BLUE)
        w.plate(P(0, -15, 105), u, f, (21, 8, 22), W.TEAMS[(k * 5 + k // 3 + 1) % 3])
        for z in (-1, 1):
            a = P(z * 18, -12, 73)
            b = P(z * 9, 13, 67) if k % 3 or z < 0 else P(26, 4, 112)
            w.plate((a + b) / 2, W.unit(np.cross(b - a, s) + u * 0.01), b - a, (8, 8, np.linalg.norm(b - a) * 0.92), W.TEAMS[(k * 5 + k // 3) % 3])


#        out, round, the way it is pointing (from straight out)
CARS = ((0.10, 0.5, 0.3), (0.27, 1.25, 2.9), (0.30, 2.35, 1.4), (0.33, 3.55, -0.4), (0.28, 4.6, 2.2), (0.36, 5.55, -1.6), (0.52, 0.45, 1.8), (0.53, 1.75, -2.4), (0.54, 3.0, 1.2), (0.53, 4.1, 3.0), (0.54, 5.1, 0.4))


def floors(w):
    for k, d in enumerate(SPOTS):
        A, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        for i, (r, e, turn) in enumerate(CARS):
            if k == 1 and i == 0:
                turn += 2.0
            p, u, o = spot(k, r, e + 0.8 * k, 5)
            t = np.cross(u, o)
            car(w, p, u, o * math.cos(turn) + t * math.sin(turn), W.TEAMS[(i + k) % 3], W.TEAMS[(i + k + 1) % 3], i + 11 * k)
        w.part = "floor"
        rows = 9
        for j in range(rows):
            r = WIDE * (j + 0.5) / rows
            n = max(4, round(math.tau * G0 * math.sin(r) / 40))
            for i in range(n):
                p, u, o = spot(k, r, math.tau * i / n, -2)
                w.plate(p, u, np.cross(u, o), (WIDE * G0 / rows * 0.94, 8, math.tau * G0 * math.sin(r) / n * 0.94), W.BLUE if (i + j) % 2 else (A if j % 3 == 1 else W.BLUE))
        w.part = "kerb"
        n = 48
        for i in range(n):
            p, u, o = spot(k, WIDE + 0.035, math.tau * i / n, 12)
            w.plate(p, W.unit(o - u * 0.2), np.cross(u, o), (32, 12, math.tau * G0 * math.sin(WIDE + 0.035) / n * 0.92), C if i % 2 else W.BLUE)
        w.part = "mesh"                                          # up here it is live
        g = G0 + HIGH + 6
        for ring in range(1, 9):
            r = (WIDE + 0.03) * ring / 8
            n = max(6, round(math.tau * g * math.sin(r) / 58))
            for i in range(n):
                p, u, o = spot(k, r, math.tau * (i + 0.5) / n, HIGH + 6)
                w.plate(p, u, np.cross(u, o), (7, 6, math.tau * g * math.sin(r) / n * 0.93), W.BLUE)
        for i in range(24):
            e = math.tau * i / 24
            for ring in range(8):
                if ring < 2 and i % 4 or ring < 4 and i % 2:
                    continue
                p, u, o = spot(k, (WIDE + 0.03) * (ring + 0.5) / 8, e, HIGH + 6)
                w.plate(p, u, o, (7, 6, (WIDE + 0.03) * g / 8 * 0.84), A)
        w.part = "canopy"                                        # painted boards, and a lamp on each
        n = 36
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            p, u, o = spot(k, WIDE + 0.07, e, HIGH + 2)
            wide = math.tau * g * math.sin(WIDE + 0.07) / n
            w.plate(p, o, u, (wide * 0.94, 7, 62 + 16 * (i % 2)), C if i % 2 else A)
            w.plate(p + o * 11, W.unit(o), u, (17, 12, 17), W.TEAMS[2] if i % 2 else W.BLUE)
            if i % 6 == 0:
                w.part = "post"
                q0, u0, o0 = spot(k, WIDE + 0.07, e, 4)
                q1 = p - u * 34
                for j in range(6):
                    c = q0 + (q1 - q0) * (j + 0.5) / 6
                    w.plate(c, o0, q1 - q0, (17, 17, np.linalg.norm(q1 - q0) / 6 * 0.93), W.TEAMS[2] if j % 2 else W.BLUE)
                w.part = "canopy"
    p, u, o = spot(1, 0.20, 4.9, 2)                              # and here he comes
    f = -o
    s = np.cross(u, f)
    w.part = "man"
    P = lambda x, y, z: p + (s * x + f * y + u * z) * 1.35
    w.plate(P(0, 0, 62), f, u, (36, 20, 40), W.TEAMS[1])
    w.plate(P(0, 0, 90), f, u, (19, 19, 21), W.BLUE)
    w.plate(P(0, 4, 102), u, f, (22, 7, 30), W.TEAMS[2])
    for z in (-1, 1):
        v = W.unit(-u + f * 0.45 * z)
        w.plate(P(z * 8, 0, 42) + v * 28, s, v, (15, 15, 54), W.BLUE)
    a, b = P(20, 0, 74), P(26, 36, 78)
    w.plate((a + b) / 2, u, b - a, (11, 11, np.linalg.norm(b - a) * 0.95), W.TEAMS[1])
    a, b = P(-20, 0, 74), P(-31, 10, 50)
    w.plate((a + b) / 2, f, b - a, (11, 11, np.linalg.norm(b - a) * 0.95), W.TEAMS[1])


def fair(w):
    """Trodden grass, duckboards and the people who are next."""
    w.part = "grass"
    n = 0
    for i, d in enumerate(W.fibonacci(1500)):
        r = min(math.acos(max(-1, min(1, float(d @ s)))) for s in SPOTS)
        if r < WIDE + 0.075:
            continue
        a, b = W.tangent_pair(d)
        w.plate(d * (G0 - 14 + 5 * math.sin(9 * d[0]) * math.cos(8 * d[2])), d, a, (38, 8, 38), W.TEAMS[0] if i % 5 == 0 else W.BLUE)
        if i % 6 == 1:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 6) % 3])
        if r < WIDE + 0.24 and i % 4 == 0:
            n += 1
            k = max(range(4), key=lambda q: SPOTS[q] @ d)
            f = W.unit(SPOTS[k] - d * (SPOTS[k] @ d))
            p = d * (G0 - 6)
            hue = W.TEAMS[(n * 5 + n // 4) % 3]
            w.part = "queue"
            w.plate(p + d * 20, f, d, (20, 14, 38), W.BLUE)
            w.plate(p + d * 54, f, d, (26, 15, 28), hue)
            w.plate(p + d * 79, f, d, (16, 16, 18), W.BLUE)
            if n % 3 == 0:
                s = np.cross(d, f)
                w.plate(p + d * 82 + s * 19, f, W.unit(d + s * 0.3), (8, 8, 38), hue)
            w.part = "grass"


def build(w):
    floors(w)
    fair(w)
    land.first(w, "man", "driver", "car", "bumper", "pole", "spark", "post", "canopy", "mesh", "kerb", "queue", "floor", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}


def view(k, r, e, h, r2, e2, h2, fov=88):
    p, u, _ = spot(k, r, e, h)
    return look(p, spot(k, r2, e2, h2)[0], fov, u)


SHOTS = {
    "whole": {"azimuth": 45, "elevation": 30, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 62},
    "in": view(0, 0.74, 0.3, 150, 0.05, 0.3, 70),
    "floor": view(1, 0.45, 2.4, 170, 0.12, 5.0, 40),
    "poles": view(2, 0.60, 1.3, 190, 0.10, 4.2, 110),
    "mesh": view(3, 0.95, 0.6, 390, 0.10, 0.6, 130),
    "man": view(1, 0.40, 5.25, 125, 0.12, 4.7, 70),
}
PARTS = {"nucleus": "Windings", "membrane": "PaperChains", "cytoplasm": ("Bolt", "streams"), "sky": "Dawn"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4), ("Hare", "Space", 3))]
HIVES = []
