"""A baby bat done up in a blanket with the core inside it, and just its face and its ears out of the top.

It's had its milk. It's looking to see if there's any more.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batblanket"
SEED = 1871
NAME = "It Goes Quiet if You Do It Up Tight"
DESCRIPTION = "There's a place in Queensland and it's got forty baby bats in it. They've come off their mums in a storm. And they're upside down animals and there's nothing to hold on to. And they shout. And there's a woman worked it out, she'd had four children, and she's got a tea towel. And she's put it round one, and she's tucked its wings in, and she's done the bottom up. And it's stopped. It's looked at her. It's all eyes. So she's done all of them. And there's a shelf with forty on it, like loaves, all in different tea towels. And they've got a bottle each with a bit of rubber on. And they go down the line. And by the time you've got to the end the first one's hungry. And they hang them up on the clothes horse after, to get used to it. And there's one that's got to have the one with the lighthouse on. It's tried the others."
SUBJECT = "orphan baby flying fox bats swaddled in blankets with bottles of milk at a bat hospital in Queensland"
PARTS = {"nucleus": "Pollen", "membrane": "Onemorechapter", "cytoplasm": ("Drop", "even"), "sky": "Allintogether"}
ORIGIN = {
    "maker": "a living baby bat who wants the one with the lighthouse on",
    "today": "a woman with a great many tea towels",
    "needs": "a shelf in Queensland, the week after a storm",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELF, BLANKET, BAT = W.TEAMS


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

def bat(w):
    c = at(0, 640, 170); f = W.unit(at(0.10, -0.30, 0.95)); s, u = hd(w, c, f, (228, 206, 206), 430, (36, 58, 36), lambda i, d: BAT)
    snout_(w, c, s, u, f, 98, 9, 5, 188, 29, 38, lambda g, i: W.BLUE if g == 3 else BAT)
    lump(w, c + f * 336 - u * 46, s, u, f, (48, 34, 28), 13, 26, lambda i, d: SHELF, "nose", 34)
    for m in (-1, 1):
        o = c + s * m * 112 + u * 42 + f * 172                             # it's all eyes
        for r, n, k, C in ((62, 15, 42, SHELF), (24, 6, 42, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(o + v * r + f * (6 + 14 * (r < 30)) + s * m * 6, W.unit(f + s * m * 0.4), v, (math.tau * r / n * 0.86, 46, k), C)
        for g in range(5):                                                 # and its ears
            E = [c + s * m * (112 + 42 * (g - 1) * (0.7 + 0.10 * j)) + u * (164 + 36 * j - 7 * (g - 2) ** 2) - f * 26 for j in range(6)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1105], 42, 60, 34, lambda j, *_, g=g: W.BLUE if g in (1, 2, 3) and 0 < j < 5 else BAT, normal=f)
        T = curve([at(330 * m, 480, 210), at(270 * m, 500, 400), at(170 * m, 440, 480)], 520, 900, 26); w.part = "thumb"; rd(w, T, 44, 48, 25, lambda k, *_, n=len(T): W.BLUE if k > n - 4 else BAT)


def blanket(w):
    for g in range(15):                                                    # done up at the bottom
        t = g / 16; y = -760 + 78 * g; R = 150 + 460 * math.sin(min(1, t * 1.25) * math.pi / 2) - 190 * max(0, t - 0.78) / 0.22; n = max(8, int(math.tau * R / 74))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); v = o @ Z
            if v > 0.55 and -330 < y < 330 and abs(o @ X) < 0.80 * math.sqrt(max(0, 1 - (y / 345) ** 2)):
                continue
            p = o * R + Y * y; w.part = "blanket"
            if 480 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(o - Y * 0.5 * (0.5 - t)), Y, (math.tau * R / n * 0.9, 14, 74), W.BLUE if g % 5 == 2 or (i % 8 == 0 and g % 5 == 0) else BLANKET)
    for q in range(3):                                                     # she's tucked it in
        w.part = "tuck"; Q = [X * (610 + 26 * q) * math.cos(a) + Z * (610 + 26 * q) * math.sin(a) + Y * (330 - 120 * q - 250 * (a - 0.4)) for a in np.linspace(0.35, 2.7, 44)]; rd(w, [p for p in Q if 560 < np.linalg.norm(p) < 1085 and (p @ Y) < -300 or (p @ Y) > 340], 70, 26, 46, W.BLUE)


def shelf(w):
    for m, y in ((-1, -300), (1, -330)):                                    # like loaves
        for q in range(2):
            b = at((800 - 90 * q) * m, y, 250 - 380 * q); r = 120
            for g in range(9):
                R = r * math.sin(math.pi * (0.16 + 0.72 * g / 8)); n = 12
                for i in range(n):
                    a = i / n * math.tau; w.part = "loaf"; p = b + Y * 44 * (g - 4) + (X * math.cos(a) + Z * math.sin(a)) * R
                    if np.linalg.norm(p) < 1085:
                        w.plate(p, X * math.cos(a) + Z * math.sin(a), Y, (math.tau * R / n * 0.88, 28, 42), W.BLUE if g % 3 == q else BLANKET)
            lump(w, b + Y * 236, X, Y, Z, (76, 70, 72), 42, 28, lambda i, d: SHELF if d[2] > 0.72 and d[1] > 0 else BAT, "little", 60)
            for e in (-1, 1):
                w.part = "littleear"; rd(w, [b + Y * (300 + 30 * k) + X * e * (44 + 12 * k) for k in range(3)], 44, 38, 28, BAT, normal=Z)
    for i in range(-8, 9):
        for j in range(-4, 6):
            p = at(118 * i, -820 if abs(i) < 5 else -540, 124 * j); w.part = "plank"
            if np.linalg.norm(p) < 1085 and (abs(i) < 5 or np.linalg.norm(p) > 640):
                w.plate(p, Y, X, (118, 16, 112), W.BLUE if j == 5 or (i * 5 + j) % 9 == 0 else SHELF)
    c = at(330, -400, 760)                                                  # they've got a bottle each
    for g in range(6):
        for i in range(11):
            a = i / 11 * math.tau; R = (70, 74, 74, 74, 66, 34)[g]; o = X * math.cos(a) + Z * math.sin(a); w.part = "bottle"; w.plate(c + Y * 42 * g + o * R, o, Y, (math.tau * R / 11 * 0.88, 32, 40), W.BLUE if g < 4 else SHELF)


def build(w):
    bat(w)
    blanket(w)
    shelf(w)
    B.first(w, "nose", "eye", "muzzle", "thumb", "ear", "head", "tuck", "littleear", "little", "loaf", "bottle", "blanket", "plank")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 800, 1320).tolist(), "target": at(20, 600, 100).tolist(), "fov": 74},
    "shelf": {"pos": at(760, -60, 1200).tolist(), "target": at(560, -240, 120).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Swallow", "Space"))]
HIVES = []
