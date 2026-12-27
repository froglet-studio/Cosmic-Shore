"""A parachute that came down in a pine wood on a windless night, and is still up.

There was nobody under it when they found it. There is now.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

from cells.stavechurch import fir

KEY = "parachute"
SEED = 1571
NAME = "The Soft Landing"
DESCRIPTION = "Whoever it was cut the harness, climbed down and walked home, and never said. The pines have kept the rest. The core hangs in the cords as if it had just arrived. Slip in between two lines, spiral up round the core into the light of the silk, and go out by the hole in the top or by one of the torn panels. The tops of the pines have already found them."
ORIGIN = {
    "maker": "forty yards of silk and somebody's steady hands",
    "today": "everything that falls in a cell falls at the one speed",
    "needs": "a dead flora that catches the air, so that what hangs from it can be late",
}
U = W.unit(np.array([0.13, 0.98, -0.12]))
G = W.unit(np.array([0.75, 0.0, 0.66]) - U * (np.array([0.75, 0.0, 0.66]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def clear(p, far):
    """Is this well away from every place a picture is taken from?"""
    return all(np.linalg.norm(p - np.array(s["pos"])) > far for s in SHOTS.values())


RIM, GORES = 300.0, 20


def silk(a, t, r=0.0):
    """The canopy, from its edge (0) to the vent (1). Each panel fills between its two seams."""
    x = t * math.pi / 2
    puff = abs(math.sin(a * GORES / 2))
    q = (745 + r + 46 * puff) * math.cos(x) ** 0.75 * (1 - 0.05 * max(0, 1 - 6 * t))
    return P(q * math.cos(a), RIM + (690 + r) * math.sin(x) ** 0.95 - 46 * (1 - puff) * max(0, 1 - 5 * t) + 20 * math.sin(2 * a + 1), q * math.sin(a))


def land(s, g):
    r = math.hypot(s, g)
    return -min(840 + 16 * math.sin(s / 120) * math.cos(g / 100), math.sqrt(max(1.0, 1140 ** 2 - r * r)))


def build(w):
    pine, silk_, pale = W.TEAMS
    torn = {3: (2, 7), 4: (3, 5), 11: (5, 9), 16: (0, 3)}       # which panels have gone, and between which rows
    an = np.linspace(0, math.tau, 2 * GORES + 1)
    ts = np.linspace(0.0, 0.90, 15)
    w.part = "silk"
    T.sheet(w, lambda t, a: silk(a, t), ts, an, lambda i, j: silk_ if (j // 2) % 2 else pale, thick=15,
            skip=lambda i, j: (j // 2) in torn and torn[j // 2][0] <= i <= torn[j // 2][1])
    w.part = "seams"
    for k in range(GORES):
        a = math.tau * k / GORES
        w.rod([silk(a, t, 14) for t in np.linspace(0, 0.9, 20)], 13, 13, 58, pale if k % 2 else silk_, normal=lambda p: W.unit(p))
    w.ring(silk(0, 0.9) @ U * U, U, 158, 26, 22, 18, silk_)
    w.part = "rags"                                             # what is left of the torn panels, hanging
    for k, (lo, hi) in torn.items():
        for q in range(5):
            a = math.tau * (k + 0.12 + 0.19 * q) / GORES
            p = silk(a, ts[min(14, hi + 1)], 0)
            o = W.unit(P(math.cos(a), 0, math.sin(a)))
            L = 90 + 60 * abs(math.sin(3 * q + k))
            w.rod([p - U * L * t - o * 30 * math.sin(3 * t + q) for t in np.linspace(0.1, 1, 4)], 24, 11, L / 2.8, silk_ if k % 2 else pale, normal=lambda x: o)
    # the lines, and the harness they come down to
    w.part = "lines"
    for k in range(GORES):
        a = math.tau * k / GORES
        z = 1 if math.cos(a) > 0 else -1
        p, q = silk(a, 0.0), P(82 * z, -700, 30 * math.sin(a))
        if k in (4, 16):                                        # two were cut
            q = p + (q - p) * 0.55 + P(60, -30, 80)
            path = [p + (q - p) * t - U * 90 * math.sin(math.pi * t) * 0.4 + W.unit(P(math.cos(a), 0, math.sin(a))) * 90 * t * t for t in np.linspace(0, 1, 14)]
        else:
            path = [p + (q - p) * t for t in np.linspace(0, 1, 18)]
        w.rod(path, 13, 13, 62, pale)
    w.part = "harness"
    for z in (-1, 1):
        w.rod([P(82 * z + 60 * z * math.sin(math.pi * t), -700 - 250 * t, 0) for t in np.linspace(0, 1, 8)], 30, 14, 42, silk_, normal=lambda p: G)
        w.rod([P(z * (60 + 64 * math.sin(a)), -905 - 62 * math.cos(a), 34 * math.sin(a)) for a in np.linspace(0, math.tau, 14)], 24, 13, 30, silk_, normal=lambda p: G)
    w.rod([P(s, -800, 24) for s in np.linspace(-130, 130, 6)], 28, 14, 44, silk_, normal=lambda p: G)
    w.plate(P(0, -800, 44), G, U, (34, 15, 34), pale)
    # the pines that caught it
    w.part = "pines"
    stand = [(0.45, 800, 1250, 230), (2.05, 900, 1080, 230), (2.95, 850, 1180, 240), (3.75, 960, 1000, 220), (4.65, 900, 1100, 240), (5.35, 960, 960, 220), (5.95, 940, 1040, 220), (3.3, 1040, 560, 170), (4.2, 1050, 560, 170), (5.0, 1050, 520, 160), (1.0, 1020, 420, 150), (1.55, 1030, 300, 130)]
    for a, r, H, R in stand:
        s, g = r * math.cos(a), r * math.sin(a)
        foot = P(s, land(s, g), g)
        H = min(H, math.sqrt(max(1, 1130 ** 2 - r * r)) + 0 - land(s, g) * 1.0 - 30)
        if clear(foot + U * H * 0.45, 330) and clear(foot + U * H * 0.8, 300):
            fir(w, foot, H, R, pine, tiers=10, n=10)
    w.part = "floor"
    for m in range(560):
        a, r = m * W.GOLDEN, 1110 * math.sqrt((m + 0.5) / 560)
        s, g = r * math.cos(a), r * math.sin(a)
        up = W.unit(U - P(s, 0, g) / 1140 * (0.9 if r > 760 else 0.1))
        p = P(s, land(s, g), g)
        if np.linalg.norm(p) < 1150:
            w.plate(p, up, T.round_about(U, 1.3 * m), (62, 14, 66), pine)
        if m % 50 == 0:
            w.sow(p + up * 14, up, W.BED)
        if m % 6 == 1 and r > 260 and clear(p + up * 70, 340):   # bracken, on the turn
            for q in range(5):
                h = T.round_about(up, 1.26 * q + m)
                b = [p + up * 150 * math.sin(1.9 * t) + h * 190 * t for t in np.linspace(0.05, 1, 5)]
                if max(np.linalg.norm(x) for x in b) > 1150:
                    continue
                w.rod(b, 11, 11, 48, silk_)
                for x, y in zip(b[1:], b):
                    for z in (-1, 1):
                        d = W.unit(np.cross(up, h) * z + (x - y) / 90)
                        w.plate(x + d * 30, W.unit(np.cross(d, x - y)), d, (15, 10, 30), silk_)
    w.part = "cones"
    for m in range(24):
        a, r = m * W.GOLDEN * 2, 300 + 420 * ((m * 0.618) % 1)
        p = P(r * math.cos(a), land(r * math.cos(a), r * math.sin(a)) + 44, r * math.sin(a))
        ax = W.unit(U * 0.5 + T.round_about(U, m))
        T.turned(w, p, ax, lambda t: (34 * math.sin(math.pi * (0.15 + 0.8 * t)), 84 * (t - 0.5)), 6, 4, pale, thick=12)
    w.part = "light"                                            # the light coming down through the silk
    for k in (3, 11, 16):
        a = math.tau * (k + 0.5) / GORES
        c = silk(a, 0.36)
        d = W.unit(P(-math.cos(a) * 0.2, -1, -math.sin(a) * 0.2) + W.unit(P(math.cos(a), 0, math.sin(a))) * 0.32)
        for q in range(4):
            o = T.round_about(d, math.pi / 2 * q)
            path = [c + o * (30 + 40 * t) + d * 700 * t for t in np.linspace(0.12, 1, 7)]
            w.rod([p for p in path if np.linalg.norm(p) > 440], 10, 8, 70, pale)
    for d in T.spread(14, 223, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(200, -330, 1060).tolist(), "target": P(0, 60, 0).tolist(), "fov": 114},
    "silk": {"pos": P(-420, -560, 420).tolist(), "target": P(60, 330, 0).tolist(), "fov": 110},
    "above": {"pos": P(960, 500, 330).tolist(), "target": P(0, 60, 0).tolist(), "fov": 108},
    "lines": {"pos": P(700, -160, 560).tolist(), "target": P(-60, 60, 0).tolist(), "fov": 108},
}
PARTS = {"nucleus": "Wolfpack", "membrane": "Nightwood", "cytoplasm": ("Treeline", "layers"), "sky": "Snowfirs"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Wisp", "Time"), ("Wisp", "Charge"), ("Butterfly", "Space"), ("Beetle", "Mass"), ("Hummingbird", "Mass"), ("Dragonfly", "Charge"))]
HIVES = []
