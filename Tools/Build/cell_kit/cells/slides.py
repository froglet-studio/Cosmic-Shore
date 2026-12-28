"""Every ride here is a way of falling that has been talked into going round.

You start with all the height you are ever going to have. The builders spend it for you, a bit on every bend, and the good ones make sure there is some left at
the end for the splash.
"""
import math

import numpy as np

import land
import world as W

KEY = "slides"
SEED = 1439
NAME = "No Running by the Pool"
DESCRIPTION = "Six towers of water slides stand round a world that is mostly swimming pool. Some are open chutes winding round each other, some go through hoops, two spill into a giant bowl, and rubber rings float about in all of them. Take a chute from the top to the splash, or fly up it the wrong way."
ORIGIN = {
    "maker": "a climber that lets go",
    "today": "runs of ice and rails (Lean Into It, Switchback)",
    "needs": "a chute with a curved floor, open to the sky, with water in it",
}
H = W.frame([0.50, 0.61, 0.61], [0.8, 0.1, -0.7])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.2 + 1.35 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def chute(w, P, r, hue, stripe, arc=1.35, hoops=0, size=28.0):
    """A gutter: strips along the way down, bent round into a floor and two sides that lean into the bend."""
    P = W.resample(np.array(P), size)
    n = len(P)
    side = None
    for i in range(n - 1):
        g = W.unit(P[i + 1] - P[i])
        m = (P[i] + P[i + 1]) / 2
        up = W.unit(m)
        up = W.unit(up - g * (up @ g))
        g0 = W.unit(P[min(n - 1, i + 2)] - P[min(n - 2, i + 1)])
        turn = g0 - W.unit(P[max(1, i)] - P[max(0, i - 1)])
        up = W.unit(up + 1.5 * (turn - g * (turn @ g)))
        up = up if side is None else W.unit(side * 0.6 + up * 0.4)
        up = W.unit(up - g * (up @ g))
        side = up
        s = np.cross(g, up)
        for j in range(-2, 3):
            f = arc * j / 2
            o = -up * math.cos(f) + s * math.sin(f)
            w.part = "water" if j == 0 else "chute"
            w.plate(m + up * r + o * r, o, g, (r * arc / 2 * 0.92, 5, size * 0.95), W.BLUE if j == 0 else stripe if (i // 3) % 4 == 0 else hue)
        if hoops and i % hoops == hoops - 1:
            w.part = "hoop"
            for j in range(12):
                f = math.tau * j / 12
                o = -up * math.cos(f) + s * math.sin(f)
                if abs((f + math.pi) % math.tau - math.pi) < arc + 0.25:
                    continue
                w.plate(m + up * r + o * (r + 6), o, np.cross(g, o), (13, 6, math.tau * (r + 6) / 12 * 0.86), stripe)
    return P


def legs(w, P, every, team):
    """Posts straight down from the chute to the ball, with a foot."""
    w.part = "post"
    for p in P[2::every]:
        d = W.unit(p)
        top = np.linalg.norm(p) - 12
        L = top - G0
        if L < 40:
            continue
        m = max(1, round(L / 40))
        for i in range(m):
            w.plate(d * (G0 + L * (i + 0.5) / m), W.tangent_pair(d)[0], d, (8, 8, L / m * 0.95), W.BLUE)
        w.plate(d * (G0 + 1), d, W.tangent_pair(d)[0], (20, 7, 20), team)


def tower(w, k, tall):
    """Four corners, cross braces, a stair that goes up inside, a deck at the top and an awning over it."""
    d, x, y = axes(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    c = d * G0
    w.part = "tower"
    half = 36.0
    m = round(tall / 38)
    for u in (1, -1):
        for v in (1, -1):
            for i in range(m):
                w.plate(c + (x * u + y * v) * half + d * tall * (i + 0.5) / m, x, d, (10, 10, tall / m * 0.95), W.BLUE)
    for i in range(1, m + 1):
        h = tall * i / m
        for s in (1, -1):
            w.plate(c + x * s * half + d * h, x, y, (7, 7, 2 * half - 14), team[0])
            w.plate(c + y * s * half + d * h, y, x, (7, 7, 2 * half - 14), team[0])
    w.part = "stair"
    for i in range(int(tall / 10)):
        e = i * 0.44
        o = x * math.cos(e) + y * math.sin(e)
        w.plate(c + o * 17 + d * (6 + 10 * i), d, o, (12, 4, 22), team[1])
    w.part = "deck"
    top = c + d * (tall + 12)
    for u in (-1, 0, 1):
        for v in (-1, 0, 1):
            if u or v:
                w.plate(top + x * u * 38 + y * v * 38, d, x, (35.5, 7, 35.5), team[2])
    for i in range(10):
        e = math.tau * i / 10
        o = x * math.cos(e) + y * math.sin(e)
        g = W.unit(o - d * 0.62)
        w.plate(top + d * 78 + g * 34, W.unit(d + o * 0.62), g, (18, 5, 48), team[i % 2])
    for u in (1, -1):
        for v in (1, -1):
            w.plate(top + (x * u + y * v) * 33 + d * 33, x, d, (5, 5, 56), W.BLUE)
    w.plate(top + d * 104, x, d, (8, 8, 28), team[1])


def coil(d, x, y, r0, r1, h0, h1, turns, start, n=160, ease=1.0):
    out = []
    for f in np.linspace(0, 1, n):
        e = start + math.tau * turns * f
        r = r0 + (r1 - r0) * f ** 0.8
        o = x * math.cos(e) + y * math.sin(e)
        h = h0 + (h1 - h0) * f ** ease
        out.append(d * (G0 + h) + o * r)
    return out


def land_softly(P, reach=95):
    """Bend the last of it level, just over the pool."""
    P = list(P)
    g = W.unit(P[-1] - P[-3])
    for i in range(1, 9):
        p = P[-1] + g * reach / 8
        u = W.unit(p)
        h = np.linalg.norm(p)
        P.append(u * (h + (G0 + 14 - h) * 0.35))
        g = W.unit(P[-1] - P[-2])
    return P


def rides(w):
    for k in range(6):
        d, x, y = axes(k)
        team = [W.TEAMS[(k + i) % 3] for i in range(3)]
        tall = (430, 500, 380, 540, 460, 400)[k]
        tower(w, k, tall)
        ends = []
        if k in (0, 3):                                          # two chutes winding round each other all the way down
            for s in range(2):
                P = coil(d, x, y, 78, 232, tall - 4, 34, 2.1, math.pi * s, ease=0.94)
                P = chute(w, land_softly(P), 25, team[s], team[2], hoops=0 if s else 9)
                legs(w, P, 9, team[2])
                ends.append(P[-1])
        elif k in (1, 4):                                        # a wide bowl half way: in at the rim, round and round, out by the hole
            P = coil(d, x, y, 76, 196, tall - 4, 262, 0.85, 0.4)
            P = chute(w, P, 26, team[0], team[2], hoops=6)
            legs(w, P, 8, team[2])
            m = W.unit(d * G0 + (x * math.cos(0.4 + math.tau * 0.85 + 0.75) + y * math.sin(0.4 + math.tau * 0.85 + 0.75)) * 330)
            a, b = W.tangent_pair(m)
            w.part = "bowl"
            for j, (r, h) in enumerate(((36, 126), (62, 131), (88, 142), (113, 160), (135, 185))):
                n = int(math.tau * r / 27)
                for i in range(n):
                    e = math.tau * i / n
                    o = a * math.cos(e) + b * math.sin(e)
                    tilt = (0.02, 0.30, 0.54, 0.76, 0.98)[j]
                    w.plate(m * (G0 + h) + o * r, W.unit(m * math.cos(tilt) - o * math.sin(tilt)), np.cross(m, o), (25.5, 6, math.tau * (r - 9) / n * 0.95), team[1] if j == 4 else team[2] if (i + j) % 6 == 0 else W.BLUE)
            for i in range(6):
                e = math.tau * i / 6
                o = a * math.cos(e) + b * math.sin(e)
                w.part = "post"
                w.plate(m * (G0 + 62) + o * 92, o, m, (11, 11, 122), team[1])
            w.part = "fall"
            for i in range(6):                                   # what comes out of the hole
                e = math.tau * i / 6
                o = a * math.cos(e) + b * math.sin(e)
                for h in (100, 72, 44, 16):
                    w.plate(m * (G0 + h) + o * 17, o, m, (13, 4, 25), team[0] if i % 2 else W.BLUE)
            P = coil(d, x, y, 80, 205, tall * 0.62, 30, 1.2, 3.6)
            P = chute(w, land_softly(P), 23, team[1], team[2])
            legs(w, P, 9, team[0])
            ends.append(P[-1])
        else:                                                    # straight down with bumps in it, four lanes side by side, for racing
            pts = []
            for f in np.linspace(0, 1, 90):
                u = 58 + 330 * f
                h = 24 + (tall - 14) * (1 - f) ** 1.35 + 24 * math.sin(3.5 * math.tau * f) * (1 - f) ** 0.5 * min(1, 5 * f)
                n = d * math.cos(u / G0) + x * math.sin(u / G0)
                pts.append(n * (G0 + h))
            for j in range(4):
                v = (j - 1.5) * 47
                P = chute(w, [p + y * v for p in pts], 20, team[j % 3], W.BLUE, 1.25)
                ends.append(P[-1])
                if j in (0, 3):
                    legs(w, P, 5, team[2])
            P = coil(d, x, y, 76, 170, tall - 4, 34, -1.35, 2.6)
            P = chute(w, land_softly(P), 24, team[1], team[2], hoops=5)
            legs(w, P, 9, team[0])
            ends.append(P[-1])
        for p in ends:                                           # and the splash
            u = W.unit(p)
            a, b = W.tangent_pair(u)
            w.part = "splash"
            for i in range(9):
                e = math.tau * i / 9
                o = a * math.cos(e) + b * math.sin(e)
                for j in range(2):
                    g = W.unit(u + o * (0.35 + 0.4 * j))
                    w.plate(u * (G0 + 8 + 20 * j) + o * (29 + 11 * j), np.cross(g, np.cross(u, o)), g, (15 - 5 * j, 4, 20), team[1] if j else W.BLUE)


def rings(w):
    """Rubber rings, big and small, mostly with nobody in them."""
    N = 26
    for i, d in enumerate(W.fibonacci(N) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(SPOTS[k] @ d) * G0
        if q < 262:
            continue
        r = 27 + 5 * (i % 3)
        a, b = W.tangent_pair(d)
        w.part = "tube"
        for j in range(12):
            e = math.tau * j / 12
            o = a * math.cos(e) + b * math.sin(e)
            t = np.cross(d, o)
            for f in range(5):
                h = math.tau * f / 5 + 0.3
                n = o * math.cos(h) + d * math.sin(h)
                w.plate(d * (G0 + 13) + o * r + n * 9.5, n, t, (10, 4, math.tau * (r + 9.5 * math.cos(h)) / 12 * 0.88), W.TEAMS[i % 3] if j % 4 < 2 else W.TEAMS[(i + 1) % 3])


def parasols(w):
    for i, d in enumerate(W.fibonacci(34)[::-1] @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(SPOTS[k] @ d) * G0
        if q < 285 or i % 2:
            continue
        a, b = W.tangent_pair(d)
        w.part = "parasol"
        w.plate(d * (G0 + 38), a, d, (5, 5, 74), W.BLUE)
        for j in range(8):
            e = math.tau * j / 8
            o = a * math.cos(e) + b * math.sin(e)
            g = W.unit(o - d * 0.5)
            for h, wide in ((15, 7), (33, 18)):
                w.plate(d * (G0 + 80) + g * h, W.unit(d + o * 0.5), g, (wide, 4, 16.5), W.TEAMS[(i + j % 2) % 3])


def ground(w):
    """Pools, joined by one slow river, with a paved edge to walk on."""
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        _, x, y = axes(k)
        e = math.atan2(d @ y, d @ x)
        shore = 292 + 26 * math.sin(3 * e + k)
        t = np.cross(SPOTS[k], d)
        t = W.unit(t) if np.linalg.norm(t) > 1e-6 else x
        if q < 62:
            w.part = "paving"
            w.plate(d * (G0 - 12), d, t, (25, 6, 28), W.TEAMS[k % 3])
        elif abs(q - shore) < 15:
            w.part = "paving"
            w.plate(d * (G0 - 9), d, t, (25, 9, 28), W.TEAMS[(k + 1) % 3])
        else:
            w.part = "pool"
            up = math.sin(q / 14 + 2 * math.sin(2 * e))
            w.plate(d * (G0 - 17 + 3 * up), d, t, (25, 5, 28), W.TEAMS[(k + 2) % 3] if up > 0.86 else W.BLUE)
        if i % 37 == 0 and q > 200:
            w.sow(d * (G0 - 6), d, (W.WATER, W.BED, W.CLIMB)[(i // 37) % 3])


def build(w):
    rides(w)
    rings(w)
    parasols(w)
    ground(w)
    land.first(w, "tube", "hoop", "chute", "water", "bowl", "fall", "parasol", "splash", "deck", "stair", "tower", "post", "paving", "pool")


def by(k, u, v, h, look=(0, 0, 230), fov=82):
    d, x, y = axes(k)
    f = lambda u, v, h: d * (G0 + h) + x * u + y * v
    return {"pos": f(u, v, h).tolist(), "target": f(*look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "twins": by(0, 430, 160, 330),
    "bowl": by(1, 260, 430, 430, (120, 160, 170)),
    "lanes": by(2, 400, -260, 260, (150, 0, 130)),
    "ride": by(3, 95, 20, 545, (-160, 190, 250), 96),
    "pool": by(5, 330, 330, 120, (30, 0, 200), 86),
}
PARTS = {"nucleus": "Stairwell", "membrane": "Chairstack", "cytoplasm": ("Boat", "streams"), "sky": "Bigwheel"}
FLORA = [
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 6), ("Hippo", "Mass", 3), ("Swallow", "Time", 5), ("Firefly", "Charge", 5))]
HIVES = []
