"""I have not slept, but I have it now.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sameman"
SEED = 2657
NAME = "It All Leads Back to the Same Man"
DESCRIPTION = "Somebody has been working on this for nineteen years. There are pictures pinned up all round the sky, of a house and a car and a fish and a footprint, and a lot of question marks, and orange string has been pulled tight from every one of them to the next. If you follow any string for long enough you come to the same big picture, of a man with a hat and a large moustache. He is standing on the core just underneath. He has brought the coffee. Fly along the strings, in between the pictures, and work it out for yourself."
ORIGIN = {
    "maker": "a detective, in the spare room, with the door shut",
    "today": "everything here is joined to everything else and nobody is to blame",
    "needs": "string, pins, and somebody to say it out loud to",
}
G0 = 456.0
H = W.frame([0.24, 0.90, -0.36], [0.90, -0.10, 0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
FAR = 860.0
N = 25
PICS = {
    "man": ("..xxxxx..", "..xxxxx..", "..xxxxx..", "xxxxxxxxx", ".........", "..x...x..", ".........", ".xxx.xxx.", "xx..x..xx", "...xxx..."),
    "ask": (".........", "..xxxxx..", ".xx...xx.", "......xx.", ".....xx..", "....xx...", "....x....", ".........", "....x....", "........."),
    "house": ("....x....", "...xxx...", "..xxxxx..", ".xxxxxxx.", "xxxxxxxxx", ".xx...xx.", ".xx...xx.", ".xxxx.xx.", ".xxxx.xx.", "........."),
    "car": (".........", ".........", "..xxxxx..", "..x..x.x.", ".xxxxxxxx", "xxxxxxxxx", "xxxxxxxxx", ".xx...xx.", ".xx...xx.", "........."),
    "fish": (".........", ".........", "x..xxxx..", "xxxxxxxx.", ".xxxxx.xx", "xxxxxxxx.", "x..xxxx..", ".........", ".........", "........."),
    "foot": ("...x.x...", "..x.x.x..", ".........", "..xxxxx..", "..xxxxx..", "...xxxx..", "...xxx...", "...xxx...", "..xxxx...", "..xxx...."),
    "map": ("x.x...x.x", ".x.....x.", "x.x...x..", "....xx...", "...x..x..", "..x....x.", ".x.....x.", "x...xxx..", "..xx.....", "........."),
}
KIND = ("ask", "house", "fish", "ask", "car", "foot", "map")
WHERE = [Y] + [d for d in (X * p[0] + Y * p[1] + Z * p[2] for p in W.fibonacci(28)) if d @ Y < 0.80][:N]


def card(w, k, d):
    """One picture, the same on both sides, a little crooked."""
    big = 1.75 if k == 0 else 1.0
    x0 = X if k == 0 else W.unit(np.cross(Y, d))
    y0 = np.cross(d, x0)
    if k and y0 @ Y < 0:
        x0, y0 = -x0, -y0
    a = 0.0 if k == 0 else 0.22 * math.sin(2.7 * k)
    x, y = x0 * math.cos(a) + y0 * math.sin(a), y0 * math.cos(a) - x0 * math.sin(a)
    c = d * (FAR + (30 if k == 0 else 0))
    cell = 19.0 * big
    w.part = "card"
    for i in range(3):
        for j in range(4):
            w.plate(c + x * (i - 1) * 68 * big + y * (j - 1.5) * 56 * big, d, y, (65 * big, 8, 54 * big), W.BLUE)
    w.part = "picture"
    pic = PICS["man" if k == 0 else KIND[k % 7]]
    hue = (A, B)[k % 2]
    for side in (-1, 1):                                         # inside and outside, each the right way round to look at
        n = d * side
        right = np.cross(y, -n)
        for r, row in enumerate(pic):
            j = 0
            while j < 9:
                if row[j] != "x":
                    j += 1
                    continue
                e = j
                while e < 9 and row[e] == "x" and e - j < 5:
                    e += 1
                w.plate(c + n * 13 + right * ((j + e - 1) / 2 - 4) * cell + y * (4.5 - r) * cell * 1.12, n, right, (cell * 1.04, 8, cell * (e - j) * 0.94), B if k == 0 else hue)
                j = e
    w.part = "pin"
    top = c + y * 96 * big
    for side in (-1, 1):
        w.plate(top + d * side * 17, d, y, (22 * big, 18, 22 * big), C)
    return top


def pairs(tops):
    """Which is tied to which: near ones, everything joined up, never through the core."""
    n = len(tops)
    def clear(a, b):
        t = np.linspace(0, 1, 30)[:, None]
        return np.linalg.norm(tops[a] * (1 - t) + tops[b] * t, axis=1).min() > 520
    near = sorted((np.linalg.norm(tops[a] - tops[b]), a, b) for a in range(n) for b in range(a) if clear(a, b))
    group, out, count = list(range(n)), [], [0] * n
    for _, a, b in near:                                         # first so that every one leads to him
        if group[a] != group[b]:
            g = group[a]
            group = [group[b] if q == g else q for q in group]
            out.append((a, b)); count[a] += 1; count[b] += 1
    for _, a, b in near[::-1]:                                   # and then the long ones, because it is all connected
        if (a, b) not in out and count[a] < 4 and count[b] < 4 and 0 not in (a, b):
            out.append((a, b)); count[a] += 1; count[b] += 1
    for _, a, b in near:
        if 0 in (a, b) and (a, b) not in out and count[0] < 9:
            out.append((a, b)); count[0] += 1
    return out


def board(w):
    tops = [card(w, k, d) for k, d in enumerate(WHERE)]
    w.part = "string"
    for k, (a, b) in enumerate(pairs(tops)):
        p, q = tops[a], tops[b]
        v = q - p
        long = np.linalg.norm(v)
        v = v / long
        off = W.unit(p + q) * (24 + 7 * (k % 4))
        m = int((long - 50) / 46)
        o = W.unit(np.cross(v, p))
        for i in range(m):
            t = (i + 0.5) / m
            w.plate(p + v * (25 + (long - 50) * t) + off, o, v, (11, 11, (long - 50) / m * 0.95), C)


def folk(w):
    w.part = "people"
    K = 2.3
    d = W.unit(Y * G0 + X * 40)                                  # him
    person(w, d * (G0 - 4), d, X, B, B, (1.3, 0.3), K)
    c = d * (G0 - 4)
    s = np.cross(d, X)
    for z in (-1, 1):
        w.plate(c + (d * 93 + X * 12 + s * z * 8) * K, X, W.unit(s * z - d * 0.35), (7 * K, 6 * K, 16 * K), B)
    e = W.unit(Y * G0 - X * -260)                                # and the one who has worked it out
    g = W.unit(-X - e * (-X @ e))
    person(w, e * (G0 - 4), e, g, A, C, (1.55, 2.6), K)
    for i in range(4):                                           # two cups
        w.plate(c + (d * (70 + 5 * i) + X * 52 + s * (18 if i % 2 else 30)) * K, d, X, (9 * K, 9 * K, 9 * K), C)


def paper(w):
    """What is on the floor."""
    w.part = "paper"
    for i, o in enumerate(W.fibonacci(150)):
        d = X * o[0] + Y * o[1] + Z * o[2]
        if d @ Y > 0.70:
            continue
        s, f = W.tangent_pair(d)
        a = 2.1 * i
        w.plate(d * (G0 + 9 + 3 * (i % 3)), W.unit(d + s * 0.10 * math.sin(i)), s * math.cos(a) + f * math.sin(a), (34, 6, 46), (A, W.BLUE, W.BLUE, B, W.BLUE)[i % 5])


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    folk(w)
    board(w)
    paper(w)
    core(w)
    land.first(w, "people", "pin", "picture", "card", "string", "paper", "core")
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


def at(k, r, side, up, fov=90):
    d = WHERE[k]
    x = W.unit(np.cross(Y, d))
    return look(d * r + x * side + np.cross(d, x) * up, d * FAR, fov, Y)


SHOTS = {
    "whole": look(W.unit(Y * 0.55 + X) * 1100, Y * 160, 94, Y),
    "man": look(Y * 640 + X * 330 + Z * 120, Y * 690, 98, Y),
    "above": look(Y * 1150 - X * 90, Y * 700, 92, np.cross(Y, X)),
    "along": at(5, 620, 330, 60, 98),
    "strings": look(W.unit(WHERE[9] + WHERE[12]) * 700, W.unit(WHERE[9]) * 760 + Y * 160, 100, Y),
    "outside": at(14, 1130, 60, 40, 92),
}
PARTS = {"nucleus": "Masks", "membrane": "Pawprints", "cytoplasm": ("Dust", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Space", 5), ("Beetle", "Mass", 4), ("Firefly", "Charge", 4), ("Jerboa", "Time", 3))]
HIVES = []
