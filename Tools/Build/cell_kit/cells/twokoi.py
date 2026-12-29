"""Two koi chase each other round the core and neither gains. Their rings are tipped against each other, so at two places the nose
of one passes the tail of the other close enough to slip between.

Everything else is what they have done to the water: threads of current drawn out behind their fins, and tall lilies whose stems
have all bent the way the two of them turn.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "twokoi"
SEED = 101
NAME = "Two Koi"
DESCRIPTION = "Two giant koi circle the core for ever, nose to tail. Ride along a flank, pass through the veils of a tail, and climb the bending lily stems to the light."
PARTS = {"nucleus": "Threeofthem", "membrane": "Carpstreamers", "cytoplasm": ("Minnow", "streams"), "sky": "Neitherletgo"}
ORIGIN = {
    "maker": "two living fish that woke in the same cell and have each taken the other for its own reflection",
    "today": "creatures hunt, flee or flock; no two of them play",
    "needs": "a pair that stays a pair: two great creatures that circle, and go looking when one is taken away",
}
N0 = W.unit(np.array([0.25, 0.80, 0.55]))
X, Y = W.tangent_pair(N0)


def ring_at(m, a, r):
    """Fish m's own ring, a radians along it."""
    tip = 0.42 * (1 if m else -1)
    y = Y * math.cos(tip) + N0 * math.sin(tip)
    a = a + math.pi * m
    return (X * math.cos(a) + y * math.sin(a)) * r


LONG = 2.05                                              # radians of ring from nose to the root of the tail


def spine(m):
    def path(s):
        a = LONG * (0.5 - s)
        n = W.unit(np.cross(ring_at(m, 0, 1), ring_at(m, 0.1, 1)))
        return ring_at(m, a, 795 + 28 * math.sin(3.2 * s)) + n * 85 * math.sin(4.6 * s + 0.4) * (0.25 + s)
    return path


def fan(w, root, out, along, up, n, long, spread, team, part, droop=0.0, wave=0.0, k0=0.0, rows=None):
    """A veil: rays from one root, joined across by thin panes, each ray sagging and rippling a little after the last."""
    w.part = part
    rows = rows or max(3, int(long / 50))
    for i in range(n):
        q = (i + 0.5) / n - 0.5
        a = q * spread
        ray = W.unit(out * math.cos(a) + along * math.sin(a))
        L = long * (1 - 0.35 * abs(q * 2) ** 2) * (1 - 0.13 * (i % 2))
        for j in range(rows):
            t = (j + 0.6) / rows
            sag = droop * t * t * L + wave * L * math.sin(3.0 * t + 0.9 * i + k0) * t
            c = root + ray * (22 + L * t) + up * sag
            slope = 2 * droop * t + wave * 3.0 * math.cos(3.0 * t + 0.9 * i + k0) * t
            wide = 2 * (22 + L * t) * math.sin(spread / n / 2) * 0.86
            w.plate(c, up - ray * slope, ray + up * slope, (max(8, wide), 5, L / rows * 0.88), W.BLUE if j == rows - 1 else team)


def koi(w, m):
    team, mark = W.TEAMS[m], W.TEAMS[2]
    body = B.Body(spine(m), [(0, 34), (0.06, 72), (0.16, 104), (0.38, 118), (0.62, 88), (0.85, 48), (1, 30)],
                  [(0, 32), (0.06, 76), (0.16, 118), (0.38, 142), (0.62, 112), (0.85, 64), (1, 50)])
    rng = np.random.default_rng(SEED + m)
    spots = [(0.10, 0.2, 0.09), (0.33, -0.5, 0.12), (0.55, 0.6, 0.10), (0.78, -0.1, 0.07)]

    def dom(s, f, i, k):
        for (a, b, r) in spots:
            if math.hypot((s - a) / r, (f - b) / (r * 9.5)) < 1 + 0.18 * math.sin(4 * f + 21 * s):
                return mark
        return W.BLUE if abs(f) > 2.75 else team
    w.part = "scale"
    rows = 52
    for i in range(6, rows):                                 # scales: each row half a scale round from the last and standing off a little
        s = (i + 0.5) / rows
        n = max(8, int(round(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / 45)))
        for k in range(n):
            f = ((k + 0.5 * (i % 2)) / n * math.tau + math.pi) % math.tau - math.pi
            c, z, _o, _b = body.frame(s)
            o = body.out(s, f)
            girth = math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / n
            w.plate(body.at(s, f), o + z * 0.20, z - o * 0.20, (girth * 0.86, 8, 31), dom(s, f, i, k))
    w.part = "face"
    body.lay(w, 6, 34, lambda s, f, i, k: mark if i == 5 or (abs(f) < 0.7 and i > 1) else team, thick=9, first=0.012, last=0.112, stagger=0.5)
    c, z, o, b = body.frame(0.045)
    for e in (-1, 1):
        q = body.at(0.052, e * 1.05, 4)
        n = body.out(0.052, e * 1.05)
        w.ring(q, n, 19, 12, 10, 8, W.BLUE, face="axis")
        w.add(q + n * 6, W.frame(n, z), (17, 17, 10), W.TEAMS[1 - m])
        w.part = "gill"
        for i in range(3):
            w.rod([body.at(0.135 + 0.012 * i, e * f, 9 + 4 * i) for f in np.linspace(0.7, 2.4, 8)], 15, 8, 33, W.BLUE if i == 1 else team, normal=lambda p, c=body.path(0.14): p - c)
        w.part = "barbel"
        r = body.at(0.006, e * 1.9, 0)
        w.rod(B.bezier([r, r + z * 0 + b * e * 40 - o * 20, r - z * 60 + b * e * 74 - o * 60, r - z * 130 + b * e * 60 - o * 50], 12), 9, 9, 21, mark, normal=o, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "face"
    # the fins
    w.part = "back fin"
    for i in range(24):
        s = 0.30 + 0.0165 * i
        c, z, o, _b = body.frame(s)
        h = 128 * math.sin(math.pi * min(1, 0.18 + i / 27)) ** 0.7
        for j in range(3):
            w.plate(body.at(s, 0, h * (j + 0.5) / 3 + 6) - z * -14 * j, _b, o + z * 0.45, (25, 6, h / 3 * 0.9), W.BLUE if j == 2 else (mark if i % 6 == 0 else team))
    for e in (-1, 1):
        for s, f, long, spread, n in ((0.20, 2.0, 300, 1.35, 9), (0.52, 2.35, 175, 1.1, 7)):
            _c, z, o, b = body.frame(s)
            out = body.out(s, e * f)
            fan(w, body.at(s, e * f, -6), W.unit(out + z * 0.75), z * 1.0, W.unit(np.cross(out, z)) * e, n, long, spread, team, "side fin", 0.30, 0.10, m + e)
    _c, z, o, b = body.frame(0.985)
    e0 = body.path(1.0)
    for e in (-1, 1):                                        # the tail: two long veils, crossed by a shorter pair
        fan(w, e0, W.unit(z + o * 0.62 * e), o * e, b, 9, 430, 0.95, team, "tail", 0.16 * e, 0.12, 2 * m + e, rows=9)
        fan(w, e0 + b * 26 * e, W.unit(z + b * 0.55 * e), o, b * e, 5, 255, 0.95, mark, "tail", 0.10, 0.14, m, rows=5)
    w.sow(body.at(0.42, 0.5, 30), body.out(0.42, 0.5), W.LEDGE)
    w.sow(body.at(0.62, -0.5, 30), body.out(0.62, -0.5), W.LEDGE)
    return body


def swirl(d):
    """The way the water goes round at d: the turn of both fish together, pinched where they cross."""
    v = np.cross(N0, d) + 0.35 * d @ X * np.cross(Y, d) + 0.18 * np.cross(d, W.unit(np.cross(N0, d) + 1e-6)) * math.sin(6 * (d @ N0))
    return W.unit(v - d * (v @ d) + 1e-9)


def lilies(w):
    """Stems from the core to the light, and the pads they carry: notched wheels with turned-up rims, and here and there a bloom."""
    rng = np.random.default_rng(SEED + 5)
    rm = D.Room(w)
    done = []
    for _ in range(6000):
        d = W.unit(rng.normal(size=3))
        if any(d @ e > math.cos(0.42) for e in done):
            continue
        r = rng.uniform(1040, 1100)
        P = []
        q = d
        for i in range(26):
            t = i / 25
            P.append(q * (440 + (r - 440) * t))
            q = W.unit(q + swirl(q) * 0.021 * math.sin(math.pi * t))
        size = rng.uniform(70, 112)
        if not all(rm.free(p, 30, 10) for p in P[2:-1:2]) or not rm.free(P[-1], size * 0.95, 10):
            continue
        k = len(done)
        t = W.TEAMS[k % 3]
        w.part = "stem"
        w.rod(P, 16, 16, 38, lambda i, n: W.BLUE if i % 6 == 5 else t, normal=swirl(d))
        c, up = P[-1], W.unit(P[-1])
        u, v = W.tangent_pair(up)
        w.part = "pad"
        for q_, R in enumerate(np.arange(24, size, 25)):
            n = max(6, int(math.tau * R / 34))
            for i in range(n):
                f = (i + 0.5) / n * (math.tau - 0.55) + 0.28 + k
                o = u * math.cos(f) + v * math.sin(f)
                rim = R + 25 >= size
                w.plate(c + o * R - up * 0.0009 * R * R * 6 + (up * 9 if rim else 0), up - o * (0.75 if rim else -0.1), o + up * (0.75 if rim else 0), (math.tau * R / n * 0.80, 6, 22), W.BLUE if rim else W.TEAMS[2 if k % 3 else 0])
        if k % 3 == 1:
            w.part = "bloom"
            for ring, (n, open_, L) in enumerate(((8, 1.05, 62), (6, 0.6, 54), (4, 0.22, 40))):
                for i in range(n):
                    f = (i + 0.5 * (ring % 2)) * math.tau / n
                    o = u * math.cos(f) + v * math.sin(f)
                    a = W.unit(-up * math.cos(open_) + o * math.sin(open_))
                    p = c - up * 26
                    w.plate(p + a * L * 0.5, o * math.cos(open_) + up * math.sin(open_), a, (L * 0.42, 6, L * 0.52), t)
                    w.plate(p + a * L * 0.98 - up * 5, o * math.cos(open_ - 0.3) + up * math.sin(open_ - 0.3), a - up * 0.3, (L * 0.24, 5, L * 0.34), W.BLUE if ring == 1 else t)
        w.sow(c - up * 14, -up, W.BASKET)
        done.append(d)
        rm.see()
        if len(done) >= 18:
            break


def bed(w):
    """Smooth stones, each a low dome of shingled slabs, sorted by the current into long tails."""
    rng = np.random.default_rng(SEED + 6)
    w.part = "stone"
    big = D.scatter(rng, 90, 0.185)
    for k, d in enumerate(big):
        z = swirl(d)
        b = np.cross(d, z)
        R = rng.uniform(0.6, 1.0) * 33
        t = W.TEAMS[int(3 + 2.4 * math.sin(4 * (d @ N0) + 2 * (d @ X))) % 3]
        for i, (x, y) in enumerate(((1, 0), (-1, 0), (0, 0.8), (0, -0.8))):
            o = z * x + b * y
            w.plate(W.unit(d * 440 + o * R * 0.95) * 441, d + o * 0.75, b if x else z, (R * 0.9, 9, R * 1.5), t)
        w.plate(d * (441 + R * 0.42), d, z, (R * 1.05, 9, R * 1.35), W.BLUE if k % 3 == 0 else t)
        for i in range(1, 6):                                # its tail of gravel
            q = W.unit(d * 440 + z * (R * 1.6 + 15 * i) + b * 5 * math.sin(2.1 * i))
            if (big @ q).max() > math.cos(0.10) and not d @ q > math.cos(0.20):
                break
            w.plate(q * 437, q, z + b * 0.4, (17 - 2 * i, 8, 13), t)
        if k % 2 == 0:
            q = W.unit(d * 440 + b * R * 2.0)
            w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 2 % 2])


def current(w):
    """Threads of water drawn round after the fish."""
    rm = D.Room(w)
    w.part = "current"
    for k, line in enumerate(D.streams(swirl, 0.26, step=0.045, longest=30, shortest=8, seed=4)):
        r = 640 + 400 * ((k * 0.618) % 1)
        P = [q * (r + 30 * math.sin(0.35 * i + k)) for i, q in enumerate(line)]
        t = W.TEAMS[k % 3]
        for i in range(len(P) - 1):
            c = (P[i] + P[i + 1]) / 2
            g = P[i + 1] - P[i]
            if rm.free(c, 22, 14):
                s = math.sin(math.pi * (i + 0.7) / len(P))
                w.add(c, W.frame(g, c), (5 + 8 * s, 5, np.linalg.norm(g) * 0.8), W.BLUE if i % 7 == 3 else t)


def build(w):
    for m in (0, 1):
        koi(w, m)
    lilies(w)
    bed(w)
    current(w)
    B.plots(w, W.LEDGE, 9, parts=("scale", "pad"))
    B.plots(w, W.WATER, 9, air=(600, 1050))
    room.open_starts(w)


_h = spine(0)(0.05)
SHOTS = {
    "whole": {"pos": (N0 * 1235).tolist(), "target": [0, 0, 0], "fov": 90},
    "face": {"pos": (W.unit(ring_at(0, 1.55, 1) + N0 * 0.30) * 900).tolist(), "target": _h.tolist(), "fov": 80},
    "crossing": {"pos": (W.unit(ring_at(0, -1.75, 1) - N0 * 0.45) * 1080).tolist(), "target": ring_at(0, -1.5, 700).tolist(), "fov": 88},
    "stems": {"pos": (W.unit(-N0 + X * 0.3) * 560).tolist(), "target": (W.unit(-N0 * 0.7 + Y) * 900).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Reed", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Space"), ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Turtle", "Mass"), ("Koi", "Time"))]
HIVES = []
