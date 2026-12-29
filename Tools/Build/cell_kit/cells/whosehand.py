"""It was like that when we got here.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whosehand"
SEED = 2609
NAME = "Nobody Will Say Whose Hand It Is"
DESCRIPTION = "Somebody leaned on the office copier to see what would happen, and it is still happening. The machine is on the top of the core with its lid up and its light on, and the copies are coming out of the slot and going round the whole sky, one behind another. Every one has the same hand on it. It was a very dark hand to begin with, and there is less of it each time, and the last few sheets are only the ends of the fingers. One went through upside down. Fly along the line of paper from the machine to the end."
ORIGIN = {
    "maker": "the third floor, all of whom were at lunch",
    "today": "things here make copies of themselves and nobody asks for the form",
    "needs": "paper, a lid, and somebody to turn it off at the wall",
}
G0 = 456.0
H = W.frame([0.36, 0.86, -0.36], [0.62, 0.06, 0.78])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 27
# the hand, as strips: across, from the bottom of the palm, how long, which way it leans, how wide
HAND = ((-46, 30, 84, -0.16, 20), (-19, 34, 104, -0.05, 21), (9, 34, 98, 0.06, 21), (35, 28, 74, 0.17, 19), (66, -30, 72, 0.62, 22))


def way(t):
    """The line the paper takes: out of the slot, up and round, in a coil down over the core."""
    a = 0.55 + math.tau * 2.3 * t
    lat = 0.92 - 1.95 * t
    r = 700 + 230 * math.sin(math.pi * min(1.0, 1.35 * t + 0.08)) + 60 * math.sin(7 * a)
    return ((X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)) * r


def even(n):
    m = 1600
    q = [way(i / m) for i in range(m + 1)]
    d = np.concatenate([[0], np.cumsum([np.linalg.norm(q[i + 1] - q[i]) for i in range(m)])])
    return [float(np.interp(d[-1] * (i + 0.5) / n, d, np.arange(m + 1) / m)) for i in range(n)]


def sheet(w, c, n, up, k, flip=False):
    """One copy; k is how many went before it."""
    s = np.cross(up, n)
    left = 1.0 - (k / (N - 1)) ** 1.15 * 0.90
    big = 1.5
    bow = lambda y: 9 * (y / 75) ** 2
    w.part = "paper"
    for i in range(3):                                           # the paper, a little curled
        for j in range(4):
            y = (j - 1.5) * 58
            w.plate(c + (s * (i - 1) * 66 + up * y - n * (9 + bow(y))) * big, W.unit(n + up * 0.0032 * y), up, (64 * big, 7, 56 * big), W.BLUE)
    w.part = "hand"
    hue = (C, B, A)[k // 10 % 3]
    turn = -1 if flip else 1

    def ink(x, y, v, wide, long):
        x, y, v = x * turn, y * turn, v * turn
        w.plate(c + (s * x + up * y + n * (4 - bow(y))) * big, W.unit(n + up * 0.0032 * y), v, (wide * big, 9, long * big), hue)

    for q, (x, y, long, lean, wide) in enumerate(HAND):          # every finger goes from the palm end first
        v = W.unit(up + s * lean)
        m = 4
        for j in range(m):
            if (j + 1) / m > 1.02 - left * 1.05 + 0.10 * math.sin(5 * q):
                t = (j + 0.5) / m
                ink(x + lean * long * t, y - 8 + long * t, v, wide * (1.0 - 0.12 * (j == 3)), long / m * 0.92)
    for j in range(5):                                           # and the palm goes from the wrist
        if j / 5 > 1.0 - left * 1.3:
            y = -82 + 21 * j
            wide = (62, 78, 92, 98, 96)[j]
            for i in range(3):
                ink((i - 1) * wide / 3 - 6, y, s, 18.5, wide / 3 * 0.92)


def copies(w):
    for k, t in enumerate(even(N)):
        c = way(t)
        v = W.unit(way(t + 0.002) - way(t - 0.002))
        o = W.unit(c - v * (c @ v))
        side = np.cross(v, o)
        turn = 0.42 * math.sin(1.9 * k)
        n = W.unit(o * math.cos(turn) + side * math.sin(turn))
        sheet(w, c, n, W.unit(v - n * (v @ n)), k, k == 7)


def machine(w):
    """On the top, on its own stand, lid up."""
    u = Y
    f = W.unit(way(0.02) - Y * (way(0.02) @ Y))                  # the slot is on the side the paper goes
    s = np.cross(u, f)
    P = lambda a, b, h: u * (G0 - 6 + h) + s * a + f * b
    w.part = "machine"
    for h, tint in ((40, A), (92, W.BLUE), (144, A)):
        for a in (-1, 0, 1):
            for z in (-1, 1):
                w.plate(P(a * 72, z * 84, h), f, s, (49, 14, 69), tint)
            w.plate(P(z * 0 + a * 72, 0, 174), u, s, (150, 10, 69), W.BLUE) if h == 144 else None
        for z in (-1, 1):
            for b in (-1, 1):
                w.plate(P(z * 110, b * 38, h), s, f, (49, 14, 72), tint)
    w.part = "glass"
    for a in range(5):
        w.plate(P(-68 + 34 * a, 0, 184), u, f, (30, 8, 112), C)
    w.part = "machine"
    lid = W.unit(u * 0.92 - f * 0.38)
    for a in (-1, 0, 1):
        for j in range(3):
            w.plate(P(a * 72, -86, 200) + lid * (24 + 50 * j), np.cross(s, lid), lid, (69, 12, 47), A)
    for i in range(6):                                           # buttons, and the red light
        w.plate(P(66 + 0 * i, -56 + 20 * i, 182), u, f, (14, 10, 15), (B, C)[i % 2])
    for a in (-1, 0, 1):                                         # the slot and the tray
        w.plate(P(a * 56, 112, 78), W.unit(u + f * 0.3), s, (46, 8, 52), B)
    w.part = "ray"
    for i in range(9):
        a = (i - 4) / 4
        v = W.unit(u + s * a * 0.8 + f * 0.25)
        for j in range(3):
            w.plate(P(a * 60, 10, 215) + v * (52 * j + 14), f, v, (8, 6, 34), C)


def office(w):
    """They have come to look at it."""
    w.part = "people"
    K = 1.9
    f = W.unit(way(0.02) - Y * (way(0.02) @ Y))
    s = np.cross(Y, f)
    for i, a in enumerate((0.75, 1.25, 1.75, 2.25, 2.8, -0.85, -1.4, -2.0)):
        o = f * math.cos(a) + s * math.sin(a)
        d = W.unit(Y * G0 + o * (255 + 30 * (i % 2)))
        person(w, d * (G0 - 4), d, -o, (B, C, A)[i % 3], (C, A, B)[i % 3], ((0.3, 1.6), (0.3, 0.3), (1.1, 1.1), (2.2, 0.3), (0.3, 0.3), (1.6, 0.3), (0.3, 2.6), (0.4, 0.4))[i], K)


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
    """Carpet tiles, with the marks where the desks were."""
    def hue(lat, q):
        a, b = int((lat + math.pi / 2) / math.pi * 32), int(q / math.tau * 24)
        if a % 8 in (2, 3) and b % 4 in (1, 2) and abs(lat) < 1.2:
            return (A, B, C)[(a // 8 + b // 4) % 3], 3
        return W.BLUE, 0
    ball(w, 32, 24, hue)


def build(w):
    office(w)
    machine(w)
    copies(w)
    core(w)
    land.first(w, "people", "glass", "hand", "machine", "paper", "ray", "core")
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


E = even(N)


def by(k, off, up, ahead, fov=90):
    c = way(E[k])
    v = W.unit(way(E[k] + 0.002) - way(E[k] - 0.002))
    o = W.unit(c - v * (c @ v))
    return look(c + o * up + np.cross(v, o) * off - v * 230, c + v * ahead, fov, o)


SHOTS = {
    "whole": look(W.unit(way(E[4]) + Y * 420) * 1110, Y * 90, 92, Y),
    "machine": look(W.unit(way(0.0) + Y * 300) * 960 + X * 120, Y * 560, 90, Y),
    "first": by(3, 40, 270, -10, 84),
    "flipped": by(6, -60, 270, -10, 84),
    "last": by(24, 60, 270, 0, 90),
    "office": look(Y * 760 - W.unit(way(0.02) - Y * (way(0.02) @ Y)) * 460, Y * 560, 88, Y),
}
PARTS = {"nucleus": "Flock", "membrane": "Pawprints", "cytoplasm": ("Leaf", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Swallow", "Space", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
