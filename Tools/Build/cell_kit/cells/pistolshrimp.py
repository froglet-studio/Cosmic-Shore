"""A pistol shrimp that has just let its big claw go, with the core for the bubble.

The claw shuts so fast that it throws a bubble, and it is the bubble going bang that does the harm.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pistolshrimp"
SEED = 887
NAME = "It Was the Bubble That Did It"
DESCRIPTION = "A pistol shrimp has one claw as big as the rest of it. It shuts so fast that a bubble jumps out of the water in front, and the bubble is what goes off with a bang. The core is the bubble. Fly out from between the two fingers, through the rings one after another, and come back along the bottom past the goby, who shares the hole and does the looking."
PARTS = {"nucleus": "Nowopen", "membrane": "Airship", "cytoplasm": ("Eelgrass", "streams"), "sky": "Notontheboilnow"}
ORIGIN = {
    "maker": "a living pistol shrimp, the goby it lives with, and one bang",
    "today": "a creature harms only what it touches",
    "needs": "a bang: a creature that throws a ball of nothing which bursts a moment later, and pushes everything near it outwards",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, SHRIMP, HOT = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


AIM = W.unit(at(0.94, 0.12, 0.10))                                          # the way it fired


def claw(w):
    g = AIM
    up = W.unit(Y - g * (Y @ g))
    P = [at(-560, -640, 130), at(-820, -560, 190), at(-1000, -330, 170), at(-1010, -120, 130)]
    tube(w, P, [(0, 60), (0.5, 72), (1, 100)], [(0, 60), (0.5, 72), (1, 100)], 13, 40, lambda s, f, i, q: ("arm", W.BLUE if i % 4 == 3 else SHRIMP), hi=1120)
    palm = [at(-1030, -190, 110), at(-1000, -40, 60), at(-900, 70, 10), at(-760, 90, 0), at(-640, 50, 0)]
    tube(w, palm, [(0, 110), (0.35, 210), (0.7, 200), (1, 130)], [(0, 110), (0.35, 190), (0.7, 180), (1, 110)], 13, 52,
         lambda s, f, i, q: ("palm", W.BLUE if (i + q) % 7 == 0 else SHRIMP), hi=1130, thick=17)
    for m, dom in ((1, HOT), (-1, SHRIMP)):                                # the finger that moves, and the one that does not
        Q = [at(-700, 90 + m * 90, 0), at(-590, 120 + m * 190, 0), at(-450, 130 + m * 330, 0), at(-330, 110 + m * 400, 0)]
        tube(w, [hold(q, 520, 1100) for q in Q], [(0, 110), (0.5, 78), (1, 22)], [(0, 90), (0.5, 66), (1, 20)], 12, 40, lambda s, f, i, q, dom=dom: ("finger", dom), lo=500, thick=17)


def bang(w):
    """Rings going away from it, each wider and thinner."""
    a, b = W.tangent_pair(AIM)
    for k, (x, r) in enumerate(((-250, 470), (0, 560), (240, 640), (450, 720), (640, 760))):
        n = int(math.tau * r / 58)
        for i in range(n):
            if k > 1 and (i * 7) % 11 < k - 1:
                continue                                                   # it is coming apart
            f = math.tau * i / n
            d = a * math.cos(f) + b * math.sin(f)
            c = AIM * x + d * r
            if not 500 < np.linalg.norm(c) < 1110:
                continue
            w.part = "ring"
            o = W.unit(d + AIM * (0.5 - 0.1 * k))
            w.plate(c, o, W.unit(np.cross(AIM, d)), (66 - 9 * k, 20, 47), HOT if i % 6 else W.BLUE)
    for q, d in enumerate(W.fibonacci(90)):                                # sparks
        if d @ AIM < 0.1:
            continue
        w.part = "spark"
        for L in (0, 58):
            c = d * (690 + 150 * (q % 3) + L)
            w.plate(c, W.tangent_pair(d)[0], d, (15, 15, 46), HOT if q % 2 else W.BLUE)


def shrimp(w):
    b = tube(w, (at(-600, -610, 60), at(-380, -720, 40), at(-60, -790, 0), at(330, -760, -40), at(620, -640, -60), at(760, -480, -60)),
             [(0, 90), (0.2, 150), (0.45, 142), (0.75, 104), (1, 60)], [(0, 90), (0.2, 128), (0.45, 118), (0.75, 88), (1, 44)], 24, 44,
             lambda s, f, i, q: ("shell", HOT if i % 4 == 3 else W.BLUE if i % 4 == 0 else SHRIMP), lo=560)
    for j in range(5):                                                     # the fan at the end
        e = b.path(1.0)
        g = W.unit(at(0.62, 0.70, (j - 2) * 0.66))
        w.part = "fan"
        w.rod([hold(e + g * L, 560, 1115) for L in (30, 74, 118, 162)], 56, 14, 42, HOT if j % 2 else SHRIMP, normal=W.unit(at(-0.7, 0.6, 0)), taper=lambda t: 0.7 + 0.6 * t)
    h = b.path(0.02)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + at(-50, 78, m * 52), (X, Y, Z), (34, 34, 34), 22, (24, 13, 24), W.BLUE)
        w.part = "feeler"
        P = B.bezier([h + at(-60, 30, m * 40), h + at(-300, 260, m * 340), at(-420, 150, m * 860), at(80, 330, m * 1010)], 40)
        for i, p in enumerate(W.resample(np.array([hold(q, 560, 1110) for q in P]), 46)[1:-1]):
            w.plate(p, W.unit(p), W.unit(P[min(39, i + 2)] - P[min(38, i)]), (17, 14, 38), SHRIMP if i % 3 else HOT)
        for j in range(5):                                                 # walking legs
            r = b.at(0.20 + 0.085 * j, m * 2.0, 0)
            f = hold(r + at(-90 + 60 * j, -190, m * 210), 560, 1080)
            k = (r + f) / 2 + at(0, 90, m * 90)
            w.part = "leg"
            w.rod(W.resample(np.array([hold(q, 540, 1100) for q in B.bezier([r, k, f], 12)]), 36), 30, 24, 35, SHRIMP, normal=X, taper=lambda t: 1.3 - 0.8 * t)
        for j in range(4):                                                 # paddles under the tail
            r = b.at(0.56 + 0.09 * j, m * 2.5, 0)
            w.part = "paddle"
            w.rod([hold(r + at(20, -1, m * 0.25) * 0 + W.unit(at(0.3, -1, m * 0.4)) * L, 540, 1110) for L in (24, 66, 108)], 44, 13, 40, SHRIMP, normal=Z)
    # the small claw
    r = b.at(0.06, -1.4, 0)
    w.part = "small claw"
    w.rod(W.resample(np.array([hold(q, 540, 1100) for q in B.bezier([r, r + at(-60, -60, 240), r + at(60, 60, 380), r + at(200, 40, 400)], 14)]), 38), 42, 34, 37, SHRIMP, normal=Y)


def goby(w):
    P = (at(560, -880, 330), at(400, -830, 450), at(180, -800, 540), at(40, -780, 570))
    g = W.unit(P[3] - P[2])
    b = tube(w, P, [(0, 24), (0.3, 58), (0.75, 86), (1, 40)], [(0, 34), (0.3, 66), (0.75, 86), (1, 44)], 14, 36, lambda s, f, i, q: ("goby", HOT if i % 4 == 1 else W.BLUE), hi=1090)
    for m in (-1, 1):
        w.part = "goby eye"
        ball(w, b.at(0.84, m * 0.55, 16), (X, Y, Z), (28, 28, 28), 20, (21, 12, 21), SHRIMP)
    w.part = "goby fin"
    for i in range(7):
        s = 0.72 - 0.08 * i
        q, o = b.at(s, 0.0, 10), b.out(s, 0.0)
        w.rod([hold(q + o * L, 560, 1090) for L in (20, 58, 96)], 30, 11, 36, HOT, normal=np.cross(o, g))


def sand(w):
    for q, d in enumerate(W.fibonacci(620)):
        if d @ Y > -0.70:
            continue
        a, b = W.tangent_pair(d)
        g = W.unit(a * math.cos(0.4 * math.sin(q)) + b)
        w.part = "sand"
        w.plate(d * (1098 + 18 * math.sin(d @ X * 24)), W.unit(d + X * 0.22 * math.cos(d @ X * 24)), g, (84, 26, 84), SAND if q % 5 else W.BLUE)
    for i in range(22):                                                    # the hole they share
        f = math.tau * i / 22
        c = at(640 + 150 * math.cos(f), -800, 150 * math.sin(f) + 200)
        w.part = "burrow"
        w.plate(hold(c, 600, 1080), Y, W.unit(at(math.cos(f), 0.5, math.sin(f))), (40, 34, 56), SAND)


def build(w):
    claw(w)
    shrimp(w)
    goby(w)
    bang(w)
    sand(w)
    B.first(w, "goby eye", "goby", "goby fin", "eye", "finger", "palm", "arm", "shell", "fan", "leg", "small claw", "paddle", "feeler", "ring", "burrow", "spark", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-40, 80, 1160).tolist(), "target": at(-20, -40, 0).tolist(), "fov": 118},
    "claw": {"pos": at(-560, 520, 900).tolist(), "target": at(-520, 40, 0).tolist(), "fov": 96},
    "along": {"pos": at(1080, 160, 330).tolist(), "target": at(0, -40, 0).tolist(), "fov": 108},
    "goby": {"pos": at(200, -420, 1010).tolist(), "target": at(180, -700, 300).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Halimeda", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BrainCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MantisShrimp", "Charge"), ("Copepod", "Time"), ("Crab", "Mass"), ("Angelfish", "Space"))]
HIVES = []
