"""A cormorant on the end of a raft with its wings open, and the core's the lantern.

It can count to seven. He's not to know that it can.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cormorantlamp"
SEED = 1675
NAME = "It Has Done Seven and It Is Not Doing Eight"
DESCRIPTION = "It's dark, and it's flat, it's like oil, and there's a raft. It's five bits of bamboo with the end turned up. There's a man stood on it in a hat, he's ninety, and there's a lamp on a stick, and there's the bird. The fish come up to see what the light is. And he bangs his foot and in it goes. And it comes up with one that big. And it's got a bit of grass tied round its neck, not tight, so it can have the little ones but the big ones stick. So he picks it up and he turns it over and he has the fish out. And he puts the bird back. And that's one. And it gets to seven. And it's sat there. And he bangs his foot, and it looks at him. He gives it a bit of a push. No. It's owed one. They've done tests, somebody's come from a university, it's every time, it's seven, they won't go in till they've had their eighth. He unties the grass. And it eats that one looking right at him."
SUBJECT = "cormorant fishing by lantern from a bamboo raft on the Li river, cormorants counting to seven"
PARTS = {"nucleus": "Oneatatime", "membrane": "Closeshave", "cytoplasm": ("Minnow", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living cormorant, and a man of ninety",
    "today": "the man in the hat",
    "needs": "the Li river, after dark, with hardly any wind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, RAFT, CORMORANT = W.TEAMS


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


def cormorant(w):
    P = curve([at(330, 330, 380), at(420, 480, 330), at(400, 640, 280), at(320, 740, 260)], 560, 900, 21); P = curve([at(620, 60, 330), at(610, 260, 330), at(560, 430, 330), at(500, 560, 330)], 600, 900, 21); tube_(w, P, [(0, 96), (0.4, 142), (1, 104)], "bird", 44, 34, lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 17 == 0 else CORMORANT, Z)
    N = curve([at(500, 570, 330), at(560, 720, 340), at(480, 840, 350), at(360, 850, 370)], 660, 1050, 20); tube_(w, N, [(0, 84), (0.3, 58), (1, 60)], "neck", 28, 15, lambda t, f, i, q: RAFT if 0.42 < t < 0.52 else W.BLUE if i % 7 == 6 else CORMORANT, Z)   # not tight, so it can have the little ones
    c = at(300, 850, 380); f = W.unit(at(-0.95, 0.10, 0.28)); s, u = hd(w, c, f, (84, 86, 104), 130, (30, 26, 30), lambda i, d: W.BLUE if i % 12 == 0 else CORMORANT); w.part = "beak"; w.rod([c + f * (92 + 22 * i) - u * (0 if i < 8 else 26) for i in range(9)], 48, 36, 22, lambda i, *_: W.BLUE if i % 4 == 0 else RAFT, taper=lambda t: 1.3 - 0.55 * t)
    w.part = "fish"; e = c + f * 230 - u * 20; rd(w, [e + s * 25 * k + u * 10 * math.sin(k) for k in range(-5, 6)], 74, 44, 25, lambda k, *_: W.BLUE if k % 3 == 0 else RIVER, normal=f, taper=lambda t: 0.4 + 0.9 * math.sin(math.pi * t))
    for m in (-1, 1):
        eye_(w, c + s * m * 68 + u * 22 + f * 30, W.unit(s * m + f * 0.4), u, 38, RAFT)
        for j in range(5):                                                 # with its wings open
            for i in range(9):
                t = i / 8; b = at(560 + m * (120 + 390 * t) * (1.0 if m > 0 else 1.05), 470 + 250 * math.sin(math.pi * (0.10 + 0.72 * t)), 300 - 130 * t); d = W.unit(at(m * (0.02 + 0.45 * t), -1, 0.05)); p = b + d * 74 * j * (0.8 + 0.35 * t); w.part = "wing"
                if 505 < np.linalg.norm(p) < 1110:
                    w.plate(p, W.unit(Z + X * m * 0.3), d, (50, 44, 68), W.BLUE if j == 1 or (j == 4 and i % 2) else CORMORANT)
        w.part = "foot"; rd(w, [at(610 + 60 * m, 10 - 40 * k, 360) for k in range(3)], 34, 34, 38, RAFT)
        for g in (-1, 0, 1):
            rd(w, [at(610 + 60 * m + 20 * g * k, -118, 370 + 26 * k) for k in range(1, 4)], 24, 20, 28, W.BLUE)


def raft(w):
    for q in range(6):                                                     # five bits of bamboo with the end turned up
        z = 150 + 82 * q; L = curve([at(-960, -120, z * 0.8), at(-760, -400, z), at(-400, -540, z), at(100, -560, z), at(500, -430, z), at(700, -190, z), at(790, -130, z)], 520, 1090, 30); w.part = "bamboo"; w.rod(list(L), 76, 66, 30, lambda i, *_: W.BLUE if i % 8 == 0 else RAFT, normal=Z)
    for x in (-600, -250, 150):
        w.part = "tie"; rd(w, [at(x, -480 if abs(x) < 400 else -440, 130 + 34 * k) for k in range(14)], 30, 26, 33, W.BLUE)
    b = at(-660, -330, 330); h, s = man_(w, b, 420, W.unit(at(0.75, 0.05, 0.66)), RIVER, CORMORANT, "man"); w.part = "hat"   # and there's a man stood on it in a hat
    for r, n in ((40, 7), (92, 14), (144, 22)):
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(h + Y * (150 - 0.62 * r) + o * r, W.unit(Y + o * 0.6), o, (math.tau * r / n * 0.88, 26, 50), W.BLUE if r == 92 and i % 2 else RAFT)
    w.part = "pole"; rd(w, [at(-860 + 12 * k, -480 + 60 * k, 470 - 6 * k) for k in range(19)], 26, 26, 58, W.BLUE)
    for a in range(0, 360, 45):                                            # and there's a lamp on a stick
        w.part = "lamp"; o = at(math.cos(math.radians(a)), 0, math.sin(math.radians(a)))
        for th in range(-60, 72, 6):
            p = (o * math.cos(math.radians(th)) + Y * math.sin(math.radians(th))) * 512; w.plate(p, W.unit(p), W.unit(np.cross(np.cross(o, Y), p)), (26, 24, 48), RAFT)
    for y, r in ((-455, 250), (470, 210)):
        for i in range(26):
            a = i / 26 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rim"; w.plate(o * r + Y * y, o, Y, (math.tau * r / 26 * 0.86, 40, 60), W.BLUE if i % 2 else RAFT)
    for i in range(680):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 680); x, z = r * math.cos(a), r * math.sin(a); v = math.sin(math.hypot(x - 620, z - 330) / 46); p = at(x, -680 + 14 * v, z); w.part = "river"
        if np.linalg.norm(p) < 1104:
            w.plate(p, Y, X, (62, 14, 62), W.BLUE if v > 0.86 else RIVER)
    for q, (x, z, H) in enumerate(((880, -420, 760), (560, -760, 980), (-300, -900, 900), (-820, -520, 700))):
        for j in range(12):
            t = j / 11; r = 190 * math.sqrt(max(0.03, 1 - t ** 2.2)); n = max(5, int(math.tau * r / 92))
            for i in range(n):
                a = i / n * math.tau + j; o = at(math.cos(a), 0, math.sin(a)); p = at(x * 0.9, -640 + H * t, z * 0.9) + o * r; w.part = "hill"
                if 600 < np.linalg.norm(p) < 1104:
                    w.plate(p, W.unit(o + Y * 0.3), Y, (82, 12, H / 11 * 0.9), W.BLUE if (i + 2 * j) % 9 == 0 else RIVER)


def build(w):
    cormorant(w)
    raft(w)
    B.first(w, "eye", "fish", "beak", "head", "foot", "neck", "bird", "wing", "manface", "hat", "man", "pole", "rim", "lamp", "tie", "bamboo", "hill", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 900, 1180).tolist(), "target": at(400, 600, 330).tolist(), "fov": 82},
    "man": {"pos": at(-520, 160, 1200).tolist(), "target": at(-560, -160, 300).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Moth", "Time"), ("Crayfish", "Charge"), ("Egret", "Space"))]
HIVES = []
