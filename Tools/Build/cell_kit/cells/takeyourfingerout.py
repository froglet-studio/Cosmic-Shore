"""A country lower than the sea, with a bank round it and one finger in the bank.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "takeyourfingerout"
SEED = 3143
NAME = "Whatever You Do, Do Not Take It Out"
DESCRIPTION = "All this used to be the bottom of the sea. They built a bank round it and pumped it dry, and now there are cows on it, and tulips in rows, and a church. The sea has not gone away. It is on the other side of the bank and a good deal higher up, and from the kitchen window you can see the ships go by over the roof. This morning a boy on the way to school found a small hole with some water coming out, and put a finger in it. That was at ten to nine. Everybody has been very kind and somebody has brought a chair."
ORIGIN = {
    "maker": "people who looked at the sea and wanted a field",
    "today": "mud behind a mat of willow, and then grass, and then a road",
    "needs": "two levels, and one side that would like to be the other",
}
G0 = 456.0
SEA = 640.0
H = W.frame([0.30, 0.52, 0.80], [-0.22, 0.88, -0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

EDGE = 1.30                       # how far down from the top the fields go
TOP = 1.56


def at(a, q, r):
    """a from the top of the core, q round it."""
    return ((X * math.cos(q) + Z * math.sin(q)) * math.sin(a) + Y * math.cos(a)) * r


def stand(a, q):
    u = at(a, q, 1.0)
    f = at(a + 0.01, q, 1.0) - u
    f = W.unit(f - u * (f @ u))
    return u, f, np.cross(u, f)


def course(w, a, r, a2, r2, wide, hue, thick=11, lift=0.0):
    n = max(6, round(math.tau * max(math.sin(a), math.sin(a2)) * max(r, r2) / wide))
    for j in range(n):
        q = math.tau * (j + 0.5) / n
        p, p2 = at(a, q, r), at(a2, q, r2)
        t = at(a, q + 0.01, r) - p
        u = W.unit(np.cross(p2 - p, t))
        c = (p + p2) / 2
        u = u if u @ c > 0 else -u
        w.plate(c + u * lift, u, p2 - p, (math.tau * math.sin((a + a2) / 2) * (r + r2) / 2 / n * 0.97, thick, np.linalg.norm(p2 - p) * 0.97), hue(j, n))


BOY = 1.15


def bank(w):
    w.part = "bank"
    R = [(EDGE + (TOP - EDGE) * i / 5, G0 + 8 + (SEA + 44 - G0) * (i / 5) ** 0.92) for i in range(6)]
    for i in range(5):
        course(w, *R[i], *R[i + 1], 74, lambda j, n: W.BLUE if i in (1, 3) else C, 13)
    w.part = "road"
    course(w, TOP, SEA + 44, TOP + 0.07, SEA + 44, 66, lambda j, n: W.BLUE if j % 2 else B, 10)
    w.part = "bank"
    course(w, TOP + 0.07, SEA + 44, TOP + 0.17, SEA - 26, 78, lambda j, n: C if j % 3 else B, 13)


def sea(w):
    """Long swells, laid as hoops of short plates, with the troughs left open to look down through."""
    w.part = "sea"
    for i in range(17):
        a = TOP + 0.19 + 1.36 * i / 16
        if a > 3.02:
            break
        n = max(5, round(math.tau * math.sin(a) * SEA / 82))
        for j in range(n):
            q = math.tau * (j + 0.5 * (i % 2)) / n
            h = 13 * math.sin(3 * q + 1.7 * i) + 8 * math.sin(7 * q - 0.9 * i)
            if h < -11:
                continue
            u, f, s = stand(a, q)
            w.plate(u * (SEA + h), W.unit(u - f * 0.22), s + f * 0.1 * math.sin(5 * q), (47, 9, 76), A if h > -2 else W.BLUE)


def fields(w):
    """Strips of tulips, strips of grass, and straight ditches between."""
    w.part = "tulip"
    for k in range(11):
        x = (k - 5) * 88.0
        for i in range(24):
            z = (i - 11.5) * 39.0
            d = W.unit(X * x + Z * z + Y * math.sqrt(max(1, G0 * G0 - min(G0 * G0 - 1, x * x + z * z))))
            if math.hypot(x, z) > G0 * math.sin(EDGE) - 26 or (math.hypot(x, z) > 230 and abs((math.atan2(z, x) - BOY + math.pi) % math.tau - math.pi) < 0.42):
                continue
            for g in range(2):
                c = W.unit(d * G0 + X * (g - 0.5) * 34)
                if k % 3 != 1:
                    w.plate(c * (G0 + 12), c, Z, (19, 15, 33), (B, None, A)[k % 3])
                elif i % 4 == 0 and g:
                    w.sow(c * (G0 + 6), c, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
    w.part = "cow"
    for k in range(6):
        x, z = ((-4, -120), (-4, 150), (-1, -40), (2, 210), (2, -250), (-1, 260))[k]
        d = W.unit(X * (x * 88.0) + Z * z + Y * math.sqrt(max(1, G0 * G0 - (x * 88.0) ** 2 - z * z)))
        s, f = W.tangent_pair(d)
        P = lambda x, y, h: d * (G0 + 4) + (s * x + f * y + d * h) * 1.25
        for x in (-1, 1):
            for y in (-1, 1):
                w.plate(P(8 * x, 17 * y, 11), f, d, (7, 7, 24), W.BLUE)
        for y in range(3):
            w.plate(P(0, (y - 1) * 18, 32), d, f, (30, 30, 21), W.BLUE if y % 2 else B)
        w.plate(P(0, 38, 40), f, d, (17, 22, 20), B)


def church(w):
    d = W.unit(Y + X * 0.02 + Z * 0.06)
    s, f = W.tangent_pair(d)
    P = lambda x, y, h: d * (G0 + 4) + s * x + f * y + d * h
    w.part = "church"
    for g in range(5):
        for j in range(4):
            q = math.tau * j / 4
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(P(0, -62, 20 + 38 * g) + o * 27, o, d, (48, 10, 36), C if g % 2 else W.BLUE)
    for g in range(4):
        for j in range(4):
            q = math.tau * j / 4
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(P(0, -62, 210 + 30 * g) + o * 21 * (1 - g / 4), o + d * 0.2, d - o * 0.2, (44 * (1 - g / 4.2), 9, 31), B)
    for x in (-1, 1):
        for y in range(4):
            w.plate(P(36 * x, -12 + 34 * y, 28), s, d, (32, 9, 54), C if y % 2 else W.BLUE)
            w.plate(P(21 * x, -12 + 34 * y, 74), s * x + d * 0.8, d - s * x * 0.8, (32, 9, 58), B)
    w.part = "house"
    for k in range(9):
        q = math.tau * k / 9 + 0.5
        if abs((q - BOY + math.pi) % math.tau - math.pi) < 0.6:
            continue
        u, f, s = stand(1.02 + 0.08 * (k % 2), q)
        P = lambda x, y, h: u * (G0 + 4) + s * x + f * y + u * h
        for x in (-1, 1):
            w.plate(P(27 * x, 0, 24), s, u, (56, 9, 46), C)
            w.plate(P(0, 29 * x, 24), f, u, (46, 9, 46), W.BLUE)
            w.plate(P(16 * x, 0, 62), s * x + u * 0.75, u - s * x * 0.75, (66, 9, 46), B if k % 2 else A)
        w.plate(P(17, -18, 92), s, u, (12, 12, 26), C)


def boy(w):
    a = EDGE + (TOP - EDGE) * 0.46
    r = G0 + 8 + (SEA + 44 - G0) * 0.46 ** 0.92
    u, f, s = stand(EDGE - 0.10, BOY)
    w.part = "boy"
    foot = u * (G0 + 5)
    person(w, foot, u, f, B, A, (1.5, 0.3), 2.1)
    hole = foot + f * 84 + u * 134 - s * 40
    for j in range(9):
        q = math.tau * j / 9
        o = s * math.cos(q) + u * math.sin(q)
        w.plate(hole + o * 34 + f * 2, o, np.cross(f, o), (23, 13, 26), A)
    for k in range(3):                                            # what gets out round the finger
        p = hole
        v = W.unit(-f + s * (k - 1) * 0.8 + u * 0.5)
        for g in range(7):
            w.plate(p, u, v, (9 - 0.7 * g, 7, 23), A)
            p = p + v * 23
            v = W.unit(v - u * 0.30)
    w.part = "people"
    for k in range(7):
        q = BOY + (k - 3) * 0.21 + (0.10 if k >= 3 else 0)
        e, g, t = stand(EDGE - 0.32 - 0.05 * (k % 2), q)
        aim = foot - e * G0
        person(w, e * (G0 + 5), e, aim - e * (aim @ e), (A, C, B)[k % 3], (B, A, C)[k % 3], ((0.3, 1.4), (1.3, 1.3), (0.4, 0.4))[k % 3], 1.15)
    c = foot - f * 62 + s * 34                                    # the chair
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(c + s * 17 * x + f * 17 * y + u * 17, f, u, (6, 6, 32), C)
    w.plate(c + u * 36, u, f, (42, 7, 42), C)
    w.plate(c + u * 62 - f * 20, f, u, (42, 7, 42), C)


def fleet(w):
    w.part = "ship"
    for k in range(7):
        a, q = TOP + (0.34, 0.62, 0.40, 0.95, 0.52, 1.15, 0.36)[k], BOY + 0.25 + 0.9 * k
        u, f, s = stand(a, q)
        f = W.unit(s * math.cos(0.4 * k) + f * math.sin(0.4 * k))
        s = np.cross(u, f)
        K = 1.5 if k % 2 == 0 else 1.15
        P = lambda x, y, h: u * (SEA + 14) + (s * x + f * y + u * h) * K
        for y in range(7):
            r = 25 * math.sin(math.pi * (y + 1.2) / 8.6) ** 0.6
            for x in (-1, 1):
                w.plate(P(x * r, (y - 3) * 25, 15), s * x - u * 0.35, f, (34 * K, 9, 25 * K), C if y % 2 else B)
            w.plate(P(0, (y - 3) * 25, 24), u, f, (1.6 * r * K, 8, 24 * K), W.BLUE)
        for m, tall in ((-36, 3), (26, 4)):
            w.plate(P(0, m, 24 + 21 * tall), f, u, (8, 8, 42 * tall * K), C)
            for g in range(tall):
                for x in range(3):
                    h = (tall - 0.35 * g) * 15
                    w.plate(P((x - 1) * h * 0.66, m + 9 - 7 * abs(x - 1), 48 + 40 * g), f + s * (x - 1) * 0.35, u, (h * 0.66 * K, 6, 35 * K), W.BLUE if (g + x) % 2 else B)


def below(w):
    """Shoals between the sea bed and the light."""
    w.part = "fish"
    for k in range(5):
        for i in range(24):
            q = 1.26 * k + 0.055 * i
            a = TOP + 0.55 + 0.18 * k + 0.07 * math.sin(2.4 * i)
            u, f, s = stand(a, q)
            c = u * (548 + 20 * math.sin(1.7 * i))
            w.plate(c, s if i % 2 else u, s, (13, 7, 30), (C, B)[k % 2])
            w.plate(c - s * 21, u, s, (17, 5, 9), (C, B)[k % 2])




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
    ball(w, 34, 10, lambda lat, q: (W.BLUE, 0))


def build(w):
    boy(w)
    church(w)
    fleet(w)
    below(w)
    fields(w)
    bank(w)
    sea(w)
    core(w)
    land.first(w, "boy", "people", "church", "house", "cow", "ship", "fish", "road", "bank", "tulip", "sea", "core")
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
    "whole": look(at(1.15, BOY + math.pi, 1080), at(1.5, BOY, 160), 104, Y),
    "boy": look(at(EDGE - 0.60, BOY + 0.16, 660), at(EDGE - 0.06, BOY, 545), 80, at(EDGE - 0.2, BOY, 1)),
    "village": look(at(0.85, BOY + 2.6, 690), at(0.35, BOY + 0.3, 470), 100, at(0.7, BOY + 2.6, 1)),
    "level": look(at(TOP + 0.02, BOY + 1.3, 790), at(TOP + 0.03, BOY + 0.1, 640), 108, at(TOP, BOY + 1.2, 1)),
    "ships": look(at(TOP + 0.75, BOY + 0.0, 800), at(TOP + 0.45, BOY + 0.6, 680), 100, at(TOP + 0.6, BOY + 0.3, 1)),
    "below": look(at(TOP + 0.5, BOY + 2.0, 540), at(TOP + 0.9, BOY + 3.0, 560), 104, at(TOP + 0.6, BOY + 2.4, 1)),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Drop", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "SeaHolly", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Charge", 4), ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3))]
HIVES = []
