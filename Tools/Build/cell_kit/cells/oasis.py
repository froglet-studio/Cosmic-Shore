"""The caravan at rest: four oases in a sea of sand, each a round pool under great striped tents, with a walled inn at two of them.

The sand is long crests laid across one wind and broken wherever there is water. A tent is a sheet hung between a tall king pole and a ring
of short ones, so it sags the way cloth does, and its skirts are up on every side.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "oasis"
SEED = 563
NAME = "The Caravan Rests"
DESCRIPTION = "Four pools lie in a sea of sand, and the caravan has put up its tents beside them. Skim the crests, dive under a striped roof and out the far side, and circle the inn where the wells are."
ORIGIN = {
    "maker": "travellers that carry their shelter with them, and only stop where the ground is wet",
    "today": "creatures live where they were set down, and no herd travels (ECOSYSTEM 41.3.3)",
    "needs": "places far enough apart to be worth going between, and a reason to move on",
}
F = W.frame([0.24, 0.90, 0.36], [0.95, -0.14, -0.28])
POOLS = [F @ W.unit(v) for v in ((1, 1, 1), (-1, -1, 1), (-1, 1, -1), (1, -1, -1))]
GOLDEN = math.pi * (3 - math.sqrt(5))


def beside(k, e, far):
    """A place a way off from a pool, in a direction."""
    a, b = W.tangent_pair(POOLS[k])
    g = far / 460
    return W.unit(POOLS[k] * math.cos(g) + (a * math.cos(e) + b * math.sin(e)) * math.sin(g))


# what has been put up: (place, clear ground round it); at each pool a great tent, a small one and an inn or a third tent
PITCH = [[(beside(k, 0.8 * k, 330), 200), (beside(k, 0.8 * k + 2.2, 262), 130), (beside(k, 0.8 * k + 4.1, 330), 195)] for k in range(4)]
CLEAR = [(d, 165 / 460) for d in POOLS] + [(d, r / 460) for row in PITCH for d, r in row]


def lifted(p):
    """The sand at a place: which crest it is on, how far through it, and how high."""
    lat = math.asin(np.clip(p @ F[:, 1], -1, 1))
    lon = math.atan2(p @ F[:, 2], p @ F[:, 0])
    u = (13.5 * lat + 1.5 * math.sin(2 * lon + 0.6) + 0.8 * math.sin(5 * lon) + 0.35 * math.sin(9 * lon + 2)) / math.tau * 1.15
    f = u % 1
    g = min(math.acos(np.clip(q @ p, -1, 1)) - r for q, r in CLEAR)
    calm = np.clip(g / 0.16, 0, 1)
    big = 1 + 0.35 * math.sin(3 * lon + 2 * lat)
    return int(math.floor(u)), f, 128 * big * calm * (f / 0.70 if f < 0.70 else (1 - f) / 0.30), calm


def sand(w):
    w.part = "dune"
    ax = F[:, 1]
    rows = 54
    for q in range(rows):
        l = -math.pi / 2 + math.pi * (q + 0.5) / rows
        m = max(4, round(math.cos(l) * 58))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            p = (F[:, 0] * math.cos(e) + F[:, 2] * math.sin(e)) * math.cos(l) + ax * math.sin(l)
            n, f, h, calm = lifted(p)
            if any(math.acos(np.clip(c @ p, -1, 1)) < g - 0.02 for c, g in CLEAR):
                continue
            north = W.unit(ax - p * (ax @ p))
            east = np.cross(north, p)

            def at(da, db):
                r = W.unit(p + north * da + east * db)
                return r * (458 + lifted(r)[2])
            a, b, c, d = at(0.027, 0), at(-0.027, 0), at(0, 0.05), at(0, -0.05)
            ln, up = c - d, a - b
            if np.linalg.norm(up) > 60:                          # it straddles a crest: lay it along the top
                up = north * 24
            nn = np.cross(ln, up)
            nn = nn if nn @ p > 0 else -nn
            slip = f > 0.70 and calm > 0.4
            w.plate(p * (458 + h), nn, ln, (min(27, np.linalg.norm(up)) * 0.95, 6, min(50, np.linalg.norm(ln)) * 0.95), W.BLUE if slip else W.TEAMS[2])


def pool(w, k):
    d = POOLS[k]
    a, b = W.tangent_pair(d)
    w.part = "pool"
    for q, r in enumerate((22, 48, 74, 98)):
        m = max(6, round(math.tau * r / 34))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            v = a * math.cos(e) + b * math.sin(e)
            c = W.unit(d * 456 + v * r * (1 + 0.10 * math.sin(3 * e + k)))
            w.plate(c * (456 + 2 * math.cos(2 * q)), W.unit(c + v * 0.18 * math.sin(2 * q + 1)), np.cross(c, v), (20, 5, math.tau * r / m * 0.92), W.TEAMS[0] if q % 2 else W.BLUE)
    w.part = "bank"
    for i in range(26):
        e = math.tau * i / 26
        v = a * math.cos(e) + b * math.sin(e)
        c = W.unit(d * 456 + v * 121 * (1 + 0.10 * math.sin(3 * e + k)))
        w.plate(c * 462, W.unit(c - v * 0.5), np.cross(c, v), (21, 9, 28), W.TEAMS[1])
    for i in range(7):
        e = GOLDEN * i + k
        c = W.unit(d * 456 + (a * math.cos(e) + b * math.sin(e)) * (134 + 7 * (i % 3)))
        w.sow(c * 462, c, (W.BED, W.WATER, W.BED)[i % 3])


def tent(w, c, a, R, H, team, trim, m=10):
    """King pole, ring of poles, sagging roof in stripes, a valance, guy ropes."""
    d = W.unit(c)
    a = W.unit(a - d * (a @ d))
    b = np.cross(d, a)
    prof = [(0.05, 1.0), (0.24, 0.70), (0.50, 0.50), (0.78, 0.41), (1.0, 0.36)]
    w.part = "roof"
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(2 * m):
            e = math.tau * (i + 0.5) / (2 * m)
            if r0 < 0.1 and i % 2:
                continue
            mm = m if r0 < 0.1 else 2 * m
            if r0 < 0.1:
                e = math.tau * (i / 2 + 0.5) / m
            v = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = v * (r1 - r0) * R + d * (h1 - h0) * H
            stripe = int(e / math.tau * m) % 2
            w.plate(c + v * (r0 + r1) / 2 * R + d * (h0 + h1) / 2 * H, np.cross(t, go), go, ((r0 + r1) * R * math.tan(math.pi / mm) * 0.94, 6, np.linalg.norm(go) * 0.95), team if stripe else trim)
    w.part = "valance"
    for i in range(2 * m):
        e = math.tau * (i + 0.5) / (2 * m)
        v = a * math.cos(e) + b * math.sin(e)
        w.plate(c + v * R * 1.02 + d * (H * 0.36 - 13), v, d, (2 * R * math.tan(math.pi / (2 * m)) * 0.86, 5, 21), trim if i % 2 else team)
    w.part = "pole"
    w.rod([c, c + d * (H + 30)], 9, 9, 42, W.BLUE)
    for q in range(3):
        w.plate(c + d * (H + 22 - 2 * q) + a * (12 + 14 * q), b, a, (20 - 5 * q, 4, 13), team)
    for i in range(m):
        e = math.tau * i / m
        v = a * math.cos(e) + b * math.sin(e)
        w.plate(c + v * R + d * H * 0.17, v, d, (7, 7, H * 0.34), W.BLUE)
        w.part = "rope"
        p0, p1 = c + v * R * 1.04 + d * H * 0.34, c + v * (R + H * 0.40) + d * 2
        w.plate((p0 + p1) / 2, np.cross(p1 - p0, b * math.cos(e) - a * math.sin(e)), p1 - p0, (4, 4, np.linalg.norm(p1 - p0) * 0.92), W.BLUE)
        w.part = "pole"
    w.part = "carpet"
    for q, r in enumerate((0.30, 0.62)):
        n = 8 + 6 * q
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            v = a * math.cos(e) + b * math.sin(e)
            w.plate(c + v * R * r + d * 3, d, np.cross(d, v), (R * 0.26, 5, math.tau * R * r / n * 0.88), trim if (i + q) % 2 else team)


def camp(w, k):
    for i, (d, _r) in enumerate(PITCH[k]):
        if i == 2 and k % 2 == 0:
            inn(w, d, k)
            continue
        R, H = ((168, 350), (104, 215), (140, 285))[i]
        tent(w, d * 463, W.tangent_pair(d)[0], R, H, W.TEAMS[(k + i) % 2], W.BLUE if i == 1 else W.TEAMS[(k + i + 1) % 2], (14, 10, 12)[i])
        w.sow(d * (463 + H + 40), d, W.BASKET)


def inn(w, d, k):
    """A caravanserai: a square court with arches all round, a tower at each corner and one great gate."""
    a, b = W.tangent_pair(d)
    A, B = W.TEAMS[1], W.BLUE
    o = d * 464
    S = 138
    for s in range(4):
        e = math.pi / 2 * s
        v, t = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
        w.part = "arcade"
        for i in range(4):
            if s == 0 and i in (1, 2):
                continue
            c = o + v * S + t * (i - 1.5) * 62
            for g in (-1, 1):
                w.plate(c + t * g * 24 + d * 32, v, d, (13, 14, 60), A)
            for j in range(4):
                y = math.pi * (j + 0.5) / 4
                r = t * math.cos(y) + d * math.sin(y)
                w.plate(c + d * 62 + r * 24, r, t * math.sin(y) - d * math.cos(y), (14, 10, 19), B)
            w.plate(c + d * 102, v, t, (26, 12, 60), A)
            w.plate(c + d * 124, v, d, (28, 9, 16), A)
        if s == 0:                                               # the gate, twice as high
            for g in (-1, 1):
                w.plate(o + v * S + t * g * 40 + d * 60, v, d, (22, 20, 116), B)
            for j in range(6):
                y = math.pi * (j + 0.5) / 6
                r = t * math.cos(y) + d * math.sin(y)
                w.plate(o + v * S + d * 112 + r * 40, r, t * math.sin(y) - d * math.cos(y), (22, 13, 21), B)
            w.plate(o + v * S + d * 172, v, t, (24, 16, 108), A)
        w.part = "tower"
        c = o + (v + t) * S
        for q in range(4):
            for i in range(8):
                y = math.tau * (i + 0.5) / 8
                r = a * math.cos(y) + b * math.sin(y)
                if (i + 3 * q) % 9 == 0:
                    continue
                w.plate(c + d * (22 + 42 * q) + r * 23, r, d, (18, 7, 40), A if q % 2 else B)
        for q, (h, R) in enumerate(((180, 24), (200, 19), (214, 9))):
            for i in range(8 if q < 2 else 5):
                y = math.tau * (i + 0.5) / (8 if q < 2 else 5)
                r = a * math.cos(y) + b * math.sin(y)
                w.plate(c + d * h + r * R, W.unit(r + d * (0.25, 0.9, 2.2)[q]), np.cross(d, r), (20, 6, R * 0.74 if q < 2 else 11), W.TEAMS[0])
    w.part = "well"
    for q in range(2):
        for i in range(8):
            y = math.tau * (i + 0.5 * q) / 8
            r = a * math.cos(y) + b * math.sin(y)
            w.plate(o + d * (8 + 15 * q) + r * 24, r, np.cross(d, r), (13, 8, 18), W.BLUE)
    for g in (-1, 1):
        w.plate(o + a * g * 26 + d * 52, b, d, (7, 7, 60), A)
    w.plate(o + d * 84, d, a, (8, 8, 64), A)
    w.sow(o + a * 40 + d * 4, d, W.LEDGE)
    w.sow(o - b * (S + 14) + d * 60, -b, W.CLIMB)
    w.sow(o + b * (S + 14) + d * 60, b, W.CLIMB)


def loads(w):
    """The way between: a string of standing stones over the crests from pool to pool, each with a mark on it."""
    room = detail.Room(w)
    S = np.array(POOLS)
    w.part = "stone"
    for k in range(4):
        for q in range(k + 1, 4):
            g = math.acos(S[k] @ S[q])
            side = W.unit(np.cross(S[k], S[q]))
            for i in range(3, round(g * 460 / 62) - 2):
                f = i * 62 / 460 / g
                d = W.unit((S[k] * math.sin((1 - f) * g) + S[q] * math.sin(f * g)) / math.sin(g) + side * 0.05 * (1 if i % 2 else -1))
                h = lifted(d)[2]
                c = d * (458 + h + 34)
                if not room.free(c, 26, 5):
                    continue
                w.plate(c, side, W.unit(d + side * 0.06 * (i % 3 - 1)), (22, 14, 60), W.TEAMS[0])
                w.plate(c + d * 36, d, side, (17, 7, 28), W.TEAMS[1])


def trains(w):
    """The others, coming in by night from every side, nose to tail."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 350)
    axis = W.unit(np.array([0.30, 0.90, -0.30]))
    k = 0
    for g, L in enumerate(e.lines(22, lambda p: np.cross(axis, p) + 260 * axis * math.sin(p[0] / 260 + p[2] / 340), 900, 92, 270)):
        P = W.resample(L, 128)
        w.part = "road"
        w.rod(np.array([p / np.linalg.norm(p) * (np.linalg.norm(p) - 90) for p in L]), 62, 7, 40, W.TEAMS[2], normal=W.unit, taper=lambda t: 0.5 + 0.5 * math.sin(math.pi * t), fill=0.92)
        w.part = "camel"
        for i in range(len(P) - 1):
            setting.camel(w, P[i], P[i + 1] - P[i], W.unit(P[i]), 96, W.TEAMS[1] if i % 4 else W.TEAMS[2], W.TEAMS[0], 1.3 * i + g)
            k += 1


def build(w):
    for k in range(4):
        pool(w, k)
        camp(w, k)
    trains(w)
    sand(w)
    loads(w)
    cloth, stone, dune_ = W.TEAMS
    detail.paint(w, roof=cloth, valance=cloth, pool=cloth, carpet=stone, pole=stone, arcade=stone, tower=stone, well=stone, bank=stone, dune=dune_)


def shot(d, u, v, z, tz, fov=86):
    a, b = W.tangent_pair(d)
    return {"pos": (d * (460 + z) + a * u + b * v).tolist(), "target": (d * (460 + tz)).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "tent": shot(PITCH[1][0][0], 430, 300, 260, 130, 80),
    "under": shot(PITCH[1][0][0], 120, 60, 60, 190, 104),
    "inn": shot(PITCH[0][2][0], 330, 210, 300, 60, 80),
    "pool": shot(POOLS[2], 300, -260, 250, 60, 88),
}
PARTS = {"nucleus": "Marquees", "membrane": "Headinthesand", "cytoplasm": ("Tomb", "streams"), "sky": "Sundown"}
FLORA = [
    {"species": "Palm", "element": "Mass", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 2, "cap": 4, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Camel", "Mass", 6), ("Fennec", "Charge", 4), ("Jerboa", "Time", 5), ("Scarab", "Mass", 4))]
HIVES = []
