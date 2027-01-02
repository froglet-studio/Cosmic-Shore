"""An eagle coming down on the core with both feet, and the core's got four little propellers on it.

It was taking some nice pictures of the coast. It took one of a foot.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "eagledrone"
SEED = 1703
NAME = "She Would Like to See Its Licence"
DESCRIPTION = "There's a man with a drone, it's from the council, it's doing the shoreline. It's got a camera on and it costs nine hundred dollars. And it's going along, bzzzz, and it's going ever so well. And there's an eagle in a tree. And she's thinking, whose is that. It's going up and down on her beach. It's not said anything. And she's got up. And he's looking at the picture on his little screen, and it's sea, and it's sea, and it's sea, and it's a very big foot. And then it's the sky. And then it's the bottom of a lake. And they've had to fill a form in. And it says, damage to equipment, how. And he's put, eagle. And they've sent it back, and he's put it again. And there's a lady rang him up from the eagles, and she was laughing. She said, she could have been annoyed, or she could have been hungry, or she might just not have liked the noise. He never got it back. She's still got one of the propellers."
SUBJECT = "A bald eagle seizing a quadcopter drone out of the air with its talons over a lake, propellers and operator below"
PARTS = {"nucleus": "Gears", "membrane": "Geese", "cytoplasm": ("Feather", "propeller"), "sky": "Hewentthatway"}
ORIGIN = {
    "maker": "a living bald eagle, and a drone from the council",
    "today": "a man filling a form in",
    "needs": "the shore of Lake Michigan, in July",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAKE, DRONE, EAGLE = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def eagle(w):
    P = curve([at(-30, 860, -260), at(-20, 730, -60), at(10, 680, 130)], 560, 1020, 21); tube_(w, P, [(0, 100), (0.5, 146), (1, 118)], "eagle", 38, 24, lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 13 == 0 else EAGLE, X)
    c = at(50, 740, 290); f = W.unit(at(0.46, -0.30, 0.84)); s, u = hd(w, c, f, (128, 120, 136), 220, (33, 26, 33), lambda i, d: W.BLUE if i % 3 == 0 else DRONE); w.part = "beak"; rd(w, [c + f * (134 + 20 * k) - u * (2 + 5.5 * k * k) for k in range(6)], 74, 62, 25, lambda k, *_: W.BLUE if k == 0 else EAGLE, taper=lambda t: 1.15 - 0.65 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 98 + u * 32 + f * 66, W.unit(s * m + f * 0.8), u, 46, LAKE); w.part = "brow"; rd(w, [c + s * m * (84 + 13 * k) + u * (80 - 2 * k) + f * (100 - 20 * k) for k in range(4)], 34, 28, 22, DRONE)
        for q in range(12):                                                # and she's got up
            a = math.radians(44 - 7.0 * q); b = at(m * (150 + 4 * q), 770 - 17 * q, 60 - 9 * q); o = W.unit(at(m * math.cos(a), math.sin(a), 0.05)); n = 31 - abs(q - 7); w.part = "wing"
            rd(w, [b + o * (28 + 29 * k) for k in range(n) if np.linalg.norm(b + o * (28 + 29 * k)) < 1104], 50, 24, 29, lambda k, *_: W.BLUE if k % 6 == 5 else EAGLE, normal=Z, taper=lambda t: 0.85 + 0.45 * t)
        L = curve([at(100 * m, 680, 160), at(180 * m, 560, 270), at(170 * m, 470, 330)], 520, 900, 21); w.part = "leg"; w.rod(list(L), 78, 70, 21, lambda k, *_: W.BLUE if k % 5 == 4 else EAGLE, taper=lambda t: 1.25 - 0.5 * t)
        for g in range(4):                                                 # it's a very big foot
            h = math.radians(-150 + 40 * g + 20 * m); w.part = "talon"; T = [hold(at(170 * m, 440, 340) + at(math.cos(h) * 27 * k, -30 * k + 1.0 * k * k, -math.sin(h) * 21 * k), 512, 1000) for k in range(6)]; rd(w, T, 42, 40, 25, lambda k, *_: LAKE if k > 3 else EAGLE, taper=lambda t: 1.15 - 0.6 * t)


def drone(w):
    for g in range(4):
        a = math.radians(45 + 90 * g); d = at(math.cos(a), -0.10, math.sin(a)); w.part = "boom"; rd(w, [d * (506 + 30 * k) - Y * 40 for k in range(12)], 62, 48, 30, lambda k, *_: W.BLUE if k % 4 == 3 else DRONE); c = d * 880 - Y * 10; w.part = "motor"; ball(w, c, (X, Y, Z), (52, 58, 52), 34, (30, 28, 30), lambda i, e: W.BLUE if i % 5 == 0 else DRONE)
        for i in range(30):
            t = i / 30 * math.tau; o = at(math.cos(t), 0, math.sin(t)); p = c + o * 186 + Y * 70; w.part = "guard"
            if 500 < np.linalg.norm(p) < 1112:
                w.plate(p, o, Y, (35, 26, 34), W.BLUE if i % 5 == 0 else DRONE)
        for v in range(2):
            t = 0.7 * g + math.pi * v; o = at(math.cos(t), 0, math.sin(t)); w.part = "prop"; rd(w, [c + Y * 80 + o * (30 + 26 * k) for k in range(5)], 48, 24, 26, lambda k, *_: W.BLUE if k == 4 else DRONE, normal=W.unit(Y + np.cross(Y, o) * 0.35))
    for m in (-1, 1):
        w.part = "skid"; rd(w, [at(260 * m, -540, -330 + 30 * k) for k in range(23)], 38, 38, 30, lambda k, *_: W.BLUE if k % 6 == 0 else DRONE)


def lake(w):
    for i in range(760):
        a = i * W.GOLDEN; r = 900 * math.sqrt((i + 0.5) / 760); x, z = r * math.cos(a), r * math.sin(a); v = math.sin(x / 66 + 1.2 * math.sin(z / 150)); p = at(x, -790 + 26 * v, z); w.part = "lake"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y - X * 0.38 * math.cos(x / 66)), X, (56, 14, 56), W.BLUE if v > 0.82 else LAKE)
    man_(w, at(700, -690, 380), 260, W.unit(at(-0.5, 0.9, 0.1)), DRONE, EAGLE, "man")


def build(w):
    eagle(w)
    drone(w)
    lake(w)
    B.first(w, "eye", "beak", "brow", "talon", "head", "leg", "eagle", "wing", "motor", "prop", "guard", "boom", "skid", "manface", "man", "lake")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 740, 1160).tolist(), "target": at(80, 640, 220).tolist(), "fov": 78},
    "prop": {"pos": at(-860, 160, 1060).tolist(), "target": at(-360, 20, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Tern", "Charge"), ("Kestrel", "Space"))]
HIVES = []
