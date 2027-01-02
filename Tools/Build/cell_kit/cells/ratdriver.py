"""A rat driving a very small car made out of a jar, with the core in the jar and both its hands on the bar.

It's come the long way round. Nobody asked it to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ratdriver"
SEED = 1881
NAME = "It Has Started Going the Long Way Round"
DESCRIPTION = "There's a university in Virginia and they've taught the rats to drive. It's a big plastic jar on its side, with wheels on. And there's a bar across the front and if you get hold of the left it goes left. And there's a bit of breakfast cereal at the other end. So the rat gets in, and it's got hold of the bar, and it's gone. And it gets its cereal. And that was the experiment, they'd done it, they'd wrote it up. And then there's one of them comes out in the morning, and she's not got the cereal out yet, she's only got her coat off. And they're all stood at the side of the cage. And one's jumped up and down. And she's opened the door and it's run past her. It's got in the car. And it's had its engine going, and it's not going anywhere. And there's a short way to the cereal and there's a long way. And it's gone the long way."
SUBJECT = "laboratory rats that were taught to drive a tiny car made of a plastic jar, steering with a copper bar for breakfast cereal"
PARTS = {"nucleus": "Inthirtyminutes", "membrane": "Sitattheback", "cytoplasm": ("Ring", "even"), "sky": "Notinservice"}
ORIGIN = {
    "maker": "a living rat who was only supposed to want the cereal",
    "today": "a woman who has not got her coat off",
    "needs": "a laboratory floor in Virginia, a bit before nine",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, CAR, RAT = W.TEAMS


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

def rat(w):
    c = at(20, 690, 330); f = W.unit(at(0.24, -0.26, 0.93)); s, u = hd(w, c, f, (142, 134, 158), 270, (32, 28, 32), lambda i, d: RAT)
    snout_(w, c, s, u, f, 86, 9, 7, 138, 28, 26, lambda g, i: W.BLUE if g in (3, 6) else RAT)
    lump(w, c + f * 336 - u * 40, s, u, f, (32, 28, 26), 10, 26, lambda i, d: FLOOR, "nose", 34)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 48 + f * 96, W.unit(f * 0.7 + s * m * 0.8 + u * 0.2), u, 52, FLOOR)
        o = c + s * m * 136 + u * 142 - f * 30
        for R, n, k, C in ((82, 15, 46, RAT), (36, 7, 40, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(o + v * R, W.unit(f + s * m * 0.2), v, (math.tau * R / n * 0.88, 36, k), C)
        for g in range(3):
            w.part = "whisker"; rd(w, [c + f * 250 - u * (40 + 6 * g) + s * m * (70 + 38 * j) + u * (g - 1) * 20 * j for j in range(5)], 11, 32, 36, W.BLUE)
        A = curve([at(170 * m, 600, 210), at(330 * m, 520, 360), at(290 * m, 350, 520)], 560, 1000, 18); tube_(w, A, [(0, 82), (1, 50)], "arm", 32, 18, lambda t, a, i, q: W.BLUE if i % 6 == 5 else RAT, Z)
        for g in range(4):                                                 # both its hands on the bar
            w.part = "finger"; rd(w, [at((250 + 28 * g) * m, 360 - 34 * j, 580 + 8 * j) for j in range(3)], 20, 42, 33, W.BLUE)
    P = curve([at(0, 600, 160), at(-10, 610, -120), at(-20, 560, -340)], 560, 1000, 18); tube_(w, P, [(0, 150), (0.5, 210), (1, 150)], "body", 44, 13, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else RAT, Y)
    T = curve([at(-60, 520, -520), at(-300, 640, -640), at(-600, 640, -500), at(-840, 420, -300), at(-930, 180, -180)], 700, 1060, 26); w.part = "tail"; rd(w, T, 42, 42, 25, lambda k, *_: W.BLUE if k % 4 == 3 else RAT, taper=lambda t: 1.3 - 0.8 * t)


def car(w):
    for g in range(9):                                                     # it's a big plastic jar on its side
        z = -600 + 125 * g; R = 560 if g < 8 else 520; n = 46
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "jar"
            if o @ Y > 0.42 or (g in (5, 6) and o @ Y > -0.25) or np.linalg.norm(o * R + Z * z) > 1080:
                continue
            w.plate(o * R + Z * z, o, Z, (math.tau * R / n * 0.9, 30, 112), W.BLUE if g in (0, 8) or i % 9 == 0 else CAR)
    w.part = "bar"; rd(w, [at(36 * k, 330, 560) for k in range(-12, 13)], 38, 38, 34, W.BLUE)
    for m in (-1, 1):
        w.part = "stay"; rd(w, [at(430 * m + 9 * m * k, 305 - 34 * k, 560 - 6 * k) for k in range(8)], 40, 40, 32, CAR)
        for z in (-420, 430):
            c = at(740 * m, -480, z)
            for h in (-1, 0, 1):
                hoop_(w, c + X * 54 * h, Y, Z, 178, "tyre", 50, 34, lambda i: W.BLUE if i % 4 == 0 else CAR, 484, 1105)
            for i in range(6):
                a = i / 6 * math.tau; w.part = "spoke"; rd(w, [c + X * 70 * m + (Y * math.cos(a) + Z * math.sin(a)) * r for r in (50, 86, 122)], 34, 34, 34, W.BLUE)
        lump(w, at(300 * m, -420, 560), X, Y, Z, (72, 72, 40), 26, 30, lambda i, d: W.BLUE if d[2] > 0.3 else CAR, "lamp", 30)


def floor(w):
    floor_(w, -720, FLOOR, th=20)
    for q in range(16):                                                    # there's a bit of breakfast cereal
        a = q * W.GOLDEN; r = 640 + 230 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -660, r * math.sin(a)); e = W.unit(at(math.sin(q), 1.0, math.cos(q)))
        if np.linalg.norm(c) < 1040 and np.linalg.norm(c - at(740 * np.sign(c @ X), -480, 430 * np.sign(c @ Z))) > 270:
            g = W.unit(np.cross(e, X)); h = np.cross(g, e)
            for i in range(10):
                t = i / 10 * math.tau; v = g * math.cos(t) + h * math.sin(t); w.part = "cereal"; w.plate(c + v * 48, e, v, (27, 38, 34), W.BLUE if q % 4 == 0 else FLOOR)
    man_(w, at(-860, -560, 330), 420, W.unit(at(0.5, 0.6, 0.6)), FLOOR, RAT, "man")


def build(w):
    rat(w)
    car(w)
    floor(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "whisker", "finger", "bar", "head", "arm", "body", "tail", "lamp", "stay", "spoke", "tyre", "jar", "cereal", "manface", "man", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(320, 800, 1340).tolist(), "target": at(40, 600, 260).tolist(), "fov": 72},
    "wheel": {"pos": at(1000, -260, 980).tolist(), "target": at(600, -420, 380).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Beetle", "Space"))]
HIVES = []
