"""A gambling wheel round the core, with the ball on its last lap.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "boundtobered"
SEED = 3130
NAME = "It Has Got to Be Orange This Time"
DESCRIPTION = "It has been blue nine times running, so everybody has put everything on orange, because it has got to be orange this time. The wheel goes all the way round the core with thirty-seven pockets in it, and the ball is on its last lap round the rim, getting slower, just before it starts to rattle. The wheel does not know what it did last time. It is a wheel. Skim round the bowl behind the ball, drop through the pockets, and look for the one at the bottom that belongs to nobody but the house."
ORIGIN = {
    "maker": "a clever man who was trying to build a wheel that never stopped",
    "today": "what falls here falls where anybody could have said",
    "needs": "a wheel with no memory and people with too much",
}
G0 = 456.0
H = W.frame([0.26, 0.56, 0.79], [-0.30, 0.80, -0.52])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

N = 37


def at(q, r, y=0.0):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def bowl(w):
    """The rim, the slope with its little brass diamonds, the ring of pockets, and the turned middle."""
    w.part = "rim"
    m = 96
    for i in range(m):
        q = math.tau * i / m
        o = at(q, 1)
        t = np.cross(Y, o)
        w.plate(at(q, 1050, 214), Y, t, (46, 26, math.tau * 1050 / m * 0.95), C if i % 2 else W.BLUE)
        w.plate(at(q, 1062, 172), o, t, (54, 12, math.tau * 1062 / m * 0.95), W.BLUE)
    w.part = "slope"
    for k in range(4):
        r0, r1 = 1030 - 62 * k, 1030 - 62 * (k + 1)
        y0, y1 = [178 - 46 * v + 3.4 * v * v for v in (k, k + 1)]
        m = 78
        for i in range(m):
            q = math.tau * (i + 0.5 * (k % 2)) / m
            a, b = at(q, r0, y0), at(q, r1, y1)
            v = a - b
            t = np.cross(Y, at(q, 1))
            w.plate((a + b) / 2, np.cross(t, v), v, (math.tau * (r0 + r1) / 2 / m * 0.95, 9, np.linalg.norm(v) * 0.95), B if (i // 6 + k) % 3 == 0 else W.BLUE)
    w.part = "diamond"                                            # what the ball hits, so that nobody can work it out
    for i in range(12):
        q = math.tau * i / 12 + 0.1
        o, t = at(q, 1), np.cross(Y, at(q, 1))
        v = t if i % 2 else W.unit(o * 0.86 + Y * 0.5)
        n = W.unit(Y * 0.86 - o * 0.5)
        for g in (-1, 1):
            w.plate(at(q, 912, 118) + v * g * 17, n, v + np.cross(n, v) * 0.5, (15, 20, 40), C)
    w.part = "pocket"
    for i in range(N):
        q = math.tau * i / N
        hue = W.BLUE if i == 0 else C if i % 2 else A
        t = np.cross(Y, at(q, 1))
        wide = math.tau * 700 / N
        for g in range(3):
            w.plate(at(q, 750 - 38 * g, 18 - 13 * g), Y, at(q, 1), (wide * (750 - 38 * g) / 700 * 0.88, 9, 36), hue)
        w.plate(at(q, 640, -6), at(q, 1), t, (54, 9, wide * 0.84), hue)
        p = at(q + math.pi / N, 1)
        w.plate(p * 706 + Y * 28, np.cross(Y, p), p, (52, 7, 122), B)
    w.part = "cone"                                               # the middle turns, and slopes down to the pockets
    for k in range(2):
        m = 60 - 8 * k
        r = 606 - 46 * k
        for i in range(m):
            q = math.tau * i / m
            o = at(q, 1)
            w.plate(o * r + Y * (34 + 27 * k), W.unit(Y + o * 0.6), np.cross(Y, o), (52, 9, math.tau * r / m * 0.95), W.BLUE if i % 4 else C)


def ball_and_track(w):
    """Its last lap: where it is, and where it was, coming down off the rim."""
    q0 = 2.1
    w.part = "ball"
    c = at(q0, 962, 192)
    for e in W.fibonacci(60):
        e = np.asarray(e, float)
        w.plate(c + e * 62, e, np.cross(e, Y + X * 0.1), (27, 8, 27), C)
    w.part = "track"
    for i in range(70):
        q = q0 - 0.09 - 0.066 * i
        lift = 176 + 0.45 * i
        o = at(q, 1)
        w.plate(o * (968 + 0.5 * i) + Y * lift, Y, np.cross(Y, o), (max(5, 26 - 0.3 * i), 6, 42), C if i < 34 else W.BLUE)


def cast(w):
    """All round the rail, with everything they have in front of them."""
    for i in range(22):
        q = math.tau * (i + 0.5) / 22
        o = at(q, 1)
        w.part = "people"
        c = at(q, 1046, 230)
        if np.linalg.norm(c) > 1085:
            c *= 1085 / np.linalg.norm(c)
        person(w, c, Y, -o, (A, B, C)[i % 3], (B, C, A)[i % 3], ((2.8, 2.8), (0.4, 1.8), (1.5, 1.5), (0.2, 0.2))[i % 4], 0.62)
    w.part = "chips"                                              # on the underside, the table it is all paid for on
    for k in range(20):
        d = np.asarray(W.fibonacci(46)[2 * k + 4], float)
        d = W.unit(d - Y * (d @ Y) - Y * (0.35 + 0.6 * ((k * 0.618) % 1)))
        s, f = W.tangent_pair(d)
        hue = C if k % 4 else (A, B)[k // 4 % 2]
        for g in range(3 + (k * 5) % 8):
            m = 6
            for j in range(m):
                a = math.tau * (j + 0.5 * (g % 2)) / m
                e = s * math.cos(a) + f * math.sin(a)
                w.plate(d * (G0 + 6 + 13 * g) + e * 21, d, np.cross(d, e), (24, 10, 24), hue if g % 3 else W.BLUE)
        if k % 3 == 0:
            p = W.unit(d * G0 + s * 82)
            w.part = "people"
            person(w, p * (G0 + 2), p, -s, (B, A, C)[k % 2], C, ((1.6, 1.6), (2.7, 0.3))[k % 2], 1.2)
            w.part = "chips"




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
    """The middle of the wheel above, and the cloth below, ruled in squares."""
    def hue(lat, q):
        if lat > 0.9:
            return (C if int(q / (math.tau / 8)) % 2 else W.BLUE), 0
        if lat < -0.35:
            return ((A if int(q / (math.tau / 12)) % 2 else B) if int((lat + 2) / 0.28) % 2 else W.BLUE), 0
        return W.BLUE, 0
    ball(w, 34, 12, hue)


def build(w):
    cast(w)
    ball_and_track(w)
    bowl(w)
    core(w)
    land.first(w, "people", "ball", "diamond", "pocket", "chips", "track", "rim", "slope", "cone", "core")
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




SHOTS = {
    "whole": look(Y * 960 + X * 420 + Z * 260, Y * 20, 112, X),
    "ball": look(at(1.62, 1000, 330), at(2.12, 940, 140), 98, Y),
    "pockets": look(at(4.0, 850, 200), at(4.5, 690, 0), 100, Y),
    "behind": look(at(1.2, 940, 250), at(2.0, 930, 150), 104, Y),
    "under": look(-Y * 860 + X * 420 + Z * 160, -Y * 440, 100, X),
    "across": look(at(0.3, 1010, 330), at(3.4, 760, 30), 108, Y),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Isthisoneanybodys", "cytoplasm": ("Secondserve", "streams"), "sky": "Ifyouwouldntmind"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.28},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.28},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.28},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 4), ("Swallow", "Space", 4), ("Silkmoth", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
