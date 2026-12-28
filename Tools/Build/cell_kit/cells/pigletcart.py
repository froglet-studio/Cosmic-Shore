"""A piglet with a set of wheels where its back legs should go, and the core's the wheel.

It doesn't know there's any other way to do it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigletcart"
SEED = 1648
NAME = "It Does Not Know There Is Another Way"
DESCRIPTION = "There were eleven, and there was one at the end who couldn't get his back legs to do it. So the lady had brought him in to the vet's in a shoe box. And you know what for. And the vet's had him out on the table, and he's looked up at him, and he's grunted. And the vet said, leave him with me. He went home. He'd a boy, and the boy'd got a box of that stuff, it's all rods and wheels and it goes together. And he sat up. He'd got his glasses on the end of his nose. It took him till two. And he's put him in it. There's a strap. And the piglet stood there, and he had a think, and he did one foot, and the back came too. Well. He went right round the kitchen. He went under the table, he went out of the door, he went twice round the garden with his ears flat and the wheels off the ground. He had to have a bigger one by June. He couldn't stop. They did a thing about brakes."
SUBJECT = "A living piglet born with lame back legs running in a home made wheelchair cart."
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Motorworks", "cytoplasm": ("Zipalong", "even"), "sky": "Notoverinthestalls"}
ORIGIN = {
    "maker": "a living piglet, and a box of bits",
    "today": "a man with his glasses on the end of his nose",
    "needs": "a kitchen in Florida, at two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
KITCHEN, WHEEL, PIGLET = W.TEAMS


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


def piglet(w):
    P = curve([at(640, 560, 140), at(420, 740, 150), at(100, 800, 160), at(-240, 750, 190), at(-560, 590, 250)], 690, 860, 21); tube_(w, P, [(0, 110), (0.25, 200), (0.65, 212), (1, 170)], "piglet", 44, 16, lambda t, f, i, q: WHEEL if 0.20 < t < 0.27 or 0.66 < t < 0.72 else W.BLUE if i % 9 == 8 else PIGLET, Z)
    c = at(-740, 420, 380); f = W.unit(at(-0.52, -0.16, 0.84)); s, u = hd(w, c, f, (168, 156, 160), 330, (38, 16, 38), lambda i, d: W.BLUE if i % 14 == 0 else PIGLET); w.part = "snout"; w.rod([hold(c + f * (150 + 21 * i) - u * (24 + i), 500, 1135) for i in range(4)], 112, 96, 21, lambda i, *_: W.BLUE if i == 1 else PIGLET, normal=u); n = hold(c + f * 236 - u * 28, 500, 1130)
    for i in range(14):
        a = i / 14 * math.tau; w.part = "nose"; w.plate(n + s * 50 * math.cos(a) + u * 42 * math.sin(a), f, s * math.cos(a) + u * math.sin(a), (22, 26, 26), PIGLET)
    for m in (-1, 1):
        w.part = "nose"; w.plate(n + s * m * 18 + f * 6, f, u, (20, 20, 34), WHEEL); eye_(w, c + s * m * 92 + u * 34 + f * 118, W.unit(f + s * m * 0.7), u, 48, WHEEL)
        for i in range(6):                                                 # with his ears flat
            for j in range(-2, 3):
                kk = 1 - i / 6.5
                if abs(j) <= 2.6 * kk:
                    p = c + s * m * (110 + 24 * i) + u * (120 + 26 * i - 6.5 * i * i * 0.9) - f * (30 - 12 * i) + W.unit(np.cross(s, u)) * 34 * j; w.part = "ear"
                    if 490 < np.linalg.norm(p) < 1118:
                        w.plate(p, W.unit(u * 1.0 + s * m * 0.5), f, (30, 20, 38), W.BLUE if abs(j) == 0 and i < 4 else PIGLET)
        L = curve([at(-600, 380, 160 + 130 * m), at(-700 - 60 * m, 130, 200 + 120 * m), at(-660 - 110 * m, -130, 210 + 120 * m), at(-640 - 150 * m, -350, 220 + 120 * m)], 560, 1000, 24); w.part = "leg"; w.rod(list(L), 116, 104, 24, lambda i, *_: WHEEL if i > len(L) - 4 else W.BLUE if i % 6 == 5 else PIGLET, taper=lambda t: 1.2 - 0.45 * t)
        w.part = "hind"; rd(w, [at(560 + 30 * i, 420 - 40 * i, 200 + 90 * m) for i in range(5)], 80, 74, 42, lambda i, *_: WHEEL if i == 4 else PIGLET, taper=lambda t: 1.2 - 0.6 * t)
    T = [at(700, 640, 140) + at(34 * i, 0, 0) + at(0, 52 * math.cos(0.9 * i), 52 * math.sin(0.9 * i)) for i in range(11)]; w.part = "tail"; rd(w, T, 28, 28, 42, lambda i, *_: W.BLUE if i % 4 == 3 else PIGLET)


def cart(w):
    for z, r0 in ((250, 520), (-190, 520)):                                # it's all rods and wheels
        for r, k, C in ((r0 + 70, 56, WHEEL), (r0 + 16, 34, W.BLUE)):
            n = int(math.tau * r / 58)
            for i in range(n):
                a = i / n * math.tau; w.part = "tyre" if r > r0 + 40 else "rim"; w.plate(ring(a, r, z), ring(a, 1), Z, (math.tau * r / n * 0.84, 40, 74 if r > r0 + 40 else 40), C if i % 4 else W.BLUE)
    for i in range(9):
        a = i / 9 * math.tau; w.part = "rod"; rd(w, [ring(a, 500, -190 + 44 * k) for k in range(11)], 24, 24, 42, KITCHEN if i % 2 else WHEEL)
    for m in (-1, 1):                                                      # and there's a strap
        w.part = "frame"; V = curve([ring(math.radians(20), 640, 60 + 260 * m), at(640, 520, 60 + 250 * m), at(360, 660, 60 + 260 * m), at(-60, 700, 60 + 270 * m), at(-420, 540, 60 + 260 * m)], 620, 960, 40); w.rod(list(V), 40, 28, 40, lambda i, *_: W.BLUE if i % 2 else KITCHEN, normal=Z)


def kitchen(w):
    for i in range(-13, 14):
        for j in range(-9, 13):
            p = at(78 * i, -640 - 0.00005 * (78 * i) ** 2, 78 * j); w.part = "floor"
            if 490 < np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (73, 16, 73), W.BLUE if (i + j) % 2 else KITCHEN)
    for mx in (-1, 1):                                                     # he went under the table
        for mz in (-1, 1):
            w.part = "tableleg"; rd(w, [at(780 * mx, -610 + 60 * k, -300 + 160 * mz) for k in range(6)], 52, 52, 58, KITCHEN)
    b = at(520, -620, 560); h, s = man_(w, b, 210, W.unit(at(-0.6, 0.5, 0.4)), KITCHEN, PIGLET, "man"); w.part = "glasses"
    c = at(-300, -590, 700)
    for q in range(14):                                                    # and a box of bits
        p = c + at(80 * math.cos(2.4 * q) * math.sqrt(q / 3), 10, 80 * math.sin(2.4 * q) * math.sqrt(q / 3)); w.part = "bit"
        if np.linalg.norm(p) < 1090:
            w.plate(p, W.unit(Y + ring(q, 0.3)), at(math.cos(3 * q), 0, math.sin(3 * q)), (26, 22, 90 if q % 3 else 30), WHEEL if q % 2 else W.BLUE)


def build(w):
    piglet(w)
    cart(w)
    kitchen(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "leg", "hind", "tail", "piglet", "tyre", "rim", "rod", "frame", "manface", "man", "bit", "tableleg", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 460, 1240).tolist(), "target": at(-640, 380, 300).tolist(), "fov": 78},
    "man": {"pos": at(420, -280, 1160).tolist(), "target": at(420, -520, 460).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Hedgehog", "Time"), ("Bee", "Charge"), ("Butterfly", "Space"))]
HIVES = []
