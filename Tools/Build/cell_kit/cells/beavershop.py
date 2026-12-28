"""A beaver in a shop with its hands on the core, which is a bauble, and plastic Christmas trees all down the aisle.

It's felt one. It's not happy with it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beavershop"
SEED = 1799
NAME = "It Did Not Think Much of the Trees"
DESCRIPTION = "There was a beaver walked into a shop in Maryland, a couple of weeks before Christmas. It was a pound shop, like. It came in by the doors, they opened for it. And it's gone down past the wrapping paper, and it's found the trees. And you could see it was pleased. It's a whole row of trees and nobody there. And it's had a feel of one. And it's had a sniff. And it's had a little bite of one, and it's stopped. It's plastic. It's gone to the next one, that's plastic. It's gone all along the row. And there was a policeman came, with a crate. He put it on the internet, he said, the suspect tried to flee the area by vehicle, it was a mobility scooter. It never took anything. They'd only got the white ones left in the end, and it didn't even stop for those."
SUBJECT = "a beaver in a shop looking at artificial Christmas trees"
PARTS = {"nucleus": "Itwaspeckish", "membrane": "Ithasmymoney", "cytoplasm": ("Snowflake", "even"), "sky": "Justcameinformilk"}
ORIGIN = {
    "maker": "a living beaver who came in by the doors",
    "today": "a policeman with a crate",
    "needs": "a pound shop in Maryland, a couple of weeks before Christmas",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, TREE, BEAVER = W.TEAMS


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


def beaver(w):
    B1 = curve([at(0, -640, -100), at(0, -600, 40)], 560, 900, 22); tube_(w, B1, [(0, 260), (1, 240)], "body", 42, 24, lambda t, f, i, q: BEAVER, Y)
    for m in (-1, 1):                                                      # fur down both sides of it
        S = curve([at(230 * m, -640, 0), at(560 * m, -480, 20), at(690 * m, -80, 30), at(620 * m, 330, 60), at(430 * m, 590, 80), at(190 * m, 690, 60)], 570, 900, 20); tube_(w, S, [(0, 170), (0.4, 178), (0.8, 150), (1, 104)], "body", 40, 17, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 19 == 0 else BEAVER, Z)
        A = curve([at(560 * m, 330, 210), at(620 * m, 120, 390), at(430 * m, -30, 500)], 540, 900, 20); tube_(w, A, [(0, 88), (1, 58)], "arm", 32, 24, lambda t, f, i, q: BEAVER, Z)
        for g in range(5):
            w.part = "hand"; rd(w, [at((400 - 24 * k) * m, -36 + 34 * (g - 2) * (1 + 0.05 * k), 510 + 7 * k) for k in range(5)], 23, 38, 23, W.BLUE)
        for g in range(5):
            w.part = "toe"; rd(w, [at((380 + 40 * (g - 2)) * m, -730 + 10 * k, 330 + 29 * k) for k in range(6)], 33, 36, 28, lambda k, *_: W.BLUE if k == 5 else BEAVER)
    c = at(0, 690, 290); f = W.unit(at(-0.10, -0.42, 0.90)); s, u = hd(w, c, f, (176, 152, 166), 290, (33, 26, 33), lambda i, d: BEAVER)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 48 + f * 126, W.unit(f + s * m * 0.5 + u * 0.1), u, 48, SHOP)
        for i in range(8):
            a = i / 8 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(c + s * m * 146 + u * 144 + o * 25, f, o, (21, 36, 28), W.BLUE if i % 2 else BEAVER)
        lump(w, c + s * m * 46 - u * 44 + f * 152, s, u, f, (58, 48, 40), 28, 28, lambda i, d: BEAVER, "cheek")
        w.part = "tooth"; rd(w, [c + s * m * 19 - u * (100 + 26 * k) + f * 178 for k in range(3)], 34, 36, 25, W.BLUE, normal=f)
        for g in range(3):
            d = W.unit(s * m - u * (0.05 + 0.2 * g)); w.part = "whisker"; rd(w, [c + s * m * 102 - u * 46 + f * 166 + d * (12 + 24 * k) for k in range(5)], 13, 13, 24, W.BLUE)
    lump(w, c + u * 6 + f * 184, s, u, f, (50, 30, 28), 18, 26, lambda i, d: SHOP, "nose")
    for j in range(8):                                                     # and it's knocked the wrapping paper with this
        for i in range(5):
            if abs(i - 2) < 2.6 - 0.12 * (j - 4) ** 2 * 0.6:
                w.part = "tail"; w.plate(at(-470 - 60 * j, -640 + 26 * j, -40 + 58 * (i - 2)), W.unit(at(0.35, 1, 0)), X, (52, 30, 56), W.BLUE if (i + j) % 2 else BEAVER)


def tree(w, x, z, y0, k, q):
    n = 9
    for j in range(n):
        y = y0 + 92 * k * j; R = 210 * k * (1 - j / n) + 22; m = max(5, int(math.tau * R / (74 * k)))
        for i in range(m):
            a = (i + 0.5 * (j % 2)) / m * math.tau; o = X * math.cos(a) + Z * math.sin(a); d = W.unit(o - Y * 0.42); w.part = "tree"
            rd(w, [at(x, y, z) + d * (R * (0.55 + 0.42 * h)) for h in range(2 if R < 90 else 2)], 46 * k, 42, 62 * k, lambda h, *_, i=i, j=j: W.BLUE if h and (i + j) % 3 == 0 else TREE)
    w.part = "star"; w.plate(at(x, y0 + 92 * k * n + 14, z), Z, Y, (44, 40, 60), W.BLUE); w.part = "pot"; rd(w, [at(x, y0 - 54 - 34 * h, z) for h in range(2)], 90 * k, 90 * k, 32, SHOP)
    w.part = "tag"; w.plate(at(x + 120 * k, y0 + 150 * k, z + 160 * k), Z, Y, (52, 30, 72), SHOP)


def shop(w):                                                               # it's gone all along the row
    for q, (x, z, k) in enumerate(((850, 130, 1.0), (-850, 90, 1.0), (680, -480, 1.05), (-680, -500, 1.05), (260, -800, 0.95), (-260, -800, 0.95))):
        tree(w, x, z, -470, k, q)
    slab(w, "floor", at(0, -780, 20), X * 1480, Z * 1100, 20, 15, ANY, lambda i, j: W.BLUE if (i + j) % 2 else SHOP, 26)
    for m in (-1, 1):                                                      # and the lights, they buzz
        w.part = "light"; rd(w, [at(-560 + 60 * k, 900, -330 + 330 * (m > 0) - 60) for k in range(20) if abs(-560 + 60 * k) > 240], 70, 40, 56, lambda k, *_: W.BLUE if k % 2 else SHOP)
    h, s = man_(w, at(-800, -430, 480), 200, W.unit(at(0.9, 0.2, -0.3)), SHOP, SHOP, "police")
    slab(w, "crate", at(790, -600, 470), X * 210, Y * 190, 4, 4, ANY, lambda i, j: SHOP if i in (0, 3) or j in (0, 3) else W.BLUE, 34)


def build(w):
    beaver(w)
    shop(w)
    B.first(w, "eye", "nose", "tooth", "whisker", "cheek", "ear", "head", "hand", "arm", "toe", "tail", "body", "policeface", "police", "crate", "star", "tag", "tree", "pot", "light", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 680, 1220).tolist(), "target": at(-30, 480, 280).tolist(), "fov": 82},
    "aisle": {"pos": at(620, 120, 1080).tolist(), "target": at(420, 60, -200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
