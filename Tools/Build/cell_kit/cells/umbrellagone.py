"""An umbrella blown inside out: eight bent ribs with their stays, torn panels between them, the pole with its catch, the hooked handle and the rain.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "umbrellagone"
SEED = 2163
NAME = "It Was Only a Cheap One"
DESCRIPTION = "It went at the corner. It always goes at the corner, where the wind has been waiting behind the bank. The core was dry until a second ago, tucked up under the middle where the ribs meet, and now the whole roof has gone up the other way like a tulip, and it can see the sky, and the sky is coming down. Eight ribs, eight stays, two of them bent. One panel has let go of its corner and is clapping. Fly up the outside of it with the wind, over the edge, and down into the bowl, where the rain is starting to collect. Somebody is holding on to the handle with both hands and walking backwards and laughing. There is a bin on the next corner with three more of them in it, all legs."
ORIGIN = {
    "maker": "a man in London who was laughed at for thirty years for carrying one",
    "today": "gusts of fifty, and it was on offer",
    "needs": "a roof that has turned into a bowl, and the wind that did it still going past",
}
CLOTH, RIB, RAIN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
A = W.unit([0.34, 0.90, 0.28])                                               # up the pole
X = W.unit(np.array([1.0, 0.0, 0.0]) - A * A[0])
Z = np.cross(X, A)
WIND = W.unit([0.86, 0.36, -0.36])


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def bowl(f, t):
    """The cloth, blown up the wrong way: angle f, and t from the pole (0) to the edge (1)."""
    k = f / (math.tau / 8)
    sag = abs((k % 1.0) - 0.5) * 2                                           # one at a rib, none between two
    r = 150 + 830 * math.sin(t * 1.25) - 60 * t * (1 - sag) ** 2
    h = -560 + 1120 * t ** 1.7 + 95 * t * (1 - sag) + 60 * t * math.cos(f - 0.7)
    return (X * math.cos(f) + Z * math.sin(f)) * r + A * h


def cloth(w):
    """Eight panels, one hanging by a corner and one with a hole."""
    n, m = 12, 13
    for s in range(8):
        for i in range(n):
            t = (i + 0.6) / n
            wide = np.linalg.norm(bowl((s + 0.02) * math.tau / 8, t) - bowl((s + 0.98) * math.tau / 8, t))
            cols = max(2, int(wide / 68))
            for j in range(cols):
                f = (s + 0.05 + 0.90 * (j + 0.5) / cols) * math.tau / 8
                p = bowl(f, t)
                if s == 1 and t > 0.45 and math.hypot(j - cols * 0.5, (i - 8.5)) < 2.2:
                    continue
                du, dv = bowl(f + 0.01, t) - p, bowl(f, t + 0.01) - p
                nn = W.unit(np.cross(du, dv))
                if s == 6 and t > 0.35:                                      # the one that is clapping
                    p = p + WIND * 210 * (t - 0.35) * (0.6 + math.sin(6 * t + j * 0.5))
                if ok(p):
                    w.part = "cloth"
                    w.plate(p, nn, dv, (wide * 0.90 / cols * 0.94, 11, 88), W.BLUE if i == n - 1 or (s % 2 and i % 4 == 1) else CLOTH)


def bones(w):
    """The ribs along the seams, the stays from the runner, the pole with its catch, and the hooked handle."""
    for s in range(8):
        f = s * math.tau / 8
        pts = [bowl(f, t) - A * 26 for t in np.linspace(0.02, 1.06, 26)]
        if s in (2, 5):                                                      # bent
            pts = [p if i < 16 else p + W.unit(np.cross(A, p)) * (i - 16) * 22 + A * (i - 16) * 12 for i, p in enumerate(pts)]
        w.part = "rib"
        w.rod([p for p in pts if ok(p, 470, 1130)], 34, 30, 64, RIB)
        d = X * math.cos(f) + Z * math.sin(f)
        q = bowl(f, 0.50) - A * 30 - d * 40
        w.part = "stay"
        w.rod([p for p in (d * 74 - A * 860 + (q - d * 74 + A * 860) * k for k in np.linspace(0, 1, 14)) if ok(p, 470, 1130)], 26, 24, 58, RIB)
        e = bowl(f, 1.07)
        if ok(e, 470, 1120):
            w.part = "tip"
            w.plate(e, A, d, (48, 46, 48), RAIN)
    for i in range(9):
        a = -500 - 70 * i
        for j in range(6):
            g = math.tau * j / 6
            d = X * math.cos(g) + Z * math.sin(g)
            r = 46 if 4 < i < 7 else 28
            p = A * a + d * r
            if ok(p):
                w.part = "pole"
                w.plate(p, d, A, (r * 0.98, 14, 65), W.BLUE if 4 < i < 7 else RIB)


def rain(w):
    """The rain, coming in on the wind, and a small pool already in the bottom of the bowl."""
    rng = np.random.default_rng(SEED)
    g = W.unit(-UP * 0.62 + WIND * 0.8)
    n = 0
    for t in range(4000):
        if n > 130:
            break
        p = W.unit(rng.normal(size=3)) * rng.uniform(620, 1120)
        if not ok(p) or np.linalg.norm(p - SHOTS["whole"]["pos"]) < 420:
            continue
        n += 1
        w.part = "rain"
        w.plate(p, W.tangent_pair(g)[0], g, (22, 20, 104), RAIN)
        if n % 3 == 0:
            w.plate(p + g * 100, W.tangent_pair(g)[0], g, (15, 14, 66), RAIN)


def build(w):
    bones(w)
    cloth(w)
    rain(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tip", "rib", "stay", "pole", "cloth", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(Z * 1040 - A * 330 + X * 160, A * 20, 114),
    "bowl": eye(A * 1010 + Z * 420, -A * 60, 106),
    "under": eye(-A * 700 + X * 780, A * 60, 104),
    "edge": eye(-X * 560 + A * 930 + Z * 120, A * 60, 104),
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Onlyashower", "cytoplasm": ("Overthebar", "streams"), "sky": "Parasol"}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PricklyPear", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 3), ("Starling", "Charge", 4), ("Hedgehog", "Mass", 2), ("Koi", "Time", 3))]
HIVES = []
