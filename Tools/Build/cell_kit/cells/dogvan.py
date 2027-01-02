"""Looking down on a van going round and round backwards, with a dog driving it, and the core's in the middle where the grass is.

He's indicating. He's been indicating for an hour.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogvan"
SEED = 1702
NAME = "He Has Not Hit Anything He Did Not Mean To"
DESCRIPTION = "It's a dead end street in Florida, and somebody's got out of their car for a minute. They've left it running, because of the dog, because it's hot. And the dog's leaned on something. And it's gone into reverse. And it's got the wheel right over, so it's going round. It's not going fast. It's going about as fast as you'd walk. And it's going round, and round, and he's sat up at the wheel, he's a black one, he's got his arm out. And they've come out of their houses. And they've rung the police, and the police have come, and they've stood there. What do you do. You can't wave him down. And it's had a letterbox, and it's had a bin, and the bin's gone round with it for a bit. It was an hour. And then he's got it up against a kerb and it's stopped. And he's got out. He's jumped out, wagging. And the policeman said, he's a better driver than some I've stopped this week."
SUBJECT = "A black labrador dog at the wheel of a van reversing round and round in circles in a cul-de-sac, neighbours watching"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Roots", "cytoplasm": ("Paw", "even"), "sky": "Weleftonmonday"}
ORIGIN = {
    "maker": "a living dog, and a car with the engine left on",
    "today": "the policeman",
    "needs": "a cul de sac in Florida, on a Thursday morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LAWN, VAN, DOG = W.TEAMS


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


def van(w):                                                                # he's a black one, and it's a white one, side on
    for i in range(-10, 11):
        for j in range(8):
            x, y = 50 * i, 590 + 46 * j; cab = i >= 4
            if (i > 7 and j > 3) or (5 <= i <= 7 and j > 3 + 7 - i + 3) or (i in (4, 5, 6) and 3 < j < 7) or (j == 0 and abs(abs(x) - 300) < 120):
                continue
            w.part = "van"; w.plate(at(x, y, 260), Z, X, (43, 22, 47), W.BLUE if j == 2 or i == 3 or i == -10 else VAN)
        for k in range(5):
            top = 590 + 46 * (3 if i > 7 else 7) + 30; p = at(50 * i, top, 215 - 56 * k); w.part = "roof"; w.plate(p, Y, X, (52, 14, 47), W.BLUE if k == 4 else VAN) if np.linalg.norm(p) < 1106 else None
    for m in (-1, 1):
        for r, n, C in ((92, 17, LAWN), (50, 9, W.BLUE), (12, 3, LAWN)):
            for i in range(n):
                a = i / n * math.tau; w.part = "wheel"; w.plate(at(300 * m, 575, 300) + ring(a, r), Z, ring(a, 1), (math.tau * r / n * 0.86, 40, 36), C)
    w.part = "lamp"; ball(w, at(540, 660, 230), (X, Y, Z), (34, 34, 34), 14, (26, 26, 26), lambda i, d: W.BLUE)


def dog(w):                                                                # he's sat up at the wheel, he's a black one
    c = at(300, 830, 400); f = W.unit(at(0.50, -0.12, 0.85)); s, u = hd(w, c, f, (124, 116, 126), 230, (33, 52, 33), lambda i, d: W.BLUE if i % 17 == 0 else DOG); w.part = "snout"; w.rod([hold(c + f * (112 + 20 * k) - u * 30, 500, 1116) for k in range(5)], 88, 76, 20, lambda k, *_: LAWN if k == 4 else W.BLUE if k == 2 else DOG, taper=lambda t: 1.1 - 0.35 * t)
    w.part = "tongue"; rd(w, [c + f * (190 - 2 * k) - u * (92 + 22 * k) + s * 10 for k in range(4)], 50, 26, 22, VAN, normal=f)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 42 + f * 92, W.unit(f + s * m * 0.5), u, 44, LAWN); w.part = "ear"; rd(w, [c + s * m * (104 + 16 * k) + u * (72 - 5 * k * k) for k in range(7)], 66, 60, 24, lambda k, *_: W.BLUE if k == 6 else DOG, normal=f, taper=lambda t: 1.0 + 0.2 * math.sin(3 * t))
    w.part = "paw"; rd(w, list(curve([at(200, 770, 350), at(130, 690, 400), at(30, 640, 390)], 500, 1110, 22)), 60, 54, 22, lambda k, *_: W.BLUE if k % 5 == 4 else DOG)       # he's got his arm out


def street(w):
    for r0, C in ((585, VAN), (905, VAN)):                                 # it's going round, and round
        for k in range(-1, 2):
            n = int(math.tau * r0 / 56)
            for i in range(n):
                a = i / n * math.tau; p = ring(a, r0 + 30 * k, 0); w.part = "track"
                if (i + k) % 3 and np.linalg.norm(p) < 1104:
                    w.plate(p, Z, ring(a + 1.57 + 0.5 * k, 1), (26, 8, 48), W.BLUE if i % 9 == 0 else C)
    for i in range(760):
        a = i * W.GOLDEN; r = 1050 * math.sqrt((i + 0.5) / 760); p = ring(a, r, -90 - 0.0001 * r * r); w.part = "lawn"
        if 500 < np.linalg.norm(p) < 1104:
            w.plate(p, Z, ring(1.3 * i, 1), (60, 5, 60), W.BLUE if i % 9 == 0 else DOG if 660 < r < 840 and i % 5 == 0 else LAWN)
    for q, g in enumerate((205, 236, 262, 300, 338, 20)):
        b = ring(math.radians(g), 1000, 0); man_(w, b * 0.96, 230, W.unit(ring(math.radians(g), -0.5) + Z * 0.8), VAN if q == 2 else LAWN, DOG, "man")
    b = ring(math.radians(180), 760, 70); w.part = "bin"                   # the bin's gone round with it for a bit
    for j in range(6):
        for i in range(14):
            a = i / 14 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(b + Y * 40 * (j - 3) + o * (70 + 4 * j), o, Y, (29, 12, 37), W.BLUE if j in (0, 5) else VAN)


def build(w):
    dog(w)
    van(w)
    street(w)
    B.first(w, "eye", "tongue", "snout", "ear", "head", "paw", "lamp", "wheel", "van", "roof", "bin", "track", "manface", "man", "lawn")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "dog": {"pos": at(520, 780, 1120).tolist(), "target": at(200, 680, 260).tolist(), "fov": 80},
    "street": {"pos": at(760, -520, 820).tolist(), "target": at(200, -200, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Hare", "Space"))]
HIVES = []
