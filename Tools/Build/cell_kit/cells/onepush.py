"""Nobody drew it. It was only pushed.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onepush"
SEED = 2969
NAME = "One Push, and Then Leave It Alone"
DESCRIPTION = "There is a pen on the end of a pendulum, and somebody gave it a push and stood well back. It goes round and across and round again, a very little smaller every time, and it never quite goes over the same place twice. There are four of them hanging round the core, and each was pushed a bit differently, and so one has drawn a sort of a shell, and one a sort of a knot, and one a thing like the inside of a rose. The last one has a kink in it, because of the cat. Fly in at the wide end of a drawing, where it began, and out through the small hole in the middle, where it is just about to stop."
ORIGIN = {
    "maker": "two swings at once, dying away",
    "today": "what swings here is a creature, and it gets tired in its own way",
    "needs": "something heavy on a long string, and nobody touching it",
}
G0 = 456.0
H = W.frame([0.33, 0.42, 0.85], [-0.24, 0.90, -0.36])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

#        turns each way, phases, how fast it dies, colours early and late
DRAWN = [((2.0, 3.0), (0.4, 1.9), 0.040, (B, A)), ((3.0, 4.0), (0.0, 0.8), 0.045, (C, B)), ((1.0, 2.004), (1.1, 0.2), 0.062, (A, C)), ((3.0, 2.0), (0.9, 0.0), 0.038, (C, A))]


def sheet(k):
    a = math.tau * k / 4 + 0.35
    n = X * math.cos(a) + Z * math.sin(a)
    n = W.unit(n + Y * 0.12 * (-1) ** k)
    s = W.unit(np.cross(Y, n))
    return n, s, np.cross(n, s)


def pen(k, t):
    """Where the pen is, t in radians of the slow swing. It draws its way out and away from the core as it goes."""
    (f1, f2), (p1, p2), die, _ = DRAWN[k]
    n, s, u = sheet(k)
    e = math.exp(-die * t)
    x = 440 * e * (0.72 * math.sin(f1 * t + p1) + 0.28 * math.sin(f2 * 1.006 * t + 1.0))
    y = 440 * e * (0.72 * math.sin(f2 * t + p2) + 0.28 * math.sin(f1 * 0.994 * t))
    if k == 3 and 17.6 < t < 18.5:                               # the cat
        x += 60 * math.sin((t - 17.6) / 0.9 * math.pi) * math.sin(26 * t)
        y += 44 * math.sin((t - 17.6) / 0.9 * math.pi)
    return n * (600 + 330 * (1 - e)) + s * x + u * y


LAST = 46.0


def drawing(w, k):
    w.part = "line"
    n, s, u = sheet(k)
    early, late = DRAWN[k][3]
    t = 0.0
    p = pen(k, t)
    i = 0
    while t < LAST:
        dt = 0.004
        while np.linalg.norm(pen(k, t + dt) - p) < 40 and dt < 0.5:
            dt += 0.004
        q = pen(k, t + dt)
        run = q - p
        g = t / LAST
        w.plate((p + q) / 2, n, run, (21 - 9 * g, 6, np.linalg.norm(run) * 0.95), early if g < 0.26 else W.BLUE if g < 0.36 else late if g < 0.80 else early)
        t += dt
        p = q
        i += 1


def pendulum(w, k):
    n, s, u = sheet(k)
    p = pen(k, LAST)
    w.part = "pen"
    for i in range(3):
        w.plate(p + n * (14 + 34 * i), s, n, (8 + 8 * i, 8 + 8 * i, 32), C if i else W.BLUE)
    for r, z, hue in ((44, 112, B), (44, 136, A)):
        for j in range(8):
            a = math.tau * j / 8
            o = s * math.cos(a) + u * math.sin(a)
            w.plate(p + n * z + o * r, o, np.cross(n, o), (24, 8, 33), hue)
            w.plate(p + n * z + o * r * 0.5, n, o, (24, 7, 38), W.BLUE)


def crowd(w):
    for k in range(4):
        n, s, u = sheet(k)
        w.part = "people"
        c = n * 760 - u * 480 + s * (330 if k % 2 else -330)
        look_at = W.unit(-n * 0.5 + s * (-0.8 if k % 2 else 0.8))
        up = W.unit(u - look_at * (u @ look_at))
        person(w, c, up, look_at, (C, A, B, B)[k], (A, B, C, A)[k], (1.7, 0.4) if k != 3 else (2.7, 2.7), 1.35)
        w.part = "stand"
        for j in range(3):
            w.plate(c - up * 12 + s * (j - 1) * 44, up, look_at, (41, 9, 120), W.BLUE)
    n, s, u = sheet(3)                                           # it is not sorry
    p = pen(3, 18.0)
    w.part = "cat"
    c = p - n * 48
    for i in range(5):
        x = (17, 24, 27, 25, 17)[i]
        for j in range(6):
            a = math.tau * j / 6
            o = u * math.cos(a) + n * math.sin(a)
            w.plate(c + s * (i - 2) * 26 + o * x, o, s, (x * 1.05, 6, 25), B)
    h = c + s * 78 + u * 24
    for o in (s, -s, u, -u, n, -n):
        w.plate(h + o * 19, o, W.tangent_pair(o)[0], (30, 6, 30), B)
    for z in (-1, 1):
        w.plate(h + u * 32 + n * z * 11, s, W.unit(u + n * z * 0.3), (13, 6, 22), B)
        w.plate(h + s * 24 + n * z * 9 + u * 4, s, u, (9, 5, 9), C)
        w.plate(c + s * 62 + n * z * 13 - u * 30, n, W.unit(s * 0.4 - u), (10, 9, 42), B)
    for i in range(5):
        w.plate(c - s * (64 + 20 * i) + u * (10 + 15 * i + 5 * i * i * 0.4), n, W.unit(-s + u * (0.4 + 0.3 * i)), (10, 9, 27), B)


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
    crowd(w)
    for k in range(4):
        pendulum(w, k)
        drawing(w, k)
    core(w)
    land.first(w, "people", "cat", "pen", "line", "stand", "core")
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


def by(k, far, x=0.0, y=0.0):
    n, s, u = sheet(k)
    return n * far + s * x + u * y


SHOTS = {
    "whole": look(Y * 1090, X * 0, 98, X),
    "shell": look(by(0, 470, 200, 60) , by(0, 760), 112, sheet(0)[2]),
    "knot": look(by(1, 480, -160, 90), by(1, 760), 112, sheet(1)[2]),
    "rose": look(by(2, 480, 120, -120), by(2, 760), 112, sheet(2)[2]),
    "through": look(by(3, 1000, 330, 250), by(3, 640), 98, sheet(3)[2]),
    "cat": look(pen(3, 18.0) + sheet(3)[0] * -150 + sheet(3)[1] * 170 + sheet(3)[2] * 60, pen(3, 18.0) - sheet(3)[0] * 40, 88, sheet(3)[2]),
}
PARTS = {"nucleus": "Storm", "membrane": "Lampions", "cytoplasm": ("Schoolroom", "streams"), "sky": "Homewiththeshopping"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Silkmoth", "Time", 4), ("Firefly", "Charge", 4), ("Beetle", "Mass", 3))]
HIVES = []
