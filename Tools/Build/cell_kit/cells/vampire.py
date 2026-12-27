"""A vampire squid turning itself inside out, with the core under its cloak.

It has no ink, because where it lives there is no light to hide from. It puts its cloak over its head instead, and glows at the edges.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "vampire"
SEED = 443
NAME = "Inside Out"
DESCRIPTION = "A vampire squid is pulling its cloak over its own head, with the core inside. Eight arms hold the web open like the ribs of an umbrella, each lined with soft spikes and lit at the tip. Fly in under the web, from arm to arm, and out over the hem."
PARTS = {"nucleus": "Treasurechest", "membrane": "Hauntedhouse", "cytoplasm": ("Copepod", "layers"), "sky": "Flukes"}
ORIGIN = {
    "maker": "a living squid that is not one, a kilometre down, in water with almost no breath in it",
    "today": "a creature lives on what it catches",
    "needs": "a creature of the poorest water: it hunts nothing, lives on what drifts down, hardly moves, and hides by turning its own dark lining outward",
}
Y = W.unit(np.array([0.42, 0.88, 0.22]))                                    # out of the top of the head
Z = W.unit(np.array([-0.30, 0.0, 0.95]) - Y * (np.array([-0.30, 0.0, 0.95]) @ Y))
X = np.cross(Y, Z)
WEB, ARM, LIGHT = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
ARMS = 8


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def rib(k, t):
    """Arm `k`, from over the core (t = 0) down and out, with the tip curling back up (t = 1)."""
    a = 2 * math.pi * (k + 0.5) / ARMS + 0.10 * math.sin(3 * t + k % ARMS)
    th = 0.42 + 1.95 * t
    r = 560 + 440 * t ** 1.15 + 30 * math.sin(2 * (k % ARMS))
    if t > 0.80:
        r += 330 * (t - 0.80) ** 1.2
        th -= 1.6 * (t - 0.80) ** 1.3
    return hold((X * math.sin(a) + Z * math.cos(a)) * math.sin(th) * r + Y * math.cos(th) * r, 500, 1112)


def web(f, t):
    """The web `f` arms round and `t` down: between two arms it sags in toward the core."""
    k = math.floor(f)
    u = f - k
    p0, p1 = rib(k, t), rib(k + 1, t)
    r = (np.linalg.norm(p0) * (1 - u) + np.linalg.norm(p1) * u) * (1 - 0.13 * math.sin(math.pi * u) * t)
    return W.unit(p0 * (1 - u) + p1 * u) * max(496, r)


def cloak(w):
    rows = 21
    for k in range(ARMS):
        for i in range(rows):
            t = 0.03 + 0.74 * (i + 0.5) / rows
            wide = np.linalg.norm(web(k + 0.55, t) - web(k + 0.45, t)) * 10
            m = max(2, int(round(wide / 47)))
            for q in range(m):
                u = 0.06 + 0.88 * (q + 0.5) / m
                if t > 0.77 - 0.17 * math.sin(math.pi * u):                  # the scallop
                    continue
                p = web(k + u, t)
                g = W.unit(web(k + u, t + 0.01) - web(k + u, t - 0.01))
                s = W.unit(web(k + u + 0.01, t) - web(k + u - 0.01, t))
                w.part = "web"
                w.plate(p, np.cross(g, s), g, (wide * 0.88 / m * 0.86, 13, 37), W.BLUE if i % 7 == 6 else WEB)
        w.part = "hem"
        H = [web(k + u, 0.785 - 0.17 * math.sin(math.pi * u)) for u in np.linspace(0.05, 0.95, 26)]
        w.rod(W.resample(np.array(H), 40), 34, 36, 37, LIGHT, normal=W.unit)


def arms(w):
    for k in range(ARMS):
        P = W.resample(np.array([rib(k, t) * 1.012 for t in np.linspace(0.0, 1.0, 70)]), 33)
        n = len(P)
        for i in range(1, n - 1):
            s = i / n
            o, g = W.unit(P[i]), W.unit(P[i + 1] - P[i - 1])
            x = W.unit(np.cross(o, g))
            r = 40 * (1 - 0.72 * s)
            w.part = "arm"
            for j in range(5):                                               # a half round, on the outside
                b = (j - 2) * 0.72
                d = o * math.cos(b) + x * math.sin(b)
                w.plate(P[i] + d * r, d, g, (r * 0.62, 13, 31), W.BLUE if i % 6 == 0 else ARM)
            if i % 2 == 0 and s < 0.93:                                      # soft spikes, in pairs, pointing in
                w.part = "cirrus"
                L = 78 * math.sin(math.pi * min(1, 0.12 + s)) ** 0.5
                for h in (-1, 1):
                    d = W.unit(-o + x * h * 0.62)
                    Q = [P[i] + d * e for e in np.linspace(20, 20 + L, 4)]
                    if np.linalg.norm(Q[-1]) > 486:
                        w.rod(Q, 15, 13, L / 3 * 0.92, ARM, normal=g, taper=lambda u: 1.2 - 0.75 * u)
        w.part = "light"                                                     # the lamp at the tip
        g = W.unit(P[-1] - P[-3])
        for i, r in enumerate((16, 27, 27, 14)):
            c = P[-1] + g * (4 + 23 * i)
            if np.linalg.norm(c) < 1130:
                w.ring(c, g, r, 23, 17, (5, 8, 8, 5)[i], LIGHT)
        w.sow(P[n // 2] * 1.06, W.unit(P[n // 2]), W.CLIMB)


def crown(w):
    """The mantle above, two great eyes, two fins like ears, and the lights on its back that close like lids."""
    m_ = B.Body(B.path([at(0, 560, 0), at(0, 740, -20), at(0, 930, -50), at(0, 1080, -80)], 40), [(0, 300), (0.35, 262), (0.7, 190), (1, 40)])

    def spot(s, d):
        """The angle on the mantle at `s` that faces direction `d`."""
        return max(np.linspace(-math.pi, math.pi, 73), key=lambda f: m_.out(s, f) @ d)
    for m in (-1, 1):
        f = spot(0.12, W.unit(X * m * 0.72 + Z * 0.69))
        q0, o = m_.at(0.12, f, 4), m_.out(0.12, f)
        w.part = "eye"
        w.plate(q0 + o * 66, o, Y, (44, 16, 44), W.BLUE)
        for i, r in enumerate((44, 70, 96, 118)):
            w.ring(q0 + o * (54 - 14 * i), o, r, 23, 18, (11, 15, 19, 22)[i], (LIGHT, LIGHT, W.BLUE, ARM)[i], face="axis")
        w.part = "fin"
        f = spot(0.5, X * m)
        for i in range(8):
            t = (i + 0.5) / 8
            root = m_.at(0.42 + 0.34 * t, f, 6)
            o = W.unit(X * m + Y * (0.95 - 0.7 * t))
            L = 250 * math.sin(math.pi * (0.16 + 0.76 * t))
            w.rod([hold(root + o * e - Z * 0.0008 * e * e, 500, 1128) for e in np.linspace(8, L, 6)], 30, 14, L / 5 * 0.94, W.BLUE if i % 3 == 0 else ARM, normal=Z, taper=lambda u: 1.15 - 0.3 * u)
        w.part = "lid"
        f = spot(0.6, W.unit(Z + X * m * 0.45))
        q, o = m_.at(0.60, f, 8), m_.out(0.60, f)
        for i, r in enumerate((14, 34)):
            w.ring(q + o * (18 - 9 * i), o, r, 19, 15, (5, 11)[i], LIGHT, face="axis")
    w.part = "mantle"
    B.tufts(w, m_, 16, 45, lambda s, f, i, q: W.BLUE if (3 * i + q) % 13 == 0 else ARM, along=1, out=0.03, long=1.02, thick=14, seed=5)


def snow(w):
    """What it lives on: flakes of it, falling past. The way in from below is left clear."""
    rm = D.Room(w)
    w.part = "snow"
    n = 0
    for i, d in enumerate(W.fibonacci(120)):
        c = d * (1040 + 60 * math.sin(i * 1.3))
        if d @ W.unit(at(120, -920, 380)) > 0.72 or d @ Y > 0.45 or not rm.free(c, 44, 4):
            continue
        x, y = W.tangent_pair(d)
        for j in range(6):
            g = x * math.cos(1.047 * j + i) + y * math.sin(1.047 * j + i)
            w.rod([c + g * e for e in (10, 26, 44 + 10 * (i % 3))], 11, 11, 17, LIGHT if j % 3 == 0 else W.BLUE, normal=d)
        if n % 6 == 0:
            w.sow(c - d * 30, -d, W.CLIMB)
        n += 1


def build(w):
    crown(w)
    arms(w)
    cloak(w)
    snow(w)
    B.first(w, "eye", "light", "lid", "fin", "cirrus", "arm", "hem", "web")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(60, -800, 760).tolist(), "target": at(0, 40, 0).tolist(), "fov": 108},
    "under": {"pos": at(300, -1040, -200).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "eye": {"pos": at(420, 480, 930).tolist(), "target": at(60, 560, 0).tolist(), "fov": 92},
    "side": {"pos": at(1100, 60, 160).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "VenusBasket", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Anglerfish", "Mass"), ("Copepod", "Time"), ("Siphon", "Space"), ("Krill", "Charge"))]
HIVES = []
