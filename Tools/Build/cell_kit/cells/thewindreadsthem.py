"""Ropes of little flags going out in every direction from a few tall poles on the tops of the mountains.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "thewindreadsthem"
SEED = 3800
NAME = "The Wind Reads Them Out"
DESCRIPTION = "There is a pole at the top of the pass, and everybody who comes up here ties a rope to it with flags on, and ties the other end to something else, and goes down again. The colours always come in the same order. There is a bit of writing on every flag. You do not have to read it. That is what the wind is for. It comes over the pass all day and all night and it reads out every single one of them, over and over, to anybody who is down there, and it does not leave anybody out. After a year or two the writing has all gone. That is not a sad thing. It means that it has been read. Then you tie on some new ones. Go along a rope with the wind behind you, and see if you can hear what it says."
ORIGIN = {
    "maker": "a pole, and a rope, and something to tie it to",
    "today": "the same colours, always in the same order",
    "needs": "a great deal of wind",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.96, -0.13, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


PASSES = [W.unit(np.asarray(d, float)) for d in W.fibonacci(9)]
TIP = 1010.0
G = 500.0


def ground(d):
    """Mountains, with a pole on every one of them."""
    r = G + 12 * math.sin(5 * (d @ X) + 3 * (d @ Z))
    for i, p in enumerate(PASSES):
        a = math.acos(max(-1, min(1, d @ p)))
        r += (170 + 22 * math.sin(2 * i)) * max(0.0, 1 - a / 0.50) ** 1.25
    return r


def mountains(w):
    for i, d in enumerate(W.fibonacci(1150)):
        d = np.asarray(d, float)
        r = ground(d)
        x, y = W.tangent_pair(d)
        g = [(ground(W.unit(d + e * 0.03)) - ground(W.unit(d - e * 0.03))) / (0.06 * r) for e in (x, y)]
        n = W.unit(d - x * g[0] - y * g[1])
        w.part = "rock"
        w.plate(d * r, n, W.tangent_pair(n)[0], (0.089 * r, 13, 0.089 * r), B if 524 < r < 548 else W.BLUE)      # a line of something purple, just above where the grass stops
        if r < 520 and i % 9 == 2:
            w.sow(d * (r + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])


def poles(w):
    for k, p in enumerate(PASSES):
        lo = ground(p)
        m = 6
        x, y = W.tangent_pair(p)
        w.part = "pole"
        for h in range(m):
            w.plate(p * (lo + (TIP - lo) * (h + 0.5) / m), x, p, (15, 15, (TIP - lo) / m * 0.98), C if h % 2 else W.BLUE)
        w.plate(p * (TIP + 10), p, x, (34, 11, 34), C)
        w.part = "cairn"                                          # and a heap of stones, everybody has put one on
        for h in range(4):
            r = 58 - 14 * h
            for j in range(6):
                a = math.tau * (j + 0.5 * (h % 2)) / 6
                e = x * math.cos(a) + y * math.sin(a)
                w.plate(p * (lo + 8 + 19 * h) + e * r * 0.8, W.unit(p + e * 0.5), np.cross(p, e), (30, 15, r * 0.95), W.BLUE)


ORDER = (W.BLUE, C, A, B, C)


def rope(w, a, b, sag, wave, long_=1.0):
    """From a to b, hanging, with the flags all blown the same way."""
    L = np.linalg.norm(b - a)
    n = max(4, round(L / 47))
    d = W.unit(b - a)
    m = (a + b) / 2
    down = -W.unit(m)
    P = [a + (b - a) * g + down * sag * 4 * g * (1 - g) for g in np.linspace(0, 1, n + 1)]
    if min(np.linalg.norm(p) - ground(W.unit(p)) for p in P[1:-1]) < 30:
        return False
    wind = W.unit(X * 0.4 + Z * 0.9 + Y * 0.2)
    for i in range(n):
        p, q = P[i], P[i + 1]
        f = W.unit(q - p)
        c = (p + q) / 2
        u = W.unit(c)
        u = W.unit(u - f * (u @ f))
        s = np.cross(u, f)
        blow = 0.75 * (1 if s @ wind > 0 else -1) + 0.4 * math.sin(1.3 * i + wave)
        hang = W.unit(-u + s * blow)
        w.part = "rope"
        w.plate(c, u, f, (6, 6, np.linalg.norm(q - p) * 0.98), W.BLUE)
        w.part = "flag"
        H = 40 * long_
        w.plate(c + hang * (H / 2 + 6), W.unit(np.cross(hang, f)), hang, (np.linalg.norm(q - p) * 0.76, 7, H), ORDER[i % 5])
    return True


def ropes(w):
    for i, p in enumerate(PASSES):
        for j in range(i):                                        # from one top to the next one
            q = PASSES[j]
            if p @ q > 0.05:
                rope(w, p * (TIP - 8), q * (TIP - 8), 40, i + j)
        x, y = W.tangent_pair(p)
        for k in range(9):                                        # and down to the ground, all round
            a = math.tau * (k + 0.3 * (i % 2)) / 9
            e = x * math.cos(a) + y * math.sin(a)
            d = W.unit(p + e * (0.44 + 0.07 * math.sin(3 * k + i)))
            foot = d * (ground(d) + 34)
            if rope(w, p * (TIP - 40), foot, 22, k):
                w.part = "stake"
                w.plate(d * (ground(d) + 17), W.tangent_pair(d)[0], d, (12, 12, 38), C)


def folk(w):
    for k in range(8):
        p = PASSES[k]
        x, y = W.tangent_pair(p)
        a = 1.9 * k
        e = x * math.cos(a) + y * math.sin(a)
        d = W.unit(p + e * 0.155)
        c = d * (ground(d) + 9)
        w.part = "people"
        person(w, c, d, W.unit(-e + d * (e @ d)), (B, A, C)[k % 3], (C, B, A)[k % 3], ((2.7, 2.7), (0.3, 0.3), (1.4, 1.4))[k % 3], 0.72)
        if k % 3 == 1:                                            # and one who carried it all up, and has horns
            d = W.unit(p + e * 0.30)
            f = W.unit(np.cross(d, e))
            s = np.cross(d, f)
            c = d * (ground(d) + 10)
            w.part = "yak"
            for i in (-1, 1):
                for j in (-1, 1):
                    w.plate(c + f * i * 25 + s * j * 11 + d * 13, s, d, (11, 11, 26), B)
            w.plate(c + d * 44, d, f, (40, 40, 76), B)
            w.plate(c + f * 48 + d * 44, f, s, (30, 22, 26), B)
            for j in (-1, 1):
                w.plate(c + f * 48 + s * j * 24 + d * 65, s, W.unit(d + s * j * 0.8), (7, 7, 26), W.BLUE)
            w.plate(c + d * 70, d, s, (34, 9, 60), C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 7) % 3 else (A, 0))


def build(w):
    folk(w)
    poles(w)
    ropes(w)
    mountains(w)
    core(w)
    land.first(w, "people", "yak", "pole", "flag", "cairn", "stake", "rope", "rock", "core")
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




def near(k, r, a=0.0, off=0.0):
    p = PASSES[k]
    x, y = W.tangent_pair(p)
    return p * r + (x * math.cos(a) + y * math.sin(a)) * off


SHOTS = {
    "whole": look(eye(0.7, 860, 660), Y * 0, 110, Y),
    "pole": look(near(4, 900, 1.0, 330), near(4, 830), 104, PASSES[4]),
    "under": look(near(2, 700, 2.2, 260), near(2, 1000), 106, PASSES[2]),
    "along": look(near(5, 985, 0.9, 120), near(3, 930), 104, PASSES[5]),
    "valley": look(W.unit(PASSES[3] + PASSES[4] * 0.8) * 640, near(3, 900), 106, PASSES[3]),
    "top": look(near(6, 1080, 0.4, 170), near(6, 700), 104, X),
}
PARTS = {"nucleus": "Books", "membrane": "Carpstreamers", "cytoplasm": ("Airlift", "streams"), "sky": "Veryloud"}
FLORA = [
    {"species": "Cotton", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Pollen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
    {"species": "Teasel", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hornet", "Charge", 4), ("Draco", "Space", 4), ("Owlfly", "Time", 4), ("Sagittarius", "Mass", 4), ("Nyctosaurus", "Mass", 4))]
HIVES = []
