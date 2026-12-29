"""Where a crest meets a crest it is twice as high, and where it meets a trough there is nothing at all.

Two stones go into the water. Each makes its rings, and the rings go straight through each other and out the other side and are none the worse. But while they
cross they add, and there are long curved lanes, spreading from between the two, where the water does not move. You could sit there in a paper boat.
"""
import math

import numpy as np

import land
import world as W

KEY = "ripples"
SEED = 1427
NAME = "Two Stones in a Pond"
DESCRIPTION = "Six round ponds hang tilted in the dark, and in each of them one stone or a few have just gone in. The rings pass through each other and add up, high where two crests meet and dead flat in the curved lanes between. Follow a flat lane out from the middle, or go up through the splash."
ORIGIN = {
    "maker": "two hearts beating in one skin, so that the skin is quiet in some places and wild in others",
    "today": "waves here all go the same way (Great Wave, Ripples)",
    "needs": "a place that is still because two things are happening there at once",
}
H = W.frame([0.49, 0.65, 0.58], [0.9, -0.2, -0.5])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
R0 = 290.0
# where the stones went in, how long the waves are, and whether they beat together (0) or by turns (pi)
PONDS = (
    (((-78, 0, 0.0), (78, 0, 0.0)), 96.0),
    (((-46, 0, 0.0), (46, 0, math.pi)), 88.0),
    (((0, 92, 0.0), (-80, -46, 0.0), (80, -46, 0.0)), 92.0),
    (((0, 0, 0.0),), 84.0),
    (((-110, 0, 0.0), (110, 0, 0.0)), 108.0),
    (((-60, -60, 0.0), (60, 60, math.pi), (-60, 60, math.pi), (60, -60, 0.0)), 98.0),
)


def place(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.4 + 1.3 * k
    x = a * math.cos(t) + b * math.sin(t)
    up = W.unit(d * (0.62 if k % 2 else 0.95) + np.cross(d, x) * 0.75)
    x = W.unit(x - up * (x @ up))
    return d * 790, np.array([x, np.cross(up, x), up])


def swell(k, u, v):
    """The height of the water, and how wild it is there whatever the moment (the size of the sum, not the sum)."""
    stones, L = PONDS[k]
    z = 0j
    for a, b, q in stones:
        r = math.hypot(u - a, v - b)
        z += complex(math.cos(math.tau * r / L + q), math.sin(math.tau * r / L + q)) / math.sqrt(1 + r / 85)
    return z.real, abs(z) / sum(1 / math.sqrt(1 + math.hypot(u - a, v - b) / 85) for a, b, _ in stones)


def pond(w, k):
    c, A = place(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    stones, _ = PONDS[k]
    high = 17.0 if len(stones) < 3 else 14.0
    P = lambda u, v: c + A[0] * u + A[1] * v + A[2] * high * swell(k, u, v)[0]
    step = 19.6                                                  # laid square, like weed on a net, so that all you see is the water
    m = int(R0 / step) + 1
    for i in range(-m, m + 1):
        for j in range(-m, m + 1):
            u, v = i * step, j * step
            if math.hypot(u, v) > R0 or any(math.hypot(u - a, v - b) < 17 for a, b, _ in stones):
                continue
            h, wild = swell(k, u, v)
            N = W.unit(np.cross(P(u + 3, v) - P(u - 3, v), P(u, v + 3) - P(u, v - 3)))
            still = wild < 0.26 and len(stones) > 1
            w.part = "still" if still else "crest" if h > 0.42 else "water"
            w.plate(P(u, v), N, W.unit(A[0] - N * (A[0] @ N)), (18, 7, 18), team[2] if still else team[0] if h > 0.42 else W.BLUE)
    w.part = "rim"
    m = int(math.tau * (R0 + 17) / 30)
    for i in range(m):
        e = math.tau * i / m
        o = A[0] * math.cos(e) + A[1] * math.sin(e)
        w.plate(c + o * (R0 + 19), o, np.cross(A[2], o), (52, 9, 27.5), team[1] if i % 8 < 4 else W.BLUE)
    for s, (a, b, q) in enumerate(stones):                       # the splash: a crown, a thread of water, and one drop that has got away
        m = c + A[0] * a + A[1] * b
        w.part = "splash"
        for i in range(9):
            e = math.tau * i / 9
            o = A[0] * math.cos(e) + A[1] * math.sin(e)
            for j in range(3):
                g = W.unit(A[2] + o * (0.15 + 0.32 * j))
                w.plate(m + o * (25 + 3.5 * j * (j + 1)) + A[2] * (26 + 21 * j), np.cross(g, np.cross(A[2], o)), g, (15 - 4 * j, 5, 20.5), team[1] if j < 2 else team[0])
            if i % 3 == s % 3:
                p = m + o * 62 + A[2] * (108 + 9 * math.sin(3 * i))
                w.plate(p, o, A[2], (9, 9, 9), team[0])
        top = 118 + 22 * math.sin(2.1 * s + k)
        for j in range(4):
            w.plate(m + A[2] * (12 + 25 * j), A[0], A[2], (11 - 2 * j, 11 - 2 * j, 23.5), W.BLUE if j % 2 else team[1])
        for i in range(14):
            q2 = W.fibonacci(14)[i]
            w.plate(m + A[2] * (top + 14) + q2 @ A * 15, q2 @ A, W.tangent_pair(W.unit(q2 @ A))[0], (9.5, 4, 9.5), team[1])


def boats(w):
    """In every flat lane, a paper boat."""
    for k, (stones, L) in enumerate(PONDS):
        if len(stones) < 2:
            continue
        c, A = place(k)
        team = W.TEAMS[(k + 1) % 3]
        best = []
        for i in range(900):
            r, e = R0 * 0.86 * math.sqrt((i + 0.5) / 900), i * 2.399963
            u, v = r * math.cos(e), r * math.sin(e)
            if min(math.hypot(u - a, v - b) for a, b, _ in stones) > 78 and swell(k, u, v)[1] < 0.16 and all(math.hypot(u - a, v - b) > 105 for a, b in best):
                best.append((u, v))
            if len(best) == 4:
                break
        for u, v in best:
            t = math.atan2(v, u)
            g = A[0] * math.cos(t) + A[1] * math.sin(t)
            s = np.cross(A[2], g)
            p = c + A[0] * u + A[1] * v + A[2] * 13
            w.part = "boat"
            for z in (1, -1):
                w.plate(p + s * z * 8, W.unit(s * z - A[2] * 0.6), g, (17, 3, 34), team)
                w.plate(p + g * z * 23 + A[2] * 8, W.unit(s), W.unit(g * z + A[2] * 0.8), (9, 11, 19), team)
            w.plate(p + A[2] * 20, s, A[2], (22, 4, 22), W.BLUE)
            w.plate(p + A[2] * 38, s, A[2], (11, 4, 13), W.BLUE)


def rain(w):
    """More on the way: drops in long falling lines, each with its tail."""
    rng = np.random.default_rng(SEED)
    for k in range(6):
        c, A = place(k)
        for i in range(8):
            e, r = math.tau * i / 8 + k, rng.uniform(90, 250)
            h = rng.uniform(120, 300)
            p = c + (A[0] * math.cos(e) + A[1] * math.sin(e)) * r + A[2] * h
            if not 520 < np.linalg.norm(p) < 1110:
                continue
            w.part = "rain"
            w.plate(p, A[0], A[2], (13, 13, 15), W.TEAMS[(k + i) % 3])
            w.plate(p + A[2] * 21, A[0], A[2], (7, 7, 22), W.TEAMS[(k + i) % 3])
            w.plate(p + A[2] * 46, A[0], A[2], (3.5, 3.5, 24), W.BLUE)


def ground(w):
    """The ball is a pond as well. Twelve things have fallen in it, and this is all of them at once."""
    S = [W.unit(H @ d) for d in W.fibonacci(12)]
    for i, d in enumerate(W.fibonacci(2350) @ H.T):
        z, best = 0j, S[int(np.argmax([s @ d for s in S]))]
        for s in S:
            q = math.acos(max(-1, min(1, s @ d))) * G0
            z += complex(math.cos(math.tau * q / 92), math.sin(math.tau * q / 92)) * math.exp(-q / 170)
        h = z.real
        t = np.cross(best, d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else W.tangent_pair(d)[0]
        w.part = "pond"
        w.plate(d * (G0 - 17 + 13 * max(-1, min(1.2, h))), d, t, (24.5, 6, 28), W.TEAMS[int(np.argmax([s @ d for s in S])) % 3] if h > 0.34 else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 - 4), d, W.WATER if (i // 41) % 3 else W.BED)


def build(w):
    for k in range(6):
        pond(w, k)
    boats(w)
    rain(w)
    ground(w)
    land.first(w, "boat", "splash", "rim", "crest", "still", "water", "rain", "pond")


def by(k, u, v, h, fov=82, look=(0, 0, 0)):
    c, A = place(k)
    return {"pos": (c + np.array([u, v, h]) @ A).tolist(), "target": (c + np.array(look, float) @ A).tolist(), "fov": fov, "up": A[2].tolist() if h < 200 else A[1].tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "two": by(0, 0, -90, 400),
    "lane": by(1, 40, 250, 62, 90, (0, 0, 20)),
    "three": by(2, 120, -290, 190),
    "one": by(3, 230, 60, 90, 90, (0, 0, 30)),
    "four": by(5, 50, 30, 390),
}
PARTS = {"nucleus": "Agate", "membrane": "Onlyashower", "cytoplasm": ("Minnow", "streams"), "sky": "Straightthrough"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Cattail", "element": "Mass", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 6), ("Ray", "Time", 5), ("Crane", "Mass", 4), ("Firefly", "Charge", 5))]
HIVES = []
