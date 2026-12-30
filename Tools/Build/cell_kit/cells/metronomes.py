"""Set them all going and leave the room.

They will argue. They will argue for longer than you would think. But they are standing on the same floor, and the floor is listening, and it passes things on.
Come back later and there is only one of them, in twenty-two boxes.
"""
import math

import numpy as np

import land
import world as W

KEY = "metronomes"
SEED = 1559
NAME = "They Will Settle Down"
DESCRIPTION = "Twenty-two metronomes tick on one shared floor. At one end of the world every arm points a different way, and the further you go the more they agree, until at the other end they all swing as one. Overhead the same story is told in three ribbons, eight loose threads that tangle, argue and draw together into a single wave."
ORIGIN = {
    "maker": "a floor that passes every knock on to everybody",
    "today": "swinging things here keep their own time (All Together in a Minute, Pass It On)",
    "needs": "many of one thing that change their minds along the way",
}
H = W.frame([0.50, 0.66, 0.56], [0.84, -0.12, -0.52])
G0 = 456.0
A = H[:, 1]
N = 22
_P = W.fibonacci(N) @ W.frame([0.2, 1.0, 0.1], [1, 0, 0]).T @ H.T
SPOTS = sorted(_P, key=lambda d: d @ A)
_rng = np.random.default_rng(SEED)
NOISE = _rng.uniform(-math.pi, math.pi, N)


def share(k):
    """0 where nobody agrees, 1 where everybody does."""
    return min(1.0, max(0.0, (k - 2) / (N - 8)))


def swing(k):
    return 0.60 * math.sin(1.35 + NOISE[k] * (1 - share(k)) ** 1.3)


def axes(k):
    d = SPOTS[k]
    f = np.cross(A, d)
    f = W.unit(f) if np.linalg.norm(f) > 0.15 else W.tangent_pair(d)[0]
    return d, f, np.cross(d, f)


def metronome(w, k):
    d, f, s = axes(k)
    z = 0.86 + 0.13 * ((k * 5) % 4)
    c = d * (G0 - 8)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    tall = 262 * z
    P = lambda x, y, h: c + s * x * z + f * y * z + d * h * z
    hw = lambda h: 74 - 46 * h / 262
    hd = lambda h: 56 - 32 * h / 262
    lean_s, lean_f = 46 / 262, 32 / 262
    w.part = "arm"
    a = swing(k)
    g = d * math.cos(a) + s * math.sin(a)
    x = np.cross(f, g)
    pivot = P(0, 0, 58) + f * (hd(58) + 13) * z
    for i in range(8):
        w.plate(pivot + g * (16 + 32 * i) * z, f, g, (12 * z, 6 * z, 31 * z), trim)
    w.part = "weight"
    for q, wide in ((158, 50), (178, 40)):
        w.plate(pivot + g * q * z + f * 10 * z, f, x, (21 * z, 12 * z, (wide + 14) * z), trim)
    w.plate(pivot + f * 5 * z - g * 10 * z, f, g, (20 * z, 12 * z, 20 * z), trim)
    w.part = "arc"                                               # where the tip goes, with both ends marked
    for i in range(13):
        e = -0.66 + 1.32 * i / 12
        o = d * math.cos(e) + s * math.sin(e)
        t = np.cross(f, o)
        w.plate(pivot + o * 284 * z, o, t, ((26 if i in (0, 12) else 9) * z, 5, 27 * z), trim if i in (0, 12) else W.BLUE)
    side = 1 if a > 0 else -1
    if abs(a) > 0.3:                                             # tock
        tip = pivot + (d * math.cos(0.75) + s * side * math.sin(0.75)) * 268 * z
        for j in range(3):
            for i in range(-1 - (j > 0), 2 + (j > 0)):
                e = 0.95 + 0.42 * i
                o = d * math.cos(e) + s * side * math.sin(e)
                w.plate(tip + o * (40 + 27 * j) * z, o, np.cross(f, o), (12, 5, (40 + 27 * j) * 0.38 * z), hue)
    w.part = "case"
    rows = 7
    for j in range(rows):
        h = 262 * (j + 0.5) / rows
        L = 262 / rows * z * 0.95
        a0, b0 = hw(h), hd(h)
        for q in (1, -1):
            for i in (-1, 1):
                w.plate(P(q * a0, i * b0 / 2, h), W.unit(s * q + d * lean_s), W.unit(d - s * q * lean_s), (b0 * z * 0.94, 7, L), hue)
        for i in (-1, 0, 1):
            w.plate(P(i * a0 * 2 / 3, -b0, h), W.unit(-f + d * lean_f), W.unit(d + f * lean_f), (a0 * 2 / 3 * z * 0.93, 7, L), hue)
            if j == 0 or (i == 0 and j % 2 == 0) or (j == 1 and i):
                w.plate(P(i * a0 * 2 / 3, b0, h), W.unit(f + d * lean_f), W.unit(d - f * lean_f), (a0 * 2 / 3 * z * (0.93 if i or j < 1 else 0.4), 7, L * (1 if j < 2 else 0.35)), W.BLUE)
        for q in (1, -1):
            if j > 1:
                w.plate(P(q * (a0 - 8), b0, h), W.unit(f + d * lean_f), W.unit(d - f * lean_f - s * q * lean_s), (12 * z, 8, L), trim)
    w.part = "cap"
    for q, u, v, r in ((1, s, f, 28), (-1, s, f, 28), (1, f, s, 24), (-1, f, s, 24)):
        w.plate(c + d * (262 + 13) * z + u * q * 13 * z, W.unit(d + u * q * 0.95), v, (31 * z, 7, 2 * (24 if u is s else 28) * z * 0.7), trim)
    for i in (-1, 0, 1):                                         # the shelf it stands on and the key that winds it
        for q in (1, -1):
            w.plate(P(i * 56, q * 34, -5), d, s, (64 * z, 10, 53 * z), trim)
    w.plate(P(hw(90) + 22, 0, 90), f, s, (8 * z, 8 * z, 26 * z), W.BLUE)
    for q in (1, -1):
        w.plate(P(hw(90) + 42, 0, 90 + q * 16), f, d, (15 * z, 7, 27 * z), trim)


def ribbons(w):
    """Eight threads from one end of the world to the other. The disagreement goes out of them on the way."""
    f, s = W.tangent_pair(A)
    rng = np.random.default_rng(SEED + 1)
    w.part = "thread"
    for m in range(3):
        base = math.tau * m / 3 + 0.35
        for i in range(8):
            wrong, rate = rng.uniform(-math.pi, math.pi), rng.uniform(-3.5, 3.5)
            P = []
            for u in np.linspace(0, 1, 170):
                lat = -1.30 + 2.60 * u
                off = (1 - u) ** 1.25
                ph = 17 * u + off * (wrong + rate * u)
                R = 952 + 92 * math.sin(ph) + 7 * off * (i - 3.5)
                e = base + (0.10 * math.cos(ph) * off + 0.0215 * (i - 3.5) * (1 + 1.1 * off)) / max(0.33, math.cos(lat))
                P.append((A * math.sin(lat) + (f * math.cos(e) + s * math.sin(e)) * math.cos(lat)) * R)
            P = W.resample(np.array(P), 41)
            for j in range(len(P) - 1):
                g = W.unit(P[j + 1] - P[j])
                c = (P[j] + P[j + 1]) / 2
                o = W.unit(c)
                o = W.unit(o - g * (o @ g))
                w.plate(c, o, g, (12, 6, np.linalg.norm(P[j + 1] - P[j]) * 0.96), W.TEAMS[(m + i // 3) % 3] if i % 3 != 2 else W.BLUE)


def ground(w):
    """Boards, with the knocks going out through them in rings."""
    S = np.array(SPOTS)
    f, s = W.tangent_pair(A)
    m = int(math.pi * G0 / 30)
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 45))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            c = np.arccos(np.clip(S @ d, -1, 1)) * G0
            k = int(np.argmin(c))
            ring = (c[k] + 24 * math.sin(NOISE[k]) * (1 - share(k))) % 58 < 25 and c[k] > 100
            w.part = "floor"
            w.plate(d * (G0 - (11 if ring else 21)), d, np.cross(A, o), (27, 6, math.tau * r / n * 0.95), W.TEAMS[k % 3] if ring else W.BLUE)
            if c[k] > 128 and (i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 7), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        metronome(w, k)
    ribbons(w)
    ground(w)
    land.first(w, "arm", "weight", "arc", "cap", "case", "thread", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def front(k, far, h=190, side=0.0, fov=84):
    d, f, s = axes(k)
    return look(d * (G0 + h) + f * far + s * side, d * (G0 + 160), fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "front": front(16, 330, 210, 90),
    "argue": front(2, 620, 330, 120, 88),
    "agree": front(19, 620, 330, -120, 88),
    "threads": look(W.unit(W.tangent_pair(A)[0] + A * 0.2) * 700, W.unit(W.tangent_pair(A)[0] * 0.8 + W.tangent_pair(A)[1] * 0.5 + A * 0.7) * 960, 98),
    "low": front(9, 300, 60, -120, 96),
}
PARTS = {"nucleus": "Armillary", "membrane": "Orbits", "cytoplasm": ("Ring", "streams"), "sky": "Blueprint"}
FLORA = [
    {"species": "Blowball", "element": "Time", "count": 4, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Time", 5), ("Firefly", "Charge", 5), ("Swallow", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
