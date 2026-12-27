"""They had been watching it every night for eleven years.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "makethetea"
SEED = 3061
NAME = "I Only Went In to Make the Tea"
DESCRIPTION = "There was a star here, and it was a perfectly good one. It ran out of things to burn, and fell in on itself, and came straight out again. That was the flash, and one person missed it. What is left goes on getting bigger. The light stuff is pushed from behind by the heavy stuff, and it does not go smoothly, so it has come through in fingers, and every finger has rolled over at the end into a mushroom. In the middle, where the star was, there is a thing the size of a town that goes round thirty times a second. On a rock at the edge there is a telescope, and a chair, and somebody holding two cups. Fly out along a finger to the cap, and round under the rim of it."
ORIGIN = {
    "maker": "a star, all at once",
    "today": "a core here stays the size it is until somebody takes it to pieces",
    "needs": "something heavy pushing on something light, which always comes through in fingers",
}
G0 = 456.0
H = W.frame([0.30, 0.52, 0.80], [-0.36, 0.84, -0.41])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

FINGERS = []
for _k, _d in enumerate(W.fibonacci(46)):
    _d = np.array(_d)
    if abs(_d @ Y) < 0.90:
        FINGERS.append((_d, 780 + 190 * ((_k * 0.618) % 1), 58 + 34 * ((_k * 0.382) % 1), _k))


def finger(w, d, far, cap, k):
    s, f = W.tangent_pair(d)
    bend = s * math.cos(1.7 * k) + f * math.sin(1.7 * k)

    def mid(t):
        return d * (G0 + 40 + (far - G0 - 40) * t) + bend * 34 * math.sin(math.pi * t)
    w.part = "stem"
    rows = 8
    for i in range(rows):
        t = (i + 0.5) / rows
        c = mid(t)
        x = 30 * (1 - t) ** 1.5 + 14 + 6 * t
        n = 5
        for j in range(n):
            a = math.tau * j / n + 0.5 * i
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(c + o * x, o, W.unit(d + np.cross(d, o) * 0.5), (math.tau * x / n * 0.82, 7, (far - G0) / rows * 0.98), C if i < 4 else B)
    w.part = "cap"
    c = mid(1.0)
    hue = A if k % 4 else C
    for i in range(6):                                            # over the top, out, and rolled back in under
        q = (0.30, 0.78, 1.26, 1.80, 2.45, 3.10)[i]
        if i < 3:
            r, h = cap * math.sin(q), cap * 0.72 * math.cos(q)
        else:
            y = q - 1.26
            r, h = cap * (0.80 + 0.20 * math.cos(y * 1.5)), cap * 0.22 - cap * 0.36 * math.sin(y * 1.1) - 8 * (i - 3)
        n = max(6, round(math.tau * r / 36))
        o_q = min(q, 1.57) if i < 3 else q
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = s * math.cos(a) + f * math.sin(a)
            w.plate(c + o * r + d * h, W.unit(d * math.cos(o_q) + o * math.sin(o_q)), np.cross(d, o), (cap * 0.42, 8, math.tau * r / n * 0.90), hue if i < 4 else W.BLUE)


def web(w):
    """What is strung between them."""
    w.part = "web"
    for i, (d, far, _, k) in enumerate(FINGERS):
        near = sorted(((d @ q[0], j) for j, q in enumerate(FINGERS) if j != i), reverse=True)[:3]
        for dot, j in near:
            if j < i:
                continue
            e = FINGERS[j][0]
            last = None
            n = 7
            for g in range(n + 1):
                t = g / n
                p = W.unit(d * (1 - t) + e * t) * (660 - 46 * math.sin(math.pi * t) + 20 * math.sin(9 * t + k))
                if last is not None:
                    v = p - last
                    w.plate((p + last) / 2, W.unit(p), v, (13, 7, np.linalg.norm(v) * 0.95), B if (g + k) % 3 else W.BLUE)
                last = p


def pulsar(w):
    """Two beams, and rings along them."""
    w.part = "beam"
    for z in (-1, 1):
        p = Y * z
        for i in range(12):
            h = G0 + 25 + 50 * i
            r = 22 + 9.5 * i
            n = 8
            for j in range(n):
                a = math.tau * j / n + 0.24 * i
                o = X * math.cos(a) + Z * math.sin(a)
                w.plate(p * h + o * r, W.unit(o - p * 0.18), W.unit(p + np.cross(p, o) * 0.6 * z), (13, 7, 50), A if j % 2 else W.BLUE)
        for i in range(3):
            r = 190 + 84 * i
            n = round(math.tau * r / 46)
            for j in range(n):
                a = math.tau * j / n
                o = X * math.cos(a) + Z * math.sin(a)
                w.plate(p * (G0 - 26 + 20 * i + 52) + o * r, W.unit(p + o * 0.5), np.cross(p, o), (20, 8, math.tau * r / n * 0.86), C if i % 2 == 0 else B)


ROCK = W.unit(X * 0.72 + Z * 0.55 + Y * 0.80)


def rock(w):
    u = W.unit(Y - ROCK * 0.1)
    c = W.unit(X * 0.86 - Z * 0.52) * 1000 + Y * 330
    d = W.unit(c)
    in_ = W.unit(-d - u * (-d @ u))
    s = np.cross(u, in_)
    w.part = "rock"
    for i in range(5):
        r = (104, 100, 78, 48, 18)[i]
        n = max(5, round(math.tau * r / 48))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            o = in_ * math.cos(a) + s * math.sin(a)
            w.plate(c - u * (16 + 30 * i) + o * r * (1 + 0.1 * math.sin(3 * a + i)), W.unit(o - u * (0.1 + 0.25 * i)), np.cross(u, o), (33, 10, math.tau * r / n * 0.92), W.BLUE if (i + j) % 3 else B)
    for i in range(3):
        for j in range(3):
            w.plate(c + in_ * (i - 1) * 60 + s * (j - 1) * 60, u, s, (56, 10, 56), W.BLUE)
    w.part = "people"
    person(w, c + s * 52 - in_ * 10 + u * 5, u, in_, C, A, (1.35, 1.35), 0.95)
    w.part = "tea"
    for z in (-1, 1):
        w.plate(c + s * (52 + 18 * z) + in_ * 27 + u * 57, in_, u, (13, 13, 14), A)
        for i in range(2):
            w.plate(c + s * (52 + 18 * z + 3 * (-1) ** i) + in_ * 27 + u * (72 + 15 * i), s, W.unit(u + s * 0.4 * (-1) ** i), (4, 4, 13), W.BLUE)
    w.part = "scope"
    q = c - s * 46 + in_ * 14
    g = W.unit(-in_ * 0.7 + u * 0.75)                              # it is pointing the other way
    for i in range(3):
        a = math.tau * i / 3
        o = in_ * math.cos(a) + s * math.sin(a)
        w.plate(q + o * 17 + u * 32, np.cross(u, o), W.unit(u - o * 0.5), (7, 7, 64), W.BLUE)
    for i in range(4):
        for j in range(6):
            a = math.tau * j / 6
            e1, e2 = W.tangent_pair(g)
            o = e1 * math.cos(a) + e2 * math.sin(a)
            x = 12 + 3 * i
            w.plate(q + u * 74 + g * (i * 30 - 38) + o * x, o, g, (x * 1.0, 6, 29), C if i % 2 else A)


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
    rock(w)
    for q in FINGERS:
        finger(w, *q)
    pulsar(w)
    web(w)
    core(w)
    land.first(w, "people", "tea", "scope", "cap", "stem", "beam", "web", "rock", "core")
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


def cap_shot(i, back, side, h):
    d, far, cap, k = FINGERS[i]
    s, f = W.tangent_pair(d)
    return look(d * (far + h) + s * side + f * back, d * far, 92, d)


TEA = W.unit(X * 0.86 - Z * 0.52) * 1000 + Y * 330
SHOTS = {
    "whole": look(X * 640 + Y * 260 + Z * 760, X * 0, 108, Y),
    "cap": cap_shot(12, 230, 100, -40),
    "under": cap_shot(20, 130, 60, -190),
    "among": look(W.unit(X + Y * 0.35 + Z * 0.3) * 720, W.unit(X * 0.4 + Y * 0.2 + Z) * 800, 106, W.unit(X + Z)),
    "tea": look(TEA * 0.82 + Y * 90 + Z * 130, TEA + Y * 40, 88, Y),
    "beam": look(Y * 1090 + X * 60, X * 0, 104, Z),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Score", "cytoplasm": ("Teatime", "streams"), "sky": "Coal"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4), ("Swallow", "Space", 4), ("Ray", "Mass", 3))]
HIVES = []
