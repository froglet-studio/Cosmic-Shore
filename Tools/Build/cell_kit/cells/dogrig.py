"""A dog swimming in the sea with the core over its back, and an oil rig standing over the lot of it with a rope coming down.

It's a hundred and thirty five miles to the shop.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogrig"
SEED = 1731
NAME = "He Swam Up and Asked If They Were Open"
DESCRIPTION = "It's the sea, and there's nothing in it. It's a hundred and thirty five miles from anywhere. And there's a big iron thing on legs, they get oil out of it, and there's a man on it having a cup of tea and looking at the water. And there's a head. And he's thought, that's a seal. And it's got ears. It's a dog. It's swimming. It's come up to the leg and it's got its arms round it, and it's not barked, it's not made a fuss. It's just looked at him. And they've got a rope round it, and they've had it up in the lift thing. And it's drunk all their water. And they've built it a little kennel, and it's had steak. And nobody knows. They've rung round. Nobody's lost one. So one of them's taken it home, and it won't go near the bath."
SUBJECT = "A brown dog rescued from the open sea by workers on an oil rig in the Gulf of Thailand, 135 miles offshore"
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Geese", "cytoplasm": ("Bubbles", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living dog, brown, who had been going a while",
    "today": "a man with a cup of tea",
    "needs": "an oil rig in the Gulf of Thailand, in April 2019",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, RIG, DOG = W.TEAMS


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

def dog(w):
    P = curve([at(-430, -560, 170), at(-250, -590, 200), at(40, -590, 230), at(260, -520, 290), at(400, -400, 330)], 540, 1000, 21); tube_(w, P, [(0, 80), (0.4, 116), (0.75, 138), (1, 118)], "dog", 37, 24, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else DOG, Z)
    c = at(480, -240, 440); f = W.unit(at(-0.06, 0.16, 0.98)); s, u = hd(w, c, f, (176, 160, 136), 300, (34, 26, 34), lambda i, d: DOG); w.part = "snout"; w.rod([hold(c + f * (124 + 21 * k) - u * 46, 500, 1110) for k in range(5)], 118, 88, 21, lambda k, *_: W.BLUE if k == 1 else DOG, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        w.part = "nose"; w.plate(c + f * 226 + s * m * 13 - u * 14, f, u, (24, 26, 26), SEA); eye_(w, c + s * m * 76 + u * 42 + f * 118, W.unit(f + s * m * 0.35), u, 50, SEA); w.part = "ear"; rd(w, [c + s * m * (138 + 40 * min(k, 1.3)) + u * (150 - 31 * k) + f * 62 for k in range(9)], 100, 28, 25, lambda k, *_: W.BLUE if k in (0, 8) else SEA, normal=f, taper=lambda t: 0.85 + 0.4 * math.sin(3 * t))
    for x, z, a in ((330, 330, 0.5), (250, 190, -0.6), (-330, 240, 0.4), (-400, 90, -0.7)):
        w.part = "leg"; rd(w, [at(x + a * 22 * k, -640 - 22 * k + 1.2 * k * k, z + 8 * k) for k in range(12)], 52, 50, 23, lambda k, *_: W.BLUE if k == 8 else DOG, taper=lambda t: 1.3 - 0.5 * t)
    w.part = "tail"; rd(w, list(curve([at(-440, -540, 170), at(-600, -480, 190), at(-740, -360, 220)], 520, 1090, 22)), 46, 46, 22, lambda k, *_: W.BLUE if k % 5 == 4 else DOG)


def sea(w):
    for i in range(980):                                                   # there's nothing in it
        a = i * W.GOLDEN; r = 930 * math.sqrt((i + 0.5) / 980); x, z = r * math.cos(a), r * math.sin(a); y = -640 + 34 * math.sin(x / 95 + z / 210) + 22 * math.sin(z / 80); p = at(x, y, z); w.part = "sea"
        g = min(math.hypot(x - 20, 0) * 0 + abs(z - 240) / 170 + max(0, abs(x) - 460) / 90, 9)
        if np.linalg.norm(p) < 1104 and g > 1:
            w.plate(p, W.unit(Y - X * 0.36 * math.cos(x / 95 + z / 210)), X, (50, 14, 50), W.BLUE if math.sin(x / 95 + z / 210) > 0.86 else SEA)
    for q in range(3):
        for i in range(22 + 6 * q):
            a = i / (22 + 6 * q) * math.pi * 1.2 - 0.6 * math.pi + math.pi / 2; p = at(540 + (170 + 64 * q) * math.cos(a), -600, 330 + (170 + 64 * q) * math.sin(a)); w.part = "wave"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, W.unit(at(math.cos(a), 0, math.sin(a))), (46, 30, 28), W.BLUE if q % 2 == 0 else SEA)


def rig(w):                                                                # a big iron thing on legs
    slab(w, "deck", at(0, 640, -20), X * 1260, Z * 560, 22, 10, ANY, lambda i, j: W.BLUE if (i + j) % 6 == 0 else RIG, 34)
    slab(w, "rail", at(0, 720, 262), X * 1240, Y * 80, 22, 2, ANY, lambda i, j: W.BLUE if j == 0 and i % 2 else RIG, 26)
    for x in (-560, 560):
        for z in (-240, 200):
            for j in range(26):
                p = at(x * (1 + 0.006 * j), 600 - 45 * j, z); w.part = "leg of it"
                for i in range(6):
                    a = i / 6 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(p + o * 42, o, Y, (40, 28, 42), W.BLUE if j % 6 == 5 else RIG) if 500 < np.linalg.norm(p + o * 42) < 1104 else None
        for j in range(4):
            a, b = at(x, 540 - 270 * j, -240), at(x, 290 - 270 * j, 200); a, b = (a, b) if j % 2 else (b + Y * 250, a - Y * 250); w.part = "brace"; rd(w, [a + (b - a) * k / 15 for k in range(1, 15)], 36, 36, 32, lambda k, *_: W.BLUE if k == 7 else RIG)
    for j in range(9):                                                     # the tower
        r = 130 - 11 * j; y = 690 + 36 * j
        for q in range(4):
            a = q * math.pi / 2 + math.pi / 4; w.part = "tower"; p = at(-230 + r * math.cos(a), y, -40 + r * math.sin(a)); w.plate(p, W.unit(at(math.cos(a), 0, math.sin(a))), Y, (36, 34, 34), RIG) if np.linalg.norm(p) < 1104 else None
        if j % 2 == 0:
            rd(w, [at(-230 + (r - 24) * (k - 2) / 2, y, 60 - 7 * j) for k in range(5)], 26, 26, 30, W.BLUE)
    w.part = "hook"; rd(w, [at(340 + 27 * k, 760 + 9 * k, 200) for k in range(11)], 46, 44, 27, lambda k, *_: W.BLUE if k % 4 == 3 else RIG)
    w.part = "rope"; rd(w, [at(620 + 6 * math.sin(k / 3), 800 - 27 * k, 330) for k in range(34)], 24, 26, 27, lambda k, *_: SEA if k % 3 else W.BLUE)
    man_(w, at(180, 675, 190), 200, W.unit(at(0.5, -0.5, 0.8)), SEA, DOG, "man")


def build(w):
    dog(w)
    rig(w)
    sea(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "dog", "leg", "tail", "rope", "manface", "man", "hook", "tower", "rail", "deck", "leg of it", "brace", "wave", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, -160, 1200).tolist(), "target": at(480, -340, 340).tolist(), "fov": 76},
    "rig": {"pos": at(-620, 240, 1080).tolist(), "target": at(-60, 560, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Tern", "Space"))]
HIVES = []
