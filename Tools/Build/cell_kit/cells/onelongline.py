"""A sea urchin before it is an urchin: a larva like a glass easel, a tenth of the size of a grain of rice, with the core for a stomach.

It swims and feeds with one thing only, a single band of beating hairs. The band has no ends. It goes up one side of an arm, round the tip, down the other
side, dips, and starts up the next, eight arms in all, until it meets itself. The arms are only there to make the line longer.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onelongline"
SEED = 907
NAME = "One Long Line"
DESCRIPTION = "A sea urchin's larva, a glass easel smaller than a grain of rice. One band of beating hairs runs up and down all eight arms and never ends. Ride it the whole way, up an arm, round the tip, down, dip and up again, or drop between the arms and thread the ladders inside."
ORIGIN = {
    "maker": "an egg that has weeks to drift before it can settle, and must catch its food on the way",
    "today": "a creature here is born in the shape it keeps",
    "needs": "a life in two shapes: a drifter that feeds and grows, then folds up and starts again as something that crawls",
}
UP = W.unit(np.array([0.13, 0.17, 0.98]))
EX, EY = W.tangent_pair(UP)
ARMS = 8
HALF = [104, 88] * 4                                                     # how wide each arm is at its foot, each way


def go(p):
    return np.asarray(p, float)


def at(a, r, h):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


def turn(k):
    return math.tau * (k + 0.5) / ARMS


def arm(k, s):
    """Up the middle of an arm. Long ones and short ones take turns, and every one leans out and curls a little at the end."""
    long = k % 2 == 0
    r = 545 + (330 if long else 400) * s + 40 * s * s * (0 if long else 1)
    h = 60 + (745 if long else 395) * s
    return at(turn(k), r, h)


def half(k, s):
    return HALF[k] * (1 - s) ** 0.55 * (1 - 0.35 * s) + 20


def edge(k, s, side):
    a = turn(k)
    return arm(k, s) + at(a + math.pi / 2, 1, 0) * side * half(k, s)


def out(k, s):
    t = W.unit(arm(k, min(1, s + 0.02)) - arm(k, max(0, s - 0.02)))
    a = turn(k)
    return W.unit(np.cross(at(a + math.pi / 2, 1, 0), t)), t


def line():
    """The whole band, once round, as one closed run of points with the way each faces."""
    P, N = [], []
    for k in range(ARMS):
        for s in np.linspace(0.03, 0.97, 26):
            P.append(edge(k, s, -1)); N.append(out(k, s)[0])
        n, t = out(k, 1.0)
        side = at(turn(k) + math.pi / 2, 1, 0)
        for e in np.linspace(-1.2, 1.2, 7):
            P.append(arm(k, 1.0) + side * 20 * math.sin(e) + t * 24 * math.cos(e)); N.append(n)
        for s in np.linspace(0.97, 0.03, 26):
            P.append(edge(k, s, 1)); N.append(out(k, s)[0])
        m = math.tau * (k + 1) / ARMS
        dip = at(m, 520, -34)
        P.append(edge(k, 0.03, 1) * 0.5 + dip * 0.5 - UP * 22); N.append(W.unit(at(m - 0.12, 1, 0.1)))
        P.append(dip); N.append(W.unit(at(m, 1, 0.1)))
        P.append(edge((k + 1) % ARMS, 0.03, -1) * 0.5 + dip * 0.5 - UP * 22); N.append(W.unit(at(m + 0.12, 1, 0.1)))
    return np.array(P), np.array(N)


def band(w):
    P, N = line()
    P, N = np.vstack([P, P[:1]]), np.vstack([N, N[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    m = int(d[-1] / 25)
    u = np.linspace(0, d[-1], m + 1)
    Q = np.stack([np.interp(u, d, P[:, i]) for i in range(3)], 1)
    M = np.stack([np.interp(u, d, N[:, i]) for i in range(3)], 1)
    for i in range(m):
        c = (Q[i] + Q[i + 1]) / 2
        t = W.unit(Q[(i + 1) % m] - Q[i - 1 if i else m - 1])
        n = W.unit(M[i] - t * (M[i] @ t))
        b = np.cross(t, n)
        w.part = "band"
        w.plate(go(c + n * 9), go(n), go(t), (34, 17, 23), W.TEAMS[1])
        beat = 0.75 * math.sin(math.tau * i / 13)                        # the hairs lean in waves that travel along the line
        for q, side in enumerate((1, -1)):
            h = W.unit(n * 0.9 + t * beat + b * side * 0.42)
            w.part = "hair"
            w.plate(go(c + n * 21 + b * side * 10 + h * 27), go(np.cross(h, b)), go(h), (7, 5, 46), W.BLUE if i % 13 < 3 else W.TEAMS[1])


def easel(w):
    """The skeleton: three rods and their rungs up every arm, joined below into eight struts that meet in a point."""
    for k in range(ARMS):
        side = at(turn(k) + math.pi / 2, 1, 0)
        rail = {}
        for v in (-1, 0, 1):
            pts = []
            for s in np.linspace(0, 0.95, 40):
                n, _t = out(k, s)
                pts.append(go(arm(k, s) + side * v * half(k, s) * 0.44 - n * (24 + 26 * (1 - s) * (v == 0))))
            rail[v] = pts
            w.part = "rod"
            w.rod(pts, 13, 13, 44, W.TEAMS[2], taper=lambda s: 1.25 - 0.55 * s)
        for i in range(2, 38, 3):
            for v in (-1, 0):
                a, b = rail[v][i], rail[v + 1][min(39, i + 1)]
                w.part = "rung"
                f = b - a
                L = np.linalg.norm(f)
                if L > 24:
                    w.plate(go((a + b) / 2), go(out(k, i / 40)[0]), go(f), (8, 8, L - 17), W.TEAMS[2])
        pts = []
        for s in np.linspace(0, 1, 60):
            r, h = shell(s)
            pts.append(go(at(turn(k) + 0.10 * math.sin(math.pi * s) * (1 if k % 2 else -1), max(16, r - 26), h)))
        w.part = "strut"
        w.rod(pts, 19, 19, 46, W.TEAMS[2], taper=lambda s: 0.8 + 0.7 * s)
    for i in range(5):                                                   # the knobbed end where all the struts meet
        r, h = (26, 40, 44, 34, 16)[i], -1052 - 20 * i
        for j in range(8):
            a = math.tau * (j + 0.5 * (i % 2)) / 8
            w.part = "knob"
            w.plate(go(at(a, r, h)), go(at(a, 1, -0.5 * (i - 2))), go(UP), (math.tau * r / 8 * 0.9, 12, 19), W.TEAMS[2])


def shell(s):
    """The side of the body from the feet of the arms (0) down to the point (1)."""
    h = 40 - 1080 * s
    r = 545 * (1 - s ** 2.1) ** 0.86 + 30 * s
    return r, h


def skin(w):
    """The body wall, clear as glass: a net of tiles with round windows, and a thin strip of it up the front of every arm."""
    rows = 27
    for i in range(rows):
        s = (i + 0.5) / rows
        (r, h), (r0, h0), (r1, h1) = shell(s), shell(s - 0.5 / rows), shell(s + 0.5 / rows)
        L = math.hypot(r1 - r0, h1 - h0)
        m = 8 * max(1, int(round(math.tau * r / 8 / 46)))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            col = a / math.tau * ARMS                                    # round windows, staggered like the holes in a net
            row = s * 5.4 + (0.5 if int(col) % 2 else 0)
            if 0.09 < s < 0.86 and math.hypot(col % 1 - 0.5, (row % 1 - 0.5) * 0.98) < 0.335:
                continue
            t = W.unit(at(a, r1 - r0, h1 - h0))
            n = W.unit(at(a, -(h1 - h0), r1 - r0))
            w.part = "skin"
            w.plate(go(at(a, r + 2, h)), go(n), go(t), (math.tau * r / m * 0.92, 8, L * 0.92), W.TEAMS[0])
    for k in range(ARMS):
        side = at(turn(k) + math.pi / 2, 1, 0)
        n_ = 24 if k % 2 == 0 else 19
        for i in range(n_):
            s = 0.04 + 0.9 * (i + 0.5) / n_
            n, t = out(k, s)
            wide = half(k, s) - 24
            if wide < 8:
                continue
            m = 1 if wide < 30 else 2 if wide < 56 else 3
            L = np.linalg.norm(arm(k, s + 0.45 / n_) - arm(k, s - 0.45 / n_))
            for j in range(m):
                if m == 3 and j == 1 and i % 3:
                    continue
                w.part = "skin"
                w.plate(go(arm(k, s) + side * wide * (2 * (j + 0.5) / m - 1) + n * 2), go(n), go(t), (2 * wide / m * 0.9, 7, L * 0.94), W.TEAMS[0])


def gut(w):
    """The mouth, a wide lipped ring above the core, and the short gullet of hoops that hands the catch down."""
    for i in range(6):
        r, h = 118 + 190 * (i / 5) ** 2, 470 + 26 * i
        m = int(math.tau * r / 34)
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            w.part = "lip"
            w.plate(go(at(a, r, h)), go(at(a, -0.5 - 0.1 * i, 1)), go(at(a, 1, 0.5 - 0.06 * i)), (math.tau * r / m * 0.9, 10, 38 + 5 * i), W.BLUE if i == 5 else W.TEAMS[0])


def catch(w, rng):
    """What the line has caught: little round algae in the current, most of them on their way in."""
    for k in range(34):
        a, q = rng.uniform(0, math.tau), rng.uniform(0, 1)
        c = at(a, 190 + 250 * q, 760 + 190 * rng.uniform(-1, 1) * (1 - 0.3 * q))
        r = rng.uniform(15, 27)
        for n in W.fibonacci(int(8 + r / 3)):
            w.part = "alga"
            w.plate(go(c + n * r), go(n), go(np.cross(n, UP + 0.013)), (r * 0.72, 7, r * 0.72), W.TEAMS[2] if k % 3 else W.BLUE)


def build(w):
    rng = np.random.default_rng(SEED)
    band(w)
    easel(w)
    skin(w)
    gut(w)
    catch(w, rng)
    for k in range(ARMS):
        for s, kind in ((0.25, W.CLIMB), (0.62, W.LEDGE)):
            n, _t = out(k, s)
            w.sow(go(arm(k, s) - n * 74), go(-n), kind)
        r, h = shell(0.3 + 0.05 * (k % 3))
        a = turn(k) + math.pi / ARMS
        w.sow(go(at(a, r + 14, h)), go(at(a, 1, -0.2)), (W.BED, W.WATER)[k % 2])
    land.first(w, "alga", "knob", "band", "hair", "rod", "rung", "strut", "lip", "skin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(at(0.0, 1110, 330), at(0.0, 0, -10), 118),
    "ride": eye(edge(0, 0.12, 1) + out(0, 0.12)[0] * 95 - out(0, 0.1)[1] * 30, edge(0, 0.8, 1) + out(0, 0.8)[0] * 20, 100),
    "above": eye(at(1.0, 180, 1120), at(1.0, 60, 0), 104, EX),
    "inside": eye(at(turn(2) + 0.3, 470, 560), at(turn(3), 640, 300), 104),
    "point": eye(at(2.0, 700, -860), at(2.0, 0, -420), 100),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Foam", "cytoplasm": ("Drop", "clumps"), "sky": "Abyss"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
