"""Looking at a burger with the core in it, and there's a head come out of one end.

It's gone through the machine twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoiseburger"
SEED = 1828
NAME = "Nothing in There but a Burger"
DESCRIPTION = "There was a man at an airport in China and he's got a carrier bag from the burger place. And it's gone through the X-ray. And there's a lady on the screen, and she's stopped it. And she said, what's in the bag? And he said, it's just a burger. And she's looked at the screen, and it's got legs. And she said, it looks a bit unusual. And he said, no, it's a burger, there's nothing in it to see. And she's opened it. And there's a bun, and there's a bit of lettuce. And there's a tortoise, sat in it. He'd had it years. He didn't want to leave it with anybody. And it's put its head out and it's had a look at her. And it's ate the lettuce. And they said you can't take it on, and he's rung his mate to come and fetch it. And the mate said, what will it look like? And he said, well."
SUBJECT = "a pet tortoise disguised as a hamburger at airport security"
PARTS = {"nucleus": "Onlyahat", "membrane": "Foam", "cytoplasm": ("Grain", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "a living tortoise who ate the lettuce",
    "today": "a lady who thought it looked a bit unusual",
    "needs": "an airport, at the machine with the belt",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BUN, SALAD, TORTOISE = W.TEAMS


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


def bun(w):
    for j in range(9):                                                     # there's a bun
        t = j / 8; ph = math.radians(8 + 76 * t); R = 800 * math.cos(ph); y = 330 + 600 * math.sin(ph) ; n = max(5, int(math.tau * R / 92))
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * R + Y * y; w.part = "bun"
            if np.linalg.norm(p) > 540:
                w.plate(p, W.unit(o * math.cos(ph) * 0.8 + Y * math.sin(ph)), W.unit(-o * math.sin(ph) + Y * math.cos(ph) * 0.8), (math.tau * R / n * 0.90, 16, 92), BUN)
    for q in range(74):
        a = q * W.GOLDEN; ph = math.radians(24 + 60 * ((q * 0.7549) % 1)); o = X * math.cos(a) + Z * math.sin(a); p = o * 826 * math.cos(ph) + Y * (342 + 620 * math.sin(ph)); w.part = "seed"; n0 = W.unit(o * math.cos(ph) * 0.8 + Y * math.sin(ph)); w.plate(p + n0 * 22, n0, W.unit(np.cross(n0, W.unit(at(math.cos(q), 0.3, math.sin(q))))), (27, 34, 50), W.BLUE)
    for j in range(3):
        for i in range(52):
            a = (i + 0.5 * (j % 2)) / 52 * math.tau; o = X * math.cos(a) + Z * math.sin(a); R = 800 - 50 * j; w.part = "base"; w.plate(o * R + Y * (-440 - 74 * j), W.unit(o - Y * 0.35 * j), Y, (math.tau * R / 52 * 0.88, 18, 70), W.BLUE if j == 0 and i % 4 == 0 else BUN)


def salad(w):                                                              # and there's a bit of lettuce
    for i in range(96):
        a = i / 96 * math.tau; o = X * math.cos(a) + Z * math.sin(a); fr = math.cos(a - 0.22)
        if fr > 0.93:
            continue
        for k in range(3):
            w.part = "salad"; w.plate(o * (800 + 48 * k) + Y * (22 + 44 * math.sin(i * 0.9) * (0.5 + 0.5 * k) - 20 * k), W.unit(Y + o * 0.6 * math.cos(i * 0.9)), o, (math.tau * 840 / 96 * 0.90, 24, 45), W.BLUE if k == 2 else SALAD)
    for q in range(5):
        a = math.radians(100 + 52 * q); c = (X * math.cos(a) + Z * math.sin(a)) * 640 - Y * 330
        for g in range(3):
            r = 60 + 62 * g; n = int(math.tau * r / 56)
            for i in range(n):
                b = i / n * math.tau; v = X * math.cos(b) + Z * math.sin(b); w.part = "tomato"; w.plate(c + v * r, Y, v, (math.tau * r / n * 0.88, 44, 57), W.BLUE if g == 1 and i % 2 else SALAD)


def tortoise(w):
    for j in range(4):                                                     # it looks a bit unusual
        t = (j + 0.5) / 5.6; R = 745 - 26 * (t - 0.5) ** 2 * 8; n = 38
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "shell"; w.plate(o * R + Y * (-330 + 420 * t), W.unit(o), Y, (math.tau * R / n * 0.90, 22, 78), W.BLUE if (i % 6 == 0) or j == 2 and i % 3 == 0 else TORTOISE)
    a = 0.22; o = X * math.cos(a) + Z * math.sin(a); N = curve([o * 700 - Y * 40, o * 860 + Y * 20, o * 960 + Y * 90], 640, 1060, 20); tube_(w, N, [(0, 128), (1, 98)], "neck", 34, 26, lambda t, b, i, q: W.BLUE if i % 4 == 3 else TORTOISE, Y)
    c = o * 940 + Y * 130; f = W.unit(o * 0.75 + Z * 0.62 + Y * 0.05); s, u = hd(w, c, f, (124, 108, 128), 190, (34, 28, 34), lambda i, d: TORTOISE)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 34 + f * 58, W.unit(s * m + f * 0.8), u, 54, SALAD)
    for i in range(-3, 4):
        w.part = "mouth"; b = i * 0.28; w.plate(c + (f * math.cos(b) + s * math.sin(b)) * 132 - u * (34 - 5 * abs(i)), W.unit(f * math.cos(b) + s * math.sin(b)), u, (34, 34, 22), W.BLUE)
    w.part = "leaf"; rd(w, [c + f * 150 - u * (54 + 26 * k) + s * 14 * k for k in range(4)], 74, 46, 25, SALAD, normal=f)
    for b, L in ((0.22 + 0.72, 6), (0.22 - 0.72, 6), (0.22 + 2.3, 5), (0.22 - 2.3, 5)):      # and it's got legs
        o2 = X * math.cos(b) + Z * math.sin(b); V = curve([o2 * 720 - Y * 330, o2 * 860 - Y * 400, o2 * 900 - Y * 560], 640, 1100, 22); tube_(w, V, [(0, 96), (1, 80)], "leg", 34, 26, lambda t, d, i, q: W.BLUE if i % 4 == 0 else TORTOISE, Y)


def belt(w):                                                               # at the machine
    for i in range(21):
        for j in range(5):
            p = at(-1000 + 100 * i, -770, -380 + 190 * j)
            if np.linalg.norm(p) < 1112:
                w.part = "belt"; w.plate(p, Y, X, (178, 22, 88), W.BLUE if i % 4 == 0 else SALAD)


def build(w):
    tortoise(w)
    salad(w)
    bun(w)
    belt(w)
    B.first(w, "eye", "mouth", "leaf", "head", "neck", "leg", "shell", "seed", "tomato", "salad", "bun", "base", "belt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 260, 1080).tolist(), "target": at(560, 60, 420).tolist(), "fov": 72},
    "side": {"pos": at(-740, 220, 1040).tolist(), "target": at(-180, 40, 120).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Beetle", "Time"), ("Gecko", "Charge"), ("Moth", "Space"))]
HIVES = []
