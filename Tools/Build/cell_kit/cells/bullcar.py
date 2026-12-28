"""A bull with horns as wide as the road, stood where the passenger seat was, and the core for the car's headlamp.

He likes the window down.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bullcar"
SEED = 1760
NAME = "He Is Only Going as Far as the Parade"
DESCRIPTION = "There's a policeman in Nebraska, and somebody's rung up and said there's a man driving down the main road with a cow in his car. And he's thought, it'll be a calf. It'll be on the back seat. And it's come round the corner. And it's a bull. It's a big one, it's a Watusi, and he's had half the roof cut off for him, and the one door's gone, and there's a gate off a field where it was. And he's stood in the front with his horns out both sides, looking at the road. He's called Howdy Doody. And the policeman's pulled them over. He's walked up on the one side and he's had to walk round the other to find somebody to talk to. And he's told the man to take him home. He didn't know what to write. And the bull's looked at him the whole time, he'd got his chin on the mirror."
SUBJECT = "Howdy Doody, a Watusi bull riding in the passenger seat of a car in Norfolk, Nebraska"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Foam", "cytoplasm": ("Splinter", "even"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "a living bull who goes to parades",
    "today": "a policeman who thought it would be a calf",
    "needs": "a main road in Nebraska, one morning at the end of August",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, CAR, BULL = W.TEAMS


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


def wheel_(w, c, n, R, tag, C, D):
    """a wheel seen along n"""
    g = W.unit(np.cross(n, Y + X * 0.01)); h = np.cross(g, n)
    for r, k, t, C1 in ((R, 22, 52, C), (R * 0.55, 12, 40, D), (R * 0.2, 5, 40, W.BLUE)):
        for i in range(k):
            a = i / k * math.tau; o = g * math.cos(a) + h * math.sin(a); p = c + o * r; w.part = tag; w.plate(p, n, o, (math.tau * r / k * 0.88, t, R * 0.34), C1) if 520 < np.linalg.norm(p) < 1108 else None


def bull(w):
    P = curve([at(-330, 330, -330), at(-150, 560, -130), at(20, 640, 40)], 560, 900, 20); tube_(w, P, [(0, 190), (0.5, 215), (1, 150)], "body", 42, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else BULL, Z)
    c = at(60, 760, 250); f = W.unit(at(0.08, -0.55, 0.83)); s, u = hd(w, c, f, (134, 150, 130), 190, (34, 26, 34), lambda i, d: W.BLUE if d[2] > 0.7 and abs(d[0]) < 0.28 else BULL)
    for k in range(5):
        r = 100 - 4 * k; n = 14
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c - u * 60 + f * (110 + 30 * k) + o * r, o, f, (math.tau * r / n * 0.86, 24, 27), W.BLUE if k == 4 else BULL)
    for i in range(9):
        a = i / 9 * math.tau; w.part = "nose"; w.plate(c - u * 60 + f * 262 + (s * math.cos(a) + u * math.sin(a)) * 56, f, s * math.cos(a) + u * math.sin(a), (36, 26, 62), CAR if i in (1, 3) else W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 122 + u * 30 + f * 62, W.unit(s * m + f * 0.7), u, 48, CAR); w.part = "ear"
        for k in range(2):
            rd(w, [c + s * m * (140 + 27 * j) + u * (30 - 9 * j - 34 * k) for j in range(6 - k)], 34, 24, 27, BULL, normal=f)
        H = curve([c + s * m * 90 + u * 130, c + s * m * 260 + u * 120, c + s * m * 470 + u * 100, c + s * m * 640 + u * 190, c + s * m * 660 + u * 330], 600, 1095, 22)   # both sides of the road
        tube_(w, H, [(0, 74), (0.5, 56), (1, 14)], "horn", 30, 25, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else ROAD, Z)


def car(w):                                                                # half the roof cut off for him
    slab(w, "bonnet", at(0, 445, 280), X * 1100, Z * 420 - Y * 60, 15, 6, ANY, lambda i, j: W.BLUE if i in (0, 14) or j == 5 else CAR, 26)
    for r, n, C in ((455, 40, W.BLUE), (530, 44, CAR)):                    # its big lamp
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a)); w.part = "lamp"; w.plate(o * r + Z * 250, Z, o, (math.tau * r / n * 0.9, 28, 66), C)
    for m in (-1, 1):
        slab(w, "wing", at(690 * m, 110, 210), X * 250, Y * 640, 4, 9, ANY, lambda i, j: W.BLUE if j == 6 else CAR, 26)
        slab(w, "side", at(830 * m, 40, -170), Z * 720, Y * 560, 10, 8, ANY, lambda i, j: W.BLUE if j == 6 else CAR if m > 0 or (j % 2 and i % 2 == 0) or i in (0, 9) else ROAD, 26)
        disc_(w, at(705 * m, 210, 260), Z, 92, ROAD, "small lamp", 13, 40); wheel_(w, at(760 * m, -480, 120), X, 190, "wheel", CAR, ROAD); wheel_(w, at(700 * m, -480, -420), X, 190, "wheel", CAR, ROAD)
    for q in range(3):
        w.part = "bumper"; rd(w, [at(-760 + 61 * k, -440 - 52 * q, 370 - 20 * abs(q - 1)) for k in range(26)], 46, 40, 57, lambda k, *_, q=q: W.BLUE if q == 1 else CAR, normal=Z)
    for j in range(3):                                                     # and a man at the wheel
        pass
    man_(w, at(-430, 500, -40), 230, W.unit(at(0, 0, 1)), ROAD, BULL, "man")
    for i in range(16):
        a = i / 16 * math.tau; w.part = "steering"; p = at(-430, 590, 130) + X * 88 * math.cos(a) + Y * 80 * math.sin(a); w.plate(p, Z, X * math.cos(a) + Y * math.sin(a), (30, 24, 24), W.BLUE)


def road(w):
    slab(w, "road", at(0, -690, 30), X * 1500, Z * 1300, 19, 17, ANY, lambda i, j: W.BLUE if i == 9 and j % 3 else ROAD, 18)


def build(w):
    bull(w)
    car(w)
    road(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "horn", "steering", "manface", "man", "body", "lamp", "small lamp", "bumper", "bonnet", "wing", "wheel", "side", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 660, 1260).tolist(), "target": at(20, 680, 240).tolist(), "fov": 86},
    "driver": {"pos": at(-620, 720, 1080).tolist(), "target": at(-300, 560, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
