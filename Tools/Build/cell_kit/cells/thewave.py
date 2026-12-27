"""Nil nil. It has been nil nil for some time.
"""
import math

import numpy as np

import land
import world as W

KEY = "thewave"
SEED = 2237
NAME = "Here It Comes Again"
DESCRIPTION = "The core is the ball. Two great bowls of people sit round it, one above and one below, and nothing has happened for so long that somebody has started a wave. It is going round now, with everybody getting up just after the person next to them, arms in the air, and sitting down again as if it had been nothing to do with them. Ride along it. There is one man who always goes a moment too soon."
ORIGIN = {
    "maker": "eleven people, and eleven more, and a very dull second half",
    "today": "a lot of things here move together, and none of them has ever been bored",
    "needs": "seats, in rings, and neighbours",
}
G0 = 456.0
H = W.frame([0.34, 0.30, 0.89], [0.88, 0.26, -0.42])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]                              # Y is up, for the top bowl
A, B, C = W.TEAMS
TIERS = 6
CRESTS = 2


def at(e, r, y, z):
    """(place, up, toward the ball, left to right along the row)"""
    g = X * math.cos(e) + Z * math.sin(e)
    u = Y * z
    return g * r + u * y, u, -g, np.cross(u, -g)


def tier(k):
    return 632 + 62 * k, 74 + 58 * k


def rise(e, z):
    """How far up somebody is, from sitting to right off the ground. Sharp in front, slow to sit down again."""
    t = math.remainder(CRESTS * e * z, math.tau) / math.pi       # -1 to 1, with the crest at nought
    return max(0.0, 1 - t / 0.22) if t >= 0 else max(0.0, 1 + t / 0.50)


def fan(w, e, k, z, hue, up, k2):
    r, y = tier(k)
    p, u, f, s = at(e, r, y + 44 * up, z)
    P = lambda i, j, h: p + s * i + f * j + u * h
    w.part = "fan"
    if up < 0.35:                                                # sitting down, knees and all
        w.plate(P(0, 14, 19), u, f, (22, 11, 30), W.BLUE)
        w.plate(P(0, 0, 40), f, u, (29, 16, 31), hue if up > 0.02 or k2 % 7 == 0 else W.BLUE)
        w.plate(P(0, 1, 67), f, u, (18, 18, 18), W.BLUE)
        if k2 % 6 == 0:
            w.plate(P(0, 22, 40), f, s, (12, 12, 20), hue)       # a pie
        return
    w.plate(P(0, 0, 20), f, u, (22, 14, 38), W.BLUE)
    w.plate(P(0, 0, 57), f, u, (30, 16, 32), hue)
    w.plate(P(0, 2, 84), W.unit(f + u * 0.3), u, (18, 18, 18), W.BLUE)
    lift = 0.6 + 2.2 * up
    for m in (-1, 1):
        v = W.unit(-u * math.cos(lift) + s * m * (0.35 + 0.65 * math.sin(lift)) + f * 0.2)
        w.plate(P(m * 19, 0, 69) + v * 22, f, v, (10, 10, 42), hue)


def bowls(w):
    c = 0
    for z in (-1, 1):
        for k in range(TIERS):
            r, y = tier(k)
            n = 6 * round(math.tau * r / 62 / 6)
            for i in range(n):
                e = math.tau * (i + 0.5) / n
                block = int(e / math.tau * 12)
                aisle = min(abs(math.remainder(e - math.tau * q / 12, math.tau)) for q in range(12)) * r < 24
                p, u, f, s = at(e, r, y, z)
                w.part = "step"
                w.plate(p - u * 6 - f * 6, u, s, (58, 9, math.tau * r / n * 0.95), W.BLUE)
                w.plate(p - u * 34 + f * 24, f, s, (48, 8, math.tau * r / n * 0.95), C if aisle else W.BLUE)
                if aisle:
                    continue
                c += 1
                w.part = "seat"
                w.plate(p + u * 24 - f * 17, f, u, (34, 6, 38), W.BLUE)
                if c % 29 == 0:
                    continue                                     # gone to beat the queue
                soon = z == 1 and k == 1 and i == 17
                fan(w, e, k, z, C if soon else (A, B)[(block + (z > 0)) % 2], 1.0 if soon else rise(e, z), c)
    w.part = "board"                                             # round the bottom, where the advertisements go
    for z in (-1, 1):
        n = 60
        for i in range(n):
            p, u, f, s = at(math.tau * (i + 0.5) / n, 594, 50, z)
            w.plate(p, f, s, (44, 9, math.tau * 594 / n * 0.94), (A, C, B, C)[(i // 5) % 4] if i % 5 else W.BLUE)


def lights(w):
    for z in (-1, 1):
        for q in range(4):
            e = math.tau * (q + 0.5) / 4 + 0.2
            a, u, f, s = at(e, 1010, 396, z)
            b = at(e, 792, 716, z)[0]
            v = W.unit(b - a)
            m = np.cross(v, s)
            L = np.linalg.norm(b - a)
            w.part = "pylon"
            for i in range(6):
                wide = 34 - 3.5 * i
                for x in (-1, 1):
                    w.plate(a + v * L * (i + 0.5) / 6 + s * x * wide, m, v, (10, 10, L / 6 * 0.95), W.BLUE)
                g = W.unit(v * L / 6 + s * 2 * wide * (1 if i % 2 else -1))
                w.plate(a + v * L * (i + 0.5) / 6, m, g, (7, 7, math.hypot(L / 6, 2 * wide) * 0.8), W.BLUE)
            face = W.unit(-b)
            t = W.unit(np.cross(face, s))
            w.part = "lamp"
            for i in range(-2, 3):
                for j in (-1, 0, 1):
                    w.plate(b + s * i * 38 + t * j * 38, face, s, (31, 13, 31), C if (i + j) % 2 == 0 else W.BLUE)


def ball(w):
    """Twelve dark patches and twenty pale ones, stitched."""
    w.part = "ball"
    g = (1 + math.sqrt(5)) / 2
    five = [W.unit(H @ np.array(v, float)) for p in (-1, 1) for q in (-g, g) for v in ((0, p, q), (p, q, 0), (q, 0, p))]
    six = [W.unit(a + b + c) for i, a in enumerate(five) for j, b in enumerate(five[i + 1:], i + 1) for c in five[j + 1:] if a @ b > 0.4 and b @ c > 0.4 and a @ c > 0.4]
    m = 46
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 38))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            near = sorted([(math.acos(min(1, float(d @ v))) - 0.0, 5) for v in five] + [(math.acos(min(1, float(d @ v))) - 0.065, 6) for v in six])
            seam = near[1][0] - near[0][0] < 0.055
            hue = B if near[0][1] == 5 else W.BLUE
            w.plate(d * (G0 - (22 if seam else 12)), d, t, (math.pi * G0 / m * 0.92, 8, math.tau * r / n * 0.92), A if seam else hue)
            if (3 * i + 5 * j) % 15 == 0:
                w.sow(d * (G0 - 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    bowls(w)
    lights(w)
    ball(w)
    land.first(w, "fan", "lamp", "board", "seat", "step", "pylon", "ball")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}


SHOTS = {
    "whole": look(Y * 960 - Z * 420, Y * 60 + Z * 30, 96, X),
    "crest": look(at(0.95, 560, 560, 1)[0], at(-0.08, 800, 230, 1)[0], 84),
    "front": look(at(-0.50, 640, 330, 1)[0], at(0.10, 790, 210, 1)[0], 86),
    "row": look(at(0.42, 730, 300, 1)[0], at(-0.40, 720, 190, 1)[0], 90),
    "ball": look(at(2.0, 900, 520, 1)[0], at(2.0, 0, 60, 1)[0], 84),
    "between": look(at(1.2, 760, 0, 1)[0], at(2.0, 650, 0, 1)[0], 104),
}
PARTS = {"nucleus": "Flock", "membrane": "Bunting", "cytoplasm": ("Petal", "streams"), "sky": "Stormfront"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Blowball", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3), ("Silkmoth", "Time", 4))]
HIVES = []
