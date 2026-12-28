"""A llama stood over the core on a golf course with a bag of clubs down each side, and a man choosing one.

It thinks the seven iron.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamacaddie"
SEED = 1795
NAME = "I Would Not Use That One, Said Nobody"
DESCRIPTION = "There's a golf course up in the mountains in Carolina and it's all hills, you can't get a buggy round. So they've got llamas. You hire one. It carries two bags and it knows the course. And it's better than a person, because it doesn't say anything. And there's a man on the third and he's got his hand on the driver. And the llama's looked at the driver. It's looked at the wind. And it's hummed. They do that, they go mmm. And he's thought about it, and he's put it back. And he's got the seven out, and it's gone on the green. And on the next one he didn't ask. He thought he knew best. That's in the lake. And the llama's stood by the lake with its bags on and it's not said a word. You'd get that from a person."
SUBJECT = "a llama working as a golf caddie"
PARTS = {"nucleus": "Onehumportwo", "membrane": "Fronds", "cytoplasm": ("Samara", "even"), "sky": "Pleats"}
ORIGIN = {
    "maker": "a living llama who knows the course",
    "today": "a man with his hand on the driver",
    "needs": "a golf course up a mountain in Carolina",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COURSE, BAG, LLAMA = W.TEAMS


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


def llama(w):
    P = curve([at(-500, 470, 60), at(-380, 610, 70), at(0, 640, 90), at(320, 600, 110)], 585, 900, 20); tube_(w, P, [(0, 140), (0.3, 188), (0.75, 186), (1, 150)], "body", 38, 27, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 13 == 0 else LLAMA, Z)
    N = curve([at(390, 560, 150), at(570, 580, 190), at(650, 640, 220), at(665, 680, 240)], 610, 1090, 18); tube_(w, N, [(0, 150), (0.5, 104), (1, 92)], "neck", 34, 27, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 13 == 0 else LLAMA, Z)
    c = at(670, 610, 380); f = W.unit(at(0.42, -0.26, 0.87)); s, u = hd(w, c, f, (108, 104, 122), 180, (30, 26, 30), lambda i, d: LLAMA)
    w.part = "muzzle"
    for g in range(4):
        R = 62 - 4 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (110 + 27 * g) - u * 26 + o * R, o, f, (math.tau * R / 9 * 0.88, 25, 26), W.BLUE)
    w.part = "nose"; w.plate(c + f * 214 - u * 12, f, u, (52, 30, 24), COURSE); w.plate(c + f * 214 - u * 42, f, u, (18, 30, 28), COURSE)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 24 + f * 60, W.unit(s * m + f * 0.7), u, 50, COURSE)
        w.part = "ear"; rd(w, [c + s * (m * 58 + m * (8 * k - 1.6 * k * k)) + u * (110 + 25 * k) - f * 20 for k in range(5)], 40, 28, 25, lambda k, *_: W.BLUE if k == 4 else LLAMA, taper=lambda t: 1.15 - 0.6 * t)
    for q in range(9):                                                     # it's got a fringe
        a = q / 9 * math.tau; w.part = "tuft"; w.plate(c + u * 122 + (s * math.cos(a) + f * math.sin(a)) * 44 + f * 20, W.unit(u + (s * math.cos(a) + f * math.sin(a)) * 0.5), s, (28, 40, 28), W.BLUE if q % 2 else LLAMA)
    for x, z in ((-550, 180), (-440, -110), (420, -80), (520, 220)):
        L = curve([at(x, 420, z), at(x, 140, z), at(x, -260, z), at(x, -640, z)], 480, 960, 22); tube_(w, L, [(0, 118), (0.45, 86), (0.55, 50), (1, 44)], "leg", 31, 25, lambda t, f1, i, q: W.BLUE if (3 * i + 4 * q) % 13 == 0 else LLAMA, Z)
        lump(w, at(x + 12, -678, z + 12), X, Y, Z, (56, 34, 56), 22, 29, lambda i, d: COURSE, "hoof")
    w.part = "scut"; rd(w, [at(-600 - 20 * k, 540 - 22 * k, 60) for k in range(6)], 74, 54, 28, W.BLUE, taper=lambda t: 1.1 - 0.5 * t)


def bags(w):                                                               # two of them, and an umbrella
    for x, tilt in ((-150, -0.10), (190, 0.08)):
        b = at(x, 440, 380); d = W.unit(Y + X * tilt)
        for j in range(9):
            R = 84 + (10 if j in (0, 8) else 0)
            for i in range(12):
                a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "bag"; w.plate(b + d * (-60 + 47 * j) + o * R + Z * 40, o, d, (math.tau * R / 12 * 0.9, 30, 44), W.BLUE if j in (0, 4, 8) else BAG)
        for q in range(5):
            o = X * (q - 2) * 32 + Z * (24 * (q % 2)); e = W.unit(d + X * 0.11 * (q - 2)); w.part = "club"; n = 5 + (q * 2) % 4; rd(w, [b + d * 348 + o + e * 30 * k + Z * 40 for k in range(n)], 18, 18, 28, BAG)
            top = b + d * 348 + o + e * 30 * n + Z * 40; w.part = "club"; w.plate(top + X * 18, Z, e, (52, 40, 34), W.BLUE if q % 2 else BAG)
    for m in (-1, 1):
        w.part = "strap"; rd(w, [at(20 + 210 * m, 700 - 0 * k, 300 - 60 * k) for k in range(6)], 40, 26, 56, BAG)


def course(w):
    h, s = man_(w, at(-830, -640, 260), 480, W.unit(at(0.75, 0.2, 0.6)), BAG, COURSE, "man")
    w.part = "cap"; rd(w, [h + Y * 74 + W.unit(at(0.75, 0, 0.6)) * (24 * k - 30) for k in range(6)], 96, 30, 24, BAG, normal=Y)
    w.part = "arm"; rd(w, [at(-760 + 27 * k, -200 + 28 * k, 360 + 4 * k) for k in range(12)], 48, 48, 37, lambda k, *_: W.BLUE if k > 10 else BAG)
    slab(w, "green", at(0, -745, 60), X * 1500, Z * 900, 21, 12, ANY, lambda i, j: W.BLUE if (i // 3) % 2 else COURSE, 26)
    F = at(840, -700, -240); w.part = "flag"; rd(w, [F + Y * 44 * k for k in range(13)], 28, 28, 43, W.BLUE)
    for j in range(4):
        w.part = "flag"; rd(w, [F + Y * (540 - 40 * j) + X * (34 + 38 * k) for k in range(5 - j)], 38, 34, 37, BAG)
    for q, (x, h1) in enumerate(((-720, 520), (-300, 380), (240, 440), (640, 340))):   # it's all hills
        n = int(h1 / 58)
        for j in range(n):
            wd = 420 * (1 - (j / n) ** 1.4); w.part = "hill"; rd(w, [at(x - wd / 2 + 60 * k, -700 + 58 * j, -640) for k in range(max(1, int(wd / 60)))], 52, 24, 57, lambda k, *_, j=j, n=n: W.BLUE if j == n - 1 else COURSE)


def build(w):
    llama(w)
    bags(w)
    course(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "tuft", "head", "club", "bag", "strap", "hoof", "leg", "neck", "scut", "body", "cap", "manface", "arm", "man", "flag", "green", "hill")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(780, 720, 1220).tolist(), "target": at(440, 560, 260).tolist(), "fov": 80},
    "clubs": {"pos": at(-160, 760, 1160).tolist(), "target": at(-20, 520, 280).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Hare", "Charge"), ("Beetle", "Space"))]
HIVES = []
