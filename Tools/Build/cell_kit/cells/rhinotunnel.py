"""A rhinoceros asleep across a road tunnel, and the core's the light at the end of it.

They've all turned their engines off. It seemed rude.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rhinotunnel"
SEED = 2161
NAME = "It Is Warm and It Is Dry and It Has Lights On"
DESCRIPTION = "Looking down a road tunnel with a rhinoceros asleep in it, right across both lanes, and the core's the light at the end. It was raining. It's found a very long cave with the heating on, and it's got little lights down the both sides. It's had a look along it, and it's lain down on the join. And the first one's stopped, and it was a bus. And they've put their hazards on. And somebody's gone to peep, and somebody else has gone, don't. So it's very quiet, there's four hundred cars in there. There's people talking that have lived next door for years. There's a lady gone down the row with a cake. And it's snoring, and it goes along the tiles, and you can feel it in your feet. The road was shut for six hours. They've put it on a blue sign. It says rest area."
SUBJECT = "a rhinoceros asleep in a road tunnel holding up the traffic"
PARTS = {"nucleus": "Bronchi", "membrane": "Roots", "cytoplasm": ("Spark", "even"), "sky": "Tube"}
ORIGIN = {
    "maker": "a living rhinoceros that's lain down on the join",
    "today": "a lady with a cake",
    "needs": "a road under a hill",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TUNNEL, CARS, RHINO = W.TEAMS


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



def rhino(w):
    """on the join"""
    cw = lambda t, a, i, q: W.BLUE if i % 8 == 0 or (i % 8 == 4 and q % 5 == 0) else RHINO
    P = curve([at(-760, -330, 60), at(-600, -430, 200), at(-260, -540, 290), at(140, -560, 310), at(440, -460, 330)], 600, 900, 20); tube_(w, P, [(0, 130), (0.25, 214), (0.65, 236), (1, 186)], "body", 54, 14, cw, Y)
    c = at(620, -330, 400); f = W.unit(at(0.74, 0.02, 0.62)); N = curve([at(430, -440, 330), at(540, -380, 370)], 560, 900, 18); tube_(w, N, [(0, 178), (1, 140)], "neck", 46, 20, cw, Z); s, u = hd(w, c, f, (128, 130, 146), 180, (36, 28, 36), lambda i, d: RHINO)
    for g in range(5):
        R = 112 - 5 * g + (10 if g > 3 else 0)
        for i in range(14):
            a = i / 14 * math.tau; o = s * math.cos(a) * 0.92 + u * math.sin(a); p = c + f * (96 + 34 * g) - u * 10 + o * R; w.part = "muzzle"; w.plate(p, W.unit(o), f, (math.tau * R / 14 * 0.88, 28, 32), W.BLUE if g == 4 else RHINO)
    for h0, n, k in ((210, 7, 1.0), (80, 4, 0.66)):
        for j in range(n):
            p = c + f * (h0 + 5 * j - 1.2 * j * j) + u * (112 + 38 * j); r = 46 * k * (1 - j / (n + 0.6))
            for i in range(6):
                a = i / 6 * math.tau; o = s * math.cos(a) + f * math.sin(a); w.part = "horn"; w.plate(p + o * r, o, u, (max(18, r * 0.95), 26, 36), W.BLUE)
    for m in (-1, 1):
        for k in range(5):                                                 # fast asleep
            w.part = "eye"; w.plate(c + s * m * (118 + 3 * math.sin(k / 4 * math.pi)) + f * (40 + 19 * k) + u * (36 - 15 * math.sin(k / 4 * math.pi)), W.unit(s * m + f * 0.5), u, (20, 34, 15), TUNNEL)
        w.part = "ear"; rd(w, [c + s * m * (80 + 14 * k) + u * (108 + 34 * k) - f * (40 + 6 * k) for k in range(4)], 58, 30, 34, lambda k, *_: W.BLUE if k == 3 else RHINO, taper=lambda t: 1.1 - 0.7 * abs(t - 0.4), normal=f)
    for x, z, d in ((-420, 560, -1), (300, 640, 1)):                       # feet out in front
        L = curve([at(x, -580, 420), at(x + 70 * d, -640, z + 20), at(x + 110 * d, -680, z + 170)], 560, 1080, 18); tube_(w, L, [(0, 110), (1, 80)], "leg", 40, 20, lambda t, a, i, q: W.BLUE if t > 0.86 else cw(t, a, i, q), Y)
    w.part = "tail"; rd(w, curve([at(-820, -270, 40), at(-880, -120, 60), at(-840, 20, 90)], 560, 1080, 34), 30, 32, 33, lambda k, *_: W.BLUE if k > 6 else RHINO)
    for q in range(4):                                                     # it goes along the tiles
        a0 = 0.5 * q; b = at(760 - 60 * q, 80 + 150 * q, 520 - 130 * q); k = 46 + 16 * q
        for t in range(9):
            zz = [(-1, 1), (-0.33, 1), (0.33, 1), (1, 1), (0.33, 0.33), (-0.33, -0.33), (-1, -1), (0, -1), (1, -1)][t]; w.part = "snore"; p = b + at(-zz[0] * k, zz[1] * k, 0)
            if np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (k * 0.6, 28, 24), W.BLUE)


def tunnel(w):
    """with the heating on"""
    for g in range(9):
        z = 560 - 150 * g; R = min(930, math.sqrt(max(0, 1085 ** 2 - z * z)))
        for i in range(40):
            a = math.radians(-32 + 244 * (i + 0.5 * (g % 2)) / 40); o = at(math.cos(a), math.sin(a), 0); p = o * R + Z * z; w.part = "tile"
            lamp = i in (12, 13, 26, 27)
            if np.linalg.norm(p) < 1105:
                w.plate(p, o, Z, (math.radians(244) * R / 40 * 0.88, 30 if lamp else 9, 132), W.BLUE if lamp or i % 13 == 0 else TUNNEL)
    for i in range(-7, 8):
        for g in range(9):
            p = at(108 * i, -800, 560 - 140 * g); w.part = "road"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, Z, (98, 9, 128), W.BLUE if i == 0 and g % 2 else TUNNEL)


def car(w, c, o, k, tag="car"):
    g = np.cross(Y, o)
    for i in range(-3, 4):
        top = (34, 52, 104, 112, 104, 50, 38)[i + 3] * k
        for m in (-1, 1):
            w.part = tag; w.plate(c + o * 44 * k * i + g * 62 * k * m, g * m, Y, (39 * k, 28, 54 * k), CARS)
            if abs(i) < 2:
                w.plate(c + o * 44 * k * i + g * 52 * k * m + Y * 62 * k, W.unit(g * m + Y * 0.4), Y, (39 * k, 26, 46 * k), W.BLUE)
        w.plate(c + o * 44 * k * i + Y * top, W.unit(Y + o * 0.2 * i), o, (100 * k, 28, 40 * k), CARS)
    for m in (-1, 1):
        w.part = "headlamp"; w.plate(c + o * 160 * k + g * 40 * k * m + Y * 6, o, Y, (34 * k, 30, 30 * k), W.BLUE)


def traffic(w):
    for x, z, k in ((-560, -480, 1.0), (-250, -560, 1.0), (250, -560, 1.0), (560, -480, 1.0), (-400, -790, 0.9), (400, -790, 0.9)):
        car(w, at(x, -590 if abs(z) < 600 else -500, z), Z, k)
    for x, z in ((-640, 640), (120, 830)):
        car(w, at(x, -680 if x > 0 else -560, z), Z * -1, 0.9)
    man_(w, at(-880, -560, 300), 300, W.unit(at(0.8, 0.3, 0.4)), CARS, W.BLUE, "lady"); ro_(w, "cake", at(-790, -380, 420), Y, X, 44, 9, 34, 50, lambda i: W.BLUE if i % 2 else CARS)


def build(w):
    rhino(w)
    traffic(w)
    tunnel(w)
    B.first(w, "eye", "horn", "muzzle", "ear", "head", "neck", "leg", "body", "tail", "snore", "headlamp", "car", "ladyface", "cake", "lady", "tile", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 40, 1470).tolist(), "target": at(40, -120, 0).tolist(), "fov": 84},
    "side": {"pos": at(820, 260, 1080).tolist(), "target": at(60, -120, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hare", "Space"))]
HIVES = []
