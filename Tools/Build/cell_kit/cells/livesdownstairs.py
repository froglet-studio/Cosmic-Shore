"""It is half past six in the morning.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "livesdownstairs"
SEED = 2663
NAME = "Somebody Lives Downstairs"
DESCRIPTION = "Everybody has been given a pogo stick. They are going round the core in seven rows, and each one leaves a line behind it, up and over and down and up again, with a dent in the floor at every bounce. Some take little quick hops and some take great long ones, and one of them has found the good spring and is not down yet. A hatch has come open in the core, and there is a broom sticking out of it, banging. Fly over and under a row of hops as if you were sewing it."
ORIGIN = {
    "maker": "an uncle who does not live in the building",
    "today": "things here swim and drift, and none of them has ever landed twice",
    "needs": "a spring on a stick, a hard floor, and an apology",
}
G0 = 456.0
H = W.frame([0.16, 0.28, 0.95], [0.88, -0.46, 0.00])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
# how far up the core, how many hops all the way round, how high, colour, where they have got to
ROWS = ((1.06, 6, 150, C, 0.4), (0.70, 13, 118, A, 2.9), (0.35, 7, 300, B, 4.6), (0.0, 19, 96, C, 1.2), (-0.35, 9, 230, A, 5.4), (-0.70, 11, 150, B, 3.5), (-1.06, 5, 330, C, 0.9))


def hop(row, a, lift=0.0):
    """Where the bottom of the stick is, at angle a."""
    lat, n, high, _, _ = row
    x = (a * n / math.tau) % 1.0
    r = G0 + 16 + high * 4 * x * (1 - x) * (1 + 0.16 * math.sin(3 * a)) + lift
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)) * r


def rows(w):
    for row in ROWS:
        lat, n, high, hue, now = row
        w.part = "line"
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 1) / n
            q = np.array([hop(row, a0 + (a1 - a0) * (0.0005 + 0.999 * i / 60)) for i in range(61)])
            d = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
            m = max(5, int(d[-1] / 36))
            for i in range(m):
                p0, p1 = (np.array([np.interp(d[-1] * (i + e) / m, d, q[:, x]) for x in range(3)]) for e in (0.0, 0.95))
                b = a0 + (a1 - a0) * (i + 0.5) / m
                if abs((b - now + math.pi) % math.tau - math.pi) < 0.10 + 24 / G0 / math.cos(lat) * 0:
                    continue
                side = W.unit(np.cross(p1 - p0, p0))
                w.plate((p0 + p1) / 2, W.unit(np.cross(side, p1 - p0)), p1 - p0, (24, 9, np.linalg.norm(p1 - p0)), hue)
            w.part = "dent"                                      # what it did to the floor
            d0 = W.unit(hop(row, a0))
            s, f = W.tangent_pair(d0)
            for j in range(9):
                b = math.tau * j / 9
                t = s * math.cos(b) + f * math.sin(b)
                w.plate(d0 * (G0 + 7) + t * 34, W.unit(d0 - t * 0.5), f * math.cos(b) - s * math.sin(b), (15, 7, 21), hue)
            w.part = "line"


def stick(w, p, u, f, hue, two, K, squash=1.0):
    """Somebody on a pogo stick; p is the bottom of it."""
    s = np.cross(u, f)
    P = lambda a, b, h: p + (s * a + f * b + u * h) * K
    w.part = "people"
    w.plate(P(0, 0, 5), u, f, (11 * K, 9 * K, 11 * K), two)
    for i in range(4):                                           # the spring
        w.plate(P(0, 0, 14 + 7.5 * i * squash), W.unit(u + s * 0.3 * (-1) ** i), f, (17 * K, 3.6 * K, 17 * K), W.BLUE)
    w.plate(P(0, 0, 44), s, u, (34 * K, 9 * K, 8 * K), two)
    w.plate(P(0, 0, 80), s, u, (8 * K, 8 * K, 62 * K), two)
    w.plate(P(0, 0, 116), u, s, (9 * K, 9 * K, 54 * K), two)
    for z in (-1, 1):
        w.plate(P(z * 13, -9, 62), s, W.unit(u - f * 0.35), (10 * K, 10 * K, 30 * K), W.BLUE)
        w.plate(P(z * 24, -10, 110), s, W.unit(f - u * 0.1 + s * z * 0.1), (8 * K, 8 * K, 30 * K), hue)
    w.plate(P(0, -20, 96), f, u, (30 * K, 15 * K, 38 * K), hue)
    w.plate(P(0, -18, 127), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -18, 140), W.unit(u + f * 0.3), f, (23 * K, 7 * K, 26 * K), two)


def people(w):
    for k, row in enumerate(ROWS):
        lat, n, high, hue, now = row
        for j in range(3 if k in (1, 3, 5) else 2):
            a = now + math.tau * j / (3 if k in (1, 3, 5) else 2) + 0.4 * j * math.sin(k)
            p = hop(row, a)
            v = W.unit(hop(row, a + 0.004) - hop(row, a - 0.004))
            d = W.unit(p)
            f = W.unit((Z * math.cos(a) - X * math.sin(a)))
            u = W.unit(d + f * 0.18 * (v @ d))
            f = W.unit(f - u * (f @ u))
            stick(w, p + d * 8, u, f, (A, B, C)[(k + j + 1) % 3], hue, 1.05)
    d = Y                                                        # the good spring
    stick(w, d * 905, W.unit(d + X * 0.12), W.unit(X - d * 0.12), A, B, 1.15, 1.0)
    w.part = "up"
    for i in range(10):
        w.plate(d * (505 + 38 * i), X, d, (26 - 1.4 * i, 10, 32), B)


def hatch(w):
    """Whoever it is."""
    w.part = "broom"
    d = W.unit(X * 0.62 * math.cos(0.7) + Z * math.sin(0.7) * 0.8 + Y * 0.19)
    s, f = W.tangent_pair(d)
    c = d * G0
    for i in range(4):
        w.plate(c + d * (22 + 40 * i), s, d, (13, 13, 38), W.BLUE)
    w.plate(c + d * 176, d, s, (30, 22, 92), A)
    for i in range(5):
        for z in (-1, 1):
            w.plate(c + d * 204 + s * (i - 2) * 19 + f * z * 9, f, W.unit(d + s * (i - 2) * 0.12), (15, 12, 34), C)
    for z in (-1, 1):                                            # the hatch, two doors
        for i in range(3):
            w.plate(c + f * z * (64 + 11) + d * (30) + s * (i - 1) * 42, W.unit(f * z + d * 0.45), s, (56, 9, 39), B)
    for i in range(12):                                          # bang, bang
        b = math.tau * i / 12
        t = s * math.cos(b) + f * math.sin(b)
        w.plate(c + d * 236 + t * 76, d, W.unit(t + d * 0.3), (9, 9, 34), A)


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
    people(w)
    hatch(w)
    rows(w)
    core(w)
    land.first(w, "broom", "people", "dent", "up", "line", "core")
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


def by(k, a, r, dlat, fov=92, ahead=0.5):
    row = ROWS[k]
    lat = row[0] + dlat
    p = lambda e, q, l: ((X * math.cos(e) + Z * math.sin(e)) * math.cos(l) + Y * math.sin(l)) * q
    return look(p(a, r, lat), p(a + ahead, G0 + 90, row[0]), fov, W.unit(p(a, 1, lat)))


BROOM = W.unit(X * 0.62 * math.cos(0.7) + Z * math.sin(0.7) * 0.8 + Y * 0.19)
SHOTS = {
    "whole": look(W.unit(X + Y * 0.35) * 1090, X * 0, 90, Y),
    "row": by(2, 4.0, 640, 0.20),
    "low": by(4, 4.7, 520, 0.16, 98, 0.6),
    "high": look(Y * 830 + X * 330 - Z * 160, Y * 940, 88, Y),
    "broom": look(BROOM * 760 + W.tangent_pair(BROOM)[0] * 210, BROOM * 580, 90, Y),
    "far": look(W.unit(Z - Y * 0.7) * 1000, Y * -80, 94, Y),
}
PARTS = {"nucleus": "Chairs", "membrane": "Bakehouse", "cytoplasm": ("Helix", "even"), "sky": "Mindthebannister"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Trumpet", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Swallow", "Space", 4), ("Firefly", "Charge", 4), ("Hare", "Mass", 3))]
HIVES = []
