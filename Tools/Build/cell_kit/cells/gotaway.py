"""Will somebody please turn it off.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "gotaway"
SEED = 2647
NAME = "It Has Got Away from Them"
DESCRIPTION = "There was a very small fire in a very small bin. The fire crew put the hose on, and turned the tap all the way, and now the hose has the fire crew. It is thrashing right round the sky and back on itself with water coming out of the end of it, and three of them are still hanging on. The others are running after it with their arms up. The bin is still on fire, just a little, and somebody is toasting something on it. Fly along the hose from the tap to the end, and then out through the water."
ORIGIN = {
    "maker": "the brigade, on the first day with the new pump",
    "today": "long things here swim, and know where they are going",
    "needs": "a tap, a hose, and somebody standing next to the tap",
}
G0 = 456.0
H = W.frame([0.12, 0.72, -0.68], [0.96, 0.10, 0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def hose(t):
    """Off the tap, along the ground, up, and then wherever it likes."""
    a = -0.5 + 1.50 * math.tau * t + 0.30 * math.sin(math.tau * 3.1 * t)
    lat = 1.12 - 1.05 * t + (0.52 * math.sin(math.tau * 2.6 * t)) * min(1, 4 * t)
    r = 490 + 300 * min(1.0, 3.2 * t) ** 1.4 + 125 * math.sin(math.tau * 4.3 * t + 0.6) * min(1, 5 * t)
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)) * r


def even(step):
    m = 3000
    q = np.array([hose(i / m) for i in range(m + 1)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    n = int(d[-1] / step)
    return [float(np.interp(d[-1] * (i + 0.5) / n, d, np.arange(m + 1) / m)) for i in range(n)], d[-1] / n


T, STEP = even(42)


def frame(t):
    p, v = hose(t), W.unit(hose(min(1.02, t + 0.001)) - hose(t - 0.001))
    o = W.unit(p - v * (p @ v))
    return p, v, o, np.cross(v, o)


def pipe(w):
    w.part = "hose"
    for i, t in enumerate(T):
        p, v, o, s = frame(t)
        r = 30 + 5 * math.sin(i * 0.9)                           # it is bulging
        for j in range(6):
            b = math.tau * (j + 0.5 * (i % 2)) / 6
            d = o * math.cos(b) + s * math.sin(b)
            w.plate(p + d * r, d, v, (29, 10, STEP * 0.86), W.BLUE if i % 9 == 4 else C)
    w.part = "end"
    p, v, o, s = frame(T[-1])
    for i in range(5):                                           # the brass end
        r = (44, 40, 34, 29, 26)[i]
        for j in range(8):
            b = math.tau * j / 8
            d = o * math.cos(b) + s * math.sin(b)
            w.plate(p + v * (40 + 27 * i) + d * r, d, v, (math.tau * r / 8 * 0.93, 10, 25), A if i in (0, 4) else B)
    w.part = "water"
    top = p + v * 180
    for k in range(34):                                          # and what comes out of it
        b = 2.39996 * k
        q = 0.62 * math.sqrt((k + 0.5) / 34)
        d = W.unit(v + (o * math.cos(b) + s * math.sin(b)) * q)
        for i in range(20):
            x = 16 + 40 * i + 11 * (k % 3)
            c = top + d * x - W.unit(top) * 0.00068 * x * x
            if not 470 < np.linalg.norm(c) < 1100:
                break
            e = W.unit(d - W.unit(top) * 0.00136 * x)
            w.plate(c, W.unit(np.cross(e, o + s * 0.2)), e, (13 + 0.02 * x, 8, 34), A if (i + k) % 5 else W.BLUE)


def tap(w):
    """The tap, and a wheel on it that nobody is standing next to."""
    w.part = "tap"
    d = W.unit(hose(0.0))
    s, f = W.tangent_pair(d)
    c = d * (G0 - 6) - W.unit(hose(0.004) - hose(0.0)) * 78
    for i in range(6):
        r = (54, 40, 40, 40, 46, 34)[i]
        for j in range(8):
            b = math.tau * j / 8
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(c + d * (14 + 27 * i) + q * r, q, d, (math.tau * r / 8 * 0.93, 13, 25), B)
    for j in range(12):
        b = math.tau * j / 12
        q = s * math.cos(b) + f * math.sin(b)
        w.plate(c + d * 196 + q * 62, d, f * math.cos(b) - s * math.sin(b), (15, 15, 30), A)
        if j % 3 == 0:
            w.plate(c + d * 196 + q * 28, d, q, (11, 11, 48), A)
    w.plate(c + d * 184, s, d, (18, 18, 30), A)


def crew(w):
    w.part = "people"
    K = 1.75
    for t, lean in ((0.34, 1.0), (0.62, -1.0), (0.90, 1.0)):     # still hanging on, streaming out behind
        p, v, o, s = frame(t)
        u = W.unit(v * 0.9 - o * 0.5 + s * 0.3 * lean)           # feet away from the way it is going
        f = W.unit(o - u * (o @ u))
        x = np.cross(u, f)
        c = p + o * 58 - u * 132 * K * 0.9
        P = lambda a, b, h: c + (x * a + f * b + u * h) * K
        for z in (-1, 1):
            w.plate(P(z * 9 + z * 6, 0, 22), f, W.unit(u - x * z * 0.30), (12 * K, 12 * K, 40 * K), W.BLUE)
            w.plate(P(z * 13, 0, 106), f, W.unit(u - x * z * 0.2), (9 * K, 9 * K, 42 * K), B)
        w.plate(P(0, 0, 62), f, u, (28 * K, 16 * K, 34 * K), B)
        w.plate(P(0, 6, 90), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
        w.plate(P(0, 2, 102), W.unit(u - f * 0.3), f, (24 * K, 8 * K, 32 * K), A)
    for i, t in enumerate((0.10, 0.17, 0.25, 0.43, 0.50, 0.57, 0.75, 0.82)):   # and the rest, underneath
        p, v, o, s = frame(t)
        d = W.unit(p + s * 170 * (-1) ** i)
        f = W.unit(v - d * (v @ d))
        person(w, d * (G0 - 4), d, f, B, A, ((2.4, 1.6), (2.6, 2.6), (1.4, 2.5))[i % 3], K)


def bin_(w):
    w.part = "bin"
    d = W.unit(-Y * 0.35 + X * 0.8 - Z * 0.5)
    s, f = W.tangent_pair(d)
    c = d * (G0 - 5)
    for i in range(4):
        r = 34 + 5 * i
        for j in range(9):
            b = math.tau * (j + 0.5 * (i % 2)) / 9
            q = s * math.cos(b) + f * math.sin(b)
            w.plate(c + d * (15 + 26 * i) + q * r, q, d, (math.tau * r / 9 * 0.92, 8, 24), A)
    for k in range(9):                                           # the fire, still going
        b = 2.4 * k
        q = s * math.cos(b) + f * math.sin(b)
        for i in range(3):
            w.plate(c + d * (122 + 30 * i - 5 * (k % 3)) + q * (30 - 9 * i) * (0.4 + 0.6 * (k % 2)), q, W.unit(d + q * (0.3 - 0.35 * i)), (20 - 5 * i, 9, 28), C)
    w.part = "people"
    K = 1.75
    e = W.unit(d * G0 + s * 150)
    g = W.unit(-s - e * (-s @ e))
    person(w, e * (G0 - 4), e, g, B, A, (1.35, 0.3), K)
    x = np.cross(e, g)
    w.plate(e * (G0 - 4) + (e * 84 + g * 62) * K, x, W.unit(g + e * 0.12), (6, 6, 70), W.BLUE)
    w.plate(e * (G0 - 4) + (e * 90 + g * 92) * K, x, g, (30, 12, 30), A)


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
    """Wet cobbles."""
    ball(w, 34, 12, lambda lat, q: ((A, 2) if (int((lat + math.pi / 2) / math.pi * 34) * 7 + int(q * 9)) % 13 == 0 else (W.BLUE, 0)))


def build(w):
    crew(w)
    bin_(w)
    tap(w)
    pipe(w)
    core(w)
    land.first(w, "people", "bin", "tap", "end", "hose", "water", "core")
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


def by(t, side, up, back, ahead=120, fov=92):
    p, v, o, s = frame(t)
    return look(p + s * side + o * up - v * back, p + v * ahead, fov, o)


TIP = frame(T[-1])
BIN = W.unit(-Y * 0.35 + X * 0.8 - Z * 0.5)
SHOTS = {
    "whole": look(W.unit(W.unit(TIP[0]) + Y * 0.75) * 1100, X * 0, 94, Y),
    "end": look(TIP[0] - TIP[1] * 60 + TIP[2] * 90 + TIP[3] * 330, TIP[0] + TIP[1] * 300, 98, TIP[2]),
    "tap": look(W.unit(hose(0.0)) * 800 + X * 260, W.unit(hose(0.0)) * 500, 88, Y),
    "hanging": by(0.62, 260, 120, 260),
    "chase": look(W.unit(hose(0.5)) * 600 + Y * 330, hose(0.56) * 0.9, 98, W.unit(hose(0.5))),
    "bin": look(BIN * 640 + W.tangent_pair(BIN)[1] * 270, BIN * 530, 84, BIN),
}
PARTS = {"nucleus": "Meander", "membrane": "Roots", "cytoplasm": ("Boat", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Firefly", "Charge", 5), ("Ram", "Mass", 3), ("Swallow", "Time", 4))]
HIVES = []
