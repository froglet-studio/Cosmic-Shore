"""A stoat come out of a letterbox and gone all the way round the doorknob, which is the core, with a letter in its mouth.

It's addressed to the last people.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stoatdoor"
SEED = 1908
NAME = "It Says It Is for the People Before"
DESCRIPTION = "There's a postman and he's got a parcel, and he's gone up a path to a farm. And there's nobody in. And he's bent down to put the card through. And the flap's gone up. And there's a face. It's a stoat. It's come out, and there's more of it, and it's come out some more, it's right round the doorknob. And it's took the card off him. And it's had a read of it. And it's looked at him. And he's said, is there anybody in. And it's gone back in, all of it, it went for ages. And the flap's gone down. And then it's come up again a little bit. And there's the card. It's been signed for."
SUBJECT = "stoat putting its head out of a letterbox to meet the postman"
PARTS = {"nucleus": "Peel", "membrane": "Halfofhimishome", "cytoplasm": ("Splinter", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living stoat who has signed for it",
    "today": "a postman who only bent down",
    "needs": "the front door of a farm with nobody in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DOOR, LETTER, STOAT = W.TEAMS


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

def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def stoat(w):
    A = np.linspace(math.radians(-92), math.radians(196), 66); P = [at(0, -690, -430), at(0, -680, -300), at(0, -660, -160)] + [ring_(a, 640, 90 + 130 * min(1, (i / 30))) for i, a in enumerate(A)]
    P = W.resample(np.array(P), 18); tube_(w, P, [(0, 104), (0.4, 122), (0.8, 116), (1, 88)], "body", 36, 24, lambda t, a, i, q: W.BLUE if math.sin(a) > 0.55 or (3 * i + 5 * q) % 17 == 0 else STOAT, Z)
    c = ring_(math.radians(209), 660, 330); f = W.unit(ring_(math.radians(209) + 1.57, 0.55) + Z * 0.84); s, u = hd(w, c, f, (128, 108, 136), 220, (30, 26, 30), lambda i, d: W.BLUE if d[1] < -0.45 else STOAT)
    snout_(w, c, s, u, f, 70, 9, 4, 114, 25, 20, lambda g, i: W.BLUE if i in (5, 6, 7, 8) else STOAT, k=10); lump(w, c + f * 218 - u * 22, s, u, f, (28, 22, 22), 9, 27, lambda i, d: DOOR, "nose", 32)
    for m in (-1, 1):
        eye_(w, c + s * m * 64 + u * 34 + f * 104, W.unit(f + s * m * 0.6), u, 44, DOOR); e = c + s * m * 96 + u * 82 - f * 10
        for i in range(9):
            a = i / 9 * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(e + v * 36, f, v, (24, 32, 38), W.BLUE if i % 3 == 0 else STOAT)
        for j in range(3):
            w.part = "whisker"; rd(w, [c + f * 190 - u * (20 + 8 * j) + s * m * (54 + 32 * k) + u * (j - 1) * 15 * k for k in range(4)], 7, 12, 30, W.BLUE)
        for g, a in enumerate((168, 20)):
            b = ring_(math.radians(a), 640, 220); v = W.unit(ring_(math.radians(a + 40 * m), 1) * (0.5 * m) + Z * 0.7); L = [b + v * (70 + 30 * k) for k in range(4)]; w.part = "paw"; rd(w, L, 48, 46, 31, lambda k, *_: W.BLUE if k == 3 else STOAT)
    a = c + f * 200 - u * 74                                                # and it's took the card off him
    patch_(w, a - u * 60, s, u, W.unit(f), 6, 4, 46, "card", lambda i, j: W.BLUE if (i == 0 and j == 3) or (j == 1 and 1 < i < 5) else LETTER, 40)


def door(w):
    for i in range(-7, 8):
        for j in range(-9, 10):
            p = at(104 * i, 104 * j, -480); w.part = "door"
            if abs(i) > 6 or np.linalg.norm(p) > 1080 or (j == -6 and abs(i) < 3):
                continue
            pan = abs(abs(i) - 3) < 2 and (abs(j - 5) < 3 or abs(j + 2) < 3); w.plate(p + Z * (26 if pan else 0), Z, Y, (100, 14, 100), W.BLUE if abs(i) in (1, 5) and abs(j) in (2, 8) else DOOR)
    for m in (-1, 1):
        w.part = "frame"; rd(w, [p for p in (at(760 * m, 62 * k, -400) for k in range(-12, 13)) if np.linalg.norm(p) < 1080], 96, 60, 58, lambda k, *_: W.BLUE if k % 5 == 0 else LETTER, normal=Z)
        w.part = "slot"; rd(w, [at(-300 + 60 * k, -640 + 90 * m, -400) for k in range(11)], 50, 50, 56, lambda k, *_: W.BLUE if k in (0, 10) else LETTER)
    w.part = "flap"; rd(w, [at(-240 + 60 * k, -500, -330) for k in range(9)], 34, 90, 56, LETTER, normal=Z)
    for z in (-210, -290, -370):
        hoop_(w, Z * z, X, Y, 480 if z > -300 else 520, "plate", 72, 30, lambda i, z=z: W.BLUE if z == -290 else LETTER, 440)


def path(w):
    for g in range(3):                                                     # the step
        for i in range(-7, 8):
            p = at(112 * i, -770 - 56 * g, -260 + 190 * g); w.part = "step"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (106, 40, 172), W.BLUE if (i + g) % 4 == 0 else DOOR)
    for q in range(2):                                                     # nobody's had the milk in
        for g in range(5):
            R = (56, 58, 56, 38, 30)[g]; hoop_(w, at(560 + 140 * q, -690 + 48 * g, 60 + 60 * q), X, Z, R, "milk", 46, 34, lambda i, g=g: LETTER if g == 4 else W.BLUE, 600)
    man_(w, at(-860, -560, -60), 380, W.unit(at(0.4, 0.75, -0.2)), LETTER, STOAT, "postman")
    for m in (-1, 1):                                                      # and roses up it
        w.part = "stem"; T = [at((900 + 30 * math.sin(k)) * m, -420 + 60 * k, -160) for k in range(16)]; rd(w, [p for p in T if np.linalg.norm(p) < 1070], 32, 32, 60, DOOR)
        for k in range(1, 15, 2):
            if 600 < np.linalg.norm(T[k]) < 1040:
                lump(w, T[k] + at(-50 * m, 10, 60), X, Y, Z, (52, 52, 40), 17, 32, lambda i, d, k=k: W.BLUE if d[2] > 0.7 else STOAT if k % 4 == 1 else LETTER, "rose", 28)


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def build(w):
    stoat(w)
    big_(w, ring_(math.radians(209), 660, 330), 1.42, "head", "muzzle", "nose", "eye", "ear", "whisker", "card")
    door(w)
    path(w)
    B.first(w, "nose", "eye", "whisker", "card", "ear", "muzzle", "head", "paw", "body", "flap", "slot", "plate", "milk", "rose", "stem", "postmanface", "postman", "frame", "step", "door")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-560, -60, 1270).tolist(), "target": at(-420, -260, 320).tolist(), "fov": 72},
    "slot": {"pos": at(420, -480, 1140).tolist(), "target": at(0, -560, -160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Foxglove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Butterfly", "Charge"), ("Bee", "Space"))]
HIVES = []
