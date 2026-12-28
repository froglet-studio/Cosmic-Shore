"""Pandas going head over heels round the core, which is the snowball they started with.

They've gone back up twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pandaslide"
SEED = 1752
NAME = "Nobody Has Told Them It Is Not What Pandas Do"
DESCRIPTION = "It's snowed in the night, and there's a bank, it's not a big one. And there's a panda at the top of it. And they're very rare, there's books about it, they're looked after day and night. And it's put its head down between its feet and it's just tipped over. It's gone all the way to the bottom like a jumper in a dryer. And it's sat there with snow on its head. Then it's got up and it's gone back up. And there's another one now. And they've not worked out why. A man's written that it might be to get clean, or it might be to do with the scent. He's watched it four hours. They're not eating, they're not looking for anybody. There's one gone down on its back with its feet in the air and it's hit the other one. And he's put the pencil down. And he's written, it is a hill."
SUBJECT = "giant pandas rolling and somersaulting down a snowy slope for fun"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Onlyforaminute", "cytoplasm": ("Snowflake", "even"), "sky": "Frost"}
ORIGIN = {
    "maker": "living pandas going down a bank",
    "today": "a man with a pencil",
    "needs": "a bank with snow on it, that is all",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, WOOD, PANDA = W.TEAMS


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

def panda(w, c, th, k, tag):
    """one going over, belly to you: th which way up it is"""
    N_ = W.unit(at(0, 40, 1168) - c); s = W.unit(np.cross(Y, N_)); v = np.cross(N_, s); s, u = s * math.cos(th) + v * math.sin(th), v * math.cos(th) - s * math.sin(th); w.part = tag + "body"
    ball(w, c, (s, u, N_), (k * 0.80, k * 0.86, k * 0.66), 130, (k * 0.21, 26, k * 0.21), lambda i, d: PANDA if 0.42 < d[1] < 0.74 else SNOW)
    h = c + u * k * 1.02 + N_ * k * 0.40; w.part = tag + "head"; ball(w, h, (s, u, N_), (k * 0.68, k * 0.58, k * 0.50), 110, (k * 0.17, 24, k * 0.17), lambda i, d: SNOW)
    for m in (-1, 1):
        for i in range(8):
            a = i / 8 * math.tau; g = W.unit(s * m * 0.5 - u); o = g * math.cos(a) * 1.3 + np.cross(N_, g) * math.sin(a); w.part = tag + "eye"; w.plate(h + s * m * k * 0.29 + u * k * 0.08 + N_ * k * 0.55 + o * k * 0.085, N_, W.unit(o), (k * 0.09, 26, k * 0.14), PANDA)
        w.part = tag + "ear"; ball(w, h + s * m * k * 0.56 + u * k * 0.52, (s, u, N_), (k * 0.24, k * 0.24, k * 0.13), 24, (k * 0.15, 22, k * 0.15), lambda i, d: PANDA)
        for q, (A, r) in enumerate((([c + s * m * k * 0.60 + u * k * 0.55, c + s * m * k * 1.02 + u * k * 0.66 + N_ * k * 0.2, c + s * m * k * 1.36 + u * k * 0.92 + N_ * k * 0.4], 0.23), ([c + s * m * k * 0.44 - u * k * 0.58, c + s * m * k * 0.82 - u * k * 0.92 + N_ * k * 0.25, c + s * m * k * 0.98 - u * k * 1.16 + N_ * k * 0.6], 0.27))):
            P = curve(A, 500, 1090, 17); tube_(w, P, [(0, k * r), (1, k * r * 0.9)], tag + "limb", k * 0.15, 24, lambda t, f1, i, q1: PANDA, N_)
            e = W.unit(P[-1] - P[-3])
            for r2, n in ((0.16, 8), (0.05, 3)):
                for i in range(n):
                    a = i / n * math.tau; g = W.unit(np.cross(e, u + s * 0.3)); o = g * math.cos(a) + np.cross(e, g) * math.sin(a); p = P[-1] + e * 16 + o * k * r2; w.part = tag + "sole"; w.plate(p, e, o, (math.tau * k * r2 / n * 0.88, 22, k * 0.14), W.BLUE if r2 < 0.1 else PANDA) if np.linalg.norm(p) < 1112 else None
    for i in range(5):
        w.part = tag + "nose"; w.plate(h - u * k * 0.20 + N_ * k * 0.60 + s * k * 0.06 * (i - 2) - u * k * 0.05 * abs(i - 2) * 0, N_, u, (k * 0.055, 26, k * (0.13 - 0.03 * abs(i - 2))), PANDA)


def pandas(w):
    for q in range(5):
        a = math.radians(90 + 72 * q); panda(w, at(765 * math.cos(a), 765 * math.sin(a), 190), 0.12 + 2.15 * q, 186, "p%d " % q)


def bank(w):                                                               # where they've been
    for j, (r, z) in enumerate(((560, -70), (640, -170), (740, -250), (850, -320), (960, -370))):
        n = int(math.tau * r / 78)
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; p = at(r * math.cos(a), r * math.sin(a), z); w.part = "snow"; w.plate(p, W.unit(Z - at(math.cos(a), math.sin(a)) * 0.6), at(math.cos(a), math.sin(a)), (68, 18, 84), W.BLUE if (i + j) % 3 else WOOD)
    for q in range(17):                                                    # and the wood that has to put up with it
        a = q / 17 * math.tau; d = at(math.cos(a), math.sin(a)); w.part = "trunk"; b = d * 1000 - Z * 330
        rd(w, [b * (1 - 0.0 * k) + Z * -0 - d * 52 * k + Z * -46 * k for k in range(7)], 44, 44, 60, lambda k, *_: WOOD)
        for t in range(4):
            for g in range(7):
                e = g / 7 * math.tau + t; o = W.unit(np.cross(d, Z)) * math.cos(e) + Z * math.sin(e); p = d * (960 - 74 * t) - Z * (300 + 50 * t) + o * (150 - 26 * (3 - t)); w.part = "bough"; w.plate(p, W.unit(d + o * 0.2), o, (62, 24, 92), W.BLUE if g % 4 == t % 4 else WOOD) if 520 < np.linalg.norm(p) < 1108 else None


def build(w):
    pandas(w)
    bank(w)
    T = ["p%d " % q for q in range(5)]
    B.first(w, *[t + n for n in ("eye", "nose", "ear", "head", "sole", "limb", "body") for t in T], "trunk", "bough", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(60, 860, 1150).tolist(), "target": at(0, 760, 90).tolist(), "fov": 74},
    "two": {"pos": at(-760, -330, 1130).tolist(), "target": at(-660, -380, 90).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Snowdrop", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Fox", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
