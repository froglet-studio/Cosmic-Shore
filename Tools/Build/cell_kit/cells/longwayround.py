"""Everybody backs the straight one.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "longwayround"
SEED = 3089
NAME = "Everybody Backs the Straight One"
DESCRIPTION = "Five slides start at the same place and finish at the same place. One is dead straight, and it is the shortest, and all the money is on it. One droops a little. One drops away like the side of a bucket and then has to go along the flat for ages. Five balls were let go at the same moment. The straight one is still thinking about it, and the one that has gone right down in the dip and is on its way up the other side has already won, and it wins every time, and nobody has ever learned. There are four sets of these round the core, and a crowd at every one. Fly down with the ball that is winning, and look back."
ORIGIN = {
    "maker": "two brothers who were not speaking, and a bet",
    "today": "the short way here is always the quick way",
    "needs": "something to roll down, and gravity, which likes to get its falling done early",
}
G0 = 456.0
H = W.frame([0.26, 0.40, 0.88], [-0.20, 0.91, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

WIDE, TALL = 860.0, 430.0


def curve(kind, t):
    """Across and down, both from 0 to 1."""
    if kind == 2:                                                 # the quickest that there is: the path of a point on a rolling wheel
        top = 3.508                                               # where across is twice down
        q = top * t
        return (q - math.sin(q)) / (top - math.sin(top)), (1 - math.cos(q)) / (1 - math.cos(top))
    p = {0: 1.0, 1: 0.70, 3: 0.33, 4: 0.17}[kind]
    x = t ** (1 / math.sqrt(p)) if p < 1 else t
    return x, x ** p


def table():
    """How far each ball has got when the quickest is nearly home, from how fast a thing falls."""
    got = []
    for kind in range(5):
        time, track, last = 0.0, [(0.0, 0.0)], np.array([0.0, 0.0])
        for i in range(1, 1201):
            x, y = curve(kind, i / 1200)
            p = np.array([x * WIDE, y * TALL])
            time += np.linalg.norm(p - last) / math.sqrt(2 * max(1e-3, (p[1] + last[1]) / 2))
            track.append((time, i / 1200))
            last = p
        got.append(track)
    return got


TIMES = table()


def where(kind, time):
    for a, t in TIMES[kind]:
        if a >= time:
            return t
    return 1.0


FULL = TIMES[2][-1][0]


def frame(k):
    a = math.tau * k / 4 + 0.35
    n = X * math.cos(a) + Z * math.sin(a)
    return n, W.unit(np.cross(Y, n)), Y


def point(k, kind, t):
    n, s, u = frame(k)
    x, y = curve(kind, t)
    return n * (610 + 82 * kind) + s * (x - 0.5) * WIDE + u * (235 - y * TALL)


def slides(w, k):
    n, s, u = frame(k)
    for kind in range(5):
        hue = (B, B, C, A, A)[kind] if k % 2 else (A, A, C, B, B)[kind]
        w.part = "slide"
        m = 26
        for i in range(m):
            p, q = point(k, kind, i / m), point(k, kind, (i + 1) / m)
            v = q - p
            if np.linalg.norm(v) < 3:
                continue
            g = np.cross(v, n)
            g = W.unit(g if g @ u > 0 else -g)
            c = (p + q) / 2 - g * 26
            w.plate(c, g, v, (54, 8, np.linalg.norm(v) * 0.96), W.BLUE if i % 2 else hue)
            for z in (-1, 1):
                w.plate(c + n * z * 32 + g * 9, n, v, (24, 8, np.linalg.norm(v) * 0.96), hue)
        w.part = "leg"
        for t in (0.0, 1.0):
            p = point(k, kind, t) - u * 34
            low = -330
            h = p @ u - low
            for z in (-1, 1):
                for j in range(max(1, round(h / 70))):
                    y = h / max(1, round(h / 70))
                    w.plate(p - u * y * (j + 0.5) + n * z * 26, s, u, (9, 9, y * 0.9), W.BLUE)
        for g in range(7):                                         # where it was, and where it is
            time = FULL * 0.93 * (g + 1) / 7
            t = where(kind, time)
            p = point(k, kind, t)
            now = g == 6
            w.part = "ball" if now else "mark"
            rows = 5 if now else 1
            for i in range(rows):
                q = math.pi * (i + 0.5) / rows
                r = 27 * math.sin(q) if now else 22
                m2 = max(5, round(math.tau * r / 19))
                for j in range(m2):
                    a = math.tau * j / m2
                    if now:
                        o = n * math.cos(q) + (s * math.cos(a) + u * math.sin(a)) * math.sin(q)
                        w.plate(p + u * 10 + o * 27, o, np.cross(n, o), (15, 6, math.tau * r / m2 * 0.9), C if kind != 2 else A if k % 2 == 0 else B)
                    else:
                        o = s * math.cos(a) + u * math.sin(a)
                        w.plate(p + u * 10 + o * r, o, np.cross(n, o), (6, 5, math.tau * r / m2 * 0.75), C)
    w.part = "bar"
    for x, y in ((-0.5, 262), (0.5, -168)):
        for i in range(8):
            w.plate(n * (585 + 54 * i) + s * x * (WIDE + 74) + u * y, u, n, (20, 9, 50), C if i % 2 else W.BLUE)
    w.part = "people"
    for i in range(9):
        c = n * (625 + 40 * i) + s * (WIDE * 0.5 + 96 + 34 * (i % 2)) - u * 330
        person(w, c, u, W.unit(-s + n * 0.2 * (-1) ** i), (A, B, C, W.BLUE)[(i + k) % 4], (C, A, B)[i % 3], ((2.7, 2.7), (0.3, 0.3), (2.6, 0.4), (1.4, 0.4))[(i * 3 + k) % 4], 0.92)
    w.part = "floor"
    for i in range(6):
        for j in range(2):
            w.plate(n * (625 + 64 * i) + s * (WIDE * 0.5 + 84 + 62 * j) - u * 338, u, n, (58, 9, 60), W.BLUE if (i + j) % 2 else B)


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
    for k in range(4):
        slides(w, k)
    core(w)
    land.first(w, "ball", "people", "slide", "bar", "mark", "leg", "floor", "core")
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


def by(k, far, x, y):
    n, s, u = frame(k)
    return n * far + s * x + u * y


SHOTS = {
    "whole": look(Y * 820 + X * 700, X * 0, 98, Y),
    "side": look(by(0, 1110, 60, 60), by(0, 610, -10, 10), 96, Y),
    "top": look(by(1, 760, -590, 400), by(1, 780, 0, 0), 98, Y),
    "win": look(by(2, 800, 60, 60), by(2, 775, 400, -210), 98, Y),
    "crowd": look(by(3, 1010, 260, -190), by(3, 700, 520, -280), 92, Y),
    "above": look(Y * 1110, X * 0, 98, X),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Rails", "cytoplasm": ("Fanfare", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Beetle", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
