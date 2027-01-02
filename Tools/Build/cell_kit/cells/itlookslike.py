"""One of each kind of cloud, stacked by how high up they live.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itlookslike"
SEED = 3560
NAME = "It Looks Like Rain"
DESCRIPTION = "They do all have names. The flat grey one at the bottom that sits on the hills is one, and then there are the fat white ones, and if you look they are all quite flat underneath, and all at the same height, as if they were standing on a sheet of glass. Above that there is the one that is like the back of a mackerel, and a mackerel sky means rain. And at the very top are the thin ones with hooks on, that are only ice, and they are called mares' tails, and those mean rain as well. Then there is the big one, that starts at the bottom and goes up through all of the others until it hits the top of the sky, and then it can only go sideways. You do not have to know the name for that one. Fly up it."
ORIGIN = {
    "maker": "some water that has gone up",
    "today": "each kind at its own height",
    "needs": "rain",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.95, -0.14, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


def puff(w, c, r, hue, flat=True, rows=5):
    """A round lump of cloud with a flat bottom, away from the core."""
    u = W.unit(c)
    x, y = W.tangent_pair(u)
    for h in range(rows):
        lat = math.pi / 2 * (h + 0.35) / rows
        rr = r * math.cos(lat)
        n = max(4, round(math.tau * rr / 38))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            d = e * math.cos(lat) + u * math.sin(lat)
            w.plate(c + d * r, d, y * math.cos(a) - x * math.sin(a), (math.pi / 2 * r / rows * 0.92, 10, math.tau * rr / n * 0.94), hue)


BASE = 610.0                      # every one of the fat ones stands on this


def fat(w):
    k = 0
    for i, d in enumerate(W.fibonacci(17)):
        d = np.asarray(d, float)
        if d @ TOWER > 0.86:
            continue
        x, y = W.tangent_pair(d)
        size = 62 + 20 * math.sin(2.7 * i)
        w.part = "fat"
        for j, (a, b, s) in enumerate(((0, 0, 1.0), (0.95, 0.25, 0.72), (-0.85, 0.42, 0.66), (0.10, -0.95, 0.60))):
            c = W.unit(d * BASE + (x * a + y * b) * size) * BASE
            puff(w, c + W.unit(c) * (6 * j), size * s, B, rows=4 if s > 0.7 else 3)
        w.part = "floor"                                          # and flat underneath
        for a in range(8):
            e = x * math.cos(math.tau * a / 8) + y * math.sin(math.tau * a / 8)
            w.plate(d * (BASE - 13) + e * size * 0.95, d, e, (size * 0.62, 7, size * 0.95), W.BLUE)
        w.sow(d * (BASE + size + 14), d, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
        k += 1


def mackerel(w):
    """Ripples in rows, half way up."""
    w.part = "mackerel"
    R = 850.0
    for i, d in enumerate(W.fibonacci(1150)):
        d = np.asarray(d, float)
        if d @ TOWER > 0.92:
            continue
        patch = math.sin(3.1 * d[0] + 1.0) + math.sin(3.7 * d[1] - 0.6) + math.sin(3.3 * d[2] + 2.0)
        if patch < 0.45:
            continue
        g = np.array([0.8, 0.2, -0.56])
        row = 17 * (d @ g) + 0.7 * math.sin(6 * d[1])
        if math.sin(row * 2.2) < -0.1:
            continue
        a = np.cross(d, W.unit(g))
        w.plate(d * (R + 10 * math.sin(row * 2.2)), W.unit(d + W.unit(g) * 0.2), a, (44, 10, 50), A)


def tails(w):
    """Ice, with hooks on."""
    w.part = "tail"
    R = 1000.0
    for k, d in enumerate(W.fibonacci(30)):
        d = np.asarray(d, float)
        if d @ TOWER > 0.80:
            continue
        x, y = W.tangent_pair(d)
        f = W.unit(np.cross(d, np.array([0.3, 0.9, 0.2])))
        s = np.cross(d, f)
        for j in range(3):
            P = []
            for i in range(13):
                g = i / 12
                curl = max(0, g - 0.72) / 0.28
                p = d * R + f * (300 * g - 150 - 74 * curl ** 2) + s * (30 * (j - 1) + 26 * (j - 1) * g) + d * (62 * curl - 52 * (1 - g) ** 2 + 8 * j)
                P.append(p)
            for i, (a, b) in enumerate(zip(P, P[1:])):
                w.plate((a + b) / 2, W.unit(np.cross(s, b - a)), b - a, (9 + 9 * i / 12, 7, np.linalg.norm(b - a) * 0.96), W.BLUE if j == 1 else A)


def low(w):
    """The flat grey one, on the hills."""
    w.part = "low"
    n = 430
    for i, d in enumerate(W.fibonacci(n)):
        d = np.asarray(d, float)
        g = math.sin(2.6 * d[0] + 2.2 * d[2]) + math.sin(3.4 * d[1] + 1.2 * d[0] + 1.5)
        if g < 0.35 or d @ TOWER > 0.9:
            continue
        x, y = W.tangent_pair(d)
        w.plate(d * (520 + 6 * math.sin(4 * i)), d, x, (84, 11, 84), W.BLUE)


TOWER = W.unit(np.array([0.72, 0.30, 0.63]))


def big(w):
    """The one that goes up through all the others until it hits the top."""
    u = TOWER
    x, y = W.tangent_pair(u)
    w.part = "big"
    m = 15
    for h in range(m):
        g = (h + 0.5) / m
        r0 = 540 + 440 * g
        rr = 116 + 34 * math.sin(6.5 * g + 0.6) + 26 * math.sin(math.pi * g)
        n = round(math.tau * rr / 40)
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            if abs((a + 0.6 * g) % math.tau - 2.0) < 0.30:        # a way in up the side
                continue
            lump = 1 + 0.15 * math.sin(4 * a + 9 * g)
            w.plate(u * r0 + e * rr * lump, W.unit(e + u * 0.35 * math.cos(6.5 * g + 0.6 + 2.5 * h)), y * math.cos(a) - x * math.sin(a), (37, 12, math.tau * rr / n * 0.95), B if h % 3 else C)
    w.part = "anvil"                                              # and then it can only go sideways
    for ring in range(7):
        rr = 60 + 58 * ring
        n = round(math.tau * rr / 56)
        for i in range(n):
            a = math.tau * (i + 0.5 * (ring % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            reach = 1 + 0.34 * max(0, math.cos(a - 0.6)) * ring / 6
            c = u * (1022 - 0.00042 * (rr * reach) ** 2 + 16 * (ring == 6)) + e * rr * reach
            if np.linalg.norm(c) > 1090:
                c = c * 1090 / np.linalg.norm(c)
            w.plate(c, u, y * math.cos(a) - x * math.sin(a), (54 * reach, 12, math.tau * rr * reach / n * 0.93), C if ring % 3 != 1 else W.BLUE)
    w.part = "bolt"                                               # you do not have to know the name
    p = u * 552
    for i in range(9):
        q = p - u * 14 + (x * math.sin(2.3 * i) + y * math.cos(3.1 * i)) * 30 * (i > 0)
        q = q * (552 - 15 * (i + 1)) / np.linalg.norm(q)
        w.plate((p + q) / 2, W.unit(np.cross(q - p, u) + 1e-3 * x), q - p, (13, 13, np.linalg.norm(q - p) * 1.04), C)
        p = q


def folk(w):
    """Hills, with somebody on each who has looked up."""
    w.part = "people"
    for i, (q, lat, arms) in enumerate(((0.0, 0.52, (2.8, 0.3)), (1.7, -0.3, (0.3, 0.3)), (3.1, 0.4, (1.4, 1.4)), (4.4, -0.5, (0.3, 2.8)), (5.4, 0.2, (0.3, 0.3)))):
        c = at(q, G0 + 3, lat)
        person(w, c, W.unit(c), frame(q)[1], (B, C, A)[i % 3], (C, A, B)[i % 3], arms, 1.1)
        if i % 2 == 0:                                            # and put it up already
            u = W.unit(c)
            x, y = W.tangent_pair(u)
            w.part = "umbrella"
            for a in range(8):
                e = x * math.cos(math.tau * a / 8) + y * math.sin(math.tau * a / 8)
                w.plate(c + u * 152 + e * 32, W.unit(u + e * 0.6), e, (28, 6, 48), C if a % 2 else A)
            w.part = "people"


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(3 * q) * math.cos(3 * lat) + 0.5 * math.sin(5 * lat) < 0.35 else (C, 0))


def build(w):
    folk(w)
    big(w)
    fat(w)
    mackerel(w)
    tails(w)
    low(w)
    core(w)
    land.first(w, "people", "umbrella", "bolt", "big", "anvil", "fat", "floor", "mackerel", "tail", "low", "core")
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
    "whole": look(eye(1.9, 1010, 420), Y * 40, 108, Y),
    "big": look(TOWER * 820 + W.tangent_pair(TOWER)[1] * 470, TOWER * 800, 104, TOWER),
    "fat": look(eye(2.6, 660, 120), eye(3.5, 640, 60), 106, eye(3.0, 1, 0.1)),
    "mackerel": look(eye(3.6, 760, 260), eye(4.3, 860, 200), 106, eye(4.0, 1, 0.2)),
    "up": look(TOWER * 610, TOWER * 1010, 112, W.tangent_pair(TOWER)[0]),
    "tails": look(eye(5.0, 900, -200), eye(5.7, 990, 60), 104, eye(5.3, 1, 0)),
}
PARTS = {"nucleus": "Cattle", "membrane": "Rainclouds", "cytoplasm": ("Drop", "layers"), "sky": "Cloudtops"}
FLORA = [
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Birch", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Colugo", "Time", 4), ("Microraptor", "Space", 4), ("Macroglossum", "Mass", 4), ("Drongo", "Charge", 4), ("Owlfly", "Time", 4))]
HIVES = []
