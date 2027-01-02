"""She is not allowed it in class, so it is nearly time to go back in.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "biggerone"
SEED = 2963
NAME = "I Can Do a Bigger One"
DESCRIPTION = "It started at the beginning of break with one small pop. Now there are nine of them in a ring round the core with their eyes crossed and their cheeks out, and nobody can say anything because of what would happen. The bubbles are as big as their heads, and one is bigger, and has another one inside it. One has gone off and is all over somebody's fringe. The core is a bubble as well. She is underneath it, at the bottom, and she has been blowing since Tuesday. Fly between the faces and the bubbles, and through the one that has a hole."
ORIGIN = {
    "maker": "nine children and one packet",
    "today": "nothing here is ever stretched until it goes",
    "needs": "a skin that gets thinner and bigger, and somebody who will not be told",
}
G0 = 456.0
H = W.frame([0.30, 0.45, 0.84], [-0.18, 0.90, -0.40])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def shell(w, c, r, axis, hue, pale, shine, skip=lambda q, a: False, width=44.0, fill=0.86):
    """A thin round skin in hoops about an axis, with a window of light on it."""
    s, f = W.tangent_pair(axis)
    m = max(5, round(math.pi * r / width))
    for i in range(m):
        q = math.pi * (i + 0.5) / m
        x = r * math.sin(q)
        n = max(5, round(math.tau * x / width))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            if skip(q, a):
                continue
            o = axis * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q)
            g = np.cross(axis, o)
            lit = o @ shine
            w.plate(c + o * r, o, g, (math.pi * r / m * fill, 7, math.tau * x / n * 0.88), pale if lit > 0.945 else hue)


def face(w, c, u, f, r, hair, style, skin, going):
    """A head, looking along f, with its cheeks out."""
    s = np.cross(u, f)
    w.part = "head"
    shell(w, c, r, u, skin, skin, u, lambda q, a: q < 0.50, 36.0)
    w.part = "hair"
    m = 4
    for i in range(m):
        q = 0.16 + 0.31 * i
        x = (r + 10) * math.sin(q)
        n = max(5, round(math.tau * x / 36))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = u * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q)
            if i == m - 1 and o @ f > 0.35:
                continue
            w.plate(c + o * (r + 10), o, np.cross(u, o), (0.31 * r * 0.95, 10, math.tau * x / n * 0.92), hair)
    if style == 0:                                                # bunches
        for z in (-1, 1):
            for i in range(4):
                p = c + s * z * (r + 24 + 13 * i) + u * (r * 0.42 - 26 * i)
                w.plate(p, s, W.unit(-u + s * z * 0.45), (34 - 5 * i, 30 - 5 * i, 28), hair)
    elif style == 1:                                              # one long plait
        for i in range(6):
            w.plate(c - f * (r + 14 + 3 * i) + u * (r * 0.35 - 30 * i) + s * 6 * math.sin(3 * i), f, W.unit(u + s * (0.5 if i % 2 else -0.5)), (32 - 3 * i, 24 - 2 * i, 30), hair)
    elif style == 2:                                              # it has never been combed
        for i in range(9):
            a = math.tau * i / 9
            o = W.unit(u + (s * math.cos(a) + f * math.sin(a)) * 0.75)
            w.plate(c + o * (r + 32), np.cross(o, s), o, (17, 13, 48), hair)
    else:                                                          # a cap, on backwards
        for i in range(3):
            w.plate(c - f * (r + 20) + u * (r * 0.48) + s * (i - 1) * 34, W.unit(u - f * 0.2), f, (32, 7, 50), C if hair != C else A)
    w.part = "eye"
    for z in (-1, 1):
        e = W.unit(f * 0.90 + s * z * 0.36 + u * 0.24)
        g = W.unit(u - e * (u @ e))
        h = np.cross(g, e)
        w.plate(c + e * (r + 16), e, g, (46, 9, 56), W.BLUE if hair != W.BLUE else A)
        w.plate(c + e * (r + 27) - h * z * 9 - g * 8 if going else c + e * (r + 27), e, g, (24, 9, 28), B if hair != B else C)
        k = W.unit(f * 0.80 + s * z * 0.62 - u * 0.28)             # the cheek
        for j in range(6):
            a = math.tau * j / 6
            t1, t2 = W.tangent_pair(k)
            o = t1 * math.cos(a) + t2 * math.sin(a)
            w.plate(c + k * (r + 9) + o * 17, W.unit(k + o * 0.7), np.cross(k, o), (17, 7, 17), B)
        w.plate(c + e * (r + 22) + g * 41, e, W.unit(h + g * 0.35 * -z), (11, 9, 50), hair)


RING = 790.0


def ring(w):
    for k in range(9):
        a = math.tau * k / 9
        q = X * math.cos(a) + Z * math.sin(a)
        v = Z * math.cos(a) - X * math.sin(a)
        e = 0.22 * math.sin(2 * a + 0.6)
        u = W.unit(Y + q * 0.25 * math.sin(3 * a))
        f = W.unit(v - u * (v @ u))
        c = q * RING + Y * 260 * e
        r = 88
        skin = A if k % 2 else W.BLUE
        hair = (B, C, B, C, A)[k % 5] if skin != A else (B, C)[k // 2 % 2]
        face(w, c, u, f, r, hair, (0, 2, 1, 3)[k % 4], skin, True)
        size = (96, 128, 74, 150, 112, 0, 104, 136, 84)[k]
        mouth = c + f * (r + 4) - u * 24
        s = np.cross(u, f)
        w.part = "gum"
        if k == 5:                                                 # it has gone off
            for i in range(19):
                b = 2.39996 * i
                x = 0.92 * math.sqrt((i + 0.5) / 19)
                o = W.unit(f + (s * math.cos(b) + u * math.sin(b)) * x)
                if o @ u > 0.02 and abs(o @ s) > 0.17 and o @ u < 0.40:
                    continue
                w.plate(c + o * (r + 25), o, W.unit(np.cross(o, u)), (35, 7, 34), C)
            for i in range(11):
                b = math.tau * i / 11
                o = W.unit(f * 0.8 + s * math.cos(b) + u * math.sin(b))
                w.plate(c + o * (r + 48), np.cross(o, f), o, (9, 7, 46), C)
            continue
        m = c + f * (r + 6 + size) - u * 24
        shine = W.unit(Y - q * 0.4 - f * 0.3)
        hole = k == 7
        shell(w, m, size, f, C, W.BLUE, shine, lambda z, y: hole and z < 0.95, 34.0, 0.34)
        if k == 3:
            shell(w, m - f * 40, 72, f, B, W.BLUE, shine, lambda z, y: False, 30.0, 0.34)
        for i in range(6):                                         # lips
            y = math.tau * i / 6
            o = s * math.cos(y) + u * math.sin(y)
            w.plate(mouth + o * 17, W.unit(o + f * 0.5), np.cross(f, o), (15, 8, 16), B)


def her(w):
    """At the bottom, with the core on the end of it."""
    c = Y * -735
    u = W.unit(-X * 1.0 + Y * 0.10)
    f = W.unit(Y - u * (Y @ u))
    face(w, c, u, f, 150, A, 0, B, True)
    s = np.cross(u, f)
    w.part = "gum"
    for i in range(3):
        n = 8 + 2 * i
        x = (30, 46, 78)[i]
        for j in range(n):
            a = math.tau * j / n
            o = s * math.cos(a) + u * math.sin(a)
            w.plate(c + f * (158 + 34 * i) + o * x, W.unit(o - f * (0.2, 0.5, 1.0)[i]), np.cross(f, o), (36, 8, math.tau * x / n * 0.9), C if i else B)


def core(w):
    w.part = "core"
    shine = W.unit(Y * 0.55 + X * 0.6 + Z * 0.58)
    s, f = W.tangent_pair(Y)
    m = 20
    for i in range(m):
        q = math.pi * (i + 0.5) / m
        x = G0 * math.sin(q)
        n = max(6, round(math.tau * x / 74))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = Y * math.cos(q) + (s * math.cos(a) + f * math.sin(a)) * math.sin(q)
            lit = o @ shine
            w.plate(o * G0, o, np.cross(Y, o), (math.pi * G0 / m * 0.88, 9, math.tau * x / n * 0.90), W.BLUE if lit > 0.952 or i % 3 else C)


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def build(w):
    ring(w)
    her(w)
    core(w)
    land.first(w, "eye", "gum", "hair", "head", "core")
    beds(w, G0 + 8)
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


def at(k, back, side, h):
    a = math.tau * k / 9
    q = X * math.cos(a) + Z * math.sin(a)
    v = Z * math.cos(a) - X * math.sin(a)
    c = q * RING + Y * 260 * 0.22 * math.sin(2 * a + 0.6)
    return c + v * back + q * side + Y * h, c, v


def shot(k, back, side, h, fov, on=90):
    p, c, v = at(k, back, side, h)
    return look(p, c + v * on, fov, Y)


SHOTS = {
    "whole": look(Y * 480 + X * 980, X * 0, 92, Y),
    "faces": shot(1, 150, 270, 90, 88, 60),
    "two": shot(3, 190, 330, 70, 92, 100),
    "pop": shot(5, 235, 60, 10, 84, 0),
    "her": look(Y * -560 + Z * 330 - X * 330, Y * -700, 88, -X),
    "above": look(Y * 1100, X * 0, 88, X),
}
PARTS = {"nucleus": "Balloons", "membrane": "Pinwheels", "cytoplasm": ("Fairground", "streams"), "sky": "Itisagoodslide"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 4), ("Beetle", "Mass", 3), ("Swallow", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
