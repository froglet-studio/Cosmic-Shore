"""It may clear up later.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "threehundredyears"
SEED = 3049
NAME = "It Has Been Raining for Three Hundred Years"
DESCRIPTION = "The core is a very big planet with no ground. It is weather all the way down. The wind blows one way in one band and the other way in the next, and they have been rubbing along the edges for longer than anybody has been looking, and where they rub it curls. In the south there is a storm. It is wider than the world that you come from, and it stands up out of the clouds like a stadium, and somebody first wrote it down three hundred years ago, and it has not stopped. In the middle of it, where it is quite calm, there is a person with an umbrella. Fly along a band with the wind behind you, and up over the wall, and down into the eye."
ORIGIN = {
    "maker": "gas, turning very fast, with nothing to stand in its way",
    "today": "the core is one hard thing here and all of it goes round together",
    "needs": "bands that slide past each other, and time",
}
G0 = 462.0
H = W.frame([0.24, 0.38, 0.89], [-0.16, 0.92, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

BIG = (0.35, -0.38, 168.0, 235.0)
#        round, up, how wide, how tall, which way
STORMS = [BIG + (1,), (1.75, 0.42, 74.0, 120.0, -1), (2.75, -0.62, 62.0, 96.0, 1), (3.55, 0.12, 88.0, 150.0, -1), (4.5, -0.30, 58.0, 90.0, 1), (5.15, 0.55, 70.0, 116.0, -1), (4.9, -0.95, 52.0, 84.0, 1), (1.35, -0.80, 50.0, 80.0, 1)]
BAND = 12


def on(a, e):
    return (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)


def curl(a, e):
    """Which band is really here, once the edges have been rubbed into curls."""
    x = (e / math.pi + 0.5) * BAND
    edge = abs((x % 1) - 0.0)
    return x + 0.34 * math.sin(7 * a + 2.4 * math.floor(x) + 2.2 * math.sin(3 * a)) * math.exp(-abs(e) * 0.9)


def bands(w):
    w.part = "band"
    m = 48
    for i in range(m):
        e = math.pi * (i + 0.5) / m - math.pi / 2
        n = max(6, round(math.tau * G0 * math.cos(e) / 52))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            d = on(a, e)
            if any(d @ on(q[0], q[1]) > math.cos(math.atan(q[2] * 1.45 / G0)) for q in STORMS):
                continue
            x = curl(a, e)
            b = int(math.floor(x))
            mid = (x % 1) - 0.5
            t = W.unit(np.cross(Y, d))
            lift = 40 * (0.25 - mid * mid) * 4 if b % 2 else 4
            way = 1 if b % 2 else -1
            g = W.unit(t + np.cross(d, t) * 0.30 * math.cos(7 * a + 2.4 * b) * way)
            w.plate(d * (G0 + lift), W.unit(d - np.cross(d, t) * -0.6 * mid * (b % 2)), g, (math.pi * G0 / m * 0.88, 9, math.tau * G0 * math.cos(e) / n * 0.95), (W.BLUE, A, W.BLUE, B, W.BLUE, C)[b % 6])


def storm(w, a, e, wide, tall, way):
    d = on(a, e)
    s, f = W.unit(np.cross(Y, d)), None
    f = np.cross(d, s)
    w.part = "storm"
    step = 25 if wide > 100 else 20
    rows = round(wide * 1.62 / step)
    for i in range(rows):
        r = step * (i + 0.9)
        x = r / wide
        h = tall * math.exp(-((x - 0.62) / 0.30) ** 2) + 12
        slope = -2 * (x - 0.62) / 0.09 * (h - 12) / wide
        n = max(6, round(math.tau * r / (40 if wide > 100 else 30)))
        for j in range(n):
            b = way * (math.tau * j / n + 1.5 * math.log(1 + i))
            c = s * math.cos(b) * 1.28 + f * math.sin(b) * 0.86
            o = W.unit(c)
            g = np.cross(d, o) * way
            arm = (math.tau * j / n * 4 / math.tau) % 1
            k = 1 / math.sqrt(1 + slope * slope)
            hue = C if arm < 0.52 else W.BLUE if arm < 0.80 else B
            if way < 0:
                hue = A if arm < 0.42 else W.BLUE
            w.plate(d * (G0 + h) + c * r, W.unit(d - o * slope), W.unit(g + (o + d * slope) * 0.10), (min(64, step / k * 0.90), 9, math.tau * r / n * 0.92), hue)


def rain(w):
    w.part = "rain"
    for q in STORMS[:4]:
        d = on(q[0], q[1])
        s, f = W.tangent_pair(d)
        for i in range(34 if q[2] > 100 else 12):
            b = 2.39996 * i
            r = q[2] * (0.7 + 0.8 * ((i * 0.618) % 1))
            p = d * (G0 + q[3] + 60 + 90 * ((i * 0.382) % 1)) + (s * math.cos(b) + f * math.sin(b)) * r
            w.plate(p, f, W.unit(d + s * 0.45), (6, 6, 42), A if i % 3 else W.BLUE)
    w.part = "bolt"
    for q in (STORMS[0], STORMS[3], STORMS[1]):
        d = on(q[0], q[1])
        s, f = W.tangent_pair(d)
        for k in range(3 if q[2] > 100 else 1):
            b = 2.2 * k + 0.8
            o = s * math.cos(b) + f * math.sin(b)
            p = d * (G0 + q[3] + 330) + o * q[2] * 1.5
            for i in range(6):
                q2 = p - d * 52 + (o if i % 2 else -o) * (34 if i % 3 else 12)
                v = q2 - p
                w.plate((p + q2) / 2, np.cross(o, d), v, (13 - i, 7, np.linalg.norm(v)), C)
                p = q2


def calm(w):
    d = on(BIG[0], BIG[1])
    s, f = W.tangent_pair(d)
    c = d * (G0 + 14)
    w.part = "people"
    person(w, c, d, f, A, B, (2.9, 0.3), 1.0)
    w.part = "umbrella"
    side = np.cross(d, f)
    t = c + d * 112 + side * 19 * 0.6
    w.plate(t + d * 8, f, d, (6, 6, 52), W.BLUE)
    for i in range(3):
        g = (0.30, 0.78, 1.22)[i]
        for j in range(8):
            y = math.tau * j / 8
            o = s * math.cos(y) + f * math.sin(y)
            x = 62 * math.sin(g)
            w.plate(t + d * (62 * math.cos(g) - 26) + o * x, W.unit(d * math.cos(g) + o * math.sin(g)), np.cross(d, o), (29, 6, math.tau * x / 8 * 0.9), A if j % 2 else W.BLUE)


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    calm(w)
    for q in STORMS:
        storm(w, *q)
    rain(w)
    bands(w)
    land.first(w, "people", "umbrella", "storm", "bolt", "rain", "band")
    beds(w, G0 + 46)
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


EYE = on(BIG[0], BIG[1])
S, F = W.tangent_pair(EYE)
SHOTS = {
    "whole": look(on(0.55, -0.12) * 1120, X * 0, 82, Y),
    "wall": look(EYE * 860 + S * 330 - F * 120, EYE * 590, 92, EYE),
    "eye": look(EYE * 800 + F * 60, EYE * 480, 88, S),
    "along": look(on(2.1, 0.10) * 620, on(2.75, 0.06) * 560, 102, on(2.3, 0.1)),
    "other": look(on(4.2, 0.30) * 1000, X * 0, 90, Y),
    "above": look(Y * 1090, X * 0, 84, X),
}
PARTS = {"nucleus": "Storm", "membrane": "Cilia", "cytoplasm": ("Rain", "streams"), "sky": "Barometer"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ray", "Mass", 4), ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Silkmoth", "Time", 3))]
HIVES = []
