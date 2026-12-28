"""Looking down a pipe under a motorway, with a coyote on one side of the core and a badger on the other, both of them looking at you.

The coyote's been jumping about at the end. It wants it to hurry up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "coyotebadger"
SEED = 1906
NAME = "One of Them Is Good at Digging"
DESCRIPTION = "There's a motorway in California and there's a pipe goes under it, and somebody's put a camera in. It's for counting what goes through. And there's a coyote. And it's stood there at the end and it's bouncing. It's looking back, and it's bouncing, and it's wagging its tail. And you think, what's it waiting for. And there's a badger. It comes round the corner, it's not hurrying, it's built like a footstool. And they've gone off up the pipe together. Because one of them can run, and one of them can dig, and there's something lives down a hole that hasn't thought about that. They're not supposed to get on."
SUBJECT = "coyote and American badger travelling and hunting together through a culvert"
PARTS = {"nucleus": "Thatsafoul", "membrane": "Halfofhimishome", "cytoplasm": ("Paw", "even"), "sky": "Hehasseenyou"}
ORIGIN = {
    "maker": "a living badger who is not hurrying",
    "today": "somebody who put a camera in to count things",
    "needs": "a pipe under a motorway in California",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BADGER, PIPE, COYOTE = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k

def coyote(w):
    P = curve([at(-780, 60, -640), at(-760, 90, -330), at(-720, 150, 0), at(-660, 330, 180), at(-610, 470, 270)], 600, 1000, 18); tube_(w, P, [(0, 150), (0.4, 180), (0.7, 150), (1, 116)], "body", 42, 12, fur(COYOTE), Y)
    c = at(-580, 560, 330); f = W.unit(at(0.28, -0.20, 0.94)); s, u = hd(w, c, f, (136, 122, 136), 230, (31, 26, 31), lambda i, d: COYOTE)
    snout_(w, c, s, u, f, 66, 6, 7, 118, 27, 30, lambda g, i: W.BLUE if i in (6, 7, 8) or g == 5 else COYOTE, k=10); lump(w, c + f * 306 - u * 44, s, u, f, (32, 26, 24), 11, 28, lambda i, d: PIPE, "nose", 34)
    for j in range(3):
        w.part = "tongue"; w.plate(c + f * (270 + 6 * j) - u * (104 + 36 * j), f, u, (44 - 6 * j, 36, 33), BADGER)
    for m in (-1, 1):
        eye_(w, c + s * m * 64 + u * 42 + f * 112, W.unit(f + s * m * 0.5), u, 42, PIPE)
        for j in (-1, 0, 1):                                               # both ears up
            w.part = "ear"; b = c + s * m * 88 + u * 96; rd(w, [b + (u + s * m * 0.26) * 38 * k + s * j * (42 - 11 * k) for k in range(5 if j == 0 else 3)], 44, 32, 37, lambda k, *_, j=j: W.BLUE if j == 0 and k < 3 else COYOTE, normal=f)
    for q, (x, z) in enumerate(((-560, 130), (-800, 130), (-660, -520), (-860, -520))):
        L = curve([at(x, 40, z), at(x + 10, -200, z + 30), at(x + 40, -500, z + 20)], 560, 1050, 18); tube_(w, L, [(0, 78), (0.5, 48), (1, 50)], "leg", 30, 26, lambda t, a, i, q: W.BLUE if t > 0.84 else COYOTE, Z)
    for j in range(-2, 3):                                                 # it's wagging its tail
        w.part = "brush"; rd(w, [at(-740 + 46 * k, 160 + 66 * k - 3 * k * k, -690 + 12 * k) + Y * j * 41 for k in range(9)], 40, 30, 64, lambda k, *_: W.BLUE if k > 6 else COYOTE, normal=Z)


def badger(w):
    P = curve([at(720, -330, -560), at(740, -270, -330), at(700, -280, -60), at(640, -300, 160)], 600, 1000, 18); tube_(w, P, [(0, 170), (0.4, 250), (0.8, 210), (1, 150)], "bbody", 42, 24, fur(BADGER), Y)
    c = at(600, -290, 330); f = W.unit(at(-0.30, 0.12, 0.94)); s, u = hd(w, c, f, (146, 112, 150), 220, (31, 32, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.32 or 0.66 < abs(d[0]) < 0.82 else BADGER, "bhead")
    snout_(w, c, s, u, f, 76, 9, 5, 128, 27, 18, lambda g, i: W.BLUE if i in (2, 3) else BADGER, "bmuzzle", k=10); lump(w, c + f * 268 - u * 28, s, u, f, (42, 32, 26), 13, 28, lambda i, d: PIPE, "nose", 34)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 56 + f * 172, W.unit(f + s * m * 0.5), u, 50, PIPE); lump(w, c + s * m * 134 + u * 62 - f * 20, s, u, f, (36, 40, 24), 13, 28, lambda i, d: W.BLUE if d[1] > 0.4 else BADGER, "bear", 30)
        A = curve([at(660 + 170 * m, -430, 60), at(640 + 200 * m, -560, 170), at(620 + 190 * m, -620, 330)], 620, 1050, 18); tube_(w, A, [(0, 96), (1, 74)], "bleg", 34, 28, fur(BADGER, 7), Z)
        for j in range(4):                                                 # one of them can dig
            w.part = "claw"; rd(w, [A[-1] + at(30 * (j - 1.5), 10 - 9 * k * k, 56 + 34 * k) for k in range(4)], 22, 36, 34, W.BLUE)


def pipe(w):
    for q in range(12):
        z = -850 + 142 * q; R = 870 if q < 11 else 840; n = 58
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); p = o * R + Z * z; w.part = "pipe"
            if 600 < np.linalg.norm(p) < 1085:
                w.plate(p, o, Z, (math.tau * R / n * 0.92, 9, 126 if q % 3 else 60), W.BLUE if q % 3 == 0 else PIPE)
    for q in range(15):                                                    # some water in the bottom
        w.part = "puddle"; p = at(60 * math.sin(q * 1.7), -790, -640 + 92 * q)
        if np.linalg.norm(p) < 1060:
            w.plate(p, Y, Z, (230 + 60 * math.sin(q), 26, 60), W.BLUE)
    for k in range(3):                                                     # somebody's put a camera in
        w.part = "camera"; hoop_(w, at(0, 740, 330 + 40 * k), X, Y, 62 - 8 * k, "camera", 38, 34, lambda i, k=k: W.BLUE if k == 1 else BADGER, 600)


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def build(w):
    coyote(w)
    badger(w)
    big_(w, at(600, -290, 330), 1.35, "bhead", "bmuzzle", "bear"); big_(w, at(-580, 560, 330), 1.18, "head", "muzzle", "ear", "tongue")
    pipe(w)
    B.first(w, "nose", "eye", "tongue", "ear", "bear", "muzzle", "bmuzzle", "head", "bhead", "claw", "leg", "bleg", "brush", "body", "bbody", "camera", "puddle", "pipe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "coyote": {"pos": at(-120, 640, 1300).tolist(), "target": at(-480, 420, 240).tolist(), "fov": 76},
    "badger": {"pos": at(330, -60, 1290).tolist(), "target": at(520, -260, 260).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
