"""The sea going up into the cloud in six places, all of it one sheet of water.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "uptheygo"
SEED = 3231
NAME = "That Is Not Rain, Look Which Way It Is Going"
DESCRIPTION = "First there is a dark round place on the water with a ring of spray. Then a bit of the cloud comes down to see what it is. Then there is a long leaning pipe between the two of them, no wider than a house, and as tall as the sky, and quite hollow, and the water in it is going up. There are six of them this morning. A sailor will tell you that they only want to be left alone. The fishing boat is turning round. The one next to it was not quick enough, and has landed a mile from here with a full catch and no idea how. Go in at the bottom where the sea lifts, and up the inside, round and round, and you come out in the cloud."
ORIGIN = {
    "maker": "warm sea under cold cloud, and a little turn to begin with",
    "today": "six of them at once, holding up the sky",
    "needs": "a floor and a ceiling that are the same sheet",
}
G0 = 456.0
SEA, SKY = 474.0, 1066.0
H = W.frame([0.30, 0.86, 0.41], [0.88, -0.20, -0.43])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

AXES = [W.unit(np.asarray(a, float)) for a in ((1, 0.25, 0.1), (-0.95, 0.35, 0.25), (0.15, 1, -0.3), (-0.1, -1, 0.35), (0.2, 0.15, 1), (-0.25, -0.2, -1))]


def spout(k):
    """Rings of it from the sea to the cloud: (middle, way up, radius)."""
    d = AXES[k]
    x, y = W.tangent_pair(d)
    thin = 44 + 9 * (k % 3)
    out = []
    for s in np.linspace(0, 1, 34):
        if s < 0.2:                                               # the sea, humping up
            f = s / 0.2
            rad = thin + 15 + (215 - thin - 15) * (1 - f) ** 1.7
            r = SEA + 52 * f ** 2.2
        elif s < 0.72:
            f = (s - 0.2) / 0.52
            rad = thin + 15 * (1 - f) ** 2 + 24 * f ** 3
            r = SEA + 52 + (890 - SEA - 52) * f
        else:                                                     # the cloud, reaching down
            f = (s - 0.72) / 0.28
            rad = thin + 24 + (330 - thin - 24) * f ** 1.9
            r = 890 + (SKY - 890) * math.sin(f * math.pi / 2)
        bend = 58 * math.sin(math.pi * min(1, max(0, (r - SEA) / (SKY - SEA)))) * (1 if k % 2 else -1)
        curl = 26 * math.sin(math.tau * (r - SEA) / (SKY - SEA))
        out.append((d * r + x * bend + y * curl, rad))
    return d, x, y, out


def spouts(w):
    for k in range(6):
        d, x, y, rings = spout(k)
        for g in range(len(rings) - 1):
            (a, r1), (b, r2) = rings[g], rings[g + 1]
            rr = (r1 + r2) / 2
            n = max(9, round(math.tau * rr / 46))
            tall = math.hypot(np.linalg.norm(b - a), r2 - r1)
            for i in range(n):
                q = math.tau * i / n + 0.23 * g * (1 if k % 2 else -1)
                o = x * math.cos(q) + y * math.sin(q)
                p1, p2 = a + o * r1, b + o * r2
                v = p2 - p1
                t = y * math.cos(q) - x * math.sin(q)
                c = (p1 + p2) / 2
                if np.linalg.norm(p1 - p2) < 4 or np.linalg.norm(c) > SKY + 18:
                    continue
                band = (i * 5 // n + (g // 3 if g > 8 else 0)) % 5 if g > 6 else 9
                w.part = "foot" if g < 7 else "pipe" if g < 24 else "cloud"
                hue = (A if (g % 3) else W.BLUE) if g < 7 else ((C, W.BLUE, C, A, B)[band] if g < 24 else (B if g % 3 else C))
                w.plate(c, np.cross(t, v), v, (math.tau * rr / n * 0.95, 9, tall * 0.97), hue)
        w.part = "spray"                                          # and the ring of spray round its foot
        for i in range(26):
            q = math.tau * i / 26
            o = x * math.cos(q) + y * math.sin(q)
            e = W.unit(d * SEA + o * (178 + 16 * (i % 3)))
            v = W.unit(e * 0.8 + o * 0.5 + (y * math.cos(q) - x * math.sin(q)) * 0.6)
            w.plate(e * (SEA + 84 + 10 * (i % 2)), np.cross(v, e), v, (11, 6, 56), C if i % 3 else W.BLUE)


def water(w):
    """The rest of the sea, with a swell on it."""
    w.part = "sea"
    rows = 30
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        n = max(6, round(math.tau * SEA * math.cos(lat) / 58))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            e = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            if max(e @ d for d in AXES) > math.cos(0.445):
                continue
            h = math.sin(7 * lat + 3 * math.sin(2 * q))
            w.plate(e * (SEA + 7 * h), e - Y * 0.20 * math.cos(7 * lat + 3 * math.sin(2 * q)) * math.cos(lat), Z * math.cos(q) - X * math.sin(q),
                    (math.pi * SEA / rows * 0.95, 9, math.tau * SEA * math.cos(lat) / n * 0.95), A if h > 0.62 else W.BLUE)


def boat(w, d, f, K, hue, trim, lift=0.0, up=None):
    u = W.unit(d if up is None else up)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda a, b, c: d * (SEA + 14 + lift) + (s * a + f * b + u * c) * K
    w.part = "boat"
    for g in range(7):
        b = -54 + 18 * g
        wide = 25 * (1 - max(0, (g - 3) / 3.6) ** 2)
        for z in (-1, 1):
            w.plate(P(z * wide, b, 12), s * z - u * 0.35, f, (24 * K, 5 * K, 18.5 * K), hue)
        w.plate(P(0, b, 7), u, f, (max(6, wide * 1.5) * K, 5 * K, 18 * K), W.BLUE)
    w.plate(P(0, -22, 40), f, u, (30 * K, 26 * K, 34 * K), W.BLUE)
    w.plate(P(0, -22, 60), u, f, (38 * K, 5 * K, 38 * K), trim)
    w.plate(P(0, 10, 58), s, u, (5 * K, 5 * K, 82 * K), trim)
    v = W.unit(f * 0.8 + u * 0.6)
    w.plate(P(0, 34, 60), s, v, (5 * K, 5 * K, 62 * K), trim)
    for g in range(3):
        w.plate(P(0, 32 + 6 * g, 34 + 11 * g), s, u, (15 * K, 4 * K, 10 * K), trim)


def fleet(w):
    spots = []
    for e in np.asarray(W.fibonacci(260), float):
        near = max(e @ d for d in AXES)
        if near < math.cos(0.60) and all(e @ q < 0.62 for q in spots):
            spots.append(e)
    for k, e in enumerate(spots[:8]):
        away = min(AXES, key=lambda d: -(e @ d))
        f = e - away * (e @ away) if False else -(away - e * (e @ away))
        boat(w, e, f, 1.25, (B, C, A)[k % 3], (C, B, B)[k % 3])
        w.part = "people"
        person(w, e * (SEA + 24) + W.unit(f) * 34, e, -f, (C, A, C)[k % 3], (A, C, B)[k % 3], (2.6, 1.6), 0.62)
    d, x, y, rings = spout(4)                                     # the one that was not quick enough
    c, rad = rings[17]
    e = W.unit(c)
    m = W.unit(c + x * 112)
    boat(w, m, y, 1.0, C, B, np.linalg.norm(c) - SEA, up=W.unit(e * 0.75 + x * 0.66))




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
    ball(w, 24, 8, lambda lat, q: (W.BLUE, -14))


def beds_(w):
    k = 0
    for e in np.asarray(W.fibonacci(200), float):
        if max(e @ d for d in AXES) < math.cos(0.50):
            w.sow(e * (SEA + 6), e, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
            k += 1


def build(w):
    fleet(w)
    spouts(w)
    water(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "boat", "pipe", "foot", "cloud", "spray", "sea", "core")
    beds_(w)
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




_d, _x, _y, _r = spout(4)
_e, _u, _v, _q = spout(2)
SHOTS = {
    "whole": look(W.unit(_d + _x * 1.1) * 1090, _d * 540, 104, _d),
    "foot": look(W.unit(_d + _x * 0.62 + _y * 0.2) * 640, _r[14][0], 104, _d),
    "inside": look(_r[8][0], _r[17][0], 112, _x),
    "cloud": look(W.unit(_e + _u * 0.55) * 930, _q[20][0], 106, _e),
    "sea": look(W.unit(AXES[0] + AXES[2] * 0.95 + AXES[4] * 0.6) * 700, AXES[0] * 640, 110, W.unit(AXES[0] + AXES[2])),
    "boat": look(_r[17][0] + _x * 250 + _y * 150, _r[17][0] + _x * 90, 92, _d),
}
PARTS = {"nucleus": "Storm", "membrane": "Onlyashower", "cytoplasm": ("Airdrop", "streams"), "sky": "Moonroad"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "SeaGrapes", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaHolly", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Fregata", "Space", 4), ("Megaptera", "Mass", 2), ("Hymenocera", "Time", 4), ("Parthenope", "Charge", 4), ("SlipperLobster", "Charge", 4))]
HIVES = []
