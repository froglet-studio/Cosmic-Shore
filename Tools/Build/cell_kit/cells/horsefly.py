"""The head of a horsefly with the core inside it, seen the way nobody wants to: two enormous eyes smooth as
glass and striped, with an open slot between each stripe and the next.

From the lenses slim rays run inward, so the inside of an eye is a forest of spokes. Between the eyes stands a
bristled face with two horns of feelers, three small extra eyes on the crown, and below, the blades it bites with.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "horsefly"
SEED = 77
NAME = "The Horsefly"
DESCRIPTION = "Two striped eyes the size of worlds, and you are inside the head behind them. Shoot out through the slot between two stripes, race along it like a gutter, and dive back in through the next. The blades below still cut."
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Whosthere", "cytoplasm": ("Burr", "even"), "sky": "Theywillallwantone"}
ORIGIN = {
    "maker": "a living fly big enough to land on a cell; this is only its moulted face",
    "today": "small fliers are born and starve (Bee, Dragonfly); none is ever large enough to look back at a pilot",
    "needs": "a creature whose eyes follow the nearest vessel, stripe by stripe",
}
FORE = W.unit(np.array([0.55, 0.10, 0.83]))
UP = W.unit(np.cross(FORE, np.array([0.8, 0.2, -0.4])))
SIDE = np.cross(UP, FORE)


def eye(d):
    """How far inside an eye the direction d is: above nought inside, below outside. Also which eye."""
    s, u, f = d @ SIDE, d @ UP, d @ FORE
    m = 1 if s > 0 else -1
    c = W.unit(np.array([0.86, 0.16, 0.42]))
    return 0.985 * 0 + (abs(s) * c[0] + u * c[1] + f * c[2]) - 0.43 - 0.10 * abs(u) + 0.0 * m, m


def radius(d):
    s, u, f = d @ SIDE, d @ UP, d @ FORE
    e, _m = eye(d)
    return 690 + 210 * min(1.0, max(0.0, e / 0.35)) ** 0.7 - 40 * u * u + 20 * f


def skin(d, out=0.0):
    return d * (radius(d) + out)


def stripe(d):
    """The bands lie across the eye and bow with it."""
    s, u, f = d @ SIDE, d @ UP, d @ FORE
    x = (u * 0.95 + 0.22 * f + 0.12 * s * s + 0.045 * math.sin(6 * f)) * 3.6 + 40.18
    return x


SLOT = 0.30


def band(d):
    """Which stripe a direction lies in, or None in the open slot between two."""
    x = stripe(d)
    return None if x % 1 > 1 - SLOT else W.TEAMS[int(x) % 2]


def along_stripe(m, x):
    """The line over eye m on which the stripes measure x, in unbroken runs."""
    f = W.unit(SIDE * m * 0.90 + FORE * 0.35)
    g = W.unit(np.cross(UP, f))
    runs, run = [], []
    for t in np.linspace(-1.75, 1.75, 260):
        lo, hi = -1.5, 1.5
        for _ in range(24):
            mid = (lo + hi) / 2
            d = W.unit((f * math.cos(t) + g * math.sin(t)) * math.cos(mid) + UP * math.sin(mid))
            lo, hi = (mid, hi) if stripe(d) < x else (lo, mid)
        if abs(stripe(d) - x) < 0.03 and eye(d)[0] > 0 and (d @ SIDE) * m > 0:
            run.append(d * radius(d))
        else:
            runs.append(run)
            run = []
    return [np.array(r) for r in runs + [run] if len(r) > 5]


def eyes(w):
    """Two smooth domes of lenses, laid in rows that run with the stripes, and an open slot between each stripe and the next."""
    rows = 4
    for m in (-1, 1):
        for k in range(35, 46):
            w.part = "facet"
            for j in range(rows):
                for run in along_stripe(m, k + (1 - SLOT) * (j + 0.5) / rows):
                    Q = W.resample(run, 25.0)
                    for i in range(1 + 2 * (j % 2) // 2, len(Q) - 1, 2):
                        n = W.unit(Q[i])
                        w.plate(Q[i], n, W.unit(Q[i + 1] - Q[i - 1]), (50, 17, 46), W.TEAMS[k % 2])
            w.part = "seam"                                  # each stripe is hemmed, and the hems are what a pilot steers by
            for x in (k - 0.055, k + 1 - SLOT + 0.055):
                for run in along_stripe(m, x):
                    w.rod(W.resample(run, 40) * 1.008, 15, 30, 44, W.BLUE, normal=W.unit, fill=0.96)
    w.part = "ray"
    P = np.array([d for d in W.fibonacci(1150) if eye(d)[0] > 0])
    for i, d in enumerate(P):
        if i % 4 == 0 and band(d) is not None:
            r0, r1 = 520 + 60 * (i % 2), radius(d) - 40
            w.rod([d * r0, d * r1], 11, 11, 62, W.TEAMS[2], normal=UP, taper=lambda t: 0.6 + 0.8 * t)
            w.part = "drop"
            w.add(d * (r0 - 16), W.frame(d, UP), (19, 19, 19), W.TEAMS[2])
            w.part = "ray"
        if i % 47 == 5:
            w.sow(d * (radius(d) + 34), d, W.LEDGE)
        if i % 47 == 28:
            w.sow(d * 640 + W.tangent_pair(d)[0] * 30, -d, W.BASKET)


def face(w):
    """Plates between the eyes, laid like short fur down the middle, and a rim of long hairs round each eye."""
    w.part = "face"
    for k, d in enumerate(W.fibonacci(1900)):
        e, m = eye(d)
        f = d @ FORE
        if e > -0.045 or f < -0.62:
            continue
        if d @ FORE < -0.25 and k % 3 == 0:
            continue
        down = W.unit(-UP + d * (d @ UP) + SIDE * 0.5 * (d @ SIDE))
        x = abs(d @ SIDE) * 5.5 + 0.8 * (d @ UP) + 7
        w.plate(skin(d, -6), W.unit(d + down * 0.42), down, (38, 13, 50), W.BLUE if k % 11 == 0 else W.TEAMS[2])
    w.part = "hair"
    rng = np.random.default_rng(SEED)
    for k, d in enumerate(W.fibonacci(2600)):
        e, m = eye(d)
        if not -0.045 < e < -0.012 or k % 2:
            continue
        lean = W.unit(d + SIDE * m * -0.5 + rng.normal(0, 0.12, 3))
        p = skin(d)
        w.rod([p, p + lean * 44, p + lean * 84 + d * 16], 8, 8, 42, W.TEAMS[2], normal=UP, taper=lambda t: 1.25 - 0.8 * t)
    w.part = "ocellus"                                       # three small plain eyes on the crown
    for a, b in ((0.0, 0.0), (-1, 1), (1, 1)):
        d = W.unit(UP * 0.93 + FORE * (0.30 - 0.15 * b) + SIDE * 0.105 * a)
        for q, (r, h) in enumerate(((36, 12), (27, 30), (13, 42))):
            w.ring(skin(d, h), d, r, 13, 11, 12 - 3 * q, W.TEAMS[2], face="out" if q == 0 else "axis")


def feelers(w):
    w.part = "feeler"
    for m in (-1, 1):
        d = W.unit(FORE * 0.97 + UP * 0.14 + SIDE * 0.085 * m)
        p = skin(d, 16)
        P = B.bezier([p, p + FORE * 110 + SIDE * m * 20, p + FORE * 210 + UP * 90 + SIDE * m * 80, p + FORE * 235 + UP * 210 + SIDE * m * 160], 44)
        P = [q for q in P if np.linalg.norm(q) < 1140]
        n = len(P)
        for i in range(0, n - 2, 2):                         # beads that swell at the third joint and end in a hooked whip
            t = i / n
            r = 13 + 21 * math.exp(-((t - 0.34) / 0.14) ** 2) - 6 * t
            z = W.unit(P[i + 2] - P[i])
            w.ring(P[i], z, r, 10, 8, 7, W.BLUE if i % 8 == 6 else W.TEAMS[2], face="out")


def bite(w):
    """The mouth: a soft split pad let down on a stalk, and six blades standing before it."""
    root = W.unit(-UP * 0.80 + FORE * 0.60)
    p0 = skin(root, -10)
    go = W.unit(-UP * 0.93 + FORE * 0.28)
    w.part = "stalk"
    for i in range(6):
        w.ring(p0 + go * (14 + 27 * i), go, 66 - 3 * i + 5 * (i % 2), 23, 10, 15, W.BLUE if i % 3 == 2 else W.TEAMS[2])
    w.part = "pad"
    tip = p0 + go * 200
    for m in (-1, 1):
        c = tip + SIDE * m * 66
        for i in range(8):
            a = (i + 0.5) / 8 * math.pi
            for k in range(7):
                b = (k + 0.5) / 7 * math.pi - math.pi / 2
                n = go * math.sin(a) * math.cos(b) + FORE * math.cos(a) * math.cos(b) + SIDE * m * math.sin(b)
                q = c + n * np.array([62, 62, 62])
                if np.linalg.norm(q) < 1150:
                    w.plate(q, n, np.cross(n, SIDE) + 1e-6 * go, (22, 6, 21), W.TEAMS[2])
    w.part = "blade"
    for k in range(6):
        s = (k - 2.5) * 21
        q = p0 + FORE * 96 + SIDE * s
        long = 230 - 14 * abs(k - 2.5) ** 1.5
        w.rod([q - go * 20, q + go * long * 0.6 + FORE * 10, q + go * long + FORE * 2], 9, 21, 36, W.TEAMS[2], kind=lambda i, n: W.DANGER if i >= n - 3 else W.PLAIN, normal=FORE, taper=lambda t: 1.15 - 0.7 * t)
    for m in (-1, 1):                                        # the feelers of the mouth, furred
        w.part = "palp"
        q = skin(W.unit(-UP * 0.66 + FORE * 0.72 + SIDE * 0.20 * m), 8)
        w.rod(B.bezier([q, q + FORE * 120 + SIDE * m * 60, q + FORE * 140 - UP * 170 + SIDE * m * 60], 12), 40, 30, 31, lambda i, n: W.BLUE if i == n - 1 else W.TEAMS[2], normal=FORE, taper=lambda t: 0.75 + 0.6 * math.sin(math.pi * t) - 0.3 * t)


def wings(w):
    """Its two wings, folded back round the head and held off it: long veins that fork, and clear panes between, smoked at the tip."""
    def at(m, u, v):
        a = 0.95 + 2.05 * u
        lat = (v - 0.45) * (0.38 + 0.85 * math.sin(math.pi * (0.10 + 0.80 * u))) + 0.42
        d = (FORE * math.cos(a) + SIDE * m * math.sin(a)) * math.cos(lat) + UP * math.sin(lat)
        return d * (1010 + 62 * math.sin(math.pi * u) + 16 * math.sin(19 * v) + 34 * m * (u > 0.8) * (u - 0.8) * 5)
    nu, nv = 30, 17
    for m in (-1, 1):
        for i in range(nu):
            for j in range(nv):
                u, v = (i + 0.5) / nu, (j + 0.5) / nv
                x, y = at(m, u + 0.5 / nu, v) - at(m, u - 0.5 / nu, v), at(m, u, v + 0.5 / nv) - at(m, u, v - 0.5 / nv)
                vein = j % 4 == 1 or (i % 6 == 5 and (j // 4) % 2 == (i // 6) % 2) or j in (0, nv - 1)
                smoke = u > 0.72 and (i + j) % 2 == 0
                band = 0.34 < u < 0.52 and (i + j) % 2 == 0
                if not (vein or smoke or band):
                    continue
                w.part = "vein" if vein else "pane"
                if vein:
                    along = y if (i % 6 == 5 and j % 4 != 1) else x
                    w.plate(at(m, u, v), np.cross(x, y), along, (15, 9, np.linalg.norm(along) * 0.9), W.TEAMS[(j // 6 + (m > 0)) % 3])
                else:
                    w.plate(at(m, u, v), np.cross(x, y), x, (np.linalg.norm(y) * 0.8, 5, np.linalg.norm(x) * 0.8), W.TEAMS[(1 if band else 2) - (m > 0)])


def pollen(w):
    """What it carries: spiked grains, each a ball of studs, in a loose cloud round the feelers and the mouth."""
    rm = D.Room(w)
    rng = np.random.default_rng(SEED + 3)
    n = 0
    w.part = "pollen"
    for _ in range(4000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1110)
        if not rm.free(p, 58):
            continue
        for k, s in enumerate(W.fibonacci(14)):
            w.add(p + s * 24, W.frame(s, d), (11, 11, 17), W.BLUE if k % 7 == 6 else W.TEAMS[n % 3])
        rm.see()
        n += 1
        if n >= 62:
            break


def within(w):
    """The nerve: three bands on the core that gather the rays, crossing behind the face."""
    w.part = "band"
    for m in (-1, 1):
        for k in range(9):
            P = []
            for t in np.linspace(0, 1, 60):
                a = -2.5 + 3.0 * t
                lat = (k - 4) * 0.17 * (0.35 + 0.65 * math.sin(math.pi * t) ** 0.6)
                d = W.unit((FORE * math.cos(a + 1.2) + SIDE * m * math.sin(a + 1.2)) * math.cos(lat) + UP * math.sin(lat))
                P.append(d * (432 + (9 if m > 0 else 0)))
            w.rod(P, 15, 6, 27, W.TEAMS[2] if k % 3 != 2 else W.BLUE, normal=W.unit)
    for k, d in enumerate(W.fibonacci(46)):
        w.sow(d * 424, d, (W.BED, W.CLIMB)[k % 2])


def build(w):
    eyes(w)
    feelers(w)
    bite(w)
    face(w)
    within(w)
    wings(w)
    pollen(w)
    B.plots(w, W.WATER, 9, air=(960, 1090))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (W.unit(FORE - UP * 0.30 + SIDE * 0.10) * 1172).tolist(), "target": (UP * -40 - FORE * 100).tolist(), "fov": 112},
    "stripe": {"pos": (skin(W.unit(SIDE * 0.75 + FORE * 0.75 + UP * 0.2), 120)).tolist(), "target": skin(W.unit(SIDE * 1.0 + FORE * 0.1 + UP * 0.1), 30).tolist(), "fov": 86},
    "inside": {"pos": (W.unit(SIDE * 0.3 - FORE * 0.8 + UP * 0.2) * 610).tolist(), "target": (SIDE * 640 + FORE * 30).tolist(), "fov": 95},
    "mouth": {"pos": (-UP * 900 + FORE * 1000 + SIDE * 420).tolist(), "target": (-UP * 640 + FORE * 420).tolist(), "fov": 66},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Sundew", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.7},
    {"species": "MapLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Clover", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Bee", "Time"), ("Weaver", "Time"), ("Horsefly", "Mass"), ("Horsefly", "Space"), ("Wisp", "Space"))]
HIVES = []
