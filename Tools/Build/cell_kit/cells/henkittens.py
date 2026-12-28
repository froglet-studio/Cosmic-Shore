"""A hen sat right over the core with her wings down, and kittens looking out from underneath.

She hasn't been told. She thinks they're coming on very well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "henkittens"
SEED = 1872
NAME = "She Thinks They Are Coming On Nicely"
DESCRIPTION = "There's a farm in Texas and there'd been a big storm, and they'd gone out in the morning to look at the barn. And there's a hen, and she's sat down. She's got no eggs, she'd been trying for weeks. And she won't shift. And the feller's lifted her wing up to see what she's got. And there's a face. And he's lifted the other one and there's another. It's kittens. There's three of them and they've lost their mum, and they're under a hen. And they're warm as toast. And one's got straw on its head. And she's looked at him. And she's put her wing back down. So they've left her. And she's had them out in the yard, showing them how to scratch. And they're doing it. They're scratching. And the one's climbed up the post, and she's stood at the bottom of the post, shouting. She'd not known they could do that."
SUBJECT = "hen sitting on a litter of orphan kittens as if they were chicks"
PARTS = {"nucleus": "Inthirtyminutes", "membrane": "Isitstillthere", "cytoplasm": ("Feather", "even"), "sky": "Laidthismorning"}
ORIGIN = {
    "maker": "a living hen who had been trying for weeks",
    "today": "a cat who will be back for them",
    "needs": "a barn in Texas, the morning after a storm",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARN, KITTENS, HEN = W.TEAMS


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
    C0 = at(0, 150, -70); A, Bv, C = 660, 590, 560
    for g in range(9):                                                     # she's put her wing back down
        e = math.radians(4 + 10.4 * g); n = max(6, int(math.tau * 610 * math.cos(e) / 92))
        for i in range(n):
            a = (i + 0.5 * (g % 2)) / n * math.tau; d = X * math.cos(e) * math.cos(a) + Y * math.sin(e) + Z * math.cos(e) * math.sin(a); p = C0 + X * A * (d @ X) + Y * Bv * (d @ Y) + Z * C * (d @ Z); nn = W.unit(X * (d @ X) / A + Y * (d @ Y) / Bv + Z * (d @ Z) / C); up = W.unit(-Y + nn * (nn @ Y))
            if g < 4 and d @ Z > 0.60:
                continue
            w.part = "back"
            if np.linalg.norm(p) > 480:
                w.plate(p, W.unit(nn + up * 0.22), up, (78, 14, 104), W.BLUE if (i + 2 * g) % 6 == 0 else HEN)
    for m in (-1, 1):
        for g in range(7):
            w.part = "wing"; a = math.radians(-34 + 15 * g); o = X * m * math.cos(a) * 1.0 + Z * math.sin(a); rd(w, [p for p in (o * (680 + 10 * k) + Y * (250 - 74 * k) for k in range(8 - abs(g - 3) // 2)) if np.linalg.norm(p) < 1085], 74, 22, 70, lambda k, *_, g=g: W.BLUE if (k + g) % 4 == 3 else HEN, normal=o)
    N = curve([at(300, 640, 120), at(430, 780, 190), at(440, 860, 240)], 600, 1000, 18); tube_(w, N, [(0, 170), (1, 98)], "neck", 34, 16, lambda t, a, i, q: W.BLUE if i % 4 == 0 else HEN, Z)
    c = at(445, 850, 270); f = W.unit(at(0.50, -0.30, 0.81)); s, u = hd(w, c, f, (106, 104, 110), 170, (30, 32, 30), lambda i, d: HEN)
    for k in range(4):
        w.part = "bill"; w.plate(c + f * (112 + 24 * k) - u * 8 * k, u, f, (58 - 13 * k, 46, 23), W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 18 + f * 48, W.unit(s * m + f * 0.6), u, 50, BARN); lump(w, c + f * 96 - u * 92 + s * 24 * m, s, u, f, (22, 40, 22), 7, 24, lambda i, d: KITTENS, "wattle", 32)
    for k in range(5):
        w.part = "comb"; w.plate(c + u * (120 + 14 * (k % 2)) + f * (56 - 34 * k), s, u, (32, 44, 60), KITTENS)
    for g in range(7):
        w.part = "tail"; v = W.unit(at(-0.62, 0.72 - 0.10 * abs(g - 3), 0.16 * (g - 3))); rd(w, [p for p in (at(-470, 520, -80 + 26 * (g - 3)) + v * 58 * k for k in range(1, 8)) if np.linalg.norm(p) < 1100], 52, 40, 55, lambda k, *_, g=g: W.BLUE if k % 3 == 2 else HEN, normal=Z)


def kitten(w, c, k, q):
    f = W.unit(at(0.10 * (q - 1), 0.30, 1.0)); s, u = hd(w, c, f, (128 * k, 112 * k, 110 * k), int(190 * k), (31, 60, 31), lambda i, d: W.BLUE if d[1] > 0.3 and i % 3 == 0 else KITTENS)
    for m in (-1, 1):
        eye_(w, c + s * m * 52 * k + u * 14 * k + f * 104 * k, W.unit(f + s * m * 0.3), u, 48 * k, BARN); w.part = "catear"
        for j in range(3):
            w.plate(c + s * m * (84 - 4 * j) * k + u * (98 + 28 * j) * k, f, u, ((66 - 22 * j) * k, 50, 26 * k), W.BLUE if j == 0 else KITTENS)
        for j in range(3):
            w.part = "whisker"; rd(w, [c + s * m * (110 + 30 * i) * k - u * (24 + 16 * j) * k + f * 78 * k for i in range(3)], 11, 34, 28, W.BLUE)
        lump(w, c + s * m * 84 * k - u * 156 * k + f * 74 * k, s, u, f, (44 * k, 34 * k, 50 * k), 14, 26, lambda i, d: W.BLUE if d[2] > 0.4 else KITTENS, "paw", 50)
    w.part = "catnose"; w.plate(c + f * 126 * k - u * 20 * k, f, u, (28, 40, 22), HEN)


def barn(w):
    for q in range(150):
        a = q * W.GOLDEN; r = 420 + 560 * ((q * 0.7549) % 1); p = at(r * math.cos(a), -640 + 50 * ((q * 0.5698) % 1), r * math.sin(a)); w.part = "straw"
        if np.linalg.norm(p) < 1080:
            w.plate(p, W.unit(at(0.3 * math.sin(q), 1, 0.3 * math.cos(q))), W.unit(at(math.cos(q * 2.4), 0, math.sin(q * 2.4))), (30, 15, 150), W.BLUE if q % 6 == 0 else BARN)
    for i in range(-7, 8):
        w.part = "board"; rd(w, [p for p in (at(134 * i, -560 + 118 * k, -700) for k in range(13)) if 520 < np.linalg.norm(p) < 1085], 122, 10, 110, lambda k, *_, i=i: W.BLUE if (k + 2 * i) % 7 == 0 else BARN, normal=Z)
    lump(w, at(-720, -470, 420), X, Y, Z, (110, 74, 82), 60, 34, lambda i, d: W.BLUE if i % 5 == 0 else BARN, "bucket", 26)


def build(w):
    kitten(w, at(-10, -390, 560), 1.15, 1)
    kitten(w, at(-400, -350, 480), 1.0, 0)
    kitten(w, at(380, -360, 490), 1.0, 2)
    hen(w)
    barn(w)
    B.first(w, "catnose", "eye", "whisker", "catear", "paw", "bill", "wattle", "comb", "head", "neck", "wing", "tail", "back", "bucket", "straw", "board")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 900, 1240).tolist(), "target": at(360, 680, 180).tolist(), "fov": 74},
    "kittens": {"pos": at(60, -120, 1360).tolist(), "target": at(0, -320, 460).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Moth", "Space"))]
HIVES = []
