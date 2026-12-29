"""A stethoscope curled round the core: the drum pressed against it, two loops of tube, the spring, and the ear pieces, with the sound of a heart going up the tube.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "sorrycold"
SEED = 2121
NAME = "Sorry, It Is Always Cold"
DESCRIPTION = "Big breath in. The core is a heart, and it is trying to beat normally, which is a thing it has never had to try to do before. Somebody has put the cold end of a stethoscope on it. The sound goes in at the drum, which is only a stiff bit of plastic in a ring, and up the tube as two gold rings at a time, lub, and dub, and lub, round two loops as big as a road, and at the top it splits in half and goes in both ears at once. Fly up the inside of the tube with it. And out. You were never told what they were listening for. They have moved it a bit to the left. They are not saying anything. They have moved it back. And again, for me. Lovely. That is absolutely fine. You can put your shirt back on."
ORIGIN = {
    "maker": "a doctor in Paris who was too shy to put an ear on anybody, and rolled up some paper instead",
    "today": "the first one of the morning, and it has been in a drawer",
    "needs": "one long tube to fly along the inside of, from a drum to a pair of ears",
}
TUBE, METAL, SOUND = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
Z = W.unit([0.30, 0.10, 0.95])
Y = W.unit(UP - Z * float(UP @ Z))
X = np.cross(Y, Z)


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1150):
    return lo < np.linalg.norm(p) < hi


def smooth(pts, step):
    """An even walk along a soft curve through the points: places and headings."""
    P = [np.asarray(p, float) for p in pts]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for t in np.linspace(0, 1, 60, endpoint=False):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.array(out)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out, axis=0), axis=1))])
    n = int(s[-1] / step)
    q = np.array([[np.interp(k * step, s, out[:, i]) for i in range(3)] for k in range(n + 1)])
    g = np.gradient(q, axis=0)
    return q, g / np.linalg.norm(g, axis=1)[:, None]


def pipe(w, pts, r, m, part, colour, step=66, beat=True):
    """A hollow tube to fly along, open in one strip down its length, with the sound going up it."""
    q, g = smooth(pts, step)
    a = W.unit(np.cross(g[0], W.unit(-q[0]) + 0.01 * UP))
    for k, (p, h) in enumerate(zip(q, g)):
        a = W.unit(a - h * float(a @ h))
        b = np.cross(h, a)
        out = W.unit(p)
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            if float(d @ out) > 0.80 and k % 6 > 1:                          # the strip left open, on the outer side
                continue
            c = p + d * r
            if ok(c):
                w.part = part
                w.plate(c, d, h, (math.tau * r / m * 0.93, 13, step * 0.93), W.BLUE if j == 0 else colour)
        if beat and k % 9 in (3, 5):                                          # lub, dub
            for j in range(8):
                f = math.tau * (j + 0.5) / 8
                d = a * math.cos(f) + b * math.sin(f)
                c = p + d * r * 0.66
                if ok(c):
                    w.part = "beat"
                    w.plate(c, h, d, (r * 0.44, 24, 40), SOUND)


def drum(w):
    """The cold end: a stiff thin sheet in a ring, and the metal bowl behind it, standing right against the core."""
    c, n = at(0, -40, 0) + at(0, -470, 90), W.unit(at(0, -1, 0.16))
    a, b = W.tangent_pair(n)
    for ring in range(1, 6):
        r = 66.0 * ring
        m = int(math.tau * r / 66)
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            p = c + d * r + n * 0.00028 * r * r * -1
            if ok(p, 442):
                w.part = "sheet"
                w.plate(p, n, d, (math.tau * r / m * 0.92, 12, 61), SOUND if ring in (2, 4) else W.BLUE)
    for ring, (r, h, tilt) in enumerate(((372, 10, 0.0), (352, 82, 0.35), (292, 142, 0.8), (214, 186, 1.2), (136, 212, 1.4))):
        m = int(math.tau * r / 64)
        for j in range(m):
            f = math.tau * j / m
            d = a * math.cos(f) + b * math.sin(f)
            if ring in (2, 3) and j % 5 == 0:
                continue
            p = c + d * r + n * h
            if ok(p):
                w.part = "bowl"
                w.plate(p, d * math.cos(tilt) + n * math.sin(tilt), np.cross(n, d), (74, 18, math.tau * r / m * 0.92), METAL)
    return c, n


def build(w):
    c, n = drum(w)
    s = c + n * 250
    pipe(w, [s, s + at(240, -90, 60), at(760, -560, 130), at(960, 40, 60), at(640, 700, -40), at(-60, 900, -130), at(-720, 610, -180),
             at(-930, -60, -230), at(-690, -640, -330), at(-60, -760, -560), at(520, -420, -760), at(560, 170, -800), at(230, 520, -800)], 108, 9, "tube", TUBE)
    fork = at(230, 520, -800)
    for e, pts in ((1, [fork, at(330, 720, -680), at(640, 800, -330), at(820, 640, 180), at(560, 480, 640), at(330, 420, 740)]),
                   (-1, [fork, at(60, 760, -690), at(-330, 960, -330), at(-620, 860, 240), at(-560, 560, 640), at(-330, 420, 740)])):
        pipe(w, pts, 54, 5, "arm", METAL, 62, False)
        h = W.unit(np.asarray(pts[-1]) - pts[-2])                             # the ear piece, a soft little olive
        a, b = W.tangent_pair(h)
        for i, r in enumerate((62, 92, 96, 70, 34)):
            for j in range(9):
                f = math.tau * (j + 0.5 * (i % 2)) / 9
                d = a * math.cos(f) + b * math.sin(f)
                p = np.asarray(pts[-1]) + h * (20 + 44 * i) + d * r
                if ok(p):
                    w.part = "ear"
                    w.plate(p, d + h * (i - 1.6) * 0.45, h, (math.tau * r / 9 * 0.92, 20, 46), SOUND)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beat", "sheet", "ear", "bowl", "tube", "arm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(80, 60, 1130), at(0, -10, 0), 112),
    "drum": eye(at(-420, -760, 620), at(60, -380, 40), 100),
    "ears": eye(at(-60, 260, 1090), at(0, 480, 300), 104),
    "back": eye(at(-300, -120, -1120), at(0, 80, 0), 110),
}
PARTS = {"nucleus": "Whitebear", "membrane": "Eighthands", "cytoplasm": ("Snowday", "even"), "sky": "Settingthepace"}
PARTS["cytoplasm"] = ("Drop", "layers")
FLORA = [
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Starling", "Space", 4), ("Hippo", "Mass", 1), ("Koi", "Charge", 3))]
HIVES = []
