"""A coat button as big as a pond, with its four holes and the thread through, and there's a bee stood on it, and the core's in the middle.

It's been in all four of them. There's nothing in there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beebutton"
SEED = 2254
NAME = "It Has Tried All Four and It Is Going to Have a Word"
DESCRIPTION = "A big round button off a yellow coat, with a rim on it, and four holes, and a cross of thread going through, and the core where it crosses, and a bee on the edge of it looking down a hole. It was the colour. You'd have thought the same. It was the biggest flower on the bus. And it's gone in the first one, and it's a coat. It's gone in the second one, and it's the same coat. And there's a lady in it, and she's not breathing. She's got to get off at the library. And it's come out of the fourth one, and it's sat down, and it's wiped its feet, and it's gone all along the front. There's six of them. And it's gone home and it's done the dance, and it's a very odd dance, it's got a bus in it. And nine hundred of them were at the stop in the morning. She's bought a zip. They think it's gone over."
SUBJECT = "A bee on a coat button with four holes that it took for a flower."
PARTS = {"nucleus": "Rootball", "membrane": "Veins", "cytoplasm": ("Petal", "even"), "sky": "Downtown"}
ORIGIN = {
    "maker": "a living bee that thought it was a flower",
    "today": "a lady who's got to get off at the library",
    "needs": "a bus with a seat by the window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BUTTON, THREAD, BEE = W.TEAMS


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
        e = c + W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110 * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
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



def mask_(w, tag, look, zf, kx=1.0, ky=1.0, R0=452, R1=960, step=46, wide=48, th=24):
    """a great big face, all the way round the core: look(x, y) says the colour, or nothing at all; zf(r) how far it comes out"""
    r = R0
    while r <= R1:
        n = int(math.tau * r / wide)
        for i in range(n):
            a = (i + 0.5 * (int(r / step) % 2)) / n * math.tau; x, y = r * kx * math.cos(a), r * ky * math.sin(a); C = look(x, y)
            p = at(x, y, zf(r)); o = at(math.cos(a), math.sin(a), 0); w.part = tag
            if C is not None and 486 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(Z + o * (zf(r - 20) - zf(r + 20)) / 40), o, (math.tau * r / n * 0.90 * (kx + ky) / 2, th, step * 0.90), C)
        r += step


def bigeye_(w, c, r, ring, dark, tag="eye", squint=1.0):
    """one eye: a rim, a colour, and a dark middle with a light in it"""
    for rr, k, C, d in ((1.0, 22, ring, 0), (0.70, 15, dark, 12), (0.36, 8, dark, 20)):
        for i in range(k):
            a = i / k * math.tau; w.part = tag; w.plate(c + at(r * rr * math.cos(a), r * rr * squint * math.sin(a), d), Z, X * math.cos(a) + Y * math.sin(a), (math.tau * r * rr / k * 0.88, 30, r * 0.27), C)
    w.part = tag; w.plate(c + at(-r * 0.34, r * 0.40 * squint, 54), Z, Y, (r * 0.30, 22, r * 0.30), W.BLUE)

def grid_(w, tag, look, z=0, sx=54, sy=54, th=14, lim=1085, low=452):
    """row by row, and every one of them's straight"""
    for i in range(-21, 22):
        for j in range(-21, 22):
            x, y = i * sx, j * sy; r = math.hypot(x, y); C = look(x, y) if low < r < lim else None; w.part = tag
            if C is not None:
                w.plate(at(x, y, z), Z, Y, (sx * 0.91, th, sy * 0.91), C)


def ring_(w, tag, R, z, look, wd=50, th=14, wide=56, tilt=0.0, shift=0.0):
    """all the way round, looking at you; tilt 90 and it looks outward"""
    n = max(6, int(math.tau * R / wide)); t = math.radians(tilt)
    for i in range(n):
        a = (i + shift) / n * math.tau; o = at(math.cos(a), math.sin(a), 0); C = look(i, a, n) if callable(look) else look; p = o * R + Z * z; w.part = tag
        if C is not None and 440 < np.linalg.norm(p) < 1112:
            w.plate(p, Z * math.cos(t) + o * math.sin(t), o * math.cos(t) - Z * math.sin(t), (math.tau * R / n * 0.9, th, wd), C)


HOLE = [(45 + 90 * i, 690) for i in range(4)]


def button(w):
    """there's nothing in there"""
    H = [at(math.cos(math.radians(a)), math.sin(math.radians(a)), 0) * r for a, r in HOLE]
    for t in range(8):
        R = 474 + 54 * t; n = int(math.tau * R / 56)
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0); p = o * R
            if any(np.linalg.norm(p - q) < 150 for q in H):
                continue
            w.part = "button"; w.plate(p + Z * (0 if t < 6 else 40), Z, o, (math.tau * R / n * 0.9, 6, 49), W.BLUE if t == 5 else BUTTON)
    ring_(w, "rim", 920, 80, BUTTON, wd=54, th=7, wide=56, tilt=20)
    ring_(w, "rim", 966, 30, BUTTON, wd=54, th=7, wide=56, tilt=70)
    for q in H:
        for i in range(20):
            a = i / 20 * math.tau; o = at(math.cos(a), math.sin(a), 0)
            for t in range(2):
                w.part = "hole"; w.plate(q + o * 138 - Z * (20 + 54 * t), o, Z, (38, 14, 50), W.BLUE)
    for i in range(4):                                                     # and a cross of thread
        a = math.radians(45 + 90 * i); o = at(math.cos(a), math.sin(a), 0); q = at(-math.sin(a), math.cos(a), 0)
        for g in range(3):
            w.part = "thread"; rd(w, [o * (470 + 40 * k) + q * 42 * (g - 1) + Z * (150 - 2.7 * k * k) for k in range(6)], 32, 40, 38, THREAD)
    for k in range(9):
        w.part = "end"; w.plate(at(-240 - 46 * k, -760 - 40 * math.sin(0.7 * k), 90), Z, W.unit(X + Y * 0.6 * math.cos(0.7 * k)), (24, 50, 50), THREAD)


def bee(w):
    c = at(735, 120, 300); f = W.unit(at(-0.42, 0.62, 0.05)); s = W.unit(np.cross(Z, f))
    for i, d in enumerate(W.fibonacci(330)):
        n = X * d[0] + Y * d[1] + Z * d[2]; b = n @ f; w.part = "body"; w.plate(c - f * 60 + n * 130 + f * b * 80, n, W.unit(f - n * b + s * 0.01), (32, 70, 32), THREAD if int((b + 1) * 4.6) % 2 == 0 and b < 0.35 else BEE)
    H = c + f * 210; q, v = hd(w, H, W.unit(f + Z * 0.5), (92, 84, 84), 80, (32, 76, 32), lambda i, d: BEE)
    for m in (-1, 1):
        eye_(w, H + s * m * 74 + Z * 50 + f * 20, W.unit(s * m * 0.8 + Z * 0.6), f, 46, THREAD)
        w.part = "feeler"; rd(w, [H + f * (70 + 22 * k) + s * m * (24 + 16 * k) + Z * 50 for k in range(5)], 15, 40, 28, THREAD)
        for i in range(5):
            for j in range(3):
                p = c + s * m * (120 + 42 * i) - f * (10 + 34 * i - 46 * (j - 1)) + Z * (110 + 8 * i); w.part = "wing"
                if np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(Z + s * m * 0.2), W.unit(s * m - f * 0.7), (42, 26, 44), W.BLUE)
        for j in range(3):
            for k in range(3):
                w.part = "leg"; w.plate(c + s * m * (128 + 34 * k) + f * (90 - 70 * j) - Z * (60 + 36 * k), W.unit(Z + s * m), s * m, (20, 40, 40), THREAD)


def build(w):
    bee(w)
    button(w)
    B.first(w, "eye", "feeler", "head", "wing", "leg", "body", "thread", "end", "hole", "rim", "button")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(0, 60, 1490).tolist(), "target": at(0, 0, 0).tolist(), "fov": 98},
    "side": {"pos": at(-940, 240, 1060).tolist(), "target": at(0, 0, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Ladybird", "Charge"), ("Mouse", "Space"))]
HIVES = []
