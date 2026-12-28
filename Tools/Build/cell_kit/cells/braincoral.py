"""One brain coral grown right round the core: tall walls that wind and never cross, with canyons between them.

The canyons are where a pilot flies, walls on both sides and a crust for a floor. Low doors through the walls lead
from one canyon to the next, and where a polyp's mouth opens in the floor a pilot can drop to the core beneath.
"""
import math

import numpy as np

import ground as G
import world as W

KEY = "braincoral"
SEED = 71
NAME = "Brain Coral"
DESCRIPTION = "One coral has grown right round the core, all folds and winding canyons. Race the canyon floor between its walls, duck through a low door into the next, or dive down a polyp's mouth to the core."
PARTS = {"nucleus": "Turtlereef", "membrane": "Labyrinths", "cytoplasm": ("Plankton", "layers"), "sky": "Justbehindtheears"}
ORIGIN = {
    "maker": "a brain coral whose first wall grew on the core and folded wherever it met itself",
    "today": "BrainCoral grows the same folded walls at garden size (FigureFlora, ECOSYSTEM 73) and seeds itself across the canyons",
    "needs": "a plant with no last prism, that keeps growing along its own edge until the core is covered",
}
FINE = 13.2
FLOOR, FOOT, TOP = 548.0, 566.0, 826.0
LAYERS = 5
SECTION = 2.2          # radians of ridge a team holds in one stretch


def build(w):
    runs, field = G.maze(SEED, FINE)
    high = (TOP - FOOT) / LAYERS
    runs.sort(key=lambda r: -np.linalg.norm(np.diff(r, axis=0), axis=1).sum())
    dealt = 0                                                     # sections of ridge handed out so far
    for run in runs:
        length = np.linalg.norm(np.diff(run, axis=0), axis=1).sum()
        if length < 0.55:
            continue
        parts = max(1, round(length / SECTION))                   # a ridge changes hands every few doors, so the sides match
        first = dealt
        dealt += parts

        def team(share, first=first, parts=parts):
            return (first + int(share * parts * 0.9999)) % 3
        tall = 1.0 if length > 2.2 else 0.72                      # a small ring of coral stands lower
        for lay in range(LAYERS):
            t = (lay + 0.5) / LAYERS
            r = FOOT + (TOP - FOOT) * tall * t
            step = 31.0
            n = max(8, int(round(length * r / step)))
            p = W.resample(run, length / n)
            turn = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)])
            for k in range(len(p) - 1):
                c = W.unit(p[k] + p[k + 1])
                go = p[k + 1] - p[k]
                L = np.linalg.norm(go) * r
                if L < 8:
                    continue
                s = (turn[k] + turn[k + 1]) / 2
                door = (s % 1.10) < 0.21 and length > 1.4
                if door and lay <= 2:
                    continue
                lean = 9 * math.sin(s * 9 + lay * 0.8)              # the wall ripples a little as it rises
                side = W.unit(np.cross(go, c))
                w.part = "wall"
                w.plate(c * r + side * lean, side, go, (high * tall * 0.86, 7.5 - 0.6 * lay, L * 0.84), W.BLUE if lay == LAYERS - 1 else W.TEAMS[team(s / turn[-1])])
                if door and lay == 3 and 0.08 < (s % 1.10) < 0.13:
                    w.sow(c * (r - high * 0.5), -c, W.WATER)
        r = FOOT + (TOP - FOOT) * tall + 4                         # the crest: blades across the wall, and a pale cap
        n = max(8, int(round(length * r / 40)))
        p = W.resample(run, length / n)
        for k in range(len(p) - 1):
            c, go = W.unit(p[k] + p[k + 1]), W.unit(p[k + 1] - p[k])
            side = W.unit(np.cross(go, c))
            w.part = "crest"
            for m in (-1, 1):
                a = W.unit(side * m + c * 0.55)
                w.plate(c * (r + 9) + a * 17, go, a, (15, 4, 28), W.TEAMS[(team(k / (len(p) - 1)) + 1) % 3])
            if k % 5 == 2:
                w.sow(c * (r + 6), c, W.LEDGE)
    beds, mouths = [], []
    d = W.fibonacci(2600)
    f = np.abs(field(d))
    for i in np.argsort(-f):
        if f[i] > 1.5 and len(mouths) < 60 and all(d[i] @ q < math.cos(0.24) for q in mouths):
            mouths.append(d[i])
            u, v = W.tangent_pair(d[i])
            for j in range(12):                                   # tentacles round the mouth, leaning out
                a = j * math.tau / 12
                o = u * math.cos(a) + v * math.sin(a)
                w.part = "polyp"
                w.plate(d[i] * (FLOOR + 18) + o * 62, W.unit(d[i] - o * 0.7), W.unit(o + d[i] * 0.9), (9, 4, 34), W.TEAMS[len(mouths) % 3])
            w.sow(d[i] * 426, d[i], (W.CLIMB, W.BASKET)[len(mouths) % 2])
    w.part = "floor"                                              # a crust under the walls, open where a polyp's mouth goes down
    mouth = np.array(mouths)
    e = W.fibonacci(1900)
    g = np.abs(field(e))
    for i in range(len(e)):
        if g[i] < 1.02:
            u, v = W.tangent_pair(e[i])
            down = u * (field(W.unit(e[i] + u * 0.01)) - field(e[i])) + v * (field(W.unit(e[i] + v * 0.01)) - field(e[i]))
            w.plate(e[i] * FLOOR, e[i], down, (36, 5, 36), W.BLUE if g[i] < 0.62 else W.TEAMS[(int(np.argmax(mouth @ e[i])) + 1) % 3])
    for i in np.argsort(np.abs(f - 0.75)):
        if len(beds) < 90 and all(d[i] @ q < math.cos(0.16) for q in beds) and all(d[i] @ q < math.cos(0.13) for q in mouths):
            beds.append(d[i])
            w.sow(d[i] * (FLOOR + 4), d[i], W.BED)


def canyon(w=None):
    """A place on a canyon floor and the way it runs there."""
    _runs, field = G.maze(SEED, FINE)
    d = W.fibonacci(4000)
    f = np.abs(field(d))
    best = None
    for i in np.argsort(-f)[:400:8]:
        u, v = W.tangent_pair(d[i])
        for a in np.linspace(0, math.tau, 24, endpoint=False):
            o = u * math.cos(a) + v * math.sin(a)
            run = np.array([W.unit(d[i] * math.cos(q) + o * math.sin(q)) for q in np.linspace(0, 0.75, 16)])
            low = (np.sign(field(d[i])) * field(run)).min()
            if best is None or low > best[0]:
                best = (low, d[i], o)
    return best[1:]


_d, _o = canyon()
_side = np.cross(_d, _o)
SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 890, "distance": 0.98, "centreOrigin": True, "fov": 48},
    "canyon": {"pos": (_d * 700 - _o * 40).tolist(), "target": (W.unit(_d + _o * 0.55) * 670).tolist(), "fov": 84},
    "crest": {"pos": (_d * 1010 - _o * 120).tolist(), "target": (W.unit(_d + _o * 0.45) * 760).tolist(), "fov": 72},
    "down": {"pos": (_d * 1090 + _side * 60).tolist(), "target": (_d * 430 + _o * 60).tolist(), "fov": 62},
}
FLORA = [
    {"species": "BrainCoral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Anemone", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.7},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.9},
    {"species": "Coral", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.9},
    {"species": "Rosette", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Reed", "element": "Time", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Clawfish", "Time"), ("Brittlestar", "Charge"), ("Ray", "Space"), ("Copepod", "Time"), ("Salp", "Mass"), ("Shark", "Time"))]
HIVES = []
