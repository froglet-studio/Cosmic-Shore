"""A post that goes by air, through glass pipes, and never quite stops where it was meant to.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "wentpastagain"
SEED = 3122
NAME = "That Was Ours, Going the Other Way"
DESCRIPTION = "Every desk in the building has a pipe. You put the letter in a brass can, put the can in the pipe, pull the handle, and there is a noise like a giant drinking the last of a milkshake, and it has gone. The pipes are glass and wide enough to fly in, and they go all round the core and through one another's loops. The cans go past in both directions. Nine clerks are waiting for the same letter, and it has been past all of them twice. One can has a sandwich in it."
ORIGIN = {
    "maker": "an office where nobody wanted to walk",
    "today": "what is sent here has to be carried",
    "needs": "a pipe with less air at one end than the other",
}
G0 = 456.0
H = W.frame([0.30, 0.36, 0.88], [-0.22, 0.90, -0.37])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

BORE = 74.0


def loop(k):
    """Four closed pipes, each leaning its own way, that rise and dip so that none runs into another."""
    n = ((0.10, 1.0, 0.05), (0.95, 0.25, 0.20), (-0.55, 0.42, 0.75), (0.45, 0.35, -0.85))[k]
    n = W.unit(X * n[0] + Y * n[1] + Z * n[2])
    s = W.unit(np.cross(n, X + Z * 0.3))
    f = np.cross(n, s)
    m = 120
    out = []
    for i in range(m):
        q = math.tau * i / m
        r = (640, 800, 960, 720)[k] + (60, 70, 55, 215)[k] * math.sin((3, 4, 5, 2)[k] * q + k)
        out.append(W.unit(s * math.cos(q) + f * math.sin(q) + n * 0.16 * math.sin(3 * q + 2 * k)) * r)
    return np.array(out)


LOOPS = [loop(k) for k in range(4)]
HUES = (A, B, C, B)


def around(P, i):
    n = len(P)
    v = W.unit(P[(i + 1) % n] - P[i - 1])
    u = W.unit(P[i] - v * (P[i] @ v))
    return P[i], v, u, np.cross(u, v)


def pipe(w, k):
    P, hue = LOOPS[k], HUES[k]
    n = len(P)
    for i in range(n):
        p, v, u, s = around(P, i)
        long = np.linalg.norm(P[(i + 1) % n] - P[i - 1]) / 2
        other = any(np.min(np.linalg.norm(Q - p, axis=1)) < BORE + 40 for j, Q in enumerate(LOOPS) if j != k)
        if i % 2 == 0 and not other:
            w.part = "hoop"
            m = 14
            for j in range(m):
                q = math.tau * j / m
                o = u * math.cos(q) + s * math.sin(q)
                w.plate(p + o * BORE, o, np.cross(v, o), (16 if i % 12 else 34, 8 if i % 12 else 17, math.tau * BORE / m * 0.95), hue if i % 12 else (C if hue != C else A))
        if not other:
            w.part = "glass"
            for j in range(4):
                q = math.tau * (j + 0.5) / 4
                o = u * math.cos(q) + s * math.sin(q)
                w.plate(p + o * (BORE + 1), o, v, (13, 6, long * 0.9), W.BLUE)


def can(w, k, i, back, sandwich=False):
    """A brass can with a felt ring at each end, and the letter showing."""
    p, v, u, s = around(LOOPS[k], i % 120)
    v = v if not back else -v
    hue = (C, A, B)[(k + i) % 3]
    w.part = "can"
    for x, r, h in ((-54, 40, W.BLUE), (-28, 32, hue), (0, 32, hue), (28, 32, hue), (54, 40, W.BLUE)):
        m = 8
        for j in range(m):
            q = math.tau * j / m
            o = u * math.cos(q) + s * math.sin(q)
            if sandwich and x == 0 and j in (0, 1, 7):
                continue
            w.plate(p + v * x + o * r, o, v, (math.tau * r / m * 0.94, 8, 25 if abs(x) < 50 else 15), h)
    w.plate(p + v * 64, v, u, (46, 7, 46), hue)
    w.part = "letter"
    if sandwich:
        for g in range(3):
            w.plate(p + u * (18 + 13 * g), u, v, (44, (9, 6, 9)[g], 60), (C, A, C)[g])
    else:
        w.plate(p, u, v, (40, 5, 58), W.BLUE)
    w.part = "whoosh"
    for j in range(6):
        q = math.tau * j / 6 + 0.4
        o = u * math.cos(q) + s * math.sin(q)
        for g in range(2):
            w.plate(p - v * (104 + 48 * g + 12 * (j % 2)) + o * (38 - 9 * g), o, v, (5, 5, 34), W.BLUE)


def desk(w, k):
    """A clerk, a desk, a bell-mouthed pipe with nothing in it."""
    d = np.asarray(W.fibonacci(9)[k], float)
    f, s = W.tangent_pair(d)
    f = f * math.cos(1.7 * k) + s * math.sin(1.7 * k)
    s = np.cross(d, f)
    P = lambda x, y, z: d * (G0 + 2 + z) + s * x + f * y
    hue, trim = ((A, C), (B, A), (C, B))[k % 3]
    w.part = "desk"
    w.plate(P(0, 0, 50), d, s, (62, 9, 136), hue)
    for x in (-1, 1):
        w.plate(P(52 * x, 0, 24), s, d, (54, 24, 44), W.BLUE)
    for g in range(3):
        w.plate(P(-38, 0, 58 + 6 * g), d, W.unit(s + f * 0.2 * (g - 1)), (30, 5, 38), W.BLUE if g != 1 else trim)
    w.part = "mouth"                                              # it comes up behind the desk and leans over to you
    for i in range(6):
        t = i / 5
        c = P(88, 58 - 40 * t * t, 20 + 118 * math.sin(1.5 * t) * 1.0)
        v = W.unit(d * math.cos(1.5 * t) - f * math.sin(1.5 * t))
        a, b = W.tangent_pair(v)
        r = 21 + 24 * t ** 4
        for j in range(8):
            q = math.tau * j / 8
            o = a * math.cos(q) + b * math.sin(q)
            w.plate(c + o * r, o, v, (math.tau * r / 8 * 0.95, 6, 24), trim if i > 3 else hue)
    w.part = "people"
    person(w, P(-4, 74, 0), d, -f, trim, hue, ((1.6, 0.3), (2.8, 2.8), (0.4, 1.9))[k % 3], 1.25)


def cast(w):
    for k in range(9):
        desk(w, k)
    for k in range(4):
        for j in range(6):
            can(w, k, 20 * j + 5 * k + 3, (j + k) % 2, k == 2 and j == 2)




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
    """A sorting office: the core in pigeonholes."""
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    cast(w)
    for k in range(4):
        pipe(w, k)
    core(w)
    land.first(w, "people", "letter", "mouth", "desk", "can", "hoop", "glass", "whoosh", "core")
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




def ride(k, i, j, fov, up=0.0):
    p, v, u, s = around(LOOPS[k], i)
    q = LOOPS[k][j % 120]
    return look(p + u * up, q, fov, u)


def at_desk(k, x, y, z, fov):
    d = np.asarray(W.fibonacci(9)[k], float)
    f, s = W.tangent_pair(d)
    f = f * math.cos(1.7 * k) + s * math.sin(1.7 * k)
    s = np.cross(d, f)
    return look(d * (G0 + z) + s * x + f * y, d * (G0 + 80) + s * 20, fov, d)


SHOTS = {
    "whole": look(Z * 1100 + Y * 220, X * 0, 108, Y),
    "inside": ride(0, 6, 14, 108),
    "desk": at_desk(2, -90, -215, 120, 96),
    "sandwich": look(LOOPS[2][53] * 1.13 + W.unit(LOOPS[2][60] - LOOPS[2][46]) * 40, LOOPS[2][53], 94, W.unit(LOOPS[2][60] - LOOPS[2][46])),
    "between": look(X * 720 + Y * 520 - Z * 300, -X * 100 + Y * 100 - Z * 700, 104, Y),
    "chase": ride(3, 96, 104, 104, 20),
}
PARTS = {"nucleus": "Railway", "membrane": "Labyrinths", "cytoplasm": ("Mailroom", "streams"), "sky": "Divers"}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Calla", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 4), ("Firefly", "Charge", 4), ("Dragonfly", "Space", 4), ("Beetle", "Mass", 3))]
HIVES = []
