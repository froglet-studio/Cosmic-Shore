"""A dolphin over the core with its tail up, and three men with nets stood waiting for it to say.

They don't throw until it's told them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dolphinnets"
SEED = 1840
NAME = "You Throw When She Tells You"
DESCRIPTION = "There's a place in Brazil and the men go out in the water with a net, up to their middles, and they stand in a line. And they can't see anything, it's like tea. And they wait. And there's dolphins, and they know them all, they've got names. And the dolphin's gone out and she's fetched the fish. She's brought them in towards the men, there's hundreds of them. And she's stopped, and she's looked at them, and she's smacked her tail. And that's it. That's now. And they've all thrown. And the fish that get missed turn round, and she's sat there. She's had her share. And they've done it a hundred and fifty years, it was their grandads. And there's a young one there, he's new, and he's thrown it when he thought. And there was nothing in it. And she's looked at him. And his uncle said, you weren't asked."
SUBJECT = "dolphins helping fishermen in Laguna Brazil, a dolphin driving fish to men who cast nets"
PARTS = {"nucleus": "Dontletgo", "membrane": "Eitherendofit", "cytoplasm": ("Minnow", "even"), "sky": "Seehowyoulikeit"}
ORIGIN = {
    "maker": "a living dolphin who fetches the fish",
    "today": "three men up to their middles",
    "needs": "a lagoon in Brazil, with water like tea",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, NETS, DOLPHIN = W.TEAMS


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


def dolphin(w):
    P = curve([at(800, 250, 90), at(650, 480, 90), at(340, 640, 80), at(-60, 680, 60), at(-440, 600, 40), at(-740, 430, 20), at(-880, 330, 0)], 560, 1000, 17); tube_(w, P, [(0, 86), (0.12, 142), (0.38, 184), (0.68, 122), (1, 38)], "body", 38, 15, lambda t, a, i, q: W.BLUE if 9 < q < 15 and 0.12 < t < 0.7 else (WATER if (3 * i + 5 * q) % 31 == 0 else DOLPHIN), Z)
    d = W.unit(P[1] - P[5]); g = W.unit(np.cross(Z, d)); g = g if g @ Y > 0 else -g; b = P[1]
    for t in (-1, 1):
        for k in range(8):
            for i in (-1, 0, 1):
                w.part = "beak"; w.plate(b + d * (74 + 25 * k) + g * t * (22 + (3 * k if t < 0 else 0)) - g * 26 + Z * i * (30 - 2 * k), W.unit(g * t + Z * 0.4 * i), d, (30 - 2 * k, 28, 24), W.BLUE if t < 0 else DOLPHIN)
    for z in (-1, 1):
        eye_(w, P[5] + Z * z * 134 - g * 10, Z * z, g, 46, WATER); e = W.unit(at(-0.5, -0.72, 0.55 * z)); w.part = "fin"; rd(w, [P[17] + Z * z * 120 - g * 60 + e * 32 * k for k in range(1, 9)], 128, 40, 31, lambda k, *_: W.BLUE if k == 7 else DOLPHIN, taper=lambda t: 1.05 - 0.75 * t, normal=Z)
    m0 = P[int(len(P) * 0.52)]; e = W.unit(at(-0.62, 0.78, 0)); w.part = "fin"; rd(w, [m0 + Y * 130 + e * 29 * k for k in range(1, 8)], 150, 46, 28, lambda k, *_: W.BLUE if k == 6 else DOLPHIN, taper=lambda t: 1.05 - 0.75 * t, normal=Z)
    for m in (-1, 1):                                                      # she's smacked her tail
        e = W.unit(at(-0.62, 0.40 * m + 0.10, 0.55 * m)); w.part = "fluke"; rd(w, [P[-2] + e * 34 * k for k in range(1, 8)], 112, 46, 33, lambda k, *_: W.BLUE if k == 6 else DOLPHIN, taper=lambda t: 1.1 - 0.6 * t, normal=W.unit(Z + X * 0.3))


def net(w, c, n0, R):
    s = W.unit(np.cross(n0, Y)); u = np.cross(s, n0)
    for g in range(1, 6):
        r = R * g / 5; n = max(8, int(math.tau * r / 62))
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); p = c + o * r - n0 * 0.0016 * r * r; w.part = "net"
            if 500 < np.linalg.norm(p) < 1100:
                w.plate(p, n0, W.unit(np.cross(n0, o)), (22, 40, math.tau * r / n * 0.86), W.BLUE if g == 5 and i % 2 else NETS)
    for i in range(12):
        a = i / 12 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "cord"; Q = [c + o * r - n0 * (0.0016 * r * r - 44) for r in np.arange(R * 0.24, R, 48)]; rd(w, [p for p in Q if 500 < np.linalg.norm(p) < 1100], 16, 36, 44, NETS, normal=n0)


def men(w):
    for x, z, k in ((760, 420, 330), (330, 740, 300), (-250, 780, 300)):
        b = at(x, -640, z); f = W.unit(at(-0.25, 0.42, -0.7)); h, s = man_(w, b, k, f, NETS, WATER, "man")
        for m in (-1, 1):
            w.part = "arm"; rd(w, [h - Y * k * 0.40 + s * m * k * (0.18 + 0.055 * j) + Y * k * 0.10 * j for j in range(6)], 40, 46, k * 0.105, lambda j, *_: W.BLUE if j == 5 else NETS)
    net(w, at(-640, -150, 480), W.unit(at(-0.35, 0.35, 0.87)), 330)        # and they've all thrown
    net(w, at(640, -110, 470), W.unit(at(0.5, 0.45, 0.75)), 250)


def water(w):
    for j in range(8):
        r = 330 + 104 * j; n = int(math.tau * r / 100)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * (-640 + 22 * math.sin(r * 0.03) - 0.00006 * r * r); w.part = "water"
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Y - o * 0.5 * math.cos(r * 0.03)), o, (math.tau * r / n * 0.88, 13, 96), W.BLUE if (i + 2 * j) % 8 == 0 else WATER)
    for q in range(15):                                                    # she's fetched the fish
        a = math.radians(200 + 21 * q); r = 560 + 60 * (q % 3); p = at(r * math.cos(a), -470 + 60 * math.sin(2.4 * q), r * math.sin(a) * 0.8); d = W.unit(at(-math.sin(a), 0.25 * math.cos(q), math.cos(a) * 0.8)); w.part = "fish"
        if np.linalg.norm(p) > 540:
            rd(w, [p + d * 27 * k for k in range(4)], 44, 40, 26, lambda k, *_: W.BLUE if k == 3 else WATER, taper=lambda t: 0.6 + 0.7 * math.sin(math.pi * t)); w.plate(p - d * 27, W.unit(np.cross(d, Y)), d, (46, 36, 22), W.BLUE)


def build(w):
    dolphin(w)
    men(w)
    water(w)
    B.first(w, "eye", "beak", "fin", "fluke", "body", "arm", "manface", "man", "cord", "net", "fish", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 640, 1180).tolist(), "target": at(480, 440, 140).tolist(), "fov": 78},
    "nets": {"pos": at(-520, -160, 1220).tolist(), "target": at(-380, -240, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Gull", "Time"), ("Crab", "Charge"), ("Tern", "Space"))]
HIVES = []
