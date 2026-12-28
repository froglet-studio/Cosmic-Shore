"""A bear cub on a swing with the core in its lap, holding on to both the chains.

Its brother's next. It's not getting off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearswing"
SEED = 1659
NAME = "It Is Supposed to Be His Brother's Turn"
DESCRIPTION = "There's a school, it's in the hills, it's a Saturday so there's nobody there. And there's three of them come out of the trees. And the mother's sat down by the fence, she's had enough, she's got her back against it. And they've had a look at the slide. One of them's gone up the steps, and he's sat at the top, and he's looked down it, and he's come back down the steps. And the other one's got on the swing. He got on it the wrong way round to start with. And he's got it now, he's got his bottom on it and he's got hold of the chains, and it goes. It only goes a bit. And he's got such a look on his face. And his brother's waiting. He's sat there, he's got his paws in his lap. He's given it a minute. And he's come round the back, and he gave him a push. I don't know if he meant to be nice. The caretaker had come to do the boiler. He sat in his van. He said he'd had the kids in that playground nine years and they'd never once taken turns."
SUBJECT = "A living black bear cub sitting on a playground swing holding the chains."
PARTS = {"nucleus": "Buzzhesaid", "membrane": "Heisnothim", "cytoplasm": ("Leaf", "ladder"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living black bear cub, and a Saturday",
    "today": "a caretaker in his van",
    "needs": "the infants' playground, on a Saturday morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLAYGROUND, CHAIN, BEAR = W.TEAMS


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


def cub(w):
    c = at(0, 700, 240); f = W.unit(at(0.14, -0.10, 0.98)); s, u = hd(w, c, f, (206, 188, 176), 380, (40, 18, 40), lambda i, d: W.BLUE if i % 15 == 0 else BEAR); w.part = "muzzle"; w.rod([c + f * (164 + 23 * i) - u * (46 + 2 * i) for i in range(5)], 122, 98, 23, W.BLUE, normal=u, taper=lambda t: 1.1 - 0.28 * t); w.part = "nose"; w.plate(c + f * 284 - u * 34, f, s, (78, 24, 46), CHAIN); w.part = "smile"; rd(w, [c + s * 21 * k - u * (128 - 5 * k * k) + f * 172 for k in range(-3, 4)], 20, 22, 20, CHAIN)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 40 + f * 156, W.unit(f + s * m * 0.35), u, 50, CHAIN)
        for i in range(8):
            a = math.radians(-20 + 27 * i); o = s * m * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(hold(c + s * m * 164 + u * 156 + o * 58, 500, 1120), f, o, (30, 32, 56), W.BLUE if i % 3 == 1 else BEAR)
        A = curve([at(m * 230, 560, 120), at(m * 420, 420, 190), at(m * 590, 440, 220), at(m * 660, 640, 200)], 560, 960, 21); tube_(w, A, [(0, 116), (0.4, 104), (1, 80)], "arm", 36, 17, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)
        for g in range(4):                                                 # he's got hold of the chains
            w.part = "claw"; rd(w, [A[-1] + at(m * (40 - 9 * k), 34 * g - 40, 66 + 10 * k) for k in range(3)], 20, 22, 22, W.BLUE)
        S = curve([at(m * 260, 540, 60), at(m * 520, 300, 40), at(m * 600, 0, 40), at(m * 530, -330, 70), at(m * 330, -500, 120)], 560, 720, 23); tube_(w, S, [(0, 96), (0.4, 116), (0.8, 170), (1, 170)], "bear", 40, 16, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else BEAR, Z)
        L = curve([at(m * 330, -500, 230), at(m * 350, -520, 420), at(m * 380, -500, 600)], 560, 860, 22); tube_(w, L, [(0, 130), (0.6, 108), (1, 96)], "leg", 38, 17, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BEAR, Y); e = L[-1] + Z * 46
        for r, n, k, C in ((92, 15, 30, BEAR), (48, 7, 52, CHAIN)):        # and that's the soles of his feet
            for i in range(n):
                a = i / n * math.tau; w.part = "sole"; w.plate(e + ring(a, r) + Y * 6, Z, ring(a, 1), (math.tau * r / n * 0.84, 44, k), C)
        for g in range(-2, 3):
            w.part = "toe"; w.plate(e + ring(math.radians(90 + 30 * g), 134), Z, ring(math.radians(90 + 30 * g), 1), (34, 24, 28), CHAIN if g % 2 else W.BLUE)


def yard(w):
    for m in (-1, 1):
        for k in range(24):                                                # the chains
            y = 940 - 66 * k; x = 720; p = at(m * x, y, 200); w.part = "chain"
            if 490 < np.linalg.norm(p) < 1108 and y > -680:
                for g in (-1, 1):
                    q = p + (X if k % 2 else Z) * 19 * g; w.plate(q, Z if k % 2 else X, Y, (17, 24, 72), W.BLUE if k % 4 == 0 else CHAIN)
        for d in (-1, 1):
            w.part = "post"; rd(w, [at(m * (880 + 6 * k), 640 - 100 * k, -120 + d * (40 + 34 * k)) for k in range(14)], 62, 62, 94, lambda k, *_: W.BLUE if k % 4 == 3 else PLAYGROUND)
    for i in range(-12, 13):
        p = at(80 * i, 960 - 0.0002 * (80 * i) ** 2, 120); w.part = "beam"
        if np.linalg.norm(p) < 1100:
            w.rod([p + X * 37 * g for g in (-1, 0, 1)], 60, 60, 37, W.BLUE if i % 4 == 0 else CHAIN)
    for i in range(-9, 10):                                                # he's got his bottom on it
        for j in range(3):
            w.part = "seat"; w.plate(at(78 * i, -690 + 0.00016 * (78 * i) ** 2, 40 + 90 * j), Y, X, (73, 74, 84), W.BLUE if i % 4 == 0 else CHAIN)
    for i in range(480):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 480); p = at(r * math.cos(a), -860 + 14 * math.sin(3 * i) + 0.00006 * r * r, r * math.sin(a) + 60); w.part = "bark"
        if np.linalg.norm(p) < 1106:
            w.plate(p, W.unit(Y + ring(2.7 * i, 0.4)), ring(1.7 * i, 1), (34, 14, 62), W.BLUE if i % 6 == 0 else PLAYGROUND)
    b = at(-780, -480, 330); h = b + Y * 150; f = W.unit(at(0.7, 0.3, 0.6)); ball(w, b, (X, Y, Z), (112, 128, 104), 130, (34, 18, 34), lambda i, d: W.BLUE if i % 9 == 0 else BEAR); s, u = hd(w, h, f, (82, 78, 78), 100, (28, 16, 28), lambda i, d: BEAR, "brother"); w.part = "nose"; rd(w, [h + f * (74 + 18 * i) - u * 16 for i in range(3)], 52, 42, 18, lambda i, *_: CHAIN if i == 2 else W.BLUE)
    for m in (-1, 1):
        eye_(w, h + s * m * 40 + u * 18 + f * 68, f, u, 28, CHAIN); w.part = "ear"; w.plate(h + s * m * 66 + u * 78, f, u, (44, 24, 48), BEAR)


def build(w):
    cub(w)
    yard(w)
    B.first(w, "nose", "smile", "eye", "claw", "toe", "sole", "muzzle", "ear", "head", "brother", "chain", "arm", "leg", "bear", "seat", "beam", "post", "bark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 740, 1240).tolist(), "target": at(0, 620, 200).tolist(), "fov": 82},
    "brother": {"pos": at(-700, -300, 1140).tolist(), "target": at(-720, -420, 260).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Moth", "Space"))]
HIVES = []
