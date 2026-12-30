"""One smoke ring, blown round the core and stopped: a single sheet rolled up on itself two and a half times and bent into a
hoop, so that between its rolls there is one long curling corridor that has no end.

The sheet is striped the way it was turning. Round the hoop it has begun to buckle into nine waves, as a real one does before it
breaks, and the skirt it drew behind it narrows to the breath it came from.
"""
import math

import numpy as np

import bodies as B
import detail as D
import land as L
import room
import world as W

KEY = "smokering"
SEED = 76
NAME = "Smoke Ring"
DESCRIPTION = "A smoke ring as big as the cell, caught as it rolls. Slip in under the lip, follow the curl inward turn by turn, and ride it all the way round the core."
PARTS = {"nucleus": "Knittingball", "membrane": "Geniescloud", "cytoplasm": ("Seventyeight", "braid"), "sky": "Recitals"}
ORIGIN = {
    "maker": "a blast that went off on one side of the core and pushed a hoop of loose prisms round it",
    "today": "a blast throws prisms outward and they are gone",
    "needs": "a blast that rolls what it throws, and leaves it standing",
}
AX = W.unit(np.array([0.42, 0.78, -0.46]))
_U, _V = W.tangent_pair(AX)
R0, TURNS = 790.0, 2.55
LIP = TURNS * math.tau


def sheet(ph, th, out=0.0):
    """ph round the hoop, th along the roll from its eye to its lip."""
    r = 52 + 255 * (th / LIP) ** 0.86 + out
    sway = 26 * math.sin(9 * ph) * (0.35 + 0.65 * th / LIP)
    f = th + 0.10 * math.sin(9 * ph + 1) + 2.0
    o = _U * math.cos(ph) + _V * math.sin(ph)
    return o * (R0 + r * math.cos(f)) + AX * (r * math.sin(f) + sway)


def normal(ph, th):
    a = sheet(ph + 0.002, th) - sheet(ph - 0.002, th)
    b = sheet(ph, th + 0.01) - sheet(ph, th - 0.01)
    return W.unit(np.cross(a, b))


_tear = L.noise(9, 5.2)


def roll(w):
    th, j = 0.25, 0
    while th < LIP:
        r = 52 + 255 * (th / LIP) ** 0.86
        dth = 47 / r
        t = th + dth / 2
        edge = R0 + r * math.cos(t + 2.0)
        n = int(math.tau * edge / 52)
        for k in range(n):
            ph = (k + 0.5 * (j % 2)) * math.tau / n
            hole = _tear(W.unit(np.array([math.cos(ph), math.sin(ph), 0.45 * math.sin(t) + 0.12 * t])))
            if hole > 1.12 or (th + dth > LIP - 0.35 and math.sin(27 * ph) > 0.35):
                continue
            a = sheet(ph + math.pi / n, t) - sheet(ph - math.pi / n, t)
            b = sheet(ph, t + dth / 2) - sheet(ph, t - dth / 2)
            s = (ph / math.tau * 6 + t / math.tau * 1.0) % 3        # stripes that run the way it rolled
            w.part = "sheet"
            w.plate(sheet(ph, t), np.cross(a, b), b, (np.linalg.norm(a) * 0.87, 6, np.linalg.norm(b) * 0.87),
                    W.BLUE if s % 1 < 0.10 or hole > 1.0 else W.TEAMS[int(s)])
        th += dth
        j += 1
    w.part = "eye"                                           # the thread the whole roll turns about
    for m in range(3):
        P = [sheet(t, 0.1) * 0 + (_U * math.cos(t) + _V * math.sin(t)) * (R0 + 20 * math.cos(16 * t + m * 2.094)) + AX * (20 * math.sin(16 * t + m * 2.094) + 26 * 0.35 * math.sin(9 * t)) for t in np.linspace(0, math.tau, 260, endpoint=False)]
        w.rod(P, 11, 9, 30, W.TEAMS[m], normal=AX, closed=True)


def lip(w):
    """Curls coming off the edge of the sheet, each rolling up in its turn."""
    w.part = "curl"
    for k in range(27):
        ph = (k + 0.5) * math.tau / 27
        p, n = sheet(ph, LIP), normal(ph, LIP)
        go = W.unit(sheet(ph, LIP) - sheet(ph, LIP - 0.05))
        if n @ (p - (_U * math.cos(ph) + _V * math.sin(ph)) * R0) < 0:
            n = -n
        size = 1.0 + 0.35 * math.sin(9 * ph)
        c = p + n * 34 * size + go * 30
        P = [c + (go * math.sin(t) - n * math.cos(t)) * (36 - 4.3 * t) * size for t in np.linspace(-0.5, 5.8, 26)]
        P = [q for q in P if 430 < np.linalg.norm(q) < 1165]
        if len(P) > 6:
            w.rod(P, 44, 6, 21, W.TEAMS[int((ph / math.tau * 6 + TURNS) % 3)], normal=lambda q, c=c: q - c, taper=lambda t: 1.1 - 0.5 * t)


def skirt(w):
    """What it left behind: thin streaks from the hoop gathering toward the side it was blown from."""
    w.part = "streak"
    for k in range(42):
        a = k * math.tau / 42
        P = []
        for t in np.linspace(0, 1, 34):
            f = a + 1.9 * t
            r = 700 * (1 - t) ** 1.25 + 95 + 22 * math.sin(7 * t + k)
            h = -(360 + 730 * t ** 0.8)
            q = (_U * math.cos(f) + _V * math.sin(f)) * r + AX * h
            if 450 < np.linalg.norm(q) < 1146:
                P.append(q)
        if len(P) > 4:
            w.rod(P, 21, 6, 36, lambda i, n, k=k: W.BLUE if i % 8 == 7 else W.TEAMS[(k // 7) % 3], normal=AX, taper=lambda t: 1.15 - 0.55 * t)
    w.part = "puff"                                          # and small rings that broke away on the far side
    rng = np.random.default_rng(SEED)
    for k in range(9):
        a, h = k * 2.4, 470 + 68 * k
        q = (_U * math.cos(a) + _V * math.sin(a)) * (120 + 22 * k) + AX * h
        if np.linalg.norm(q) < 1080:
            n = W.unit(AX + 0.5 * W.unit(rng.normal(size=3)))
            for m, (r, s) in enumerate(((44, 14), (30, 10))):
                w.ring(q + n * 12 * m, n, r, s, s, 13 - 3 * m, W.TEAMS[(k + m) % 3], face="axis")


def wisps(w):
    """Threads the hoop has shed as it rolled: each leaves its back, swings out to the wall and curls up in small turns."""
    w.part = "wisp"
    for k in range(30):
        ph = k * math.tau / 30 + 0.1 * math.sin(3 * k)
        o, t = _U * math.cos(ph) + _V * math.sin(ph), -_U * math.sin(ph) + _V * math.cos(ph)
        way = 1 if k % 2 else -1
        c = o * (R0 - 40 + 150 * math.sin(2.4 * k)) + AX * way * (480 + 60 * math.sin(1.7 * k))
        P = [c + t * (360 * (s - 0.4)) + (o * math.cos(12 * s + k) + AX * math.sin(12 * s + k)) * (16 + 74 * s) for s in np.linspace(0, 1, 34)]
        run = []
        for q in P + [None]:
            if q is not None and 455 < np.linalg.norm(q) < 1140:
                run.append(q)
                continue
            if len(run) > 5:
                w.rod(run, 26, 6, 31, lambda i, n, k=k: W.BLUE if i % 9 == 8 else W.TEAMS[(k // 2) % 3], normal=o, taper=lambda s: 0.6 + 0.6 * s)
            run = []


def ground(w):
    """The core is streaked by the wind of it: long low feathers, all blown the one way through the hoop."""
    field = lambda d: W.unit(AX - d * (AX @ d) + 0.35 * np.cross(AX, d) + 1e-6 * _U)
    w.part = "streak on the core"
    for k, line in enumerate(D.streams(field, 0.115, step=0.035, longest=34, shortest=7, seed=4)):
        mid = line[len(line) // 2]
        dom = W.TEAMS[int((math.atan2(mid @ _V, mid @ _U) / math.tau + 0.5) * 6) % 3]
        w.rod(line * 434, 15, 7, 26, lambda i, n: W.BLUE if i == n - 1 else dom, normal=W.unit, taper=lambda t: 0.45 + 0.75 * t)
        for i in range(3, len(line) - 1, 4):
            g = W.unit(line[i + 1] - line[i])
            b = np.cross(line[i], g)
            for m in (-1, 1):
                w.plate(W.unit(line[i] + b * m * 0.042 - g * 0.012) * 434, line[i], b * m - g * 0.9, (8, 6, 24), dom)
        if k % 2 == 0:
            w.sow(W.unit(mid + np.cross(mid, field(mid)) * 0.058) * 424, mid, (W.BED, W.CLIMB)[k // 2 % 2])


def build(w):
    roll(w)
    lip(w)
    skirt(w)
    wisps(w)
    ground(w)
    B.plots(w, W.LEDGE, 10, parts=("sheet",))
    B.plots(w, W.BASKET, 9, parts=("curl", "puff"))
    B.plots(w, W.WATER, 9, air=(700, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (AX * 1300 + _U * 1500).tolist(), "target": [0, 0, 0], "fov": 58},
    "lip": {"pos": (_U * 1130 - AX * 420 - _V * 260).tolist(), "target": (_U * 850 + _V * 330 - AX * 120).tolist(), "fov": 84},
    "roll": {"pos": (sheet(0.8, LIP - 3.6, 58)).tolist(), "target": (sheet(1.25, LIP - 3.3, 58)).tolist(), "fov": 96},
    "behind": {"pos": (-AX * 1500 + _V * 700).tolist(), "target": (-AX * 200).tolist(), "fov": 62},
}
FLORA = [
    {"species": "Willow", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Haircap", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Clover", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Silkmoth", "Time"), ("Silkmoth", "Charge"), ("Swift", "Time"), ("Wisp", "Time"), ("Ray", "Space"), ("Dragonfly", "Mass"))]
HIVES = []
