"""A space station that has grown until it closed on itself: two great truss rings, modules strung along them, and wings of solar panel.

A truss is three rails laced with a zigzag, open down its middle. A module is a drum with a hatch at each end, so a line of them is one long
corridor. Panels stand off the trusses in pairs, all turned to face the same sun, and a shuttle is on its way in.
"""
import math

import numpy as np

import world as W

KEY = "station"
SEED = 541
NAME = "The Station"
DESCRIPTION = "Two rings of open truss close round the world with a whole station built along them. Fly down the corridor from hatch to hatch, skim the solar wings, and come in to dock beside the shuttle."
ORIGIN = {
    "maker": "a colony that adds a room whenever one more arrives, and never takes one away",
    "today": "a colony has a set number of members and stops when it has them (ECOSYSTEM 41.3.3)",
    "needs": "a joint that fits every other joint, and no reason to stop",
}
F = W.frame([0.30, 0.88, 0.36], [0.92, -0.20, -0.33])
SUN = W.unit(F @ np.array([0.62, 0.55, 0.56]))
RINGS = [(F[:, 1], 690.0), (W.unit(F[:, 0] * 0.96 + F[:, 1] * 0.28), 880.0)]


def on(k, t, s=0.0):
    """A point on ring k, s of arc length from angle t, with its own way along, out and across."""
    ax, r = RINGS[k]
    u, v = W.tangent_pair(ax)
    e = t + s / r
    d = u * math.cos(e) + v * math.sin(e)
    return d * r, W.unit(np.cross(ax, d)), d, ax


def drum(w, p, go, up, L, R, m, rows, team, trim, band=None, skip=0):
    """A hollow module along go: courses of plate, a bright band, and a hatch ring at each end."""
    x = np.cross(go, up)
    for q in range(rows):
        s = -L / 2 + L * (q + 0.5) / rows
        for i in range(m):
            if skip and (i * 3 + q * 5) % skip == 0:
                continue
            e = math.tau * (i + 0.5) / m
            v = up * math.cos(e) + x * math.sin(e)
            w.plate(p + go * s + v * R, v, go, (2 * R * math.tan(math.pi / m) * 0.94, 7, L / rows * 0.94), trim if band is not None and q in band else team)
    for s in (-1, 1):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            v = up * math.cos(e) + x * math.sin(e)
            w.plate(p + go * s * (L / 2 + 5) + v * R * 0.80, W.unit(go * s + v * 0.5), np.cross(go, v), (R * 0.36, 7, 1.6 * R * math.tan(math.pi / m) * 0.92), W.BLUE)


def truss(w):
    for k, (ax, r) in enumerate(RINGS):
        n = round(math.tau * r / 64)
        team = W.TEAMS[k]
        size = 58
        P = []
        for i in range(n + 1):
            p, go, d, a = on(k, math.tau * i / n)
            P.append([p + (d * math.cos(e) + a * math.sin(e)) * size for e in (0.0, math.tau / 3, 2 * math.tau / 3)])
        w.part = "rail"
        for i in range(n):
            for j in range(3):
                a, b = P[i][j], P[i + 1][j]
                w.plate((a + b) / 2, a, b - a, (13, 11, np.linalg.norm(b - a) * 0.95), team)
        w.part = "lace"
        for i in range(n):
            for j in range(3):
                a, b = (P[i][j], P[i + 1][(j + 1) % 3]) if i % 2 else (P[i][(j + 1) % 3], P[i + 1][j])
                c = P[i][j], P[i][(j + 1) % 3]
                mid = (a + b) / 2
                w.plate(mid, mid - on(k, math.tau * (i + 0.5) / n)[0], b - a, (6, 5, np.linalg.norm(b - a) * 0.84), W.BLUE)
                if i % 2 == 0:
                    w.plate((c[0] + c[1]) / 2, on(k, math.tau * i / n)[1], c[1] - c[0], (8, 6, np.linalg.norm(c[1] - c[0]) * 0.80), team)


def modules(w):
    """Corridors slung under each ring: drums of three sizes end to end, and nodes with a door on every side."""
    plan = [(0, 0.35, (150, 44), (62, 58), (170, 44), (62, 58), (130, 50), (90, 34)),
            (0, 0.35 + math.pi, (130, 50), (62, 58), (170, 44), (90, 34)),
            (1, 1.2, (170, 44), (62, 58), (150, 50), (62, 58), (150, 44)),
            (1, 1.2 + math.pi * 1.05, (90, 34), (150, 50), (62, 58), (170, 44))]
    for g, (k, t, *parts) in enumerate(plan):
        s = 0.0
        for j, (L, R) in enumerate(parts):
            s += L / 2
            p, go, d, a = on(k, t, s)
            c = p + d * 134
            node = R == 58
            w.part = "module"
            A, B = (W.TEAMS[2], W.TEAMS[2]) if node else (W.BLUE, W.TEAMS[k])     # white, with its ring's own colour at the ends; nodes gold
            drum(w, c, go, d, L, R, 12, 2 if node else 4, A, B, None if node else (0, 3), 17 if not node else 0)
            w.part = "strut"
            for q in (-1, 1):
                w.plate(p + d * (58 + (76 - R) / 2) + go * q * L * 0.3, go, d, (12, 10, max(8, 76 - R) * 0.9), W.BLUE)
            if node:                                             # a cupola on the outside, and a dish on the side
                w.part = "cupola"
                for q, (h, r, tilt) in enumerate(((66, 34, 0.35), (84, 22, 0.95))):
                    for i in range(8 - 2 * q):
                        e = math.tau * (i + 0.5) / (8 - 2 * q)
                        v = go * math.cos(e) + a * math.sin(e)
                        w.plate(c + d * h + v * r, W.unit(v * math.cos(tilt) + d * math.sin(tilt)), np.cross(d, v), (22, 6, 2 * r * math.tan(math.pi / (8 - 2 * q)) * 0.9), W.BLUE)
                dish(w, c + a * 132, W.unit(a + d * 0.5), 62, W.TEAMS[1 - k])
                w.part = "strut"
                w.rod([c + a * 60, c + a * 126], 8, 8, 33, W.BLUE)
                w.sow(c - a * 64, -a, W.CLIMB)
                w.sow(c - d * 60 - a * 40, -a, W.LEDGE)
            s += L / 2 + 22
        p, go, d, a = on(k, t, s / 2)
        w.sow(p + d * 196, d, W.BASKET)


def dish(w, c, n, R, team):
    a, b = W.tangent_pair(n)
    w.part = "dish"
    for q, (r0, r1) in enumerate(((0.16, 0.58), (0.60, 1.0))):
        m = 9 if q == 0 else 16
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            v = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = v * (r1 - r0) + n * 0.42 * (r1 * r1 - r0 * r0)
            w.plate(c + (v * (r0 + r1) / 2 + n * 0.21 * (r0 * r0 + r1 * r1)) * R, np.cross(t, go), go, ((r0 + r1) * R * math.tan(math.pi / m) * 0.92, 5, np.linalg.norm(go) * R * 0.94), team)
    for i in range(3):
        e = math.tau * i / 3
        p0, p1 = c + (a * math.cos(e) + b * math.sin(e)) * R * 0.86 + n * 0.30 * R, c + n * R * 0.94
        w.plate((p0 + p1) / 2, np.cross(p1 - p0, n), p1 - p0, (5, 5, np.linalg.norm(p1 - p0) * 0.9), W.BLUE)
    w.plate(c + n * R, n, a, (13, 11, 13), W.BLUE)


def wings(w):
    """Solar wings: a mast across the truss and two blankets of cells on it, every one turned to the sun."""
    for k, ts in ((0, (1.75, 2.15, 4.85, 5.25)), (1, (0.35, 0.75, 3.2, 3.55))):
        for j, t in enumerate(ts):
            p, go, d, a = on(k, t)
            for s in (-1, 1):
                mast = W.unit(a * s + d * (0.10 if k == 0 else -0.22))
                n = SUN - mast * (SUN @ mast)
                n = W.unit(n)
                x = np.cross(mast, n)
                w.part = "mast"
                w.rod([p + mast * 52, p + mast * 392], 9, 9, 42, W.BLUE)
                w.part = "cell"
                for q in range(8):
                    for u in (-1, 1):
                        for h in range(2):
                            c = p + mast * (104 + 37 * q) + x * u * (30 + 40 * h)
                            if not 440 < np.linalg.norm(c) < 1130:
                                continue
                            w.plate(c, n, mast, (37, 5, 34), W.BLUE if q % 4 == 3 else W.TEAMS[2])     # gold, with a pale fold every fourth row


def shuttle(w):
    """Coming in along the second ring, doors open, with its own way in at the back."""
    p, go, d, a = on(1, 5.05)
    c = d * 1042
    A, B, C = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
    x = np.cross(go, d)

    def at(f, s, h):
        return c + go * f + x * s + d * h
    w.part = "shuttle"
    m = 10
    for q in range(5):                                           # the body, open along the back
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            v = d * math.cos(e) + x * math.sin(e)
            if math.cos(e) > 0.75 and 0 < q < 4:
                continue
            w.plate(c + go * (-104 + 42 * q) + v * 40, v, go, (24.5, 7, 40), A if math.cos(e) > -0.2 else W.BLUE)
    for q, (r0, r1, L) in enumerate(((38, 27, 36), (27, 11, 32))):
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            v = d * math.cos(e) + x * math.sin(e)
            t = np.cross(go, v)
            ln = go * L + v * (r1 - r0)
            w.plate(at(85 + 36 * q + L / 2, 0, -6 * q) + v * (r0 + r1) / 2, np.cross(t, ln), ln, ((r0 + r1) * math.tan(math.pi / 8) * 0.92, 7, np.linalg.norm(ln) * 0.95), B if q else A)
    w.part = "wing"
    for s in (-1, 1):
        for q in range(4):
            span = 26 + 23 * q
            for j in range(1 + q // 2 + (q == 3)):
                w.plate(at(30 - 44 * q, s * (56 + 34 * j), -26), d, go, (32, 7, 42), W.BLUE if j else A)
        w.plate(at(-10, s * 52, 34), W.unit(x * s + d * 0.5), go, (36, 5, 118), C)           # payload doors, open
        for z in (0,):
            for i in range(6):                                   # engines
                e = math.tau * (i + 0.5) / 6
                v = d * math.cos(e) + x * math.sin(e)
                w.plate(at(-146, s * 22, -8) + v * 15, W.unit(v - go * 0.3), go, (16, 6, 30), B)
    for q in range(3):
        w.plate(at(-108 - 13 * q, 0, 58 + 25 * q), x, W.unit(d - go * 0.5), (44 - 8 * q, 7, 25), B)


def ground(w):
    """The world below, seen through the works: coasts and cloud in long bands, city lights where it is night."""
    w.part = "coast"
    ax, u, v = F[:, 1], F[:, 0], F[:, 2]
    rows = 25
    for q in range(rows):
        l = -math.pi / 2 + math.pi * (q + 0.5) / rows
        m = max(4, round(math.cos(l) * 50))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            c = (u * math.cos(e) + v * math.sin(e)) * math.cos(l) + ax * math.sin(l)
            land = math.sin(2.1 * c[0] * 3 + 1.2) + math.sin(2.7 * c[1] * 3 + 0.4) + math.sin(2.4 * c[2] * 3 + 2.0) + 0.5 * math.sin(9 * c[0] - 7 * c[2])
            if land < 0.15:
                continue
            t = np.cross(ax, c)
            w.plate(c * 456, c, t, (46, 6, math.tau * math.cos(l) * 456 / m * 0.94), W.TEAMS[1] if land > 1.25 else W.TEAMS[2] if land > 0.55 else W.BLUE)
    for i, c in enumerate(W.fibonacci(14)):
        w.sow(c * 464, c, (W.BED, W.WATER)[i % 2])


def build(w):
    truss(w)
    modules(w)
    wings(w)
    shuttle(w)
    ground(w)


def shot(k, t, f, s, z, f2, s2, z2, fov=88):
    p, go, d, a = on(k, t)
    q = lambda f, s, z: p + go * f + a * s + d * z
    return {"pos": q(f, s, z).tolist(), "target": q(f2, s2, z2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "corridor": shot(0, 0.35, -70, 0, 134, 200, 0, 134, 100),
    "wings": shot(0, 1.95, -260, 330, 230, 0, 60, 0, 84),
    "truss": shot(1, 2.6, 0, 0, 0, 180, 0, -14, 100),
    "shuttle": shot(1, 5.05, 230, 250, 190, 0, 0, 125, 76),
}
PARTS = {"nucleus": "Spacewalk", "membrane": "Lostproperty", "cytoplasm": ("Liftoff", "layers"), "sky": "Launchpads"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 4), ("Silkmoth", "Space", 5), ("Swift", "Charge", 5), ("Swallow", "Time", 4))]
HIVES = []
