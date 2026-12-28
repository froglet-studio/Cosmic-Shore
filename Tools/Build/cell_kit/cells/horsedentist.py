"""A horse with its mouth open as wide as it goes and the core in it, and a dentist up to her elbow.

It's had its eye on the bucket.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsedentist"
SEED = 1902
NAME = "It Will Just Feel a Bit Numb Down the One Side"
DESCRIPTION = "There's a woman and she does horses. Teeth. She's got a light on her head and she's got a file, it's as long as her arm. Because they don't stop. They keep coming up, a horse's teeth, all its life, and it's to grind them down on something. And this one's been leaving its carrots. So they've put a thing on it to keep its mouth open. And she's gone in, right up to the elbow. And you can hear it going, it's like somebody sawing a step. And it's stood there. It's got one eye on her and one eye on the bucket. She says, any trouble with the hot and cold."
SUBJECT = "horse having its teeth rasped by an equine dentist"
PARTS = {"nucleus": "Visitinghours", "membrane": "Foam", "cytoplasm": ("Tooth", "even"), "sky": "Tophalfopen"}
ORIGIN = {
    "maker": "a living horse who has been leaving its carrots",
    "today": "a woman with a light on her head",
    "needs": "a stable yard with a bucket in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TACK, DENTIST, HORSE = W.TEAMS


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

def ring_(a, r, z=0.0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z


def horse(w):
    P = curve([at(740, 380, -60), at(560, 600, -30), at(300, 690, 0), at(-120, 670, 40), at(-500, 600, 80), at(-740, 480, 110)], 640, 1000, 18)
    tube_(w, P, [(0, 190), (0.22, 218), (0.5, 156), (0.8, 134), (0.93, 158), (1, 126)], "head", 44, 12, fur(HORSE, 17), Z)
    J = curve([at(640, 120, 20), at(600, -310, 10), at(330, -600, 30), at(-60, -650, 70), at(-420, -580, 110), at(-600, -470, 130)], 570, 1000, 18)
    tube_(w, J, [(0, 150), (0.2, 140), (0.6, 92), (1, 112)], "jaw", 42, 13, fur(HORSE, 17), Z)
    N = curve([at(700, 560, -210), at(850, 270, -240), at(900, -100, -250), at(850, -440, -270)], 600, 1000, 18); tube_(w, N, [(0, 150), (0.5, 170), (1, 160)], "neck", 50, 11, fur(HORSE, 17), Z)
    e = at(330, 740, 210); o = W.unit(at(0.05, 0.25, 1)); u = W.unit(np.cross(o, X))
    for r, n, k, C in ((96, 18, 40, W.BLUE), (50, 11, 44, TACK), (14, 3, 30, W.BLUE)):
        for i in range(n):
            a = i / n * math.tau; v = X * math.cos(a) * 1.2 + u * math.sin(a); w.part = "eye"; w.plate(e + v * r + o * 20, o, v, (math.tau * r / n * 0.92, 40, k), C)
    for m in (0, 1):
        w.part = "ear"; b = at(480 + 110 * m, 770 - 60 * m, 150 - 150 * m); v = W.unit(at(0.34 + 0.2 * m, 0.92, 0.0)); rd(w, [b + v * 40 * k for k in range(7)], 116, 34, 39, lambda k, *_: W.BLUE if k in (1, 2) else HORSE, normal=Z, taper=lambda t: 1.1 - 0.8 * t)
    hoop_(w, at(-690, 490, 225), X, Y, 44, "nostril", 60, 40, lambda i: TACK, 500)
    for q in range(15):                                                    # a mane
        b = at(640 + 300 * math.sin(math.pi * (q + 2) / 18), 700 - 84 * q, -60 - 6 * q); w.part = "mane"; rd(w, [p for p in (b + at(30 * k + 14 * math.sin(k + q), -14 * k, -10 * k) for k in range(9)) if np.linalg.norm(p) < 1085], 66, 58, 33, lambda k, *_, q=q: W.BLUE if (k + q) % 4 == 0 else TACK, normal=Z)


def teeth(w):
    for m, a0, a1, r in ((1, 38, 142, 520), (-1, -52, -148, 520)):         # they don't stop
        for q in range(13):
            for z in (-90, 90):
                a = math.radians(a0 + (a1 - a0) * q / 12); o = ring_(a, 1); p = o * r + Z * z; t = np.cross(Z, o); w.part = "tooth"; w.plate(p, Z, o, (54, 72, 84), W.BLUE)
    for m in (-1, 1):
        for q in range(-2, 3):
            b = at(-650 + 26 * abs(q), 400 if m > 0 else -390, 110 + 52 * q); w.part = "incisor"; w.plate(b, X, Y, (46, 48, 104), W.BLUE)
    T = curve([at(330, -500, 0), at(-60, -540, 90), at(-420, -450, 210), at(-600, -330, 300), at(-660, -460, 390)], 500, 1000, 20); w.part = "tongue"
    for j in (-1, 0, 1):
        rd(w, [p + Z * 44 * j + Y * 12 * abs(j) for p in T], 44, 34, 19, DENTIST, normal=Y)
    w.part = "gag"; rd(w, [at(-520, 350 - 58 * k, 190) for k in range(13)], 34, 44, 54, lambda k, *_: W.BLUE if k % 3 == 0 else TACK)
    for k in (0, 1):
        H = [p + (Z * (195 if k else 150)) for p in (at(-300, 900 - 70 * i, 0) for i in range(5))]; w.part = "halter"; rd(w, H, 74, 50, 66, TACK, normal=Z)
    w.part = "halter"; rd(w, curve([at(-300, 560, 240), at(60, 650, 250), at(430, 560, 230), at(700, 380, 170)], 560, 1000, 50), 74, 50, 46, lambda k, *_: W.BLUE if k % 5 == 2 else TACK, normal=Z)


def dentist(w):
    h, s = man_(w, at(-900, -470, 230), 520, W.unit(at(0.8, 0.1, 0.55)), DENTIST, TACK, "vet"); f = W.unit(at(0.8, 0.1, 0.55)); w.part = "lamp"; w.plate(h + f * 100 + Y * 60, f, Y, (58, 40, 58), W.BLUE)
    A = curve([at(-840, -160, 360), at(-700, -190, 480), at(-540, -60, 470)], 560, 1040, 18); tube_(w, A, [(0, 66), (1, 48)], "arm", 32, 28, lambda t, a, i, q: W.BLUE if i % 6 == 5 else DENTIST, Z)
    F = [at(-900 + 46 * k, -110 + 12 * k, 560 - 3 * k) for k in range(17)]; w.part = "file"; rd(w, F, 70, 60, 45, lambda k, *_: TACK if k % 2 else W.BLUE, normal=Z)
    floor_(w, -850, DENTIST, "yard", th=24)
    for g in range(4):                                                     # one eye on the bucket
        hoop_(w, at(300, -860 + 56 * g, 430), X, Z, 92 + 10 * g, "bucket", 52, 34, lambda i, g=g: W.BLUE if g == 2 else DENTIST, 600)
    for m in (-1, 1):
        w.part = "door"; rd(w, [p for p in (at(980 * m, y, -330) for y in range(-420, 421, 56)) if np.linalg.norm(p) < 1090], 78, 36, 53, lambda k, *_: W.BLUE if k % 4 == 0 else DENTIST)


def build(w):
    horse(w)
    teeth(w)
    dentist(w)
    B.first(w, "eye", "nostril", "incisor", "tooth", "ear", "halter", "file", "arm", "lamp", "tongue", "gag", "head", "jaw", "mane", "neck", "vetface", "vet", "bucket", "door", "yard")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eye": {"pos": at(330, 800, 1300).tolist(), "target": at(300, 560, 120).tolist(), "fov": 76},
    "mouth": {"pos": at(-760, 120, 1260).tolist(), "target": at(-460, 20, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Swallow", "Time"), ("Mouse", "Charge"), ("Moth", "Space"))]
HIVES = []
