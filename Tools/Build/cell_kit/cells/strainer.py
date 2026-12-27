"""The filter in a kidney: one pipe comes in, splits into six loops wound round the core, and gathers again before it leaves.

Every loop is a tunnel. Outside, cells lie along it and clasp it: each sends out fingers from a long backbone, and the fingers of two
neighbours lie between one another like the teeth of a zip. What is small enough leaks out between the fingers. The knot hangs in a
cup of flat tiles, open on one side, and the drain is at the bottom of the cup.
"""
import math

import numpy as np

import room
import world as W

KEY = "strainer"
SEED = 499
NAME = "The Strainer"
DESCRIPTION = "The filter in a kidney. One pipe splits into six loops wound round the core, and cells hold them with fingers that mesh like a zip. Ride a loop right round, or fly between the pipes and the core, then out down the drain."
ORIGIN = {
    "maker": "two living animals that need each other: one grows a pipe, the other can only live clasped round it",
    "today": "the world lays the pipes and the cells; no creature here holds on to what another has built",
    "needs": "a creature that settles on a pipe, spreads until its fingers meet a neighbour's, and stops there",
}
PIPE, ONE, OTHER = W.JADE, W.RUBY, W.GOLD                        # the vessel, and the two hands that hold it
F = W.frame([0.42, 0.86, -0.29], [0.86, -0.28, 0.43])
UP, X, Z = F[:, 1], F[:, 0], F[:, 2]
R = 56.0                                                         # half the width of a pipe
TOP, LOW = math.radians(57), math.radians(-52)
LOOPS = 6
STEP = 56.0


def at(lat, lon, r=1.0):
    return (UP * math.sin(lat) + (X * math.cos(lon) + Z * math.sin(lon)) * math.cos(lat)) * r


def path(i, t):
    """The middle of loop i, from its mouth (0) down round the core and back up to the next mouth (1)."""
    lat = TOP + (LOW - TOP) * math.sin(math.pi * t) ** 0.85
    s = t * t * (3 - 2 * t)
    s = 0.5 + 0.5 * math.sin(math.pi * (s - 0.5))
    lon = math.tau / LOOPS * (i + 0.5 * s) + 0.55 * math.sin(lat) + 0.05 * math.sin(5 * lat)
    return at(lat, lon, 664 + 46 * math.sin(3.1 * lat + 1.1 * i + 2.0 * t))


LINES = [W.resample(np.array([path(i, t) for t in np.linspace(0, 1, 500)]), STEP) for i in range(LOOPS)]


def frames(pts):
    """Along, outward and sideways at each point of a pipe."""
    T = np.gradient(pts, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    O = pts / np.linalg.norm(pts, axis=1, keepdims=True)
    O -= T * (O * T).sum(1, keepdims=True)
    O /= np.linalg.norm(O, axis=1, keepdims=True)
    return T, O, np.cross(T, O)


def pipe(w, pts):
    """The vessel itself: rings of tiles, with a tile left out here and there to see in and out by."""
    T, O, S = frames(pts)
    w.part = "pipe"
    m = 8
    for k in range(len(pts)):
        for g in range(m):
            if (g * 4 + k * 7) % 19 == 0:
                continue
            e = math.tau * (g + 0.5 * (k % 2)) / m
            o = O[k] * math.cos(e) + S[k] * math.sin(e)
            w.plate(pts[k] + o * R, o, T[k], (math.tau * R / m * 0.93, 4, STEP * 0.84), PIPE)


def hands(w, pts, i):
    """Two rows of cells, one down each side of the pipe: a backbone each, bodies on it, and fingers meshed over and under."""
    T, O, S = frames(pts)
    n = len(pts)
    for s, team in ((1, ONE), (-1, OTHER)):
        w.part = "backbone"
        w.rod([pts[k] + S[k] * s * (R + 17) for k in range(n)], 20, 11, 44, team, normal=lambda c, p=pts: W.unit(c - p[np.argmin(((p - c) ** 2).sum(1))]))
        w.part = "body"
        for k in range(4, n - 4, 8):
            k += 4 if s < 0 else 0
            if k > n - 4 or W.unit(pts[k]) @ UP > 0.66:
                continue
            c, a, b, up = pts[k] + S[k] * s * (R + 24), T[k], O[k], S[k] * s
            w.plate(c + up * 27, up, a, (30, 9, 44), W.BLUE)      # the cell itself, a low dome with its nucleus showing on top
            for g in range(7):
                e = math.tau * g / 7
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(c + o * 34 + up * 14, W.unit(o + up * 0.8), np.cross(up, o), (27, 7, 28), team)
            w.sow(c + up * 36, up, (W.LEDGE, W.CLIMB)[k // 8 % 2])
    w.part = "finger"
    for k in range(2 * n - 2):
        s, team = ((1, ONE), (-1, OTHER))[k % 2]
        j, f = k // 2, 0.5 * (k % 2)
        c = pts[j] * (1 - f) + pts[j + 1] * f
        t, o, side = T[j], O[j], S[j] * s
        q = 5
        for v in (-1, 1):                                        # over the pipe and under it, stopping short of the other backbone
            for g in range(q):
                e = v * (0.40 + 2.18 * (g + 0.5) / q)
                d = side * math.cos(e) + o * math.sin(e)
                w.plate(c + d * (R + 13), d, np.cross(t, d), (14 - 0.9 * g, 9, (R + 13) * 2.18 / q * 0.93), team)


def hub(w):
    """Where the pipes meet: a dome over all twelve mouths, and the two great vessels that feed it and drain it."""
    w.part = "hub"
    c, big = UP * 560, 415.0
    for j in range(5):
        th = 0.30 + 0.215 * j
        n = round(math.tau * big * math.sin(th) / 66)
        for g in range(n):
            e = math.tau * (g + 0.5 * (j % 2)) / n
            o = X * math.cos(e) + Z * math.sin(e)
            d = UP * math.cos(th) + o * math.sin(th)
            w.plate(c + d * big, d, np.cross(UP, o), (big * 0.215 * 0.92, 7, math.tau * big * math.sin(th) / n * 0.93), PIPE if j == 4 else W.BLUE)
    w.part = "vessel"
    for k in range(4):                                           # the way in
        w.ring(UP * (985 + 44 * k), UP, 118, 37, 8, 14, PIPE if k % 2 else W.BLUE)
    w.sow(UP * 1000 + X * 150, UP, W.BASKET)


def cup(w):
    """The cup: flat tiles with gaps between, right round the bottom and up one side, running into the drain."""
    w.part = "cup"
    big = 1096.0
    for j in range(15):
        lat = -1.28 + 0.118 * j
        n = max(6, round(math.tau * big * math.cos(lat) / 128))
        for g in range(n):
            lon = math.tau * (g + 0.5 * (j % 2)) / n
            rim = -0.12 + 0.62 * math.cos(lon - 0.6)             # the cup is higher on one side than on the other
            if lat > rim:
                continue
            d = at(lat, lon)
            edge = lat + 0.118 > rim
            w.plate(d * big, d, np.cross(UP, d), (100, 6, math.tau * big * math.cos(lat) / n * 0.86), (ONE, OTHER)[g % 2] if edge else W.BLUE)
            if (g * 3 + j * 5) % 17 == 0:
                w.sow(d * (big - 12), -d, (W.BED, W.WATER)[j % 2])
    w.part = "drain"
    for k in range(9):                                           # a funnel, then the tube that takes the water away
        r = 300 - 27 * k if k < 6 else 150 - 6 * (k - 6)
        w.ring(-UP * (1010 - 52 * k), UP, r, 44, 8, max(9, round(math.tau * r / 62)), PIPE if k % 2 else W.BLUE)


def drops(w):
    """What gets through: beads of clear water hanging outside the pipes, thickest low in the cup."""
    rng = np.random.default_rng(SEED)
    w.part = "drop"
    laid = 0
    P = np.concatenate(LINES)
    while laid < 60:
        d = at(rng.uniform(-1.0, 0.5), rng.uniform(0, math.tau))
        c = d * rng.uniform(800, 1000)
        if np.linalg.norm(P - c, axis=1).min() < 130:
            continue
        a, b = W.tangent_pair(d)
        r = rng.uniform(12, 22)
        for n, l in ((d, a), (-d, a), (a, d), (-a, d), (b, d), (-b, d)):
            w.plate(c + n * r, n, l, (r * 1.35, 4, r * 1.35), W.BLUE)
        laid += 1


def build(w):
    hub(w)
    for i, pts in enumerate(LINES):
        pipe(w, pts)
        hands(w, pts, i)
    cup(w)
    drops(w)
    room.open_starts(w)


def eye(p, q, fov=90, up=None):
    s = {"pos": np.asarray(p).round(1).tolist(), "target": np.asarray(q).round(1).tolist(), "fov": fov}
    return s if up is None else dict(s, up=np.asarray(up).round(3).tolist())


_L = LINES[1]
_T, _O, _S = frames(_L)
SHOTS = {
    "whole": {"azimuth": 40, "elevation": 24, "radius": 1100, "distance": 0.95, "centreOrigin": True, "fov": 70},
    "zip": eye(_L[14] + _O[14] * 230 + _T[14] * 60, _L[19], 80, _S[14]),
    "inside": eye(_L[6], _L[9], 98, _O[6]),
    "under": eye(at(-0.1, 2.0, 520), at(-0.5, 3.0, 640), 98, at(-0.1, 2.0)),
    "bend": eye(at(-1.05, 0.9, 980), at(-0.75, 1.4, 660), 88, UP),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Bodyworks", "cytoplasm": ("Jelly", "streams"), "sky": "Gullet"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.45},
    {"species": "VenusBasket", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Anemone", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "TubeSponge", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salp", "Mass"), ("FeatherStar", "Space"), ("WhaleShark", "Time"), ("FanWorm", "Charge"))]
HIVES = []
