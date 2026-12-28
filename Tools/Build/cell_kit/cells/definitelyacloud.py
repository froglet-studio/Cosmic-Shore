"""Everybody has stopped the car to look.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "definitelyacloud"
SEED = 2801
NAME = "That Is Definitely a Cloud"
DESCRIPTION = "When the wind goes over a mountain it goes on bouncing for a while on the other side, and at the top of every bounce it leaves a cloud, quite smooth, in the shape of a plate. If the wind is damp in layers it leaves a pile of plates. There are seven mountains here and seven piles, and each one stays exactly where it is while the wind goes through it. People have come out to look. They have been told that it is only the weather. One of the seven has windows. Fly between the plates, where the gap goes all the way through, and count again."
ORIGIN = {
    "maker": "a steady wind over a sharp mountain",
    "today": "the clouds here have no edges and nobody ever mistook one for anything",
    "needs": "damp air in layers, a peak, and one thing hoping not to be noticed",
}
G0 = 456.0
H = W.frame([0.22, -0.66, 0.72], [0.62, 0.66, 0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
SPOTS = [X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(7)]
SHIP = 3
HIGH = (290, 330, 260, 250, 310, 280, 320)


def mountains(w):
    w.part = "peak"
    for k, d in enumerate(SPOTS):
        s, f = W.tangent_pair(d)
        tall = HIGH[k] - 40
        rows = 8
        for i in range(rows):
            t = (i + 0.5) / rows
            r = 178 * (1 - t) ** 1.15 + 6
            m = max(4, round(math.tau * r / 46))
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                rib = 1 + 0.20 * math.cos(5 * a + k)
                q = s * math.cos(a) + f * math.sin(a)
                snow = t > 0.60 + 0.12 * math.sin(4 * a + k)
                w.plate(d * (G0 - 14 + tall * t) + q * r * rib, W.unit(q * tall + d * 200), W.unit(d * tall - q * 200),
                        (math.tau * r * rib / m * 0.90, 12, tall / rows * 1.16), A if snow else B if rib > 0.98 else W.BLUE)


def lens(w, c, d, r, deep, hue, under):
    """A plate of cloud: thick in the middle, nothing at the edge, smooth above and lit below."""
    s, f = W.tangent_pair(d)
    rows = max(3, round(r / 44))
    for side in (1, -1):
        for i in range(rows):
            q = (i + 0.5) / rows
            x = r * q
            m = max(5, round(math.tau * x / 50))
            y = deep * (1 - q * q) * (1 if side > 0 else 0.55)
            slope = -2 * deep * q / r * (1 if side > 0 else 0.55)
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                e = s * math.cos(a) + f * math.sin(a)
                w.plate(c + e * x + d * side * (y + 6), W.unit(d * side - e * slope), W.unit(e + d * side * slope),
                        (math.tau * x / m * 0.92, 9, r / rows * 0.92), hue if side > 0 else under)


def clouds(w):
    for k, d in enumerate(SPOTS):
        if k == SHIP:
            continue
        w.part = "cloud"
        g = W.unit(np.cross(d, Y + X * 0.3))
        n = (3, 4, 3, 0, 3, 4, 3)[k]
        h = G0 + HIGH[k] + 44
        for i in range(n):
            r = (168, 206, 176, 126)[i] * (0.92 + 0.05 * (k % 3))
            c = d * h + g * 9 * i
            if h > 1060:
                break
            lens(w, c, d, r, 30, (W.BLUE, A, W.BLUE, A)[(i + k) % 4], C if (i + k) % 2 else B)
            h += 74


def ship(w):
    """Keeping very still."""
    w.part = "ship"
    d = SPOTS[SHIP]
    s, f = W.tangent_pair(d)
    c = d * (G0 + HIGH[SHIP] + 110)
    lens(w, c, d, 206, 34, A, B)
    n = 18
    for j in range(n):
        a = math.tau * j / n
        e = s * math.cos(a) + f * math.sin(a)
        t = f * math.cos(a) - s * math.sin(a)
        w.plate(c + e * 214, e, t, (22, 12, 40), C)                 # the row of lights
        if j % 2:
            w.plate(c + e * 92 + d * 58, W.unit(e + d * 0.3), t, (28, 10, 26), C)
        w.plate(c + e * 86 + d * 88, W.unit(e + d * 0.6), t, (20, 10, 27), A)
    for i in range(3):
        for j in range((9, 5, 1)[i]):
            a = math.tau * j / (9, 5, 1)[i]
            e = s * math.cos(a) + f * math.sin(a)
            w.plate(c + e * (54, 24, 0)[i] + d * (112, 126, 132)[i], W.unit(d + e * (0.7, 0.3, 0)[i]), W.unit(s - d * (s @ d)) if i == 2 else np.cross(d, e), (30, 9, 30), A)
    for i in range(3):                                            # the steps have been left down
        w.plate(c - d * (66 + 30 * i) + f * (22 * i + 30), W.unit(d + f * 0.2), s, (18, 7, 46), C)
    for z in (-1, 1):
        w.plate(c - d * 96 + f * 52 + s * z * 30, s, W.unit(-d + f * 0.72), (6, 7, 104), W.BLUE)


def wind(w):
    """Going up over each mountain and down, and through its cloud."""
    w.part = "wind"
    for k, d in enumerate(SPOTS):
        g = W.unit(np.cross(d, Y + X * 0.3))
        q = np.cross(d, g)
        for z in (-1.5, -0.5, 0.5, 1.5):
            last = None
            for i in range(17):
                x = -340 + 42 * i
                h = G0 + 90 + (HIGH[k] - 20) * math.exp(-((x + 20) / 190) ** 2) + 26 * math.cos(x / 52) * (x > 60)
                p = W.unit(d * 700 + g * x + q * z * 190) * h
                if last is not None and i % 4:
                    w.plate((p + last) / 2, W.unit(p), p - last, (7, 6, np.linalg.norm(p - last) * 0.9), W.BLUE if z * z > 1 else A)
                last = p


def crowd(w):
    w.part = "people"
    d = SPOTS[SHIP]
    s, f = W.tangent_pair(d)
    hats = (C, A, W.BLUE, B, A, C, W.BLUE)
    for j in range(7):
        a = -1.1 + 0.36 * j
        e = s * math.cos(a) + f * math.sin(a)
        u = W.unit(d * 456 + e * (268 + 26 * (j % 2)))
        look_at = W.unit(-e + u * (e @ u))
        person(w, u * (G0 - 4), u, look_at, (B, C, B, A, C, B, C)[j], hats[j], (2.7, 0.3) if j % 3 else (2.6, 2.6), 1.0)
    w.part = "car"
    u = W.unit(d * 456 + (s * math.cos(1.5) + f * math.sin(1.5)) * 310)
    p = W.unit(np.cross(u, f) )
    r = np.cross(u, p)
    c = u * (G0 + 8)
    w.plate(c + u * 22, u, p, (56, 24, 118), C)
    w.plate(c + u * 47 - p * 8, u, p, (48, 20, 60), W.BLUE)
    for z in (-1, 1):
        for x in (-1, 1):
            w.plate(c + r * z * 32 + p * x * 36 + u * 8, r, p, (22, 8, 22), B)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    ship(w)
    crowd(w)
    clouds(w)
    mountains(w)
    wind(w)
    core(w)
    land.first(w, "people", "car", "ship", "cloud", "peak", "wind", "core")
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


def by(k, a, h, x, th, fov=96):
    d = SPOTS[k]
    s, f = W.tangent_pair(d)
    e = s * math.cos(a) + f * math.sin(a)
    return look(d * (G0 + h) + e * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(SPOTS[SHIP] + W.tangent_pair(SPOTS[SHIP])[0] * 1.1) * 1090, SPOTS[SHIP] * 330, 96, SPOTS[SHIP]),
    "ship": by(SHIP, 0.3, 190, 480, 330),
    "crowd": by(SHIP, -0.4, 60, 420, 300, 100),
    "between": by(1, 1.0, 455, 330, 440, 94),
    "pile": by(5, 2.6, 330, 520, 400),
    "under": by(4, 4.0, 130, 330, 420, 100),
}
PARTS = {"nucleus": "Storm", "membrane": "Balloonmorning", "cytoplasm": ("Pappus", "streams"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Allium", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Ram", "Mass", 3), ("Hare", "Time", 3), ("Firefly", "Charge", 4))]
HIVES = []
