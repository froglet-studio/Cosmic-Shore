"""Do not press so hard on the pen.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "lastloop"
SEED = 2621
NAME = "It Slipped on the Last Loop"
DESCRIPTION = "A little wheel with teeth goes round inside a big ring with teeth, and there is a pen through one of the holes in the little wheel. Nobody has to be able to draw. Three patterns have been made this way, one above another, and each is a single line that goes round and round and in and out until it meets its own beginning. The top one was nearly finished when the wheel jumped, and the pen has gone right off across the sky. Fly along one line and see how many times you go round the core before you are back where you began."
ORIGIN = {
    "maker": "a rainy afternoon and a set with one pen missing",
    "today": "things here go round other things all the time and leave no line",
    "needs": "two wheels with teeth, a pen, and a steady hand",
}
G0 = 456.0
H = W.frame([0.30, 0.90, 0.32], [0.80, -0.06, -0.60])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
# height, middle of the band, half its width, loops, turns, colour
DRAWN = ((-215, 760, 235, 23, 7, B), (0, 800, 262, 31, 9, A), (215, 745, 225, 17, 5, C))


def pen(row, t):
    """Where the pen is after t of the whole line; it goes over the lines it crosses on the way out and under on the way in."""
    y, a, b, loops, turns, _ = row
    q, p = math.tau * turns * t, math.tau * loops * t
    r = X * math.cos(q) + Z * math.sin(q)
    # the little wheel turns the other way inside the big one
    c, s = a * math.cos(q) + b * math.cos(q - p), a * math.sin(q) + b * math.sin(q - p)
    return X * c + Z * s + Y * (y + 15 * math.sin(p))


def even(fn, step):
    m = 9000
    q = np.array([fn(i / m) for i in range(m + 1)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(q[1:] - q[:-1], axis=1))])
    n = int(d[-1] / step)
    return [float(np.interp(d[-1] * i / n, d, np.arange(m + 1) / m)) for i in range(n + 1)]


def lines(w):
    for row in DRAWN:
        w.part = "line"
        fn = lambda t: pen(row, t)
        ts = even(fn, 46)
        stop = 0.965 if row[0] > 0 else 1.1
        for a, b in zip(ts, ts[1:]):
            if b > stop:
                break
            p, q = fn(a), fn(b)
            w.plate((p + q) / 2, Y, q - p, (15, 11, np.linalg.norm(q - p) * 0.95), row[5])
        if row[0] > 0:                                           # and there it goes
            w.part = "slip"
            p, v = fn(a), W.unit(fn(a) - fn(a - 0.0005))
            v = W.unit(v + W.unit(p) * 0.9)
            c = p
            for i in range(11):
                v2 = W.unit(v + Y * 0.10 * math.sin(1.4 * i))
                c = c + v2 * 40
                if np.linalg.norm(c) > 1085:
                    break
                w.plate(c, Y, v2, (17, 11, 37), C)


def ring(w, c, u, a0, r, wide, thick, teeth, out, hue, two):
    """A toothed ring: teeth outward for a wheel, inward for the big one."""
    s, f = W.tangent_pair(u)
    m = teeth
    for i in range(m):
        a = math.tau * (i + 0.5) / m + a0
        d = s * math.cos(a) + f * math.sin(a)
        t = f * math.cos(a) - s * math.sin(a)
        w.plate(c + d * r, u, t, (wide, thick, math.tau * r / m * 0.94), hue)
        w.plate(c + d * (r + out * (wide / 2 + 10)), u, t, (17, thick, math.tau * r / m * 0.44), two)


def wheels(w):
    w.part = "rim"
    ring(w, Y * 0, Y, 0, 1112, 26, 40, 120, -1, W.BLUE, B)
    w.part = "wheel"
    for k, a0, y in ((0, 0.9, 320), (1, 3.3, -320)):             # the little ones, lifted clear so you can see them
        c = (X * math.cos(a0) + Z * math.sin(a0)) * 800 + Y * y
        hue, two = (B, A)[k], (C, B)[k]
        ring(w, c, Y, 0.1, 172, 30, 16, 30, 1, hue, two)
        ring(w, c, Y, 0, 128, 40, 14, 20, -9, hue, hue) if False else None
        s, f = W.tangent_pair(Y)
        for j in range(26):                                      # the plate of it, with the holes going in a curl to the middle
            q = 142 * math.sqrt((j + 0.5) / 26)
            b = 2.39996 * j
            if j % 5 != 3:
                w.plate(c + (s * math.cos(b) + f * math.sin(b)) * q, Y, f * math.cos(b) - s * math.sin(b), (38, 12, 40), hue)
    w.part = "pen"
    row = DRAWN[2]
    p = pen(row, 0.965)
    v = W.unit(pen(row, 0.965) - pen(row, 0.9645))
    e = p + W.unit(W.unit(v) + W.unit(p) * 0.9) * 200 + Y * 14
    lean = W.unit(Y + v * 0.45)
    s = W.unit(np.cross(lean, v))
    f = np.cross(s, lean)
    for i, wide in enumerate((8, 18, 34, 40, 40, 40, 40, 40)):
        for z in (-1, 1) if wide > 20 else (0,):
            w.plate(e + lean * (14 + 27 * i) + s * z * wide * 0.27, f, lean, (max(9, wide * 0.5), wide * 0.8, 25), W.BLUE if i in (3, 4, 5) else C)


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
    """Paper with squares on it."""
    ball(w, 34, 24, lambda lat, q: ((A, 2) if int((lat + math.pi / 2) / math.pi * 34) % 11 == 5 else (W.BLUE, 0)))


def build(w):
    wheels(w)
    lines(w)
    core(w)
    land.first(w, "pen", "slip", "wheel", "line", "rim", "core")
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


def on(row, t, up, back, fov=90):
    p = pen(DRAWN[row], t)
    v = W.unit(pen(DRAWN[row], t + 0.0004) - pen(DRAWN[row], t - 0.0004))
    return look(p + Y * up - v * back, p + v * 200, fov, Y)


E = pen(DRAWN[2], 0.965)
SHOTS = {
    "whole": look(W.unit(Y * 1.0 + X * 0.62) * 1090, Y * 60, 96, X),
    "above": look(Y * 1040 + X * 60, Y * 0, 100, Z),
    "slip": look(E * 1.02 + Y * 330 - W.unit(np.cross(Y, E)) * 200, E * 1.1 + Y * 30, 90, Y),
    "along": on(1, 0.31, 75, 60, 98),
    "between": look(X * 1010 + Y * 105, Z * 640 + X * 120 + Y * 90, 96, Y),
    "wheel": look((X * math.cos(0.9) + Z * math.sin(0.9)) * 1000 + Y * 560, (X * math.cos(0.9) + Z * math.sin(0.9)) * 740 + Y * 250, 88, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Bicycles", "cytoplasm": ("Ring", "even"), "sky": "Rightoverleft"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Swallow", "Time", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
