"""A wheel, a treadle and a field of flax: the shortest road there is from a flower to a shirt.

The flowers open at sunrise and drop by noon. What is spun is the stalk, after a month of rotting in the dew.
"""
import math

import numpy as np

import world as W
import wood as T
from cells.cuckoo import bird

KEY = "spinningwheel"
SEED = 1321
NAME = "The Spinning Wheel"
DESCRIPTION = "A spinning wheel stands in the flax it lives on, and the core turns where its hub should be. Fly the spokes one after another, follow the cord off the rim to the bobbin, and climb the thread to the distaff, where the flax waits combed and tied. The field is in flower underneath, blue for one morning."
ORIGIN = {
    "maker": "a spinner with one foot always moving",
    "today": "a stem falls to splinters when the plant dies",
    "needs": "a dead flora whose stems come apart into thread, long enough for something else to wear",
}
U = W.unit(np.array([0.08, 0.99, -0.06]))
G = W.unit(np.array([0.55, 0.0, 0.83]) - U * (np.array([0.55, 0.0, 0.83]) @ U))
S = np.cross(U, G)


def P(s, v, g):
    return S * s + U * v + G * g


def inside(pts, far=1140):
    return [p for p in pts if 424 < np.linalg.norm(p) < far]



def at(a, r, g=0.0):
    return P(r * math.cos(a), r * math.sin(a), g)


def turning(w, a, b, prof, n, m, dom, thick=10):
    """A turned post from a to b: `prof(v)` its radius."""
    L = np.linalg.norm(b - a)
    T.turned(w, a, W.unit(b - a), lambda v: (prof(v), L * v), n, m, dom, thick=thick)


def baluster(R):
    return lambda v: R * (0.62 + 0.38 * abs(math.sin(math.pi * 3 * v)) + (0.34 if abs(v - 0.5) < 0.06 else 0))


def build(w):
    leafy, oak, flax = W.TEAMS
    # the wheel
    w.part = "rim"
    RIM = 730.0
    f = lambda a, q: at(a, RIM + (q[0]), q[1])
    prof = [(-46, -58), (34, -74), (52, -30), (34, 0), (52, 30), (34, 74), (-46, 58), (-60, 0), (-46, -58)]
    T.sheet(w, lambda q, a: at(a, RIM + prof[q][0], prof[q][1]), range(9), np.linspace(0, math.tau, 73), lambda i, j: flax if j % 18 == 0 else oak, thick=13, fill=0.94)
    w.part = "spoke"
    for k in range(14):
        a = k * math.tau / 14 + 0.12
        turning(w, at(a, 452), at(a, RIM - 66), lambda v: float(np.interp(v, [0, .12, .2, .3, .55, .8, .88, 1], [20, 42, 24, 38, 52, 26, 40, 20])), 8, 7, flax if k % 7 == 3 else oak)
    w.part = "hub"
    for z in (-1, 1):
        w.ring(G * z * 60, G, 452, 52, 24, 52, flax, face="axis")
    # the cord, twice round the wheel and off to the bobbin
    bob = P(-985, 40, 0)
    w.part = "cord"
    for z in (-1, 1):
        a0, a1 = 1.70, -1.40
        arc = [at(a, RIM + 58, z * 30) for a in np.linspace(a0, a1 - 0.45, 90)]
        w.rod(W.resample([bob + U * 66 + G * z * 14] + arc + [bob - U * 66 + G * z * 14], 40), 12, 12, 40, leafy)
    # the bench, its legs, the posts that carry the wheel
    top = lambda s: -790 + 330 * max(0.0, (-s - 60) / 940) ** 1.1
    w.part = "bench"
    ss = np.linspace(-985, 660, 30)
    T.sheet(w, lambda s, q: P(s, top(s), q * (150 + 40 * math.sin(math.pi * (s + 985) / 1645))), ss, np.linspace(-1, 1, 7), lambda i, j: flax if j in (0, 5) else oak, thick=40, fill=0.95)
    w.part = "leg"
    for s, g, ds, dg in ((420, 120, 90, 60), (420, -120, 90, -60), (-640, 60, -40, 40)):
        a, b = P(s, top(s) - 24, g), P(s + ds, -1010 + 60 * (s < 0), g + dg)
        turning(w, b, a, baluster(50), 10, 10, oak, 12)
    w.part = "post"
    for z in (-1, 1):
        a, b = P(250, top(250) + 20, z * 150), P(20, 40, z * 480)
        for q in range(2):
            a = P(-330 + 690 * q, top(-330 + 690 * q) + 22, z * 168)
            b = P(-250 + 500 * q, -350, z * 300)
            turning(w, a, b, baluster(44), 10, 11, oak, 12)
            w.rod(W.resample([b, P(-150 + 300 * q, -210, z * 420), P(-60 + 120 * q, -60, z * 474)], 46), 40, 40, 46, oak)
        w.rod([P(-60, -40, z * 480), P(60, -40, z * 480)], 60, 50, 60, flax)
    # the maidens, the flyer and the bobbin
    w.part = "maiden"
    for z in (-1, 1):
        turning(w, P(-960, top(-960) + 20, z * 170), P(-960, 180, z * 170), baluster(38), 9, 11, oak, 11)
        T.turned(w, P(-960, 206, z * 170), U, lambda v: (40 * math.sin(math.pi * (0.1 + 0.86 * v)), 74 * v), 9, 4, flax, thick=11)
    turning(w, P(-960, top(-960) + 40, -210), P(-960, top(-960) + 40, 210), lambda v: 40, 9, 8, oak, 11)
    w.part = "bobbin"
    T.turned(w, bob - G * 120, G, lambda v: (float(np.interp(v, [0, .04, .09, .5, .91, .96, 1], [74, 74, 30, 62, 30, 74, 74])), 240 * v), 14, 12, lambda i, j: oak if j in (0, 11) else flax, thick=10)
    w.part = "flyer"
    for z in (-1, 1):
        w.rod(W.resample([bob + U * z * 20 + G * 170, bob + U * z * 120 + G * 130, bob + U * z * 124 - G * 110], 40), 26, 20, 40, oak)
        for q in range(6):
            w.plate(bob + U * z * 142 + G * (110 - 40 * q), G, U, (8, 8, 30), flax)
    # the distaff: a cage of rods, the flax combed over it and tied with a ribbon
    w.part = "distaff"
    foot, knob = P(-800, top(-800) + 20, -190), P(-700, 830, -190)
    ax = W.unit(knob - foot)
    turning(w, foot, foot + ax * 620, baluster(34), 9, 13, oak, 11)
    w.rod([foot + ax * t for t in np.linspace(620, 1290, 16)], 30, 30, 44, oak)
    w.part = "tow"
    c = foot + ax * 700
    girth = lambda v: 150 * math.sin(math.pi * (0.13 + 0.80 * v)) ** 0.8 * (1.0 - 0.30 * v) + 16
    for k in range(230):
        v = (k + 0.5) / 230
        o = T.round_about(ax, k * W.GOLDEN)
        r = girth(v) * (1 + 0.06 * math.sin(k))
        h = W.unit(-ax * (1 if v < 0.9 else -1) + o * (0.16 + 0.35 * (v < 0.12)) + np.cross(ax, o) * 0.12 * math.sin(k * 1.3))
        w.plate(c + ax * 540 * v + o * r, o, h, (26, 11, 120), flax)
    w.part = "ribbon"
    for q in range(5):
        pts = [c + ax * (70 + 470 * t) + T.round_about(ax, 5.2 * t + q * math.tau / 5) * (girth(0.13 + 0.80 * t) + 22) for t in np.linspace(0, 1, 30)]
        if q < 2:
            w.rod(W.resample(pts, 36), 26, 8, 36, leafy, normal=lambda p: p - c - ax * ((p - c) @ ax))
    # the thread: drawn from the tow, through a hand that is not there, to the flyer
    w.part = "thread"
    a, b = c + ax * 10 + T.round_about(ax, 1.0) * 60, bob + G * 190
    pts = [a + (b - a) * t + P(-60, -120, 210) * math.sin(math.pi * t) for t in np.linspace(0, 1, 40)]
    w.rod(W.resample(pts, 34), 11, 11, 34, flax)
    # treadle and the rod that drives the wheel
    w.part = "treadle"
    T.sheet(w, lambda s, g: P(s, -955 + 0.12 * (g + 40) , g), np.linspace(-170, 170, 7), np.linspace(-60, 420, 9), lambda i, j: flax if j in (0, 7) else oak, thick=18)
    w.rod([P(30, -930, 330), P(24, -520, 420), P(10, -60, 500)], 24, 24, 48, flax)
    # a basket of full bobbins on the bench, and cloth over the end
    w.part = "basket"
    T.turned(w, P(-330, top(-330) + 26, 0), U, lambda v: (88 + 40 * v, 120 * v), 14, 5, lambda i, j: flax if (i + j) % 2 else oak, thick=10)
    w.part = "cloth"
    T.sheet(w, lambda s, q: P(s, top(s) + 34 - 30 * min(1, abs(q)) ** 8 - (abs(q) > 1) * 80 * (abs(q) - 1), min(230, max(-230, 210 * q)) + 14 * math.sin(s / 30) * (abs(q) > 1)), np.linspace(330, 530, 7), np.linspace(-1.9, 1.9, 15), lambda i, j: leafy if i in (1, 4) or j in (1, 12) else flax, thick=9)
    # the field: stems, blue flowers, and capsules
    w.part = "stalk"
    rng = np.random.default_rng(5)
    for k in range(235):
        a = k * W.GOLDEN
        r = 1010 * math.sqrt((k + 0.5) / 235)
        s, g = r * math.cos(a), r * math.sin(a)
        if abs(g) < 215 and -1000 < s < 680 or math.hypot(r, 860) > 1165 and r < 700:
            continue
        low = -math.sqrt(max(0.0, 1120 ** 2 - r * r))
        foot = P(s, max(low, -905), g)
        H = 300 + 90 * math.sin(k * 1.7) + (90 if r > 800 else 0)
        if g > 0 and abs(s) < 900:                              # mown short in front, where the spinner sits
            H = 130 + 40 * math.sin(k * 1.7) + 0.10 * r
        if any(np.linalg.norm(foot + U * H * t - np.array(v["pos"])) < 300 for v in SHOTS.values() for t in (0.3, 0.7, 1)):
            continue
        bend = T.round_about(U, a + 0.7) * 70
        pts = [foot + U * H * t + bend * t * t for t in np.linspace(0, 1, 8)]
        pts = [p for p in pts if 440 < np.linalg.norm(p) < 1140]
        if len(pts) < 5:
            continue
        w.rod(pts, 11, 11, H / 7, leafy)
        for j in range(1, len(pts) - 1):
            o = T.round_about(U, j * W.GOLDEN + k)
            h = W.unit(o + U * 1.2)
            w.plate(pts[j] + h * 32, np.cross(h, np.cross(U, o)), h, (15, 9, 64), leafy)
        e = pts[-1]
        up = W.unit(U + bend / 200 + G * 0.15)
        if k % 5 == 4:
            T.turned(w, e, up, lambda v: (24 * math.sin(math.pi * (0.08 + 0.84 * v)), 52 * v), 7, 3, flax, thick=9)
        else:
            for q in range(5):
                o = T.round_about(up, q * math.tau / 5)
                h = W.unit(o + up * 0.35)
                w.plate(e + h * 32, W.unit(up - h * (up @ h)), h, (40, 9, 48), oak if k % 3 == 0 else leafy)
            w.plate(e + up * 16, up, bend, (15, 15, 15), flax)
        if k % 9 == 0:
            w.sow(foot + S * 20, U, W.BED)
    for d in T.spread(14, 95, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": P(-130, 230, 1130).tolist(), "target": P(-90, -60, 0).tolist(), "fov": 114},
    "bobbin": {"pos": P(-1010, 330, 470).tolist(), "target": P(-720, 60, -60).tolist(), "fov": 98},
    "field": {"pos": P(690, -560, 700).tolist(), "target": P(0, -330, 0).tolist(), "fov": 106},
    "spokes": {"pos": P(560, 860, 520).tolist(), "target": P(-60, 80, 0).tolist(), "fov": 98},
}
PARTS = {"nucleus": "Sidecar", "membrane": "Walkingthedog", "cytoplasm": ("Cartload", "layers"), "sky": "Attic"}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Time"), ("Butterfly", "Space"), ("Hummingbird", "Charge"), ("Beetle", "Mass"), ("LeafInsect", "Mass"), ("Wisp", "Space"))]
HIVES = []
