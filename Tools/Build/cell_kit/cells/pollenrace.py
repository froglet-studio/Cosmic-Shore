"""What happens after the bee has gone. Seven grains of pollen have landed on one flower, and each has put out a tube.

The tubes grow down through the flower towards the one seed waiting in the middle, all winding the same way round it. One has arrived. The
others are wherever they were when it did. A tube is hollow, and it walls itself off behind as it goes: pale rings, closer together near the tip.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "pollenrace"
SEED = 769
NAME = "First One In"
DESCRIPTION = "Seven grains of pollen have landed, and each has sent a tube down to the one seed waiting in the middle. Dive into a spiked grain and race down its tube. Only one of the seven goes all the way in."
ORIGIN = {
    "maker": "a plant whose seed waits in the middle of the cell and lets the quickest reach it",
    "today": "a plant here makes its young from its own growth alone; no two plants ever meet",
    "needs": "a plant that grows towards another of its kind, and seeds only when the two touch",
}
TUBE, FLESH, GRAIN = W.TEAMS
F = W.frame([0.28, 0.30, 0.91], [0.90, -0.42, -0.14])
RUN = (0.80, 1.00, 0.56, 0.88, 0.68, 0.93, 0.74)                 # how far each has got
N = len(RUN)
RAD = 60.0


def go(p):
    return F @ np.asarray(p, float)


def ball(r, th, az):
    return np.array([r * math.sin(th) * math.cos(az), r * math.sin(th) * math.sin(az), r * math.cos(th)])


def way(k, u):
    """Where tube k is when it has done u of the course."""
    az = math.tau * k / N + 3.0 * u + 0.10 * math.sin(7 * u + 2.1 * k)
    th = 0.66 + 0.90 * u ** 0.8 + 0.05 * math.sin(9 * u + k)
    r = 985 - 505 * u ** 1.15 + 26 * math.sin(8 * u + 1.3 * k)
    return ball(r, th, az)


def line(k):
    P = W.resample(np.array([way(k, u) for u in np.linspace(0, RUN[k], 260)]), 33)
    if RUN[k] == 1:                                              # the winner turns in at the end and goes down to the seed
        d = W.unit(P[-1])
        P = np.vstack([P, [P[-1] - d * 10 + W.unit(P[-1] - P[-2]) * 26]])
    return P


def tube(w, k):
    P = line(k)
    n = len(P)
    ref = np.array([0.3, 0.2, 0.93])
    since = 0
    for i in range(2, n - 1):
        t = W.unit(P[i + 1] - P[i - 1])
        o = W.unit(ref - t * (ref @ t))
        ref = o
        s = np.cross(t, o)
        left = n - 2 - i
        r = RAD if RUN[k] == 1 or left > 3 else RAD * (1.10, 1.06, 0.92, 0.72)[3 - left] if left > 0 else RAD * 0.66
        step = np.linalg.norm(P[i + 1] - P[i - 1]) / 2
        gap = 3 + int(9 * left / n)
        since += 1
        w.part = "tube"
        m = 10
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            v = o * math.cos(a) + s * math.sin(a)
            if (i // 5) % 3 == 1 and v @ W.unit(P[i]) > 0.45:    # long windows on the side away from the seed
                continue
            w.plate(go(P[i] + v * r), go(v), go(t), (math.tau * r / m * 0.90, 6, step * 0.90), TUBE)
        if since >= gap and left > 3:
            since = 0
            w.part = "wall"
            for j in range(12):
                a = math.tau * j / 12
                v = o * math.cos(a) + s * math.sin(a)
                w.plate(go(P[i] + v * (r + 14) + t * step / 2), go(v), go(np.cross(t, v)), (16, 13, math.tau * (r + 8) / 12 * 0.93), W.BLUE)
            if i % 2:
                w.sow(go(P[i] + s * (r + 22) + t * step / 2), go(s), W.CLIMB)
        if i == n // 2:
            w.sow(go(P[i] + o * (r + 6)), go(o), W.LEDGE)
        if RUN[k] < 1 and left in (7, 10):                       # the two riders behind the tip, thin as needles, with room to pass
            w.part = "rider"
            for q in range(5):
                h = (q - 2) * 15
                wide = 17 * math.cos(q - 2) ** 0.5 if abs(q - 2) < 2 else 7
                c = P[i] + s * (24 if left == 7 else -24) + t * h
                w.plate(go(c), go(o), go(t), (wide, wide * 0.7, 13), GRAIN)
    if RUN[k] == 1:                                              # where it goes in: a burst collar of pale rays
        c, t = P[-2], W.unit(P[-1] - P[-3])
        o = W.unit(ref - t * (ref @ t))
        s = np.cross(t, o)
        w.part = "burst"
        for j in range(16):
            a = math.tau * j / 16
            v = o * math.cos(a) + s * math.sin(a)
            w.rod([go(c + t * 34 + v * (RAD + 14 + 88 * q) + W.unit(c) * 46 * q * q) for q in np.linspace(0, 1, 5)], 15, 8, 30, W.BLUE if j % 2 else TUBE, taper=lambda q: 1.2 - 0.7 * q)


def grain(w, c, R, doors):
    """A ball in courses of tiles, every other tile of every other course carrying a spike, with a round door at each end that is open."""
    ax = W.unit(doors[0]) if len(doors) else W.unit(c)
    x, y = W.tangent_pair(ax)
    lap = 40 if R > 80 else 32
    rows = round(math.pi * R / lap)
    for q in range(rows):
        th = math.pi * (q + 0.5) / rows
        m = max(3, round(math.tau * R * math.sin(th) / lap))
        for j in range(m):
            a = math.tau * (j + 0.5 * (q % 2)) / m
            v = x * math.cos(a) + y * math.sin(a)
            g = ax * math.cos(th) + v * math.sin(th)
            if any(g @ d > math.cos(min(1.2, 76 / R)) for d in doors):
                continue
            e = v * math.cos(th) - ax * math.sin(th)
            w.part = "grain"
            w.plate(go(c + g * R), go(g), go(e), (math.tau * R * math.sin(th) / m * 0.86, 9, lap * 0.86), GRAIN)
            if (j + q) % 2 == 0 and not any(g @ d > math.cos(min(1.3, 98 / R)) for d in doors):
                w.part = "spike"
                w.plate(go(c + g * (R + 18)), go(e), go(g), (19, 19, 25), GRAIN)
                w.plate(go(c + g * (R + 45)), go(e), go(g), (10, 10, 26), W.BLUE)
    w.part = "rim"
    for d in doors:
        x, y = W.tangent_pair(d)
        q = min(1.2, 72 / R)
        for j in range(13):
            a = math.tau * j / 13
            v = x * math.cos(a) + y * math.sin(a)
            w.plate(go(c + (d * math.cos(q) + v * math.sin(q)) * (R + 6)), go(d), go(np.cross(d, v)), (15, 17, math.tau * R * math.sin(q) / 13 * 0.92), W.BLUE)


def petals(w):
    """Eleven petals spread under the seed, each a dished leaf of tiles on a pale rib with a slot open on either side of it."""
    for k in range(11):
        a = math.tau * k / 11
        long = 1.0 if k % 2 else 0.86
        o = np.array([math.cos(a), math.sin(a), 0.0])
        s = np.array([-math.sin(a), math.cos(a), 0.0])
        rib = lambda u: o * (505 + 590 * long * u) + np.array([0, 0, -300 - 95 * math.sin(math.pi * u * 0.8) + 205 * u ** 3])
        n = 15
        for i in range(n):
            u = (i + 0.5) / n
            p, t = rib(u), W.unit(rib(u + 0.02) - rib(u - 0.02))
            up = np.cross(t, s) * (1 if np.cross(t, s)[2] > 0 else -1)
            half = 128 * math.sin(math.pi * (0.16 + 0.84 * u)) ** 0.7
            step = 590 * long / n * 1.03
            w.part = "rib"
            w.plate(go(p), go(up), go(t), (17, 15, step * 0.93), W.BLUE)
            for q in (-1, 1):
                if half < 26:
                    continue
                m = 2 if half > 78 else 1
                for j in range(m):
                    wide = (half - 14) / m
                    x = 18 + wide * (j + 0.5)
                    if m == 2 and j == 0 and i % 5 == 2:
                        continue
                    c = p + s * q * x + up * 0.0021 * x * x
                    w.part = "petal"
                    w.plate(go(c), go(up - s * q * 0.0042 * x), go(t + s * q * 0.10), (wide * 0.93, 9, step * 0.90), FLESH)
        c = rib(0.55)
        w.sow(go(c + np.array([0, 0, 14.0])), go([0, 0, 1]), W.WATER if k % 2 else W.BED)


def seed(w):
    """The cup the seed sits in: two coats, one inside the other, on a fluted stalk that runs down to the wall."""
    for lay, (r, top, dom) in enumerate(((452, 1.98, GRAIN), (545, 2.14, FLESH))):
        rows = 7 - lay
        for q in range(rows):
            th = top + (math.pi - 0.30 - top) * (q + 0.5) / rows
            m = max(8, round(math.tau * r * math.sin(th) / 66))
            for j in range(m):
                az = math.tau * (j + 0.5 * (q % 2)) / m
                if lay and (j // 3 + q) % 5 == 0:
                    continue
                p = ball(1, th, az)
                e = ball(1, th + math.pi / 2, az)
                w.part = "coat"
                w.plate(go(p * r), go(p), go(e), (math.tau * r * math.sin(th) / m * 0.93, 10, r * (math.pi - 0.30 - top) / rows * 0.92), dom)
        m = round(math.tau * r * math.sin(top) / 54)
        w.part = "lip"
        for j in range(m):
            az = math.tau * j / m
            p = ball(1, top - 0.045, az)
            w.plate(go(p * (r + 4)), go(p), go(np.array([-math.sin(az), math.cos(az), 0])), (24, 19, math.tau * r * math.sin(top) / m * 0.93), W.BLUE)
            if lay and j % 9 == 0:
                w.sow(go(p * (r + 20)), go(p), W.BED)
    w.part = "stalk"
    for j in range(16):
        a = math.tau * j / 16
        pts = [np.array([(118 + 120 * u ** 3 + 60 * (1 - u) ** 4) * math.cos(a + 0.7 * u), (118 + 120 * u ** 3 + 60 * (1 - u) ** 4) * math.sin(a + 0.7 * u), -560 - 545 * u]) for u in np.linspace(0, 1, 15)]
        w.rod([go(p) for p in pts], 34, 11, 40, FLESH if j % 4 else W.BLUE, normal=None)


def build(w):
    for k in range(N):
        tube(w, k)
        P = line(k)
        out = W.unit(P[2] - P[0])
        c = P[0] - out * 62
        grain(w, c, 100, [out, W.unit(W.unit(c) - out * 0.55)])
    rng = np.random.default_rng(SEED + 5)
    made = [line(k)[0] for k in range(N)]
    lanes = np.vstack([line(k) for k in range(N)])
    for _ in range(900):                                         # and some that landed and never woke
        if len(made) == N + 9:
            break
        c = ball(rng.uniform(880, 1060), rng.uniform(0.0, 1.5), rng.uniform(0, math.tau))
        if min(np.linalg.norm(c - m) for m in made) < 290 or np.linalg.norm(lanes - c, axis=1).min() < 190:
            continue
        made.append(c)
        grain(w, c, 58, [])
    seed(w)
    petals(w)
    land.first(w, "burst", "wall", "rim", "grain", "spike", "lip")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


_P = line(1)
_Q = line(5)
SHOTS = {
    "whole": eye((620, -970, 330), (0, 0, 60), 104),
    "grain": eye(_Q[0] * 1.02 + np.cross(W.unit(_Q[0]), W.unit(_Q[4] - _Q[0])) * 330, _Q[3], 88),
    "tube": eye(_Q[7], _Q[14], 100, _Q[7]),
    "winner": eye(_P[-1] * 1.62 + np.array([0, 0, 170]), _P[-3], 90),
    "cup": eye((640, -560, -640), (0, 0, -330), 94),
}
PARTS = {"nucleus": "Bud", "membrane": "Veins", "cytoplasm": ("Spore", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.3},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Glasscud", "Time"), ("Spore", "Mass"), ("Wisp", "Space"), ("Isopod", "Charge"), ("Plume", "Time"))]
HIVES = []
