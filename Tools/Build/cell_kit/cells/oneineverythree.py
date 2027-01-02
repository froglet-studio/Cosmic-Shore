"""Crochet with one stitch too many in every three, so that it cannot lie flat.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "oneineverythree"
SEED = 3221
NAME = "It Was Going to Be a Hat"
DESCRIPTION = "The pattern said to put in one extra stitch in every three, and it did not say when to stop. The first few rounds were a hat. After that there was a little more edge than there was hat to go round, and the edge had to go somewhere, so it went up and down. The next round had half as much again. It has not been flat since Thursday. A professor came and said that it was a perfect model of a kind of space that people had been trying to draw for two hundred years, and could she borrow it. Your grandmother said that she could have it when it was finished. Fly along one of the folds from the edge right in to the middle, and look how quickly it goes from a hem to a hat."
ORIGIN = {
    "maker": "one hook, and somebody who does as the pattern says",
    "today": "forty times more edge than a flat one would have",
    "needs": "a floor with too much floor in it",
}
G0 = 456.0
IN, OUT = 500.0, 1085.0
H = W.frame([0.22, 0.93, 0.28], [0.95, -0.15, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

FOLDS = ((3, 0.3, 0.00, 250.0), (7, 1.9, 0.30, 170.0), (17, 0.7, 0.60, 88.0))   # how many, where, from how far out, how deep


def sheet(q, f):
    """q round and f from the hat (0) to the hem (1)."""
    r = IN + (OUT - IN) * f
    h = 40 * math.sin(2 * q)
    for n, at, start, deep in FOLDS:
        g = max(0.0, (f - start) / (1 - start))
        h += deep * g ** 1.25 * math.sin(n * q + at + 0.8 * math.sin(q))
    h = max(-560, min(560, h))
    lat = h / 860
    r = r - 34 * abs(math.sin(8.5 * q)) * max(0, f - 0.6)
    return (X * math.cos(q) + Z * math.sin(q)) * r * math.cos(lat) + Y * r * math.sin(lat)


ROUNDS = 13
HUES = (B, W.BLUE, B, C, W.BLUE, C, A, W.BLUE, A, B, C, C, A)


def crochet(w):
    fine = np.linspace(0, math.tau, 1441)
    for k in range(ROUNDS):
        f = (k + 0.5) / ROUNDS
        P = np.array([sheet(q, f) for q in fine])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        n = round(d[-1] / 40)
        for i in range(n):
            q = float(np.interp((i + 0.5) / n * d[-1], d, fine))
            p = sheet(q, f)
            v = sheet(q + 0.004, f) - sheet(q - 0.004, f)
            o = sheet(q, f + 0.03) - sheet(q, f - 0.03)
            u = W.unit(np.cross(v, o))
            tall = np.linalg.norm(o) / 0.06 / ROUNDS
            v = W.unit(v)
            o = W.unit(o - v * (o @ v))
            w.part = "hem" if k == ROUNDS - 1 else "stitch"       # each stitch a little post, leaning, with a loop over it
            z = 1 if i % 2 else -1
            w.plate(p + u * 3.5 * z, u, o + v * 0.16, (d[-1] / n * 0.94, 13, tall * 0.94), HUES[k])


def hat(w):
    """The part that was going to be a hat, which the core is still wearing."""
    w.part = "hat"
    for k in range(9):
        a = 0.10 + 0.135 * k
        n = max(6, round(math.tau * math.sin(a) * 490 / 46))
        for i in range(n):
            q = math.tau * (i + 0.5 * (k % 2)) / n
            d = Y * math.cos(a) + (X * math.cos(q) + Z * math.sin(q)) * math.sin(a)
            t = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * 486, d, t, (62, 13, math.tau * math.sin(a) * 490 / n * 0.94), (C, W.BLUE, B)[k % 3])
    for d in W.fibonacci(60):                                     # and its bobble
        d = np.asarray(d, float)
        w.part = "bobble"
        w.plate(Y * 560 + d * 62, d, W.tangent_pair(d)[0], (25, 15, 25), A if d[0] + d[1] > 0 else C)


def hook(w):
    """The hook, as long as a bus, with the last loop still on it."""
    w.part = "hook"
    q = 0.9
    e = sheet(q, 1.0)
    u = W.unit(e)
    x = W.unit(np.cross(u, Y))
    v = W.unit(x * 0.8 + Y * 0.75 - u * 0.25)
    a, b = W.tangent_pair(v)
    c = e - u * 26
    for g in range(11):
        for j in range(6):
            s = math.tau * j / 6
            o = a * math.cos(s) + b * math.sin(s)
            r = 12 if g else 9
            m = c + v * (34 * g - 30)
            if np.linalg.norm(m) < 1120:
                w.plate(m + o * r, o, v, (math.tau * r / 6 * 0.95, 5, 32), W.BLUE if g not in (4, 5) else B)
    for g in range(4):
        s = 0.6 * g
        w.plate(c - v * (54 + 14 * math.sin(s * 1.6)) + b * (10 * g), a, v * math.cos(s * 1.6) + b * math.sin(s * 1.6), (14, 9, 20), W.BLUE)


def visitors(w):
    w.part = "people"
    for k in range(9):
        q = 1.2 + 0.23 * k
        a = 2.15 + 0.10 * (k % 3)
        d = Y * math.cos(a) + (X * math.cos(q) + Z * math.sin(q)) * math.sin(a)
        f = X * math.cos(q + 1.2) + Z * math.sin(q + 1.2)
        person(w, d * (G0 + 3), d, f if k % 2 else -f, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.5, 2.5), (1.5, 0.3), (2.8, 0.4))[k % 3], 1.2)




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
    ball(w, 32, 10, lambda lat, q: (W.BLUE, 0))




def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    visitors(w)
    hook(w)
    hat(w)
    crochet(w)
    core(w)
    air.fill(w, "shell", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="button")
    land.first(w, "people", "hook", "bobble", "hem", "stitch", "hat", "core")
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





def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


SHOTS = {
    "whole": look(eye(0.5, 760, 850), eye(0.5, -120, -60), 106, Y),
    "side": look(eye(2.6, 1120, 160), eye(2.6, 300, -20), 108, Y),
    "fold": look(eye(4.15, 1000, 60), eye(4.35, 560, 40), 112, Y),
    "hat": look(eye(3.3, 520, 830), eye(3.3, 90, 480), 96, Y),
    "hook": look(eye(1.35, 1020, 420), eye(0.85, 960, 80), 100, Y),
    "under": look(eye(5.4, 640, -760), eye(5.6, 420, 0), 108, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Knitting", "cytoplasm": ("Haberdashery", "even"), "sky": "Winterroom"}
FLORA = [
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Lampris", "Mass", 4), ("PeacockSpider", "Space", 4), ("Casuarius", "Charge", 2), ("Aphrodita", "Time", 4), ("Pseudobiceros", "Time", 4))]
HIVES = []
