"""A cable on the bed of the ocean, cut back in steps the way a salesman shows it: tar and yarn, two coats of steel wire, copper, and light in the middle.

Each coat winds the opposite way to the one under it, so that a pull on the end tightens them against each other and it does not spin.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "bottomofthesea"
SEED = 1567
NAME = "Are You Still There"
DESCRIPTION = "Somebody on one side of the ocean has said something, and is waiting. It has gone down the beach, into the sea and over the edge, and it is about here, in the dark, four miles down, in a thread of glass as thick as a hair. Round the glass there is copper. Round the copper there is steel, twice. Round the steel there is tar and string, and a crab. Fly in along the threads with the light, past the end of each coat, and round the core to the other side. The answer will be along in a minute."
ORIGIN = {
    "maker": "two people a long way apart",
    "today": "the question is half way there",
    "needs": "a road through the wall between two cells that only a word can use",
}
GLASS, COPPER, STEEL = W.TEAMS
A = W.unit([0.62, 0.26, 0.74])                                               # the way the cable runs, bare end first
UP = np.array([0.0, 1.0, 0.0])
S = W.unit(np.cross(UP, A))
T = np.cross(A, S)
COATS = (("yarn", 960, -700, -0.0030, 44, STEEL), ("steel", 860, -430, 0.0036, 34, STEEL), ("wire", 750, -130, -0.0042, 30, STEEL), ("copper", 640, 190, 0.0, 22, COPPER))


def turn(a):
    return S * math.cos(a) + T * math.sin(a)


def coats(w):
    """From the outside in, each stopping short of the last."""
    for name, R, end, lay, n, dom in COATS:
        for j in range(n):
            P = []
            for h in np.arange(-1000, end + 30, 30.0):
                p = A * h + turn(math.tau * j / n + lay * h) * R
                if np.linalg.norm(p) < 1118:
                    P.append(p)
            if len(P) < 3:
                continue
            wide = math.tau * R / n * 0.80
            w.part = name
            if name == "yarn":
                w.rod(P, wide, 12, 84, W.BLUE if j % 4 else dom, normal=turn(math.tau * j / n))
            elif name == "copper":
                w.rod(P, wide * 1.12, 11, 72, dom, normal=turn(math.tau * j / n))
            else:
                w.rod(P, wide * 0.62, wide * 0.40, 86, W.BLUE if j % 5 == 0 else dom, normal=turn(math.tau * j / n))
        m = int(math.tau * R / 60)                                           # a binding at the cut end
        for j in range(m):
            o = turn(math.tau * j / m)
            p = A * (end + 26) + o * (R + 4)
            if np.linalg.norm(p) < 1130:
                w.part = "binding"
                w.plate(p, o, np.cross(A, o), (22, 24, 54), W.BLUE if name != "copper" else COPPER)


def threads(w):
    """Twelve threads of glass, opening like a flower as they leave the copper, with the light going along inside each in a zigzag."""
    for j in range(12):
        a0 = math.tau * j / 12
        P = []
        for h in np.arange(-900, 1000, 24.0):
            spread = 0 if h < 250 else (h - 250) ** 1.5 * 0.020
            a = a0 + 0.0012 * h
            P.append(A * h + turn(a) * (520 + spread))
        P = [p for p in P if 452 < np.linalg.norm(p) < 1112]
        L = W.resample(np.array(P), 50)
        for i in range(len(L) - 1):                                          # a glass sleeve of three long staves
            g = W.unit(L[i + 1] - L[i])
            x, y = W.tangent_pair(g)
            c = (L[i] + L[i + 1]) / 2
            for q in range(4):
                f = math.tau * q / 4 + 0.4
                w.part = "glass"
                w.plate(c + (x * math.cos(f) + y * math.sin(f)) * 40, x * math.cos(f) + y * math.sin(f), g, (36, 8, 46), W.BLUE if i % 7 == 6 else GLASS)
            if (i + 3 * j) % 9 < 5:                                          # a word: five beats of light, then a gap
                z = 1 if i % 2 else -1
                w.part = "light"
                w.plate(c, y, W.unit(g + x * 0.8 * z), (15, 15, 44), COPPER if j % 2 else STEEL)


def bed(w):
    """The floor of the sea, soft, heaped up along the cable where it has been lying."""
    rng = np.random.default_rng(SEED)
    for i in range(-16, 17):
        for j in range(-16, 17):
            x, z = (i + 0.5 * (j % 2)) * 68, j * 60
            d2 = 1125 ** 2 - x * x - z * z
            if d2 < 640 ** 2:
                continue
            p = np.array([x, -math.sqrt(d2) + 14 * math.sin(x / 120) * math.cos(z / 160), z])
            w.part = "mud"
            w.plate(p, -W.unit(p), W.unit(np.array([1.0, 0, 0.0])), (56, 10, 62), W.BLUE)
    for k in range(9):                                                       # lumps of metal that grow there, a finger's width in a million years
        f = math.tau * k / 9
        c = np.array([math.cos(f) * 560, -860, math.sin(f) * 560]) * (1 + 0.1 * math.sin(k * 3))
        c = W.unit(c) * 1010
        for q in W.fibonacci(16):
            w.part = "lump"
            w.plate(c + q * (46 + 14 * rng.random()), q, W.tangent_pair(q)[0], (38, 13, 38), GLASS if k % 2 else W.BLUE)


def build(w):
    threads(w)
    coats(w)
    bed(w)
    rng = np.random.default_rng(SEED + 1)
    e = setting.Empty(w, A, 300)
    for k, p in enumerate(e.places(44, 34, 100, low=480)):                   # snow, of the sort they get down there
        n = W.unit(rng.normal(size=3))
        w.part = "snow"
        w.plate(p, n, W.tangent_pair(n)[0], (24, 8, 24), W.BLUE if k % 4 else GLASS)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 1000), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "light", "glass", "binding", "copper", "wire", "steel", "yarn", "lump", "mud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(A * 1090 + S * 240 + UP * 170, A * -40, 112),
    "steps": eye(A * 330 + S * 1060 + UP * 240, A * -120, 108),
    "in": eye(A * 700 + S * 330 + T * 200, -A * 600 + S * 420 + T * 260, 100),
    "side": eye(-A * 560 - S * 960 + UP * 330, A * 60, 108),
}
PARTS = {"nucleus": "Splash", "membrane": "Buildingsite", "cytoplasm": ("Krill", "layers"), "sky": "Upwelling"}
FLORA = [
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TubeWorm", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 3), ("SeaSpider", "Space", 3), ("Squid", "Time", 2), ("Isopod", "Charge", 3))]
HIVES = []
