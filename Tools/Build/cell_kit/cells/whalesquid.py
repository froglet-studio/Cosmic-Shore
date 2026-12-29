"""A sperm whale with its jaw open round the core, and the squid that will not let go of its head.

The whale is one long arc: flukes under the core, back behind it, and the great square head over the top. The squid comes up from in
front. Its arms go round and round the whale's head, and where each sucker has been there is a ring.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "whalesquid"
SEED = 281
NAME = "The Old Quarrel"
DESCRIPTION = "Far below any light, a sperm whale has a giant squid and a giant squid has a sperm whale. Fly between the teeth, follow an arm where it winds round the whale's head, and go down past an eye as big as a gate."
PARTS = {"nucleus": "Andtheotherseven", "membrane": "Whales", "cytoplasm": ("Jelly", "clumps"), "sky": "Timeofitslife"}
ORIGIN = {
    "maker": "a living whale that held its breath for an hour to get here, and a living squid that was here already",
    "today": "a hunter bites and it is over",
    "needs": "a struggle: two creatures that hold each other, neither winning, until a vessel tips it",
}
Y = W.unit(np.array([-0.12, 0.98, -0.14]))
Z = W.unit(np.array([0.90, 0.0, -0.42]) - Y * (np.array([0.90, 0.0, -0.42]) @ Y))      # the way the whale faces
X = np.cross(Y, Z)
WHALE, PALE, SQUID = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


BODY = B.Body(B.path(B.bezier([at(0, 740, 680), at(0, 870, 260), at(0, 900, -420), at(0, 560, -1000), at(0, -420, -1200), at(0, -1080, -760), at(0, -1040, 260)], 120)),
              [(0, 120), (0.03, 172), (0.18, 196), (0.34, 206), (0.5, 192), (0.68, 128), (0.84, 58), (0.95, 32), (1, 26)],
              [(0, 150), (0.03, 196), (0.18, 214), (0.34, 206), (0.5, 186), (0.68, 126), (0.84, 72), (0.95, 40), (1, 30)])


def scars():
    """The rings its last meals left on it: (place, size)."""
    rng = np.random.default_rng(SEED)
    out = []
    while len(out) < 30:
        s, f = rng.uniform(0.02, 0.42), rng.uniform(-2.0, 2.0)
        p = BODY.at(s, f)
        if all(np.linalg.norm(p - q) > 92 for q, _ in out):
            out.append((p, rng.uniform(26, 42)))
    return out


def whale(w):
    w.part = "hide"
    marks = scars()
    C, R = np.array([p for p, _ in marks]), np.array([r for _, r in marks])

    def hide(s, f, i, k):
        gap = np.linalg.norm(C - BODY.at(s, f), axis=1) - R
        if abs(gap).min() < 11:
            return PALE
        if s < 0.30 and abs(f) > 2.35:
            return PALE                                                    # the white of the upper lip
        return W.BLUE if s > 0.36 and k % 6 == 0 else WHALE                # and the wrinkles behind the head
    BODY.lay(w, 74, 42, hide, thick=17, stagger=0.5, fill=0.89)
    w.part = "brow"                                                        # the flat front of the head
    c, z, o, b = BODY.frame(0.0)
    for r, n in ((22, 4), (64, 10), (106, 16)):
        for k in range(n):
            a = k / n * math.tau
            d = o * math.cos(a) * 1.2 + b * math.sin(a)
            w.plate(c + d * r - z * 26 - z * 10 * (1 - (r / 130) ** 2), -z, W.unit(d), (math.tau * r / n * 0.9, 15, 38), WHALE)
    w.part = "jaw"                                                         # long and narrow, hinged behind the core and open below it
    P = [at(0, 420, -640), at(0, -60, -640), at(0, -430, -440), at(0, -640, -40), at(0, -640, 400), at(0, -480, 760)]
    for m in (-1, 1):
        rail = B.Body(B.path([hold(p + X * m * (150 - 26 * i), 500) for i, p in enumerate(P)], 60), [(0, 60), (0.4, 46), (1, 30)], [(0, 54), (0.4, 44), (1, 30)])
        rail.lay(w, 34, 40, PALE, thick=14, stagger=0.5, fill=0.88)
        w.part = "tooth"
        for k in range(15):
            s = 0.34 + 0.63 * k / 14
            c, z, o, b = rail.frame(s)
            up = W.unit(-o + X * m * 0.42 + Y * 0.25)
            root = rail.at(s, math.pi, 6)
            for q, (h, r) in enumerate(((14, 21), (40, 16), (64, 10))):
                p = root + up * h
                if np.linalg.norm(p) > 440:
                    w.plate(p, z, up, (r * 1.6, r * 1.6, 23), SQUID if q == 2 else W.BLUE)
        w.part = "jaw"
    w.part = "eye"
    for m in (-1, 1):
        p, o = BODY.at(0.335, m * 2.10, 8), BODY.out(0.335, m * 2.0)
        w.ring(p + o * 9, o, 17, 26, 16, 8, W.BLUE, face="axis")
        w.ring(p + o * 2, o, 50, 24, 18, 15, SQUID, face="axis")
        w.ring(p, o, 82, 16, 14, 20, PALE, face="axis")
        w.part = "flipper"
        c, z, o, b = BODY.frame(0.45)
        r0 = BODY.at(0.45, m * 1.9, 6)
        out = W.unit(b * m * 0.9 - o * 0.55 + z * 0.35)
        for k in range(7):
            t = (k + 0.5) / 7
            p = hold(r0 + out * (24 + 240 * t))
            w.plate(p, W.unit(o + b * m * 0.6), out, (126 * math.sin(math.pi * (0.25 + 0.62 * t)) ** 0.8, 20, 33), WHALE if k % 3 else W.BLUE)
        w.part = "eye"
    w.part = "fluke"
    c, z, o, b = BODY.frame(0.995)
    for m in (-1, 1):
        for i in range(10):
            t = (i + 0.5) / 10
            lead = c + b * m * (18 + 390 * t) + z * (40 - 130 * t ** 2)
            chord = 210 * (1 - t) ** 0.6 + 26
            n = max(1, int(chord / 46))
            for j in range(n):
                p = lead + z * (chord * (j + 0.5) / n)
                q = W.unit(p)
                p = hold(q * (np.linalg.norm(c) + 18 * math.sin(t * 3)), 470, 1125)
                w.plate(p, W.unit(p), z, (39 * 0.94, 16, chord / n * 0.9), W.BLUE if j == n - 1 else WHALE)
    for s in (0.40, 0.52, 0.6):
        w.sow(BODY.at(s, 0, 14), BODY.out(s, 0), W.LEDGE)


def squid(w):
    head = at(0, -190, 930)
    back = W.unit(at(0, -0.94, -0.22))
    mantle = B.Body(B.path([hold(p, 560, 1090) for p in (head + back * 90, head + back * 300, head + back * 560, head + back * 800 - Z * 60)], 50),
                    [(0, 112), (0.25, 128), (0.6, 92), (0.9, 34), (1, 14)], [(0, 104), (0.25, 116), (0.6, 86), (0.9, 32), (1, 12)])
    w.part = "mantle"
    mantle.lay(w, 17, 37, lambda s, f, i, k: W.BLUE if (i * 2 + k * 5) % 11 == 0 else SQUID, thick=14, stagger=0.5, fill=0.88)
    for m in (-1, 1):
        w.part = "squid fin"
        for i in range(9):
            t = (i + 0.5) / 9
            c, z, o, b = mantle.frame(0.60 + 0.38 * t)
            L = 170 * math.sin(math.pi * (0.10 + 0.86 * t)) ** 0.9
            for q in range(3):
                p = c + b * m * (mantle.wide(0.60 + 0.38 * t) + 8 + L * (q + 0.5) / 3) + o * 16 * math.sin(3 * t + q)
                w.plate(hold(p), o, b, (31, 11, L / 3 * 0.9), SQUID if q < 2 else W.BLUE)
    crown = head + W.unit(at(0, 0.9, 0.1)) * 40
    neck = B.Body(B.path([mantle.path(0.02), head, crown], 20), [(0, 92), (0.5, 84), (1, 70)])
    w.part = "mantle"
    neck.lay(w, 4, 36, SQUID, thick=14, stagger=0.5, fill=0.88, first=0.08)
    w.part = "squid eye"
    for m in (-1, 1):
        o = W.unit(X * m + Z * 0.22)
        p = head + o * 92
        w.plate(p + o * 26, o, Y, (54, 14, 54), W.BLUE)
        w.ring(p + o * 14, o, 58, 34, 20, 13, PALE, face="axis")
        w.ring(p, o, 98, 28, 24, 18, SQUID, face="axis")
    for k in range(8):                                                     # eight arms: six go round the whale's head, two take the jaw
        w.part = "arm"
        a = (k + 0.5) / 8 * math.tau
        root = crown + (X * math.cos(a) + Z * math.sin(a)) * 56
        if k in (5, 6):
            m = 1 if k == 6 else -1
            way = [root, at(m * 210, -330, 860), at(m * 320, -560, 560), at(m * 300, -720, 180), at(m * 130, -800, -60), at(-m * 60, -760, -240)]
            P = B.bezier([hold(p, 520, 1100) for p in way], 46)
        else:
            hand = 1 if k in (0, 1, 7) else -1
            lane = (0.0, 0.030, 0.062, 0.0, 0.0, 0.0, 0.0, 0.095)[k] if hand > 0 else {2: 0.012, 3: 0.046, 4: 0.078}[k]
            wrap = []
            for i in range(44):
                t = i / 43
                f = math.pi - hand * (0.55 + 5.2 * t)                      # from under the lip, up the side, over and round again
                s = 0.012 + lane + 0.20 * t
                wrap.append(hold(BODY.at(s, f, 34), 470, 1140))
            lead = B.bezier([root, root + Y * 260 + X * hand * 120, wrap[0] + (wrap[0] - wrap[1]) * 3, wrap[0]], 14)
            P = np.vstack([lead[:-1], wrap])
        P = np.array(P)
        size = lambda t: 31 * (1 - 0.74 * t)
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
        w.rod(P, 62, 34, 36, SQUID, normal=W.unit, taper=lambda t: 1.0 - 0.72 * t)
        w.part = "sucker"
        n = int(L / 78)
        T = B.path(P)
        for i in range(1, n):
            t = i / n
            c = T(t)
            z = W.unit(T(min(1, t + 0.01)) - T(max(0, t - 0.01)))
            o = W.unit(c - z * (c @ z))
            r = size(t) * 0.62 + 3
            p = c + o * (22 * (1 - 0.5 * t) + 6)
            if np.linalg.norm(p) + r < 1160:
                w.ring(p, o, r, 11, 10, 7, PALE if i % 2 else W.BLUE)


def snow(w):
    """Ink, let go in rags."""
    w.part = "ink"
    rng = np.random.default_rng(SEED + 5)
    rm = D.Room(w)
    lines = D.streams(D.wander(SEED + 2, fineness=2.2), 0.16, step=0.05, longest=11, shortest=5, seed=4, stop=lambda d: d @ W.unit(at(-0.75, -0.4, 0.55)) < 0.55)
    for k, line in enumerate(lines):
        P = [d * (1085 + 26 * math.sin(i * 0.7 + k)) for i, d in enumerate(line)]
        if any(not rm.free(p, 38, 6) for p in P):
            continue
        w.rod(P, 34, 10, 50, W.BLUE, normal=W.unit, taper=lambda t: 0.4 + 0.9 * math.sin(math.pi * t))


def build(w):
    whale(w)
    squid(w)
    snow(w)
    B.first(w, "eye", "squid eye", "tooth", "sucker", "arm", "jaw", "flipper")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1050, 60, 480).tolist(), "target": at(0, 10, 60).tolist(), "fov": 100},
    "head": {"pos": at(560, 700, 700).tolist(), "target": at(0, 640, 120).tolist(), "fov": 96},
    "eye": {"pos": at(660, -120, 900).tolist(), "target": at(0, -160, 820).tolist(), "fov": 84},
    "jaw": {"pos": at(-420, -120, 1050).tolist(), "target": at(0, -160, -100).tolist(), "fov": 98},
}
FLORA = [
    {"species": "TubeWorm", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Coral", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Charge"), ("Squid", "Space"), ("Anglerfish", "Time"), ("Isopod", "Mass"))]
HIVES = []
