"""A camel with its lipstick on over the core, being done with hair spray, and a judge with a board.

It's the lashes they look at. It knows that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "camelbeauty"
SEED = 1841
NAME = "She Would Like to Work with Children"
DESCRIPTION = "They have a beauty contest in the desert, and it's for camels. It's very big. There's forty million pound in it. They have to have a long neck and big feet and a nice droopy lip. And it's got to be her own lip. There's people been putting filler in, and there's a vet comes round with a thing to check. And they threw forty three of them out one year. And there's one stood there and she's had her hair done, she's been up since four. And she's got her eyelashes, there's two rows, and she's let them down at the judge. And he's written something. And the one next to her's gone, hm. And they walk them up and down, and they turn them round at the end, and they've to look as if they've not noticed anybody. And that's not a trouble, for a camel. And she's won it. And she's spat at him. He said it's what sets them apart."
SUBJECT = "camel beauty contest in the desert, a camel with lipstick and long lashes, hair spray and a judge"
PARTS = {"nucleus": "Bigwednesday", "membrane": "Agoodlikeness", "cytoplasm": ("Petal", "even"), "sky": "Tophalfopen"}
ORIGIN = {
    "maker": "a living camel who has been up since four",
    "today": "a judge with a board, and a man with the hair spray",
    "needs": "a desert, on the big day",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, STAFF, CAMEL = W.TEAMS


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



def camel(w):
    P = curve([at(-600, 400, 0), at(-480, 560, 0), at(-260, 640, 0), at(-60, 800, 0), at(140, 640, 10), at(360, 560, 30), at(470, 450, 50)], 540, 960, 18); tube_(w, P, [(0, 116), (0.25, 170), (0.5, 150), (0.75, 172), (1, 124)], "body", 38, 11, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else CAMEL, Z)
    N = curve([at(470, 440, 60), at(600, 350, 90), at(730, 440, 120), at(730, 600, 150), at(690, 680, 180)], 500, 1010, 18); tube_(w, N, [(0, 116), (0.4, 84), (1, 68)], "neck", 34, 13, lambda t, a, i, q: W.BLUE if i % 8 == 0 else CAMEL, Z)
    c = at(670, 710, 220); f = W.unit(at(0.50, -0.10, 0.86)); s, u = hd(w, c, f, (104, 100, 120), 170, (30, 24, 30), lambda i, d: CAMEL)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 26 + f * 60, W.unit(s * m + f * 0.9), u, 48, SAND)
        for j in range(4):                                                 # it's the lashes they look at
            w.part = "lash"; o = c + s * m * (70 + 16 * j) + u * 66 + f * (104 - 14 * j); w.plate(o, W.unit(u + f * 0.4), W.unit(f + s * m * 0.5 + u * 0.4), (13, 40, 56), STAFF)
        w.part = "ear"; rd(w, [c + s * m * (92 + 20 * k) + u * (76 + 12 * k) - f * 30 for k in range(3)], 34, 36, 22, CAMEL, normal=f)
    for g in range(4):
        R = 60 - 2 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) * 1.1 + u * math.sin(a) * 0.8; w.part = "muzzle"; w.plate(c + f * (112 + 25 * g) - u * 26 + o * R, W.unit(o), f, (math.tau * R / 10 * 0.88, 24, 24), W.BLUE if g == 0 else CAMEL)
    for i in range(-3, 4):                                                 # she's got her lipstick on
        for t in (-1, 1):
            w.part = "lips"; w.plate(c + f * 222 - u * (52 - t * 17 + 3 * i * i * (0.4 if t > 0 else -0.6)) + s * 21 * i, f, u, (20, 44, 30), STAFF)
    for x, z, b in ((400, 140, 30), (330, -130, -30), (-440, 140, -20), (-500, -130, 40)):
        L = curve([at(x, 430, z), at(x + b * 0.4, 120, z), at(x + b, -200, z), at(x + b, -590, z)], 470, 1000, 19); tube_(w, L, [(0, 104), (0.42, 56), (0.5, 66), (1, 42)], "leg", 32, 14, lambda t, a, i, q: W.BLUE if 0.46 < t < 0.52 else CAMEL, Z); lump(w, L[-1] + at(20, -30, 0), X, Y, Z, (84, 30, 64), 22, 30, lambda i, d: CAMEL, "foot", 24)
    w.part = "tail"; rd(w, [at(-660 - 14 * k, 380 - 40 * k, 0) for k in range(7)], 32, 40, 38, lambda k, *_: W.BLUE if k == 6 else CAMEL)


def staff(w):
    h, s = man_(w, at(850, -600, 300), 480, W.unit(at(-0.3, 0.3, 0.9)), STAFF, SAND, "judge"); b = at(700, -270, 500)
    for i in range(4):
        for j in range(5):
            w.part = "board"; w.plate(b + X * 40 * (i - 1.5) + Y * 40 * (j - 2), W.unit(at(0, 0.35, 1)), Y, (38, 36, 38), W.BLUE if j == 4 or (i + j) % 3 == 0 else STAFF)
    h, s = man_(w, at(-850, -600, 260), 460, W.unit(at(0.5, 0.6, 0.6)), STAFF, SAND, "hair"); c = at(-760, 60, 420); d = W.unit(at(0.35, 0.92, -0.2)); e = W.unit(np.cross(d, Z)); g = np.cross(d, e)
    for k in range(6):
        R = 42 if k < 5 else 24
        for i in range(8):
            a = i / 8 * math.tau; o = e * math.cos(a) + g * math.sin(a); w.part = "can"; w.plate(c + d * 34 * k + o * R, o, d, (math.tau * R / 8 * 0.9, 34, 32), W.BLUE if k in (1, 5) else STAFF)
    for q in range(5):
        v = W.unit(d + e * 0.16 * (q - 2)); w.part = "spray"; rd(w, [c + d * 210 + v * 52 * k for k in range(1, 5)], 16, 36, 34, W.BLUE)
    b = at(-170, 380, 330)                                                 # and she's won it
    for r, n, col in ((36, 7, W.BLUE), (76, 12, STAFF), (112, 16, W.BLUE)):
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "rosette"; w.plate(b + o * r, Z, o, (math.tau * r / n * 0.86, 40, 36), col)
    for m in (-1, 1):
        w.part = "rosette"; rd(w, [b + at(m * (36 + 10 * k), -130 - 34 * k, 0) for k in range(4)], 44, 40, 32, STAFF, normal=Z)


def sand(w):
    for j in range(6):
        r = 440 + 116 * j; n = int(math.tau * r / 112)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * (-700 + 26 * math.sin(a * 3 + r * 0.012)); w.part = "sand"
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Y + o * 0.12 * math.cos(a * 3 + r * 0.012)), o, (math.tau * r / n * 0.88, 13, 106), W.BLUE if j == 3 else SAND)


def build(w):
    camel(w)
    staff(w)
    sand(w)
    B.first(w, "lash", "lips", "eye", "muzzle", "ear", "head", "neck", "rosette", "foot", "leg", "body", "tail", "can", "spray", "judgeface", "board", "judge", "hairface", "hair", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 760, 1240).tolist(), "target": at(480, 520, 160).tolist(), "fov": 76},
    "spray": {"pos": at(-560, 120, 1200).tolist(), "target": at(-380, 60, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Gecko", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
