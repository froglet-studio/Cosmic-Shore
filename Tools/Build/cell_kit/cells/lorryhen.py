"""A hen stood behind the wheel of a lorry with the core for the horn, and an egg on the dashboard.

It's Tuesday. The lorry isn't going anywhere till she's done.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lorryhen"
SEED = 1879
NAME = "He Has to Wait for Her to Finish"
DESCRIPTION = "There's a man drives a lorry, he does gravel. And he's got a hen, and she lays in the lorry. She won't have the hen house. She's up the step at six in the morning and she's sat in his seat. And he's stood there in the yard with his flask. And you can't shift her. If you shift her she'll not lay, and she'll not speak to you. So he waits. And there's a feller in Hereford wants eight ton of gravel by seven. And he's rung him up and he's said, I'm waiting on the hen. And there's been a silence. And she's looking out of the windscreen. She's got her feet on the seat and she's having a good look. And then she shouts. And she gets down. And there's an egg, on the driver's seat, and it's warm. And he has it on the dashboard as far as Leominster. And he boils it on the engine. And they all know now. They put it on the docket."
SUBJECT = "hen that lays an egg every day on the driver seat of a gravel lorry"
PARTS = {"nucleus": "Allofyou", "membrane": "Sitattheback", "cytoplasm": ("Feather", "even"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "a living hen who will not have the hen house",
    "today": "a man in the yard with his flask",
    "needs": "the cab of a gravel lorry, at six in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LORRY, GLASS, HEN = W.TEAMS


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

def hen(w):
    P = curve([at(-40, 0, -640), at(-20, 330, -560), at(0, 560, -330), at(10, 680, -120)], 560, 1000, 18); tube_(w, P, [(0, 330), (0.4, 290), (0.8, 160), (1, 116)], "body", 46, 16, lambda t, a, i, q: W.BLUE if (2 * i + 3 * q) % 9 == 0 else HEN, Z)
    c = at(20, 730, 70); f = W.unit(at(0.44, -0.22, 0.87)); s, u = hd(w, c, f, (186, 178, 182), 390, (33, 28, 33), lambda i, d: HEN)
    for t in (-1, 1):
        for k in range(5):
            w.part = "bill"; w.plate(c + f * (184 + 27 * k) - u * (6 + 5 * k - 13 * t), W.unit(u * t), f, (92 - 16 * k, 34, 26), W.BLUE)
        eye_(w, c + s * t * 134 + u * 38 + f * 108, W.unit(s * t * 0.8 + f), u, 58, LORRY)
        lump(w, c + f * 146 - u * 168 + s * 34 * t, s, u, f, (32, 60, 28), 13, 27, lambda i, d: GLASS, "wattle", 34)
        for g in range(6):                                                 # behind the wheel
            v = W.unit(at(t * (0.86 - 0.05 * g), -0.42 - 0.09 * g, 0.42)); w.part = "wing"; rd(w, [p for p in (at(220 * t, 430 - 40 * g, -230 - 20 * g) + v * 58 * k for k in range(1, 10 - g // 2)) if 520 < np.linalg.norm(p) < 1085], 84, 38, 55, lambda k, *_, g=g: W.BLUE if (k + g) % 4 == 3 else HEN, normal=W.unit(Z + Y * 0.4))
    for k in range(6):
        w.part = "comb"; w.plate(c + u * (196 + 20 * (k % 2)) + f * (70 - 32 * k), s, u, (31, 46, 74), GLASS)


def cab(w):
    n = 60; e = W.unit(at(0, 0.88, -0.48)); q = W.unit(at(0, 0.48, 0.88))   # with the core for the horn
    for i in range(n):
        a = i / n * math.tau; o = X * math.cos(a) + e * math.sin(a)
        for t in range(5):
            b = t / 5 * math.tau; v = o * math.cos(b) + q * math.sin(b); w.part = "wheel"; w.plate(o * 590 + q * 40 + v * 44, v, W.unit(np.cross(q, o)), (48, 18, math.tau * 590 / n * 0.92), W.BLUE if i % 15 < 2 else LORRY)
    for a in (math.radians(180), math.radians(0), math.radians(270)):
        w.part = "spoke"; o = X * math.cos(a) + e * math.sin(a); rd(w, [o * r + q * 10 for r in range(446, 560, 30)], 74, 40, 28, W.BLUE)
    for i in range(27):                                                    # he has it on the dashboard
        a = math.radians(6 + 168 * i / 26); o = X * math.cos(a) + Z * math.sin(a)
        for k in range(3):
            w.part = "dash"; w.plate(o * (720 + 92 * k) - Y * (560 + 16 * k), Y, o, (math.tau * (720 + 92 * k) * 168 / 360 / 26 * 0.88, 18, 88), W.BLUE if k == 0 else LORRY)
    for x, m in ((-300, 0), (300, 1)):
        for g, (R, k) in enumerate(((84, 15), (42, 8))):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "dial"; w.plate(at(x, -410, 760) + o * R, Z, o, (math.tau * R / k * 0.88, 36, 40), W.BLUE if g == 0 else GLASS)
    lump(w, at(0, -450, 790), X, Y, Z, (88, 112, 88), 80, 33, lambda i, d: W.BLUE if i % 5 else HEN, "egg", 34)
    for m in (-1, 1):                                                      # she's looking out of the windscreen
        w.part = "pillar"; Q = [at((900 - 16 * k) * m, -420 + 62 * k, 260 - 12 * k) for k in range(18)]; rd(w, [p for p in Q if np.linalg.norm(p) < 1085], 70, 32, 58, LORRY, normal=Z)
    for i in range(-8, 9):
        w.part = "visor"; p = at(80 * i, 940 - 0.0004 * (80 * i) ** 2, 330)
        if np.linalg.norm(p) < 1085:
            w.plate(p, W.unit(at(0, 0.5, 1)), X, (90, 28, 76), W.BLUE if i % 4 == 0 else LORRY)


def yard(w):
    man_(w, at(-860, -420, 380), 330, W.unit(at(0.6, 0.6, 0.45)), GLASS, LORRY, "man")
    b = at(-690, -170, 520); w.part = "flask"
    for k in range(5):
        for i in range(8):
            a = i / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(b + Y * 38 * k + o * 40, o, Y, (29, 36, 36), W.BLUE if k == 4 else GLASS)
    for q in range(70):                                                    # eight ton of gravel
        a = math.radians(196 + 148 * ((q * 0.618) % 1)); r = 640 + 230 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -560 + 190 * ((q * 0.5698) % 1), r * math.sin(a))
        if 560 < np.linalg.norm(p) < 1070:
            lump(w, p, X, Y, Z, (44, 38, 42), 9, 34, lambda i, d, q=q: W.BLUE if q % 5 == 0 else GLASS, "gravel", 34)


def build(w):
    hen(w)
    cab(w)
    yard(w)
    B.first(w, "eye", "bill", "wattle", "comb", "head", "egg", "wing", "spoke", "wheel", "body", "dial", "flask", "manface", "man", "dash", "visor", "pillar", "gravel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, 820, 1240).tolist(), "target": at(40, 620, 20).tolist(), "fov": 72},
    "egg": {"pos": at(120, -160, 1380).tolist(), "target": at(0, -380, 620).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Bee", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
