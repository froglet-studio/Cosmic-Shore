"""A white blood cell half way out through the wall of a blood vessel, with the core for the part of it that will not squash.

It was going past with everybody else when it smelled trouble on the other side. It stopped, flattened itself, found a join between two tiles, and is
pouring itself through a hole a good deal smaller than it is. The wall closes up behind it.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "comingthrough"
SEED = 1361
NAME = "Excuse Me, Coming Through"
DESCRIPTION = "You have a splinter, and somebody has noticed. A white blood cell was going along with the traffic when it smelled something the other side of the wall. So it got out. There is no door. It found the join between two tiles, put an arm through, and is pouring the rest of itself after, like a cat going under a gate. The core is the one lump that will not squash. Behind it the traffic goes on and three more are looking for a place to stop. Go in by the open side, round the squeeze, and out along the arm toward the trouble."
ORIGIN = {
    "maker": "a hunter that lives in the traffic and leaves it when it smells a wound",
    "today": "fauna go round a wall, or are stopped by it",
    "needs": "fauna that pour through a gap narrower than they are, and a wall whose tiles part for them and close again",
}
HUNTER, WALL, TROUBLE = W.TEAMS
V = W.unit([0.34, 0.92, 0.18])                                               # out of the vessel
A = np.array([1.0, -0.34, 0.10])
A = W.unit(A - V * float(A @ V))                                             # along the vessel, the way the blood goes
S = np.cross(A, V)
S = S if S[2] > 0 else -S                                                    # toward the pilot
UP = V
WIDE = 820                                                                   # how wide the vessel is; its middle line lies this far below the core
CUT = 0.62


def out(f):
    return S * math.cos(f) + A * math.sin(f)


def tube(phi, z, lift=0.0):
    """A place on the wall, phi round from the top, z along."""
    o = V * math.cos(phi) + S * math.sin(phi)
    return -V * WIDE + o * (WIDE + lift) + A * z, o


BODY = [(70, -905), (270, -860), (400, -740), (470, -560), (486, -330), (466, -120), (462, 60), (500, 230), (590, 400), (610, 560), (520, 730), (380, 830), (250, 880)]


def wall(w):
    """The tiles of the lining, with a hole where two of them have been pushed apart, and the net of fibres outside it."""
    rows = np.arange(-1.45, 1.46, 0.086)
    for i, phi in enumerate(rows):
        for z in np.arange(-1160 + 52 * (i % 2), 1160, 104):
            p, o = tube(phi, z)
            r = float(np.linalg.norm(p))
            away = float(np.linalg.norm(p - V * float(p @ V)))
            if r > 1135 or away < 560:
                continue
            rim = away < 640
            w.part = "tile"
            w.plate(p + V * (26 if rim else 0), W.unit(o + W.unit(p - V * float(p @ V)) * (-0.35 if rim else 0)), A, (60, 13, 92), W.BLUE if rim or (i % 6 == 3) else WALL)
    for s in (-1, 1):
        for k in np.arange(-15, 16):
            P = []
            for t in np.linspace(-1.35, 1.35, 60):
                p, o = tube(t, k * 128 + s * t * 560, 66)
                keep = np.linalg.norm(p) < 1140 and np.linalg.norm(p - V * float(p @ V)) > 670
                if keep:
                    P.append(p)
                if (not keep or t == 1.35) and len(P) > 3:
                    w.part = "net"
                    w.rod(P, 15, 12, 40, TROUBLE)
                if not keep:
                    P = []


def body(w):
    """The hunter: a skin in courses, wide above, wide below, and narrow where the wall has hold of it, open on the pilot's side."""
    line = W.resample(np.array([(a, b, 0.0) for a, b in BODY], float), 46)
    for i, (p, q) in enumerate(zip(line[:-1], line[1:])):
        r, z = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        g = (q - p) / np.linalg.norm(q - p)
        cut = CUT if abs(z) < 640 else 0.0
        n = max(6, int((math.tau - 2 * cut) * r / 50))
        for j in range(n):
            f = cut + (math.tau - 2 * cut) * (j + 0.5 + (0.25 * (-1) ** i if not cut else 0)) / n
            rr = r + (16 * math.sin(5 * f + 0.012 * z) if z > 200 else 0)
            w.part = "skin"
            w.plate(out(f) * rr + V * z, out(f) * g[1] - V * g[0], out(f) * g[0] + V * g[1], ((math.tau - 2 * cut) * r / n * 0.90, 9, 41), W.BLUE if i % 5 == 2 or (cut and j in (0, n - 1)) else HUNTER)


def germ(w, c, d, k):
    """What it has smelled: a rod with a waist, about to be two, and hairs."""
    d = W.unit(d)
    limb(w, [c - d * 90, c + d * 90], (22, 46, 32, 46, 22), 8, 27, 14, "germ", TROUBLE, band=0)
    x, y = W.tangent_pair(d)
    for m in range(4):
        w.part = "hair"
        w.rod([c - d * (70 + 80 * t) + (x * math.cos(1.57 * m + k) + y * math.sin(1.57 * m + k)) * (10 + 26 * t) + x * 12 * math.sin(7 * t + m) for t in np.linspace(0, 1, 8)], 7, 7, 20, TROUBLE)


def build(w):
    wall(w)
    body(w)
    ahead = W.unit(V * 0.80 + A * 0.60)                                      # the arm that went first, and the fingers on it
    for m in range(6):
        f = 0.9 + math.tau * m / 6
        long = 1.0 + 0.10 * math.sin(3 * m)
        limb(w, bend([V * 780 + out(f) * 330, V * 905 + out(f) * 430, (V * 930 + out(f) * 560) * long * 0.98]), (52, 38, 26, 10), 6, 32, 11, "finger", HUNTER, band=0)
    for k in range(26):                                                      # its little bags of poison
        f = CUT + 0.35 + (math.tau - 2 * CUT - 0.7) * ((k * 0.618) % 1)
        z = (-520, -300, 330, 500, 620)[k % 5]
        r = np.interp(z, [b for _, b in BODY], [a for a, _ in BODY]) - 52
        if math.hypot(r, z) > 445:
            ball(w, out(f) * r + V * z, ((V, 1), (A, 1), (S, 1)), 27, 14, "bag", TROUBLE, lambda q: False, 13)
    for k, (z, phi) in enumerate(((-800, 0.35), (760, 0.55), (820, -0.35))):  # three more, rolling along the wall and holding on by threads
        p, o = tube(phi, z, -150)
        if np.linalg.norm(p) > 1020:
            p = p * 1020 / np.linalg.norm(p)
        hide(w, p, ((o, 0.92), (A, 1.0), (np.cross(o, A), 1.0)), 112, 32, "roller", HUNTER, 12, lambda q, i: i % 4 == 1)
        for m in range(6):
            a = math.tau * m / 6
            g = A * math.cos(a) + np.cross(o, A) * math.sin(a)
            w.part = "tether"
            w.rod([p + o * 96 + g * 60, p + o * 134 + g * 96], 7, 7, 18, W.BLUE)
    rng = np.random.default_rng(SEED)
    for k in range(40):                                                      # the traffic
        z = -1000 + 2000 * ((k * 0.618) % 1)
        phi, r = 2.4 * k, 90 + 470 * ((k * 0.381) % 1)
        p = -V * WIDE + (V * math.cos(phi) + S * math.sin(phi)) * r + A * z
        if not 520 < np.linalg.norm(p) < 1110 or np.linalg.norm(p - V * float(p @ V)) < 560 and p @ V > -960:
            continue
        d = W.unit(rng.normal(size=3))
        w.part = "red"
        w.ring(p, d, 42, 27, 22, 10, WALL)
        w.plate(p, d, W.tangent_pair(d)[0], (44, 10, 44), WALL)
    for k, d in enumerate(((0.62, 0.70, 0.20), (0.40, 0.86, 0.50), (0.76, 0.42, -0.45), (0.30, 0.80, -0.62), (0.86, 0.52, 0.34), (-0.40, 0.80, -0.50), (-0.52, 0.78, 0.42))):
        c = W.unit(A * d[0] * 1.3 + V * d[1] + S * d[2] * 1.2) * 1000
        germ(w, c, np.array([math.sin(2 * k), math.cos(3 * k), math.sin(5 * k + 1)]), k)
    for k in range(46):                                                      # the smell of it, thicker toward the trouble
        t = (k + 0.5) / 46
        c = W.unit(V * 0.80 + out(2.4 * k) * (0.25 + 0.9 * ((k * 0.381) % 1))) * (720 + 380 * t)
        w.part = "smell"
        w.plate(c, W.unit(rng.normal(size=3)), W.unit(rng.normal(size=3)), (15, 15, 15), TROUBLE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "skin", "finger", "tile", "roller", "germ", "bag", "red", "net", "hair", "tether", "smell")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "squeeze": eye(S * 1140 + V * 60, V * 0, 112),
    "outside": eye(S * 760 + V * 820 - A * 200, V * 80, 104),
    "inside": eye(S * 640 - V * 900 + A * 260, V * 60, 104),
    "along": eye(-A * 1000 + S * 420 + V * 260, V * 120, 104),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Bloodstream", "cytoplasm": ("Gull", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "StranglerFig", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.3},
    {"species": "Diatom", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Space"), ("Phage", "Time"), ("Eel", "Charge"), ("Paramecium", "Mass"))]
HIVES = []
