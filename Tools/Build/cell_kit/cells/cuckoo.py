"""A house of limewood with a forest carved on the front of it, and the forest has noticed.

The weights are pine cones, because the first ones were. The bird has two pipes and two notes, and has never seen a wood.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "cuckoo"
SEED = 1231
NAME = "The Cuckoo Clock"
DESCRIPTION = "A clock carved like a cottage in the woods, with the core ticking inside it. Fly in through the open middle of the dial, round behind the great wheels, up into the attic where the bellows are, and out by the little door with the cuckoo. Mind the pine cones. They are the weights, and they are coming down."
ORIGIN = {
    "maker": "a carver, one long winter, in a valley full of firs",
    "today": "a dead flora is a shape and nothing more",
    "needs": "a dead flora that keeps time, and a fauna that comes out of it on the hour",
}
U = W.unit(np.array([0.10, 0.98, -0.14]))
G = W.unit(np.array([-0.40, 0.05, 0.91]) - U * (np.array([-0.40, 0.05, 0.91]) @ U))
S = np.cross(U, G)
A, B, LO, TOP = 560.0, 520.0, -500.0, 965.0
roof = lambda s: TOP - 0.86 * abs(s)


def P(s, v, g):
    return S * s + U * v + G * g


def bird(w, c, go, up, L, body, wing, spread_=0.5):
    """A small carved bird: a round body, a head, a beak, a fan of a tail and two wings lifted by `spread_`."""
    s = np.cross(up, go)
    T.turned(w, c, go, lambda v: (L * 0.21 * math.sin(math.pi * (0.06 + 0.90 * v)) ** 0.7, L * (v - 0.5)), 8, 6, body, thick=7)
    h = c + go * L * 0.50 + up * L * 0.22
    T.turned(w, h, go, lambda v: (L * 0.15 * math.sin(math.pi * (0.06 + 0.88 * v)), L * 0.30 * (v - 0.5)), 6, 4, body, thick=7)
    for z in (-1, 1):
        w.plate(h + go * L * 0.26 + up * z * L * 0.045, up, W.unit(go + up * z * 0.35), (L * 0.10, L * 0.04, L * 0.20), wing)
        for k in range(5):
            d = W.unit(s * z * (1.0 - 0.10 * k) - go * (0.05 + 0.32 * k) + up * spread_)
            w.plate(c + up * L * 0.12 + s * z * L * 0.20 + go * L * (0.16 - 0.10 * k) + d * L * (0.36 - 0.03 * k), np.cross(d, go) * z, d, (L * 0.10, 6, L * (0.66 - 0.06 * k)), wing)
    for k in range(-2, 3):
        d = W.unit(-go + s * 0.22 * k + up * 0.12)
        w.plate(c - go * L * 0.46 + d * L * 0.26, up, d, (L * 0.085, 6, L * 0.44), wing)


def cone(w, c, up, L, R, dom):
    """A pine cone hanging by its stalk: scales in the golden spiral."""
    n = 74
    for k in range(n):
        t = (k + 0.5) / n
        r = R * math.sin(math.pi * (0.10 + 0.84 * t)) ** 0.8
        o = T.round_about(up, k * W.GOLDEN)
        d = W.unit(o * 0.9 - up * 0.75)
        w.plate(c + up * L * (0.5 - t) + o * r * 0.74, np.cross(np.cross(up, o), d), d, (R * 0.44, 13, R * 0.62), dom)


def carved(w, at, along, n, L, dom):
    """A vine leaf cut in wood: five pointed lobes, each a broad plate, a narrow one and a tip."""
    x = np.cross(n, along)
    for k, a in enumerate((0, -0.80, 0.80, -1.62, 1.62)):
        d = W.unit(along * math.cos(a) + x * math.sin(a) + n * 0.10 * (abs(a) > 0))
        l = L * (1.0, 0.84, 0.84, 0.60, 0.60)[k]
        for t0, t1, wide in ((0.17, 0.52, 0.25), (0.53, 0.80, 0.17), (0.81, 1.0, 0.08)):
            w.plate(at + d * l * (t0 + t1) / 2, n, d, (L * wide, 18, l * (t1 - t0)), dom)


def build(w):
    leafy, wood, trim = W.TEAMS
    ss = np.linspace(-A, A, 17)
    ts = np.linspace(0, 1, 22)
    dial = 205.0
    for z in (1, -1):                                           # front and back, boarded, up into the gables
        def cut(i, j, z=z):
            s = (ss[i] + ss[i + 1]) / 2
            v = LO + (roof(s) - 34 - LO) * (ts[j] + ts[j + 1]) / 2
            if z > 0:
                return math.hypot(s, v + 40) < 318 or (abs(s) < 100 and 505 < v < 745)
            return (abs(s) < 240 and -430 < v < 250) or math.hypot(s, v - 560) < 95
        w.part = "front" if z > 0 else "back"
        T.sheet(w, lambda s, t, z=z: P(s, LO + (roof(s) - 34 - LO) * t, z * B), ss, ts, wood, skip=cut, thick=14)
    gs = np.linspace(-B + 16, B - 16, 15)
    vs = np.linspace(LO, roof(A) - 40, 14)
    for z in (1, -1):
        w.part = "side"
        T.sheet(w, lambda g, v, z=z: P(z * A, v, g), gs, vs, wood, thick=14, skip=lambda i, j: 4 <= i <= 9 and 5 <= j <= 10)
        w.part = "roof"                                         # shingles, in rows
        rs = np.linspace(8, 800, 15)
        T.sheet(w, lambda g, s, z=z: P(z * s, roof(s), g), np.linspace(-590, 590, 20), rs, lambda i, j: trim if j == 13 or i in (0, 18) else leafy if j % 4 == 2 else wood, thick=20, fill=0.95)
        w.part = "door"                                         # the back stands open, for whoever winds it
        o = W.unit(S * z * 0.45 - G)
        T.sheet(w, lambda a, b, z=z: P(z * 262, 0, -B - 22) + o * a + U * b, np.linspace(10, 230, 5), np.linspace(-420, 240, 10), wood, thick=12)
    w.part = "floor"
    T.sheet(w, lambda s, g: P(s, LO - 16, g), np.linspace(-A - 40, A + 40, 17), np.linspace(-B - 30, B + 30, 14), (lambda i, j: trim if (i // 2 + j // 2) % 2 else wood), thick=20)
    # the dial: a ring you can fly through
    c = P(0, -40, B + 14)
    w.part = "dial"
    w.ring(c, G, 326, 44, 34, 44, trim, face="axis")
    w.ring(c, G, dial, 26, 30, 32, trim, face="axis")
    w.ring(c, G, 266, 78, 8, 36, wood, face="axis")
    f = G * 22
    strokes = (3, 1, 2, 3, 2, 1, 2, 3, 4, 2, 1, 2)
    for h in range(12):
        a = h * math.tau / 12
        o, t = U * math.cos(a) + S * math.sin(a), -U * math.sin(a) + S * math.cos(a)
        for q in range(strokes[h]):
            w.plate(c + f + o * 266 + t * (q - (strokes[h] - 1) / 2) * 19, G, W.unit(o + t * 0.3 * (h % 2)), (11, 14, 66), leafy)
    w.part = "hand"
    for a, L in ((math.tau * 10.05 / 12, 205), (math.tau * 0.60 / 12 * 1, 300)):
        o = U * math.cos(a) + S * math.sin(a)
        q = c + f * 2.4
        w.rod([q + o * r for r in np.linspace(-40, L * 0.62, 7)], 17, 12, 34, leafy, normal=lambda p: G)
        T.leaf(w, q + o * L * 0.64, o, G, L * 0.36, 70, leafy, fold=0.15, thick=12)
    w.plate(c + f * 2.4, G, U + S, (44, 26, 44), trim)
    # the cuckoo, on the hour
    w.part = "cuckoo"
    bird(w, P(0, 615, B + 175), G, U, 190, leafy, trim, 0.65)
    w.rod([P(0, 560, B - 90 + 40 * k) for k in range(6)], 26, 14, 40, trim, normal=lambda p: U)
    w.rod([P(0, 566, B + 150), P(0, 580, B + 172)], 14, 14, 22, trim)
    for z in (-1, 1):
        d = W.unit(S * z * 0.55 + G)
        T.sheet(w, lambda a, b: P(z * 112, 0, B + 14) + d * a + U * b, np.linspace(6, 104, 3), np.linspace(510, 740, 5), leafy, thick=12)
    # leaves carved round the front, along the eaves and down the sides
    w.part = "carved"
    run = [P(s, roof(s) - 26, 0) for s in np.linspace(-770, 770, 25)]
    for k, p in enumerate(run):
        if k == 12:
            continue
        z = math.copysign(1, k - 12)
        d = W.unit(S * z * 0.75 - U * (0.9 if k % 2 else -0.15) + G * 0.25)
        q = p + G * (B + 72)
        n = W.unit(G - d * (G @ d))
        carved(w, q, d, n, 165 if k % 2 else 130, leafy)
    for z in (-1, 1):
        for k in range(8):
            q = P(z * (A - 40 + 24 * (k % 2)), LO + 30 + 104 * k, B + 30)
            d = W.unit(S * z * (0.9 if k % 2 else -0.7) + U * 0.7 + G * 0.35)
            carved(w, q, d, W.unit(G - d * (G @ d)), 150, leafy)
    for k in range(9):
        q = P(-480 + 120 * k, LO + 6, B + 62)
        d = W.unit(-U + S * 0.5 * (1 if k % 2 else -1) + G * 0.25)
        carved(w, q, d, W.unit(G - d * (G @ d)), 150, leafy)
    w.part = "crest"                                            # a mother bird at the ridge, with her wings up
    bird(w, P(0, 905, B + 100), W.unit(G * 0.8 - U * 0.5), W.unit(U * 0.8 + G * 0.5), 150, wood, trim, 0.4)
    # behind it all: two great wheels, a little one, and the bellows that say the name
    w.part = "wheel"
    for z, v, g, r, n in ((-1, -120, -60, 270, 30), (1, -160, 90, 240, 26)):
        q = P(z * 505, v, g)
        w.ring(q, S, r, 30, 30, n, trim, face="axis")
        for k in range(n):
            a = (k + 0.5) * math.tau / n
            o = U * math.cos(a) + G * math.sin(a)
            w.plate(q + o * (r + 31), S, o, (30, 26, 28), trim)
        for k in range(6):
            a = k * math.tau / 6
            o = U * math.cos(a) + G * math.sin(a)
            w.rod([q + o * t for t in np.linspace(36, r - 20, 6)], 20, 20, 36, trim, normal=lambda p: S)
        w.plate(q, S, U, (50, 40, 50), wood)
    for z in (-1, 1):
        w.part = "bellows"
        for k in range(9):
            w.plate(P(z * 235, 470 + 19 * k, -40), W.unit(U + S * z * 0.03 * k), G, (170, 9, 300 - 16 * (k % 2)), trim if k in (0, 8) else leafy)
        T.stem(w, [P(z * 235, 470 + 60 * k, -330) for k in range(4)], lambda t: 46, 8, 50, trim, thick=10)
    # the weights
    for s, v, L in ((-300, -700, 270), (0, -610, 250), (300, -770, 270)):
        w.part = "chain"
        top = LO - 34
        n = int((top - (v + L * 0.1)) / 34)
        for k in range(max(0, n)):
            w.plate(P(s, top - 17 - 34 * k, -190), S if k % 2 else G, U, (22, 9, 38), trim)
        w.part = "cone"
        cone(w, P(s, v - L * 0.42, -190), U, L, 92, wood)
    w.part = "pendulum"
    d = W.unit(-U + S * 0.36)
    a = P(-40, LO - 40, 230)
    w.rod([a + d * 34 * k for k in range(9)], 18, 12, 34, trim, normal=lambda p: G)
    for k in range(5):
        o = W.unit(d * math.cos((k - 2) * 0.72) + np.cross(G, d) * math.sin((k - 2) * 0.72))
        T.leaf(w, a + d * 300 + o * 12, o, G, 175 - 22 * abs(k - 2), 92, leafy, fold=0.2, thick=16)
    for i in range(24):
        g = -540 + 1080 * ((i * 0.618) % 1)
        s = (620 + 120 * math.sin(i * 2.0)) * (1 if i % 2 else -1)
        w.sow(P(s, roof(s) + 14, g), W.unit(U + S * 0.86 * math.copysign(1, s)), W.BED)
    for d in T.spread(16, 77, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.BED)


SHOTS = {
    "whole": {"pos": P(-60, 60, 1160).tolist(), "target": P(0, 0, 0).tolist(), "fov": 100},
    "dial": {"pos": P(330, -330, 960).tolist(), "target": P(-20, 180, 480).tolist(), "fov": 92},
    "attic": {"pos": P(-40, 760, -420).tolist(), "target": P(30, 560, 500).tolist(), "fov": 100},
    "weights": {"pos": P(-620, -860, 330).tolist(), "target": P(60, -520, -60).tolist(), "fov": 96},
}
PARTS = {"nucleus": "Cuckooclock", "membrane": "Contraption", "cytoplasm": ("Horology", "layers"), "sky": "Clockface"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 7, "cap": 11, "sites": W.BED, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 10, "sites": W.BED, "scale": 0.7},
    {"species": "FallFern", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Charge"), ("LeafInsect", "Time"), ("Gecko", "Mass"))]
HIVES = []
