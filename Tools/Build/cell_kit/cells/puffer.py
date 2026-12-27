"""A pufferfish that has blown itself up round the core and is holding its breath.

It is hollow: the skin is a round room with the core in the middle, every spine stands straight out, and the way in is the mouth.
The small ones round about have been frightened too, some more than others.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "puffer"
SEED = 179
NAME = "Held Breath"
DESCRIPTION = "A pufferfish has blown itself up round the core. Weave through its spines, slip in at the mouth, circle the core inside the round room, and leave by a gill."
PARTS = {"nucleus": "Popcorncart", "membrane": "Crazing", "cytoplasm": ("Eightarms", "streams"), "sky": "Dandelions"}
ORIGIN = {
    "maker": "a living fish that swallowed the core in a fright and has not dared to let it go",
    "today": "creatures flee or fight, and none makes itself bigger",
    "needs": "a creature that swells when it is chased, puts out its danger prisms, and slowly goes down again",
}
Y = W.unit(np.array([-0.20, 0.96, 0.18]))
Z = W.unit(np.array([0.82, 0.0, 0.57]) - Y * (np.array([0.82, 0.0, 0.57]) @ Y))      # the way it faces
X = np.cross(Y, Z)
BACK, PALE, FIN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
A = np.array([710.0, 680.0, 740.0])                     # half sizes of the balloon


def at(x, y, z):
    return X * x + Y * y + Z * z


def shell(d, out=0.0):
    """The skin in the direction d, and the way it faces."""
    q = np.array([d @ X, d @ Y, d @ Z])
    r = 1 / math.sqrt((q * q / (A * A)).sum())
    n = q / (A * A)
    n = W.unit(at(*n))
    return d * r + n * out, n


def spine(w, d, L, dom, foot=True):
    p, n = shell(d)
    u, v = W.tangent_pair(n)
    if foot:                                             # three roots under the skin's edge, as the real ones have
        for q in range(3):
            a = q * math.tau / 3 + d @ X * 9
            g = u * math.cos(a) + v * math.sin(a)
            w.plate(p + g * 26 + n * 12, n, g, (17, 11, 42), W.BLUE)
    w.rod([p + n * (14 + L * t) - Z * L * 0.16 * t * t for t in np.linspace(0, 1, 5)], 21, 21, L / 4 * 1.05, dom, normal=u, taper=lambda t: 1.15 - 0.9 * t)


def fish(w):
    gill = [W.unit(at(m * 0.86, 0.06, 0.40)) for m in (-1, 1)]
    mouth = W.unit(at(0, -0.10, 1))
    eyes = [W.unit(at(m * 0.62, 0.42, 0.72)) for m in (-1, 1)]
    spots = [d for d in W.fibonacci(46) if d @ Y > 0.05]
    w.part = "skin"
    rows = 33
    for i in range(rows):                                # rows of panes round the long axis, so the skin follows the fish
        th = math.pi * (i + 0.5) / rows
        n = max(6, int(round(math.tau * math.sin(th) * 700 / 78)))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            d = Z * math.cos(th) + (Y * math.cos(a) + X * math.sin(a)) * math.sin(th)
            if d @ mouth > math.cos(0.20) or max(d @ g for g in gill) > math.cos(0.17) or max(d @ e for e in eyes) > math.cos(0.15):
                continue
            p, nrm = shell(d)
            g = W.unit(np.cross(np.cross(nrm, Z), nrm))
            h = d @ Y
            if h < -0.10:                                # the belly is stretched thin: gaps the light comes through
                if (i + k) % 3 == 0 and h < -0.25:
                    continue
                dom = PALE
            else:
                dom = FIN if max(d @ s for s in spots) > math.cos(0.12) else BACK if h > 0.02 else W.BLUE
            w.plate(p, nrm, g, (math.tau * math.sin(th) * 700 / n * 0.88, 13, math.pi * 712 / rows * 0.90), dom)
    w.part = "spine"
    for d in W.fibonacci(230):
        if d @ mouth > 0.93 or max(d @ g for g in gill) > 0.95 or max(d @ e for e in eyes) > 0.94 or d @ Z < -0.95:
            continue
        spine(w, d, 215 if d @ Y > 0 else 180, FIN)
    for m in (0, 1):
        w.part = "eye"
        p, n = shell(eyes[m], 34)
        for r, wide, cnt, dom, h in ((26, 52, 8, W.BLUE, 40), (70, 34, 15, FIN, 28), (108, 36, 20, W.BLUE, 8), (136, 24, 24, PALE, -12)):
            w.ring(p + n * h, n, r, wide, 20, cnt, dom, face="axis")
        w.part = "gill"
        p, n = shell(gill[m], 6)
        w.ring(p, n, 132, 26, 34, 19, FIN)
        w.part = "fin"                                   # beating hard, so three strokes of it show
        root = shell(W.unit(at((-1, 1)[m] * 0.93, -0.06, 0.12)), 12)[0]
        out = W.unit(root)
        for j, lean in enumerate((-0.55, 0.05, 0.62)):
            for k in range(8):
                a = -1.05 + 0.30 * k
                g = W.unit(out * 0.95 + Y * math.sin(a) * 0.95 - Z * (0.35 + 0.45 * math.cos(a)) + Z * lean)
                L = 270 - 12 * abs(k - 3.5) ** 1.6
                w.rod([root + Y * (k - 3.5) * 15 + g * L * t for t in np.linspace(0.05, 1, 7)], 32, 9, 42, W.BLUE if j == 1 else FIN, normal=np.cross(g, Y), taper=lambda t: 0.45 + 0.85 * t)
    w.part = "mouth"
    c, n = shell(mouth)
    for i in range(6):                                   # a short snout with lips you can fly through
        r = 128 + (20, 6, 0, 4, 18, 26)[i]
        w.ring(c + n * (10 + 30 * i), n, r, 30, 24, 19, FIN if i > 3 else BACK if i < 3 else W.BLUE)
    u = W.unit(Y - n * (Y @ n))
    for m in (-1, 1):                                    # the four teeth
        for q in (-1, 1):
            w.plate(c + n * 172 + u * m * 112 + X * q * 26, n + u * m * 0.3, u, (46, 26, 48), PALE)
    w.part = "tail"
    stalk = B.Body(lambda s: at(0, 20, -690 - 210 * s), [(0, 170), (0.5, 96), (1, 62)])
    stalk.lay(w, 5, 48, lambda s, f, i, k: BACK if abs(f) < 1.7 else PALE, thick=12, stagger=0.5)
    for k in range(11):
        a = (k - 5) * 0.145
        g = -Z * math.cos(a) + Y * math.sin(a)
        w.rod([at(0, 20, -890) + g * L + X * 30 * math.sin(L / 60) for L in np.linspace(0, 235 - 3 * abs(k - 5), 7)], 34, 10, 38, FIN if k % 2 else W.BLUE, normal=X, taper=lambda t: 0.5 + 0.8 * t)
    for side in (1, -1):                                 # the fins above and below
        r0 = shell(W.unit(at(0, side * 0.74, -0.68)))[0]
        for k in range(8):
            g = W.unit(Y * side * (0.55 + 0.06 * k) - Z * (1.0 - 0.10 * k))
            w.rod([r0 + Z * k * 20 + Y * side * k * 13 + g * L for L in np.linspace(0, 250, 7)], 27, 9, 38, FIN, normal=X, taper=lambda t: 0.6 + 0.5 * t)


def small_fish(w, c, z, up, R, puff, team):
    """A small one. puff 0 is a plain little fish and 1 a ball."""
    b = np.cross(up, z)
    long = R * (1.5 - 0.5 * puff)
    fat = R * (0.55 + 0.45 * puff)
    body = B.Body(lambda s: c + z * long * (2 * s - 1), [(0, fat * 0.25), (0.2, fat * 0.75), (0.5, fat), (0.8, fat * 0.75), (1, fat * 0.2)], back=up)
    w.part = "small fish"
    body.lay(w, 6, R * 0.5, lambda s, f, i, k: PALE if abs(f) > 1.9 else team, thick=8, stagger=0.5)
    if puff > 0.4:
        for d in W.fibonacci(22):
            if abs(d[2]) < 0.8:
                g = b * d[0] + up * d[1] + z * d[2]
                w.plate(c + g * (fat + R * 0.24), W.tangent_pair(g)[0], g, (8, 8, R * 0.42 * puff), W.BLUE)
    for m in (-1, 1):
        w.plate(body.at(0.78, m * 0.9, 6), body.out(0.78, m * 0.9), z, (R * 0.30, 8, R * 0.30), W.BLUE)
        w.plate(body.at(0.5, m * 1.6, R * 0.2), z - b * m * 0.4, b * m - z * 0.4, (R * 0.4, 6, R * 0.45), FIN)
    for k in (-1, 0, 1):
        g = W.unit(-z + up * k * 0.45)
        w.plate(c - z * long + g * R * 0.36, b, g, (R * 0.2, 6, R * 0.62), FIN)


def sea(w):
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    w.part = "bubble"                                    # what it let go of: rings of bubbles from the mouth
    c, n = shell(W.unit(at(0, -0.10, 1)))
    for k in range(44):
        t = (k + 0.5) / 44
        d = W.unit(c + n * 200 + Y * (260 + 900 * t) + (X * math.sin(k * 2.4) + Z * 0.4 * math.cos(k * 2.4)) * (60 + 260 * t))
        p = d * (1010 + 60 * math.sin(k * 1.7))
        r = 12 + 22 * ((k * 0.618) % 1)
        if rm.free(p, r + 10, 6):
            w.ring(p, d, r, 9, 9, 8 if r < 24 else 11, PALE if k % 2 else W.BLUE)
    rm = D.Room(w)
    m = 0
    for d in D.scatter(rng, 260, 0.2):
        R = rng.uniform(50, 78)
        q = d * rng.uniform(1010, 1070)
        if m >= 30 or (d @ W.unit(Z * 1010 + X * 640 + Y * 260) > 0.80) or not rm.free(q, R * 1.6, 12):
            continue
        z = W.unit(np.cross(d, Z) + rng.normal(size=3) * 0.3)
        z = W.unit(z - d * (z @ d))
        up = W.unit(Y - z * (Y @ z)) if abs(Y @ z) < 0.95 else d
        small_fish(w, q, z, up, R, (0, 1, 0.5)[m % 3], (BACK, FIN, BACK)[m % 3])
        if m % 5 == 0:
            w.sow(q - d * R * 1.5, -d, W.BASKET)
        rm.see()
        m += 1
    w.part = "swirl"                                     # the water it swallowed, still going round inside
    rm = D.Room(w)
    for j in range(9):
        ax = W.unit(np.array([math.sin(j * 1.3) * 0.5, 1, math.cos(j * 1.3) * 0.5]))
        u, v = W.tangent_pair(ax)
        h, a0 = -260 + 65 * j, j * 2.4
        r = math.sqrt(545 ** 2 - h * h)
        P = [ax * (h + 20 * math.sin(3 * t)) + (u * math.cos(a0 + 2.7 * t) + v * math.sin(a0 + 2.7 * t)) * r for t in np.linspace(0, 1, 30)]
        w.rod(P, 25, 9, 52, FIN if j % 3 else PALE, normal=lambda p: p, taper=lambda t: 0.3 + 0.9 * math.sin(math.pi * min(1, max(0, t))))


def build(w):
    fish(w)
    sea(w)
    B.first(w, "tail")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 5, air=(860, 1080))
    B.plots(w, W.WATER, 9, air=(520, 1080))
    B.plots(w, W.LEDGE, 9, air=(860, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1010 + X * 640 + Y * 260).tolist(), "target": (Y * 20 + Z * 120).tolist(), "fov": 106},
    "mouth": {"pos": (Z * 1190 - Y * 160 + X * 60).tolist(), "target": (Y * 40).tolist(), "fov": 92},
    "inside": {"pos": (-Z * 400 + Y * 330 + X * 190).tolist(), "target": (Z * 640 - Y * 60).tolist(), "fov": 104},
    "side": {"pos": (X * 1160 + Y * 160 - Z * 180).tolist(), "target": (Z * 60).tolist(), "fov": 104},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefish", "Time"), ("Firefish", "Space"), ("Seahorse", "Time"), ("Copepod", "Time"), ("Glasscud", "Charge"), ("Crab", "Mass"))]
HIVES = []
