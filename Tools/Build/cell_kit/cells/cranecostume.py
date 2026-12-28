"""Somebody in a white sheet with a crane on the end of their arm, leaning over the core to feed a chick.

It thinks they're its mum. They've been doing it since May.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cranecostume"
SEED = 1870
NAME = "You Are Not Allowed to Say Anything"
DESCRIPTION = "There were only fifteen of them left, once, whooping cranes. In all the world. So they've got people bringing up the chicks. But it can't know you're a person, or it'll want to be one. So you've to put a sheet on. It goes right over your head. You've a bit of net to see out of. And you've got a glove on, and the glove's a crane, it's got a beak on it and the beak works. And you go in and you don't say a word. You've to do it all with your hand. And it looks up at you. And you give it a grape. And there's a lad's been doing it all summer. And he's got a cold. And he's gone in, and he's bent over, and it's coming. And he's stood there. And he's sneezed. And it's looked at him. It's looked at the crane, and it's looked up at the sheet. And it's gone, tishoo. And it did it all the way to Florida."
SUBJECT = "keeper in a white costume with a hand puppet raising a whooping crane chick so that it does not learn people"
PARTS = {"nucleus": "Twostepsback", "membrane": "Straightfromthesheep", "cytoplasm": ("Feather", "even"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "a living crane chick who thinks that's its mum",
    "today": "a lad with a sheet on and a cold",
    "needs": "a marsh in Wisconsin, in the summer",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MARSH, SHEET, CRANE = W.TEAMS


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



def person(w):
    """a sheet with a net to see out of"""
    B0 = at(-640, -640, -60)
    for g in range(18):
        t = g / 17; R = 330 - 170 * t ** 0.8 if g < 14 else 160 * math.sqrt(max(0.03, 1 - ((g - 13) / 4.6) ** 2)); y = 78 * g; n = max(8, int(math.tau * R / 62)); lean = X * 190 * t * t
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); fold = 22 * math.cos(a * 7) * (1 - t); p = B0 + lean + Y * y + o * (R + fold); w.part = "sheet"
            if 480 < np.linalg.norm(p) < 1095:
                net = g in (13, 14) and o @ W.unit(at(0.5, 0, 0.85)) > 0.72; w.plate(p, W.unit(o + Y * 0.12), Y, (math.tau * R / n * 0.9, 24, 74), MARSH if net else (W.BLUE if i % 4 == 0 else SHEET))
    A = curve([at(-440, 480, 60), at(-300, 660, 120), at(-60, 760, 180), at(180, 740, 230), at(330, 640, 290)], 560, 1000, 18); tube_(w, A, [(0, 128), (0.3, 96), (0.75, 58), (1, 52)], "sleeve", 32, 20, lambda t, a, i, q: (W.BLUE if i % 4 == 0 else SHEET) if t < 0.62 else CRANE, Z)
    c = at(400, 590, 330); f = W.unit(at(0.50, -0.78, 0.36)); s, u = hd(w, c, f, (84, 82, 104), 120, (29, 28, 29), lambda i, e: SHEET if e[1] > 0.5 else CRANE)   # the glove's a crane
    for m in (-1, 1):
        eye_(w, c + s * m * 66 + u * 18 + f * 42, W.unit(s * m + f * 0.4), u, 46, MARSH)
        w.part = "bill"; rd(w, [c + f * (106 + 28 * k) + u * m * (14 + (5 if m < 0 else 1) * k) for k in range(9)], 40, 34, 27, lambda k, *_: W.BLUE if k % 4 == 3 else CRANE, taper=lambda t: 1.2 - 0.8 * t, normal=u)
    lump(w, c + f * 372 - u * 24, s, u, f, (34, 34, 34), 12, 25, lambda i, e: SHEET, "grape", 32)


def chick(w):
    b = at(640, -330, 330); lump(w, b, X, Y, Z, (190, 158, 158), 240, 34, lambda i, e: W.BLUE if i % 7 == 0 else CRANE, "chick", 42)
    N = [b + at(10 - 1.0 * k, 130 + 26 * k, 40) for k in range(9)]; tube_(w, W.resample(np.array(N), 18), [(0, 84), (1, 56)], "neck", 30, 30, lambda t, a, i, q: CRANE, Z)
    c = b + at(-10, 400, 50); f = W.unit(at(-0.20, 0.80, 0.52)); s, u = hd(w, c, f, (92, 88, 96), 140, (29, 28, 29), lambda i, e: CRANE)   # and it looks up at you
    for m in (-1, 1):
        eye_(w, c + s * m * 74 + u * 10 + f * 40, W.unit(s * m + f * 0.4), u, 50, MARSH)
        w.part = "gape"; rd(w, [c + f * (92 + 26 * k) + u * m * (12 + 10 * k) for k in range(4)], 38, 36, 25, W.BLUE, taper=lambda t: 1.2 - 0.7 * t, normal=u)
        w.part = "wing"; rd(w, [b + at(190 * m, 50 - 30 * k, 20 + 10 * k) for k in range(5)], 90, 40, 29, lambda k, *_: W.BLUE if k == 3 else CRANE, normal=X * m, taper=lambda t: 1.1 - 0.6 * t)
        L = [b + at(70 * m, -170 - 36 * k, 20 + 16 * (k == 3)) for k in range(6)]; w.part = "leg"; rd(w, [p for p in L if np.linalg.norm(p) < 1085], 34, 44, 34, CRANE)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [L[-1] - Y * 10 + W.unit(at(0.6 * g, 0, 1)) * 32 * k for k in range(1, 5)], 26, 40, 30, CRANE, normal=Y)


def marsh(w):
    for j in range(7):
        r = 330 + 112 * j; n = int(math.tau * r / 104)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * (715 + 8 * math.sin(a * 5 + j)); w.part = "water"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.86, 12, 100), W.BLUE if (i + 2 * j) % 7 == 0 else MARSH)
    for q in range(60):
        a = math.radians(188 + 164 * ((q * 0.618) % 1)); r = 640 + 260 * ((q * 0.7549) % 1); h = 9 + q % 9; o = X * math.cos(a) + Z * math.sin(a); w.part = "reed"; b = 0.02 * math.sin(q * 1.7)
        Q = [o * r + Y * (-660 + 62 * k) + X * b * 14 * k * k for k in range(h)]; Q = [p for p in Q if 520 < np.linalg.norm(p) < 1085]
        if len(Q) > 3:
            rd(w, Q, 20, 20, 60, MARSH)
            if q % 3 == 0 and np.linalg.norm(Q[-1]) < 1020:
                w.part = "mace"; rd(w, [Q[-1] + Y * (44 + 36 * k) for k in range(3)], 46, 44, 35, SHEET)


def build(w):
    person(w)
    chick(w)
    marsh(w)
    B.first(w, "eye", "grape", "bill", "head", "sleeve", "gape", "neck", "wing", "leg", "toe", "chick", "sheet", "mace", "reed", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 700, 1240).tolist(), "target": at(260, 420, 240).tolist(), "fov": 78},
    "net": {"pos": at(-520, 420, 1260).tolist(), "target": at(-420, 240, 60).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Heron", "Mass"), ("Dragonfly", "Time"), ("Minnow", "Charge"), ("Swallow", "Space"))]
HIVES = []
