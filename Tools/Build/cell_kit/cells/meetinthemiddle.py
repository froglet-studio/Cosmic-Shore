"""Two round tunnels being dug towards each other, with one thin wall of chalk left between the two machines.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "meetinthemiddle"
SEED = 3760
NAME = "They Are Going to Meet in the Middle"
DESCRIPTION = "They began on opposite sides, seven years ago, and each of them has been digging towards where the other one said that they would be. The front of the machine is a wheel as big as a house, with teeth, and it goes round quite slowly and eats the chalk. Behind it they put up the wall in rings, one ring after another, thousands of them, so that when you look back it is like looking down a sleeve. Today there is only a yard left. Everybody has stopped. One of the men has put his ear against the wall, and he has his hand up, because he thinks that he can hear somebody on the other side with his ear against the wall. They were eleven inches out. After seven years. They have brought a flag each and one bottle."
ORIGIN = {
    "maker": "two countries, and some chalk",
    "today": "a wall in rings, one ring after another",
    "needs": "somebody on the other side, listening",
}
G0 = 456.0
H = W.frame([0.18, 0.95, 0.26], [0.97, -0.10, -0.24])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


RUN, WIDE = 800.0, 190.0
GAP = 0.20                                                        # half of what is left to dig, and a machine on each side of it


def way(q):
    """The middle of the tunnel. It goes down a little and comes up again."""
    return at(q, RUN + 22 * math.sin(2 * q + 0.5), 0.10 * math.sin(3 * q))


def going(q):
    p = way(q)
    f = W.unit(way(q + 0.003) - way(q - 0.003))
    u = Y - f * (Y @ f)
    u = W.unit(u)
    return p, f, u, np.cross(u, f)


def lining(w):
    """In rings. Every one of them is seven pieces and a small one, to lock it, and the small one is never in the same place twice."""
    n = 78
    for i in range(n):
        q = GAP + 0.10 + (math.tau - 2 * GAP - 0.20) * (i + 0.5) / n
        p, f, u, s = going(q)
        L = (math.tau - 2 * GAP - 0.20) * RUN / n
        mine = q < math.pi
        hue = (B if mine else A) if i % 3 == 0 else W.BLUE
        m = 14
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            e = s * math.cos(a) + u * math.sin(a)
            if e @ -W.unit(p) > 0.72 and i % 13 in (5, 6, 7):     # ways in, from beside
                continue
            key = j == (5 * i) % m
            w.part = "key" if key else "ring"
            w.plate(p + e * WIDE, e, f, (math.tau * WIDE / m * (0.55 if key else 0.95), 14, L * 0.94), C if key else hue)
        w.part = "track"
        for z in (-1, 1):
            w.plate(p - u * 138 + s * z * 24, u, f, (8, 10, L * 0.99), C)
        w.plate(p - u * 149, u, f, (112, 9, L * 0.62), W.BLUE)
        if i % 3 == 1:
            w.part = "lamp"
            for z in (-1, 1):
                w.plate(p + u * 118 + s * z * 118, W.unit(-u - s * z), f, (15, 9, 38), C)
        w.part = "pipe"
        w.plate(p + s * 152 - u * 18, s, f, (24, 24, L * 0.98), A if mine else B)
        if i % 5 == 3:
            w.sow(p - u * 142 - s * 96, u, (W.BED, W.CLIMB, W.LEDGE)[i // 5 % 3])


def machines(w):
    for z, hue, trim in ((1, B, A), (-1, A, B)):
        q = z * GAP
        p, f, u, s = going(q)
        f = -f * z                                                # the way that it is digging
        s = np.cross(u, f)
        w.part = "wheel"
        for k in range(8):                                        # arms, with the chalk going in between them
            a = math.tau * k / 8
            e = s * math.cos(a) + u * math.sin(a)
            for r in (62, 118, 168):
                w.plate(p + e * r, f, e, (40 if r < 160 else 54, 24, 53), hue)
                w.part = "tooth"
                w.plate(p + e * r + f * 24, np.cross(f, e), f, (9, 24, 22), C)
                w.part = "wheel"
        for j in range(24):
            a = math.tau * (j + 0.5) / 24
            e = s * math.cos(a) + u * math.sin(a)
            w.plate(p + e * 205, e, np.cross(f, e), (44, 15, math.tau * 205 / 24 * 0.93), hue)
        for j in range(6):
            a = math.tau * j / 6
            e = s * math.cos(a) + u * math.sin(a)
            w.plate(p + e * 17 + f * 6, W.unit(f + e * 0.3), np.cross(f, e), (28, 12, 20), C)
        w.part = "shield"
        for h in range(2):                                        # the tin that it all sits in
            c = p - f * (54 + 46 * h)
            for j in range(20):
                a = math.tau * (j + 0.5 * h) / 20
                e = s * math.cos(a) + u * math.sin(a)
                w.plate(c + e * 208, e, f, (62, 13, 44), trim if h else W.BLUE)


def chalk(w):
    """What is left, and it is not much, and the ground that the ends go into."""
    w.part = "chalk"
    for h in range(3):
        q = (h - 1) * 0.036
        p, f, u, s = going(q)
        for g in range(6):
            r = 34 + 52 * g
            m = max(5, round(math.tau * r / 58))
            for j in range(m):
                a = math.tau * (j + 0.5 * ((g + h) % 2)) / m
                e = s * math.cos(a) + u * math.sin(a)
                x = p + e * r + f * 7 * math.sin(3 * a + g)
                if h != 1 and g < 5:
                    continue
                w.plate(x, W.unit(f + e * 0.12 * math.sin(2 * a + g)), np.cross(f, e), (49, 13, math.tau * r / m * 0.93), W.BLUE if (g + h) % 3 else A)
    for z in (-1, 1):                                             # flints, in a line, the way they come
        for i in range(46):
            a = math.tau * i / 46
            q = z * (0.15 + 0.16 * math.sin(i * 2.4) ** 2)
            p, f, u, s = going(q)
            e = s * math.cos(a) + u * math.sin(a)
            r = 262 + 46 * math.sin(i * 1.3) ** 2
            c = p + e * r
            if 470 < np.linalg.norm(c) < 1120:
                w.part = "flint"
                w.plate(c, W.unit(e + f * math.sin(i)), np.cross(f, e), (46, 15, 40), W.BLUE if i % 4 else C)


def carts(w):
    for z, hue in ((1, B), (-1, A)):
        for k in range(9):
            q = z * (0.62 + 0.098 * k)
            p, f, u, s = going(q)
            c = p - u * 132
            w.part = "cart"
            if k == 0:                                            # the engine
                w.plate(c + u * 34, u, f, (52, 40, 62), C)
                w.plate(c + u * 66 - f * z * 12, u, f, (46, 22, 30), W.BLUE)
                continue
            for y in (-1, 1):
                w.plate(c + s * y * 26 + u * 34, W.unit(s * y - u * 0.35), f, (40, 7, 62), hue)
                w.plate(c + f * y * 32 + u * 34, f, s, (40, 7, 44), hue)
            w.plate(c + u * 48, W.unit(u + s * 0.2), f, (42, 20, 50), W.BLUE)


def folk(w):
    for z, hue in ((1, B), (-1, A)):                              # an ear on each side of the last yard, eleven inches out
        q = z * 0.105
        p, f, u, s = going(q)
        s = s * z
        w.part = "people"
        floor_ = p - u * 122 + s * (18 if z > 0 else -6)
        person(w, floor_, u, -f * z, hue, C, (2.7, 1.4), 0.95)
        w.part = "stage"
        w.plate(floor_ - u * 6, u, f, (150, 9, 66), W.BLUE)
        w.part = "flag"
        x = floor_ + s * 56
        w.plate(x + u * 62, f, u, (6, 6, 120), C)
        for j in range(3):
            w.plate(x + u * 98 + s * (15 + 21 * j), W.unit(f + s * 0.4 * math.sin(2 * j)), u, (20, 5, 40), (hue, W.BLUE, C)[j])
    for i in range(10):
        q = (0.42 + 0.55 * i) if i % 2 else -(0.42 + 0.27 * i)
        p, f, u, s = going(q)
        w.part = "people"
        person(w, p - u * 143 + s * (84 if i % 3 else -84), u, f * (1 if i % 2 else -1), C, (A, B)[i % 2], ((0.3, 0.3), (1.4, 1.4), (0.3, 2.6))[i % 3], 0.8)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(11 * lat + 0.6 * math.sin(3 * q)) < 0.45 else (C, 0))


def build(w):
    folk(w)
    machines(w)
    carts(w)
    lining(w)
    chalk(w)
    core(w)
    land.first(w, "people", "flag", "tooth", "wheel", "shield", "cart", "lamp", "track", "pipe", "key", "ring", "stage", "chalk", "flint", "core")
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




def inn(q, up=0.0, side=0.0):
    p, f, u, s = going(q)
    return p + u * up + s * side


SHOTS = {
    "whole": look(eye(0.0, 1080, 560), eye(0.0, 500, 0), 108, Y),
    "sleeve": look(inn(1.1, 10), inn(1.9, 0), 104, Y),
    "wheel": look(inn(0.062, 20, 330), inn(0.2, 0), 100, Y),
    "carts": look(inn(1.62, 40, 60), inn(1.1, -60), 104, Y),
    "ear": look(inn(0.0, -30, -330), inn(0.0, -60), 104, Y),
    "other": look(inn(-0.55, 60), inn(-1.2, -30), 104, Y),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Antnest", "cytoplasm": ("Fossils", "even"), "sky": "Tube"}
FLORA = [
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.3},
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("WeaverBird", "Space", 4), ("Tapirus", "Time", 2), ("Dachshund", "Mass", 4), ("Corgi", "Charge", 4), ("Earwig", "Space", 4))]
HIVES = []
