"""The core as a place that light cannot leave, and everything that is on its way there.

What falls towards it does not fall straight. It goes round, and round again, and spreads into a disc, hottest and fastest at the inner edge. The arch
that stands up behind the core is no second disc. It is the far side of the same one: its light was bent up over the top on the way to you.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nowayback"
SEED = 877
NAME = "No Way Back"
DESCRIPTION = "A star strayed too near, and this is where it is going. Ride its torn stream into the disc, spiral in between the two decks with the current, shoot the arch of bent light, and get out up the jet, which is the only way out there is."
ORIGIN = {
    "maker": "a core so heavy that whatever passes near it comes round again, closer",
    "today": "the core here pulls at nothing; mass stays where it was left",
    "needs": "a pull towards the middle, so loose prisms drift in, circle and are spent, and a cell can feed",
}
UP = W.unit(np.array([0.12, 0.10, 0.98]))
EX, EY = W.tangent_pair(UP)
STAR_A = 3.05                                                             # where the star stands round the disc
STAR = 965.0


def go(p):
    return np.asarray(p, float)


def at(a, r, h=0.0):
    return (EX * math.cos(a) + EY * math.sin(a)) * r + UP * h


def deck(r):
    """Half the depth of the disc: thin at the inner edge, deep enough to fly in further out."""
    return 20 + 74 * min(1, max(0, (r - 480) / 360)) ** 0.8


def disc(w):
    """Two decks of plates, lane by lane, every lane wound a little inward and torn where the current shears it."""
    lanes = [(464 + 24.5 * q, q) for q in range(27)]
    for r, q in lanes:
        step = 50
        m = int(math.tau * r / step)
        team = W.TEAMS[2] if q < 12 else W.TEAMS[1]
        for deck_ in (1, -1):
            for j in range(m):
                a = math.tau * j / m + 0.37 * q
                swirl = math.sin(3 * (a + 2.6 * math.log(r / 470)) + 0.8 * math.sin(2 * a))
                if q > 2 and swirl < -0.62 + 0.014 * max(0, q - 14):              # three dark gaps that wind in with the lanes
                    continue
                if (j * 7 + q * 5 + (deck_ > 0)) % 23 == 0:
                    continue
                rr = r - 14 * ((a * 3 / math.tau) % 1)
                h = deck_ * deck(rr) + 7 * math.sin(4 * a + q)
                c = at(a, rr, h)
                if np.linalg.norm(c) > 1140:
                    continue
                t = W.unit(at(a + 0.01, rr - 0.3) - at(a, rr))
                n = W.unit(UP * deck_ - at(a, 1) * 0.18 * (1 if q else -1))
                w.part = "inner disc" if q < 12 else "outer disc"
                w.plate(go(c), go(n), go(t), (21.5, 8, step * 0.93), W.BLUE if q == 0 or swirl > 0.985 else team)


def arch(w):
    """The far side of the disc, lifted over the core by its own weight, and the thin echo of it underneath."""
    out = EY                                                              # the main view looks along this
    for q in range(6):
        r = 452 + 40 * q
        m = int(math.pi * r / 66)
        for j in range(m):
            b = 0.17 + (math.pi - 0.34) * (j + 0.5 * (q % 2)) / m
            c = EX * math.cos(b) * r + UP * math.sin(b) * r + out * (34 * q * math.sin(b) + 26)
            t = -EX * math.sin(b) + UP * math.cos(b)
            w.part = "arch"
            w.plate(go(c), go(W.unit(out * -1 + W.unit(c) * 0.35)), go(t), (35, 10, 61), W.BLUE if q == 0 else W.TEAMS[2])
    for q in range(2):
        r = 452 + 36 * q
        m = int(math.pi * r / 62)
        for j in range(m):
            b = 0.20 + (math.pi - 0.40) * (j + 0.5 * (q % 2)) / m
            c = EX * math.cos(b) * r - UP * math.sin(b) * r + out * 10
            w.part = "arch"
            w.plate(go(c), go(-out), go(EX * math.sin(b) + UP * math.cos(b)), (30, 10, 57), W.TEAMS[2] if q else W.BLUE)


def star(w):
    """What is left of the star, drawn out to a point, and the rope of it that goes twice round and in."""
    c = at(STAR_A, STAR, 150)
    pull = W.unit(at(STAR_A + 0.55, 820, 90) - c)
    x, y = W.tangent_pair(pull)
    rows, m = 19, 28
    prof = lambda s: 142 * math.sqrt(max(0, 1 - (1 - 2 * min(s, 0.62) / 0.98) ** 2)) if s < 0.5 else 142 * (1 - (s - 0.5) / 0.5) ** 1.25 + 26
    for i in range(rows):
        s = (i + 0.5) / rows
        z = -140 + 420 * s
        r = max(24, prof(s))
        for j in range(m):
            e = math.tau * (j + 0.5 * (i % 2)) / m
            n = x * math.cos(e) + y * math.sin(e)
            slope = (prof(min(1, s + 0.05)) - prof(max(0, s - 0.05))) / 42
            p = c + pull * z + n * r
            if np.linalg.norm(p) > 1145:
                continue
            w.part = "star"
            w.plate(go(p), go(n - pull * slope), go(pull + n * slope), (math.tau * r / m * 0.9, 13, 420 / rows * 0.93), W.TEAMS[0])
    for strand in range(4):
        pts = []
        for s in np.linspace(0, 1, 110):
            a = STAR_A + 0.44 + 3.9 * s
            r = 858 - 60 * s + 130 * math.sin(math.pi * min(1, 1.6 * s)) * (s < 0.625)
            e = math.tau * (strand / 4 + 4.5 * s)
            ro = 34 * (1 - 0.5 * s)
            h = 172 - 30 * s
            pts.append(at(a, r + ro * math.cos(e), h + ro * math.sin(e)))
        w.part = "stream"
        w.rod([go(p) for p in pts], 17, 9, 38, W.TEAMS[0], normal=lambda p: UP, taper=lambda s: 1.25 - 0.8 * s)


def jets(w):
    """Two hollow jets, straight up and straight down, each a pair of ribbons wound the way the disc turns."""
    for end in (1, -1):
        for ribbon in range(4):
            pts = []
            for s in np.linspace(0, 1, 70):
                h = 446 + 690 * s
                e = math.tau * ribbon / 4 + 4.6 * s * end
                r = 92 + 74 * s ** 1.4
                p = at(e, r, end * h)
                pts.append(go(p * min(1, 1145 / np.linalg.norm(p))))
            w.part = "jet"
            w.rod(pts, 46, 11, 50, W.BLUE if ribbon % 2 else W.TEAMS[0], normal=lambda p: W.unit(p - UP * (p @ UP)), taper=lambda s: 0.7 + 0.7 * s)


def build(w):
    disc(w)
    arch(w)
    star(w)
    jets(w)
    for k in range(24):
        a = math.tau * (k + 0.5) / 24
        end = 1 if k % 2 else -1
        w.sow(go(at(a, 760 + 60 * (k % 3), end * 150)), go(UP * end), (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
    land.first(w, "arch", "jet", "star", "stream", "inner disc", "outer disc")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


SHOTS = {
    "whole": eye(-EY * 1060 + UP * 420, -UP * 20, 108),
    "between": eye(at(4.4, 900, 0), at(4.95, 760, 0), 104),
    "star": eye(at(STAR_A - 0.35, 820, 560), at(STAR_A + 0.25, 880, 90), 98),
    "arch": eye(at(1.1, 640, 190), at(1.75, 420, 420), 104),
    "jet": eye(at(0.4, 60, 470), at(0, 0, 1100), 104, EX),
}
PARTS = {"nucleus": "Windings", "membrane": "Scales", "cytoplasm": ("Dust", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 5, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 7, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Glasscud", "Time"), ("Wisp", "Space"), ("Spore", "Charge"), ("Isopod", "Mass"))]
HIVES = []
