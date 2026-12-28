"""A bear in a hot tub with both arms along the edge, and the core's in there with it.

It had a look at the buttons first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearhottub"
SEED = 1710
NAME = "It Has Put the Bubbles On"
DESCRIPTION = "They've got one of those hot tubs. It's on the decking. They'd been in, and they'd had a drink, and they'd gone in to see to the potatoes. And he's looked out. He's said, did you leave the bubbles on. And there's a bear in it. It's got in up to here. It's got its arms along the back like it's paid. And it's got its feet up at the other end, you could see all its toes. And it's had her drink, it had the lot, it had the bit of fruit. And they've stood there at the window in their towels. You don't like to say anything. And it's laid its head back. It's shut its eyes. It was in there for an hour and ten minutes. And it's got out, and it's had a shake, and it's gone off up the garden ever so slowly. And they went to look. And it had put the lid on. It hadn't put it on straight."
SUBJECT = "A black bear sitting in a hot tub, a jacuzzi on a deck, arms along the rim and feet up, bubbles and steam"
PARTS = {"nucleus": "Shutthatdoor", "membrane": "Heisnothim", "cytoplasm": ("Bubbles", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living black bear, and a tub that somebody left warm",
    "today": "two people in towels",
    "needs": "a deck in the hills, just before tea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUB, FOAM, BEAR = W.TEAMS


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


def bear(w):
    c = at(0, 730, 40); f = W.unit(at(0.10, 0.10, 0.98)); s, u = hd(w, c, f, (190, 172, 160), 330, (34, 28, 34), lambda i, d: W.BLUE if i % 19 == 0 else BEAR); w.part = "muzzle"; ball(w, c + f * 156 - u * 46, (s, u, f), (92, 74, 86), 80, (32, 30, 32), lambda i, d: FOAM); w.part = "nose"; ball(w, c + f * 262 - u * 20, (s, u, f), (44, 34, 28), 20, (24, 24, 22), lambda i, d: TUB)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 40 + f * 140, W.unit(f + s * m * 0.2), u, 46, TUB); w.part = "ear"; e = c + s * m * 150 + u * 158
        for r, n, k, C in ((58, 11, 40, BEAR), (22, 5, 32, FOAM)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.plate(e + o * r, f, o, (math.tau * r / n * 0.86, 44, k), C)
        A = curve([at(210 * m, 560, -60), at(460 * m, 380, -60), at(690 * m, 60, 40), at(770 * m, -190, 300)], 540, 950, 22); tube_(w, A, [(0, 116), (0.6, 92), (1, 80)], "arm", 40, 22, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BEAR, Z)
        for g in range(4):
            w.part = "claw"; rd(w, [at((800 - 6 * k) * m, -205 - 20 * k, 325 + 34 * g) for k in range(4)], 26, 28, 20, FOAM)
        F0 = at(230 * m, -250, 700); w.part = "sole"                       # it's got its feet up at the other end
        for r, n, k, C in ((92, 16, 40, BEAR), (52, 9, 38, FOAM), (14, 3, 30, FOAM)):
            for i in range(n):
                a = i / n * math.tau; w.plate(F0 + X * math.cos(a) * r + Y * math.sin(a) * r * 1.2, Z, X * math.cos(a) + Y * math.sin(a), (math.tau * r / n * 0.86, 40, k), C)
        for g in range(5):
            w.part = "toe"; ball(w, F0 + at(-76 + 38 * g, 142 - 9 * (g - 2) ** 2, 14), (X, Y, Z), (19, 24, 20), 9, (22, 24, 22), lambda i, d: BEAR if i % 2 else FOAM)
    P = curve([at(0, 600, -110), at(0, 420, -330), at(0, 40, -560), at(0, -260, -600)], 520, 800, 22); tube_(w, P, [(0, 170), (1, 270)], "bear", 46, 20, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BEAR, X)


def tub(w):                                                                # it had a look at the buttons first
    for j in range(8):
        r = 800 - 5 * j; n = 78; w.part = "rim" if j == 0 else "stave"
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), -275 - 58 * j, r * math.sin(a))
            if np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(at(math.cos(a), 0, math.sin(a))), Y, (math.tau * r / n * 0.88, 12 if j else 40, 52), W.BLUE if j in (2, 6) or i % 13 == 0 else TUB)
    for i in range(330):
        a = i * W.GOLDEN; r = 440 + 300 * math.sqrt((i + 0.5) / 330); p = at(r * math.cos(a), -330 + 16 * math.sin(3 * a + r / 50), r * math.sin(a)); w.part = "foam"
        if np.linalg.norm(p) > 500:
            w.plate(p, W.unit(Y + X * 0.2 * math.sin(i)), X, (50, 32, 50), W.BLUE if i % 6 == 0 else FOAM)
    for i in range(-11, 12):
        for j in range(9):
            p = at(84 * i, -770, -640 + 150 * j); w.part = "deck"
            if 500 < np.linalg.norm(p) < 1104:
                w.plate(p, Y, Z, (78, 9, 142), W.BLUE if (i + 2 * j) % 9 == 0 else TUB)
    for q in range(6):
        a = 0.6 + q * 1.047; b = at(690 * math.cos(a), -230, 690 * math.sin(a)); w.part = "steam"
        if abs(b @ Z) < 560:
            rd(w, [b + at(46 * math.sin(0.5 * k + q), 30 * k, 0) for k in range(9)], 34, 26, 28, lambda k, *_: W.BLUE if k % 3 == 2 else FOAM, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
    for x in (-640, -500):                                                 # they've stood there at the window in their towels
        man_(w, at(x, -700, 660) * 0.98, 250, W.unit(at(0.5, 0.6, -0.5)), FOAM, BEAR, "man")


def build(w):
    bear(w)
    tub(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "claw", "toe", "sole", "arm", "bear", "rim", "stave", "manface", "man", "foam", "steam", "deck")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(330, 820, 1140).tolist(), "target": at(0, 620, 120).tolist(), "fov": 82},
    "toes": {"pos": at(-420, -60, 1200).tolist(), "target": at(-40, -120, 420).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
