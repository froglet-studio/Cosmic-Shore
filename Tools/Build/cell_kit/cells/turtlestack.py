"""Eleven terrapins standing on one another in an arch over the core, because there's only the one log.

The one at the bottom would like to say something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turtlestack"
SEED = 1501
NAME = "There Is Another Log Over There"
DESCRIPTION = "There's one log and the sun's on it. So the first one gets out, and it takes him ten minutes, and he gets his neck out and all four feet and his toes spread, and he shuts his eyes. Then there's a second one. There's plenty of log. She doesn't want log, she wants to be higher up, there's more sun higher up. So she gets on him. And that's how it starts. There's eleven now. Number four's the wrong way round. Number seven has got her foot in somebody's face and she knows. Every so often one of them moves a leg and there's a sort of clonk all the way along, and everybody waits. There's another log over there, exactly the same, and it's empty. If you cough they all go in, all of them, one after the other, plop, plop, plop, and there's the first one, blinking."
SUBJECT = "Terrapins basking on a log, piled on top of each other."
PARTS = {"nucleus": "Bottomrow", "membrane": "Swamphouse", "cytoplasm": ("Leaf", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "living terrapins, and one good log",
    "today": "eleven people who all want the same thing",
    "needs": "a pond with a tower in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, LOG, SHELL = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def turtle(w, c, u, f, k, q):
    s = np.cross(u, f); ok = lambda v: 484 < np.linalg.norm(v) < 1134
    for i in range(84):                                                    # the top of it
        y = 1 - (i + 0.5) / 84; a = i * W.GOLDEN; h = math.sqrt(1 - y * y); v = c + s * math.cos(a) * h * k * 0.80 + f * math.sin(a) * h * k + u * k * 0.62 * y; n = W.unit(s * math.cos(a) * h / 0.8 + f * math.sin(a) * h + u * y / 0.62); w.part = "shell"
        if ok(v):
            w.plate(v, n, W.unit(np.cross(n, s)), (k * 0.225, 20, k * 0.225), W.BLUE if abs(y - 0.5) < 0.07 else SKIN if y < 0.09 else SHELL)
    for i in range(26):                                                    # and underneath
        a = i * W.GOLDEN; r = math.sqrt((i + 0.5) / 26) * 0.86; v = c + s * math.cos(a) * r * k * 0.80 + f * math.sin(a) * r * k - u * 14; w.part = "under"
        if ok(v):
            w.plate(v, u, f, (k * 0.26, 14, k * 0.26), SKIN)
    h = c + f * k * 1.42 + u * k * 0.40; w.part = "neck"; V = [c + f * k * (0.92 + 0.15 * i) + u * k * (0.02 + 0.11 * i) for i in range(4)]
    if ok(V[-1]):
        w.rod(V, k * 0.30, k * 0.28, k * 0.18, lambda i, *_: W.BLUE if i == 2 else SKIN)
    if ok(h + f * k * 0.3):
        w.part = "head"; ball(w, h, (s, u, f), (k * 0.21, k * 0.19, k * 0.27), 40, (k * 0.13, 14, k * 0.13), lambda i, d: SKIN)
        for m in (-1, 1):
            w.part = "eye"; w.plate(h + s * m * k * 0.20 + u * k * 0.08 + f * k * 0.10, W.unit(s * m + u * 0.3), f, (k * 0.13, 18, k * 0.12), W.BLUE)
    for x in (0.62, -0.62):
        for m in (-1, 1):                                                  # toes spread
            V = [c + f * k * (x + 0.10 * i * (1 if x > 0 else -1)) + s * m * k * (0.70 + 0.17 * i) - u * k * 0.045 * i for i in range(4)]; w.part = "leg"
            if ok(V[-1]):
                w.rod(V, k * 0.27, k * 0.13, k * 0.19, lambda i, *_: W.BLUE if i == 3 else SKIN, normal=u)


def tower(w):
    for q in range(11):
        t = q / 10; a = math.radians(-146 - 222 * t) * -1 - math.pi if False else math.radians(206 - 214 * t); r = 745; c = ring(a, r, 34 * math.sin(2.3 * q)); up = W.unit(ring(a - math.pi / 2, 1) * 0.42 + ring(a, 1) * 0.90); f = W.unit(np.cross(up, Z)) if q != 3 else -W.unit(np.cross(up, Z)); yaw = 0.55 * math.sin(1.7 * q) + (0.5 if q % 2 else -0.4); f = W.unit(f * math.cos(yaw) + np.cross(up, f) * math.sin(yaw)); turtle(w, c, up, f, 186 - 3 * abs(q - 5), q)


def pond(w):
    L = [at(-900 + 46 * i, -560 - 9 * math.sin(0.3 * i) - 0.4 * i, 0) for i in range(40)]; L = [v for v in L if 600 < np.linalg.norm(v) < 1060 or (abs(v @ X) < 600)]; L = [v + Y * -60 for v in L]; tube_(w, [v for v in L if np.linalg.norm(v) < 1040], [(0, 96), (0.5, 116), (1, 88)], "log", 44, 20, lambda t, f, i, q: W.BLUE if (q + i // 5) % 6 == 0 else LOG, Y)
    for i in range(420):
        a = i * W.GOLDEN; r = 52 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -800, z); w.part = "pond"
        if np.linalg.norm(p) < 1098:
            w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (70, 13, 66), W.BLUE if int(math.hypot(x + 300, z - 200) / 60) % 4 == 0 else LOG)
    for i in range(12):                                                    # exactly the same, and it's empty
        v = at(360 + 34 * i, -650, 640 - 14 * i); w.part = "log2"
        if np.linalg.norm(v) < 1100:
            w.plate(v, Y, X, (84, 60, 30), W.BLUE if i in (0, 11) else LOG)


def build(w):
    tower(w)
    pond(w)
    B.first(w, "eye", "head", "neck", "shell", "leg", "under", "log", "log2", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "top": {"pos": at(420, 860, 900).tolist(), "target": at(120, 720, 0).tolist(), "fov": 84},
    "bottom": {"pos": at(-900, -260, 820).tolist(), "target": at(-680, -300, 0).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Apalone", "Mass"), ("Dragonfly", "Time"), ("Egret", "Charge"), ("Minnow", "Space"))]
HIVES = []
