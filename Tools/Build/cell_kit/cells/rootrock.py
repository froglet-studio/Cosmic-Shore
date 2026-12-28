"""A tree as tall as a teapot, two hundred years old, sitting on a stone.

It was told to look like a cliff in a storm, a wire at a time. It thinks it is one.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "rootrock"
SEED = 1483
NAME = "Root Over Rock"
DESCRIPTION = "Somebody planted this on a stone and washed the soil away a little every year, until the roots had to hold on. The core is the stone. They run down over it like candle wax and into a tray of moss, where there is a house, and people small enough to live in it. Fly between the roots, up the lean of the trunk, and through the clouds of leaf."
ORIGIN = {
    "maker": "six gardeners, each of whom was given it by the last",
    "today": "a flora takes whatever shape the light gives it, and nobody has ever asked for another",
    "needs": "a living flora that can be taught, very slowly, by something that will not see it finished",
}
U = W.unit(np.array([0.05, 0.99, 0.07]))
G = W.unit(np.array([0.88, 0.0, 0.47]) - U * (np.array([0.88, 0.0, 0.47]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


SOIL = -520.0


def pad(w, c, r, h, dom, edge, n=0):
    """A cloud of leaf clipped flat below and round above: rows of small tufts on a dome."""
    rows = max(3, int(r / 46))
    for j in range(rows + 1):
        t = j / rows
        q = r * math.cos(t * math.pi / 2 * 0.94)
        m = max(3, int(math.tau * q / 62))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m + n
            o = P(math.cos(a), 0, math.sin(a))
            lump = 1 + 0.10 * math.sin(3 * a + n)
            p = c + o * q * lump + U * h * math.sin(t * math.pi / 2)
            out = W.unit(o * math.cos(t * math.pi / 2) * h / r + U * math.sin(t * math.pi / 2) + o * 0.12)
            if np.linalg.norm(p) < 1150:
                w.plate(p, out, np.cross(U, o) if q > 20 else S, (50, 26, 56), edge if j == 0 else dom)


def build(w):
    leafy, bark, glaze = W.TEAMS
    rng = np.random.default_rng(SEED)
    crown = P(-40, 500, 10)
    # the roots, running down over the stone and dividing
    w.part = "root"

    def run(lat, lon, end, wide, sway, k):
        pts = []
        for t in np.linspace(0, 1, 40):
            la = lat + (end - lat) * t
            lo = lon + sway * math.sin(2.6 * t + k) + 0.10 * math.sin(9 * t + 2 * k)
            r = 452 + 20 * math.exp(-3 * t) + 8 * math.sin(7 * t + k)
            pts.append(P(r * math.cos(la) * math.cos(lo), r * math.sin(la), r * math.cos(la) * math.sin(lo)))
        for t in np.linspace(0.12, 1, 7):                       # off the stone and into the tray
            la, lo = end, lon + sway * math.sin(2.6 + k) + 0.10 * math.sin(9 + 2 * k)
            b = P(math.cos(la) * math.cos(lo), 0, math.cos(la) * math.sin(lo)) * 455
            pts.append(b * (1 + 0.55 * t) + U * (455 * math.sin(la) * (1 - t) + (SOIL + 6) * t))
        w.rod(W.resample(pts, 40), wide, wide * 0.62, 40, bark, taper=lambda t: 1.25 - 0.72 * t, normal=lambda p: W.unit(p), fill=0.95)
        return pts
    for k in range(9):
        lon = k * math.tau / 9 + 0.12 * math.sin(k * 2.1)
        run(1.36, lon, -0.62, 82 - 16 * (k % 2), 0.20, k)
        if k % 2 == 0:
            run(0.42, lon + 0.33, -0.55, 40, 0.16, k + 4)
    # the trunk: never the same way twice
    w.part = "trunk"
    line = W.resample([crown, P(-120, 590, 30), P(-60, 700, 60), P(90, 770, 40), P(220, 840, -10), P(230, 930, -40), P(150, 1000, -30)], 34)
    T.stem(w, line, lambda t: 92 * (1 - 0.72 * t), 9, 34, lambda k, i: bark, thick=18, fill=0.95)
    boughs = [([P(-110, 600, 30), P(-330, 640, 90), P(-560, 600, 170), P(-760, 440, 230), P(-900, 210, 230), P(-930, 10, 190)], 56),
              ([P(-60, 700, 60), P(-190, 800, -80), P(-330, 860, -230)], 40),
              ([P(80, 770, 40), P(190, 770, 220), P(330, 750, 420)], 42),
              ([P(210, 840, -10), P(430, 830, -30), P(640, 730, -20), P(790, 600, 30)], 46),
              ([P(230, 900, -40), P(260, 860, -260), P(230, 760, -470)], 36)]
    for pts, wide in boughs:
        w.rod(W.resample(pts, 36), wide, wide * 0.8, 36, bark, taper=lambda t: 1.15 - 0.75 * t)
    w.part = "cloud"
    for k, (s, v, g, r, h) in enumerate(((150, 1015, -30, 190, 80), (-350, 875, -240, 190, 96), (350, 765, 440, 180, 96), (660, 740, -20, 170, 90), (830, 590, 40, 150, 84), (230, 770, -500, 200, 100),
                                         (-560, 620, 180, 170, 90), (-790, 430, 240, 160, 86), (-935, 170, 220, 140, 78), (-930, -60, 180, 120, 70))):
        pad(w, P(s, v, g), r * 1.22, h * 1.25, leafy, leafy, k * 0.7)
    # the tray, on its feet, and the moss in it
    A, B = 860.0, 640.0
    q = lambda x: math.copysign(abs(x) ** 0.55, x)
    rim = lambda a, k: (A * k * q(math.cos(a)), B * k * q(math.sin(a)))
    w.part = "tray"
    prof = [(1.03, SOIL + 46), (1.00, SOIL + 6), (0.985, SOIL - 50), (0.95, SOIL - 110), (0.90, SOIL - 165), (0.83, SOIL - 205)]

    def side(j, a):
        k, v = prof[int(j)]
        s, g = rim(a, k)
        return P(s, v, g)
    turns = [math.atan2(math.copysign(abs(math.sin(x)) ** 1.35, math.sin(x)), math.copysign(abs(math.cos(x)) ** 1.35, math.cos(x))) for x in np.linspace(-math.pi + 1e-6, math.pi - 1e-6, 65)]
    T.sheet(w, side, list(range(6)), turns, lambda j, i: bark if j == 2 and i % 8 < 5 else glaze, thick=20, fill=0.95)
    for z in (-1, 1):
        for x in (-1, 1):
            w.plate(P(z * 560, SOIL - 250, x * 400), W.unit(S * z + G * x), U, (120, 40, 80), glaze)
    w.part = "stand"
    for i in range(-8, 9):
        for g in (-1, 0, 1):
            if np.linalg.norm(P(i * 88, SOIL - 318, g * 270)) < 1140:
                w.plate(P(i * 88, SOIL - 318, g * 270), U, G, (80, 30, 250), bark)
    w.part = "moss"
    lawn = lambda s, g: SOIL + 14 + 46 * math.exp(-((s - 560) ** 2 + (g - 250) ** 2) / 150 ** 2) + 30 * math.exp(-((s + 540) ** 2 + (g + 300) ** 2) / 170 ** 2)
    for i in range(-14, 15):
        for j in range(-10, 11):
            s, g = i * 60 + 30 * (j % 2), j * 60
            if abs(s / A) ** 3.6 + abs(g / B) ** 3.6 > 0.80:
                continue
            path = abs(g - 250 - 130 * math.sin(s / 260)) < 34
            w.plate(P(s, lawn(s, g) - 20, g), W.unit(U + 0.12 * T.round_about(U, i * 2.1 + j)), S, (54, 22, 55), glaze if path else leafy)
    # who lives there: a house on the rise, a lantern, a bridge, a person fishing
    w.part = "house"
    h = P(600, lawn(600, 250) + 4, 330)
    for z in (-1, 1):
        for y in (0, 1):
            w.plate(h + S * z * 54 + U * (26 + 44 * y), S, G, (40, 12, 88), glaze)
            w.plate(h + G * z * 46 + U * (26 + 44 * y), G, S, (40, 12, 100 if y else 60), glaze)
        for y in range(3):
            w.plate(h + G * z * (64 - 24 * y) + U * (102 + 24 * y), W.unit(U + G * z * 0.9), S, (34, 13, 160 - 22 * y), bark)
    w.rod([h + S * x + U * 172 for x in (-60, 0, 60)], 20, 18, 56, bark)
    c = P(-610, lawn(-610, 330) + 6, 330)
    for y, (a, b) in enumerate(((60, 18), (22, 70), (70, 20), (44, 46), (92, 20), (30, 26))):
        w.plate(c + U * (sum(x[1] for x in ((60, 18), (22, 70), (70, 20), (44, 46), (92, 20), (30, 26))[:y]) + b / 2), G, U, (a, a, b * 0.95), glaze)
    c = P(-250, SOIL + 60, 520)
    for k in range(9):
        t = k / 8 - 0.5
        w.plate(c + S * 260 * t + U * 90 * math.cos(math.pi * t), W.unit(U + S * 0.9 * t * math.pi / 2), G, (30, 12, 84), bark)
    c = P(560, lawn(560, -330) + 6, -330)
    for k in range(3):                                          # three more trees, a hand high to this one
        p = c + P(-150 * k, 0, 60 * (k % 2))
        w.rod([p + U * y for y in (0, 40, 80, 120)], 20, 18, 38, bark)
        pad(w, p + U * 130, 70, 50, leafy, leafy, k)
    # the scissors, left on the edge
    w.part = "scissors"
    c = P(330, SOIL + 78, -640)
    for z in (-1, 1):
        d = W.unit(S + G * 0.16 * z)
        w.rod([c + d * x for x in np.linspace(-60, 260, 9)], 30, 12, 38, glaze, taper=lambda t: 1.2 - 0.9 * t, normal=lambda p: U)
        w.ring(c - d * 130 - G * z * 34, U, 58, 20, 16, 13, glaze, face="axis")
    w.part = "drop"                                             # leaves coming down
    for k in range(40):
        a = k * W.GOLDEN
        r = 560 + 320 * ((k * 0.7549) % 1)
        p = P(r * math.cos(a), -380 + 800 * ((k * 0.382) % 1), r * math.sin(a))
        if clear(p, 230) and np.linalg.norm(p) < 1100:
            m = T.round_about(U, k)
            T.leaf(w, p, m, W.unit(U + m * 0.2), 46, 32, leafy, fold=0.3, thick=9)
    for k in range(6):
        w.sow(P(-640 + 250 * k, SOIL + 26, -400 + 90 * (k % 2)), U, W.BED)
    for d in T.spread(14, 149, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(210, 360, 1060).tolist(), "target": P(-30, 120, 0).tolist(), "fov": 108},
    "lean": {"pos": P(-690, 330, 830).tolist(), "target": P(0, 180, 0).tolist(), "fov": 108},
    "tray": {"pos": P(860, -210, 620).tolist(), "target": P(120, -330, 80).tolist(), "fov": 100},
    "roots": {"pos": P(-430, -390, 560).tolist(), "target": P(0, 0, 0).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Cloudynine", "membrane": "Itiscoming", "cytoplasm": ("Petal", "layers"), "sky": "Apointtomake"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Space"), ("Dragonfly", "Time"), ("Beetle", "Mass"), ("LeafInsect", "Mass"), ("Butterfly", "Charge"), ("Wisp", "Space"))]
HIVES = []
