"""An elephant on one end of a see-saw, and the core's what the plank goes over.

There's a duck on the other end. It's been very patient.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephantseesaw"
SEED = 2115
NAME = "It Is the Duck's Turn to Be Down"
DESCRIPTION = "An elephant sat on one end of a see-saw, and a duck on the other, and the core's the middle, that the plank goes over. It's the park, it's behind the swings. They've been on it since dinner time. It hasn't gone. It went the once, when the elephant got on. And the duck's stayed up there. It's got a very good view, it can see its own house. And the elephant's given a bit of a push with its feet, and it's come up about an inch, and it's gone back down. And it's looked up the plank at the duck. And the duck's looked down. And it's said, is it my turn yet. And the elephant's had a think. It's a fair person. It's said, you'll have to jump."
SUBJECT = "An elephant and a duck on a playground see-saw"
PARTS = {"nucleus": "Windcups", "membrane": "Cilia", "cytoplasm": ("Clover", "even"), "sky": "Parasol"}
ORIGIN = {
    "maker": "a living elephant who's a fair person",
    "today": "a duck who's been very patient",
    "needs": "a park with a see-saw behind the swings",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, PLANK, ELEPHANT = W.TEAMS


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


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



G = math.radians(24); ALONG = at(math.cos(G), -math.sin(G), 0); OVER = at(math.sin(G), math.cos(G), 0)      # down to the elephant's end


def seesaw(w):
    for i in range(-11, 12):
        for g in range(-2, 3):
            p = OVER * 480 + ALONG * 86 * i + Z * 74 * g; w.part = "plank"
            if np.linalg.norm(p) < 1118:
                w.plate(p, OVER, ALONG, (66, 26, 80), W.BLUE if i in (-8, 5) else PLANK)
    for x, tag in ((-700, "grip"), (330, "grip")):
        o = OVER * 510 + ALONG * x; w.part = tag; rd(w, [o + OVER * 44 * k for k in range(4)], 30, 34, 42, PARK); rd(w, [o + OVER * 176 + Z * 40 * k for k in range(-3, 4)], 34, 34, 38, PARK)
    for m in (-1, 1):                                                      # what it goes over
        for z in (-300, 300):
            w.part = "leg"; rd(w, [at(m * (70 + 58 * k), 330 - 116 * k, z * (1.25 + 0.03 * k)) for k in range(9)], 66, 44, 124, lambda k, *_: W.BLUE if k % 4 == 3 else PLANK)


def elephant(w):
    """it's said, you'll have to jump"""
    b = OVER * 500 + ALONG * 610
    P = curve([b + at(130, 60, -60), b + at(130, 170, -60), b + at(80, 290, -40), b + at(10, 380, 0)], 500, 1085, 18); tube_(w, P, [(0, 200), (0.35, 224), (0.8, 180), (1, 130)], "body", 56, 26, lambda t, a, i, q: W.BLUE if (i * 2 + q * 5) % 17 == 0 else ELEPHANT, Z)
    c = b + at(-190, 470, 170); f = W.unit(at(-0.40, -0.06, 0.92)); s, u = hd(w, c, f, (134, 146, 140), 180, (36, 32, 36), lambda i, d: ELEPHANT)
    for m in (-1, 1):
        eye_(w, c + s * m * 118 + u * 24 + f * 84, W.unit(s * m + f * 0.7), u, 48, PARK)
        for r in range(5):                                                 # ears like two doors
            for k in range(-3, 4):
                x = (r - 1.6) / 2.6; y = k / 3.3; w.part = "ear"; p = c + s * m * (170 + 58 * r) + u * (56 * k - 10 * r) - f * (30 + 12 * r); e = x * x + y * y
                if e < 1.05 and np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(f - s * m * 0.3), u, (52, 34, 50), ELEPHANT if e > 0.62 else W.BLUE)
        w.part = "tusk"; rd(w, [c + f * (136 + 40 * k) + s * m * 66 - u * (70 - 7 * k * k) for k in range(4)], 34, 34, 40, W.BLUE)
        L = curve([b + at(-20, 120, 180 * m), b + at(-220, 110, 210 * m), b + at(-330, -10, 230 * m)], 500, 1090, 17); tube_(w, L, [(0, 108), (1, 88)], "limb", 42, 24, lambda t, a, i, q: W.BLUE if t > 0.88 else ELEPHANT, OVER)
    T = curve([c + f * 130 - u * 20, c + f * 210 - X * 120 - u * 90, c + f * 170 - X * 300 - u * 50, c + f * 130 - X * 370 + u * 110], 484, 1110, 17); tube_(w, T, [(0, 66), (1, 32)], "trunk", 32, 28, lambda t, a, i, q: W.BLUE if i % 4 == 0 else ELEPHANT, s)


def duck(w):
    """it's got a very good view"""
    b = OVER * 610 - ALONG * 760; f = W.unit(ALONG + Z * 0.5); s = W.unit(np.cross(Y, f)); u = np.cross(f, s)
    lump(w, b, s, u, f, (84, 74, 124), 76, 34, lambda i, d: W.BLUE if d[1] < -0.3 else PARK, "duck", 30); h = b + f * 112 + u * 116; lump(w, h, s, u, f, (56, 56, 60), 34, 28, lambda i, d: PARK, "duckhead", 28)
    w.part = "duckbill"; rd(w, [h + f * (70 + 26 * k) - u * 8 for k in range(3)], 56, 26, 27, ELEPHANT, normal=u)
    for m in (-1, 1):
        eye_(w, h + s * m * 48 + f * 20 + u * 16, W.unit(s * m + f * 0.4), u, 30, ELEPHANT, "duckeye"); w.part = "duckwing"
        for k in range(4):
            w.plate(b + s * m * 94 - f * (-50 + 50 * k) + u * (10 + 10 * k), W.unit(s * m + u * 0.4), f, (62, 26, 52), W.BLUE if k % 2 else PARK)
    for k in range(3):
        w.part = "duckwing"; w.plate(b - f * (130 + 28 * k) + u * (20 + 24 * k), u, f, (70 - 18 * k, 26, 30), PARK)


def park(w):
    floor_(w, -720, PARK, "grass", 830, 8)
    for q, a0 in enumerate((214, 262, 310)):                               # it's behind the swings
        a = math.radians(a0); o = at(880 * math.cos(a), 0, 880 * math.sin(a)); s = at(-math.sin(a), 0, math.cos(a))
        for m in (-1, 1):
            w.part = "swing"; rd(w, [o + s * m * (150 - 9 * k) + Y * (-640 + 88 * k) for k in range(12)], 34, 32, 80, W.BLUE)
            rd(w, [o * 0.96 + s * m * 52 + Y * (-250 + 66 * k) for k in range(9)], 14, 22, 56, PLANK)
        rd(w, [o + s * 50 * k + Y * 350 for k in range(-2, 3)], 40, 36, 48, W.BLUE); w.part = "seat"; w.plate(o * 0.96 - Y * 300, Y, s, (70, 34, 120), PLANK)


def build(w):
    elephant(w)
    duck(w)
    seesaw(w)
    park(w)
    big_(w, OVER * 610 - ALONG * 760, 1.12, "duck", "duckhead", "duckbill", "duckeye", "duckwing")
    B.first(w, "eye", "tusk", "trunk", "ear", "head", "limb", "body", "duckeye", "duckbill", "duckhead", "duckwing", "duck", "grip", "plank", "leg", "seat", "swing", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 460, 1440).tolist(), "target": at(40, 200, 0).tolist(), "fov": 82},
    "duck": {"pos": at(-900, 700, 980).tolist(), "target": at(120, 280, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Squirrel", "Space"))]
HIVES = []
