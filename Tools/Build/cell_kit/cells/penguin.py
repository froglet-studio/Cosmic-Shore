"""An emperor penguin with the core for its egg, kept warm under its coat all winter.

The great bird is hollow round the core: its coat is a room with a slit down the front where the egg shows, and a chick looks out at
the foot of it. All round the wall the rest of the colony stands close with its back to the wind.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "penguin"
SEED = 163
NAME = "Midwinter"
DESCRIPTION = "A great penguin stands through the winter with the core for its egg. Slip in through the fold of its coat, circle the warm room inside, and come out among the huddle."
PARTS = {"nucleus": "Penguinmarch", "membrane": "Icefishing", "cytoplasm": ("Krill", "beads"), "sky": "Rookery"}
ORIGIN = {
    "maker": "a living bird that took the core for its egg, and the colony that closed in round it against the wind",
    "today": "a creature's young start as sparks and nobody looks after them",
    "needs": "brooding: a parent that covers its young, and a crowd that takes turns on the cold side",
}
Y = W.unit(np.array([-0.12, 0.98, -0.14]))
Z = W.unit(np.array([0.50, 0.0, 0.86]) - Y * (np.array([0.50, 0.0, 0.86]) @ Y))      # the way it faces
X = np.cross(Y, Z)
COAT, PALE, GOLD = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def at(x, y, z):
    return X * x + Y * y + Z * z


BODY = B.Body(lambda s: at(0, -860 + 1640 * s, -30 + 50 * s), [(0, 330), (0.12, 520), (0.36, 650), (0.58, 630), (0.74, 480), (0.87, 310), (1, 230)],
              [(0, 300), (0.12, 520), (0.36, 650), (0.58, 620), (0.74, 470), (0.87, 300), (1, 220)], back=-Z)
LOOK = W.unit(Z * 0.90 - Y * 0.26)
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
SIDE = np.cross(CROWN, LOOK)
HC = at(0, 868, 60)
HEAD = B.Body(lambda s: HC + LOOK * (-230 + 430 * s), [(0, 120), (0.25, 240), (0.52, 250), (0.78, 170), (1, 60)],
              [(0, 118), (0.25, 226), (0.52, 232), (0.78, 146), (1, 52)], back=CROWN)


def slit(s):
    """Half the width of the opening in the coat, as an angle."""
    return 0.74 * max(0.0, math.sin(math.pi * min(1, max(0, (s - 0.16) / 0.60)))) ** 0.7


def penguin(w):
    def coat(s, f, i, k):
        a = abs(f)
        if s > 0.80 and 1.0 < a < 2.4:
            return GOLD
        edge = 1.72 - 0.25 * s
        return COAT if a < edge or s > 0.93 else W.BLUE if a < edge + 0.16 else PALE
    w.part = "coat"
    B.tufts(w, BODY, 34, 92, coat, out=0.10, long=1.25, thick=10, skip=lambda s, f, i, k: math.pi - abs(f) < slit(s), seed=1)
    w.part = "fold"                                      # the two rolled edges of the brood fold
    for m in (-1, 1):
        S = np.linspace(0.16, 0.76, 66)
        P = [BODY.at(s, m * (math.pi - slit(s)), 26) for s in S]
        w.rod(P, 58, 34, 56, lambda i, n: W.BLUE if i % 5 == 4 else PALE, normal=lambda p: p)
    w.part = "head"
    B.tufts(w, HEAD, 15, 40, lambda s, f, i, k: GOLD if s < 0.62 and 1.05 < abs(f) < 2.1 else COAT, out=0.05, thick=9, seed=2)
    w.part = "beak"
    tip = HEAD.at(1, 0, 0)
    base = HEAD.path(1.0)
    for h, dom in ((20, COAT), (-14, GOLD)):
        w.rod([base + LOOK * 260 * t + CROWN * (h * (1.4 - 0.9 * t) - 60 * t * t) for t in np.linspace(-0.12, 1, 10)], 112, 52, 40, dom, normal=CROWN, taper=lambda t: 1.05 - 0.75 * t)
    for m in (-1, 1):
        w.part = "eye"
        p, o = HEAD.at(0.74, m * 1.0, 10), HEAD.out(0.74, m * 1.0)
        w.ring(p + o * 6, o, 34, 20, 14, 10, PALE, face="axis")
        w.plate(p + o * 12, o, LOOK, (40, 16, 40), W.BLUE)
        w.part = "flipper"                               # held a little out from the coat
        P = [at(m * 440, 420, -40), at(m * 740, 330, 10), at(m * 960, 0, 40), at(m * 930, -330, 30), at(m * 850, -470, 10)]
        F = B.Body(B.path(P, 60), [(0, 70), (0.2, 130), (0.6, 124), (0.88, 74), (1, 26)], [(0, 60), (0.2, 34), (1, 14)], back=None)
        F.back = X * m
        B.tufts(w, F, 17, 46, lambda s, f, i, k: COAT if abs(f) < 1.57 else PALE, along=1, out=0.06, seed=4 + m)
        w.part = "foot"
        c = at(m * 210, -900, 230)
        for k in (-1, 0, 1):
            g = W.unit(Z * 0.9 + X * (0.30 * m + 0.42 * k) - Y * 0.14)
            w.rod([c + g * L for L in np.linspace(0, 250, 7)], 74, 40, 42, GOLD, normal=Y, taper=lambda t: 1.1 - 0.35 * t)
            w.rod([c + g * 262, c + g * 318 - Y * 26], 28, 24, 30, W.BLUE, normal=Y)
    w.part = "tail"
    for k in range(7):
        g = W.unit(-Z * 0.70 - Y * 0.62 + X * (k - 3) * 0.16)
        w.rod([at((k - 3) * 48, -800, -330) + g * L for L in np.linspace(0, 230, 6)], 46, 16, 46, COAT, normal=Y, taper=lambda t: 1.1 - 0.5 * t)


def bird(w, c, up, z, G, back, front, neck, chick=False):
    """A whole penguin, small. `c` is under its feet."""
    b = np.cross(up, z)
    p = lambda x, y, q: c + (b * x + up * y + z * q) * G
    w.part = "chick" if chick else "colony"
    fat = 1.25 if chick else 1.0
    body = B.Body(lambda s: p(0, 8 + 122 * s, 2), [(0, 26 * G * fat), (0.3, 40 * G * fat), (0.65, 36 * G * fat), (1, 20 * G)], back=-z)
    body.lay(w, 5, 27 * G, lambda s, f, i, k: back if abs(f) < 1.7 else (neck if i == 4 else front), thick=7, stagger=0.5)
    head = B.Body(lambda s: p(0, 122 + 40 * s, 4 + 3 * s), [(0, 19 * G), (0.5, 23 * G * fat), (1, 11 * G)], back=-z)
    head.lay(w, 2, 26 * G, front if chick else back, thick=7)
    w.rod([p(0, 146, 22), p(0, 140, 50)], 13 * G, 10 * G, 28 * G, W.BLUE, normal=up)
    for m in (-1, 1):
        w.rod([p(m * 38 * fat, 104, 0), p(m * 52 * fat, 70, 4), p(m * 50 * fat, 32, 6)], 23 * G, 7 * G, 36 * G, back, normal=b)
        w.plate(p(m * 15, 2, 18), up, z, (18 * G, 9, 36 * G), W.BLUE)


def colony(w):
    rng = np.random.default_rng(SEED)
    bird(w, at(0, -800, 640), Y, Z, 2.6, GOLD, PALE, PALE, chick=True)
    rm = D.Room(w)
    n = 0
    for d in W.fibonacci(150):
        c = d * 1128
        G = rng.uniform(1.02, 1.28)
        if n >= 58 or d @ Z > 0.62 or not rm.free(d * (1128 - 90 * G), 72 * G, 12):
            continue
        g = W.unit(np.cross(Y, d) * 0.9 + W.tangent_pair(d)[0] * 0.25 * rng.normal())      # all of them turned from the same wind
        g = W.unit(g - d * (g @ d))
        bird(w, c, -d, g, G, GOLD if n % 3 else COAT, PALE, PALE if n % 3 else GOLD)
        if n % 6 == 0:
            w.sow(d * (1128 - 178 * G), -d, W.LEDGE)
        n += 1
    w.part = "ice"                                       # what it stands on
    for k in range(60):
        r, a = 88 * math.sqrt(k + 0.5) * 0.66, k * W.GOLDEN
        w.plate(at(r * math.cos(a), -960 + 10 * (k % 3), r * math.sin(a) + 120), Y, X * math.cos(a * 3) + Z * math.sin(a * 3), (92, 26, 104), W.BLUE if k % 4 == 0 else PALE)
    snow(w, rng)
    w.part = "wind"
    rm = D.Room(w)
    for j in range(26):                                  # snow going by in long low streams
        lat = -1.05 + 1.35 * ((j * 0.618) % 1)
        a0, R = j * W.GOLDEN, 820 + 90 * ((j * 0.38) % 1)
        P = [((X * math.cos(a) + Z * math.sin(a)) * math.cos(q) + Y * math.sin(q)) * R for a, q in ((a0 + 1.5 * t, lat + 0.12 * math.sin(5 * t + j)) for t in np.linspace(0, 1, 40))]
        keep = [rm.free(p, 34, 16) and p @ Z < 250 for p in P]
        run = []
        for p, ok in zip(P + [None], keep + [False]):
            if ok:
                run.append(p)
            else:
                if len(run) > 7:
                    w.rod(run, 24, 10, 58, GOLD, normal=lambda p: p, taper=lambda t: 0.3 + 0.9 * math.sin(math.pi * min(1, max(0, t))))
                run = []


def snow(w, rng):
    """Flakes caught by the light, in the room under the coat and out in the wind."""
    w.part = "snow"
    rm = D.Room(w)
    n = 0
    for k, d in enumerate(W.fibonacci(210)):
        c = d * (505 if k % 3 == 0 else rng.uniform(720, 940))
        G = 0.62 if k % 3 == 0 else rng.uniform(0.9, 1.4)
        if n >= 64 or not rm.free(c, 44 * G, 8) or (k % 3 and d @ Z > 0.8):
            continue
        u, v = W.tangent_pair(W.unit(d + rng.normal(size=3) * 0.5))
        a = np.cross(u, v)
        for q in range(6):
            g = u * math.cos(q * math.pi / 3) + v * math.sin(q * math.pi / 3)
            s = np.cross(a, g)
            w.plate(c + g * 24 * G, a, g, (9 * G, 7, 40 * G), PALE if n % 2 else GOLD)
            for m in (-1, 1):
                b = W.unit(g + s * m * 1.2)
                w.plate(c + g * 27 * G + b * 13 * G, a, b, (7 * G, 6, 19 * G), W.BLUE)
        n += 1


def build(w):
    penguin(w)
    colony(w)
    B.first(w, "eye", "foot", "tail")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 8, air=(520, 1000))
    B.plots(w, W.WATER, 9, air=(520, 1000))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1170 + X * 330 - Y * 80).tolist(), "target": (Y * 90).tolist(), "fov": 104},
    "face": {"pos": (Z * 900 + X * 560 + Y * 560).tolist(), "target": (HC * 0.9).tolist(), "fov": 82},
    "inside": {"pos": (-Z * 470 + Y * 130 + X * 120).tolist(), "target": (Z * 500 - Y * 100).tolist(), "fov": 104},
    "back": {"pos": (-Z * 1060 + X * 520 + Y * 200).tolist(), "target": (Y * 40).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Snowflake", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Albatross", "Space"), ("Albatross", "Time"), ("Penguin", "Mass"), ("Penguin", "Time"), ("Glasscud", "Charge"), ("FeatherStar", "Space"))]
HIVES = []
