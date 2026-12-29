"""A candle flame with the core for its heart, and you may fly about inside it because a flame is nearly all empty.

Cold air comes in along the wax and turns up at the foot, where the flame burns blue. From there it can only rise: up the inside of the gold, faster and
faster, and out where the whole thing comes to a point. The wax that is still to burn stands underneath, with a warm pool on top and yesterday's drips.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onecandle"
SEED = 839
NAME = "By One Candle"
DESCRIPTION = "Fly inside a candle flame. Come in low with the cold air, over the pool of wax, turn up through the blue at its foot, and ride the gap between blue and gold until everything comes to a point and lets you go."
ORIGIN = {
    "maker": "something that eats wax and air and is never the same stuff twice, only the same shape",
    "today": "the world lays the flame still, and nothing here burns down",
    "needs": "a form that is kept up by what flows through it, and goes out when the flow stops",
}
UP = W.unit(np.array([0.10, -0.05, 0.99]))
EX, EY = W.tangent_pair(UP)
FOOT, TIP = -560.0, 1110.0
POOL = -690.0


def go(p):
    return np.asarray(p, float)


def lean(h):
    """A draught: the flame stands straight at the foot and sways towards the tip."""
    f = max(0, (h + 100) / 1200)
    return EX * (150 * f * f) + EY * (46 * math.sin(f * 4.2) * f)


def at(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h + lean(h)


def gold(f):
    f = min(max(f, 0), 1)
    return 690 * math.sin(math.pi * f ** 0.64) ** 0.88 * (1 - f) ** 0.16


def lane(w, P, width, team, part, thick=11):
    """A run of plates up a line of points, each facing out from the middle of the flame."""
    for i in range(len(P) - 1):
        c, t = (P[i] + P[i + 1]) / 2, P[i + 1] - P[i]
        n = c - UP * (c @ UP) - lean(c @ UP)
        n = W.unit(n - t * (n @ t) / (t @ t))
        s = i / max(1, len(P) - 2)
        w.part = part
        w.plate(go(c), go(n), go(t), (width(s), thick, np.linalg.norm(t) * 0.93), team(i, s) if callable(team) else team)


def flame(w):
    n = 48
    for k in range(n):                                                    # the gold: tongues, long and short, all leaning one way
        a0 = math.tau * k / n
        top = (1.0, 0.74, 0.90, 0.64, 0.96, 0.81)[k % 6]
        foot = 0.17 + 0.075 * (k * 2 % 5) / 2
        fs = np.linspace(foot, top, 150)
        P = np.array([at(a0 + 0.55 * f + 0.05 * math.sin(7 * f + k), max(8, gold(f)), FOOT + (TIP - FOOT) * f) for f in fs])
        P = W.resample(P, 46)
        wide = [math.tau * gold(foot + (top - foot) * s) / n for s in np.linspace(0, 1, 60)]
        lane(w, P, lambda s: max(12, wide[int(s * 59)] * (0.90 if s < 0.72 else 0.90 - 1.6 * (s - 0.72))), W.TEAMS[2], "gold")
    m = 36
    for k in range(m):                                                    # the blue: a cup at the foot, open above the core's middle
        a0 = math.tau * (k + 0.5) / m
        top = (250, 60, 160, 20)[k % 4]
        hs = np.linspace(-560, top, 60)
        r = [510 * math.sqrt(max(0.05, 1 - ((h + 40) / 560) ** 2)) for h in hs]
        P = W.resample(np.array([at(a0 - 0.0006 * h, q, h) for h, q in zip(hs, r)]), 42)
        lane(w, P, lambda s, r=r: math.tau * r[int(s * 59)] / m * (0.88 if s < 0.7 else 0.88 - 1.9 * (s - 0.7)), lambda i, s: W.BLUE if s > 0.93 else W.TEAMS[0], "blue")
    for j in range(5):                                                    # sparks that got away
        w.part = "spark"
        a = 1.3 * j
        c = at(a, 130 + 34 * j, 800 + 62 * j)
        for q in range(3):
            e = math.tau * q / 3
            w.plate(go(c + (EX * math.cos(e) + EY * math.sin(e)) * 13), go(EX * math.cos(e) + EY * math.sin(e)), go(UP), (17, 8, 44), W.TEAMS[2])


def candle(w):
    for i in range(11):                                                   # the wick: a plaited cord that hooks over into the flame
        f = i / 10
        c = UP * (POOL + 10 + 210 * f) + EX * (-70 * f * f)
        for q in range(6):
            e = math.tau * q / 6 + 0.5 * i
            n = EX * math.cos(e) + EY * math.sin(e)
            w.part = "wick"
            w.plate(go(c + n * 40), go(n), go(UP + np.cross(UP, n) * 0.5), (34, 14, 30), W.BLUE if i > 8 else W.TEAMS[1])
    for q, r in enumerate((118, 186, 254, 322, 390, 458)):                # the pool, in rings that dish towards the wick
        m = int(math.tau * r / 60)
        for j in range(m):
            a = math.tau * (j + 0.5 * (q % 2)) / m
            o = EX * math.cos(a) + EY * math.sin(a)
            w.part = "pool"
            w.plate(go(o * r + UP * (POOL + 30 * (r / 458) ** 2)), go(UP - o * 0.12 * r / 458), go(o), (math.tau * r / m * 0.92, 9, 60), W.BLUE)
    for q in range(9):                                                    # the wax wall, nine courses down, a little uneven at the lip
        h = POOL + 62 - 45 * q
        r = 520 + 8 * math.sin(q * 2)
        m = 64
        for j in range(m):
            a = math.tau * (j + 0.5 * (q % 2)) / m
            up = 26 * math.sin(3 * a + 1) + 14 * math.sin(7 * a) if q == 0 else 0
            o = EX * math.cos(a) + EY * math.sin(a)
            w.part = "wax"
            w.plate(go(o * r + UP * (h + up / 2)), go(o), go(UP), (math.tau * r / m * 0.93, 14, 40 + up), W.TEAMS[1])
    for k in range(13):                                                   # drips, each one a run and a bead
        a = math.tau * k / 13 + 0.1 * math.sin(k * 5)
        long = 150 + 120 * abs(math.sin(k * 2.3))
        o = EX * math.cos(a) + EY * math.sin(a)
        x = np.cross(UP, o)
        for j in range(int(long / 40) + 1):
            w.part = "drip"
            w.plate(go(o * (554 + 5 * math.sin(j)) + UP * (POOL + 60 - 40 * j)), go(o), go(UP), (56 - 3 * j, 30, 37), W.TEAMS[1])
        c = o * 566 + UP * (POOL + 60 - long - 46)
        for n in W.fibonacci(14):
            w.part = "drip"
            w.plate(go(c + n * 40), go(n), go(np.cross(n, UP + 0.01)), (30, 9, 30), W.BLUE)
        w.sow(go(o * 520 + x * 40 + UP * (POOL + 128)), go(UP), (W.BED, W.LEDGE)[k % 2])


def air(w):
    """What feeds it: cold air that comes in low, turns, and goes up outside the gold."""
    for k in range(12):
        a = math.tau * k / 12 + 0.13
        if (EX * math.cos(a + 0.2) + EY * math.sin(a + 0.2)) @ -EY > 0.8:       # nothing before the main view
            continue
        pts = []
        for s in np.linspace(0, 1, 40):
            h = POOL + 175 + 900 * s ** 1.7
            r = 1010 - 330 * math.sin(math.pi * min(1, s * 1.25)) ** 0.8 * (0.62 if s < 0.4 else 0.62 - 0.35 * (s - 0.4))
            p = at(a + 0.5 * s, r, h)
            q = np.linalg.norm(p)
            pts.append(p * min(1, 1120 / q))
        w.part = "air"
        w.rod([go(p) for p in pts], 32, 11, 46, W.TEAMS[0], normal=W.unit, taper=lambda s: 0.35 + 0.8 * math.sin(math.pi * s))
        w.sow(go(pts[20] * 1.03), go(W.unit(pts[20])), (W.CLIMB, W.WATER)[k % 2])


def build(w):
    flame(w)
    candle(w)
    air(w)
    land.first(w, "wick", "blue", "gold", "drip", "wax", "pool", "spark", "air")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(EY * -1120 + UP * 60 + EX * 60, UP * -60, 110),
    "foot": eye(at(2.2, 900, -560), at(5.3, 100, -380), 96),
    "between": eye(at(0.4, 590, -250), at(0.9, 560, 220), 104, EX),
    "tip": eye(at(0, 40, 520), at(0, 0, 1100), 104, EX),
    "pool": eye(at(4.0, 420, -600), at(0.8, 200, -560), 104),
}
PARTS = {"nucleus": "Catherinewheel", "membrane": "Attic", "cytoplasm": ("Lamplight", "streams"), "sky": "Doyouneedahand"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "PaperLantern", "element": "Space", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.3},
    {"species": "TorchLily", "element": "Space", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Space"), ("Cinder", "Time"), ("Midge", "Charge"), ("Mouse", "Mass"))]
HIVES = []
