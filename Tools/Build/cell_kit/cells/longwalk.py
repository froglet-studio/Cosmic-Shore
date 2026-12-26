"""A herd in one line, trunk to tail, winding from the top of the core to the bottom. The oldest leads and is the largest; each one
after is a little smaller, and the last is a calf that has to stretch.

Each animal is one team, with the lining of its ears in the next and its tusks and toes in blue. They are walking: the legs of
each are a step behind the legs of the one in front, so the stride runs down the line as a wave.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "longwalk"
SEED = 92
NAME = "The Long Walk"
DESCRIPTION = "A herd of elephants winds round and round the core, trunk to tail, from the great leader to the smallest calf. Run between their legs, or ride the line of their backs."
PARTS = {"nucleus": "Rootball", "membrane": "Constellation", "cytoplasm": ("Ash", "clumps"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living herd that has walked round the core so long that it has worn a road",
    "today": "a herd (Grazer) keeps loosely together and has no order",
    "needs": "a herd with a leader, where each follows the one before and the line closes up when one is lost",
}
POLE = W.unit(np.array([0.22, 0.94, -0.26]))
_X, _Y = W.tangent_pair(POLE)
TURNS = 2.75


def road(t):
    """The direction t of the way along the road, 0 at the leader."""
    h = 0.93 - 1.86 * t
    a = TURNS * math.tau * (t + 0.0)
    r = math.sqrt(1 - h * h)
    return POLE * h + (_X * math.cos(a) + _Y * math.sin(a)) * r


_T = np.linspace(0, 1, 4000)
_L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.array([road(t) for t in _T]), axis=0), axis=1))])


def along(x):
    """The direction x radians of road from the leader."""
    return road(float(np.interp(x, _L, _T)))


def elephant(w, x, G, team, step, first, calf, prev):
    """x: how far along the road; G: its size; prev: where the tail of the one in front hangs."""
    d = along(x)
    z = W.unit(along(x - 0.02) - along(x + 0.02))
    z = W.unit(z - d * (z @ d))
    b = np.cross(z, d)
    hip = 434 + 176 * G
    bend = lambda f: W.unit(d + z * f / hip)                 # the body follows the ground
    at = lambda f, s, h: bend(f * G) * (434 + h * G) + b * s * G
    ear = W.TEAMS[(W.TEAMS.index(team) + 1) % 3]
    w.part = "hide"
    body = B.Body(lambda s: at(118 - 236 * s, 0, 218 + 16 * math.sin(math.pi * s) - 14 * s), [(0, 42 * G), (0.14, 74 * G), (0.5, 92 * G), (0.85, 78 * G), (1, 44 * G)],
                  [(0, 48 * G), (0.14, 80 * G), (0.5, 92 * G), (0.85, 82 * G), (1, 50 * G)])
    body.lay(w, 9, 46 * G ** 0.6, lambda s, f, i, k: W.BLUE if i in (2, 6) and abs(f) < 0.5 else team, thick=9, stagger=0.5)
    for m in (-1, 1):                                        # legs, in the walk's own order: hind, fore, other hind, other fore
        for front in (0, 1):
            ph = step + (0 if m > 0 else math.pi) + (math.pi / 2 if front else 0)
            sw, lift = 34 * math.sin(ph), 26 * max(0, math.cos(ph))
            f0 = 78 if front else -80
            w.part = "leg"
            P = [at(f0, 50 * m, 158), at(f0 + sw * 0.35 + (10 if front else 14) * (lift > 4), 52 * m, 92 + lift * 0.4), at(f0 + sw, 52 * m, 20 + lift)]
            leg = B.Body(lambda s, C=B.bezier(P, 12): C[min(11, int(s * 11))] + (C[min(11, int(s * 11) + 1)] - C[min(11, int(s * 11))]) * ((s * 11) % 1), [(0, 32 * G), (0.6, 25 * G), (1, 29 * G)], back=z)
            leg.lay(w, 4, 32 * G ** 0.6, team, thick=8)
            for q in (-1, 0, 1):
                w.add(at(f0 + sw + 29, 52 * m + 17 * q, 11 + lift), W.frame(z + b * 0.4 * q, d), (14 * G, 13 * G, 12 * G), W.BLUE)
    w.part = "head"
    c = at(168, 0, 262)
    nod = 0.12 * math.sin(step)
    hz, ho = W.unit(z - d * (0.25 + nod)), W.unit(d + z * (0.25 + nod))
    g = lambda f, s, h: c + (hz * f + b * s + ho * h) * G
    for i, (f, wide, tall) in enumerate(((-34, 48, 56), (0, 56, 64), (32, 48, 56), (58, 32, 38))):
        n = max(7, int(math.pi * (wide + tall) * G / 40))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            w.plate(g(f, wide * math.sin(a), 6 + tall * math.cos(a) - 0.10 * f), b * math.sin(a) / wide + ho * math.cos(a) / tall + hz * 0.006 * f / 30, hz, (math.pi * (wide + tall) / n * 0.84 * G, 9, 30 * G), team)
    for m in (-1, 1):
        w.ring(g(40, 46 * m, 14), b * m + hz * 0.4, 9 * G, 8 * G, 8 * G, 6, W.BLUE, face="out")
        w.part = "ear"                                       # a great fan held out from the head, ribbed, its edge turned over
        out = W.unit(b * m * 0.86 - hz * 0.52)
        flap = 0.25 * math.sin(step + 1)
        face = W.unit(np.cross(out, ho) * m + ho * flap)
        root = g(-22, 52 * m, 14)
        for i in range(5):
            r = (24 + 27 * i) * G
            n = 3 + i
            for k in range(n):
                a = -1.32 + 2.25 * (k + 0.5) / n
                if i == 4 and k == 0:
                    continue
                o = W.unit(out * math.cos(a) + ho * math.sin(a))
                dip = -0.0011 * r * r / G * (0.6 + 0.5 * math.sin(2 * a))
                w.plate(root + o * r + face * dip, face + o * 0.12 * i, o, (2.25 / n * r * 0.86, 8, 24 * G), W.BLUE if i == 4 and k % 2 else (ear if i < 4 else team))
        w.part = "tusk"
        long = (0.35 if calf else 1.0) * (1.35 if first else 1)
        T = B.bezier([g(56, 22 * m, -30), g(92, 27 * m, -62), g(130 * (0.6 + 0.4 * long), 30 * m, -66 + 8 * long), g(100 + 66 * long, 20 * m, -36 + 28 * long)], 14)
        w.rod(T, 15 * G, 15 * G, 21 * G, W.BLUE, normal=b, taper=lambda t: 1.15 - 0.7 * t)
        w.part = "head"
    w.part = "trunk"
    s0 = g(66, 0, -6)
    if first:                                                # the leader's is thrown up
        P = [s0, g(120, 0, -20), g(150, 0, -110), g(215, 0, -80), g(205, 10, 60), g(190, 14, 130), g(240, 10, 150)]
    else:
        P = [s0, g(104, 0, -22), g(104, 0, -120), prev - z * 34 * G - d * 46 * G, prev - z * 14 * G, prev]
    C = B.bezier(P, 40)
    tr = B.Body(lambda s: C[min(39, int(s * 39))] + (C[min(39, int(s * 39) + 1)] - C[min(39, int(s * 39))]) * ((s * 39) % 1), [(0, 25 * G), (0.4, 16 * G), (1, 9 * G)], back=b)
    tr.lay(w, max(7, int(tr.length(40) / (24 * G ** 0.5))), 17 * G ** 0.5, lambda s, f, i, k: W.BLUE if i % 5 == 4 else team, thick=6)
    w.part = "tail"
    tip = at(-172, 0, 150)
    w.rod(B.bezier([at(-120, 0, 236), at(-160, 0, 236), at(-168, 0, 190), tip], 10), 10 * G, 10 * G, 21 * G, team, normal=b)
    w.add(tip - d * 13 * G, W.frame(d, z), (17 * G, 15 * G, 26 * G), W.BLUE)
    if G > 0.8:
        w.sow(at(0, 0, 326), d, W.LEDGE)
    return tip


def herd(w):
    n = 17
    x, prev, feet = 0.42, None, []
    for k in range(n):
        G = 1.22 - 0.44 * (k / (n - 1)) if k < n - 1 else 0.52
        if k in (4, 9):
            G *= 0.66                                        # two young ones walk between their elders
        if k:
            x += (0.40 if k < n - 1 else 0.37) * (G + last) * 0.92
        if x > _L[-1] - 0.05:
            break
        prev = elephant(w, x, G, W.TEAMS[k % 3], 1.15 * k, k == 0, k == n - 1 or k in (4, 9), prev)
        last = G
        feet.append(x)
    return feet


def ground(w):
    """The road they have worn: a flat paved strip between two low banks, and long grass combed over on either side."""
    w.part = "road"
    X = np.arange(0.1, _L[-1] - 0.1, 0.062)
    for i, x in enumerate(X):
        d, z = along(x), W.unit(along(x + 0.02) - along(x - 0.02))
        b = np.cross(d, z)
        for m in (-1, 1):
            w.plate(W.unit(d + b * 0.225 * m) * 435, d - b * m * 0.7, z, (22, 10, 24), W.TEAMS[(i // 11) % 3] if i % 11 else W.BLUE)
    roads = np.array([along(x) for x in np.arange(0.02, _L[-1] - 0.02, 0.03)])
    w.part = "grass"
    rng = np.random.default_rng(SEED)
    lean = D.wander(5, 1.4, lean=POLE)
    for k, d in enumerate(D.scatter(rng, 330, 0.098, ok=lambda d: (roads @ d).max() < math.cos(0.30))):
        g = lean(d)
        t = W.TEAMS[int((d @ POLE + 1) * 3.2) % 3]
        for q in range(3):
            h = (54, 82, 40)[q] * rng.uniform(0.8, 1.5)
            a = W.unit(g + np.cross(d, g) * (q - 1) * 0.8)
            c = d * 421 + a * 7
            w.rod([c + d * 5, c + d * h * 0.55 + a * h * 0.12, c + d * h * 0.9 + a * h * 0.55], 10, 6, 27, t if q else W.BLUE, normal=a, taper=lambda s: 1.2 - 0.7 * s)
        if k % 6 == 0:
            q = W.unit(d + g * 0.05)
            w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 6 % 2])


def egrets(w):
    """White birds that go with the herd: a loose stream of them over the line."""
    w.part = "egret"
    rng = np.random.default_rng(SEED + 2)
    rm = D.Room(w)
    for k in range(150):
        x = 0.2 + k * (_L[-1] - 0.4) / 150
        d0, z = along(x), W.unit(along(x - 0.02) - along(x + 0.02))
        d = W.unit(d0 + np.cross(z, d0) * rng.uniform(-0.5, 0.5))
        p = d * rng.uniform(800, 1110)
        if not rm.free(p, 60, 30):
            continue
        z = W.unit(z - d * (z @ d))
        b, beat, t = np.cross(z, d), 0.75 * math.sin(2.2 * k), W.TEAMS[k // 4 % 3]
        w.add(p, W.frame(z, d), (15, 14, 40), W.BLUE)
        w.add(p + z * 31 + d * 5, W.frame(z, d), (8, 8, 19), t)
        for m in (-1, 1):
            for i in range(3):
                r = 17 + 25 * i
                w.plate(p + b * m * r + d * beat * r * 0.55 - z * 5 * i, d - b * m * beat * 0.6, b * m + d * beat * 0.55 - z * 0.2, (30 - 6 * i, 5, 22), t)


def build(w):
    herd(w)
    ground(w)
    egrets(w)
    B.first(w, "tusk", "trunk", "head")
    B.plots(w, W.LEDGE, 8, parts=("hide",))
    B.plots(w, W.BASKET, 9, air=(560, 760))
    B.plots(w, W.WATER, 9, air=(850, 1090))
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    D.paint(w, hide=W.TEAMS[1], head=W.TEAMS[1], trunk=W.TEAMS[1], tail=W.TEAMS[1], ear=W.TEAMS[2], leg=W.TEAMS[2], egret=W.TEAMS[0], road=W.TEAMS[0], grass=W.TEAMS[0])
    room.open_starts(w)


_l = along(0.42)
_z = W.unit(along(0.40) - along(0.44))
_e = along(5.2)
_f = W.unit(along(5.18) - along(5.22))
SHOTS = {
    "whole": {"pos": (W.unit(_e + POLE * 0.55) * 1240).tolist(), "target": (POLE * 60).tolist(), "fov": 84},
    "line": {"pos": (W.unit(_e + _f * 0.75 + np.cross(_e, _f) * 0.42) * 760).tolist(), "target": (_e * 640).tolist(), "fov": 84},
    "leader": {"pos": (W.unit(_l + _z * 0.62 + np.cross(_l, _z) * 0.55) * 940).tolist(), "target": (_l * 700).tolist(), "fov": 74},
    "legs": {"pos": (W.unit(_e + _f * 0.62) * 540).tolist(), "target": (_e * 540).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Ocotillo", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Space"), ("Elephant", "Mass"), ("Elephant", "Time"), ("Bee", "Time"), ("Toucan", "Charge"), ("Dragonfly", "Time"))]
HIVES = []
