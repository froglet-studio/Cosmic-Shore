"""Two rivers that have met, and run along in one bed without mixing.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goalongtogether"
SEED = 3540
NAME = "They Go Along Together for Six Miles"
DESCRIPTION = "One of them comes down out of the forest and it is as dark as tea, and it is warm and it takes its time. The other one comes down off the mountains, and it is pale and cold and full of mud and in a hurry. They meet, and you would think that would be that. But they do not mix. They go along side by side in the one bed, with a line down the middle as if somebody had drawn it, for six miles. You can sit in a boat and put one hand in each. All along the line there are small curls, where one of them has said something to the other. By the end you cannot tell which is which. Start where they meet, and go down the line."
ORIGIN = {
    "maker": "a warm slow one and a cold fast one",
    "today": "two rivers in one bed, and a line between them",
    "needs": "the sea, which does not mind which is which",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.27], [0.95, -0.17, -0.27])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


HALF = 150.0                      # how wide each river is
MEET = 0.75                       # where they come together, in radians round
MIXED = 5.35                      # and where you cannot tell any more


def bed(q):
    """The middle of the bed, which swings from side to side as rivers do."""
    r = 742 + 34 * math.sin(2 * q + 1)
    return at(q, r, 0.17 * math.sin(3 * q))


def ways(q):
    p = bed(q)
    f = W.unit(bed(q + 0.004) - bed(q - 0.004))
    u = W.unit(p - f * (p @ f))
    return p, f, u, np.cross(u, f)


def line_(q):
    """How far the line between them has wandered from the middle, more and more as it goes."""
    g = max(0, (q - MEET) / (MIXED - MEET))
    return (6 + 30 * g) * math.sin(13 * q) + 12 * g * math.sin(29 * q)


def water(w):
    n = 118
    m = 5
    for i in range(n):
        q = MEET + (MIXED + 0.42 - MEET) * (i + 0.5) / n
        p, f, u, s = ways(q)
        L = np.linalg.norm(bed(q + 0.01) - bed(q - 0.01)) / 0.02 * (MIXED + 0.42 - MEET) / n
        c = line_(q)
        late = max(0, (q - MIXED + 0.55) / 0.97)                  # the last stretch, where they give up
        for z in (-1, 1):
            w.part = "dark" if z < 0 else "pale"
            edge = HALF - c * z
            for j in range(m):
                y = c + z * (13 + (edge - 13) * (j + 0.5) / m)
                swap = (math.sin(12.9 * i + 7.7 * j * z) * 0.5 + 0.5) < late * 0.8
                hue = (C if z < 0 else A) if not swap else (A if z < 0 else C)
                lift = 5 * math.sin(26 * q + j) if z > 0 else 0
                w.plate(p + s * y + u * lift, u, f, ((edge - 13) / m * 0.90, 12, L * 0.96), hue)


def curls(w):
    """Along the line: a curl of the one that has gone over into the other."""
    w.part = "curl"
    k = 0
    q = MEET + 0.16
    while q < MIXED:
        g = (q - MEET) / (MIXED - MEET)
        p, f, u, s = ways(q)
        c = p + s * line_(q) + u * 26
        size = 26 + 54 * g
        z = 1 if k % 2 else -1
        n = 11
        for i in range(n):
            h = (i + 0.5) / n
            a = z * 4.6 * h
            r = size * (1.0 - 0.86 * h)
            e = -f * math.cos(a) + s * math.sin(a) * z * z
            t = (f * math.sin(a) + s * math.cos(a)) * z
            w.plate(c + e * r + u * 22 * h * (0.4 + g), u, W.unit(t * r * 4.6 - e * size * 0.86), (11 + 9 * g, 9, math.hypot(r * 4.6, size * 0.86) / n * 0.95), C if z > 0 else A)
        q += 0.125 + 0.075 * g
        k += 1


def upstream(w):
    """Before they met: one down out of the forest, and one down off the mountains."""
    for z in (-1, 1):
        n = 30
        P = []
        p0, f0, u0, s0 = ways(MEET + 0.01)
        for i in range(n + 1):
            g = i / n
            q = MEET - 1.05 * g
            p, f, u, s = ways(q)
            P.append(p + s * z * (HALF * 0.52 + 300 * g ** 1.35) + u * (150 * g ** 1.6 if z > 0 else 34 * g + 14 * math.sin(9 * g)))
        w.part = "dark" if z < 0 else "pale"
        for a, b in zip(P, P[1:]):
            u = W.unit(a)
            f = b - a
            L = np.linalg.norm(f)
            u = W.unit(u - f / L * (u @ f) / L)
            s = np.cross(u, f / L)
            for j in (-1, 0, 1):
                w.plate((a + b) / 2 + s * j * 46, u, f, (42, 9, L * 0.96), C if z < 0 else A)


def banks(w):
    n = 104
    for i in range(n):
        q = MEET + 0.10 + (MIXED + 0.30 - MEET) * (i + 0.5) / n
        p, f, u, s = ways(q)
        L = np.linalg.norm(bed(q + 0.01) - bed(q - 0.01)) / 0.02 * (MIXED + 0.3 - MEET) / n
        for z in (-1, 1):
            w.part = "bank"
            for h in range(2):
                w.plate(p + s * z * (HALF + 24 + 36 * h) + u * (8 + 19 * h), W.unit(u - s * z * 0.45), f, (38, 11, L * 0.96), W.BLUE)
            if i % 13 == 4:
                w.sow(p + s * z * (HALF + 66) + u * 36, u, (W.BED, W.CLIMB, W.LEDGE)[i // 13 % 3])
            if z < 0 and i % 2 == 0:                              # the forest is on the dark side
                tall = 74 + 40 * math.sin(3.1 * i) ** 2
                c = p - s * (HALF + 104 + 30 * math.sin(5.3 * i)) + u * 26
                w.part = "tree"
                w.plate(c + u * tall / 2, f, u, (13, 13, tall), W.BLUE)
                for h in range(2):
                    for j in range(5):
                        a = math.tau * j / 5 + h
                        e = f * math.cos(a) + s * math.sin(a)
                        w.plate(c + u * (tall + 6 + 26 * h) + e * (31 - 11 * h), W.unit(e + u * 0.8), np.cross(u, e), (33, 8, 38 - 10 * h), B)
            if z > 0 and i % 8 == 2:                              # and the mountains on the pale one
                tall = 150 + 70 * math.sin(2.1 * i) ** 2
                c = p + s * (HALF + 176) + u * 20
                w.part = "peak"
                for h in range(5):
                    g = (h + 0.5) / 5
                    for a in range(5):
                        e = f * math.cos(math.tau * a / 5) + s * math.sin(math.tau * a / 5)
                        w.plate(c + e * 72 * (1 - g) + u * tall * g, W.unit(e + u * 0.5), np.cross(u, e), (tall / 5 * 1.05, 10, max(12, 104 * (1 - g))), W.BLUE)


def folk(w):
    p, f, u, s = ways(2.35)                                       # the boat, on the line, with a hand in each
    c = p + s * line_(2.35) + u * 12
    w.part = "boat"
    for z in (-1, 1):
        for g in range(-2, 3):
            w.plate(c + f * g * 30 + s * z * (27 - 5 * abs(g) ** 1.4) + u * 10, W.unit(s * z + u * 0.4), W.unit(f - s * z * 0.11 * g), (25, 7, 31), B)
    w.plate(c + u * 2, u, f, (40, 7, 136), W.BLUE)
    w.part = "people"
    person(w, c - f * 6 + u * 6, u, f, C, B, (1.35, 1.35), 0.8)
    for i, (q, y) in enumerate(((1.35, 80), (1.45, 104), (3.4, -70), (4.4, 66))):   # and river dolphins
        p, f, u, s = ways(q)
        w.part = "dolphin"
        c = p + s * y
        for j in range(6):
            a = -0.95 + 1.9 * j / 5
            wide = (10, 21, 27, 25, 17, 9)[j]
            w.plate(c + f * 62 * math.sin(a) + u * (76 * math.cos(a) - 20), W.unit(u * math.cos(a) + f * math.sin(a)), W.unit(f * math.cos(a) - u * math.sin(a)), (wide, wide, 25), B if j % 5 else W.BLUE)
        w.plate(c + u * 74, s, W.unit(u - f * 0.5), (15, 6, 24), B)
        w.plate(c - f * 64 + u * 12, u, s, (15, 6, 46), B)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(2 * q + 5 * lat) < 0.35 else (B, 0))


def build(w):
    folk(w)
    curls(w)
    water(w)
    upstream(w)
    banks(w)
    core(w)
    land.first(w, "people", "boat", "dolphin", "curl", "dark", "pale", "bank", "tree", "peak", "core")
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




def over(q, high, side=0.0):
    p, f, u, s = ways(q)
    return p + u * high + s * side


SHOTS = {
    "whole": look(eye(1.1, 760, 860), Y * 0, 108, Y),
    "meet": look(over(1.35, 250), over(0.5, 40), 104, over(0.9, 0)),
    "line": look(over(1.55, 105), over(2.35, 20), 104, over(1.9, 0)),
    "curls": look(over(4.0, 190, 60), over(4.6, 10), 104, over(4.3, 0)),
    "boat": look(over(2.12, 120, -120), over(2.35, 40), 96, over(2.3, 0)),
    "end": look(over(5.0, 240, -80), over(5.7, 0), 106, over(5.3, 0)),
}
PARTS = {"nucleus": "Signposts", "membrane": "Oars", "cytoplasm": ("Quietafternoon", "streams"), "sky": "Anglers"}
FLORA = [
    {"species": "PaperLantern", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.6},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chauliodus", "Charge", 4), ("Acherontia", "Space", 4), ("Wolf", "Mass", 2), ("Caligo", "Time", 4), ("Zeus", "Mass", 4))]
HIVES = []
