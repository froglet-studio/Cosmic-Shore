"""A camel on its knees in the sand with the core lashed between its humps.

It has been loaded and has not got up yet, and its face says what it thinks of that.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "camel"
SEED = 383
NAME = "The Last Straw"
DESCRIPTION = "A camel kneels in the sand with the core roped between its humps, and will get up when it is ready. Fly under the ropes, along the woven blanket with its fringe, and up the long neck to a face that has seen all this before."
PARTS = {"nucleus": "Itfoldsout", "membrane": "Couldyouturnitdown", "cytoplasm": ("Drought", "streams"), "sky": "Justtheonemore"}
ORIGIN = {
    "maker": "a living camel, and whoever tied the knots and walked away",
    "today": "a core stays where it was put, and a cell never goes anywhere",
    "needs": "a carrier: a creature that can be loaded with a core, that kneels to take it, and that gets up and walks when nobody is pushing",
}
Y = W.unit(np.array([-0.05, 0.99, 0.04]))
Z = W.unit(np.array([-0.36, 0.0, 0.93]) - Y * (np.array([-0.36, 0.0, 0.93]) @ Y))      # toward the open side
X = np.cross(Y, Z)                                                          # the way it faces
WOOL, CLOTH, SAND = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def lo(P, m=600.0, h=1080.0):
    return np.array([hold(p, m, h) for p in P])


TRUNK = B.Body(B.path(B.bezier([at(-690, -470), at(-520, -800), at(0, -800), at(480, -790), at(690, -520)], 60)),
               [(0, 120), (0.2, 225), (0.5, 245), (0.8, 215), (1, 130)], [(0, 100), (0.2, 160), (0.5, 165), (0.8, 165), (1, 125)], back=Y)


def fur(w, part, body, rows, pane, long=1.6, along=1, out=0.17, seed=1, skip=None, dom=None):
    w.part = part
    B.tufts(w, body, rows, pane, dom or (lambda s, f, i, k: W.BLUE if (3 * i + k) % 11 == 0 else WOOL), along=along, out=out, long=long, thick=11, seed=seed, skip=skip)


def tassel(w, p, down, size, team):
    w.part = "tassel"
    u, v = W.tangent_pair(down)
    w.ring(p + down * 10, down, 15 * size, 18, 13, 6, W.BLUE)
    for k in range(5):
        a = 2 * math.pi * k / 5
        g = W.unit(down + (u * math.cos(a) + v * math.sin(a)) * 0.22)
        w.rod([p + down * 22 + g * L * size for L in (4, 34, 64)], 17 * size, 10, 28 * size, team, normal=u * math.cos(a) + v * math.sin(a))


def head(w):
    look = W.unit(at(0.80, -0.08, 0.60))
    up = W.unit(Y - look * (Y @ look))
    s = np.cross(up, look)
    c = at(690, 505, 60)
    skull = B.Body(B.path([c - look * 135, c, c + look * 130, c + look * 265], 30), [(0, 82), (0.34, 128), (0.62, 86), (0.86, 96), (1, 62)], [(0, 92), (0.34, 128), (0.62, 88), (0.86, 88), (1, 58)], back=up)
    for m in (-1, 1):
        w.part = "eye"
        p, o = skull.at(0.42, m * 1.02, 8), skull.out(0.42, m * 1.02)
        g = W.unit(look - o * (look @ o))
        t = W.unit(np.cross(o, g)) * (1 if np.cross(o, g) @ up > 0 else -1)
        w.plate(p + o * 14, o, g, (26, 12, 30), W.BLUE)
        w.ring(p + o * 5, o, 30, 18, 14, 9, SAND, face="axis")
        w.part = "lid"                                                     # half shut, with lashes
        for k in range(5):
            q = (k - 2) / 2
            w.plate(p + t * (43 - 9 * q * q) + g * q * 38 + o * 13, W.unit(o + t * 0.6), g, (24, 16, 21), CLOTH)
            w.plate(p + t * (30 - 9 * q * q) + g * q * 52 + o * 42, W.unit(t), W.unit(o + g * q * 0.5), (9, 8, 46), W.BLUE)
        w.part = "ear"
        r0 = skull.at(0.14, m * 0.80, 4)
        e = W.unit(up * 0.8 + s * m * 0.6 - look * 0.25)
        for i in range(4):
            w.plate(r0 + e * (18 + 28 * i), W.unit(look + s * m * 0.4), e, (52 * (1 - 0.20 * i), 15, 26), W.BLUE if i == 3 else WOOL)
        w.part = "nostril"
        q, o = skull.at(0.93, m * 0.62, 8), skull.out(0.93, m * 0.62)
        for k in range(3):
            w.plate(q + W.unit(up + look * 0.4) * (k - 1) * 19 + o * 3, o, W.unit(up + look * 0.4), (13, 14, 17), W.BLUE)
    w.part = "lip"                                                         # split above, hanging below
    tip = c + look * 270
    for m in (-1, 1):
        for i in range(3):
            w.plate(tip + s * m * (18 + 13 * i) - up * (4 + 17 * i) + look * (12 - 9 * i), W.unit(look + s * m * 0.35 * i), W.unit(up - s * m * 0.3), (25, 20, 32), CLOTH)
    for k in range(5):
        q = k - 2
        w.plate(tip - up * (66 - 5 * abs(q)) + s * q * 21 - look * (8 + 9 * abs(q)), W.unit(look - up * 0.5 + s * q * 0.2), s, (26, 24, 19), CLOTH)
    w.part = "bridle"
    for t0 in (0.70,):
        n = 18
        for k in range(n):
            f = 2 * math.pi * k / n - math.pi
            w.plate(skull.at(t0, f, 15), skull.out(t0, f), skull.at(t0, f + 0.1) - skull.at(t0, f - 0.1), (20, 14, 2 * math.pi * 88 / n * 0.88), CLOTH if k % 3 else W.BLUE)
    fur(w, "head", skull, 15, 27, long=1.5, along=-1, seed=3)
    w.part = "topknot"
    for k, (a, b) in enumerate(((0.10, 0), (0.18, 0.4), (0.18, -0.4), (0.26, 0.15), (0.26, -0.15))):
        r0, o = skull.at(a, b, 8), skull.out(a, b)
        w.rod([r0 + o * L + look * 0.0022 * L * L for L in np.linspace(4, 88, 4)], 32, 24, 30, WOOL if k else W.BLUE, normal=s, taper=lambda t: 1.1 - 0.4 * t)
    return c, look, up


def beast(w):
    head(w)
    neck = B.Body(B.path(lo(B.bezier([at(590, -640), at(960, -640), at(1020, -160), at(930, 220), at(690, 445, 40)], 60), 700, 1010)), [(0, 165), (0.35, 104), (0.75, 78), (1, 88)], [(0, 170), (0.35, 118), (0.75, 88), (1, 92)])
    fur(w, "neck", neck, 26, 33, seed=2)
    w.part = "beard"                                                       # the long wool under the neck
    for i in range(18):
        s = 0.12 + 0.66 * i / 17
        for f in (-0.34, 0.34):
            p, o = neck.at(s, f, 2), neck.out(s, f)
            w.rod([hold(p + o * L - Y * 0.0035 * L * L, 474, 1130) for L in np.linspace(6, 74, 3)], 27, 12, 32, W.BLUE if i % 4 == 0 else WOOL, normal=Z, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "collar"
    c, g, o, b = neck.frame(0.40)
    for k in range(20):
        a = 2 * math.pi * k / 20
        d = o * math.cos(a) * 1.10 + b * math.sin(a)
        w.plate(c + d * 116, d, -o * math.sin(a) + b * math.cos(a), (40, 17, 35), CLOTH if k % 2 else SAND)
        if k % 4 == 1 and np.linalg.norm(c + d * 230) < 1120:
            tassel(w, c + d * 134, W.unit(-Y + d * 0.35), 0.8, CLOTH)
    # the humps stand up either side of the load and lean in on it
    for m in (-1, 1):
        hump = B.Body(B.path(lo(B.bezier([at(m * 455, -690), at(m * 640, -480), at(m * 700, -180), at(m * 655, 90)], 50), 640)), [(0, 235), (0.4, 170), (0.8, 104), (1, 42)], [(0, 180), (0.4, 134), (0.8, 92), (1, 42)])
        fur(w, "hump", hump, 17, 37, seed=4 + m, long=1.7)
        w.part = "tuft"
        c, g, _o, _b = hump.frame(1.0)
        for k, d in enumerate(W.fibonacci(22)):
            if d @ g > -0.2:
                w.rod([hold(c + d * L - Y * 0.002 * L * L, 480) for L in np.linspace(16, 120, 4)], 26, 13, 34, W.BLUE if k % 3 == 0 else WOOL, normal=np.cross(d, X), taper=lambda t: 1.1 - 0.5 * t)
    fur(w, "pelt", TRUNK, 24, 41, seed=1, skip=lambda s, f, i, k: 0.18 < s < 0.82 and abs(f) < 1.45)
    # the blanket: woven bands across the back, a zigzag down each side, and a fringe
    pad = B.Body(TRUNK.path, lambda s: TRUNK.wide(s) + 16, lambda s: TRUNK.tall(s) + 6, back=Y)
    w.part = "blanket"

    def weave(s, f, i, k):
        if i in (0, 1, 24, 25):
            return CLOTH
        z = abs((i % 8) - 4) / 4
        return W.BLUE if abs(abs(f) - 0.75 - 0.5 * z) < 0.09 else SAND if abs(f) > 0.75 + 0.5 * z else CLOTH
    pad.lay(w, 26, 33, weave, thick=28, skip=lambda s, f, i, k: abs(f) > 1.50, first=0.19, last=0.81)
    for m in (-1, 1):
        for i in range(21):
            s = 0.20 + 0.60 * i / 20
            tassel(w, pad.at(s, m * 1.53, 4), W.unit(-Y + Z * m * 0.15), 1.0, CLOTH)
    for m in (-1, 1):
        z = m * 235
        fore = B.Body(B.path(lo(B.bezier([at(440, -720, z * 0.8), at(700, -760, z), at(790, -960, z * 1.1), at(560, -960, z * 1.15)], 40), 640, 1050)), [(0, 130), (0.5, 84), (1, 62)])
        fur(w, "leg", fore, 13, 33, seed=6 + m)
        shin = lo(B.bezier([at(610, -985, z * 1.2), at(420, -1030, z * 1.25), at(200, -1040, z * 1.25)], 30), 640, 1080)
        haunch = B.Body(B.path(lo(B.bezier([at(-560, -650, z * 0.8), at(-420, -720, z * 1.25), at(-240, -900, z * 1.35), at(-420, -960, z * 1.3)], 40), 640, 1040)), [(0, 150), (0.45, 150), (1, 72)])
        fur(w, "leg", haunch, 12, 36, seed=8 + m)
        shin2 = lo(B.bezier([at(-650, -900, z * 1.3), at(-430, -1010, z * 1.45), at(-190, -1040, z * 1.5)], 30), 640, 1080)
        for P in (shin, shin2):
            body = B.Body(B.path(P), [(0, 62), (0.7, 46), (1, 58)])
            fur(w, "shin", body, 11, 31, seed=11 + m)
            w.part = "foot"
            c, g, o, b = body.frame(1.0)
            for q in (-1, 1):
                w.rod([hold(c + b * q * 32 + g * L, 600, 1105) for L in (6, 44, 82)], 54, 48, 36, CLOTH, normal=W.unit, taper=lambda t: 1.05 - 0.2 * t)
                w.plate(hold(c + b * q * 32 + g * 116, 600, 1105), W.unit(c), g, (32, 24, 26), W.BLUE)
    tail = B.Body(B.path(lo(B.bezier([at(-730, -470), at(-930, -480, 60), at(-940, -640, 150), at(-860, -760, 200)], 30), 700, 1090)), [(0, 48), (0.7, 26), (1, 46)])
    fur(w, "tail", tail, 13, 25, seed=13, long=1.8)
    for s in (0.05, 0.95):
        w.sow(TRUNK.at(s, 0, 16), TRUNK.out(s, 0), W.LEDGE)


def lashings(w):
    """The load is tied on: two ropes over the top from hump to hump, crossed, and a girth round the middle, laid as two twisted strands."""
    for k, tilt in enumerate((-0.52, 0.52, 0.0)):
        if k < 2:
            u, v = X, W.unit(Y + Z * tilt)
            span = np.linspace(-0.36, math.pi + 0.36, 300)
        else:
            u, v = X, W.unit(Z + Y * 0.12)
            span = np.linspace(0, 2 * math.pi, 420)
        R = 462 + 26 * k
        P = np.array([(u * math.cos(a) + v * math.sin(a)) * R for a in span])
        walk = W.resample(P, 30)
        w.part = "rope"
        for i in range(len(walk) - 1):
            g = W.unit(walk[i + 1] - walk[i])
            o = W.unit(walk[i])
            s = np.cross(g, o)
            for q in (-1, 1):
                a = 0.85 * i + (math.pi if q > 0 else 0)
                d = o * math.cos(a) + s * math.sin(a)
                w.plate((walk[i] + walk[i + 1]) / 2 + d * 13, d, W.unit(g + np.cross(g, d) * 0.45), (22, 18, 31), W.BLUE if q > 0 else CLOTH)


def desert(w):
    """Sand in long unbroken ripples that part round the animal and close again behind it."""
    rm = D.Room(w)
    w.part = "sand"
    n = 0
    for i in range(-21, 22):
        run = []
        for k in range(-34, 35):
            a, b = i * 0.066, k * 0.043
            a += 0.055 * math.sin(3.4 * b + 0.5) + 0.030 * math.sin(6.1 * b + 0.12 * i)
            d = W.unit(-Y + X * math.tan(a) + Z * math.tan(max(-1.35, min(1.35, b))))
            if abs(a) > 1.35 or d @ Y > -0.33:
                continue
            swell = 34 * (0.5 + 0.5 * math.sin(2.6 * a + 1.3 * b)) ** 2
            run.append(d * (1138 - swell))
        for j in range(1, len(run) - 1):
            p = run[j]
            if not rm.free(p, 30, 4):
                continue
            g = W.unit(run[j + 1] - run[j - 1])
            o = -W.unit(p)
            s = np.cross(g, o)
            w.plate(p, W.unit(o + s * 0.45), g, (44, 10, np.linalg.norm(run[j + 1] - run[j - 1]) * 0.46), W.BLUE if i % 6 == 0 else SAND)
            if n % 60 == 0:
                w.sow(p + o * 22, o, W.CLIMB)
            n += 1


def build(w):
    beast(w)
    lashings(w)
    desert(w)
    B.first(w, "eye", "lid", "nostril", "lip", "ear", "bridle", "collar", "rope", "blanket", "tassel", "foot", "topknot", "head")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(500, 560))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(110, 60, 1110).tolist(), "target": at(90, -60, 0).tolist(), "fov": 106},
    "head": {"pos": at(700, 400, 800).tolist(), "target": at(790, 440, 100).tolist(), "fov": 84},
    "ropes": {"pos": at(-240, 620, 700).tolist(), "target": at(40, -160, 0).tolist(), "fov": 96},
    "blanket": {"pos": at(-420, -500, 900).tolist(), "target": at(120, -560, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Welwitschia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Palm", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Camel", "Charge"), ("Jerboa", "Space"), ("Scarab", "Mass"), ("Sidewinder", "Time"))]
HIVES = []
