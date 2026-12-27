"""The storm is over. This is what is left of it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mammatus"
SEED = 2731
NAME = "The Sky Hanging Down"
DESCRIPTION = "Now and then, behind a big storm, the underside of the cloud sags and comes down in pouches, hundreds of them, row behind row, as smooth as eggs. Here they go all the way round. The sun is very low on one side and has got in underneath, and on that side every one of them is lit orange from below, and then purple, and then it goes over into blue where the rain still is. On the core there is nothing but long grass, all leaning the same way, and one small house with a light on. Fly up between the pouches and weave along a row."
ORIGIN = {
    "maker": "cold wet air, sinking slowly out of the bottom of a storm",
    "today": "the sky here is far off and flat, and nothing hangs from it",
    "needs": "a cloud too heavy for itself, and a low sun",
}
G0 = 456.0
H = W.frame([0.38, 0.22, 0.90], [0.18, 0.92, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SUN = W.unit(X * 0.94 + Y * 0.10)
ROOF = 1090.0


def spots():
    """In bent rows, close, no two the same size."""
    out = []
    for i in range(9):
        lat = -1.18 + 2.36 * (i + 0.5) / 9
        n = max(4, round(21 * math.cos(lat)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n + 0.10 * math.sin(3 * lat + j)
            e = lat + 0.055 * math.sin(3 * a + i)
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
            out.append((d, 0.82 + 0.30 * abs(math.sin(2.3 * j + 1.9 * i)), i, j))
    return out


SPOTS = spots()


def light(d, n):
    """The sun gets under it: what faces the sun is orange, what turns away is purple, and round the far side it is raining."""
    s = d @ SUN
    if s > -0.10:
        return C if n @ SUN > (0.10 - 0.55 * s) else B if s < 0.75 or n @ SUN > -0.35 else C
    if s > -0.45:
        return B if n @ SUN > 0.05 else A
    return A if n @ SUN > -0.2 else W.BLUE


def pouches(w):
    w.part = "pouch"
    for d, big, i, j in SPOTS:
        s, f = W.tangent_pair(d)
        wide, deep = 128 * big, 178 * big
        for r, (q, m) in enumerate(((1.45, 13), (1.08, 12), (0.70, 9), (0.33, 5))):
            o, h = math.sin(q) ** 0.9 * wide, math.cos(q) * deep
            up = 1.45 - 0.42 * (r + 1)
            for k in range(m):
                a = math.tau * (k + 0.5 * (r % 2)) / m
                e = s * math.cos(a) + f * math.sin(a)
                n = W.unit(e * math.sin(q) * deep - d * math.cos(q) * wide)
                t = W.unit(-d * math.sin(q) * deep - e * math.cos(q) * wide)
                long = 0.40 * (wide + deep) / 2
                w.plate(d * (ROOF - h) + e * o, n, t, (math.tau * o / m * 0.92, 9, long * 0.90), light(d, n))
        w.plate(d * (ROOF - deep - 2), d, s, (36 * big, 9, 36 * big), light(d, -d))


def rain(w):
    """Still coming down, over there."""
    w.part = "rain"
    for k, o in enumerate(W.fibonacci(150)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if d @ SUN > -0.62:
            continue
        v = W.unit(d + np.cross(Y, d) * 0.16)
        for i in range(7):
            r = 500 + 58 * i + 23 * (k % 2)
            w.plate(W.unit(d + np.cross(Y, d) * 0.16 * (i / 7)) * r, W.tangent_pair(d)[0], v, (6, 6, 38), A if k % 3 else W.BLUE)


def grass(w):
    w.part = "grass"
    for k, o in enumerate(W.fibonacci(560)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if d @ HOUSE > 0.975:
            continue
        wind = W.unit(np.cross(Y + X * 0.2, d))
        wave = 0.5 + 0.5 * math.sin(9 * math.atan2(d @ Z, d @ X) + 5 * (d @ Y))
        t = W.unit(d + wind * (0.45 + 0.75 * wave))
        long = 34 + 30 * (1 - wave)
        lit = d @ SUN > 0.25
        for z in (-1, 1):
            q = np.cross(d, wind)
            w.plate(d * (G0 + 1) + t * long / 2 + q * z * 9, np.cross(q, t), W.unit(t + q * z * 0.2), (8, 5, long), C if lit and wave < 0.42 else B if wave < 0.30 else W.BLUE)


HOUSE = W.unit(X * 0.55 + Z * 0.70 + Y * 0.45)


def house(w):
    w.part = "house"
    d = HOUSE
    f = W.unit(SUN - d * (SUN @ d))
    s = np.cross(d, f)
    c = d * (G0 - 6)
    for z in (-1, 1):
        for h in (22, 62):
            for x in (-1, 0, 1):
                if not (z == 1 and x == 0 and h == 22):
                    w.plate(c + f * z * 52 + s * x * 42 + d * h, f, d, (40, 9, 38), W.BLUE)
            w.plate(c + s * z * 66 + d * h, s, f, (38, 9, 96), W.BLUE)
        for i in range(2):
            w.plate(c + d * (92 + 26 * i) + f * z * (40 - 27 * i), W.unit(f * z + d * 0.95), s, (36, 9, 150), B)
        w.plate(c + f * 59 + s * z * 42 + d * 58, f, d, (17, 7, 17), C)
    w.plate(c + d * 138 - s * 42, s, d, (18, 18, 52), B)
    for i in range(6):                                           # smoke, going the way the grass goes
        g = W.unit(np.cross(Y + X * 0.2, d))
        w.plate(c + d * (176 + 24 * i) - s * 42 + g * 6 * i * i, s, W.unit(d + g * 0.36 * i), (14 + 3 * i, 9, 26), W.BLUE)
    e = W.unit(c + f * 150 - s * 30)
    g = W.unit(SUN - e * (SUN @ e))
    person(w, e * (G0 - 4), e, g, A, B, (0.3, 2.35), 1.2)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    house(w)
    pouches(w)
    grass(w)
    rain(w)
    core(w)
    land.first(w, "people", "house", "pouch", "rain", "grass", "core")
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
    "whole": look(SUN * 560 - Y * 60 + Z * 240, -SUN * 300 + Z * 760, 104, Y),
    "row": look(W.unit(X * 0.7 + Z * 0.7) * 860, W.unit(Z - X * 0.25) * 930, 98, W.unit(X * 0.7 + Z * 0.7)),
    "house": look(HOUSE * 620 + W.unit(np.cross(HOUSE, SUN)) * 330, HOUSE * 640 - W.unit(np.cross(HOUSE, SUN)) * 200, 100, HOUSE),
    "edge": look(W.unit(Z + X * 0.05) * 700, W.unit(Z - X) * 900, 100, Z),
    "rain": look(W.unit(Z - X * 0.6) * 640, -SUN * 800, 98, Y),
    "up": look(HOUSE * 560 + SUN * 90, HOUSE * 1100 + SUN * 240, 102, Y),
}
PARTS = {"nucleus": "Storm", "membrane": "Weatherworks", "cytoplasm": ("Rain", "layers"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Firefly", "Charge", 5), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
