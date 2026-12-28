"""Forty-one. Forty-two. Was that one a goat?
"""
import math

import numpy as np

import land
import world as W

KEY = "countsheep"
SEED = 2311
NAME = "Start Again from One"
DESCRIPTION = "The core is somebody in bed, with the quilt up to the chin and a nightcap on, trying to get to sleep by counting sheep. The sheep come round in a long line that winds from one end of the room to the other, and they jump a gate each time they pass over the bed. It would have worked by now, but one of them has stopped dead in front of its gate, and one is not a sheep. Join the line and jump when they do."
ORIGIN = {
    "maker": "somebody who has to be up at six",
    "today": "whole flocks go by here and nobody has ever counted one",
    "needs": "a gate, a great many sheep, and an early start",
}
G0 = 456.0
H = W.frame([0.80, 0.18, 0.57], [-0.30, 0.95, 0.12])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is up out of the bed; X is where the pillow is
A, B, C = W.TEAMS                                                # the quilt, wool, the one in bed
LAPS = 4
SPAN = 1.02
RING = 806.0
FLOCK = 56
STOPPED, GOAT = 27, 38


def way(t):
    """The line they walk, t from 0 to 1: a winding round X, from the feet of the bed to the pillow."""
    b = -SPAN + 2 * SPAN * t
    a = math.tau * LAPS * t
    return X * math.sin(b) + (-Y * math.cos(a) + Z * math.sin(a)) * math.cos(b)


def leap(t):
    """How high they are off the path. There is a gate at the top of every lap."""
    x = math.remainder(LAPS * t, 1.0) / 0.085
    return 92 * max(0.0, 1 - x * x)


def track(t):
    """(place on the path, up, onward)"""
    d = way(t)
    v = way(t + 1e-3) - way(t - 1e-3)
    return d * RING, d, W.unit(v - d * (v @ d))


def sheep(w, p, u, f, K, kind=0, pitch=0.0):
    s = np.cross(u, f)
    f, u = W.unit(f * math.cos(pitch) + u * math.sin(pitch)), W.unit(u * math.cos(pitch) - f * math.sin(pitch))
    P = lambda x, y, z: p + (s * x + f * y + u * z) * K
    goat = kind == 2
    w.part = "sheep"
    m = 5
    for j in range(m):
        q = (j + 0.5) / m * 2 - 1
        r = (20 if goat else 28) * math.sqrt(1 - 0.72 * q * q)
        n = 8
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            g = s * math.cos(a) + u * math.sin(a)
            w.plate(P(0, q * 42, 48) + g * r * K, W.unit(g + f * q * 0.5), np.cross(f, g), (17.5 * K, 9 * K, math.tau * r / n * 0.95 * K), C if goat else B)
    w.part = "head"
    w.plate(P(0, 58, 66), W.unit(f + u * 0.25), u, (17 * K, 26 * K, 22 * K), C if goat else W.BLUE)
    w.plate(P(0, 74, 59), W.unit(f + u * 0.1), u, (12 * K, 8 * K, 13 * K), W.BLUE)
    for x in (-1, 1):
        if goat:
            w.plate(P(x * 7, 50, 90), s, W.unit(u - f * 0.5), (6 * K, 6 * K, 28 * K), A)
            w.plate(P(x * 7, 36, 106), s, W.unit(-f + u * 0.1), (5 * K, 5 * K, 18 * K), A)
        else:
            w.plate(P(x * 16, 54, 70), W.unit(u + f * 0.3), s, (8 * K, 4 * K, 15 * K), W.BLUE)
        for y in (-26, 26):
            k = 0.5 * math.copysign(1, y) * (1 if pitch or kind == 0 else 0)
            w.plate(P(x * 11, y + 9 * k, 11), s, W.unit(u - f * k), (7 * K, 7 * K, 25 * K), W.BLUE)
    if goat:
        w.plate(P(0, 68, 44), f, u, (7 * K, 5 * K, 18 * K), A)


def flock(w):
    for i in range(FLOCK):
        t = 0.012 + 0.976 * i / (FLOCK - 1)
        if i in (STOPPED + 1, STOPPED + 2):
            continue                                             # they went on without it
        if i == STOPPED:
            t = 2 / LAPS - 0.031
        p, u, f = track(t)
        h = 0 if i == STOPPED else leap(t)
        d = (leap(t + 0.002) - leap(t - 0.002)) / (0.004 * math.tau * LAPS * RING * math.cos(-SPAN + 2 * SPAN * t))
        sheep(w, p + u * (6 + h), u, f, 0.98 + 0.07 * math.sin(i * 1.7), 2 if i == GOAT else (1 if i == STOPPED else 0), 0.0 if i == STOPPED else math.atan(d))


def lane(w):
    """Grass, one lane wide, and the gates."""
    w.part = "lane"
    n = 270
    for i in range(n):
        t = (i + 0.5) / n
        p, u, f = track(t)
        q = track(t + 0.5 / n)[0] - track(t - 0.5 / n)[0]
        L = np.linalg.norm(q)
        s = np.cross(u, f)
        for x in (-1, 1):
            w.plate(p + s * x * 23 - u * 4, u, f, (43, 7, L * 0.95), A if (i // 3 + (x > 0)) % 2 else W.BLUE)
        if i % 16 == 5:
            w.sow(p, u, (W.BED, W.CLIMB, W.LEDGE)[i // 16 % 3])
    for k in range(LAPS + 1):
        p, u, f = track(min(0.999, max(0.001, k / LAPS)))
        s = np.cross(u, f)
        w.part = "gate"
        for x in (-1, 1):
            w.plate(p + s * x * 66 + u * 42, f, u, (13, 13, 88), C)
        for j in range(4):
            w.plate(p + u * (16 + 17 * j), f, s, (8, 7, 116), C if j % 2 else W.BLUE)
        w.plate(p + u * 42 + f * 9, f, W.unit(s * 100 + u * 50), (8, 6, 116), C)


def bed(w):
    """A head on a pillow at one end of the core and a quilt over all the rest."""
    chin = 0.30
    m = 32
    face = W.unit(X * 0.80 + Y * 0.60)
    fu = W.unit(X - face * (X @ face))                           # up the face, toward the top of the head
    fs = np.cross(fu, -face)                                     # right, for somebody looking down at it
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = X * math.sin(lat) + (Y * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - Y * math.sin(q)
            up = d @ Y
            edge = chin + 0.05 * math.sin(5 * q)
            if math.sin(lat) < edge and up > -0.35:
                a, b = math.floor((lat + 2) / 0.30), math.floor(q / math.tau * 12)
                fold = 13 * math.sin(3 * q + 5 * lat)
                w.part = "quilt"
                hem = math.sin(lat) > edge - 0.10
                w.plate(d * (G0 - 4 + fold), d, t, (math.pi * G0 / m * 0.94, 10, math.tau * r / n * 0.94), C if hem else ((A, W.BLUE, B, W.BLUE)[(a + b) % 4]))
                if (3 * i + 5 * j) % 9 == 0:
                    w.sow(d * (G0 + 2 + fold), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
            else:
                w.part = "sheet"
                skin = d @ face > 0.80
                w.plate(d * (G0 - 16 + (10 if skin else 0)), d, t, (math.pi * G0 / m * 0.93, 8, math.tau * r / n * 0.93), C if skin else W.BLUE)
    on = lambda a, b, h: (lambda d: d * (G0 + h))(W.unit(face + fs * a + fu * b))
    w.part = "face"
    for x in (-1, 1):
        for q in range(5):                                       # eyes, shut, with the lashes
            a = x * (0.15 + 0.062 * q)
            b = 0.03 - 0.045 * math.sin(math.pi * (q + 0.5) / 5)
            w.plate(on(a, b, 14), W.unit(on(a, b, 0)), fs * 1.0 + fu * 0.3 * x * (q - 2) / 2, (11, 12, 27), W.BLUE)
            w.plate(on(a, b - 0.05, 12), W.unit(on(a, b, 0)), fu + fs * 0.2 * x * (q - 2), (7, 8, 19), W.BLUE)
        for q in range(4):
            a = x * (0.13 + 0.08 * q)
            w.plate(on(a, 0.17 + 0.03 * math.sin(q), 14), W.unit(on(a, 0.17, 0)), fs - fu * 0.16 * x * (q - 1), (13, 14, 33), B)
    for q in range(4):
        w.plate(on(0, 0.02 - 0.05 * q, 16 + 9 * q), W.unit(face), fs, (22, 20 + 6 * q, 22 + 6 * q), C)
    for i in range(10):                                          # a small round mouth
        a = math.tau * i / 10
        w.plate(on(0.075 * math.cos(a), -0.27 + 0.062 * math.sin(a), 13), face, fu * math.cos(a) - fs * math.sin(a), (11, 12, 23), B)
    w.part = "cap"
    base = W.unit(X * 0.95 + Y * 0.16)
    for j in range(15):
        q = j / 14
        c = base * (420 + 300 * q - 60 * q * q) + Y * -330 * q ** 2.2 + Z * 190 * q ** 2
        nx = base * (300 - 120 * q) + Y * -726 * q ** 1.2 + Z * 380 * q
        v = W.unit(nx)
        e1, e2 = W.tangent_pair(v)
        r = 178 * (1 - q) ** 0.8 + 12
        n = max(6, round(22 * (1 - q) + 5))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            g = e1 * math.cos(a) + e2 * math.sin(a)
            p = c + g * r
            if np.linalg.norm(p) < G0 + 4:
                continue
            w.plate(p, W.unit(g + v * 0.45), np.cross(v, g), (22, 8, math.tau * r / n * 0.94), B if j % 4 < 2 else W.BLUE)
    tip = base * 660 + Y * -350 + Z * 206
    for d in W.fibonacci(26):
        w.plate(tip + np.array(d) * 30, np.array(d), W.tangent_pair(np.array(d))[0], (15, 15, 17), C)


def snores(w):
    """Three of them, getting bigger."""
    w.part = "snore"
    face = W.unit(X * 0.80 + Y * 0.60)
    right, up = Z, None
    for k in range(3):
        d = W.unit(face + Z * (0.34 + 0.20 * k) + X * 0.18 * k)
        c = d * (560 + 82 * k)
        look_in = -d
        up = W.unit(X - d * (X @ d))
        right = np.cross(up, look_in)
        s = 34 + 18 * k
        for z in (-1, 1):
            w.plate(c + up * z * s, d, right, (s * 0.42, 12, s * 2), W.TEAMS[(k + 1) % 3])
        v = right * s * 0.8 + up * s * 0.8
        w.plate(c, d, W.unit(v), (s * 0.42, 12, s * 1.75), W.TEAMS[(k + 1) % 3])


def build(w):
    flock(w)
    lane(w)
    bed(w)
    snores(w)
    land.first(w, "sheep", "head", "gate", "face", "snore", "cap", "quilt", "sheet", "lane")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




def beside(t, side, h, ahead=0.0):
    p, u, f = track(t)
    return p + np.cross(u, f) * side + u * h + f * ahead


SHOTS = {
    "whole": look(X * 1000 + Y * 480, X * 0.0, 92, Y),
    "gate": look(beside(1 / LAPS, 330, 150, 60), beside(1 / LAPS, 0, 90), 86, track(1 / LAPS)[1]),
    "stopped": look(beside(2 / LAPS, 250, 130, 190), beside(2 / LAPS - 0.02, 0, 55), 84, track(2 / LAPS)[1]),
    "goat": look(beside(0.692, 290, 120, 110), beside(0.692, 0, 60), 84, track(0.692)[1]),
    "face": look(W.unit(X * 0.80 + Y * 0.60) * 960, W.unit(X * 0.78 + Y * 0.60) * 456, 80, X),
    "line": look(beside(0.40, 10, 230, -260), beside(0.40, 0, 40, 190), 92, track(0.40)[1]),
}
PARTS = {"nucleus": "Rootball", "membrane": "Onestickplease", "cytoplasm": ("Pappus", "streams"), "sky": "Readyornotthen"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Firefly", "Charge", 6), ("Beetle", "Mass", 3), ("Swallow", "Space", 3))]
HIVES = []
