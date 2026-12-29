"""It was fine until you came in.
"""
import math

import numpy as np

import land
import world as W

KEY = "wobble"
SEED = 2267
NAME = "Do Not Breathe"
DESCRIPTION = "Sixteen towers of wooden blocks stand on the core, three to a layer and each layer laid across the last, and a game is going on at every one of them. Some have hardly been touched. Some are nearly all holes, and still up. A finger and thumb are easing one block out, very slowly. One tower has just gone, and its blocks are on the way down. Slip through the gaps without touching anything, and do keep an eye on the cat."
ORIGIN = {
    "maker": "whoever goes next",
    "today": "things here are built to stand, and nobody takes pieces out on purpose",
    "needs": "a level table, steady hands, and no cat",
}
G0 = 456.0
H = W.frame([0.20, 0.42, 0.88], [0.93, -0.35, -0.05])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 16
FEET = [W.unit(H @ np.array(d)) for d in W.fibonacci(N)]
THICK, WIDE = 35.0, 60.0
FELL, HAND, CAT = 7, 10, 4


def turn(v, k, a):
    return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * (k @ v) * (1 - math.cos(a))


def axes(k):
    u = FEET[k]
    s, f = W.tangent_pair(u)
    return u, turn(s, u, k * 0.7), turn(f, u, k * 0.7)


def block(w, c, thin, along, hue):
    """One block, pale in the middle, with its ends in the colour of the set it came out of."""
    along = W.unit(along)
    thin = W.unit(thin)
    w.plate(c, thin, along, (WIDE * 0.93, THICK * 0.92, 92), W.BLUE)
    for x in (-1, 1):
        w.plate(c + along * x * 68, thin, along, (WIDE * 0.93, THICK * 0.92, 40), hue)


def pattern(k, j, high, rng):
    """Which of the three are still there. The top three layers are always whole, by the rules."""
    if j >= high - 2 or j == 0:
        return (1, 1, 1)
    worn = (0.2, 0.6, 0.85, 1.0)[k % 4]
    if rng.random() > worn:
        return (1, 1, 1)
    return ((1, 0, 1), (0, 1, 0), (1, 0, 1), (0, 1, 0), (0, 1, 1), (1, 1, 0))[rng.integers(6)]


def towers(w):
    rng = np.random.default_rng(SEED)
    for k in range(N):
        u, s, f = axes(k)
        hue = W.TEAMS[k % 3]
        high = (12, 14, 15, 17)[k % 4]
        lean = 0.0
        for j in range(high):
            w.part = "tower"
            h = 474 + THICK * j
            a = (0.05 if k % 4 > 1 else 0.012) * math.sin(j * 1.9 + k)
            across, along = (s, f) if j % 2 else (f, s)
            across, along = turn(across, u, a), turn(along, u, a)
            lean = (j / high) ** 2 * (30 if k % 4 > 1 else 6)
            base = u * h + s * lean * math.sin(k) + f * lean * math.cos(k)
            if k == FELL and j > 3:
                tumble(w, u, s, f, j, h, across, along, hue, rng)
                continue
            for i, there in enumerate(pattern(k, j, high, rng)):
                c = base + across * (i - 1) * WIDE
                if k == HAND and j == 8 and i == 1:
                    w.part = "hand"
                    c = c + along * 122
                    block(w, c, u, along, hue)
                    hand(w, c + along * 84, u, along, across)
                    w.part = "tower"
                    continue
                if not there:
                    if k == HAND and j == 8:
                        pass
                    else:
                        continue
                slip = along * (rng.uniform(-14, 14) if k % 4 else 0)
                block(w, c + slip, u, along, hue)
        if k != FELL:
            w.sow(u * (474 + THICK * high) + s * 40, u, W.LEDGE)


def tumble(w, u, s, f, j, h, across, along, hue, rng):
    """Going over all in one, then coming apart."""
    w.part = "fall"
    q = (j - 3) / 11
    bend = 1.25 * q
    out = s
    for i in range(3):
        c = u * (474 + THICK * 3) + (u * math.cos(bend) + out * math.sin(bend)) * (THICK * (j - 3) * (1.05 + 0.75 * q))
        c = c + turn(across, np.cross(u, out), bend) * (i - 1) * WIDE * (1 + 0.9 * q) + rng.normal(size=3) * 26 * q
        ax = W.unit(rng.normal(size=3))
        spin = rng.uniform(-1.1, 1.1) * q
        k2 = np.cross(u, out)
        block(w, c, turn(turn(u, k2, bend), ax, spin), turn(turn(along, k2, bend), ax, spin), hue)


def limb(w, pts, wide, hue, side):
    for a, b in zip(pts, pts[1:]):
        v = b - a
        L = np.linalg.norm(v)
        v = v / L
        n = W.unit(np.cross(v, side))
        w.plate((a + b) / 2, n, v, (wide, wide, L * 0.94), hue)


def hand(w, c, u, out, s):
    """Finger and thumb, and three fingers held well out of the way."""
    P = lambda x, y, z: c + s * x + out * y + u * z
    limb(w, [P(0, -22, 34), P(0, 40, 72), P(0, 118, 78), P(0, 190, 40)], 26, B, s)
    limb(w, [P(0, -22, -34), P(0, 52, -62), P(0, 130, -34), P(0, 196, 0)], 28, B, s)
    for k in range(3):
        x = 32 * (k + 1)
        limb(w, [P(x, 22 + 12 * k, 128 + 8 * k), P(x, 70 + 8 * k, 118), P(x, 130, 92), P(x * 0.9, 192, 44)], 24, B, s)
    for i in range(3):
        for x in range(4):
            w.plate(P(-2 + 32 * x, 214 + 38 * i, 26 - 5 * i), u, out, (30, 46 - 4 * i, 35), B)
    for i in range(4):
        for x in (-1, 1):
            w.plate(P(48 + x * 32, 326 + 32 * i, 10 - 4 * i), s, out, (62, 9, 30), C if i else W.BLUE)
            w.plate(P(48, 326 + 32 * i, 10 - 4 * i + x * 34), u, out, (62, 9, 30), C if i else W.BLUE)


def cat(w):
    """Sitting very upright, with one paw on the third block up."""
    u, s, f = axes(CAT)
    w.part = "cat"
    c0 = W.unit(u * 1.0 + s * 0.66) * 470
    up = W.unit(c0)
    to = W.unit(u * 700 - c0)
    to = W.unit(to - up * (to @ up))
    t = np.cross(up, to)
    P = lambda x, y, z: c0 + t * x + to * y + up * z
    for j in range(9):                                           # the body, in hoops
        z = 14 + 26 * j
        r = 66 - 30 * (j / 8) ** 1.3
        lean = 22 * (j / 8)
        n = 10
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            g = to * math.cos(a) + t * math.sin(a)
            w.plate(P(0, lean - 8, z) + g * r, g, np.cross(up, g), (25, 8, math.tau * r / n * 0.94), C if j % 3 else W.BLUE)
    hc = P(0, 28, 278)
    for j in range(6):
        b = math.pi * (j + 0.5) / 6
        n = max(4, round(12 * math.sin(b)))
        for i in range(n):
            a = math.tau * (i + 0.5) / n
            g = to * math.cos(a) + t * math.sin(a)
            d = up * math.cos(b) + g * math.sin(b)
            w.plate(hc + d * 50, d, np.cross(up, g), (25, 8, math.tau * 50 * math.sin(b) / n * 0.92), C)
    for x in (-1, 1):
        for q in range(3):
            w.plate(hc + t * x * (32 + 3 * q) + up * (46 + 15 * q), to, up, (30 - 9 * q, 8, 15), C)
        w.plate(hc + t * x * 20 + to * 54 + up * 6, to, up, (13, 6, 19), A)
        for q in (-1, 0, 1):
            w.plate(hc + t * x * 54 + to * 46 + up * (-14 + 8 * q), up, W.unit(t * x + up * 0.16 * q), (4, 4, 52), W.BLUE)
    w.plate(hc + to * 56 - up * 14, to, t, (9, 6, 12), B)
    limb(w, [P(-24, 34, 180), P(-26, 100, 168), P(-14, 160, 150), P(-8, 196, 140)], 25, C, t)
    limb(w, [P(26, 44, 150), P(28, 66, 80), P(28, 72, 16), P(28, 100, 10)], 24, C, t)
    tail = [P(-60 * math.sin(a) - 26, -70 - 58 * math.sin(a * 0.5), 12 + 120 * (a / 4.2) ** 2 + 14 * math.sin(a * 2)) for a in np.linspace(0, 4.2, 10)]
    limb(w, tail, 20, C, up)


def table(w):
    """The core, planked, with the odd block lying about."""
    w.part = "table"
    m = 24
    for j in range(m):
        lat = math.pi / 2 - math.pi * (j + 0.5) / m
        r = G0 * math.cos(lat)
        n = max(4, round(math.tau * r / 104))
        for i in range(n):
            q = math.tau * (i + 0.5 * (j % 2)) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t = Z * math.cos(q) - X * math.sin(q)
            w.plate(d * (G0 - 14), d, t, (math.pi * G0 / m * 0.94, 10, math.tau * r / n * 0.96), W.TEAMS[(j // 2) % 3] if j % 2 and (i + j) % 4 == 0 else W.BLUE)
            if (3 * i + 5 * j) % 9 == 0 and max(d @ v for v in FEET) < 0.95:
                w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    w.part = "loose"
    rng = np.random.default_rng(11)
    for i, d in enumerate(W.fibonacci(70)):
        d = W.unit(H @ np.array(d))
        if max(d @ v for v in FEET) > 0.935 or i % 2:
            continue
        s, f = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        block(w, d * (G0 + 12), d, s * math.cos(a) + f * math.sin(a), W.TEAMS[i // 2 % 3])


def players(w):
    """Everybody else, not breathing."""
    w.part = "player"
    for k in range(N):
        if k in (CAT, FELL):
            continue
        u, s, f = axes(k)
        for m in range(2):
            a = 0.8 + 2.4 * m + k
            d = W.unit(u + (s * math.cos(a) + f * math.sin(a)) * 0.46)
            person(w, d * (G0 + 2), d, u * 800 - d * 456, W.TEAMS[(k + 1 + m) % 3], W.BLUE, (2.7, 2.7) if m else (0.2, 0.2), 1.35)


def build(w):
    towers(w)
    cat(w)
    table(w)
    players(w)
    land.first(w, "hand", "cat", "tower", "fall", "player", "loose", "table")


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



def by(k, side, h, turned=0.0):
    u, s, f = axes(k)
    return u * h + (s * math.cos(turned) + f * math.sin(turned)) * side


SHOTS = {
    "whole": look(W.unit(FEET[HAND] + FEET[7] + FEET[5]) * 1090, FEET[HAND] * 160, 96, FEET[HAND]),
    "hand": look(by(HAND, 520, 900, 0.75), by(HAND, 90, 770, 0.2), 80, FEET[HAND]),
    "cat": look(by(CAT, 430, 740, -1.0), by(CAT, 165, 610, 0.0), 82, FEET[CAT]),
    "fall": look(by(FELL, 640, 860, 1.2), by(FELL, 190, 720, 0.0), 86, FEET[FELL]),
    "between": look(W.unit(FEET[2] + FEET[5]) * 820, W.unit(FEET[2] + FEET[7]) * 640, 100, W.unit(FEET[2] + FEET[5])),
    "gap": look(by(3, 330, 800, 0.4), by(3, 0, 740), 88, FEET[3]),
}
PARTS = {"nucleus": "Balloons", "membrane": "Itisquitesafe", "cytoplasm": ("Fairground", "streams"), "sky": "Window"}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.35},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Beetle", "Mass", 4), ("Hummingbird", "Space", 4), ("Silkmoth", "Time", 4))]
HIVES = []
