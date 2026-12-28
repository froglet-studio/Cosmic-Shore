"""One water bear, as long as half the world, walking round the core over a cushion of moss. The body is a hollow tunnel in rolls, open at the
seams between them, with the gut hung down the middle of it. Four pairs of stub legs end in claws that hold the moss. Its round mouth is open,
with the two needles inside. A shed skin with last week's eggs still in it stands behind.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W

KEY = "waterbear"
SEED = 1773
NAME = "Water Bear"
DESCRIPTION = "A water bear the size of a mountain range is strolling round the core. Fly in at its round mouth, past the two needles, down the whole length of it beside the gut, and out through a fold. Its old skin stands behind it, full of eggs."
PARTS = {"nucleus": "Cannotreach", "membrane": "Onlyashower", "cytoplasm": ("Pond", "streams"), "sky": "Gullet"}
ORIGIN = {
    "maker": "the water bear itself, alive and in no hurry",
    "today": "the world lays it whole, in the middle of a step; the moss it walks on grows and is grazed",
    "needs": "a giant that can dry up into a barrel when nothing feeds it, and walk off again when something does",
}
HIDE, MOSS, INSIDE = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]      # the body; what it walks on; its gut, claws and eggs
UP0, GO0 = W.unit([0.25, 0.90, 0.35]), None
GO0 = W.unit(np.cross(UP0, [0.6, 0.1, -0.8]))
SIDE = W.unit(np.cross(GO0, UP0))
HIGH = 770.0


def track(a, high=HIGH, off=0.0):
    """The point `a` radians along its walk, `off` radians out to one side."""
    d = UP0 * math.cos(a) + GO0 * math.sin(a)
    return W.unit(d * math.cos(off) + SIDE * math.sin(off)) * high


def girth(t):
    """How thick it is, tail (0) to snout (1): five rolls on a loaf."""
    loaf = 196 * min(1.0, 0.50 + 2.6 * t) * (1 - 0.62 * max(0.0, (t - 0.70) / 0.30) ** 1.5)
    return loaf * (1 - 0.13 * abs(math.cos(math.pi * 5.0 * t)) ** 5)


TAIL, SNOUT = -0.86, 0.96


def body(w):
    s = np.linspace(0, 1, 70)
    lift = lambda t: HIGH + 26 * math.sin(math.pi * t) - 60 * max(0, t - 0.78) / 0.22 + 12 * math.sin(9 * t)
    path = [track(TAIL + (SNOUT - TAIL) * t, lift(t), 0.045 * math.sin(4.5 * t)) for t in s]
    w.part = "hide"
    def skip(i, k, m, n):
        t = (i + 0.5) / m
        seam = abs(math.cos(math.pi * 5.0 * t)) > 0.93 and 0.1 < t < 0.92
        return seam and (k * 8 // n) % 2 == 0
    def dom(i, k, m, n):
        t = (i + 0.5) / m
        return W.BLUE if abs(math.cos(math.pi * 5.0 * t)) > 0.90 or (i % 5 == 2 and (k + i) % 6 == 0) else HIDE
    G.loft(w, path, [girth(t) for t in s], dom, step=30, pane=31, thick=5, ref=SIDE, skip=skip)
    rump = path[0]
    back = W.unit(path[0] - path[1])
    x, y = W.tangent_pair(back)
    for ring in range(1, 4):                                       # the rump, closed with a rosette
        for k in range(6 * ring):
            a = k * math.tau / (6 * ring) + 0.3 * ring
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(rump + o * 29 * ring + back * (30 - 3.0 * ring * ring), W.unit(back + o * 0.22 * ring), o, (28, 8, 26), HIDE)
    # the snout: a ring of plates round an open mouth, and six soft feelers
    lips, out = path[-1], W.unit(path[-1] - path[-2])
    x, y = W.tangent_pair(out)
    w.part = "lips"
    for j, (r, n) in enumerate(((66, 16), (54, 14))):
        w.ring(lips + out * (14 + 17 * j), out, r, 19, 15, n, W.BLUE if j else INSIDE)
    for k in range(6):
        a = (k + 0.5) * math.tau / 6
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([lips + o * (80 + 34 * t) + out * (8 + 66 * t - 16 * t * t) for t in np.linspace(0, 1, 6)], 15, 15, 22, HIDE, normal=o, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):                                              # an eye each side: a cup of plates round a dark middle
        t = 0.90
        p = track(TAIL + (SNOUT - TAIL) * t, lift(t))
        o = W.unit(W.unit(p) * 0.45 + SIDE * m)
        c = p + o * (girth(t) + 14)
        e1, e2 = W.tangent_pair(o)
        w.part = "eye"
        w.ring(c, o, 25, 12, 14, 12, INSIDE)
        w.plate(c, o, e1, (20, 10, 20), W.BLUE)
    # inside: two needles, the ribbed bulb they run into, and the gut
    w.part = "gut"
    for m in (-1, 1):
        w.rod([path[-1 - i] + SIDE * m * (12 + 2.6 * i) for i in range(1, 9)], 8, 8, 26, W.BLUE)
    bulb = 0.80
    c = track(TAIL + (SNOUT - TAIL) * bulb, lift(bulb))
    for k in range(9):
        a = k * math.tau / 9
        u = W.unit(c)
        f = W.unit(np.cross(SIDE, u))
        o = SIDE * math.cos(a) + u * math.sin(a)
        w.rod([c + o * 50 * math.sin(math.pi * q) + f * 62 * math.cos(math.pi * q) for q in np.linspace(0.12, 0.88, 7)], 17, 10, 24, INSIDE, normal=o)
    gut = [track(TAIL + (SNOUT - TAIL) * t, lift(t) + 20 * math.sin(13 * t), 0.030 * math.cos(11 * t)) for t in np.linspace(0.10, 0.70, 60)]
    G.loft(w, gut, [38 + 11 * math.sin(26 * t) for t in np.linspace(0, 1, 60)], lambda i, k, m, n: W.BLUE if i % 6 == 0 else INSIDE, step=24, thick=12, count=8, ref=SIDE,
           skip=lambda i, k, m, n: (i // 3 + k) % 4 == 0)
    for i in range(6, 66, 7):
        for m in (-1, 1):
            t = s[i]
            u = W.unit(path[i])
            o = W.unit(u * 0.8 + SIDE * m)
            w.sow(path[i] + o * (girth(t) + 12), o, W.LEDGE)
        w.sow(path[i] - W.unit(path[i]) * girth(t) * 0.70, W.unit(path[i]), W.WATER)
    # a few long hairs along the back
    w.part = "hairs"
    for i in range(8, 60, 10):
        for m in (-1, 1):
            u, t = W.unit(path[i]), s[i]
            o = W.unit(u * 1.1 + SIDE * m)
            w.rod([path[i] + o * (girth(t) + 10 + 125 * q) - W.unit(path[i + 1] - path[i]) * 70 * q * q for q in np.linspace(0, 1, 8)], 9, 7, 26, W.BLUE, normal=SIDE, taper=lambda q: 1.2 - 0.8 * q)


def legs(w):
    """Three pairs along the belly in mid stride and a fourth behind, each a stub in three rolls with four claws."""
    for j, (t, reach) in enumerate(((0.20, 1), (0.42, 1), (0.63, 1), (0.03, 0))):
        for m in (-1, 1):
            a = TAIL + (SNOUT - TAIL) * t
            step = 0.075 * math.sin(1.9 * j + (m > 0) * math.pi)
            hip = track(a, HIGH - 70, m * 0.17)
            foot = track(a + step - (0.17 if not reach else 0), 498, m * 0.36)
            knee = track(a + step * 0.4 - (0.08 if not reach else 0), 640, m * 0.38)
            q = np.linspace(0, 1, 16)
            path = [hip * (1 - v) ** 2 + knee * 2 * v * (1 - v) + foot * v * v for v in q]
            w.part = "leg"
            G.loft(w, path, [82 - 34 * v + 6 * math.cos(v * 19) for v in q], lambda i, k, mm, n: W.BLUE if i % 4 == 3 else HIDE, step=26, pane=29, thick=5, ref=GO0)
            down = -W.unit(foot)
            f = W.unit(np.cross(SIDE, W.unit(foot)))
            w.part = "claw"
            for k in range(4):
                b = (k - 1.5) * 0.50
                o = W.unit(f * math.sin(b) * 1.5 + SIDE * m * math.cos(b))
                w.rod([foot + o * (18 + 78 * math.sin(1.5 * v)) - down * (24 * math.sin(math.pi * v)) + down * 40 * v * v for v in np.linspace(0, 1, 7)], 17, 12, 22, INSIDE, normal=down, taper=lambda v: 1.35 - 1.0 * v)
            w.sow(knee + SIDE * m * 84, SIDE * m, W.LEDGE)


def old_skin(w):
    """The skin it stepped out of: only the seams are left, split along the back, and the eggs are safe in it."""
    a0, a1 = 2.35, 3.55
    s = np.linspace(0, 1, 40)
    path = [track(a0 + (a1 - a0) * t, 720 + 22 * math.sin(math.pi * t), 0.05 * math.sin(5 * t)) for t in s]
    w.part = "old skin"
    r = [150 * min(1, 0.45 + 2.4 * t) * min(1, 0.40 + 2.6 * (1 - t)) * (1 - 0.13 * abs(math.cos(math.pi * 4 * t)) ** 5) for t in s]
    up = lambda k, n: math.sin((k + 0.5) * math.tau / n)
    G.loft(w, path, r, lambda i, k, m, n: W.BLUE if i % 4 == 0 else INSIDE, step=26, count=24, thick=7, ref=SIDE,
           skip=lambda i, k, m, n: (i % 4 != 0 and k % 3 != 0) or k in (5, 6, 7) or (17 <= k <= 19 and i % 8 == 0))
    w.part = "egg"
    for j in range(9):
        t = 0.16 + 0.68 * j / 8
        i = int(t * 39)
        u = W.unit(path[i])
        c = path[i] + SIDE * 52 * math.sin(j * 2.3) + u * 34 * math.cos(j * 1.7)
        R = 40 + 5 * math.sin(j)
        for d in W.fibonacci(34):
            w.plate(c + d * R, d, W.tangent_pair(d)[0], (R * 0.44, 9, R * 0.44), HIDE)
        for d in W.fibonacci(11):
            w.plate(c + d * (R + 9), W.tangent_pair(d)[0], d, (7, 7, 11), W.BLUE)
        w.sow(c + u * (R + 16), u, W.LEDGE)


def capsule(w, root, d, lean, tall):
    """What a moss shoot sends up: a thread, and at the end of it a hooded jar with a toothed mouth, open."""
    w.part = "moss"
    thread = [root + d * tall * math.sin(1.35 * t) + lean * tall * 0.55 * t ** 2.4 for t in np.linspace(0, 1, 9)]
    w.rod(thread, 6, 6, 27, W.BLUE, normal=lean)
    go = W.unit(thread[-1] - thread[-2])
    x, y = W.tangent_pair(go)
    w.part = "capsule"
    for j, (up, r) in enumerate(((12, 11), (33, 19), (55, 20), (76, 14))):
        for k in range(8):
            a = (k + 0.5 * (j % 2)) * math.tau / 8
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(thread[-1] + go * up + o * r, o, go, (r * 0.70, 6, 19), INSIDE)
    for k in range(8):
        a = k * math.tau / 8
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(thread[-1] + go * 97 + o * 20, W.unit(o - go * 0.7), W.unit(go + o * 0.7), (6, 4, 20), W.BLUE)
    w.sow(thread[-1] + go * 112, go, W.LEDGE)
    w.part = "moss"


def moss(w):
    """Shoots of moss: a stem with leaves in threes, thick in cushions and thin between."""
    rng = np.random.default_rng(SEED)
    lay = D.wander(SEED, 1.7)
    legs_at = [W.unit(track(TAIL + (SNOUT - TAIL) * t, 1, m * 0.36)) for t in (0.0, 0.20, 0.42, 0.63) for m in (-1, 1)]
    w.part = "moss"
    for i, d in enumerate(D.scatter(rng, 182, 0.147, ok=lambda d: max(d @ e for e in legs_at) < math.cos(0.15))):
        under = abs(d @ SIDE) < 0.34
        tall = rng.uniform(62, 95) if under and -0.1 < d @ UP0 else rng.uniform(95, 205) * (1.35 if (d @ lay(W.unit(d + 0.3))) > 0.1 else 1.0)
        lean = lay(d) * 0.35
        stem = [d * (430 + tall * t) + lean * tall * t * t for t in np.linspace(0, 1, 8)]
        w.rod(stem, 8, 8, 25, W.BLUE, normal=lean)
        x, y = W.tangent_pair(d)
        rows = int(tall // 24)
        for j in range(rows):
            t = (j + 0.7) / rows
            p = d * (430 + tall * t) + lean * tall * t * t
            for k in range(3):
                a = k * math.tau / 3 + j * 1.05 + i
                o = x * math.cos(a) + y * math.sin(a)
                w.plate(p + o * 20 + d * 9, W.unit(d * 0.8 - o * 0.6), W.unit(o + d * 0.75), (13, 5, 29 - 9 * t), MOSS)
        if i % 3 == 0 and not (under and -0.1 < d @ UP0):            # a capsule of spores on a long thread, nodding
            capsule(w, stem[-1], d, W.unit(lean + 1e-6 * x), 120 + 70 * math.sin(i))
        w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[i % 3])


def build(w):
    body(w)
    legs(w)
    old_skin(w)
    moss(w)


_n = lambda v: [int(round(x)) for x in v]
SHOTS = {
    "whole": {"pos": _n(track(0.05, 1130, 0.86)), "target": _n(track(0.05, 640, 0.0)), "fov": 100},
    "face": {"pos": _n(track(1.42, 900, 0.10)), "target": _n(track(0.80, 730)), "fov": 78},
    "inside": {"pos": _n(track(0.42, 800, 0.10)), "target": _n(track(-0.5, 730)), "fov": 92},
    "skin": {"pos": _n(track(2.5, 1110, 0.50)), "target": _n(track(2.95, 700)), "fov": 84},
}
FLORA = [
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Charge"), ("Spore", "Time"), ("Wisp", "Space"), ("Glasscud", "Space"))]
HIVES = []
