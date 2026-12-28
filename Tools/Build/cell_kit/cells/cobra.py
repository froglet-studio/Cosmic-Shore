"""A king cobra on her nest: the one snake that builds. The core is the clutch she is wound round, and her hood is spread over it.

Three broad coils lie one on another round the lower half of the core, on a heap of leaves she dragged there. From the last of them
the neck goes straight up behind and leans over, hood open, ribs showing through it and a ring on either side.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "cobra"
SEED = 223
NAME = "The Hood"
DESCRIPTION = "A king cobra wound round the core on a nest of leaves, her neck up and her hood spread over it. Run the grooves between her coils, climb the back of the hood along its ribs, and drop past her tongue."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Doublewindsor", "cytoplasm": ("Charmed", "even"), "sky": "Allintogether"}
ORIGIN = {
    "maker": "a living snake that gathers fallen leaves into a nest and will not leave it",
    "today": "eggs and hives are left to look after themselves",
    "needs": "a guard: a creature that stays with what it laid and rises when a vessel comes near",
}
Y = W.unit(np.array([0.12, 0.98, 0.16]))
Z = W.unit(np.array([0.80, 0.0, 0.60]) - Y * (np.array([0.80, 0.0, 0.60]) @ Y))      # the way she looks
X = np.cross(Y, Z)
SCALE, BAND, LEAF = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]


def at(x, y, z):
    return X * x + Y * y + Z * z


# the coils: tail tip low on the outside, winding up and in, then the neck
def coil(t):
    """t 0..1 over the wound part."""
    a = math.tau * 2.75 * t - math.pi * 0.5 - math.tau * 0.75 + math.pi
    r = 800 - 130 * t ** 1.3
    y = -740 + 520 * t
    r = max(r, math.sqrt(max(0, 640 ** 2 - y * y)))
    return at(math.cos(a) * r, y, math.sin(a) * r)


_end = coil(1.0)
_dir = W.unit(coil(1.0) - coil(0.985))
_neck = B.bezier([_end, _end + _dir * 420 + Y * 30, at(0, 60, -1110), at(0, 620, -1000), at(0, 1210, -740), at(0, 890, 0)], 70)
_P = np.vstack([[coil(t) for t in np.linspace(0, 1, 240)], _neck[1:]])
_L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))])
_P = np.array([[np.interp(q, _L, _P[:, i]) for i in range(3)] for q in np.linspace(0, _L[-1], 420)])
NECK = np.interp(240, np.arange(len(_L)), _L) / _L[-1]       # where the wound part ends
SNAKE = B.path(list(_P))


def girth(s):
    return float(np.interp(s, (0, 0.12, 0.35, NECK, NECK + 0.05, 0.94, 0.97, 1), (12, 46, 98, 112, 104, 96, 96, 90)))


SKIN = B.Body(SNAKE, girth, lambda s: girth(s) * 0.92)
S0, S1 = NECK + (1 - NECK) * 0.34, NECK + (1 - NECK) * 0.96      # the length that carries the hood


def snake(w):
    long = SKIN.length(200)
    rows = int(long / 50)

    def paint(s, f, i, k):
        if abs(f) > 2.2:
            return LEAF
        return BAND if i % 9 in (0, 1) else SCALE
    w.part = "scale"
    for i in range(rows):                                # diamond scales, each row set between the last, tips standing off
        s = (i + 0.5) / rows
        if s > 0.975:
            break
        c, z, o, b = SKIN.frame(s)
        n = max(5, int(round(math.tau * girth(s) / 50)))
        for k in range(n):
            f = ((k + 0.5 * (i % 2)) / n * math.tau + math.pi) % math.tau - math.pi
            q = SKIN.out(s, f)
            g = W.unit(-z + q * 0.13)
            w.plate(SKIN.at(s, f, 5), W.unit(q - g * (q @ g)), g, (math.tau * girth(s) / n * 0.86, 13, long / rows * 1.16), paint(s, f, i, k))


def hood_half(t):
    """Half the hood's width, along its curve."""
    return 1000 * math.sin(math.pi * min(1, 0.05 + 0.93 * t ** 0.9)) ** 0.7


def hood_at(t, v, lift=0.0):
    """t along the neck, v -1..1 across: a sheet bent round the core the way a hand shields a flame."""
    c = SNAKE(S0 + (S1 - S0) * t)
    h = c @ Y
    back = max(260.0, math.sqrt(max(0.0, c @ c - h * h)))
    a = v * hood_half(t) / back
    a = 1.75 * math.tanh(a / 1.75)
    p = Y * (h - 60 * v * v) + (-Z * math.cos(a) + X * math.sin(a)) * (back + 26)
    return p + W.unit(p) * lift


def mark(p, m):
    """The pale ring on each side of the hood, laid in its own panes."""
    q = np.linalg.norm(p - hood_at(0.66, m * 0.50))
    return W.BLUE if q < 50 else LEAF if q < 150 else None


def hood(w):
    n = 22
    for i in range(n):
        t = (i + 0.5) / n
        for m in (-1, 1):
            cols = max(1, round((hood_half(t) - 80) / 66))
            v0 = 80 / hood_half(t)
            for k in range(cols):
                v = m * (v0 + (1 - v0) * (k + 0.5) / cols)
                p = hood_at(t, v)
                x = hood_at(t, v + 0.02) - hood_at(t, v - 0.02)
                y = hood_at(min(1, t + 0.02), v) - hood_at(max(0, t - 0.02), v)
                w.part = "hood"
                nrm = np.cross(x, y)
                L = np.linalg.norm(y) / (min(1, t + 0.02) - max(0, t - 0.02)) / n
                w.plate(p, nrm, y, ((hood_half(t) - 80) / cols * 0.86, 14, L * 0.88), W.BLUE if k == cols - 1 else mark(p, m) or (BAND if i % 6 in (1, 2, 3) else SCALE))
    w.part = "rib"
    for i in range(1, n, 2):
        t = (i + 1.0) / n
        for m in (-1, 1):
            w.rod([hood_at(t - 0.05 * abs(v), v, -24) for v in np.linspace(m * 0.2, m * 0.95, 11)], 24, 20, 60, W.BLUE, normal=lambda p: W.unit(p), taper=lambda q: 1.2 - 0.6 * q)


HB = SNAKE(0.985)
LOOK = W.unit(Z * 0.93 - Y * 0.36)
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
HEAD = B.Body(lambda s: HB + LOOK * (-150 + 640 * s) - CROWN * 40 * s * s, [(0, 110), (0.28, 226), (0.55, 214), (0.82, 172), (0.94, 112), (1, 24)], [(0, 90), (0.28, 142), (0.55, 138), (0.82, 104), (0.94, 70), (1, 16)], back=CROWN)


def head(w):
    w.part = "head"                                      # the great shields of a king cobra's crown, then the lips
    HEAD.lay(w, 15, 56, lambda s, f, i, k: LEAF if abs(f) > 1.9 else BAND if 1.35 < abs(f) else SCALE, thick=16, stagger=0.5, fill=0.92)
    for m in (-1, 1):
        w.part = "eye"
        p, n = HEAD.at(0.50, m * 1.12, 10), HEAD.out(0.50, m * 1.12)
        w.plate(p + n * 30, n, CROWN - n * (CROWN @ n), (18, 14, 60), W.BLUE)
        w.ring(p + n * 12, n, 36, 34, 18, 10, BAND, face="axis")
        w.ring(p, n, 74, 34, 24, 15, W.BLUE, face="axis")
        w.part = "nostril"
        w.ring(HEAD.at(0.93, m * 0.9, 6), HEAD.out(0.93, m * 0.9), 18, 15, 14, 7, W.BLUE, face="axis")
    w.part = "tongue"
    tip = HEAD.path(1.0)
    root = [tip + LOOK * 150 * t - CROWN * (24 + 30 * t * t) for t in np.linspace(0, 1, 5)]
    w.rod(root, 20, 9, 34, BAND, normal=CROWN)
    for m in (-1, 1):
        w.rod([root[-1] + LOOK * 120 * t + np.cross(CROWN, LOOK) * m * 74 * t ** 1.4 + CROWN * 50 * t * t for t in np.linspace(0, 1, 5)], 14, 8, 28, BAND, normal=CROWN, taper=lambda t: 1.1 - 0.7 * t)


def leafplate(w, p, g, nrm, L, dom):
    """A fallen leaf: two halves folded along a rib."""
    side = np.cross(g, nrm)
    w.rod([p + g * L * t - nrm * 20 * t * t for t in np.linspace(-0.62, 0.55, 6)], 11, 11, L * 0.2, W.BLUE, normal=nrm)
    for i in range(4):
        t = (i + 0.5) / 4
        h = L * 0.26 * math.sin(math.pi * (0.14 + 0.78 * t))
        for m in (-1, 1):
            q = W.unit(side * m + g * 0.35)
            w.plate(p + g * L * (t - 0.5) + q * (h * 0.55 + 4) + nrm * h * 0.22, W.unit(nrm - side * m * 0.4), q, (L * 0.225, 8, h), dom)


def nest(w):
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    w.part = "egg"
    for k in range(9):                                   # the clutch, in the gap under the lowest coil
        a = k * math.tau / 9 + 0.2
        c = at(math.cos(a) * (170 + 130 * (k % 2)), -620 - 40 * (k % 2), math.sin(a) * (170 + 130 * (k % 2)))
        c = W.unit(c) * 560
        ax = W.unit(np.cross(c, X + Z * 0.4 * (k % 3 - 1)))
        B.Body(lambda s: c + ax * 150 * (s - 0.5), [(0, 26), (0.2, 56), (0.5, 66), (0.8, 54), (1, 22)], back=W.unit(c)).lay(w, 5, 44, BAND, thick=9, stagger=0.5)
    rm.see()
    for i, d in enumerate(D.scatter(rng, 900, 0.075)):   # the heap of leaves: a bowl, thickest underneath
        h = d @ Y
        r = 1080 - 150 * ((i * 0.618) % 1)
        if h > -0.30 or not rm.free(d * r, 62, 5):
            continue
        u, v = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        g = W.unit(u * math.cos(a) + v * math.sin(a) + d * rng.uniform(-0.25, 0.25))
        nrm = W.unit(-d - g * (-d @ g))
        w.part = "leaf"
        leafplate(w, d * r, g, nrm, rng.uniform(130, 210), LEAF if n % 5 else W.BLUE)
        if n % 6 == 0:
            w.sow(d * (r - 40), -d, W.LEDGE if n % 12 else W.BASKET)
        n += 1
        if n % 8 == 0:
            rm.see()
    rm.see()
    n = 0
    for d in D.scatter(rng, 260, 0.20):                  # bamboo standing round the clearing, behind and beside her
        if n >= 15 or d @ Y < -0.25 or d @ Y > 0.55 or d @ Z > -0.30:
            continue
        lean = W.unit(np.cross(d, X * 0.2 + Z)) * rng.uniform(-0.2, 0.2)
        P = [q for q in ((d * 1060 + (Y + lean) * h) for h in np.linspace(-620, 620, 15))]
        P = [q * min(1, 1130 / np.linalg.norm(q)) for q in P]
        if not all(rm.free(q, 44, 6) for q in P[::2]):
            continue
        w.part = "cane"
        for j in range(len(P) - 1):
            a, b = P[j], P[j + 1]
            g = W.unit(b - a)
            L = np.linalg.norm(b - a)
            for k in range(6):
                u, v = W.tangent_pair(g)
                o = u * math.cos(k * math.tau / 6) + v * math.sin(k * math.tau / 6)
                w.plate((a + b) / 2 + o * 24, o, g, (22, 10, L * 0.86), LEAF)
        rm.see()
        n += 1


def build(w):
    snake(w)
    hood(w)
    head(w)
    nest(w)
    B.first(w, "eye", "nostril", "tongue", "rib")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 7, air=(640, 1050))
    B.plots(w, W.LEDGE, 6, air=(640, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1080 + X * 330 + Y * 230).tolist(), "target": (Y * 150).tolist(), "fov": 108},
    "side": {"pos": (X * 1100 + Y * 200 + Z * 330).tolist(), "target": (Y * 60 - Z * 60).tolist(), "fov": 106},
    "head": {"pos": (Z * 1080 + Y * 330 + X * 330).tolist(), "target": (HB + LOOK * 60).tolist(), "fov": 84},
    "hood": {"pos": (Z * 260 + Y * 480 + X * 860).tolist(), "target": (Y * 460 - Z * 520).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Mass", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "VeilLantern", "element": "Charge", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cobra", "Time"), ("Cobra", "Mass"), ("LeafInsect", "Charge"), ("TreeFrog", "Space"), ("Butterfly", "Time"))]
HIVES = []
