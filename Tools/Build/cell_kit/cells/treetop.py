"""A cradle, where the song says it is.

Whoever wrote the song never said why it was up there. The view, perhaps.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "treetop"
SEED = 1481
NAME = "The Treetop"
DESCRIPTION = "Rock-a-bye, in a wicker cradle on the very top of the tree, with the core tucked up in it and the wind getting up. Nothing has broken yet. Fly in under the hood where the paper birds turn, slip down between the core and the quilt, and go out by the foot. Then look at what it is standing on, and hold your breath."
ORIGIN = {
    "maker": "a nurse with a tune in her head and nowhere to put the baby",
    "today": "a flora grows its crown for the light, and has no use for the top of it",
    "needs": "a living flora whose highest twigs weave themselves into a bowl for whatever is put there",
}
U = W.unit(np.array([0.16, 0.98, -0.06]))
G = W.unit(np.array([0.9, 0.0, 0.44]) - U * (np.array([0.9, 0.0, 0.44]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


LONG, WIDE, DEEP, BRIM = 800.0, 590.0, 640.0, 90.0


def bowl(a, t, r=0.0):
    """`a` round the brim from the foot; `t` from the brim (0) to the keel (1)."""
    c = max(0.0, math.cos(t * math.pi / 2)) ** 0.62
    lift = 60 * abs(math.cos(a)) ** 3 * (1 - t)
    q = lambda x: math.copysign(abs(x) ** 0.86, x)
    return P((LONG + r) * c * q(math.cos(a)), BRIM + lift - (DEEP + r) * math.sin(t * math.pi / 2), (WIDE + r) * c * q(math.sin(a)))


def hood(a, b, r=0.0):
    """Half hoops hinged at the brim: `a` across from side to side, `b` from upright back to lying down."""
    q = (WIDE + 40 + r) * math.sin(a) ** 0.85
    return P(-160 - (q + 60) * math.sin(b), BRIM + 26 + q * math.cos(b) * 1.10, (WIDE + r) * math.cos(a))


def build(w):
    leafy, quilt, cane = W.TEAMS
    N, M = 60, 14
    an, tn = np.linspace(0, math.tau, N + 1), np.linspace(0, 0.93, M + 1)
    w.part = "wicker"
    T.sheet(w, lambda a, t: bowl(a, t), an, tn, lambda i, j: quilt if j in (2, 9) else cane, thick=15, fill=0.90, skip=lambda i, j: 4 <= j <= 6 and i % 5 in (2, 3))
    w.part = "rim"
    w.rod(W.resample([bowl(a, 0, 14) + U * 20 for a in np.linspace(0, math.tau, 140)], 50), 58, 40, 50, cane)
    for i in range(44):                                         # the plait over it
        a = math.tau * i / 44
        o = W.unit(bowl(a, 0, 60) - bowl(a, 0))
        w.plate(bowl(a, 0, 14) + U * 52 + o * 4, U, W.unit(o + (bowl(a + 0.05, 0) - bowl(a, 0)) / 60 * (-1) ** i), (26, 18, 78), quilt)
    w.part = "hood"
    aa, bb = np.linspace(0.10, math.pi - 0.10, 25), np.linspace(0.0, 1.46, 11)
    T.sheet(w, lambda b, a: hood(a, b), bb, aa, lambda i, j: quilt if i in (0, 5) else cane, thick=15, fill=0.90, skip=lambda i, j: i in (2, 3, 7, 8) and j % 4 in (1, 2))
    for k in range(23):                                         # a frill round the front edge
        a = 0.14 + (math.pi - 0.28) * k / 22
        p = hood(a, -0.04, 16)
        o = W.unit(p - P(-160, BRIM, 0))
        w.plate(p + o * 26 + S * 16, W.unit(S + o * 0.3 * (-1) ** k), o, (62, 12, 72), leafy)
    # the quilt, patch by patch, turned down below the core and over the side
    w.part = "quilt"
    f = lambda s, g: P(s, BRIM + 34 - 90 * math.exp(-((g / 300) ** 2)) + 24 * math.sin(s / 60) - max(0, abs(g) - WIDE * 0.93) * 1.5, math.copysign(min(abs(g), WIDE * 0.96 + 26 * (abs(g) > WIDE * 0.93)), g))
    T.sheet(w, f, np.linspace(455, 735, 7), np.linspace(-690, 690, 24), lambda i, j: (leafy, quilt, cane)[(i + 2 * (j // 2)) % 3], thick=17, fill=0.95)
    w.part = "pillow"
    T.sheet(w, lambda a, t: P(-560 + 120 * math.cos(a) * math.sin(math.pi * t) ** 0.6, 40 + 210 * math.sin(a) * math.sin(math.pi * t) ** 0.6 * 0.6, -330 + 660 * t), np.linspace(0, math.tau, 11), np.linspace(0.04, 0.96, 12), leafy, thick=13)
    # a turning thing hung from the hood: a hoop, and birds folded out of paper
    w.part = "mobile"
    c = P(170, 640, 0)
    w.rod(W.resample([hood(math.pi / 2, 0, 10), P(-60, 860, 0), P(90, 850, 0), c + U * 150], 36), 18, 18, 36, cane)
    w.ring(c + U * 100, U, 190, 18, 16, 26, cane, face="axis")
    for k in range(6):
        a = math.tau * k / 6
        o = P(math.cos(a), 0, math.sin(a))
        p = c + o * 190 - U * (10 + 50 * (k % 2))
        w.rod([p + U * 95, p + U * 55, p + U * 24], 8, 8, 40, cane)
        bird(w, p, np.cross(U, o), U, 92, quilt if k % 2 else leafy, cane, 0.35)
    # rockers
    w.part = "rocker"
    for s in (-400, 400):
        arc = [P(s, -640 - 90 * math.cos(q), 640 * math.sin(q)) for q in np.linspace(-1.05, 1.05, 30)]
        w.rod(W.resample(arc, 50), 44, 36, 50, quilt, normal=lambda p: S)
        for z in (-1, 1):
            a = P(s, -690, z * 200)
            b = bowl(math.atan2(z * 0.55, s / 400 * 0.75), 0.52, 18)
            w.rod([a + (b - a) * t for t in np.linspace(0, 1, 6)], 34, 30, 46, quilt)
    # what it is standing on: the leader of the tree, and every twig reaching up round it
    w.part = "tree"
    rng = np.random.default_rng(SEED)
    goals = []
    for d in T.spread(620, 29, jitter=0.35):
        p = d * (880 + 240 * rng.random())
        s, v, g = p @ S, p @ U, p @ G
        if v < 330 and clear(p, 370) and not (v > -300 and g > 380 and s > -300) and not (abs(s) < 560 and abs(g) < 700 and v > -800 and v < 0):
            goals.append(p)
    start = W.resample([P(150, -1110, -60), P(90, -960, -20), P(0, -850, 0)], 50)
    tree = T.reach(rng, start, goals, 54, kill=1.0, hold=0.35, turns=80, shy=0.8, pull=None)
    T.limbs(w, tree, lambda n: min(118, 13 * n ** 0.44), quilt, flat=0.85, fill=0.92, least=10)
    w.part = "leaf"
    wind = W.unit(S * 0.8 + U * 0.25)
    for k, (p, d) in enumerate(T.ends(tree)):
        if not clear(p, 290):
            continue
        for m in range(5):
            h = W.unit(d * 0.4 + T.round_about(d, m * W.GOLDEN + k) * 0.8 + wind * 0.7)
            n = W.unit(np.cross(h, d))
            T.leaf(w, p + h * 14 - d * 9 * m, h, W.unit(np.cross(n, h)), 74, 44, leafy, fold=0.3, thick=11)
    # ribbons streaming off the hood
    w.part = "ribbon"
    for z in (-1, 1):
        a = hood(math.pi / 2 - z * 0.55, 0.75, 24)
        for m in (0, 1):
            pts = [a - S * 330 * t * (0.6 if m else 0.9) + U * (60 * math.sin(7 * t + m) + 40 * t - 130 * m * t) + G * z * (90 * t + 30 * math.sin(5 * t)) for t in np.linspace(0, 1, 16)]
            pts = [p for p in pts if np.linalg.norm(p) < 1140]
            w.rod(W.resample(pts, 38), 34, 9, 38, leafy, normal=lambda p: W.unit(U + S * 0.4))
    for k, d in enumerate(T.spread(10, 31)):
        if d @ U < 0:
            w.sow(d * 1000, -d, W.BED)
    for d in T.spread(14, 147, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(470, 270, 990).tolist(), "target": P(-30, 10, 0).tolist(), "fov": 112},
    "foot": {"pos": P(1010, 440, 100).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 104},
    "below": {"pos": P(-560, -690, 640).tolist(), "target": P(20, -100, 0).tolist(), "fov": 110},
    "above": {"pos": P(330, 930, -470).tolist(), "target": P(-60, 90, 0).tolist(), "fov": 104},
}
PARTS = {"nucleus": "Chinashop", "membrane": "Fourstrings", "cytoplasm": ("Sonata", "layers"), "sky": "Recitals"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Space"), ("Butterfly", "Time"), ("Hummingbird", "Charge"), ("LeafInsect", "Mass"), ("Wisp", "Space"), ("Beetle", "Mass"))]
HIVES = []
