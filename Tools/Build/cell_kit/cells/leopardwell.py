"""Looking straight down a well with a leopard in it going round the core, and it's found the ladder.

Everybody's gone in and shut the door.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "leopardwell"
SEED = 1944
NAME = "They Have Let It a Ladder Down and They Have All Run"
DESCRIPTION = "There's a village in India and there's a well. And there's a noise coming out of it in the morning. So the lady's looked over, and there's a leopard. It's swimming round. It's been after a cat. And it's looked up at her. And there's soon forty people looking down, and it's looking up, and somebody's chucked it a tyre. So it's sat on the tyre. And they've had a talk about it. And they've got the long ladder, and they've tied it on, and they've let it down. And then somebody's thought. And they've all looked at the ladder. And they've all gone. You never heard so many doors. And it's come up very careful, one foot and then another foot. And it's looked over the top. And there's nobody there. And there's the cat."
SUBJECT = "leopard fallen in a well rescued with a ladder by Indian villagers"
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Foam", "cytoplasm": ("Drop", "even"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "a living leopard who has found the ladder",
    "today": "forty people, looking down",
    "needs": "a well in a village in India",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WELL, VILLAGER, LEOPARD = W.TEAMS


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

def leopard(w):
    P = W.resample(np.array([ring_(math.radians(-150 + 205 * t), 690, -330 + 560 * t) for t in np.linspace(0, 1, 60)]), 18)
    tube_(w, P, [(0, 110), (0.25, 150), (0.6, 136), (0.9, 140), (1, 104)], "body", 44, 26, lambda t, a, i, q: W.BLUE if (2 * i + 5 * q) % 9 == 0 else LEOPARD, Z)
    T = curve([P[0], ring_(math.radians(-175), 730, -390), ring_(math.radians(-210), 790, -330), ring_(math.radians(-236), 760, -220), ring_(math.radians(-250), 660, -180)], 560, 1000, 18); tube_(w, T, [(0, 60), (1, 44)], "tail", 30, 24, lambda t, a, i, q: W.BLUE if i % 4 == 0 or t > 0.93 else LEOPARD, Z)
    c = ring_(math.radians(70), 650, 370); f = W.unit(Z * 0.93 - Y * 0.28 - X * 0.12); s, u = hd(w, c, f, (136, 126, 126), 230, (31, 27, 31), lambda i, d: W.BLUE if i % 6 == 0 else LEOPARD)
    snout_(w, c, s, u, f, 70, 8, 3, 112, 27, 26, lambda g, i: W.BLUE if g == 2 else LEOPARD, k=11); w.part = "nose"; w.plate(c + f * 196 - u * 6, f, u, (60, 40, 40), VILLAGER)
    for m in (-1, 1):
        eye_(w, c + s * m * 62 + u * 34 + f * 112, W.unit(f + s * m * 0.3), u, 46, WELL); lump(w, c + s * m * 104 + u * 100 - f * 10, s, u, f, (44, 44, 28), 16, 29, lambda i, d: VILLAGER if d[2] > 0.3 else LEOPARD, "ear", 28)
        for j in range(3):
            w.part = "whisker"; rd(w, [c + f * 140 - u * (26 + 15 * j) + s * m * (62 + 32 * g) for g in range(5)], 7, 12, 31, W.BLUE)
    for a0, z0, a1, z1 in ((34, 180, 78, 330), (46, 230, 100, 250), (-140, -260, -108, -390), (-118, -190, -84, -330)):      # one foot, and then another foot
        L = curve([ring_(math.radians(a0), 740, z0), ring_(math.radians((a0 + a1) / 2), 850, (z0 + z1) / 2 + 30), ring_(math.radians(a1), 820, z1)], 600, 1000, 18)
        tube_(w, L, [(0, 84), (0.7, 54), (1, 62)], "leg", 32, 22, lambda t, a, i, q: VILLAGER if t > 0.9 else W.BLUE if (i + 2 * q) % 7 == 0 else LEOPARD, Z)


def well(w):
    for g, z in enumerate(range(420, -600, -146)):
        R = min(960, 1030 * math.sqrt(max(0.05, 1 - (z / 1130) ** 2))); n = 30
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; w.part = "stone"; w.plate(ring_(a, R, z), W.unit(ring_(a, 1)), Z, (math.tau * R / n * 0.9, 13, 128), W.BLUE if (i * 5 + g * 3) % 8 == 0 else WELL)
    for r in (120, 240, 360, 480, 600):
        n = max(6, int(math.tau * r / 112))
        for i in range(n):
            a = i / n * math.tau; w.part = "water"; w.plate(ring_(a, r, -740 + 10 * math.sin(3 * a)), Z, W.unit(ring_(a, 1)), (math.tau * r / n * 0.9, 8, 104), W.BLUE if (r // 120) % 2 else WELL)
    for m in (-1, 1):                                                      # they've got the long ladder
        w.part = "rail"; rd(w, [p for p in (at(-60 + 120 * m, 880 - 0.00012 * z * z, z) for z in range(-600, 610, 56)) if np.linalg.norm(p) < 1085], 62, 74, 53, lambda k, *_: W.BLUE if k % 6 == 0 else VILLAGER)
    for z in range(-560, 580, 112):
        w.part = "rung"; rd(w, [p for p in (at(-60 + 40 * k, 870 - 0.00012 * z * z, z) for k in range(-2, 3)) if np.linalg.norm(p) < 1085], 60, 74, 39, VILLAGER)
    for i in range(17):                                                    # there's forty people looking down
        a = math.radians(128 + 280 * i / 16); c = ring_(a, 850, 600); o = W.unit(ring_(a, 1)); s = np.cross(o, Z)
        lump(w, c, s, o, Z, (74, 78, 64), 40, 32, lambda i, d: VILLAGER, "face", 44); w.part = "eyes"
        for m in (-1, 1):
            w.plate(c - o * 46 + s * m * 26 + Z * 50, W.unit(Z - o), s, (26, 28, 26), W.BLUE)
    c = ring_(math.radians(236), 560, -300); ro_(w, "tyre", c, W.unit(Z + Y * 0.3), X, 104, 14, 56, 60, lambda i: W.BLUE if i % 5 == 0 else VILLAGER)


def build(w):
    leopard(w)
    well(w)
    B.first(w, "nose", "eye", "muzzle", "whisker", "ear", "head", "leg", "tail", "body", "eyes", "face", "rung", "rail", "tyre", "stone", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 680, 1040).tolist(), "target": at(200, 560, 330).tolist(), "fov": 76},
    "round": {"pos": at(-300, -420, 1000).tolist(), "target": at(-60, -200, -200).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
