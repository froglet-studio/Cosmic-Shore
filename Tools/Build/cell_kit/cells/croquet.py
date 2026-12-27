"""It is a very gentle game. It is played on grass, in the afternoon, by people who are smiling.

What it is for is to hit somebody else's ball into the bushes.
"""
import math

import numpy as np

import land
import world as W

KEY = "croquet"
SEED = 1567
NAME = "Oh, Was That Yours"
DESCRIPTION = "A game of croquet goes right round the world, twenty tall hoops in a long spiral from one striped peg to the other. Four balls have left their tracks across the mown grass, squeezing through every hoop and jumping over each other, and giant mallets are caught in mid swing. Follow a track through all the hoops in order."
ORIGIN = {
    "maker": "a very polite war",
    "today": "games here are won by falling or breaking (Strike!, The Break)",
    "needs": "a string of gates that shows the way by itself",
}
H = W.frame([0.52, 0.65, 0.55], [0.83, -0.13, -0.54])
G0 = 456.0
A = H[:, 1]
TURNS = 2.75
N = 20


def course(u, r=G0, side=0.0):
    """The way round, from one peg to the other. u goes from 0 to 1."""
    lat = -1.22 + 2.44 * u
    e = math.tau * TURNS * (u + 0.10 * math.sin(math.tau * u) / math.tau)
    d = A * math.sin(lat) + (H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)) * math.cos(lat)
    if side:
        t = W.unit(course(u + 0.002) - course(u - 0.002))
        d = W.unit(d * r + np.cross(d, t) * side)
    return d * r


def _even():
    """Shares of the course that are the same walk apart."""
    q = np.linspace(0, 1, 900)
    P = np.array([course(u) for u in q])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return lambda x: float(np.interp(x * L[-1], L, q)), L[-1]


WALK, LONG = _even()
GATES = [WALK((i + 0.6) / (N + 0.2)) for i in range(N)]


def at(u):
    d = W.unit(course(u))
    t = course(min(1, u + 0.002)) - course(max(0, u - 0.002))
    t = W.unit(t - d * (t @ d))
    return d, t, np.cross(d, t)


def hoop(w, i):
    d, t, s = at(GATES[i])
    hue = W.TEAMS[i % 3]
    tall, half = 190 + 34 * (i % 3), 70.0
    w.part = "hoop"
    P = [d * (G0 - 14) + s * half + d * h for h in np.linspace(0, tall, 6)]
    P += [d * (G0 - 14 + tall) + s * half * math.cos(e) + d * half * 0.8 * math.sin(e) for e in np.linspace(0, math.pi, 12)[1:-1]]
    P += [d * (G0 - 14) - s * half + d * h for h in np.linspace(tall, 0, 6)]
    P = W.resample(np.array(P), 31)
    for j in range(len(P) - 1):
        g = W.unit(P[j + 1] - P[j])
        w.plate((P[j] + P[j + 1]) / 2, t, g, (17, 17, 30), hue if 4 < j < len(P) - 6 else W.BLUE)
    w.part = "number"                                            # as many pips on the top as it takes to count to it
    top = d * (G0 - 14 + tall + half * 0.8)
    for j in range(i % 5 + 1):
        w.plate(top + d * 23 + s * 22 * (j - (i % 5) / 2), t, d, (15, 9, 24), W.TEAMS[(i // 5 + 1) % 3])


def ball(w, c, up, t, R, hue, band):
    """Panels in courses, with a stripe."""
    f = W.unit(t - up * (t @ up))
    s = np.cross(up, f)
    w.part = "ball"
    for q in range(6):
        lat = -math.pi / 2 + math.pi * (q + 0.5) / 6
        r = R * math.cos(lat)
        n = max(5, round(math.tau * r / 27))
        for i in range(n):
            e = math.tau * (i + 0.5 * (q % 2)) / n
            o = up * math.sin(lat) + (f * math.cos(e) + s * math.sin(e)) * math.cos(lat)
            w.plate(c + o * R, o, W.unit(np.cross(up, o)), (math.pi * R / 6 * 0.90, 5, math.tau * r / n * 0.88), band if q in (2, 3) else hue)


def tracks(w):
    """Wide and wandering in the open, and all very close together at every hoop."""
    G = np.array(GATES)
    ends = []
    for b in range(4):
        side0 = 27.0 * (b - 1.5)
        last = (0.93, 0.74, 0.985, 0.60)[b]
        P = []
        for x in np.linspace(0.012, last, 700):
            u = WALK(x)
            near = np.min(np.abs(G - u)) * LONG / 1.0
            loose = min(1.0, near / 95) ** 2
            wander = 44 * math.sin(9.1 * x * 2 + 2.1 * b) + 30 * math.sin(41 * x + 1.4 * b)
            hop = max(0.0, math.sin(23 * x + 1.57 * b) - 0.80) / 0.20
            P.append(course(u, G0 + 34 + 9 * b + 190 * hop * loose, side0 * (1 + 0.5 * loose) + wander * loose))
        P = W.resample(np.array(P), 39)
        w.part = "track"
        for j in range(len(P) - 2):
            g = W.unit(P[j + 1] - P[j])
            m = (P[j] + P[j + 1]) / 2
            o = W.unit(m)
            w.plate(m, W.unit(o - g * (o @ g)), g, (13, 6, 37), (*W.TEAMS, W.BLUE)[b] if j % 4 else W.BLUE)
        ends.append((P[-1], W.unit(P[-1] - P[-2])))
    return ends


def mallet(w, foot, up, t, k, back, R=58):
    """Head, collar and shaft, and where it was a moment ago."""
    s = np.cross(up, t)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    grip = foot + up * 372
    for j, a in enumerate((back, back + 0.34, back + 0.62)):
        g = -up * math.cos(a) - t * math.sin(a)                  # down the shaft
        v = np.cross(s, g)                                       # along the head
        m = grip + g * 322
        if j:
            w.part = "ghost"
            for i in range(8):
                e = math.tau * i / 8
                o = g * math.cos(e) + s * math.sin(e)
                w.plate(m + v * 82 + o * 45, o, np.cross(v, o), (9, 5, 33), W.BLUE)
            continue
        w.part = "mallet"
        for i in range(8):
            e = math.tau * i / 8
            o = g * math.cos(e) + s * math.sin(e)
            for q in (-1, 0, 1):
                w.plate(m + v * 58 * q + o * 45, o, v, (34, 7, 55), hue if q else trim)
        for q in (1, -1):
            w.plate(m + v * 82 * q, v, g, (58, 6, 58), trim)
        for i in range(9):
            w.plate(m - g * (68 + 34 * i), s, g, (14 if i < 6 else 19, 14 if i < 6 else 19, 32), W.BLUE if i < 6 else trim)


def peg(w, d, k):
    a, b = W.tangent_pair(d)
    w.part = "peg"
    for j in range(9):
        r = 25 - 0.8 * j
        for i in range(6):
            e = math.tau * i / 6
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 + 6 + 36 * j) + o * r, o, d, (r * 1.05, 7, 34), (*W.TEAMS, W.BLUE)[j % 4])
    for i in range(6):
        e = math.tau * i / 6
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (G0 + 336) + o * 10, W.unit(d + o * 0.9), o, (17, 6, 24), W.TEAMS[k])


def parasol(w, d, k):
    """For whoever is not playing. It has two chairs and a jug."""
    a, b = W.tangent_pair(d)
    hue, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "parasol"
    for j in range(7):
        w.plate(d * (G0 + 8 + 33 * j), a, d, (10, 10, 31), W.BLUE)
    for q, (r, h, wide) in enumerate(((24, 250, 46), (68, 234, 48), (111, 206, 50))):
        for i in range(10):
            e = math.tau * i / 10
            o = a * math.cos(e) + b * math.sin(e)
            tilt = (0.25, 0.48, 0.72)[q]
            w.plate(d * (G0 + h) + o * r, W.unit(d + o * tilt), W.unit(o - d * tilt), (math.tau * r / 10 * 0.93, 6, wide * 0.97), hue if i % 2 else trim)
    for i in range(10):
        e = math.tau * i / 10
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (G0 + 176) + o * 134, o, d, (math.tau * 134 / 10 * 0.6, 5, 24), trim if i % 2 else hue)
    w.part = "chair"
    for q in (1, -1):
        c = d * (G0 - 4) + a * 66 * q
        w.plate(c + d * 27, d, a, (46, 7, 44), trim)
        w.plate(c + a * 27 * q + d * 56, W.unit(a - d * 0.25 * q), W.unit(d + a * 0.25 * q), (46, 7, 56), trim)
        for x in (1, -1):
            for y in (1, -1):
                w.plate(c + a * 17 * x + b * 17 * y + d * 11, a, d, (6, 6, 22), W.BLUE)


def ground(w):
    """Mown up and down, all the way round."""
    G = np.array([W.unit(course(WALK(x))) for x in np.linspace(0, 1, 420)])
    m = int(math.pi * G0 / 31)
    w.part = "lawn"
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 41))
        light = j % 4 < 2
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            w.plate(d * (G0 - (14 if light else 18)), d, np.cross(A, o), (28.5, 6, math.tau * r / n * 0.95), W.TEAMS[(j // 4) % 3] if light else W.BLUE)
            if (i + 5 * j) % 11 == 0 and math.acos(min(1, np.max(G @ d))) * G0 > 100:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for i in range(N):
        hoop(w, i)
    peg(w, A, 0)
    peg(w, -A, 1)
    for b, (p, g) in enumerate(tracks(w)):
        up = W.unit(p)
        t = W.unit(g - up * (g @ up))
        ball(w, up * (G0 + 40) + t * 52, up, t, 46, (*W.TEAMS, W.BLUE)[b], W.TEAMS[(b + 1) % 3] if b == 3 else W.BLUE)
    for k, i in enumerate((1, 5, 8, 12, 15)):                    # five shots about to be regretted
        d, t, s = at(WALK((i + 1.12) / (N + 0.2)))
        foot = d * (G0 + 8) + s * 6
        mallet(w, foot, d, t, k, 0.55 if k % 2 else 0.95)
        up = W.unit(foot + t * 80)
        ball(w, up * (G0 + 88) + t * 70, up, t, 40, W.TEAMS[(k + 2) % 3], W.BLUE)
    G = np.array([W.unit(course(WALK(x))) for x in np.linspace(0, 1, 420)])
    used = []
    for d in W.fibonacci(160) @ H.T:
        if math.acos(min(1, np.max(G @ d))) * G0 < 195 or any(d @ q > math.cos(0.85) for q in used) or len(used) >= 8:
            continue
        parasol(w, d, len(used))
        used.append(d)
    ground(w)
    land.first(w, "hoop", "number", "ball", "mallet", "peg", "parasol", "chair", "ghost", "track", "lawn")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def by(x, back, side, h, th=110, fov=86):
    d, t, s = at(WALK(x))
    return look(d * (G0 + h) - t * back + s * side, d * (G0 + th) + t * 40, fov, d)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "hoops": by(10.6 / 20.2, 330, 0, 150),
    "swing": by(9.3 / 20.2, 30, 400, 230, 190),
    "peg": by(0.99, 420, 60, 220, 150),
    "over": by(0.42, 260, 160, 520, 60, 92),
    "through": by(6.6 / 20.2, 210, -10, 120, 120, 98),
}
PARTS = {"nucleus": "Parasols", "membrane": "Dandelions", "cytoplasm": ("Playroom", "clumps"), "sky": "Longgrass"}
FLORA = [
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Swallow", "Space", 5), ("Firefly", "Charge", 4), ("Beetle", "Mass", 5))]
HIVES = []
