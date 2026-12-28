"""A goat eating a nightshirt off somebody's washing line, stood over the core, and the core's in the washing basket.

It's had the pegs. It had those first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatlaundry"
SEED = 1888
NAME = "That Was All the Whites"
DESCRIPTION = "She's hung the washing out. It's a nice day, there's a bit of a wind. And she's done it all proper, she does it in order, big ones on the outside. And she's gone in for the rest. And there's a goat next door. And it's not next door now. And it's had a sock. It's had a think about it, and it's had the other one. It went, down, like that. And it's had a peg. You could hear it. And it's come to his nightshirt. That was his dad's. And it's started at the bottom. And it's going up. And she's looked out of the window, and there's one arm of it still on the line, and there's a goat on the other end, chewing, and it's looking straight at her. And it's not stopping. And she's run out with a tea towel. And it's looked at the tea towel."
SUBJECT = "goat eating a nightshirt off the washing line, laundry basket"
PARTS = {"nucleus": "Justtheone", "membrane": "Straightfromthesheep", "cytoplasm": ("Petal", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living goat who had the pegs first",
    "today": "a woman who hangs it out in the right order",
    "needs": "a back garden with a bit of a wind",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WASHING, GARDEN, GOAT = W.TEAMS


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

def goat(w):
    beast_(w, 640, -500, 330, [(0, 160), (0.35, 214), (0.8, 200), (1, 150)], GOAT, every=13)
    for x, z in ((-500, 120), (-480, -170), (485, 130), (500, -160)):
        post_(w, x, z, 520, -640, 82, 44, GOAT, W.BLUE)
    N = curve([at(320, 700, 40), at(470, 740, 130), at(555, 750, 230)], 600, 1000, 18); tube_(w, N, [(0, 150), (1, 104)], "neck", 38, 14, lambda t, a, i, q: W.BLUE if i % 5 == 4 else GOAT, Z)
    c = at(570, 690, 320); f = W.unit(at(0.30, -0.46, 0.83)); s, u = hd(w, c, f, (120, 126, 140), 210, (31, 27, 31), lambda i, d: GOAT)
    snout_(w, c, s, u, f, 82, 5, 6, 112, 27, 26, lambda g, i: W.BLUE if g in (1, 5) else GOAT)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 34 + f * 82, W.unit(f * 0.8 + s * m), u, 54, GARDEN); w.part = "nostril"; w.plate(c + f * 284 - u * 14 + s * m * 26, f, u, (20, 34, 26), GARDEN)
        w.part = "ear"; rd(w, [c + s * m * (124 + 32 * k) + u * (40 - 16 * k) for k in range(5)], 54, 36, 32, lambda k, *_: W.BLUE if k in (1, 2, 3) else GOAT, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        H = [c + s * m * (46 + 9 * k) + u * (128 + 28 * k - 3.6 * k * k) - f * (12 + 9 * k + 5.0 * k * k) for k in range(8)]; w.part = "horn"; rd(w, H, 48, 48, 33, lambda k, *_: W.BLUE if k % 2 else GARDEN, taper=lambda t: 1.25 - 0.85 * t)
    for g in range(5):
        w.part = "beard"; rd(w, [c + f * (200 - 14 * abs(g - 2)) + s * 22 * (g - 2) - u * (116 + 32 * k) for k in range(4 - abs(g - 2) // 2)], 21, 36, 31, W.BLUE)
    w.part = "tail"; rd(w, [at(-560 - 26 * k, 720 + 34 * k, 0) for k in range(5)], 60, 40, 40, GOAT, taper=lambda t: 1.2 - 0.6 * t)


def cloth_(w, top, a, d, n, wide, drop, tag, look, out=Z):
    """washing: top its middle on the line, a along it, d how it hangs"""
    for i in range(wide):
        for j in range(drop):
            x = (i - (wide - 1) / 2) * 62; p = top + a * x + d * (40 + 62 * j) + out * 34 * math.sin(i * 1.1 + j * 0.7) * j / drop; w.part = tag
            if 500 < np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(out + a * 0.35 * math.cos(i * 1.1 + j * 0.7)), d, (58, 20, 58), look(i, j))


def washing(w):
    b = at(690, 480, 545)                                                  # it's come to his nightshirt
    d = W.unit(at(-0.02, -1, 0.02)); V = W.unit(at(0.55, 0, 0.83)); a = W.unit(np.cross(Y, V))
    for j in range(13):
        k = 4 + min(2, j // 3)
        for i in range(k):
            x = (i - (k - 1) / 2) * 60; p = b + a * x + d * 58 * j + V * 22 * math.sin(i * 1.3 + j * 0.6); w.part = "shirt"
            if 500 < np.linalg.norm(p) < 1095:
                w.plate(p, W.unit(V + a * 0.3 * math.cos(i * 1.3 + j * 0.6)), d, (56, 30, 54), W.BLUE if i % 3 == 1 else WASHING)
    for m in (-1, 1):
        w.part = "sleeve"; rd(w, [b + a * m * (150 + 40 * k) + d * (520 + 44 * k) for k in range(5)], 76, 30, 52, lambda k, *_: W.BLUE if k == 4 else WASHING, normal=V)
    L = [at(56 * k, 560 - 0.00005 * (56 * k) ** 2, -560) for k in range(-15, 16)]; w.part = "line"; rd(w, L, 20, 30, 52, W.BLUE)
    for q, (x, wd, dr) in enumerate(((-620, 6, 9), (-180, 5, 6), (180, 5, 6), (610, 6, 9))):   # big ones on the outside
        cloth_(w, at(x, 560, -560), X, -Y, 0, wd, dr, "sheet", lambda i, j, q=q: W.BLUE if (j % 4 == 3 if q in (0, 3) else i % 2) else WASHING)
        for m in (-1, 1):
            w.part = "peg"; w.plate(at(x + 120 * m, 590, -560), Z, Y, (24, 40, 70), GARDEN)


def basket(w):
    for g in range(8):                                                     # the core's in the washing basket
        y = -640 + 66 * g; R = 420 + 26 * g; n = 34
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * R + Y * y; w.part = "wicker"
            if np.linalg.norm(p) > 500 and abs(abs(o @ X) * R - 490) > 70 or np.linalg.norm(p) > 500 and abs(o @ Z) > 0.55:
                w.plate(p, W.unit(o - Y * 0.35), Y, (math.tau * R / n * 0.84, 20, 58), W.BLUE if g == 7 or i % 6 == 0 else GARDEN)
    floor_(w, -790, GARDEN, "grass", th=22)
    man_(w, at(-880, -520, 300), 430, W.unit(at(0.6, 0.55, 0.55)), WASHING, GOAT, "woman")


def build(w):
    goat(w)
    washing(w)
    basket(w)
    B.first(w, "nostril", "eye", "horn", "ear", "beard", "muzzle", "head", "neck", "leg", "tail", "body", "shirt", "sleeve", "peg", "line", "sheet", "womanface", "woman", "wicker", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(740, 820, 1240).tolist(), "target": at(500, 620, 220).tolist(), "fov": 74},
    "shirt": {"pos": at(980, 120, 1040).tolist(), "target": at(640, 140, 300).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
