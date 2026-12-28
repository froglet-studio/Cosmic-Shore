"""An alligator bellowing, bent up at both ends round the core, with the water jumping off its back.

The note is too low to hear. The water hears it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "alligator"
SEED = 1270
NAME = "The Water Goes Up First"
DESCRIPTION = "He fills himself with air and puts his head up and his tail up until he is the shape of a banana, and then for a moment nothing happens. The first part is too low for you. It goes through the water and the water gets up and dances all along his back. Then comes the part that you can hear, and then the one in the next pond, who was not going to be left out."
PARTS = {"nucleus": "Couldyougetthat", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Drop", "even"), "sky": "Justbehindtheears"}
ORIGIN = {
    "maker": "a living alligator in a cypress swamp",
    "today": "a creature with a very low voice",
    "needs": "a creature that makes the water stand up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, SWAMP, GATOR = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


SPINE = None


def gator(w):
    global SPINE
    P = curve([at(-560, 700, 60), at(-800, 420, 40), at(-800, 40, 60), at(-600, -400, 120), at(-200, -640, 150), at(220, -620, 150), at(560, -360, 140), at(730, 0, 150)], 640, 1020, 32); n = len(P); SPINE = P
    wide = [(0, 14), (0.2, 62), (0.42, 128), (0.62, 208), (0.82, 184), (1, 124)]; tall = [(0, 26), (0.2, 78), (0.42, 116), (0.62, 146), (0.82, 142), (1, 118)]
    b = B.Body(B.path(P), wide, tall, back=W.unit(-at(0, 0, 0) + Y))
    def out(s):
        return W.unit(-b.path(s) + Z * 0.5 * (b.path(s) @ Z))
    skin(w, b, n, 44, 17, lambda s, f, i, q: ("hide", W.BLUE if (2 * i + 3 * q) % 11 == 0 or i % 8 == 7 else GATOR))
    for i in range(2, n - 2):                                              # rows of keels along the back, and up the tail like a saw
        s = i / n; p = P[i]; g = W.unit(P[i + 1] - P[i - 1]); o = W.unit(-p + g * (p @ g)); x = np.cross(g, o); t = np.interp(s, [a for a, _ in tall], [v for _, v in tall])
        rows = (0,) if s < 0.34 else (-1.5, -0.5, 0.5, 1.5)
        for r in rows:
            w.part = "keel"; q = p + x * r * 52 + o * (t * (1 - 0.10 * r * r) + 26)
            for h in range(3 if s < 0.34 else 1):
                w.plate(hold(q + o * 24 * h, 474, 1100), x, W.unit(g - o * 0.4), (20, 34 - 8 * h, 30 - 8 * h), W.BLUE if i % 4 == 0 else GATOR)
    c = at(770, 100, 170); f = W.unit(at(0.50, 0.84, 0.12)); u = W.unit(-X + f * (X @ f)); s = np.cross(u, f)
    for v, L_, h in ((1, 19, 56), (-1, 18, 40)):                           # two long jaws, a hand apart
        g = W.unit(f + u * 0.25 * v); J = np.array([hold(c - f * 90 + u * 34 * v + g * 30 * i, 500, 1110) for i in range(L_)])
        skin(w, B.Body(B.path(J), [(0, 150), (0.3, 128), (0.7, 84), (0.92, 92), (1, 60)], [(0, h + 34), (0.3, h), (1, h * 0.62)], back=u), L_, 34, 17, lambda s_, f_, i, q, v=v: ("jaw", W.BLUE if i % 5 == 4 else GATOR))
        for i in range(4, L_ - 1):
            for m in (-1, 1):
                r = np.interp(i / L_, [0, 0.3, 0.7, 0.92, 1], [150, 128, 84, 92, 60]); w.part = "tooth"
                w.rod([hold(J[i] + s * m * (r + 6) - u * v * (8 + 19 * j), 474, 1130) for j in range(3 if i % 3 else 4)], 20, 18, 19, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        o = c + f * 26 + u * 112 + s * m * 84; w.part = "eye"
        ball(w, hold(o, 474, 1120), (s, f, u), (44, 44, 44), 24, (28, 22, 28), lambda q, d: W.BLUE if d[0] * m > 0.2 else GATOR)
        w.part = "nostril"
        w.plate(hold(c + f * 440 + u * 92 + s * m * 34, 474, 1140), W.unit(u + f * 0.4), f, (28, 26, 28), W.BLUE)
        for i0, k in ((0.80, 1), (0.52, 1.15)):                            # elbows
            p = b.at(i0, 0, 0) if False else P[int(i0 * (n - 1))]; A = curve([p + Z * m * 130, p + Z * m * 280 - Y * 60, p + Z * m * 330 - Y * 220 * k + X * 70], 520, 1080, 28); w.part = "arm"
            skin(w, B.Body(B.path(A), [(0, 80 * k), (1, 40)], [(0, 80 * k), (1, 40)], back=Y), len(A), 32, 17, lambda s_, f_, i, q: ("arm", W.BLUE if i % 5 == 4 else GATOR))
            for d in range(4):
                g = W.unit(at(0.5, -0.4, m * 0.5) + X * (d - 1.5) * 0.4 + Z * m * 0.15 * d); w.part = "arm"
                w.rod([hold(A[-1] + g * (18 + 25 * j), 480, 1130) for j in range(4)], 20, 18, 23, lambda j, *_: W.BLUE if j == 3 else GATOR, normal=Y)


def water(w):
    for r in range(17):                                                    # the pond, in rings that all start from him
        R = 320 + 47 * r; k = int(math.tau * R / 58); y = -600 + 16 * math.sin(1.9 * r)
        for q in range(k):
            t = (q + 0.5 * (r % 2)) / k * math.tau; p = at(math.sin(t) * R, y, 90 + math.cos(t) * R * 0.94); rr = np.linalg.norm(p)
            if not 655 < rr < 1125 or min(np.linalg.norm(p - s) for s in SPINE[::3]) < 235:
                continue
            w.part = "water"
            w.plate(p, W.unit(Y + 0.3 * math.cos(1.9 * r) * W.unit(at(math.sin(t), 0, math.cos(t)))), W.unit(np.cross(Y, p)), (28, 26, 52), W.BLUE if r % 4 == 3 else WATER)
    n = len(SPINE)
    for q in range(150):                                                   # and the water dancing, tallest where he is deepest
        s = 0.34 + 0.52 * ((q * 0.7549) % 1); i = int(s * (n - 1)); p = SPINE[i]; side = 1 if q % 2 else -1; z = 215 + 90 * ((q * 0.5698) % 1); h = int(3 + 7 * math.exp(-((s - 0.58) / 0.16) ** 2) * (0.5 + 0.5 * ((q * 0.3141) % 1)))
        o = p + Z * side * z; o = o + Y * (-585 - o @ Y); w.part = "dance"
        for j in range(h):
            e = o + Y * (34 + 46 * j + 5 * math.sin(3 * q + j)) + X * 10 * math.sin(2.1 * j + q); a = 25 - 1.6 * j
            if 474 < np.linalg.norm(e) < 1130:
                w.plate(e, W.unit(at(math.sin(q), 0.3, math.cos(q))), Y, (a, a * 0.9, a * 1.3), W.BLUE if j == h - 1 else WATER)


def swamp(w):
    for q, (x, z) in enumerate(((-760, -700), (-260, -980), (260, -980), (760, -700))):
        r = math.hypot(x, z); C = curve([at(x * 0.93, -620, z * 0.93), at(x * 0.95, -300, z * 0.95), at(x * 0.93, 60, z * 0.93), at(x * 0.78, 520, z * 0.78), at(x * 0.55, 800, z * 0.55)], 860, 1120, 34); k = len(C)
        skin(w, B.Body(B.path(C), [(0, 104), (0.2, 58), (1, 34)], [(0, 104), (0.2, 58), (1, 34)], back=Z), k, 34, 15, lambda s, f, i, q_: ("trunk", W.BLUE if q_ % 6 == 0 and i % 3 else SWAMP))
        for j in range(12):                                                # hung with moss
            p = C[int(k * (0.45 + 0.5 * j / 11))]; g = W.unit(at(math.sin(2.4 * j + q), 0.1, math.cos(2.4 * j + q))); w.part = "moss"
            w.rod([hold(p + g * (38 + 12 * min(i, 3)) - Y * 26 * max(0, i - 1), 640, 1130) for i in range(5 + (3 * j + q) % 6)], 20, 14, 26, lambda i, *_: W.BLUE if i % 4 == 3 else SWAMP, normal=g, taper=lambda t: 1.2 - 0.7 * t)
        for j in range(4):                                                 # knees
            a = 1.57 * j + q; e = at(x * 0.86 + 120 * math.cos(a), -560, z * 0.86 + 120 * math.sin(a)); w.part = "knee"
            w.rod([hold(e + Y * 27 * i, 640, 1130) for i in range(3 + j)], 36, 36, 26, lambda i, *_: SWAMP if i else W.BLUE, taper=lambda t: 1.2 - 0.6 * t)
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.70:
            continue
        w.part = "bed"
        w.plate(d * 1146, -d, W.unit(np.cross(d, Z)), (56, 20, 56), W.BLUE if q % 8 == 0 else SWAMP)


def build(w):
    gator(w)
    water(w)
    swamp(w)
    B.first(w, "eye", "nostril", "tooth", "jaw", "keel", "arm", "hide", "dance", "water", "knee", "trunk", "moss", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 520, 1060).tolist(), "target": at(720, 340, 220).tolist(), "fov": 98},
    "dance": {"pos": at(-60, -240, 1140).tolist(), "target": at(-60, -520, 260).tolist(), "fov": 100},
    "behind": {"pos": at(-620, 300, -920).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "WaterHyacinth", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Cattail", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macrochelys", "Mass"), ("Egret", "Charge"), ("Dragonfly", "Time"), ("Catfish", "Space"))]
HIVES = []
