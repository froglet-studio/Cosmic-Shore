"""Two flights that began a hand apart, on the curve that weather is made of.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "startedtogether"
SEED = 3120
NAME = "They Set Off Together"
DESCRIPTION = "Two roads start side by side, so close that you could hold hands across them, and both obey exactly the same rule. They go twice round the left wing together. Then one goes right a moment sooner than the other, and after that they never agree again. Nobody has made a mistake. This is what weather does, and it is why nobody can tell you about a week on Tuesday. The road never crosses itself and never goes the same way twice. At the start there is a butterfly, looking as if it had nothing to do with it."
ORIGIN = {
    "maker": "a rule with three lines in it",
    "today": "two things that begin alike end alike here",
    "needs": "a difference too small to see, and time",
}
G0 = 456.0
H = W.frame([0.10, 0.30, 0.95], [0.02, 0.95, -0.30])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS



def flow(p):
    x, y, z = p
    return np.array([10.0 * (y - x), x * (28.0 - z) - y, x * y - 8.0 / 3.0 * z])


def run(p, n, h=0.0025):
    """The three lines, followed in small even steps."""
    out = [np.array(p, float)]
    for _ in range(n):
        p = out[-1]
        a = flow(p)
        b = flow(p + a * h / 2)
        c = flow(p + b * h / 2)
        d = flow(p + c * h)
        out.append(p + (a + 2 * b + 2 * c + d) * h / 6)
    return np.array(out)


MIDDLE = np.array([0.0, 0.0, 33.0])
FAR = 33.0


def place(P):
    """Set round the core: the gap between the two wings is opened until the core stands in it."""
    q = P - MIDDLE
    r = np.linalg.norm(q, axis=1)
    k = (505 + 575 * np.clip(r / FAR, 0, 1) ** 1.25) / np.maximum(r, 1e-6)
    return (X * q[:, :1] + Z * q[:, 1:2] * 0.8 + Y * q[:, 2:3]) * k[:, None]


def even(Q, step):
    g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
    at = np.arange(0, g[-1], step)
    return np.stack([np.interp(at, g, Q[:, k]) for k in range(3)], 1), np.interp(at, g, np.arange(len(g)))


START = run([1.0, 1.0, 20.0], 5200)[-1]
_a, _b = run(START, 5600), run(START + np.array([0.0, 0.0, 0.35]), 5600)
ONE, TWO = even(place(_a), 36.0)[0], even(place(_b), 36.0)[0]
OLD = even(place(run(START + np.array([0.3, -0.2, 0.0]), 9000)[5600:]), 40.0)[0]


def road(w, P, hue, wide, part):
    """Banked into its own bend, with an edge."""
    w.part = part
    n = len(P)
    for i in range(1, n - 1):
        v = P[i + 1] - P[i - 1]
        a, b = P[max(0, i - 3)], P[min(n - 1, i + 3)]
        k = a + b - 2 * P[i]                                      # which way it is turning
        k = k - W.unit(v) * (k @ W.unit(v))
        u = W.unit(k) if np.linalg.norm(k) > 0.5 else W.unit(P[i] - v * (P[i] @ v) / (v @ v))
        s = W.unit(np.cross(u, v))
        w.plate(P[i], u, v, (wide, 8, np.linalg.norm(v) / 2 * 0.95), hue if i % 9 else W.BLUE)


def butterfly(w):
    c = (ONE[2] + TWO[2]) / 2
    v = W.unit(ONE[5] - ONE[0])
    u = W.unit(c - v * (c @ v))
    c = c + u * 96 - v * 60
    s = np.cross(u, v)
    w.part = "butterfly"
    for i in range(5):
        w.plate(c + v * (i - 2) * 23, u, v, ((8, 13, 16, 15, 17)[i], (8, 13, 16, 15, 17)[i], 21), W.BLUE)
    for z in (-1, 1):
        for i in range(6):                                        # each wing in ribs from the shoulder out
            t = -0.75 + 0.36 * i
            r = (70, 92, 78, 84, 128, 138)[i]
            o = W.unit(s * z * math.cos(t) + v * math.sin(t))
            o = W.unit(o + u * 0.45)
            n = W.unit(np.cross(o, np.cross(u, o)))
            for j in range(4):
                x = 14 + (r - 14) * (j + 0.5) / 4
                w.plate(c + v * (8 if i > 2 else -14) + o * x, W.unit(u - o * (u @ o)), o, (7 + 0.36 * x, 7, (r - 14) / 4 * 0.92), C if j < 2 else B if j == 2 else A)
        for i in range(3):
            w.plate(c + v * (62 + 14 * i) + s * z * (6 + 7 * i) + u * 5 * i, u, v + s * z * 0.5, (4, 4, 16), W.BLUE)


def cast(w):
    butterfly(w)
    for k in range(13):                                           # couples who set off together
        for P, hue, hat in ((ONE, B, C), (TWO, A, C)):
            i = 7 + 23 * k
            if i > len(P) - 6 or (k == 0 and False):
                continue
            v = P[i + 1] - P[i - 1]
            q = P[i - 3] + P[i + 3] - 2 * P[i]
            q = q - W.unit(v) * (q @ W.unit(v))
            u = W.unit(q) if np.linalg.norm(q) > 0.5 else W.unit(P[i])
            w.part = "people"
            person(w, P[i] + u * 6, u, v, hue if False else (C if k % 3 == 0 else hue), hat, ((1.3, 0.4), (0.4, 1.3), (2.6, 0.3))[k % 3], 1.05)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """A weather map: rings of equal pressure round a high and a low."""
    hi, lo = W.unit(Z * 0.9 + X * 0.45 + Y * 0.2), W.unit(Z * 0.75 - X * 0.65 - Y * 0.3)

    def hue(lat, q):
        d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
        a, b = math.acos(np.clip(d @ hi, -1, 1)), math.acos(np.clip(d @ lo, -1, 1))
        if min(a, b) > 0.72:
            return W.BLUE, 0
        r = min(a, b)
        return ((C if a < b else B) if int(r / 0.12) % 2 == 0 else W.BLUE), 0
    ball(w, 36, 12, hue)


def build(w):
    cast(w)
    road(w, ONE, B, 42, "one")
    road(w, TWO, A, 42, "two")
    road(w, OLD, C, 34, "old")
    core(w)
    land.first(w, "butterfly", "people", "one", "two", "old", "core")
    beds(w, G0 - 4)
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




def ride(i, off, fov, ahead=9):
    p, q = ONE[i], ONE[min(len(ONE) - 1, i + ahead)]
    u = W.unit(ONE[i - 4] + ONE[i + 4] - 2 * ONE[i])
    u = u if u @ p > 0 else -u
    return look(p + u * off, q + u * off * 0.4, fov, u)


_s = ONE[3]
SHOTS = {
    "whole": look(Z * 1110 + Y * 120, Y * 0, 108, Y),
    "wing": look(-X * 1060 + Z * 380 + Y * 120, -X * 300 - Y * 60, 100, Y),
    "start": look(_s * 1.0 + W.unit(_s) * 170 + W.unit(np.cross(_s, ONE[6] - ONE[0])) * 220, _s + W.unit(_s) * 60, 92, _s),
    "ride": ride(96, 55, 104),
    "back": look(-Z * 1090 + X * 200, X * 100, 108, Y),
    "above": look(Y * 1090 + Z * 160, Y * 200, 104, Z),
}
PARTS = {"nucleus": "Orrery", "membrane": "Rainclouds", "cytoplasm": ("Rod", "layers"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Blowball", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 5), ("Swallow", "Space", 4), ("Dragonfly", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
