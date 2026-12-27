"""Going up. Please stand clear of the doors. The journey time to the next floor is nine days.
"""
import math

import numpy as np

import land
import world as W

KEY = "spaceelevator"
SEED = 1753
NAME = "Ground Floor to Orbit"
DESCRIPTION = "Six lifts climb out of six harbour towns to a station that goes the whole way round the world, a ring of trusses with sun panels spread along it and ships nosing in at every stop. The cars go up one side of the cable and down the other, past a halfway house with a garden on its roof. Fly up a cable from the quay to the stars, or run the ring in between the panels."
ORIGIN = {
    "maker": "people who were tired of rockets and had a very long piece of string",
    "today": "things here get into the sky by jumping, flying or being thrown",
    "needs": "a road that goes straight up, and somewhere for it to arrive",
}
H = W.frame([0.58, 0.72, 0.38], [0.72, -0.68, 0.14])
G0 = 456.0
A = H[:, 1]
RING = 962.0
N = 6


def spoke(e):
    """(up the cable, along the ring) at angle e."""
    return H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e), H[:, 2] * math.cos(e) - H[:, 0] * math.sin(e)


ANG = [math.tau * k / N + 0.2 for k in range(N)]


def cable(w, k):
    u, g = spoke(ANG[k])
    hue = W.TEAMS[k % 3]
    w.part = "cable"
    lo, hi = G0 + 150, RING - 46
    m = round((hi - lo) / 36)
    for i in range(m):
        z = lo + (hi - lo) * (i + 0.5) / m
        if abs(z - 722) < 24:
            continue
        for a, b in ((-11, 0), (11, 0)):
            w.plate(u * z + g * a + A * b, A, u, (6, 6, (hi - lo) / m * 0.94), hue)
        if i % 2:
            w.plate(u * z, A, g, (5, 5, 15), W.BLUE)
    w.part = "cable"                                             # past the top there is only the weight that holds it tight
    for i in range(3):
        w.plate(u * (RING + 58 + 30 * i), A, u, (7, 7, 27), hue)
    c = u * (RING + 160)
    for d in W.fibonacci(16):
        s, _ = W.tangent_pair(d)
        w.plate(c + d * 23, d, s, (18, 6, 18), hue)


def lift(w, k, z, side, up):
    """A car on the cable: round, three floors, with lights at the ends."""
    u, g = spoke(ANG[k])
    hue, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    c = u * z + g * 42 * side
    w.part = "lift"
    for h in range(3):
        for i in range(8):
            q = math.tau * (i + 0.5) / 8
            o = g * math.cos(q) + A * math.sin(q)
            w.plate(c + u * 23 * (h - 1) + o * 22, o, u, (17, 5, 20.5), trim if h == 1 and i % 2 else hue)
    for s in (-1, 1):
        for i in range(6):
            q = math.tau * i / 6
            o = g * math.cos(q) + A * math.sin(q)
            w.plate(c + u * 41 * s + o * 11, W.unit(u * s + o * 0.7), o, (12, 5, 19), W.BLUE if (s > 0) != up else trim)
        w.plate(c - g * 24 * side + u * 15 * s, A, g, (13, 8, 14), W.BLUE)


def halfway(w, k):
    """Nine floors of tea room."""
    u, g = spoke(ANG[k])
    hue = W.TEAMS[k % 3]
    w.part = "halfway"
    for r0, z, t, n in ((58, 704, 0.5, 14), (74, 720, 0.0, 16), (62, 736, 0.0, 14)):
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            o = g * math.cos(q) + A * math.sin(q)
            if abs(o @ g) > 0.90:
                continue                                         # the cars go through here
            w.plate(u * z + o * r0, W.unit(o - u * t), np.cross(u, o), (17, 7, math.tau * r0 / n * 0.92), hue if z == 720 else W.BLUE)
            w.plate(u * (z + 9) + o * (r0 - 22), u, np.cross(u, o), (26, 5, math.tau * (r0 - 22) / n * 0.92), W.BLUE if z != 736 else W.TEAMS[(k + 1) % 3])
            if z == 736 and i % 2:
                w.sow(u * 750 + o * 40, u, W.LEDGE)
    for i in range(4):
        q = math.tau * (i + 0.5) / 4
        o = g * math.cos(q) + A * math.sin(q)
        for j in range(3):                                       # sun sails on long arms
            w.plate(u * 720 + o * (96 + 26 * j), u, o, (4, 4, 24), W.BLUE)
        w.plate(u * 720 + o * 188, W.unit(u + o * 0.2), o, (46, 4, 52), hue)
        w.plate(u * 720 + o * 188 + u * 4, W.unit(u + o * 0.2), np.cross(u, o), (5, 4, 45), W.TEAMS[(k + 1) % 3])


def ring(w):
    m = 138
    R = 34.0
    corner = [(R * math.cos(q), R * math.sin(q)) for q in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4)]
    P = lambda e, r, z: spoke(e)[0] * (RING + r) + A * z
    for i in range(m):
        e0, e1 = math.tau * i / m, math.tau * (i + 1) / m
        near = min(abs(((e0 + e1) / 2 - a + math.pi) % math.tau - math.pi) for a in ANG)
        for j, (r, z) in enumerate(corner):
            a, b = P(e0, r, z), P(e1, r, z)
            w.part = "truss"
            w.plate((a + b) / 2, A, b - a, (9, 9, np.linalg.norm(b - a) * 0.94), W.TEAMS[j % 3] if j < 3 else W.TEAMS[0])
            if near < 0.055:
                continue
            r2, z2 = corner[(j + 1) % 4]
            a, b = P(e0, r, z), (P(e1, r2, z2) if (i + j) % 2 else P(e0, r2, z2))
            w.part = "brace"
            w.plate((a + b) / 2, np.cross(b - a, spoke(e0)[1]), b - a, (5, 5, np.linalg.norm(b - a) * 0.74), W.BLUE)
        if i % 3 == 1 and near > 0.12:                           # the sun panels, in pairs
            e = (e0 + e1) / 2
            u, g = spoke(e)
            hue = W.TEAMS[(i // 23) % 3]
            for s in (-1, 1):
                w.part = "arm"
                w.plate(P(e, 0, 58 * s), u, A, (6, 6, 50), W.BLUE)
                w.part = "panel"
                for q in range(3):
                    tilt = W.unit(u + g * 0.35)
                    w.plate(P(e, 0, (104 + 42 * q) * s), tilt, A, (74, 4, 38), hue if q % 2 == 0 else W.BLUE)
    for i in range(0, m, 6):                                     # rooms threaded on it
        e = math.tau * (i + 0.5) / m
        u, g = spoke(e)
        w.part = "room"
        for q in range(8):
            a = math.tau * (q + 0.5) / 8
            o = u * math.cos(a) + A * math.sin(a)
            for s in (-1, 1):
                w.plate(P(e, 0, 0) + o * 19 + g * 17 * s, o, g, (14.5, 5, 32), W.TEAMS[(i // 6) % 3] if q % 2 else W.BLUE)


def stop(w, k):
    """The top floor, and who has come to meet it."""
    u, g = spoke(ANG[k])
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    c = u * RING
    w.part = "stop"
    for z in (-1, 0, 1):
        r = 66 if z else 78
        for i in range(16):
            q = math.tau * (i + 0.5) / 16
            o = g * math.cos(q) + A * math.sin(q)
            if abs(o @ g) > 0.90:
                continue
            w.plate(c + u * 25 * z + o * r, W.unit(o + u * 0.5 * z), np.cross(u, o), (21, 7, math.tau * r / 16 * 0.92), trim if z == 0 else hue)
    for s in (-1, 1):                                            # a ship at each end of it
        w.part = "ship"
        p = c + A * 190 * s
        v = A * -s
        r = np.cross(u, v)
        w.plate(p - v * -76, u, v, (15, 15, 30), W.BLUE)
        for j, (y, wide) in enumerate(((50, 22), (22, 34), (-10, 38), (-42, 34))):
            for q in range(6):
                a = math.tau * (q + 0.5) / 6
                o = u * math.cos(a) + r * math.sin(a)
                w.plate(p + v * y + o * wide * 0.72, W.unit(o + v * (0.35 if j == 0 else 0)), v, (wide * 0.76, 6, 29), W.TEAMS[(k + 2) % 3] if (q + j) % 2 else trim)
        for z in (-1, 0, 1):
            w.plate(p - v * 70 + r * 17 * z, u, v, (13, 13, 24), hue)
        for z in (-1, 1):
            w.plate(p - v * 26 + r * 52 * z, u, W.unit(r * z - v * 0.5), (34, 5, 44), trim)


def town(w, k):
    """The ground floor: a quay, cranes, warehouses, and one very tall ticket office."""
    u, g = spoke(ANG[k])
    hue = W.TEAMS[k % 3]
    rng = np.random.default_rng(SEED + k)
    w.part = "tower"
    for h in range(6):
        r = 40 - 4.2 * h
        for i in range(8):
            q = math.tau * (i + 0.5) / 8
            o = g * math.cos(q) + A * math.sin(q)
            w.plate(u * (G0 + 14 + 25 * h) + o * r, W.unit(o + u * 0.16), u, (math.tau * r / 8 * 0.9, 7, 23.5), hue if (h + i) % 2 else W.BLUE)
    w.part = "town"
    n = 0
    for i in range(64):
        a, r = 2.39996 * i, 62 + 20.5 * math.sqrt(i)
        o = g * math.cos(a) + A * math.sin(a)
        d = W.unit(u * G0 + o * r)
        o = W.unit(o - d * (o @ d))
        t = np.cross(d, o)
        high = rng.uniform(16, 30) + max(0, 70 - 0.42 * r) * rng.uniform(0.4, 1.4)
        w.plate(d * (G0 - 6 + high / 2), o, d, (rng.uniform(16, 24), rng.uniform(15, 22), high), W.TEAMS[(k + i) % 3] if i % 3 == 0 else W.BLUE)
        if i % 3 == 1:
            w.plate(d * (G0 - 1 + high), o, t, (7, 24, 24), hue)
    w.part = "quay"
    for i in range(30):
        a = math.tau * i / 30
        o = g * math.cos(a) + A * math.sin(a)
        d = W.unit(u * G0 + o * 238)
        w.plate(d * (G0 - 8), W.unit(o - d * (o @ d) + d * 0.4), np.cross(d, o), (22, 16, 45), hue if i % 2 else W.BLUE)
    for i in range(5):                                           # and boats waiting to unload
        a = math.tau * i / 5 + 0.6 * k
        o = g * math.cos(a) + A * math.sin(a)
        d = W.unit(u * G0 + o * 292)
        f = np.cross(d, o)
        o = np.cross(f, d)
        w.part = "boat"
        w.plate(d * (G0 + 3), d, f, (25, 14, 66), W.TEAMS[(k + i) % 3])
        w.plate(d * (G0 + 4) + f * 42, d, f, (15, 12, 17), W.TEAMS[(k + i) % 3])
        w.plate(d * (G0 + 23) - f * 23, d, f, (18, 26, 13), W.BLUE)
        for z in range(3):
            w.plate(d * (G0 + 17) + f * (-7 + 14 * z), d, f, (19, 13, 12.5), W.TEAMS[(k + i + z) % 3])


def ground(w):
    U = np.array([spoke(a)[0] for a in ANG])
    swell = land.noise(SEED, 2.6)
    A = H[:, 1]
    m = 45
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            near = float(np.max(U @ d))
            k = float(np.asarray(swell(d)).ravel()[0])
            land_ = near < math.cos(0.72) and q < 0.75 or near < math.cos(0.72) and q > 2.4
            crest = not land_ and near < math.cos(0.60) and int((k + 5) * 5) % 5 == 0
            w.part = "land" if land_ else "sea"
            w.plate(d * (G0 - (12 if land_ else 20 - 5 * crest)), W.unit(d + o * (0.0 if land_ else 0.10 * math.sin(6 * k))), np.cross(A, o), (29, 12 if land_ else 6, math.tau * r / n * 0.95), W.TEAMS[0 if q < 1 else 1] if land_ and (i + j) % 3 else W.TEAMS[2] if crest else W.BLUE)
            if land_ and (i + 2 * j) % 2 == 0:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        cable(w, k)
        lift(w, k, 640 + 21 * (k % 3), 1, True)
        lift(w, k, 838 - 24 * (k % 3), -1, False)
        halfway(w, k)
        stop(w, k)
        town(w, k)
    ring(w)
    ground(w)
    land.first(w, "lift", "ship", "stop", "halfway", "cable", "tower", "truss", "panel", "arm", "room", "brace", "boat", "town", "quay", "land", "sea")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def by(e, r, z, e2, r2, z2, fov=84, up=None):
    return look(spoke(e)[0] * r + A * z, spoke(e2)[0] * r2 + A * z2, fov, spoke(e)[0] if up is None else up)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 46, "radius": 1070, "distance": 0.92, "centreOrigin": True, "fov": 60},
    "up": by(ANG[0] - 0.30, 540, 90, ANG[0], 800, 0, 90),
    "down": by(ANG[1] - 0.10, 900, 100, ANG[1] + 0.03, 520, 0, 88, spoke(ANG[1])[1]),
    "ring": by(ANG[2] - 0.62, 1040, 0, ANG[2] - 0.1, 950, 0, 86),
    "stop": by(ANG[3] - 0.32, 880, 160, ANG[3], 965, 30, 80),
    "quay": by(ANG[4] - 0.72, 560, 60, ANG[4], 560, 0, 78),
}
PARTS = {"nucleus": "Rockets", "membrane": "Orbits", "cytoplasm": ("Skyrocket", "layers"), "sky": "Controlroom"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Willow", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Rose", "element": "Mass", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Space", 5), ("Swallow", "Time", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
