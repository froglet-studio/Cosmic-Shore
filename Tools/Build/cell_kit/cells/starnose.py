"""A star-nosed mole breaking into a tunnel, and the core is the tip of its nose.

Twenty-two soft fingers stand out round the core and feel the dark on all sides. Behind them is the velvet wall of the head, and to
left and right a great digging hand. Roots come down through the roof of the tunnel and worms are leaving through the walls.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "starnose"
SEED = 181
NAME = "Twenty-Two Fingers"
DESCRIPTION = "A star-nosed mole feels its way through the dark with the core for its nose. Run round the ring of fingers, dodge the digging hands, and follow the worms out through the roots."
PARTS = {"nucleus": "Notthatone", "membrane": "Undersoil", "cytoplasm": ("Digging", "streams"), "sky": "Burrow"}
ORIGIN = {
    "maker": "a living mole that hunts by touch, and grew its fingers out round the core because the core is warm",
    "today": "creatures find each other by distance alone",
    "needs": "a hunter that is blind, and only knows what brushes against it",
}
Y = W.unit(np.array([0.24, 0.95, -0.20]))
Z = W.unit(np.array([-0.62, 0.0, 0.78]) - Y * (np.array([-0.62, 0.0, 0.78]) @ Y))      # the way it is digging
X = np.cross(Y, Z)
FUR, CLAW, STAR = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def at(x, y, z):
    return X * x + Y * y + Z * z


HEAD = B.Body(lambda s: at(0, -40 * s, -190 - 800 * s), [(0, 448), (0.10, 530), (0.35, 680), (0.62, 710), (0.85, 560), (1, 380)], [(0, 448), (0.10, 520), (0.35, 650), (0.62, 680), (0.85, 480), (1, 350)], back=Y)


def star(w):
    """Eleven fingers a side, the lower ones shorter, each a tapering finger covered in small domes."""
    for m in (-1, 1):
        for k in range(11):
            a = 0.13 + (k + 0.5) * (math.pi - 0.26) / 11     # from the top round to the bottom
            o = Y * math.cos(a) + X * m * math.sin(a)
            L = 450 - 20 * k - (70 if k > 8 else 0)
            fwd = 0.34 + 0.16 * math.sin(k * 1.9 + m)
            c = X * m * math.cos(a) - Y * math.sin(a)
            P = [o * (468 + L * t) + Z * (-70 + L * (fwd * 1.9 * t - fwd * 0.9 * t * t)) + c * 46 * math.sin(2.4 * t + k) * t for t in np.linspace(0, 1, 9)]
            P = [p if np.linalg.norm(p) < 1120 else W.unit(p) * 1120 for p in P]
            f = B.Body(B.path(P, 40), [(0, 50), (0.25, 56), (0.7, 46), (0.93, 34), (1, 14)], back=Z)
            w.part = "finger"
            f.lay(w, 11, 38, lambda s, q, i, j: W.BLUE if i % 4 == 3 else STAR, thick=22, stagger=0.5)
            w.part = "bead"                              # the domes it feels with, on the side that touches things
            for i in range(9):
                s = 0.08 + 0.1 * i
                for q in (-0.75, 0.0, 0.75):
                    if (i + (q == 0)) % 2:
                        w.plate(f.at(s, q, 15), f.out(s, q), f.frame(s)[1], (21, 20, 21), CLAW)
    w.part = "nostril"
    for r, n in ((452, 40),):
        w.ring(Z * -150, Z, r, 34, 26, n, lambda k, c: W.BLUE if k % 2 else STAR)


def mole(w):
    w.part = "velvet"
    B.tufts(w, HEAD, 25, 74, FUR, along=1, out=0.16, thick=9, skip=lambda s, f, i, k: np.linalg.norm(HEAD.at(s, f, 20)) > 1130, seed=1)
    for m in (-1, 1):
        w.part = "eye"                                   # hardly there at all
        p, o = HEAD.at(0.30, m * 0.85, 14), HEAD.out(0.30, m * 0.85)
        w.ring(p + o * 4, o, 21, 22, 15, 6, W.BLUE, face="axis")
        w.part = "whisker"
        for k in range(7):
            a = HEAD.at(0.10 + 0.03 * (k % 3), m * (0.75 + 0.25 * k), 6)
            g = W.unit(HEAD.out(0.12, m * (0.75 + 0.25 * k)) + Z * 0.8)
            w.rod([a + g * 210 * t + Z * 40 * t * t for t in np.linspace(0, 1, 6)], 7, 7, 44, CLAW, normal=Z)
        hand(w, m)


def hand(w, m):
    """Turned palm outwards, broad as a spade, with five claws."""
    c = at(m * 800, -400, 130)
    n = W.unit(X * m * 0.50 + Z * 0.78 + Y * 0.12)          # the palm faces out of the tunnel
    g = W.unit(X * m * 0.42 + Y * 0.72 - Z * 0.2)
    g = W.unit(g - n * (g @ n))
    s = np.cross(n, g)
    w.part = "arm"
    B.Body(B.path([HEAD.at(0.45, m * 1.95, -40), at(m * 640, -470, -330), c - g * 90], 40), [(0, 150), (0.5, 122), (1, 96)]).lay(w, 9, 56, FUR, thick=11, stagger=0.5)
    w.part = "palm"
    palm = B.Body(lambda t: c + g * (-130 + 270 * t), [(0, 96), (0.4, 196), (0.8, 204), (1, 150)], [(0, 60), (0.5, 58), (1, 40)], back=n)
    palm.lay(w, 7, 46, lambda t, f, i, k: CLAW if abs(f) < 1.2 else FUR, thick=12, stagger=0.5)
    for k in range(5):
        a = (k - 2) * 0.27
        q = W.unit(g * math.cos(a) + s * math.sin(a))
        r = c + g * 110 + s * (k - 2) * 78
        w.part = "digit"
        w.rod([r + q * L for L in (0, 34, 68)], 68, 52, 36, FUR, normal=n)
        w.part = "claw"
        L = 270 - 18 * abs(k - 2)
        P = [r + q * (74 + L * t) + n * 46 * math.sin(math.pi * 0.5 * t) for t in np.linspace(0, 1, 8)]
        P = [p if np.linalg.norm(p) < 1140 else W.unit(p) * 1140 for p in P]
        w.rod(P, 66, 30, 38, CLAW, normal=n, taper=lambda t: 1.15 - 0.95 * t)


def earth(w):
    """Roots through the roof, worms through the walls, stones in between."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 240, 0.16):                  # roots, forking as they come down
        if d @ Y < 0.10 or d @ Z > 0.25 or n >= 15:
            continue
        P, p, g = [], d * 1140, W.unit(-d + rng.normal(size=3) * 0.45)
        for i in range(24):
            P.append(p)
            g = W.unit(g + rng.normal(size=3) * 0.20 - Y * 0.05)
            r = np.linalg.norm(p)
            if r < 600:
                g = W.unit(g - W.unit(p) * min(0, g @ W.unit(p)))
            p = p + g * 34
            if np.linalg.norm(p) > 1150:
                break
        ok = 0
        while ok < len(P) and rm.free(P[ok], 34, 10):
            ok += 1
        if ok < 9:
            continue
        P = P[:ok]
        w.part = "root"
        w.rod(P, 38, 34, 44, CLAW, normal=X, taper=lambda t: 1.25 - 1.0 * t)
        for i in range(5, ok - 2, 4):
            a = W.unit(rng.normal(size=3) + W.unit(P[i + 1] - P[i]))
            Q = [P[i] + a * 26 * j - Y * 3 * j * j for j in range(6)]
            if rm.free(Q[-1], 20, 8):
                w.rod(Q, 13, 12, 34, CLAW, normal=X, taper=lambda t: 1.1 - 0.8 * t)
        w.sow(P[-1] - W.unit(d) * 14, -d, W.LEDGE)
        rm.see()
        n += 1
    n = 0
    for d in D.scatter(rng, 200, 0.2):                   # worms, going
        if n >= 18:
            break
        if d @ Z > 0.62:
            continue
        u, v = W.tangent_pair(d)
        ph, R = rng.uniform(0, math.tau), rng.uniform(820, 960)
        g = u * math.cos(ph) + v * math.sin(ph)
        s = np.cross(d, g)
        P = [B.over(d, g, 0.62 * (t - 0.5), R + 190 * max(0, t - 0.62) * 2.2) + s * 62 * math.sin(7 * t + ph) for t in np.linspace(0, 1, 40)]
        if not all(rm.free(p, 42, 12) for p in P[::4]):
            continue
        w.part = "worm"
        b = B.Body(B.path(P), [(0, 9), (0.08, 25), (0.3, 30), (0.42, 38), (0.5, 38), (0.54, 30), (0.93, 24), (1, 8)])
        b.lay(w, 24, 32, lambda t, f, i, k: W.BLUE if 9 < i < 12 else STAR, thick=14, stagger=0.5)
        w.sow(b.at(0.45, math.pi, 12), -d, W.BASKET)
        rm.see()
        n += 1
    w.part = "clod"                                      # earth thrown up by the digging
    n = 0
    for d in W.fibonacci(420):
        p = d * (1090 - 120 * ((n * 0.618) % 1) ** 2)
        if n >= 175 or not rm.free(p, 52, 10) or d @ Z > 0.74 or (d @ Z > 0.3 and np.linalg.norm(p) < 1070):
            continue
        a = W.unit(rng.normal(size=3))
        z = rng.uniform(34, 66)
        for q in range(3):
            o = W.unit(rng.normal(size=3))
            w.plate(p + o * z * 0.45, o, W.tangent_pair(o)[0], (z, z * 0.6, z * rng.uniform(0.8, 1.2)), W.BLUE if q == 2 and n % 3 == 0 else FUR if n % 3 == 0 else CLAW)
        n += 1


def build(w):
    star(w)
    mole(w)
    earth(w)
    B.first(w, "eye", "digit", "bead")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(640, 1040))
    B.plots(w, W.WATER, 9, air=(560, 1040))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1170 + X * 160 + Y * 160).tolist(), "target": (-Y * 40).tolist(), "fov": 108},
    "side": {"pos": (X * 960 + Z * 620 + Y * 260).tolist(), "target": (-Z * 120 - Y * 60).tolist(), "fov": 98},
    "fingers": {"pos": (Z * 640 + Y * 700 + X * 260).tolist(), "target": (X * 60 - Y * 60).tolist(), "fov": 84},
    "hand": {"pos": (Z * 900 - Y * 420 + X * 120).tolist(), "target": at(560, -220, 80).tolist(), "fov": 92},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("StarMole", "Time"), ("StarMole", "Mass"), ("Isopod", "Mass"), ("Centipede", "Time"), ("Rootvole", "Space"), ("Cicada", "Charge"))]
HIVES = []
