"""A bowl that somebody dropped, and thought too much of to throw away.

The pieces are put back with lacquer, and the lacquer is dusted with gold, so the breaks are the brightest thing about it. It holds the core. Nobody has
hidden anything. Three pieces are still out, on their way to the only three places they fit.
"""
import itertools
import math

import numpy as np

import land
import room
import world as W

KEY = "mended"
SEED = 919
NAME = "Mended"
DESCRIPTION = "A great bowl was dropped, and somebody put it back together with gold. It holds the core. Ride the bright seams where they stand up from the glaze, dive through the gaps where three pieces are still on their way home, and circle inside between the bowl and the light."
ORIGIN = {
    "maker": "hands, lacquer, gold dust, and a year of evenings",
    "today": "what is broken here is eaten or drifts; nothing puts it back",
    "needs": "a mender: something that finds a broken thing's own pieces, carries them home and leaves a bright, stronger line where it joined them",
}
UP = W.unit(np.array([-0.16, 0.14, 0.976]))
EX, EY = W.tangent_pair(UP)
WIDE, DEEP, MID = 868.0, 905.0, 235.0
LOW, RIM = 0.285, 1.50                                                    # from the foot to the lip, as an angle at the bowl's middle
HIT = 4.75                                                                # where it met the floor


def go(p):
    return np.asarray(p, float)


def ball(a, u):
    return np.array([math.sin(u) * math.cos(a), math.sin(u) * math.sin(a), -math.cos(u)])


def bowl(d):
    """A direction from the bowl's middle to the place on its side."""
    return EX * d[0] * WIDE + EY * d[1] * WIDE + UP * (MID + d[2] * DEEP)


def face(d):
    return W.unit(EX * d[0] / WIDE + EY * d[1] / WIDE + UP * d[2] / DEEP)


def breaks():
    """Where the pieces lie: small ones round the blow, larger and longer ones away from it, and a ring above the lip to close the sums."""
    rng = np.random.default_rng(SEED)
    seeds = [ball(HIT, 1.02), ball(HIT + 0.36, 1.24), ball(HIT - 0.38, 1.18), ball(HIT + 0.10, 0.62), ball(HIT + 0.72, 0.86), ball(HIT - 0.70, 0.78), ball(HIT - 0.02, 1.43)]
    for k in range(6):
        a = HIT + 1.18 + 3.93 * k / 5
        seeds.append(ball(a + rng.normal(0, 0.08), 1.22 + 0.13 * (-1) ** k))
    for k in range(4):
        seeds.append(ball(HIT + 1.35 + 3.5 * k / 3 + rng.normal(0, 0.1), 0.68 + 0.05 * (-1) ** k))
    seeds.append(ball(0.4, 0.10))
    seeds += [ball(math.tau * k / 9 + 0.2, 2.0) for k in range(9)]
    return np.array(seeds)


SEEDS = breaks()
INSIDE = len(SEEDS) - 9
LOOSE = {0: (175, 0.16), 1: (250, -0.30), 2: (215, 0.26)}                   # the three still out, how far, and how they are turned


def piece(d):
    """Which piece a place belongs to, and how far it is from the nearest break."""
    near = SEEDS @ d
    i, j = np.argsort(-near)[:2]
    return int(i), (near[i] - near[j]) / np.linalg.norm(SEEDS[i] - SEEDS[j]) * WIDE


def seams():
    """Every line between two pieces, as (i, j, one end, the other end) on the unit ball."""
    ends = {}
    for t in itertools.combinations(range(len(SEEDS)), 3):
        a, b, c = SEEDS[list(t)]
        v = W.unit(np.cross(b - a, c - a))
        for s in (v, -v):
            if (SEEDS @ s).max() <= a @ s + 1e-9:
                for p in itertools.combinations(t, 2):
                    ends.setdefault(p, []).append(s)
    return [(i, j, e[0], e[1]) for (i, j), e in sorted(ends.items()) if len(e) == 2]


def carried(i, p, n, t):
    """Take a loose piece's tile out to where the piece is hanging now."""
    if i not in LOOSE:
        return p, n, t
    far, tilt = LOOSE[i]
    c = bowl(SEEDS[i])
    f = face(SEEDS[i])
    ax = W.unit(np.cross(f, UP) + f * 0.3)
    turn = lambda v: v * math.cos(tilt) + np.cross(ax, v) * math.sin(tilt) + ax * (ax @ v) * (1 - math.cos(tilt))
    return c + turn(p - c) + f * far, turn(n), turn(t)


def glaze(w):
    """Two skins, blue outside and plum inside, with a pale lip and a pale painted wave."""
    rows = 27
    for i in range(rows):
        u = LOW + (RIM - LOW) * (i + 0.5) / rows
        L = np.linalg.norm(bowl(ball(0, u + 0.01)) - bowl(ball(0, u - 0.01))) / 0.02 * (RIM - LOW) / rows
        m = max(12, int(math.tau * WIDE * math.sin(u) / 44))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            d = ball(a, u)
            k, gap = piece(d)
            if gap < 25:
                continue
            p, n, t = bowl(d), face(d), W.unit(bowl(ball(a, u + 0.01)) - bowl(ball(a, u - 0.01)))
            h = (u - LOW) / (RIM - LOW)
            crest = 0.56 + 0.11 * math.sin(4 * a) + 0.05 * math.sin(9 * a + 1)
            wave = abs(h - crest) < 0.03
            for side in (1, -1):
                q, nn, tt = carried(k, p + n * side * 17, n * side, t)
                w.part = "glaze"
                w.plate(go(q), go(nn), go(tt), (math.tau * WIDE * math.sin(u) / m * 0.93, 12, L * 0.93), W.BLUE if i == rows - 1 or side > 0 and wave else W.TEAMS[0] if side > 0 else W.TEAMS[1])


def gold(w):
    """The joins: a raised rib of gold right through the wall, with a bead wherever three breaks meet. Round the gaps there is only a thin edge."""
    knots = {}
    for i, j, a, b in seams():
        far = math.acos(np.clip(a @ b, -1, 1))
        n = max(2, int(far * WIDE / 15))
        P, N = [], []
        for s in np.linspace(0, 1, n):
            d = W.unit(a * math.sin((1 - s) * far) + b * math.sin(s * far))
            if math.cos(LOW - 0.01) < -d[2] or -d[2] < math.cos(RIM + 0.012):
                continue
            wob = 5 * math.sin(s * far * 23 + i) * math.sin(math.pi * s)
            P.append(go(bowl(d) + W.unit(np.cross(face(d), bowl(b) - bowl(a))) * wob))
            N.append(face(d))
        if len(P) < 3 or i >= INSIDE and j >= INSIDE:
            continue
        N = np.array(N)
        Q = np.array(P)
        at = lambda p: N[int(np.argmin(np.linalg.norm(Q - p, axis=1)))]
        open_ = (i in LOOSE) + (j in LOOSE)
        w.part = "seam"
        if open_ == 2:
            continue
        if open_:
            w.rod(P, 15, 40, 34, W.TEAMS[2], normal=at)
        else:
            w.rod(P, 34, 66, 32, W.TEAMS[2], normal=at)
        for v in (a, b):
            if LOW < math.acos(-v[2]) < RIM:
                knots.setdefault(tuple(np.round(v, 4)), 0)
                knots[tuple(np.round(v, 4))] += 0 if open_ else 1
    for v, c in knots.items():
        if c < 2:
            continue
        p, n = bowl(np.array(v)), face(np.array(v))
        for side in (1, -1):
            for q in W.fibonacci(26):
                if q @ n * side > 0.05:
                    w.part = "bead"
                    w.plate(go(p + n * side * 26 + q * 34), go(q), go(np.cross(q, n + 0.02)), (17, 9, 17), W.TEAMS[2])


def foot(w):
    """The bare ring it stands on, with the maker's mark in it."""
    base = bowl(ball(0, LOW)) @ UP
    for i in range(3):
        r = 236 + 9 * i
        m = 38
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w.part = "foot"
            w.plate(go((EX * math.cos(a) + EY * math.sin(a)) * r + UP * (base - 30 - 33 * i)), go(EX * math.cos(a) + EY * math.sin(a)), go(UP), (math.tau * r / m * 0.92, 24, 30), W.TEAMS[1])
    for i in range(5):
        r = 26 + 44 * i
        m = max(5, int(math.tau * r / 42))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w.part = "foot"
            w.plate(go((EX * math.cos(a) + EY * math.sin(a)) * r + UP * (base - 16)), go(-UP), go(EX * math.cos(a) + EY * math.sin(a)), (math.tau * r / m * 0.9, 13, 40), W.BLUE if i == 2 else W.TEAMS[1])


def dust(w, rng):
    """Gold dust, still in the air between the loose pieces and the places they are going, and the chips too small to be any use."""
    for i, (far, _t) in LOOSE.items():
        c, f = bowl(SEEDS[i]), face(SEEDS[i])
        x, y = W.tangent_pair(f)
        for _ in range(64):
            p = c + f * far * rng.uniform(0.12, 0.88) + x * rng.normal(0, 92) + y * rng.normal(0, 92)
            n = W.unit(rng.normal(size=3))
            size = rng.uniform(6, 15)
            w.part = "dust"
            w.plate(go(p), go(n), go(np.cross(n, UP + 0.01)), (size, size * 0.6, size * 1.2), W.TEAMS[2])


def build(w):
    rng = np.random.default_rng(SEED + 1)
    glaze(w)
    gold(w)
    foot(w)
    dust(w, rng)
    for k in range(20):
        a = HIT + 1.1 + 4.1 * (k % 10) / 9
        d = ball(a, 0.72 if k < 10 else 1.22)
        side = 1 if k % 2 else -1
        w.sow(go(bowl(d) + face(d) * side * 30), go(face(d) * side), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "bead", "seam", "glaze", "foot", "dust")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


def look(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


SHOTS = {
    "whole": eye(look(HIT + 0.62, 960, 560), look(HIT + 0.62, 0, -110), 112),
    "seam": eye(look(HIT + 2.5, 560, 300), look(HIT + 1.5, 790, -90), 100),
    "loose": eye(look(HIT - 1.0, 980, 470), look(HIT + 0.1, 830, 40), 100),
    "inside": eye(look(HIT + 3.0, 640, 250), look(HIT + 0.9, 640, -60), 104),
    "below": eye(look(HIT + 0.9, 760, -800), look(HIT + 0.9, 60, -260), 100),
}
PARTS = {"nucleus": "Finishedwithpeas", "membrane": "Nineintheair", "cytoplasm": ("Playroom", "layers"), "sky": "Armsfolded"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "DesertRose", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Magnolia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.25},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Koi", "Time"), ("Crane", "Charge"), ("Butterfly", "Mass"), ("Siskin", "Space"))]
HIVES = []
