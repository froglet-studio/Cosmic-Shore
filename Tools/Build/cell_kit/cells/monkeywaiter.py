"""A monkey in a waistcoat with the core on a tray, and a hot towel over its arm.

It's asked if everything's all right with your meal. It knows it isn't.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "monkeywaiter"
SEED = 1843
NAME = "He Is Paid in Beans"
DESCRIPTION = "There's a restaurant in Japan and they'd got a couple of monkeys. They were only pets. And one of them's been watching him. And he said, here you are then, for a joke, and he gave it a hot towel. And it's walked over and it's given it to a man. It's give him it properly, it's waited. And it's come back for another one. And that was it, it was on nights. And it does the towels and it brings you your beer. And it doesn't bring you the wrong beer. And they tip it in soya beans. And there was a couple came in and they were very rude, they clicked. And it's stood there. And it's brought it them. And it's gone back round the counter and it's sat down and folded its arms. And people come from all over, they've left the nice place across the road. And it only does two hours, that's the law. It's got a union."
SUBJECT = "monkey working as a waiter in a Japanese restaurant, a macaque with a tray and hot towels"
PARTS = {"nucleus": "Fromthetop", "membrane": "Walkingthedog", "cytoplasm": ("Bubbles", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living monkey who won't bring you the wrong beer",
    "today": "a couple who clicked",
    "needs": "a small restaurant in Japan, after seven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAFE, GUESTS, MONKEY = W.TEAMS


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



def monkey(w):
    c = at(0, 740, 170); f = W.unit(at(0.05, -0.42, 0.90)); s, u = hd(w, c, f, (186, 172, 164), 320, (36, 20, 36), lambda i, d: MONKEY)
    for g, (rx, ry) in enumerate(((52, 44), (104, 92))):                   # its face is flat
        n = (9, 17)[g]
        for i in range(n):
            a = i / n * math.tau; w.part = "face"; w.plate(c + f * (178 - 14 * g) + s * rx * math.cos(a) + u * (ry * math.sin(a) - 8), f, s * math.cos(a) + u * math.sin(a), (math.tau * rx / n * 0.86, 40, 42), W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 60 + u * 28 + f * 204, f, u, 50, CAFE); w.part = "ear"
        for i in range(9):
            a = i / 9 * math.tau; o = s * m * math.cos(a) + u * math.sin(a); w.plate(c + s * m * 218 + u * 8 + o * 44, f, o, (28, 36, 40), W.BLUE if i % 3 == 0 else MONKEY)
        w.part = "nose"; w.plate(c + s * m * 13 - u * 18 + f * 210, f, u, (15, 40, 22), CAFE)
    for i in range(-3, 4):
        w.part = "mouth"; w.plate(c - u * (70 - 3.0 * i * i) + f * 206 + s * 22 * i, f, u, (21, 40, 17), CAFE)
    for m in (-1, 1):
        A = curve([at(250 * m, 560, 40), at(560 * m, 470, 60), at(720 * m, 120, 120), at(660 * m, -260, 220), at(500 * m, -440, 330)], 500, 900, 18); tube_(w, A, [(0, 122), (0.5, 92), (1, 62)], "arm", 36, 13, lambda t, a, i, q: GUESTS if t > 0.84 else (W.BLUE if t > 0.80 or (3 * i + 5 * q) % 17 == 0 else MONKEY), Z)
        lump(w, A[-1] + at(-26 * m, -34, 30), X, Y, Z, (72, 46, 66), 30, 28, lambda i, d: MONKEY, "hand", 24)
        for g in range(3):
            w.part = "hand"; rd(w, [A[-1] + at(-60 * m - 24 * k * m, -60 + 30 * g * 0.2, 80 - 44 * g) for k in range(4)], 28, 34, 23, MONKEY)
    S = curve([at(-300, 530, 20), at(-120, 600, 10), at(120, 600, 10), at(300, 530, 20)], 520, 760, 18); tube_(w, S, [(0, 122), (0.5, 112), (1, 122)], "chest", 36, 13, lambda t, a, i, q: W.BLUE if q % 4 == 0 and i % 2 else GUESTS, Z)
    T = [at(-300, 420, -480) + at(-70 * k, 60 * math.sin(k * 0.5), 14 * k) for k in range(9)]; tube_(w, W.resample(np.array(T), 20), [(0, 40), (1, 26)], "tail", 28, 20, lambda t, a, i, q: W.BLUE if i % 5 == 0 else MONKEY, Z)
    for j in range(5):                                                     # and a hot towel over its arm
        for i in range(6):
            w.part = "towel"; w.plate(at(700, 20, 260) + X * 36 * (i - 2.5) - Y * 42 * j + Z * (4 * j), Z, Y, (34, 44, 40), W.BLUE if j == 3 else GUESTS)


def tray(w):
    for g in range(5):
        r = 130 + 92 * g; n = int(math.tau * r / 70)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "tray"; w.plate(at(0, -520, 60) + o * r + Y * (24 if g == 4 else 0), W.unit(Y - o * (1.2 if g == 4 else 0)), o, (math.tau * r / n * 0.88, 26, 82), W.BLUE if g == 3 else CAFE)


def cafe(w):
    for m in (-1, 1):                                                      # they clicked
        b = at(720 * m, -640, 420)
        for g in range(3):
            r = 50 + 64 * g; n = int(math.tau * r / 60)
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "table"; w.plate(b + Y * 60 + o * r, Y, o, (math.tau * r / n * 0.88, 30, 58), W.BLUE if g == 2 and i % 2 else CAFE)
        w.part = "table"; rd(w, [b + Y * (20 - 40 * k) for k in range(4)], 60, 50, 38, CAFE)
        h, s = man_(w, at(880 * m, -520, 160), 330, W.unit(at(-0.6 * m, 0.5, 0.6)), GUESTS, CAFE, "guest")
        for q in (-1, 1):
            c = b + at(66 * q, 96, 40)
            for j in range(3):
                for i in range(8):
                    a = i / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "beer"; w.plate(c + o * 36 + Y * 38 * j, o, Y, (26, 36, 36), W.BLUE if j == 2 else GUESTS)
    for q in range(5):
        a = math.radians(38 + 26 * q); c = at(1000 * math.cos(a), 1000 * math.sin(a) * 0.96, -200); w.part = "lantern"
        if abs(q - 2) > 0:
            for j in range(4):
                R = (34, 58, 58, 34)[j]
                for i in range(10):
                    b = i / 10 * math.tau; o = X * math.cos(b) + Z * math.sin(b); w.plate(c + o * R + Y * (34 * (j - 1.5)), o, Y, (math.tau * R / 10 * 0.9, 34, 32), W.BLUE if j in (0, 3) else GUESTS)
    for j in range(4):
        r = 640 + 112 * j; n = int(math.tau * r / 106)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 780; w.part = "floor"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 14, 104), W.BLUE if (i + j) % 2 else CAFE)


def build(w):
    monkey(w)
    tray(w)
    cafe(w)
    B.first(w, "eye", "nose", "mouth", "face", "ear", "head", "hand", "towel", "arm", "chest", "tail", "tray", "beer", "guestface", "guest", "table", "lantern", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 760, 1260).tolist(), "target": at(80, 580, 160).tolist(), "fov": 76},
    "guests": {"pos": at(580, -160, 1220).tolist(), "target": at(420, -300, 240).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Crab", "Charge"), ("Swallow", "Space"))]
HIVES = []
