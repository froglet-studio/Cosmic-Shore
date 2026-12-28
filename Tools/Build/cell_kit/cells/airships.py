"""Airships, from the bare ribs in the shed to the great ones leaving.

Nearly all of an airship is nothing at all, held in shape: hoops, long girders from nose to tail, and a skin stretched over them. One here has
not been given its skin yet and one is having it put on, so it can be seen how the nothing is kept in.
"""
import math

import numpy as np

import land
import world as W

KEY = "airships"
SEED = 1033
NAME = "Lighter Than Air"
DESCRIPTION = "Great airships leave their masts and swing out over the field, with biplanes hurrying round them. Fly in at the nose of the one that has no skin yet, run the whole length of it between the hoops, and come out through the tail."
ORIGIN = {
    "maker": "a drifter that grows a cage first and then learns to fill it",
    "today": "jellies here hang by their own swimming (ECOSYSTEM 15)",
    "needs": "a body that floats because of what it holds",
}
H = W.frame([0.36, 0.44, 0.82], [0.9, -0.2, -0.3])
G0 = 456.0
# where its middle is, which way it goes, how far from the core, how large, how much of its skin it has
FLEET = [((1, 0.15, 0.1), 0.4, 880, 1.22, 1.0), ((-0.55, 0.85, 0.05), 2.0, 830, 1.0, 0.0), ((-0.5, -0.8, 0.3), 3.4, 900, 1.1, 0.5),
         ((0.1, 0.2, 1), 5.0, 850, 1.05, 1.0), ((0.15, -0.25, -1), 0.9, 870, 1.15, 1.0), ((0.35, 0.75, -0.62), 2.6, 1010, 0.6, 1.0), ((0.45, -0.85, 0.45), 4.1, 690, 0.55, 1.0)]
SHIPS = []
for d, turn, r, f, skin in FLEET:
    d = W.unit(H @ np.array(d, float))
    a, b = W.tangent_pair(d)
    SHIPS.append((d * r, W.unit(a * math.cos(turn) + b * math.sin(turn)), d, f, skin))
HALF, FAT = 225.0, 62.0


def girth(t):
    """The width of the hull at t, from -1 at the tail to 1 at the nose: round in front, drawn out behind."""
    return FAT * (max(0.0, 1 - max(0, t - 0.15) ** 2 / 0.7225) ** 0.5 if t > 0.15 else max(0.0, 1 - ((0.15 - t) / 1.17) ** 2.3))


def airship(w, k):
    c, go, up, f, skin = SHIPS[k]
    s = np.cross(up, go)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    P, N = 12, 14
    at = lambda t, e, more=0.0: c + go * t * HALF * f + (s * math.cos(e) + up * math.sin(e)) * (girth(t) + more) * f
    T = np.linspace(-0.97, 0.97, N + 1)
    for j in range(N):                                           # hoops and long girders wherever there is no skin
        t0, t1 = T[j], T[j + 1]
        tm = (t0 + t1) / 2
        clad = skin == 1.0 or skin > 0 and tm > 0.05
        for i in range(P):
            e0, em, e1 = math.tau * i / P, math.tau * (i + 0.5) / P, math.tau * (i + 1) / P
            q = at(tm, em)
            along = at(t1, em) - at(t0, em)
            wide = np.linalg.norm(at(tm, e1) - at(tm, e0))
            n = np.cross(along, at(tm, e1) - at(tm, e0))
            n = n if n @ (q - c - go * ((q - c) @ go)) > 0 else -n
            if clad:
                band = j in (3, 10) or i in (2, 3) and 4 < j < 9
                w.part = "skin"
                w.plate(q, n, along, (wide * 0.90, 4.5, np.linalg.norm(along) * 0.92), team if band else W.BLUE)
            else:
                w.part = "girder"
                p, r = at(t0, e0), at(t1, e0)
                g = r - p
                w.plate((p + r) / 2, (p + r) / 2 - c - go * (((p + r) / 2 - c) @ go), g, (7, 7, np.linalg.norm(g) * 0.80), W.BLUE)
                w.part = "hoop"
                if girth(t0) > 14:
                    m = at(t0, em, -1)
                    w.plate(m, go, at(t0, e1) - at(t0, e0), (8, 6, np.linalg.norm(at(t0, e1) - at(t0, e0)) * 0.78), team if j % 3 else other)
    if skin < 1.0:                                               # the bags of gas inside, a few already filled
        w.part = "bag"
        for j in ((3, 5) if skin == 0 else (3, 4)):
            tm = (T[j] + T[j + 1]) / 2
            m = c + go * tm * HALF * f
            for q in W.fibonacci(26):
                w.plate(m + q * girth(tm) * 0.60 * f, q, W.tangent_pair(q)[0], (15 * f, 4, 15 * f), other)
    for i in range(4):                                           # fins, with the rudder hung a little to one side
        e = math.tau * (i + 0.5) / 4
        o = s * math.cos(e) + up * math.sin(e)
        n = np.cross(o, go)
        w.part = "fin"
        for t, h, l in ((-0.80, 40, 46), (-1.0, 50, 25)):
            w.plate(c + go * t * HALF * f + o * (girth(t) + h / 2 + 11) * f, n + (0.25 * go if t < -0.9 else 0), o, (l * f, 5 * f, h * f), team if t < -0.9 else W.BLUE)
    w.part = "cabin"                                             # the gondola, a room with windows
    m = c - up * (FAT + 15) * f + go * 60 * f
    for i in range(4):
        for z in (1, -1):
            w.plate(m + go * (i - 1.5) * 20 * f + s * z * 12 * f, s * z, go, (15 * f, 4, 17 * f), other if i % 2 else W.BLUE)
        w.plate(m + go * (i - 1.5) * 20 * f - up * 11 * f, up, go, (21 * f, 4, 18.5 * f), W.BLUE)
    w.plate(m + go * 45 * f, go + 0.4 * up, s, (15 * f, 4, 21 * f), other)
    for t, z in ((-0.35, 1), (-0.35, -1), (0.12, 1), (0.12, -1)):          # engines out on struts
        q = c + go * t * HALF * f - up * 46 * f + s * z * 72 * f
        w.part = "engine"
        w.plate(q, up, go, (15 * f, 15 * f, 34 * f), team)
        w.plate(q - s * z * 15 * f + up * 9 * f, up, s * z - 0.7 * up, (5 * f, 5 * f, 17 * f), W.BLUE)
        for b in range(3):
            e = math.tau * b / 3 + t + z
            o = s * math.cos(e) + up * math.sin(e)
            w.plate(q - go * 21 * f + o * 17 * f, go + 0.5 * np.cross(go, o), o, (7 * f, 3, 27 * f), other)
    for z in (-1, 1):                                            # ropes let go, trailing from the nose
        w.part = "rope"
        p = [c + go * (HALF * 0.93 - 40 * u) * f + s * z * (16 + 26 * u) * f - up * (26 + 170 * u - 40 * u * u) * f for u in np.linspace(0, 1, 30)]
        w.rod(p, 4, 4, 23, W.BLUE, normal=s, fill=0.9)


def biplane(w, c, go, up, k, f=1.0):
    go = W.unit(go - up * (go @ up))
    bank = 0.6 * math.sin(2.7 * k)
    s0 = np.cross(up, go)
    up = W.unit(up + bank * s0)
    s = np.cross(up, go)
    team, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    w.part = "plane"
    w.plate(c, up, go, (13 * f, 14 * f, 38 * f), W.BLUE)
    w.plate(c - go * 34 * f + up * 2 * f, up, go, (8 * f, 9 * f, 28 * f), W.BLUE)
    for h in (-9, 19):
        for z in (1, -1):
            w.plate(c + go * 8 * f + up * h * f + s * z * 30 * f, up, s, (20 * f, 3.5, 46 * f), team)
    for z in (1, -1):
        w.plate(c + go * 8 * f + up * 5 * f + s * z * 42 * f, s, up, (4, 4, 19 * f), W.BLUE)
        w.plate(c - go * 46 * f + s * z * 14 * f + up * 4 * f, up, s, (13 * f, 3, 19 * f), other)
    w.plate(c - go * 48 * f + up * 15 * f, s, up, (14 * f, 3, 17 * f), other)
    for b in range(2):
        e = 0.8 * k + math.pi * b
        o = s * math.cos(e) + up * math.sin(e)
        w.plate(c + go * 24 * f + o * 11 * f, go + 0.3 * np.cross(go, o), o, (5 * f, 3, 18 * f), other)
    w.part = "smoke"
    for i in range(7):                                           # the turn it has just flown
        q = 0.17 * (i + 1)
        w.plate(c - go * (62 + 26 * i) * f - s * 140 * bank * q * q * f, up, go + s * bank * q, (9 - 0.7 * i, 5, 19 - i), team if i % 2 == 0 else W.BLUE)


def field(w):
    """The landing ground: hangars, masts, painted rings, and strips of mown grass."""
    M = [W.unit(H @ d) for d in W.fibonacci(12)]
    sheds, masts = M[0::3], M[1::3] + M[2::3]
    keep = np.array(M)
    for j in range(38):
        la = math.pi * ((j + 0.5) / 38 - 0.5)
        n = max(4, round(math.tau * math.cos(la) * G0 / 37))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            if any(abs(math.acos(min(1, max(-1, d @ m))) * G0 - q) < 20 for m in masts for q in (62, 118)):
                continue
            w.part = "grass"
            w.plate(d * (G0 - 8 + 3 * (j // 3 % 2)), d, t, (32, 7, 34), W.BLUE)
            if (i * 5 + j * 7) % 61 == 0:
                w.sow(d * G0, d, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])
    for k, d in enumerate(masts):
        a, b = W.tangent_pair(d)
        team = W.TEAMS[k % 3]
        w.part = "ring"
        for R, wide in ((62, 15), (118, 11)):
            w.rod([W.unit(d * G0 + (a * math.cos(e) + b * math.sin(e)) * R) * (G0 - 3) for e in np.linspace(0, math.tau, 80)], wide, 6, 25, team, normal=lambda q: q, fill=0.88)
        w.part = "mast"
        tall = 178
        for i in range(4):
            e = math.tau * (i + 0.5) / 4
            o = a * math.cos(e) + b * math.sin(e)
            w.rod([d * (G0 - 8) + o * 30, d * (G0 + tall) + o * 7], 6, 6, 38, team, normal=o, fill=0.93)
        for i in range(5):
            h, R = 18 + 34 * i, 30 - 23 * (18 + 34 * i) / (tall + 8)
            for m in range(4):
                e = math.tau * m / 4
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (G0 - 8 + h) + o * R * 0.707, o, np.cross(d, o), (4, 4, R * 1.41 * 0.62), W.BLUE)
        w.plate(d * (G0 + tall + 9), d, a, (22, 9, 22), W.TEAMS[(k + 1) % 3])
        for i in range(4):                                       # a sock to show the wind
            w.plate(d * (G0 + tall + 26) + a * (12 + 14 * i), b, a, (13 - 2 * i, 13 - 2 * i, 12), W.TEAMS[(k + 1) % 3] if i % 2 == 0 else W.BLUE)
        w.plate(d * (G0 + tall + 24), a, d, (4, 4, 21), W.BLUE)
    for k, d in enumerate(sheds):                                # a hangar is a row of arches, open at both ends
        a, b = W.tangent_pair(d)
        g = a * math.cos(1.1 * k) + b * math.sin(1.1 * k)
        s = np.cross(d, g)
        team = W.TEAMS[k % 3]
        for j in range(7):
            m = d * (G0 - 26) + g * (j - 3) * 38
            for i in range(11):
                e = math.pi * (i + 0.5) / 11
                o = s * math.cos(e) + d * math.sin(e)
                n = W.unit(s * math.cos(e) / 98 + d * math.sin(e) / 128)
                w.part = "shed"
                w.plate(m + s * 98 * math.cos(e) + d * 128 * math.sin(e), n, g, (28, 6, 35), team if j in (0, 6) else W.TEAMS[(k + 1) % 3] if j % 2 == 0 and i in (3, 7) else W.BLUE)


def build(w):
    for k in range(len(SHIPS)):
        airship(w, k)
    n = 0
    for m, d in enumerate(W.fibonacci(44) @ H.T):
        c = d * (640 + 400 * ((m * 0.618) % 1.0))
        if any(abs((c - p) @ g) < (HALF + 60) * f and np.linalg.norm((c - p) - g * ((c - p) @ g)) < 135 * f for p, g, _, f, _ in SHIPS) or n > 21:
            continue
        a, b = W.tangent_pair(d)
        biplane(w, c, a * math.cos(2.4 * m) + b * math.sin(2.4 * m), d, m)
        n += 1
    field(w)
    land.first(w, "skin", "girder", "hoop", "bag", "fin", "cabin", "engine", "plane", "mast", "shed", "ring", "rope", "smoke")


def by(k, x, y, z, tx=0.0, fov=88):
    c, go, up, f, _ = SHIPS[k]
    s = np.cross(up, go)
    return {"pos": (c + go * x + s * y + up * z).tolist(), "target": (c + go * tx).tolist(), "fov": fov, "up": up.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 22, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "great": by(0, 330, 260, 60),
    "bare": by(1, 150, -300, 90),
    "inside": by(1, 205, 0, 0, -200, 96),
    "half": by(2, -120, 330, -40),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Mindthecandles", "cytoplasm": ("Joinery", "streams"), "sky": "Fortymorepages"}
FLORA = [
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 7), ("Hare", "Space", 5), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5))]
HIVES = []
