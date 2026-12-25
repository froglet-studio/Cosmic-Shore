"""The long bone in a vulture's wing, sawn open. It is a tube of air with a bridge inside it.

Nobody needed to invent the zigzag girder: a wing that has to carry a big bird all day without weighing anything had it already, struts from wall to wall,
each one flared where it lands. The bone bends once round the core. Its breath goes in at a hole near the end, for birds breathe into their bones.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "lightbones"
SEED = 853
NAME = "Light Bones"
DESCRIPTION = "Inside the wing bone of a great bird there is no marrow, only air and a zigzag bridge. Go in at one knuckle, race the long bend between the two rows of struts, slip out through the sawn side, and come back in wherever you like."
ORIGIN = {
    "maker": "a bird too big to fly, which took everything out of its bones that was not holding something up",
    "today": "the world lays the bone whole; a dead giant here leaves its prisms but no hollow bone of its own",
    "needs": "a skeleton that grows along the pull it feels, thick where it is loaded and gone where it is not",
}
R = 805.0
TUBE = 236.0
A0, A1 = math.radians(28), math.radians(332)
UP = W.unit(np.array([0.22, -0.16, 0.96]))
EX, EY = W.tangent_pair(UP)


def go(p):
    return np.asarray(p, float)


def girth(s):
    """How wide the shaft is from one end (0) to the other (1): waisted, and swelling into its knuckles."""
    return TUBE * (0.86 + 0.24 * abs(2 * s - 1) ** 3)


def seat(s):
    a = A0 + (A1 - A0) * s
    o = EX * math.cos(a) + EY * math.sin(a)
    return o * R + UP * (46 * math.sin(2 * a)), o, W.unit(np.cross(UP, o))


def on(s, e, g):
    """A place on a round of the bone: e 0 faces away from the core, a quarter turn up faces the main view."""
    c, o, t = seat(s)
    n = o * math.cos(e) + UP * math.sin(e)
    return c + n * g, n, t


def sawn(s, e):
    """The window the saw left: a long lens on the upper side."""
    if s < 0.10 or s > 0.90:
        return False
    half = 1.02 * math.sin(math.pi * (s - 0.10) / 0.80) ** 0.45
    return abs((e - math.pi / 2 + math.pi) % math.tau - math.pi) < half


def shell(w):
    rounds, m = 92, 30
    for i in range(rounds):
        s = (i + 0.5) / rounds
        g = girth(s)
        for j in range(m):
            e = math.tau * (j + 0.5 * (i % 2)) / m
            if sawn(s, e):
                continue
            q, n, t = on(s, e, g)
            along = (R + g * math.cos(e)) * (A1 - A0) / rounds * 0.93
            edge = sawn(s, e + math.tau / m) or sawn(s, e - math.tau / m)
            w.part = "bone"
            w.plate(go(q), go(n), go(t), (math.tau * g / m * 0.92, 12, along), W.BLUE if edge else W.TEAMS[1])
            if i % 9 == 4 and j % 6 == 3:                              # little holes for the blood, so the inside is not one blue wall
                continue
            q, n, t = on(s, e, g - 26)
            along = (R + (g - 26) * math.cos(e)) * (A1 - A0) / rounds * 0.93
            w.part = "lining"
            w.plate(go(q), go(-n), go(t), (math.tau * (g - 26) / m * 0.92, 9, along), W.TEAMS[0])


def struts(w):
    """The bridge: two rows of zigzag, one above and one below the way through, each strut flared at both feet."""
    bays = 19
    for row, lift in ((0, 0.50), (1, -0.50)):
        for k in range(bays):
            s0 = 0.045 + 0.91 * (k + 0.5 * row * 0.5) / bays
            s1 = min(0.965, s0 + 0.91 / bays)
            ends = ((s0, 0), (s1, 1)) if k % 2 == 0 else ((s0, 1), (s1, 0))
            pts = []
            for s, side in ends:
                g = girth(s) - 40
                e = math.asin(lift) if side else math.pi - math.asin(lift)
                pts.append(on(s, e, g)[0])
            P = [pts[0] + (pts[1] - pts[0]) * f + UP * (-18 * lift * math.sin(math.pi * f)) for f in np.linspace(0, 1, 14)]
            w.part = "strut"
            w.rod([go(p) for p in P], 38, 26, 40, W.TEAMS[2], normal=UP, taper=lambda f: 1.0 + 1.5 * abs(2 * f - 1) ** 4)
            if row == 0:                                                # the upper row stays a clean zigzag: it is what the main view sees
                continue
            mid, foot = P[5], on(sum(s for s, _ in ends) / 2, math.asin(lift) * 2.0 if k % 2 else math.pi - math.asin(lift) * 2.0, TUBE - 44)[0]
            w.part = "branch"                                           # a thinner one springs from its side to the wall
            w.rod([go(mid + (foot - mid) * f) for f in np.linspace(0.16, 1, 8)], 20, 16, 30, W.TEAMS[2], normal=UP, taper=lambda f: 1.0 + 0.8 * f ** 3)
        for k in range(0, bays, 2):                                     # thin upright ties, off the line of flight
            s = 0.045 + 0.91 * (k + 0.5) / bays
            if row:
                continue
            for e0 in (0.24, math.pi - 0.24):
                a, b = on(s, e0, girth(s) - 60)[0], on(s, -e0, girth(s) - 60)[0]
                w.part = "tie"
                w.rod([go(a + (b - a) * f) for f in np.linspace(0, 1, 6)], 18, 18, 34, W.TEAMS[2], normal=lambda p: W.unit(p - UP * (p @ UP)))


def knuckles(w):
    """Two rounded heads at each end, with the way in between them."""
    for end, s in ((0, 0.0), (1, 1.0)):
        c, o, t = seat(s)
        t = t * (-1 if end == 0 else 1)
        for side in (1, -1):
            hub = c + UP * side * 150 + t * 74
            for n in W.fibonacci(210):
                p = hub + n * np.array(140.0)
                if n @ -t > 0.62 or abs((p - c) @ UP) < 74 and abs((p - c) @ o) < 150:
                    continue
                w.part = "knuckle"
                w.plate(go(p), go(n), go(np.cross(n, o + 0.01)), (33, 12, 33), W.BLUE if n @ t > 0.55 else W.TEAMS[1])


def breath(w):
    """Air sacs: thin blue balloons in the gap between the ends, with a pipe from each into the bone."""
    for k, (a, h, r) in enumerate(((0.0, 0, 128), (0.0, 236, 84), (0.0, -236, 84))):
        o = EX * math.cos(a) + EY * math.sin(a)
        c = o * (R + 20) + UP * h
        for n in W.fibonacci(int(r * r / 105)):
            if abs(n @ W.unit(np.cross(UP, o))) > 0.90:                   # open ends, to fly through
                continue
            w.part = "breath"
            w.plate(go(c + n * r), go(n), go(np.cross(n, UP + 0.01)), (30, 7, 30), W.TEAMS[0])
    for k in range(16):
        s = 0.06 + 0.88 * k / 15
        q, n, t = on(s, -1.2 + 0.5 * (k % 3), girth(s) + 16)
        w.sow(go(q), go(n), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k % 4])


def feathers(w):
    """What the bone was for: the long feathers of the wing, rooted along its underside and swept together below the core, and down everywhere else."""
    for k in range(17):
        s = 0.05 + 0.90 * k / 16
        q, n, t = on(s, -1.35, girth(s) + 26)
        o = seat(s)[1]
        L = []
        for f in np.linspace(0, 1, 34):
            r = (q @ o) * (1 - f) + (300 + 60 * (k % 2)) * f + 90 * math.sin(math.pi * f)
            h = (q @ UP) * (1 - f) + (-1010 + 30 * (k % 3)) * f
            p = W.unit(o + t * 0.55 * f) * r + UP * h
            m = np.linalg.norm(p)
            L.append(p / m * min(max(m, 470), 1140))
        setting.feather(w, L, W.unit(o - UP * 0.7), 74, W.BLUE, W.TEAMS[2] if k % 4 == 3 else W.TEAMS[1], "flight")
    e = setting.Empty(w, UP * 1120 - EX * 170, 420)
    for k, L in enumerate(e.lines(44, lambda p: np.cross(UP, p) - UP * 260, 300, 64, 170, 120)):
        setting.feather(w, L, W.unit(L[0]), 62, W.BLUE, W.TEAMS[0], "down", 5)


def build(w):
    shell(w)
    struts(w)
    knuckles(w)
    breath(w)
    feathers(w)
    land.first(w, "strut", "branch", "tie", "knuckle", "bone", "lining", "breath")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(UP * 1120 - EX * 170, UP * 60 - EX * 40, 106, EY),
    "inside": eye(seat(0.30)[0], seat(0.36)[0], 104),
    "window": eye(seat(0.5)[0] + UP * 420 + seat(0.5)[1] * 120, seat(0.58)[0], 96, seat(0.5)[1]),
    "knuckle": eye(EX * 1050 + UP * 330 + EY * 40, seat(0.02)[0], 100),
    "core": eye(seat(0.62)[1] * 450 + UP * 330, seat(0.5)[0], 104),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Plumage", "cytoplasm": ("Feather", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
