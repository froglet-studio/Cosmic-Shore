"""A yo-yo asleep at the end of its string, hung from a bough, with the core between the two halves.

It is still spinning. It has been going to come back up for a long time.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "yoyo"
SEED = 1973
NAME = "Walking the Dog"
DESCRIPTION = "There is a trick where it goes down and stays down, spinning, until you tell it to come back. He had just got it to work when he was called in for his tea. Fly in through the gap between the two halves, round the core, along the string, and out through one of the stars. It is still going round. Give the string the smallest tug you like and it will be up there before you are."
ORIGIN = {
    "maker": "a boy who had been told five more minutes",
    "today": "the core turns, and nothing in the cell turns with it",
    "needs": "a dead flora on a line, that sleeps at the bottom of it and comes up when a pilot touches the string",
}
U = W.unit(np.array([0.04, 0.99, 0.09]))
G = W.unit(np.array([0.71, -0.05, 0.7]) - U * (np.array([0.71, -0.05, 0.7]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())

DEEP = 870.0


def land(s, g):
    r = math.hypot(s, g)
    return -min(DEEP + 14 * math.sin(s / 105) * math.cos(g / 95), math.sqrt(max(1.0, 1135 ** 2 - r * r)))


def fern(w, p, up, m, L, dom):
    """A shuttlecock of fronds, each with its pinnae in pairs."""
    for q in range(6):
        h = T.round_about(up, 1.047 * q + m)
        b = [p + up * L * 0.8 * math.sin(1.9 * t) + h * L * t for t in np.linspace(0.05, 1, 6)]
        if max(np.linalg.norm(x) for x in b) > 1140 or min(np.linalg.norm(x) for x in b) < 450:
            continue
        w.rod(b, 11, 11, L * 0.25, dom)
        for k, (x, y) in enumerate(zip(b[1:], b)):
            for z in (-1, 1):
                d = W.unit(np.cross(up, h) * z + W.unit(x - y) * 0.5)
                e = L * 0.21 * (1 - 0.13 * k)
                w.plate(x + d * e, W.unit(np.cross(d, x - y)), d, (L * 0.075, 11, e), dom)


def floor(w, turf, n=560, seed=0.0, skip=0.0):
    for m in range(n):
        a, r = m * W.GOLDEN + seed, 1105 * math.sqrt((m + 0.5) / n)
        s, g = r * math.cos(a), r * math.sin(a)
        if r < skip:
            continue
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 780 else 0.1))
        p = P(s, land(s, g), g)
        w.plate(p, up, T.round_about(U, 1.3 * m), (62, 6, 66), turf)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)


def tree(w, foot, H, girth, bark, leaves, k, low=0.45, n=22, L=230):
    """A broad tree of the wood's edge: a trunk, boughs, and leaves in sprays."""
    lean = T.round_about(U, k * 2.1) * 0.10
    f = lambda t: foot + (U + lean * t) * H * t + T.round_about(U, k) * 18 * math.sin(5 * t)
    path = [p for p in (f(t) for t in np.linspace(0, 1, 13)) if np.linalg.norm(p) < 1120]
    T.stem(w, path, lambda t: girth * (1 - 0.62 * t), 8, 64, bark, thick=15, furrow=0.10)
    m = len(path) - 1
    for q in range(n):
        x = low + (0.99 - low) * q / (n - 1)
        p = path[int(m * x)]
        o = T.round_about(U, q * W.GOLDEN + k)
        d = W.unit(o + U * 0.55)
        e = L * (1.15 - 0.6 * abs(x - 0.72) / 0.3)
        b = [p + d * e * t - U * e * 0.22 * t * t for t in np.linspace(0, 1, 5)]
        if any(not 640 < np.linalg.norm(y) < 1135 or not clear(y, 280) for y in b):
            continue
        w.rod(b, 15, 13, e / 4.2, bark)
        for j, y in enumerate(b[1:]):
            for z in (-1, 1):
                h = W.unit(np.cross(U, o) * z + d * 0.6)
                T.leaf(w, y + h * 12, h, W.unit(U + o * 0.4), 92, 62, leaves, fold=0.3, thick=8)



def build(w):
    leaf_, string, shell = W.TEAMS
    R_ = 660.0
    star = lambda a, r: r < 250 + 130 * (abs(((a * 5 / math.tau) % 1) - 0.5) * 2) ** 1.4
    for z in (-1, 1):
        ax = S * z
        w.part = "rim"
        n = 72
        A = [math.tau * i / n for i in range(n + 1)]
        # inside face, round the shoulder, and out over the dome; hollow, with a star cut through the middle of it
        prof = [(372, 236), (440, 232), (510, 238), (580, 252), (634, 278), (660, 318), (654, 362), (624, 398), (574, 428), (516, 450), (452, 468), (386, 482), (320, 492), (254, 500)]
        f = lambda a, j: ax * prof[j][1] + (U * math.cos(a) + G * math.sin(a)) * prof[j][0]
        T.sheet(w, lambda a, j: f(a, int(j)), A, list(range(len(prof))), lambda i, j: string if 6 <= j <= 7 else shell,
                skip=lambda i, j: j > 8 and star((A[i] + A[i + 1]) / 2, (prof[j][0] + prof[j + 1][0]) / 2) or np.linalg.norm(f(A[i], j)) < 424, thick=15)
        w.part = "star"                                         # its edge, picked out
        pts = []
        for k in range(100):
            a = math.tau * k / 100
            r = 250 + 130 * (abs(((a * 5 / math.tau) % 1) - 0.5) * 2) ** 1.4
            u = np.interp(r, [254, 320, 386, 452], [500, 492, 482, 468])
            pts.append(ax * (u + 36) + (U * math.cos(a) + G * math.sin(a)) * (r + 8))
        for p, q in zip(pts, pts[1:] + pts[:1]):
            w.plate((p + q) / 2, ax, q - p, (24, 20, np.linalg.norm(q - p) * 0.92), string)
        w.part = "spokes"                                       # ribs inside, that slow the air
        for k in range(20):
            a = math.tau * k / 20
            o = U * math.cos(a) + G * math.sin(a)
            for r in (470, 525, 580):
                w.plate(o * r + ax * 340, np.cross(ax, o), ax, (50, 13, 150), shell)
        w.part = "weights"                                      # beads round the shoulder, that rattle
        for k in range(24):
            a = math.tau * (k + 0.5) / 24
            o = U * math.cos(a) + G * math.sin(a)
            T.turned(w, o * 672 + ax * 330, W.unit(o), lambda t: (30 * math.cos(1.45 * t), 28 * math.sin(1.45 * t)), 8, 3, string, thick=13)
    w.part = "string"                                           # one loop round the axle, and up
    for q in (-1, 0, 1):
        w.ring(S * 34 * q, S, 446, 26, 22, 82, string)
    top = P(0, 1070, 0)
    two = lambda t, z: P(0, 440, 0) + U * 600 * t + (S * math.cos(13 * t + z * math.pi / 2 + 1.57) + G * math.sin(13 * t + z * math.pi / 2 + 1.57)) * 21
    for z in (-1, 1):
        w.rod([two(t, z) for t in np.linspace(0, 1, 30)], 26, 24, 24, string)
    w.part = "bough"
    line = W.resample([P(-700, 700, -520), P(-430, 900, -300), P(-150, 1010, -80), P(140, 1030, 60), P(420, 960, 210), P(600, 830, 330)], 46)
    T.stem(w, line, lambda t: 62 - 36 * t, 11, 46, leaf_, thick=14, furrow=0.08)
    for k in range(3):                                          # his finger's loop, over it twice and once for luck
        w.ring(P(22 * (k - 1), 1026, 6), W.unit(P(1, -0.05, 0.42)), 72, 24, 22, 16, string)
    for i in range(3, len(line), 2):
        for q in (-1, 1):
            d = W.unit(line[i] - line[i - 1])
            o = W.unit(np.cross(d, U)) * q
            if clear(line[i], 300):
                T.leaf(w, line[i] + o * 50 - U * 14, W.unit(o - U * 0.7 + d * 0.4), U, 170, 84, leaf_, fold=0.2, thick=11)
    w.part = "marks"                                            # where it has been along the ground, on better days
    for k in range(26):
        s = -700 + 56 * k
        for z in (-1, 1):
            p = P(s, 0, 250 + 60 * math.sin(k / 5) + 46 * z)
            p = p + U * (land(p @ S, p @ G) + 14)
            if np.linalg.norm(p) < 1150:
                w.plate(p, U, P(1, 0, 0.2 * math.cos(k / 5)), (30, 12, 50), shell)
    w.part = "bone"                                             # and one for the dog
    c = P(-520, land(-520, 480) + 30, 480)
    d = W.unit(P(1, 0, 0.5))
    T.stem(w, [c + d * v for v in np.linspace(-90, 90, 6)], lambda t: 24 + 8 * abs(2 * t - 1), 9, 36, string, thick=12)
    for z in (-1, 1):
        for q in (-1, 1):
            T.turned(w, c + d * z * 104 + W.unit(np.cross(U, d)) * q * 27 - U * 32, U, lambda t: (35 * math.sin(math.pi * (0.1 + 0.8 * t)), 64 * t), 9, 4, string, thick=12)
    w.part = "trees"
    for q in range(12):
        a = math.tau * q / 12 + 0.22
        foot = P(985 * math.cos(a), 0, 985 * math.sin(a))
        foot = foot + U * land(foot @ S, foot @ G)
        if all(clear(foot + U * v, 560) for v in (0, 400, 800)) and not False:
            tree(w, foot, 980, 48, shell, leaf_, q, n=16, L=185)
    w.part = "ground"
    floor(w, leaf_, 520, 0.4)
    w.part = "ferns"
    for k in range(24):
        a_ = 2.4 * k + 0.8
        r = 760 + 90 * math.sin(k)
        s, g = r * math.cos(a_), r * math.sin(a_)
        p = P(s, land(s, g) + 12, g)
        if np.linalg.norm(p) < 1120 and clear(p, 260) and not False:
            fern(w, p, W.unit(U - P(s, 0, g) / 2600), k, 150, leaf_)
    for d in T.spread(14, 367, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(560, 200, 950).tolist(), "target": P(0, 30, 0).tolist(), "fov": 116},
    "gap": {"pos": P(-120, 330, 1080).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "star": {"pos": P(-1060, 120, 330).tolist(), "target": P(0, 0, 0).tolist(), "fov": 112},
    "low": {"pos": P(-520, -330, -900).tolist(), "target": P(0, 40, 0).tolist(), "fov": 112},
}
PARTS = {"nucleus": "Carousel", "membrane": "Rigging", "cytoplasm": ("Wager", "layers"), "sky": "Sincethursday"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("TreeFrog", "Time"), ("Dragonfly", "Mass"))]
HIVES = []
