"""A film running from reel to reel, long enough to go round the world, with one short story on it.

Nothing in a film moves. There is a ball in each frame and it is a little further on in the next, and that is the whole of the trick; fly beside
the strip at the right speed and the ball bounces.
"""
import math

import numpy as np

import land
import world as W

KEY = "filmreel"
SEED = 1049
NAME = "Twenty-Four a Second"
DESCRIPTION = "Film as wide as a street loops from reel to reel round the whole world. Fly beside it fast enough and the ball in the frames begins to bounce, then dive through a frame, follow the beam of the projector, and land in the picture."
ORIGIN = {
    "maker": "a colony that remembers by keeping one still of every moment",
    "today": "every creature here moves for itself, and leaves no picture behind",
    "needs": "a row of stills that a pilot's own speed sets going",
}
H = W.frame([0.24, 0.75, 0.62], [0.9, 0.1, -0.4])
G0 = 456.0
REELS = [W.unit(H @ d) for d in W.fibonacci(6)]
WIDE, FRAME = 104.0, 74.0


def reel(k):
    """The place of reel k, its axle, and its two other directions. The film lies round the axle."""
    d = REELS[k]
    a, b = W.tangent_pair(d)
    ax = W.unit(a * math.cos(1.9 * k) + b * math.sin(1.9 * k))
    c = d * (800 + 60 * math.sin(2.3 * k))
    return c, ax, W.unit(d), np.cross(ax, d)


def wheel(w, k):
    c, ax, x, y = reel(k)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    R = 158.0
    for z in (1, -1):
        m = c + ax * z * 60
        ring = lambda r: [m + (x * math.cos(e) + y * math.sin(e)) * r for e in np.linspace(0, math.tau, 100)]
        w.part = "reel"
        w.rod(ring(R), 23, 7, 30, team, normal=lambda q: ax, fill=0.94)
        w.rod(ring(48), 21, 7, 25, team, normal=lambda q: ax, fill=0.93)
        for i in range(5):                                       # five windows, so five wide spokes
            e = math.tau * i / 5
            o = x * math.cos(e) + y * math.sin(e)
            t = np.cross(ax, o)
            for h, wd in ((73, 34), (102, 40), (131, 58)):
                w.plate(m + o * h, ax, o, (wd, 7, 26), W.BLUE if h == 102 else team)
    w.part = "wound"                                             # what is already on it
    full = 78 + 38 * ((k * 0.618) % 1.0)
    for r in (full, full - 15):
        for z in (-1, 0, 1):
            w.rod([c + ax * z * 34 + (x * math.cos(e) + y * math.sin(e)) * r for e in np.linspace(0, math.tau, 90)], 31, 5, 27, other if z == 0 and r == full else W.BLUE, normal=lambda q: q - c - ax * ((q - c) @ ax), fill=0.92)
    w.part = "axle"
    for i in range(8):
        e = math.tau * i / 8
        o = x * math.cos(e) + y * math.sin(e)
        for z in (-1, 1):
            w.plate(c + ax * z * 38 + o * 21, o, ax, (14, 6, 62), other if i % 2 else W.BLUE)


def path(j):
    """The film from reel j to the next: off the rim of one, out over the ground with a loop in it, on to the rim of the other."""
    c0, ax0, x0, y0 = reel(j)
    c1, ax1, x1, y1 = reel((j + 1) % 6)
    r = 172.0
    d0, d1 = W.unit(c0), W.unit(c1)
    n = 260
    t = np.linspace(0, 1, n)
    om = math.acos(np.clip(d0 @ d1, -1, 1))
    P, U = [], []
    side = W.unit(np.cross(d0, d1))
    p0, g0 = c0 + x0 * r, y0
    p1, g1 = c1 + x1 * r, y1
    if g0 @ (d1 - d0) < 0:
        g0 = -g0
    if g1 @ (d1 - d0) < 0:
        g1 = -g1
    long = 420.0
    for q in t:                                                  # a smooth curve between the two rims, pushed out to stay off the core
        h00, h10, h01, h11 = 2 * q ** 3 - 3 * q ** 2 + 1, q ** 3 - 2 * q ** 2 + q, -2 * q ** 3 + 3 * q ** 2, q ** 3 - q ** 2
        p = h00 * p0 + h10 * g0 * long + h01 * p1 + h11 * g1 * long
        u = W.unit(p)
        rr = (1 - q) * np.linalg.norm(p0) + q * np.linalg.norm(p1)
        dip = 250 * math.sin(math.pi * q) ** 2 * (1 if j % 2 else 0.35)
        p = u * min(1085, max(590, rr - dip)) + side * 95 * math.sin(math.tau * q) * (1 if j % 2 else -1)
        lay = (1 - q) * ax0 + q * ax1 if (ax0 @ ax1) > 0 else (1 - q) * ax0 - q * ax1
        P.append(p)
        U.append(lay)
    return np.array(P), np.array(U)


def strip(w, j, count):
    """Two edges with their holes, a bar between frames, and in each frame the ball, a shadow under it and the ground line."""
    P, L = path(j)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    n = int(s[-1] / FRAME)
    team, other = W.TEAMS[j % 3], W.TEAMS[(j + 1) % 3]
    at = lambda q, A: np.array([np.interp(q, s, A[:, i]) for i in range(3)])
    for i in range(n):
        q = (i + 0.5) * FRAME
        p = at(q, P)
        go = W.unit(at(q + 6, P) - at(q - 6, P))
        x = at(q, L)
        x = W.unit(x - go * (x @ go))
        nn = np.cross(x, go)
        w.part = "edge"
        for z in (1, -1):
            w.plate(p + x * z * WIDE * 0.5, nn, go, (7, 5, FRAME * 0.94), W.BLUE)
            w.plate(p + x * z * WIDE * 0.355, nn, go, (6, 5, FRAME * 0.94), W.BLUE)
            for h in (-1.5, -0.5, 0.5, 1.5):
                w.plate(p + x * z * WIDE * 0.428 + go * h * FRAME / 4, nn, x, (7, 5, 7.5), W.BLUE)
        w.part = "bar"
        w.plate(p - go * FRAME * 0.5, nn, x, (7, 5, WIDE * 0.66), team)
        b = count + i                                            # the story: up and over, down, squashed, up again
        f = (b % 12) / 12
        high = 1 - (2 * f - 1) ** 2
        flat = 1.35 if b % 12 == 0 else 1.0
        w.part = "ball"
        c = p + x * (-14 + 32 * high)
        for i2 in range(6):
            e = math.tau * i2 / 6
            o = x * math.cos(e) / flat + go * math.sin(e) * flat
            w.plate(c + o * 11.5, nn, np.cross(nn, o), (8, 6, 10), other)
        w.plate(c, nn, go, (10, 6, 10), other)
        w.part = "shade"
        w.plate(p - x * 32.5, nn, go, (4, 5, 12 + 26 * (1 - high)), team)
    return count + n


def projector(w):
    """Two of them, on the ground, each with its beam thrown on a screen across the world."""
    for z in (0, 1):
        d = W.unit(H @ np.array([(0.45, 0.5, 0.74), (-0.5, -0.45, -0.74)][z]))
        a, b = W.tangent_pair(d)
        go = W.unit(a + 0.42 * d)
        up = W.unit(d - go * (d @ go))
        s = np.cross(up, go)
        team, other = W.TEAMS[z], W.TEAMS[(z + 1) % 3]
        c = d * (G0 + 92)
        w.part = "lamp"
        for o, u, wide, long, h in ((s, go, 62, 118, 32), (-s, go, 62, 118, 32), (up, go, 60, 118, 34), (-up, go, 60, 118, 34)):
            for q in (-1, 0, 1):
                w.plate(c + o * h + u * q * 39, o, u, (wide, 6, 36), W.BLUE if q else team)
        w.plate(c - go * 61, go, up, (58, 6, 58), W.BLUE)
        for i in range(10):
            e = math.tau * i / 10
            o = s * math.cos(e) + up * math.sin(e)
            for q, r in ((74, 20), (96, 25)):
                w.plate(c + go * q + o * r, o, go, (math.tau * r / 10 * 0.86, 5, 20), other)
        for q in (-1, 1):                                        # two small reels on arms above it
            m = c + up * 104 + go * q * 58
            w.rod([m + (go * math.cos(e) + up * math.sin(e)) * 45 for e in np.linspace(0, math.tau, 50)], 12, 9, 20, other, normal=s, fill=0.92)
            for i in range(3):
                e = math.tau * i / 3 + z
                o = go * math.cos(e) + up * math.sin(e)
                w.plate(m + o * 22, s, o, (9, 7, 28), W.BLUE)
            w.plate(c + up * 48 + go * q * 40, s, up + go * q * 0.5, (9, 9, 26), W.BLUE)
        for q in (-1, 1):
            for e in (-1, 1):
                w.rod([c - up * 36 + s * q * 20 + go * e * 40, d * (G0 - 6) + s * q * 58 + a * e * 74], 7, 7, 34, team, normal=s, fill=0.93)
        w.part = "beam"
        far = c + go * 560
        for i in range(14):
            e = math.tau * i / 14
            o = s * math.cos(e) * 1.25 + up * math.sin(e)
            w.rod([c + go * 118 + o * 26, far + o * 128], 6, 5, 44, other if i % 2 else W.BLUE, normal=o, fill=0.55)
        w.part = "screen"
        for i in range(8):
            for m in range(6):
                q = far + go * 24 + s * (i - 3.5) * 45 + up * (m - 2.5) * 43
                r = math.hypot((i - 3.5) * 45, (m - 2.5) * 43 - 12)
                if r < 62:
                    continue                                     # the picture on it is a hole the shape of the ball: a way through
                w.plate(q + go * 0.0009 * r * r, go, up, (40, 5, 38), team if i in (0, 7) or m in (0, 5) else W.BLUE)


def floor(w):
    """The cinema: rows of seats in curves round each projector, and popcorn everywhere."""
    V, _ = land.ball(6)
    c = np.array([W.unit(H @ np.array(q)) for q in ((0.45, 0.5, 0.74), (-0.5, -0.45, -0.74))])
    clear = (V @ c.T).max(1) < math.cos(130 / G0)
    f = np.arccos(np.clip((V @ c.T).max(1), -1, 1)) * G0
    row = 0
    for at in np.arange(150, 700, 44):
        for run in land.lines(np.asarray(f), at, where=clear):
            row += 1
            if land.span(run) * G0 < 80:
                continue
            q = W.resample(run * (G0 - 4), 31)
            for i in range(len(q) - 1):
                p = (q[i] + q[i + 1]) / 2
                u, t = W.unit(p), W.unit(q[i + 1] - q[i])
                o = np.cross(t, u)
                if i % 11 == 10:
                    if i % 2 == 0:
                        w.sow(p + u * 6, u, (W.BED, W.CLIMB, W.WATER)[(i // 11 + row) % 3])
                    continue
                w.part = "seat"
                w.plate(p + u * 2, u, t, (24, 6, 26), W.BLUE)
                w.plate(p + u * 19 + o * 13, o + 0.2 * u, t, (24, 5, 25), W.TEAMS[(i // 11 + row) % 3] if (i + row) % 3 else W.BLUE)
    for m, d in enumerate(W.fibonacci(210) @ H.T):
        r = 560 + 520 * ((m * 0.618) % 1.0)
        if r > 1090:
            continue
        a, b = W.tangent_pair(d)
        w.part = "corn"
        for i in range(4):
            q = W.unit(W.fibonacci(4)[i] + 0.3 * a * math.sin(m))
            w.plate(d * r + q * 7.5, q, W.tangent_pair(q)[0], (10, 7, 10), W.BLUE if i else W.TEAMS[m % 3])


def build(w):
    for k in range(6):
        wheel(w, k)
    count = 0
    for j in range(6):
        count = strip(w, j, count)
    projector(w)
    floor(w)
    land.first(w, "lamp", "reel", "axle", "ball", "bar", "shade", "edge", "wound", "screen", "beam", "seat", "corn")


def reeled(k, x, y, z, fov=88):
    c, ax, u, s = reel(k)
    return {"pos": (c + ax * x + s * y + u * z).tolist(), "target": c.tolist(), "fov": fov, "up": u.tolist()}


def beside(j, f, off, up, fov=90):
    P, L = path(j)
    i = int(f * (len(P) - 1))
    go = W.unit(P[i + 2] - P[i - 2])
    x = W.unit(L[i] - go * (L[i] @ go))
    n = np.cross(x, go)
    n = n if n @ P[i] > 0 else -n
    return {"pos": (P[i] + n * off + x * up).tolist(), "target": (P[i] + go * 60).tolist(), "fov": fov, "up": x.tolist()}


_D = W.unit(H @ np.array((0.45, 0.5, 0.74)))
SHOTS = {
    "whole": {"azimuth": 36, "elevation": 22, "radius": 970, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "reel": reeled(1, 340, 130, 60),
    "strip": beside(1, 0.4, 150, 20),
    "projector": {"pos": (_D * 690 + W.tangent_pair(_D)[1] * 330 - W.tangent_pair(_D)[0] * 60).tolist(), "target": (_D * 590 + W.tangent_pair(_D)[0] * 120).tolist(), "fov": 90, "up": _D.tolist()},
    "along": beside(5, 0.5, 95, 30, 100),
}
PARTS = {"nucleus": "Zoetrope", "membrane": "Constellation", "cytoplasm": ("Fairground", "streams"), "sky": "Mostofithere"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Rose", "element": "Mass", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 7), ("Firefly", "Charge", 7), ("Beetle", "Mass", 5), ("Hummingbird", "Space", 4))]
HIVES = []
