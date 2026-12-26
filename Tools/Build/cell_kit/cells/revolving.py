"""After you.

No, after you. No, really. Oh. We are both in it now.
"""
import math

import numpy as np

import land
import world as W

KEY = "revolving"
SEED = 1657
NAME = "No, After You"
DESCRIPTION = "Eight great revolving doors stand round the world with a carpet up to each and no building behind any of them. Slip into a compartment, go round with the person who is already in there, and come out on the side you wanted, or the side you started from. Somebody has got the luggage stuck."
ORIGIN = {
    "maker": "the grandest hotel in a town that forgot to build the hotel",
    "today": "halls here have rooms behind them (The Ballroom, Even the Cheap Seats)",
    "needs": "a door big enough to fly through, and good manners",
}
H = W.frame([0.61, 0.58, 0.54], [0.79, -0.42, -0.45])
G0 = 456.0
N = 8
SPOTS = W.fibonacci(N) @ H.T
R, TALL = 122.0, 236.0


def _ways():
    """The way each door faces: toward the widest gap between its neighbours."""
    out = []
    for k in range(N):
        d = SPOTS[k]
        a, b = W.tangent_pair(d)
        out.append(max(((min(min(math.acos(np.clip(q @ (d * math.cos(0.55) + z * f * math.sin(0.55)), -1, 1)) for i, q in enumerate(SPOTS) if i != k) for z in (1, -1)), t, f)
                        for t in np.linspace(0, math.pi, 36, endpoint=False) for f in (a * math.cos(t) + b * math.sin(t),)))[2])
    return out


FACE = _ways()


def axes(k):
    return SPOTS[k], FACE[k], np.cross(SPOTS[k], FACE[k])


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def drum(w, k):
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    ring = lambda e: f * math.cos(e) + s * math.sin(e)
    w.part = "wall"                                              # two curved walls, open before and behind
    for z in (1, -1):
        for i in range(9):
            e = z * math.pi / 2 + (i - 4) * 0.215
            o = ring(e)
            for h in range(4):
                w.plate(d * (G0 + 14 + (h + 0.5) * TALL / 4) + o * R, o, d, (6, 8, TALL / 4 * 0.93), hue if i in (0, 8) else W.BLUE)
            if i < 8:
                e += 0.1075
                o = ring(e)
                for h, hi in ((10, 17), (84, 7), (160, 7), (232, 15)):
                    w.plate(d * (G0 + 14 + h) + o * R, o, d, (17, 6, hi), hue if hi > 10 else W.BLUE)
    w.part = "roof"
    for j, r in enumerate((20, 47, 74, 101, 128)):
        n = max(6, round(math.tau * r / 30))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = ring(e)
            w.plate(d * (G0 + TALL + 28 + (128 - r) * 0.16) + o * r, W.unit(d + o * 0.16), np.cross(d, o), (25, 7, math.tau * r / n * 0.95), hue if j == 4 else W.BLUE if j % 2 else trim)
    for i in range(26):
        e = math.tau * i / 26
        o = ring(e)
        w.plate(d * (G0 + TALL + 51) + o * 134, o, d, (28, 6, 31), trim if i % 2 else hue)
    w.part = "mat"
    for j, r in enumerate((32, 62, 92)):
        n = round(math.tau * r / 32)
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = ring(e)
            w.plate(d * (G0 + 2) + o * r, d, np.cross(d, o), (28, 6, math.tau * r / n * 0.95), W.BLUE)
    turn = 0.35 + 0.41 * k
    w.part = "wing"
    for h in range(5):
        w.plate(d * (G0 + 14 + (h + 0.5) * TALL / 5), f, d, (15, 15, TALL / 5 * 0.95), trim)
    for q in range(4):
        e = turn + q * math.pi / 2
        o = ring(e)
        t = np.cross(d, o)
        for h in range(5):
            w.plate(d * (G0 + 16 + (h + 0.5) * (TALL - 6) / 5) + o * 108, t, d, (9, 7, (TALL - 6) / 5 * 0.95), trim)
        for h, hi in ((26, 34), (128, 9), (TALL + 2, 16)):
            for r in (33, 79):
                w.plate(d * (G0 + h) + o * r, t, o, (hi, 7, 43), trim if hi != 9 else W.BLUE)
        w.part = "bar"
        w.plate(d * (G0 + 108) + o * 60 + t * 16, t, o, (8, 6, 66), hue)
        w.part = "wing"
    w.part = "guest"
    for q in range(4):
        if (q + k) % 4 == 3 and k % 2:
            continue
        e = turn + q * math.pi / 2 + 0.72
        o = ring(e)
        t = np.cross(d, o)
        person(w, d * (G0 + 6) + o * 66, d, t, 122, W.TEAMS[(k + q + 2) % 3], W.BLUE, 0.35 * (-1) ** q, (1.35, 1.2) if q % 2 else (1.3, 0.1))
    if k == 3:                                                   # the trunk that will not go through
        w.part = "luggage"
        o = ring(turn + 0.06)
        for z in (-1, 0, 1):
            w.plate(d * (G0 + 40) + o * 128 + np.cross(d, o) * 26 * z, d, o, (24, 62, 74), hue if z else trim)


def approach(w, k):
    """A carpet, a rope down each side of it, and an awning; the same at the back."""
    d, f, s = axes(k)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    for z in (1, -1):
        A = lambda x, h, y=0.0: (d * math.cos(x / G0) + z * f * math.sin(x / G0)) * (G0 + h) + s * y
        w.part = "carpet"
        n = 6 if z > 0 else 4
        for i in range(n):
            x = R + 24 + 34 * i
            u = W.unit(A(x, 0))
            for y in (-1, 0, 1):
                w.plate(A(x, 0, 31 * y), u, s, (32, 6, 29.5), hue if y == 0 else trim)
        w.part = "rope"
        for y in (-1, 1):
            for i in range(n // 2 + 1):
                x = R + 34 + 60 * i
                u = W.unit(A(x, 0))
                w.plate(A(x, 27, 66 * y), f, u, (8, 8, 48), W.BLUE)
                w.plate(A(x, 57, 66 * y), f, u, (13, 13, 9), hue)
                if i < n // 2:
                    for q in range(3):
                        a, b = (A(x + 8 + 15 * j + 0.0, 44 - 13 * math.sin(math.pi * (0.1 + 0.27 * j)), 66 * y) for j in (q, q + 1))
                        w.plate((a + b) / 2, u, b - a, (7, 7, np.linalg.norm(b - a) * 0.93), trim)
        w.part = "pole"
        for y in (-1, 1):
            foot = A(R + 80, 4, 84 * y)
            head = d * (G0 + TALL - 14) + z * f * (R + 84) + s * 84 * y
            for i in range(6):
                w.plate(foot + (head - foot) * (i + 0.5) / 6, f, head - foot, (10, 10, np.linalg.norm(head - foot) / 6 * 0.95), trim)
        w.part = "awning"
        for i in range(3):
            for y in range(-3, 4):
                w.plate(d * (G0 + TALL + 34 - 19 * i) + z * f * (R + 32 + 29 * i) + s * 27 * y, W.unit(d + z * f * 0.65), z * f - d * 0.65, (25, 5, 32), hue if y % 2 else W.BLUE)


def trolley(w, d, f, hue, trim):
    """Brass, with an arch at each end, and everything that they brought."""
    s = np.cross(d, f)
    P = lambda x, y, z: d * (G0 + z) + f * x + s * y
    w.part = "trolley"
    for x in (-45, 0, 45):
        w.plate(P(x, 0, 24), d, f, (62, 8, 42), trim)
    for x in (-58, 58):
        for y in (-24, 24):
            w.plate(P(x, y, 11), s, d, (15, 6, 15), hue)
        for i in range(9):
            e = math.pi * (i + 0.5) / 9
            w.plate(P(x, 30 * math.cos(e), 88 + 42 * math.sin(e)), f, s * -math.sin(e) + d * math.cos(e), (7, 7, 12), trim)
        for y in (-30, 30):
            w.plate(P(x, y, 58), f, d, (7, 7, 58), trim)
    for i in range(4):
        w.plate(P(-43 + 29 * i, 0, 130), d, f, (7, 7, 26), trim)
    w.part = "luggage"
    for x, z, l, h, team in ((-25, 45, 54, 32, hue), (30, 43, 46, 28, W.BLUE), (-20, 74, 40, 22, W.BLUE), (26, 70, 34, 22, hue), (-16, 95, 28, 16, trim)):
        w.plate(P(x, 0, z), d, f, (40 - z * 0.12, h, l), team)


def street(w):
    A = H[:, 1]
    m = 45
    T = np.array(SPOTS)
    put = []
    for d in W.fibonacci(240) @ H.T:                             # trolleys and people waiting, wherever there is room
        far = math.acos(np.max(T @ d))
        k = int(np.argmax(T @ d))
        off = abs(d @ np.cross(T[k], FACE[k])) * G0
        if far > 0.40 and off > 130 and all(d @ q < math.cos(0.42) for q in put) and len(put) < 14:
            i = len(put)
            put.append(d)
            a, b = W.tangent_pair(d)
            g = a * math.cos(1.7 * i) + b * math.sin(1.7 * i)
            if i % 2 == 0:
                trolley(w, d, g, W.TEAMS[i // 2 % 3], W.TEAMS[(i // 2 + 1) % 3])
            w.part = "waiting"
            c = d * (G0 - 2) - g * (104 if i % 2 == 0 else 0)
            person(w, c, d, g, 112, W.TEAMS[(i + 1) % 3], W.BLUE, 0.15, (1.25, 1.25) if i % 2 == 0 else (0.1, 2.6))
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 39))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            k = int(np.argmax(T @ d))
            far = math.acos(np.clip(T[k] @ d, -1, 1)) * G0
            star = R + 14 < far < R + 52
            w.part = "paving"
            w.plate(d * (G0 - 19), d, np.cross(A, o), (29, 6, math.tau * r / n * 0.95), W.TEAMS[k % 3] if star else W.BLUE)
            if far > 230 and (i + 5 * j) % 8 == 0 and all(d @ q < math.cos(0.22) for q in put):
                w.sow(d * (G0 - 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(N):
        drum(w, k)
        approach(w, k)
    street(w)
    land.first(w, "guest", "bar", "luggage", "wing", "wall", "trolley", "waiting", "rope", "pole", "awning", "roof", "carpet", "mat", "paving")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def from_(k, x, y, h, tx=0.0, th=120, fov=80):
    d, f, s = axes(k)
    return look(W.unit(d * math.cos(x / G0) + f * math.sin(x / G0)) * (G0 + h) + s * y, d * (G0 + th) + f * tx, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "front": from_(1, 430, 110, 190),
    "stuck": from_(3, 330, -150, 150, 40),
    "inside": from_(4, 104, 20, 96, -60, 110, 96),
    "above": from_(6, 260, 260, 520, 0, 120, 78),
    "side": from_(0, 60, 380, 170, 0, 130, 84),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Orbits", "cytoplasm": ("Ring", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Trumpet", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Calla", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Time", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Swallow", "Space", 4))]
HIVES = []
