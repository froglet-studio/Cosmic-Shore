"""Round plates of new ice, on a sea that will not keep still.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "madeanybatter"
SEED = 3630
NAME = "Nobody Has Made Any Batter"
DESCRIPTION = "When the sea starts to freeze it does not do it all at once, not if there are waves. First it goes greasy. Then there are bits, and the bits are knocked together until they stick, and then those get knocked together, and in the end there are thousands of round white pancakes, all the way to the edge of the world, going up and down. They have got turned-up edges. That is from bumping into one another. If the waves stopped for one night they would all be one thing by the morning, and you could walk on it. They have been trying for a week. There is a seal who has found the best one. Fly low over the top, and then go under, where they are blue and it is very quiet."
ORIGIN = {
    "maker": "a cold night, and waves",
    "today": "bits, and then plates, with turned-up edges",
    "needs": "one still night",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.27], [0.95, -0.13, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


SEA = 700.0


def swell(d):
    """Two swells, going different ways, over the whole sea."""
    return 34 * math.sin(7.0 * d[0] + 2.4 * d[1] + 0.6) + 22 * math.sin(6.2 * d[2] - 4.4 * d[1])


def lie(d):
    x, y = W.tangent_pair(d)
    e = 0.02
    a = W.unit(d + x * e) * (SEA + swell(W.unit(d + x * e))) - W.unit(d - x * e) * (SEA + swell(W.unit(d - x * e)))
    b = W.unit(d + y * e) * (SEA + swell(W.unit(d + y * e))) - W.unit(d - y * e) * (SEA + swell(W.unit(d - y * e)))
    n = W.unit(np.cross(a, b))
    n = n if n @ d > 0 else -n
    x = W.unit(x - n * (x @ n))
    return n, x, np.cross(n, x)


def open_water(d):
    """Three long leads where there is none, so that you can go down."""
    return any(abs(d @ v) < 0.075 and d @ c > 0.1 for v, c in LEADS)


LEADS = ((W.unit(np.array([0.3, 0.2, 1.0])), W.unit(np.array([1.0, 0.1, -0.3]))), (W.unit(np.array([1.0, 0.3, -0.4])), W.unit(np.array([0.3, 0.2, 0.9]))), (W.unit(np.array([0.2, 1.0, 0.3])), W.unit(np.array([-0.9, 0.1, -0.4]))))


def patch(d):
    return int(np.floor(1.5 * (math.sin(2.2 * d[0] + 1.0) + math.sin(2.7 * d[1]) + math.sin(2.4 * d[2] - 0.7)) + 3)) % 3


def pancake(w, c, n, x, y, r, hue, thick):
    m = max(6, round(math.tau * r / 40))
    w.part = "edge"                                               # the turned-up edge
    for j in range(m):
        a = math.tau * j / m
        e = x * math.cos(a) + y * math.sin(a)
        w.plate(c + e * r * 0.94 + n * 9, W.unit(e + n * 0.55), y * math.cos(a) - x * math.sin(a), (25, 9, math.tau * r / m * 0.94), W.BLUE)
    w.part = "ice"
    if r > 52:
        for j in range(6):
            a = math.tau * (j + 0.5) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.plate(c + e * r * 0.56, n, y * math.cos(a) - x * math.sin(a), (r * 0.46, thick, r * 0.56), hue)
        w.plate(c, n, x, (r * 0.58, thick, r * 0.58), hue)
    else:
        w.plate(c, n, x, (r * 1.2, thick, r * 1.2), hue)


def places():
    """Pancakes of all sizes that do not overlap, biggest first."""
    rng = np.random.default_rng(3630)
    out = []
    for r, tries in ((92, 260), (68, 900), (48, 2200), (32, 3600)):
        for _ in range(tries):
            d = W.unit(rng.normal(size=3))
            if open_water(d):
                continue
            if out:
                D_ = np.array([o[0] for o in out])
                far = np.arccos(np.clip(D_ @ d, -1, 1)) * SEA
                if (far < np.array([o[1] for o in out]) + r + 7).any():
                    continue
            out.append((d, r))
    return out


def ice(w):
    P = places()
    for i, (d, r) in enumerate(P):
        n, x, y = lie(d)
        rock = 0.10 * math.sin(3.7 * i)
        n2 = W.unit(n + x * rock + y * 0.10 * math.cos(2.9 * i))
        x2 = W.unit(x - n2 * (x @ n2))
        pancake(w, d * (SEA + swell(d)), n2, x2, np.cross(n2, x2), r, (A, B, C)[patch(d)], 12)
        if r > 80 and i % 2 == 0:
            w.sow(d * (SEA + swell(d)) + n2 * 10, n2, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])
    return P


def seal(w, d, turn, hue, size=1.0):
    n, x, y = lie(d)
    f = x * math.cos(turn) + y * math.sin(turn)
    s = np.cross(n, f)
    c = d * (SEA + swell(d)) + n * 10
    w.part = "seal"
    for i, (a, wide, h) in enumerate(((-62, 15, 9), (-38, 27, 14), (-10, 37, 18), (18, 35, 20), (43, 24, 27))):
        w.plate(c + size * (f * a + n * h), n, f, (wide * size, (h + 5) * size, 27 * size), hue)
    w.plate(c + size * (f * 62 + n * 46), W.unit(f + n * 0.4), s, (23 * size, 24 * size, 25 * size), hue)
    w.plate(c + size * (f * 78 + n * 44), f, s, (10 * size, 10 * size, 14 * size), W.BLUE)
    for z in (-1, 1):
        w.plate(c + size * (f * -80 + s * z * 13 + n * 9), n, W.unit(-f + s * z * 0.6), (14 * size, 5 * size, 27 * size), hue)
        w.plate(c + size * (f * 20 + s * z * 31 + n * 7), n, W.unit(s * z - f * 0.6), (14 * size, 5 * size, 31 * size), hue)


def under(w):
    """Light that comes down through the gaps, and who lives there."""
    w.part = "light"
    for k, (v, c) in enumerate(LEADS):
        x = W.unit(np.cross(v, c))
        c = W.unit(np.cross(x, v))
        for i in range(9):
            a = -1.05 + 2.1 * i / 8
            d = W.unit(c * math.cos(a) + x * math.sin(a))
            for g in range(4):
                w.plate(d * (672 - 42 * g) + v * 5 * math.sin(2 * i + g), v, d, (26 - 4 * g, 7, 38), C if k == 1 else A)
    w.part = "fish"
    for i in range(54):
        q = 2.4 * i
        lat = 0.5 * math.sin(1.7 * i)
        p = at(q, 545 + 50 * math.sin(2.3 * i), lat)
        f = frame(q)[1]
        w.plate(p, Y, f, (12, 20, 32), B if i % 3 else C)
        w.plate(p - f * 23, Y, f, (5, 22, 12), B if i % 3 else C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(4 * q + 6 * lat) < 0.6 else (A, 0))


def build(w):
    P = [d for d, r in places() if r > 80]
    top = sorted(P, key=lambda d: -(d @ W.unit(np.array([0.4, 0.75, 0.5]))))
    seal(w, top[0], 0.7, C if patch(top[0]) != 2 else B, 1.0)
    for i, d in enumerate(P[5:26:7]):
        seal(w, d, 1.3 * i, B if patch(d) != 1 else A, 0.8)
    under(w)
    ice(w)
    core(w)
    air.fill(w, "flake", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "seal", "fish", "edge", "ice", "light", "core")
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
    "whole": look(eye(0.8, 860, 620), Y * 0, 106, Y),
    "low": look(eye(2.0, 700, 440), eye(2.8, 640, 330), 106, eye(2.3, 1, 0.55)),
    "under": look(eye(3.6, 560, 60), eye(4.5, 610, 130), 110, eye(4.0, 1, 0)),
    "lead": look(W.unit(np.array([1.0, 0.1, -0.3])) * 900, W.unit(np.array([1.0, 0.1, -0.3])) * 500, 106, Y),
    "seal": look(W.unit(np.array([0.4, 0.75, 0.5])) * 930 + X * 130, W.unit(np.array([0.4, 0.75, 0.5])) * 700, 96, Y),
    "up": look(eye(5.2, 480, -40), eye(5.4, 720, 180), 112, Y),
}
PARTS = {"nucleus": "Bakes", "membrane": "Scales", "cytoplasm": ("Rink", "even"), "sky": "Backintheday"}
FLORA = [
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "BubbleCoral", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hammerhead", "Mass", 2), ("Tursiops", "Space", 2), ("FeatherStar", "Time", 4), ("Heterocentrotus", "Charge", 4), ("Puffer", "Time", 4))]
HIVES = []
