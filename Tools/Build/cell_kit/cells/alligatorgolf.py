"""Looking down on a golf green with the core for the hole, and an alligator lying right round it.

It's not after anything. It'd like to see them putt.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "alligatorgolf"
SEED = 1842
NAME = "They Have Let Him Play Through"
DESCRIPTION = "There's a golf course in Florida and there's an alligator on it. He's fifteen foot. He comes out of the water at the third and he walks over to the water at the fourth, and it takes him a while. And there's people stood there with their trolleys. And he's looked at them. And they've said, after you. And he's been doing it for years, they've got him on the towels. And there's a rule, there's a proper rule for it, if your ball goes next to him you can have another one. You don't have to go and get it. And there's a man there and he'd got a really good lie, he was that far off the hole, and the alligator's come and had a lie down. And he's rung his wife. And he waited till it was dark. And it got up in the end, and it went off in the pond, and it had gone in. He'd nudged it. He's got it down as a two."
SUBJECT = "alligator lying on a golf course in Florida, curled round the hole on the green while golfers wait"
PARTS = {"nucleus": "Thatsafoul", "membrane": "Onetoomanyinthelegs", "cytoplasm": ("Leaf", "shell"), "sky": "Itisagoodslide"}
ORIGIN = {
    "maker": "a living alligator who'd like to see them putt",
    "today": "a man who has rung his wife",
    "needs": "a golf course in Florida, at the third",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, GOLF, GATOR = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def ring_(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def gator(w):
    A = np.linspace(math.radians(-20), math.radians(232), 90); P = W.resample(np.array([ring_(a, 730 + 34 * math.sin(3 * a), -40) for a in A]), 22); n = len(P)
    tube_(w, P, [(0, 14), (0.25, 60), (0.48, 116), (0.62, 146), (0.82, 128), (0.93, 88), (1, 92)], "body", 42, 14, lambda t, a, i, q: W.BLUE if i % 6 == 0 else GATOR, Z)
    for i in range(6, n - 6, 2):                                           # he's got ridges all the way down
        t = i / (n - 1); R = np.interp(t, (0, 0.25, 0.48, 0.62, 0.82, 0.93, 1), (14, 60, 116, 146, 128, 88, 92)); d = W.unit(P[i + 1] - P[i - 1]); o = np.cross(Z, d)
        for m in ((-1, 1) if t > 0.3 else (0,)):
            w.part = "ridge"; w.plate(P[i] + o * m * R * 0.42 + Z * (R * (0.91 if m else 1.0) + 26), o, Z, (30, 24, 50), W.BLUE if i % 4 == 0 else GATOR)
    c = P[-1]; d = W.unit(P[-1] - P[-3] - ring_(math.radians(232), 1) * 6); s = np.cross(Z, d); c = c + d * 60
    lump(w, c, s, Z, d, (104, 82, 96), 90, 30, lambda i, e: GATOR, "head", 26)
    for t in (-1, 1):
        for k in range(9):
            for i in (-1, 0, 1):
                w.part = "jaw"; w.plate(c + d * (90 + 28 * k) + Z * t * (22 + (4.5 * k if t > 0 else 0)) + s * i * (50 - 2.6 * k + (8 if k > 6 else 0)), W.unit(Z * t + s * 0.3 * i), d, (48 - 2 * k, 30, 27), GATOR)
            for m in (-1, 1):
                if k % 2 == 0:
                    w.part = "tooth"; w.plate(c + d * (100 + 28 * k) + Z * (4 + 2 * k) + s * m * (72 - 2.6 * k), s * m, Z, (17, 34, 30), W.BLUE)
    for m in (-1, 1):
        lump(w, c + s * m * 52 + Z * 90 + d * 20, s, Z, d, (30, 30, 34), 9, 26, lambda i, e: GATOR, "brow", 28); w.part = "eye"; w.plate(c + s * m * 56 + Z * 132 + d * 28, W.unit(Z + d * 0.5), d, (34, 40, 26), GREEN)
        w.part = "nostril"; w.plate(c + d * 316 + s * m * 20 + Z * 86, Z, d, (22, 34, 24), GREEN)
    for t, sw in ((0.52, -0.5), (0.86, 0.5)):
        i = int(t * (n - 1)); d1 = W.unit(P[i + 1] - P[i - 1]); o1 = np.cross(Z, d1)
        for m in (-1, 1):
            b = P[i] + o1 * m * 118; L = [b, b + o1 * m * 70 + d1 * 80 * sw - Z * 30, b + o1 * m * 96 + d1 * 190 * sw - Z * 70]; L = [p for p in W.resample(np.array(L), 22) if 470 < np.linalg.norm(p) < 1090]
            if len(L) > 3:
                tube_(w, np.array(L), [(0, 54), (1, 34)], "leg", 30, 18, lambda t, a, i, q: GATOR, Z)
                for g in (-1, 0, 1):
                    v = W.unit(d1 * sw * 1.4 + o1 * m * (0.4 + 0.7 * g)); w.part = "toe"; rd(w, [L[-1] + v * (30 + 24 * k) for k in range(3)], 20, 34, 23, lambda k, *_: W.BLUE if k == 2 else GATOR, normal=Z)


def golf(w):
    a = math.radians(300); b = ring_(a, 900, -250); F = [b + Z * 50 * k for k in range(13)]; w.part = "flag"; rd(w, [p for p in F if np.linalg.norm(p) < 1110], 26, 34, 48, lambda k, *_: W.BLUE if k % 2 else GOLF)
    for i in range(5):
        for j in range(4 - (i + 1) // 2):
            w.part = "flag"; w.plate(b + Z * (330 - 34 * j - 8 * i) + X * (32 + 42 * i), Y, Z, (40, 36, 32), GOLF)
    for q, (a, r) in enumerate(((285, 960), (300, 800), (316, 930), (332, 820))):
        a = math.radians(a); p = ring_(a, r, -260); h, s = man_(w, p, 250, W.unit(Z * 0.7 - ring_(a, 1)), GOLF, GOLF, "golfer")
        w.part = "club"; rd(w, [p + s * 90 + Z * (30 + 40 * k) - ring_(a, 1) * 20 * k for k in range(4)], 20, 36, 38, lambda k, *_: W.BLUE if k == 0 else GOLF)
    lump(w, ring_(math.radians(296), 610, -190), X, Y, Z, (46, 46, 46), 22, 26, lambda i, d: W.BLUE if i % 3 == 0 else GOLF, "ball", 34)


def green(w):
    for j in range(6):
        r = 470 + 112 * j; n = int(math.tau * r / 106)
        for i in range(n):
            b = i / n * math.tau; w.part = "green"; w.plate(ring_(b, r, -290 + 6 * math.sin(3 * b)), Z, ring_(b, 1), (math.tau * r / n * 0.92, 13, 106), W.BLUE if j in (0, 3) else GREEN)
    for i in range(26):
        b = i / 26 * math.tau; w.part = "rough"; w.plate(ring_(b, 1062, -230), ring_(b, 1), Z, (90, 24, 84), W.BLUE if i % 3 == 0 else GREEN)


def build(w):
    gator(w)
    golf(w)
    green(w)
    B.first(w, "eye", "nostril", "brow", "tooth", "jaw", "head", "ridge", "toe", "leg", "body", "ball", "flag", "club", "golferface", "golfer", "rough", "green")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-620, 220, 1000).tolist(), "target": at(-520, -80, 0).tolist(), "fov": 76},
    "putt": {"pos": at(40, -760, 940).tolist(), "target": at(20, -560, -80).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Dragonfly", "Time"), ("Minnow", "Charge"), ("Butterfly", "Space"))]
HIVES = []
