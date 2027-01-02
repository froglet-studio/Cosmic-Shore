"""A dog having its picture taken at the vet's, and the core's its tummy, and there's a sock all the way round, and another one, and another one.

There were forty-three and a half.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogxray"
SEED = 1804
NAME = "They Have Only Found the Half"
DESCRIPTION = "There was a dog in Oregon and he was off his food, which wasn't like him. He's a Great Dane. And they've took him to the vet's, and she's had a feel, and she's done him an X-ray. And she's put it up on the light, and she's had to get somebody. You couldn't see dog. It was just socks. And they've opened him up and she's got hold of one end and she's pulled. And she's pulled. And there's one gone in the tray, and there's another one, there's a nice blue one. It was forty-three and a half. And they've laid them all out on a table to dry. And there were none of them that matched. So he'd not had a pair, he'd gone round and had one of each. And the lady said well, that's where they are then. She'd been blaming the machine."
SUBJECT = "a Great Dane that ate forty three socks, seen on an X-ray"
PARTS = {"nucleus": "Onlyahat", "membrane": "Justtheonebiscuit", "cytoplasm": ("Bubbles", "even"), "sky": "Didntfeelathing"}
ORIGIN = {
    "maker": "a living dog who had been off his food",
    "today": "a vet who had to get somebody",
    "needs": "a vet's in Oregon, with a light on the wall",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VET, SOCK, DOG = W.TEAMS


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


def dog(w):
    c = at(0, 740, 280); f = W.unit(at(0.16, -0.42, 0.89)); s, u = hd(w, c, f, (154, 150, 146), 260, (33, 26, 33), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > -0.2 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 34 + f * 128, W.unit(f + s * m * 0.35), u, 52, VET)
        w.part = "ear"; rd(w, [c + s * m * (142 + 20 * k - 1.6 * k * k) + u * (92 + 8 * k - 5.4 * k * k) + f * 10 for k in range(9)], 84, 32, 34, lambda k, *_: W.BLUE if k == 8 else DOG, normal=f)
        lump(w, c + s * m * 42 - u * 62 + f * 142, s, u, f, (56, 60, 52), 32, 28, lambda i, d: DOG, "jowl")
        S = curve([at(200 * m, 640, -10), at(520 * m, 600, -10), at(780 * m, 330, 0), at(840 * m, -60, 10), at(700 * m, -480, 10), at(420 * m, -760, 20)], 640, 960, 20); tube_(w, S, [(0, 122), (0.5, 128), (1, 110)], "body", 38, 13, lambda t, f1, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else DOG, Z)
        A = curve([at(690 * m, 420, 120), at(840 * m, 330, 290), at(800 * m, 150, 440)], 640, 1040, 20); tube_(w, A, [(0, 86), (1, 60)], "leg", 32, 15, lambda t, f1, i, q: DOG, Z); lump(w, A[-1] + at(0, -26, 22), X, Y, Z, (76, 56, 62), 28, 29, lambda i, d: W.BLUE if d[1] < -0.3 else DOG, "paw")
        L = curve([at(520 * m, -700, 120), at(700 * m, -640, 300), at(660 * m, -560, 460)], 640, 1040, 20); tube_(w, L, [(0, 104), (1, 76)], "leg", 34, 15, lambda t, f1, i, q: DOG, Z); lump(w, L[-1] + at(0, 20, 40), X, Y, Z, (74, 92, 48), 32, 30, lambda i, d: W.BLUE if d[2] > 0.5 else DOG, "paw")
    lump(w, c + f * 176 - u * 18, s, u, f, (46, 34, 26), 18, 26, lambda i, d: VET, "nose")


def sock(w, p, a, k, q):
    b = W.unit(np.cross(Z, a))
    for j in range(6):
        for i in range(2):
            w.part = "sock"; w.plate(p + a * 34 * k * (j - 2.5) + b * 34 * k * (i - 0.5), Z, a, (31 * k, 84, 32 * k), W.BLUE if j == 5 or (q % 3 == 0 and j % 2 == 1) else SOCK)
    for j in range(2):
        for i in range(2):
            w.part = "sock"; w.plate(p + a * 34 * k * (i - 2.5) + b * 34 * k * (1.5 + j), Z, a, (31 * k, 84, 32 * k), W.BLUE if j == 1 and q % 2 else SOCK)


def picture(w):                                                            # you couldn't see dog
    for g in range(15):
        a = g / 15 * math.tau; o = X * math.cos(a) + Y * math.sin(a); t = Y * math.cos(a) - X * math.sin(a); sock(w, o * (560 + 22 * (g % 2)) + Z * (170 + 30 * (g % 2)), W.unit(t + o * 0.5 * math.sin(g * 2.0)), 1.0, g)
    for m in (-1, 1):                                                      # she's put it up on the light
        w.part = "frame"; rd(w, [at(700 * m, -640 + 60 * k, 330) for k in range(22) if abs(-640 + 60 * k) < 700], 56, 44, 56, lambda k, *_: W.BLUE if k % 5 == 0 else VET); w.part = "frame"; rd(w, [at(-640 + 61 * k, 670 * m if m < 0 else 560, 330) for k in range(22) if m < 0 or abs(-640 + 61 * k) > 250], 56, 44, 57, lambda k, *_: W.BLUE if k % 5 == 0 else VET)
    slab(w, "table", at(0, -880, 60), X * 1100, Z * 800, 16, 11, ANY, lambda i, j: W.BLUE if i in (0, 15) or j in (0, 10) else VET, 24)
    for q in range(7):                                                     # all laid out to dry
        sock(w, at(-600 + 200 * q, -800, 300 + 60 * (q % 2)) * (0.98 if q in (0, 6) else 1.0), W.unit(at(1, 0.15 * math.sin(q), 0)), 0.72, q)
    h, s = man_(w, at(-940, -330, 60), 330, W.unit(at(0.9, 0.2, 0.3)), VET, VET, "vet")
    for q in range(3):
        w.part = "lamp"; rd(w, [at(760 + 20 * k, 640 + 30 * q, -330) for k in range(7)], 40, 60, 24, W.BLUE if q == 1 else VET)


def build(w):
    dog(w)
    picture(w)
    B.first(w, "eye", "nose", "jowl", "ear", "head", "sock", "paw", "frame", "leg", "body", "vetface", "vet", "lamp", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 740, 1240).tolist(), "target": at(40, 540, 280).tolist(), "fov": 80},
    "socks": {"pos": at(-420, -200, 1080).tolist(), "target": at(-160, -240, 150).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Hedgehog", "Charge"), ("Bee", "Space"))]
HIVES = []
