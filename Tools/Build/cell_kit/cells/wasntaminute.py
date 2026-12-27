"""It is all in the hips.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wasntaminute"
SEED = 2851
NAME = "That Was Not a Whole Minute"
DESCRIPTION = "Nine people are seeing who can keep a hoop going the longest. The core has one as well, five of them in fact, and is very good at it. Every hoop leans and dips and comes round again, a bit behind the one below. The grown-ups have got one each and look as if they are being chased by a wasp. A small girl has nine, from her knees up to her neck, and has not noticed that anybody is watching. One hoop is already on the ground, going round and round on its edge the way they do. Go in between the big hoops and follow a dip all the way round."
ORIGIN = {
    "maker": "somebody going round and round in the middle and trying not to look as if it matters",
    "today": "the things that circle the core here do it by themselves, with nobody trying",
    "needs": "a lawn, a lot of hoops, and a small girl",
}
G0 = 456.0
H = W.frame([0.20, 0.74, 0.64], [-0.36, 0.70, -0.62])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def hoop(w, c, up, r, wide, hues, tilt, turn, stripes=6, n=None):
    """One hoop leaning over by tilt, toward the side turn. Two tubes' worth of plates, so it is round from anywhere."""
    s, f = W.tangent_pair(up)
    lean = s * math.cos(turn) + f * math.sin(turn)
    n0 = W.unit(up * math.cos(tilt) + lean * math.sin(tilt))
    a1 = W.unit(lean - n0 * (lean @ n0))
    a2 = np.cross(n0, a1)
    n = n or max(16, round(math.tau * r / 44))
    for j in range(n):
        a = math.tau * (j + 0.5) / n
        q = a1 * math.cos(a) + a2 * math.sin(a)
        t = a2 * math.cos(a) - a1 * math.sin(a)
        hue = hues[int(j * stripes / n) % len(hues)]
        for i in range(4):
            b = math.tau * (i + 0.5) / 4
            e = q * math.cos(b) + n0 * math.sin(b)
            w.plate(c + q * r + e * wide * 0.5, e, t, (wide * 0.92, wide * 0.22, math.tau * (r + wide * 0.5 * math.cos(b)) / n * 0.95), hue)


def big(w):
    """The core's own. Each is a little behind the one below, so the dips go up in a stair."""
    w.part = "big"
    for i in range(5):
        y = -330 + 165 * i
        hoop(w, Y * y + (X * math.cos(1.25 * i) + Z * math.sin(1.25 * i)) * 50, Y, (780, 860, 900, 860, 780)[i], 46, ((A, W.BLUE), (B, W.BLUE), (C, W.BLUE), (B, W.BLUE), (A, W.BLUE))[i], 0.13, 1.25 * i, 12)


PEOPLE = []
for _k in range(9):
    _a = math.tau * _k / 9
    _e = 0.42 if _k % 2 else -0.30
    PEOPLE.append((_a, _e))


def seat(k):
    a, e = PEOPLE[k]
    d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(e) + Y * math.sin(e)
    f = W.unit(Y * 0.3 + np.cross(Y, d))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def players(w):
    for k in range(9):
        d, f, s = seat(k)
        if k == 4:                                                 # nine, and not even looking
            w.part = "people"
            person(w, d * (G0 - 4), d, f, C, B, (2.9, 2.9), 1.7)
            w.part = "hoop"
            for i in range(9):
                hoop(w, d * (G0 + 30 + 17 * i) + (s * math.cos(0.8 * i) + f * math.sin(0.8 * i)) * 13, d, 74 + 9 * math.sin(math.pi * i / 8), 12, ((A,), (C,), (B,))[i % 3], 0.13, 0.8 * i, 1, 18)
        elif k == 7:                                               # it is over
            w.part = "people"
            person(w, d * (G0 - 4), d, f, B, A, (0.3, 0.3), 1.35)
            w.part = "hoop"
            c = d * G0 + f * 190
            c = W.unit(c) * (G0 + 34)
            hoop(w, c, W.unit(c), 88, 14, (C, W.BLUE), 0.36, 0.9, 6)
            w.part = "wobble"
            for i in range(3):
                u = W.unit(c)
                g, h = W.tangent_pair(u)
                for j in range(9):
                    a = 0.22 * j + 2.1 * i
                    q = g * math.cos(a) + h * math.sin(a)
                    w.plate(W.unit(c + q * (118 + 13 * i)) * (G0 + 12), u, np.cross(u, q), (7, 6, 20), A)
        else:
            w.part = "people"
            hue = (A, C, B)[k % 3]
            person(w, d * (G0 - 4), d, W.unit(f + s * 0.3 * (-1) ** k), hue, (C, B, A)[k % 3], ((2.2, 1.7), (1.6, 2.4), (2.6, 2.6))[k % 3], 1.45)
            w.part = "hoop"
            hoop(w, d * (G0 + 62) + (s * math.cos(1.7 * k) + f * math.sin(1.7 * k)) * 30, d, 92, 15, ((C, W.BLUE), (B, W.BLUE), (A, W.BLUE))[k % 3], 0.30, 1.7 * k, 6)


def lawn(w):
    """Mown in stripes, with daisies."""
    w.part = "stripe"
    for i in range(24):
        lat = -1.32 + 2.64 * i / 23
        n = max(6, round(math.tau * 462 * math.cos(lat) / 50))
        if i % 2:
            continue
        for j in range(n):
            a = math.tau * j / n
            d = (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
            w.plate(d * (G0 + 5), d, np.cross(Y, d), (40, 7, 45), B)
    w.part = "daisy"
    for k, o in enumerate(W.fibonacci(64)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        s, f = W.tangent_pair(d)
        w.plate(d * (G0 + 16), s, d, (5, 5, 22), W.BLUE)
        for j in range(5):
            a = math.tau * j / 5 + k
            q = s * math.cos(a) + f * math.sin(a)
            w.plate(d * (G0 + 32) + q * 11, W.unit(d - q * 0.4), W.unit(q + d * 0.4), (9, 4, 16), A if k % 2 else C)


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
    players(w)
    big(w)
    lawn(w)
    core(w)
    land.first(w, "people", "hoop", "wobble", "big", "daisy", "stripe", "core")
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


def by(k, a, h, x, th, fov=92):
    d, f, s = seat(k)
    return look(d * (G0 + h) + (f * math.cos(a) + s * math.sin(a)) * x, d * (G0 + th), fov, d)


SHOTS = {
    "whole": look(W.unit(X + Y * 0.42 + Z * 0.5) * 1140, X * 0, 98, Y),
    "girl": by(4, 0.5, 120, 260, 105),
    "over": by(7, 0.9, 190, 380, 60),
    "wasp": by(1, 0.4, 130, 270, 70),
    "between": look((X * math.cos(2.0) + Z * math.sin(2.0)) * 850 - Y * 70, (X * math.cos(2.9) + Z * math.sin(2.9)) * 850 + Y * 20, 100, Y),
    "top": look(Y * 1090 + X * 160, X * 0, 100, X),
}
PARTS = {"nucleus": "Balloons", "membrane": "Cilia", "cytoplasm": ("Fairground", "layers"), "sky": "Stormfront"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Time", 5), ("Firefly", "Charge", 4), ("Swallow", "Space", 5), ("Beetle", "Mass", 3))]
HIVES = []
