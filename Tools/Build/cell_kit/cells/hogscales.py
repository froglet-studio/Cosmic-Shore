"""Looking down on a hedgehog on its back on the kitchen scales, with the core for its belly and all its feet up.

It can't do it up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hogscales"
SEED = 1785
NAME = "It Has Been Told to Go Round the Garden Twice"
DESCRIPTION = "There's a hospital for hedgehogs in Somerset and they've had one brought in, he's called Roly Poly, he's twice what he ought to be. He's been going round four different houses. They'd all been putting a bit out. They'd each got a different name for him. And he can't curl up. He goes to do it and his feet stick out. It's like shutting a suitcase. Well, that's all he's got, a hedgehog, if he can't do that he's just a cushion. So they've had him on the scales. He's lying on his back, he's not bothered, he thinks it's a massage. And they've put him on half a tin and a run in the garden. He'd to go round it twice. And he went round it twice, and he'd found where they keep the tins."
SUBJECT = "an obese hedgehog on kitchen scales, too round to curl up"
PARTS = {"nucleus": "Itsaiddonotopen", "membrane": "Fairsfair", "cytoplasm": ("Leaf", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "a living hedgehog with four addresses",
    "today": "a lady at a hedgehog hospital with the scales out",
    "needs": "a hospital for hedgehogs in Somerset, on a weighing day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCALES, WEIGHTS, HEDGEHOG = W.TEAMS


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


def hog(w):
    n = 78                                                                 # his belly, and then all of that
    for j in range(4):
        r = 470 + 42 * j; m = int(math.tau * r / 46)
        for i in range(m):
            a = (i + 0.5 * (j % 2)) / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "belly"; w.plate(o * r + Z * (250 - 34 * j), W.unit(Z + o * (0.3 + 0.12 * j)), o, (math.tau * r / m * 0.88, 28, 38), W.BLUE if (i + j) % 7 == 0 or j == 0 else HEDGEHOG)
    for j in range(5):
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; o = X * math.cos(a) + Y * math.sin(a)
            if math.sin(a) > 0.955:
                continue
            d = W.unit(o + Z * (0.55 - 0.32 * j)); b = o * (618 + 8 * j) + Z * (120 - 44 * j); w.part = "spine"; rd(w, [b + d * (16 + 32 * k) for k in range(6 - (i + j) % 2)], 21, 21, 31, lambda k, *_: W.BLUE if k >= 4 else HEDGEHOG, taper=lambda t: 1.2 - 0.7 * t)
    c = at(0, 700, 300); f = W.unit(at(0.42, 0.02, 0.91)); s, u = hd(w, c, f, (122, 118, 128), 200, (31, 26, 31), lambda i, d: HEDGEHOG if d[2] > -0.1 else W.BLUE)
    w.part = "snout"
    for g in range(6):
        R = 66 - 8 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "snout"; w.plate(c + f * (112 + 25 * g) + o * R, o, f, (math.tau * R / 9 * 0.88, 24, 24), W.BLUE if g > 3 else HEDGEHOG)
    lump(w, c + f * 276, s, u, f, (32, 28, 26), 14, 23, lambda i, d: SCALES, "nose")
    for m in (-1, 1):
        eye_(w, c + s * m * 76 + u * 16 + f * 86, W.unit(f + s * m * 0.7), u, 50, SCALES); lump(w, c + s * m * 122 - u * 20 - f * 10, s, u, f, (38, 38, 24), 20, 25, lambda i, d: W.BLUE if d[2] > 0.4 else HEDGEHOG, "ear")
    for x, y in ((430, 400), (-430, 400), (440, -390), (-440, -390)):      # they stick out
        o = W.unit(at(x, y)); A = curve([at(x, y, 290), at(x * 1.10, y * 1.10, 400), at(x * 1.06, y * 1.06, 520)], 560, 900, 20); tube_(w, A, [(0, 62), (1, 48)], "leg", 30, 25, lambda t, f1, i, q: HEDGEHOG, Y)
        for g in range(4):
            d = W.unit(o + Z * 0.5 + W.unit(np.cross(Z, o)) * 0.5 * (g - 1.5)); w.part = "toe"; rd(w, [A[-1] + d * (34 + 23 * k) for k in range(3)], 24, 28, 22, W.BLUE)


def scales(w):
    for j in range(3):                                                     # the pan
        r = 850 + 46 * j; m = int(math.tau * r / 66)
        for i in range(m):
            a = i / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "pan"; w.plate(o * r + Z * (-240 + 58 * j), W.unit(o - Z * 0.8), Z, (math.tau * r / m * 0.9, 15, 60), W.BLUE if j == 2 and i % 2 else SCALES)
    for j in range(7):
        r = 80 + 110 * j; m = max(6, int(math.tau * r / 78))
        for i in range(m):
            a = i / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); p = o * r - Z * 480; w.part = "base"; w.plate(p, Z, o, (math.tau * r / m * 0.88, 11, 92), W.BLUE if i % 6 == 0 else SCALES)
    c = at(0, -770, 330); f = W.unit(at(0, -0.35, 0.94)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)     # the dial, it's gone right round
    for r, k in ((176, 26), (136, 20), (92, 13), (48, 7)):
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "dial"; w.plate(c + o * r, f, o, (math.tau * r / k * 0.88, 34, 38), SCALES if r > 150 else W.BLUE)
    w.part = "needle"; rd(w, [c + f * 40 + (s * 0.8 - u * 0.6) * (24 * k - 20) for k in range(7)], 26, 24, 23, WEIGHTS)
    for i, (x, y, k) in enumerate(((800, -560, 1.0), (930, -330, 0.8), (-800, -560, 1.05), (-940, -310, 0.8), (-990, -80, 0.6), (985, -80, 0.6))):   # everything in the kitchen
        for j in range(4):
            R = 112 * k; m = 13
            for q in range(m):
                a = q / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "weight"; w.plate(at(x, y, 130 + 44 * k * j) * 1.0 + o * R, o, Z, (math.tau * R / m * 0.88, 58, 40 * k), W.BLUE if j == 3 else WEIGHTS)
        for q in range(5):
            a = q / 5 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "weight"; w.plate(at(x, y, 130 + 44 * k * 3.4) + o * 54 * k, Z, o, (60 * k, 56, 66 * k), WEIGHTS)


def build(w):
    hog(w)
    scales(w)
    B.first(w, "nose", "eye", "snout", "ear", "head", "toe", "leg", "needle", "dial", "belly", "weight", "spine", "pan", "base")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 1000, 860).tolist(), "target": at(0, 640, 240).tolist(), "fov": 84},
    "dial": {"pos": at(160, -1040, 860).tolist(), "target": at(0, -640, 240).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Bee", "Space"))]
HIVES = []
