"""Two point one seconds. Four wheels off, four wheels on, and nobody spoke.

He spent eleven minutes this morning looking for his keys.
"""
import math

import numpy as np

import land
import world as W

KEY = "grandprix"
SEED = 1627
NAME = "Box, Box, Box"
DESCRIPTION = "One racing circuit loops right round the world, twice before it meets itself again and over three bridges on the way, with ten cars nose to tail on it. Stands full of people look down on the corners, a row of lights hangs over the start, and one car is up on jacks in the pit lane with its wheels off. Join in behind the leader and stay between the kerbs for a whole lap."
ORIGIN = {
    "maker": "people who were told to be home by six",
    "today": "traffic here goes round in rings and jams (Rush Hour, The Peloton)",
    "needs": "a road with a fast way round it",
}
H = W.frame([0.51, 0.66, 0.55], [0.84, -0.09, -0.54])
G0 = 456.0
BASE = 40.0


def spot(e):
    """The lap, as an angle from 0 to a whole turn. It goes twice round the world and so has to cross itself three times."""
    lat = 0.62 * math.cos(3 * e) + 0.10 * math.sin(9 * e) - 0.05 * math.cos(15 * e)
    lon = 2 * e + 0.10 * math.sin(6 * e) + 0.05 * math.sin(12 * e + 1)
    d = H @ np.array([math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)])
    return W.unit(d)


def _course():
    n = 1440
    E = np.linspace(0, math.tau, n + 1)
    D = np.array([spot(e) for e in E])
    X = D[:-1:6] @ D[:-1:6].T                                    # where does it come near itself
    m = len(X)
    lift = np.zeros(n + 1)
    for i in range(m // 2):
        for j in range(m // 2, m):
            if 12 < j - i < m - 12 and X[i, j] > math.cos(0.05):  # the second time round goes over the top
                z = np.abs((np.arange(n + 1) - 6 * j + n // 2) % n - n // 2)
                lift = np.maximum(lift, 150 * np.exp(-(z / 60.0) ** 2))
    hills = 16 * np.sin(4 * E + 1.0) + 9 * np.sin(10 * E)
    P = D * (G0 + BASE + 20 + hills + lift)[:, None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return P, L


LAP, LEN = _course()


def at(s, side=0.0, h=0.0):
    """A point on the lap at a distance from the line, with which way is on and which way is up. Corners are banked."""
    s = s % LEN[-1]
    f = lambda x: np.array([np.interp(x % LEN[-1], LEN, LAP[:, q]) for q in range(3)])
    p, a, b = f(s), f(s - 26), f(s + 26)
    g = W.unit(b - a)
    u = W.unit(p)
    u = W.unit(u - g * (u @ g))
    bend = W.unit(b - p) - W.unit(p - a)
    r = np.cross(u, g)
    u = W.unit(u + r * np.clip((bend @ r) * 0.9, -0.36, 0.36))
    r = np.cross(u, g)
    return p + r * side + u * h, g, u, r, bend @ r


def track(w):
    n = round(LEN[-1] / 35)
    step = LEN[-1] / n
    for i in range(n):
        p, g, u, r, bend = at(i * step)
        start = i < 1
        for z in (-1, 0, 1):
            w.part = "road"
            w.plate(p + r * 46 * z, u, g, (44.5, 7, step * 0.97), W.BLUE)
        w.part = "kerb"
        for z in (1, -1):
            w.plate(p + r * 78 * z + u * 3, u, g, (17, 9, step * 0.95), W.TEAMS[2] if i % 2 else W.BLUE)
        if start:
            for z in range(-6, 7):
                w.part = "line"
                for q in (0, 1):
                    if (z + q) % 2:
                        w.plate(p + r * 10 * z + g * (10 * q - 5) + u * 6, u, g, (9, 4, 9), W.TEAMS[1])
        if i % 5 == 0:                                           # whatever is holding it up
            w.part = "strut"
            d = W.unit(p)
            high = np.linalg.norm(p) - G0 - 6
            m = max(1, round(high / 35))
            for z in (1, -1):
                for q in range(m):
                    c = p + r * 62 * z - u * 8 - d * (q + 0.5) * high / m
                    w.plate(c, g, d, (12, 12, high / m * 0.95), W.TEAMS[1] if q % 2 else W.BLUE)
        if abs(bend) > 0.10 and i % 2 == 0:                      # tyres, in case
            w.part = "tyres"
            z = -1 if bend > 0 else 1
            for q in (0, 1):
                w.plate(p + r * 98 * z + u * (10 + 17 * q), r, g, (15, 14, step * 1.75), W.TEAMS[2] if q else W.BLUE)


def wheel(w, c, axle, R, wide, hue):
    a, b = W.tangent_pair(axle)
    for i in range(9):
        e = math.tau * i / 9
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * R, o, axle, (math.tau * R / 9 * 0.95, 6, wide), W.BLUE)
    for z in (1, -1):
        w.plate(c + axle * z * wide * 0.42, axle, a, (R * 0.95, 4, R * 0.95), hue)


def car(w, s, side, hue, trim, h=0.0, wheels=True, turn=0.0):
    c, g, u, r, _ = at(s, side, 5 + h)
    g = W.unit(g * math.cos(turn) + r * math.sin(turn))
    r = np.cross(u, g)
    Z = 1.45
    P = lambda x, y, z: c + (r * x + g * y + u * z) * Z
    plate = lambda p, n, v, size, team: w.plate(p, n, v, tuple(q * Z for q in size), team)
    w.part = "car"
    plate(P(0, 0, 15), u, g, (30, 15, 62), hue)
    for y, wide, z in ((47, 20, 14), (72, 13, 12)):
        plate(P(0, y, z), u, g, (wide, 12 - 0.03 * y, 27), hue)
    plate(P(0, 91, 8), u, r, (17, 5, 62), trim)
    for x in (1, -1):
        plate(P(33 * x, 91, 13), r, g, (13, 4, 19), trim)
        plate(P(24 * x, -8, 12), u, g, (17, 13, 47), trim)
        plate(P(27 * x, -71, 33), r, g, (30, 4, 24), trim)
    plate(P(0, -40, 23), u, g, (17, 20, 26), hue)
    plate(P(0, -71, 45), W.unit(u + g * 0.25), r, (21, 5, 51), hue)
    plate(P(0, 2, 32), u, g, (12, 17, 13), trim)
    if wheels:
        w.part = "wheel"
        for x, y, R, wide in ((37, 55, 15, 17), (-37, 55, 15, 17), (38, -50, 17, 22), (-38, -50, 17, 22)):
            wheel(w, P(x, y, R - 1), r, R * Z, wide * Z, trim)
    return P, g, u, r


def cars(w):
    """In the order that they are in at the moment."""
    s = 0.60 * LEN[-1]
    for k in range(10):
        side = 30 * math.sin(1.9 * k + 0.4)
        car(w, s, side, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], turn=0.06 * math.sin(3 * k))
        w.part = "streak"                                        # and where each of them has just been
        for q in range(4):
            p, g, u, r, _ = at(s - 160 - 34 * q, side * (1 - 0.12 * q), 15)
            for z in (1, -1):
                w.plate(p + r * 44 * z, u, g, (7 - q, 3, 26), W.TEAMS[k % 3])
        s -= (265, 310, 560, 275, 900, 290, 460, 1300, 280, 500)[k]


def pits(w):
    """A lane off to one side, a roof, eleven people and a clock."""
    s0 = 90.0
    out = 1 if at(300)[3] @ H[:, 1] > 0 else -1
    for i in range(13):
        p, g, u, r, _ = at(s0 + 35 * i, 150 * out)
        r = -r * out
        w.part = "road"
        w.plate(p, u, g, (90, 7, 34), W.BLUE)
        w.part = "garage"
        w.plate(p - r * 80 + u * 42, r, g, (82, 8, 34), W.TEAMS[(i // 4) % 3] if i % 4 else W.BLUE)
        w.plate(p - r * 58 + u * 90, W.unit(u + r * 0.2), g, (54, 7, 34), W.TEAMS[(i // 4) % 3])
    s = s0 + 6 * 35
    P, g, u, r = car(w, s, 150 * out, W.TEAMS[1], W.TEAMS[0], 13, False)
    w.part = "crew"
    for i, (x, y) in enumerate(((52, 58), (-50, 58), (54, -48), (-50, -48), (62, 22), (0, 124), (0, -106))):
        c = P(x, y, -8)
        w.plate(c + u * 22, g, u, (15, 11, 27), W.TEAMS[2])
        w.plate(c + u * 43, g, u, (12, 12, 13), W.TEAMS[1])
        if i < 4:
            w.part = "wheel"
            wheel(w, c + u * 14 + r * (20 if x > 0 else -20) * 0.2 + g * (30 if y > 0 else -30), r, 21, 23, W.TEAMS[0])
            w.part = "crew"
    p, g, u, r, _ = at(0)                                        # five lights, and then none
    w.part = "gantry"
    Q = [p + r * 104 + u * h for h in (6, 40, 75, 112)] + [p + r * x + u * 128 for x in (72, 36, 0, -36, -72)] + [p - r * 104 + u * h for h in (112, 75, 40, 6)]
    Q = W.resample(np.array(Q), 32)
    for j in range(len(Q) - 1):
        v = W.unit(Q[j + 1] - Q[j])
        w.plate((Q[j] + Q[j + 1]) / 2, g, v, (20, 13, 30), W.TEAMS[0])
    for i in range(5):
        for h in (0, 1):
            w.plate(p + r * 24 * (i - 2) + u * (102 - 18 * h) - g * 11, g, u, (15, 7, 15), W.TEAMS[2])


def stands(w):
    """Everybody has brought a hat."""
    rng = np.random.default_rng(SEED)
    S = np.linspace(0, LEN[-1], 200, endpoint=False)
    M = np.array([W.unit(at(s)[0]) for s in S])
    done = []
    for i in np.argsort([-abs(at(s)[4]) for s in S]):
        p, g, u, r, bend = at(S[i])
        z = -1 if bend > 0 else 1
        d = W.unit(p + r * z * 215)
        if np.max(M @ d) > math.cos(0.27) or len(done) >= 4 or any(d @ q > math.cos(0.7) for q in done) or S[i] < 700:
            continue
        done.append(d)
        k = len(done)
        f = W.unit(p - d * (p @ d))
        s = np.cross(d, f)
        for row in range(5):
            for x in range(-3, 4):
                a = 0.115 * x
                o = f * math.cos(a) + s * math.sin(a)
                c = d * (G0 + 14 + 30 * row) - f * 330 + (f * math.cos(a) + s * math.sin(a)) * (330 - 28 * row)
                w.part = "stand"
                w.plate(c, d, np.cross(d, o), (28, 6, 35), W.TEAMS[k % 3])
                w.plate(c - o * 15 + d * 14, o, np.cross(d, o), (17, 5, 35), W.BLUE)
                w.part = "crowd"
                for q in (-1, 1):
                    if rng.uniform() < 0.86:
                        m = c + np.cross(d, o) * 9.5 * q + d * 17
                        w.plate(m, o, d, (12, 10, 21), W.TEAMS[(k + 1) % 3] if (x + row) % 2 else W.BLUE)
        w.part = "flag"
        for x in (-3.6, 3.6):
            a = 0.115 * x
            c = d * (G0 + 130) - f * 330 + (f * math.cos(a) + s * math.sin(a)) * 210
            for h in range(4):
                w.plate(c + d * 33 * h, f, d, (7, 7, 31), W.BLUE)
            for h in range(2):
                for q in range(3):
                    w.plate(c + d * (72 + 24 * h) + s * (17 + 25 * q) + f * 4 * math.sin(2 * q), f, s, (22.5, 4, 23.5), W.TEAMS[(k + 1) % 3] if (h + q) % 2 else W.BLUE)


def ground(w):
    M = np.array([W.unit(at(s)[0]) for s in np.linspace(0, LEN[-1], 420, endpoint=False)])
    A = H[:, 1]
    m = 46
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 40))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            far = math.acos(min(1, np.max(M @ d))) * G0
            mown = (j // 3) % 2 and far > 80
            w.part = "grass"
            w.plate(d * (G0 - (14 if mown else 19)), d, np.cross(A, o), (28.5, 6, math.tau * r / n * 0.95), W.TEAMS[0] if mown and j % 3 == 1 else W.BLUE)
            if far > 120 and (i + 5 * j) % 9 == 0:
                w.sow(d * (G0 - 10), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    cars(w)
    pits(w)
    track(w)
    stands(w)
    ground(w)
    land.first(w, "car", "wheel", "crew", "gantry", "line", "road", "kerb", "crowd", "stand", "garage", "tyres", "strut", "flag", "streak", "grass")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def chase(s, back, h, side=0.0, th=20, fov=90):
    p, g, u, r, _ = at(s - back, side, h)
    return look(p, at(s, 0, th)[0], fov, u)


_lead = 0.60 * LEN[-1]
SHOTS = {
    "whole": {"azimuth": 205, "elevation": 34, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "chase": chase(_lead - 590, 250, 80, 14),
    "leader": look(at(_lead + 215, 165, 190)[0], at(_lead - 40, 10, 15)[0], 66),
    "start": chase(20, 230, 74, -20, 60),
    "pits": look(at(300, 0, 170)[0], at(300, 150 * (1 if at(300)[3] @ H[:, 1] > 0 else -1), 20)[0], 86),
    "over": look(W.unit(LAP[960]) * 880 + H[:, 1] * 160, W.unit(LAP[960]) * 560, 90),
}
PARTS = {"nucleus": "Meander", "membrane": "Compasses", "cytoplasm": ("Prizegiving", "streams"), "sky": "Leavingtown"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Barley", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Swallow", "Space", 5), ("Dragonfly", "Charge", 4), ("Ram", "Mass", 4))]
HIVES = []
