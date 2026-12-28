"""An old push mower with the core for its axle: six blades wound round it in a slow twist, two toothed wheels, the grass standing in front, the cut stripe behind and the clippings in the air.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "inthestripes"
SEED = 2191
NAME = "He Does It in Stripes"
DESCRIPTION = "Up, and turn, and down, and turn. It has to be straight, because of next door. The core is the axle of an old mower, the sort that you push, and six blades go round it in a long slow twist, so that only one point of one of them is ever cutting anything, and it sounds like scissors running. Fly in through the reel, between one blade and the next, you will have to go round with it a bit. In front of you the grass is up to here and there are daisies in it. Behind you there is a stripe. It is a very good stripe. Everything that was in it is in the air, and it smells green, and that is the grass shouting. There is a hedgehog who comes at night to look at the edges. Do not walk on it. Not for an hour. Go round."
ORIGIN = {
    "maker": "a man in Stroud who saw a machine for shaving cloth, and thought of his lawn",
    "today": "the first dry Saturday since March",
    "needs": "blades that wind round and round a middle, tall green on one side of it and none on the other",
}
GRASS, CLIP, BLADE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
X = W.unit([0.80, 0.06, 0.60])                                               # along the axle
Y = W.unit(UP - X * float(UP @ X))
Z = np.cross(X, Y)                                                           # behind
if Z[2] > 0:
    Z = -Z
R = 560.0
GROUND = -700.0


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def reel(w):
    """The reel: six long blades wound a third of the way round, on five spiders, with the straight blade that they cut against."""
    for k in range(6):
        for i in range(-11, 12):
            x = i * 66.0
            f = math.tau * k / 6 + 0.0021 * x
            d = Y * math.cos(f) + Z * math.sin(f)
            along = W.unit(X + np.cross(X, d) * 0.0021 * R)
            for j, r in enumerate((R - 38, R + 30)):
                p = X * x + d * r
                if ok(p):
                    w.part = "blade"
                    w.plate(p, W.unit(np.cross(along, d)), along, (62, 20 if j == 0 else 11, 69), W.BLUE if j else BLADE)
    for x in (-700, 0, 700):
        for k in range(6):
            f = math.tau * k / 6 + 0.0021 * x
            d = Y * math.cos(f) + Z * math.sin(f)
            for r in ((110, 180, 250, 320, 390, 460) if x else ()):
                p = X * x + d * r
                if ok(p):
                    w.part = "spider"
                    w.plate(p, X, d, (52, 14, 64), BLADE)
    for i in range(-11, 12):
        for j in range(2):
            p = at(i * 70, -622 - 18 * j, 40 + 66 * j)
            if ok(p):
                w.part = "bed"
                w.plate(p, Y + Z * 0.3, X, (62, 20, 66), W.BLUE if j == 0 else BLADE)


def wheels(w):
    """A wheel at each end, with treads across the rim and seven spokes."""
    for s in (-1, 1):
        c = X * s * 860
        for j in range(34):
            f = math.tau * j / 34
            d = Y * math.cos(f) + Z * math.sin(f)
            p = c + d * 640
            if ok(p):
                w.part = "wheel"
                w.plate(p, d, X, (math.tau * 640 / 34 * 0.92, 17, 100), W.BLUE if j % 2 else BLADE)
        for k in range(7):
            f = math.tau * k / 7 + 0.2
            d = Y * math.cos(f) + Z * math.sin(f)
            for i in range(8):
                p = c + d * (80 + 68 * i)
                if ok(p):
                    w.part = "wheel"
                    w.plate(p, X, d, (40, 22, 63), BLADE)
    for s in (-1, 1):                                                        # the handles, going back and up to somebody
        pts = [at(s * (780 - 380 * t), 40 + 700 * t, 200 + 720 * t) for t in np.linspace(0, 1, 16)]
        w.part = "handle"
        w.rod([p for p in pts if ok(p, 470, 1130)], 48, 40, 64, CLIP)


def lawn(w):
    """The lawn: long bent blades with daisies in front of the mower, and a short clean stripe behind it."""
    rng = np.random.default_rng(SEED)
    for i in range(-13, 14):
        for j in range(-13, 14):
            x, z = i * 78.0 + rng.uniform(-20, 20), j * 78.0 + rng.uniform(-20, 20)
            y = GROUND + 0.00012 * (x * x + z * z)
            cut = z > 30 and abs(x) < 800
            p0 = at(x, y, z)
            if not ok(p0, 640):
                continue
            if (i + j) % 2 == 0:
                w.part = "earth"
                w.plate(p0 - Y * 34, Y, X, (104, 12, 104), W.BLUE)
            if cut:
                lean = 0.55 if (int((x + 800) // 270) % 2) else -0.55        # the stripes: rolled one way, then the other
                for e in (-22, 22):
                    p = p0 + Y * 12 + X * e
                    if ok(p):
                        w.part = "stubble"
                        w.plate(p, Z, W.unit(Y + Z * lean), (26, 14, 56), GRASS if lean > 0 else W.BLUE)
                continue
            if math.hypot(x, z) < 330 and z < 0:
                continue
            tall = rng.uniform(2.6, 4.6)
            bend = W.unit(X * rng.normal() + Z * (rng.normal() - 0.4))
            q, g = p0, Y
            for k in range(int(tall)):
                g = W.unit(g + bend * 0.17 * (k + 0.4))
                p = q + g * 40
                if ok(p):
                    w.part = "grass"
                    w.plate(p, W.unit(np.cross(g, np.cross(bend, g))), g, (40 - 8 * k, 15, 76), GRASS)
                q = q + g * 80
            if rng.uniform() < 0.11:
                for k in range(8):
                    f = math.tau * k / 8
                    d = X * math.cos(f) + Z * math.sin(f)
                    p = q + d * 44 + Y * 12
                    if ok(p):
                        w.part = "daisy"
                        w.plate(p, Y + d * 0.3, d, (28, 13, 52), W.BLUE)
                if ok(q + Y * 16):
                    w.part = "daisy"
                    w.plate(q + Y * 16, Y, X, (32, 24, 32), CLIP)


def clippings(w):
    """What was in the stripe: thrown up and back over the top in a long loose arc."""
    rng = np.random.default_rng(SEED + 1)
    for i in range(130):
        t = rng.uniform(0, 1) ** 0.8
        f = -0.7 + 2.5 * t
        r = 690 + 270 * t + rng.normal() * 46
        d = Y * math.sin(f) + Z * math.cos(f) * (0.9 if t < 0.5 else 1.0)
        p = d * r + X * rng.uniform(-640, 640)
        if ok(p, 640) and np.linalg.norm(p - SHOTS["whole"]["pos"]) > 330:
            w.part = "clipping"
            g = W.unit(np.cross(X, d) + rng.normal(size=3) * 0.7)
            w.plate(p, W.tangent_pair(g)[0], g, (24, 22, 62), CLIP)


def build(w):
    reel(w)
    wheels(w)
    lawn(w)
    clippings(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blade", "spider", "bed", "wheel", "handle", "daisy", "grass", "stubble", "earth", "clipping")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(330, 330, -1020), at(0, -60, 0), 114),
    "stripe": eye(at(-300, 420, 960), at(0, -160, 0), 108),
    "reel": eye(at(120, 640, -640), at(60, 0, 0), 100),
    "side": eye(at(1110, 60, -120), at(0, -40, 0), 108),
}
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Dandelions", "cytoplasm": ("Spore", "streams"), "sky": "Stillgoing"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hedgehog", "Mass", 2), ("Starling", "Space", 4), ("Beetle", "Charge", 4), ("Hare", "Time", 3))]
HIVES = []
