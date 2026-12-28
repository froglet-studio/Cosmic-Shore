"""A hen that hasn't got many feathers with a cardigan on, and the core's what's inside the cardigan.

Somebody's done her the buttons up.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hencardigan"
SEED = 1812
NAME = "She Is a Medium"
DESCRIPTION = "There's a hen come out of one of them big sheds. She'd never been outside. And she'd hardly a feather on her, she was like something you'd put in the oven. And there's a lady up the road, she's had four of them off a van. And it was November. So she's knitted them all a cardigan. She'd got a pattern for a tea cosy and she's put two holes in it. And they've gone out in the yard in a line, in their cardigans, and they've stopped. Because there was a sky. They'd none of them seen one. And they've looked at it for about ten minutes with one eye and then with the other. And then one of them's found a worm. And come the spring she'd got all her feathers in, and it didn't fit her. And she wouldn't have it off. The lady had to do her a bigger one."
SUBJECT = "a rescued battery hen with no feathers wearing a knitted cardigan"
PARTS = {"nucleus": "Lowerthanthat", "membrane": "Roots", "cytoplasm": ("Feather", "even"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "a living hen who had never seen a sky",
    "today": "a lady up the road with a pattern for a tea cosy",
    "needs": "a yard in November",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
YARD, CARDIGAN, HEN = W.TEAMS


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


def hen(w):
    N = curve([at(430, 560, 40), at(520, 700, 110), at(500, 840, 170)], 640, 1050, 18); tube_(w, N, [(0, 136), (0.6, 92), (1, 80)], "neck", 32, 46, lambda t, f, i, q: W.BLUE if i % 4 == 3 and q % 2 else HEN, Z)
    c = at(520, 770, 270); f = W.unit(at(0.50, -0.14, 0.86)); s, u = hd(w, c, f, (132, 130, 134), 220, (30, 25, 30), lambda i, d: HEN)
    for m in (-1, 1):
        eye_(w, c + s * m * 94 + u * 26 + f * 66, W.unit(s * m + f * 0.8), u, 58, YARD)
        for k in range(3):
            w.part = "wattle"; w.plate(c + f * 122 + s * m * 26 - u * (76 + 27 * k), W.unit(f + s * m * 0.4), u, (36 - 6 * k, 32, 26), HEN)
    for k in range(4):
        w.part = "bill"; w.plate(c + f * (142 + 25 * k) - u * (4 + 5 * k), W.unit(u + f * 0.2), f, (66 - 14 * k, 44 - 6 * k, 25), W.BLUE)
    for g in range(5):                                                     # she's got a comb, at least
        w.part = "comb"; rd(w, [c + f * (52 - 32 * g) + u * (138 + 27 * k) for k in range(3 if g in (1, 2) else 2)], 40, 38, 27, HEN, normal=s)
    for q in range(9):                                                     # what there is of a tail
        d = W.unit(at(-0.75 - 0.05 * q, 0.95 - 0.17 * q, 0.10 * (-1) ** q)); w.part = "tail"; rd(w, [at(-560, 470, 20 + 20 * (-1) ** q) + d * (50 + 40 * k) for k in range(9 - abs(q - 3))], 42, 50, 38, lambda k, *_, q=q: W.BLUE if k > 5 else HEN, taper=lambda t: 1.1 - 0.5 * t, normal=Z)
    for x, z, y1 in ((210, 170, -620), (-170, -60, -600)):
        L = curve([at(x, -640, z), at(x + 30, -760, z + 20), at(x + 10, -900, z)], 640, 1000, 20); tube_(w, L, [(0, 74), (0.4, 40), (1, 34)], "leg", 26, 44, lambda t, f1, i, q: W.BLUE if i % 3 == 0 else HEN, Z)
        for t in (-0.6, 0, 0.6, math.pi):
            d = X * math.cos(t) + Z * math.sin(t); w.part = "toe"; rd(w, [L[-1] - Y * 20 + d * (24 + 27 * k) for k in range(6 if t < 3 else 3)], 32, 34, 26, lambda k, *_: W.BLUE if k == 5 else HEN)


def cardigan(w):                                                           # she'd got a pattern for a tea cosy
    n = 62; Q = []
    for i in range(n + 1):
        a = i / n * math.tau; r = 640 + 26 * math.cos(a) - 34 * math.sin(a); Q.append(at(r * math.cos(a) * 1.05, r * math.sin(a), 20 + 30 * math.cos(a)))
    P = W.resample(np.array(Q), 30)[:-1]; m0 = len(P)
    for i, p in enumerate(P):
        t = W.unit(P[(i + 1) % m0] - P[i - 1]); o = W.unit(p - Z * (p @ Z)); R = 150 + 34 * abs(math.sin(math.pi * i / m0))
        for q in range(22):
            a = q / 22 * math.tau; v = o * math.cos(a) + Z * math.sin(a); w.part = "knit"
            st = (q + (0 if (i // 2) % 2 else 1)) % 2; pat = i % 14 in (5, 6, 7) and (q + i) % 4 < 2
            w.plate(p + v * (R + (7 if st else 0)), v, t, (math.tau * R / 22 * 0.90, 10, 27), W.BLUE if pat or i % 14 in (3, 9) else CARDIGAN)
    for i in range(9):                                                     # the buttons
        a = math.radians(-128 + 9.5 * i); o = at(math.cos(a), math.sin(a), 0); w.part = "button"; p = o * 640 + Z * 215
        for k in range(8):
            g = k / 8 * math.tau; v = X * math.cos(g) + Y * math.sin(g); w.plate(p + v * 26, Z, v, (19, 40, 26), YARD) if i % 2 == 0 else None
    for e, d, R in ((at(440, 560, 40), W.unit(at(0.45, 0.85, 0.3)), 158), (at(-500, 440, 20), W.unit(at(-0.8, 0.55, 0)), 128)):      # a collar on it
        g1 = W.unit(np.cross(d, Z)); g2 = np.cross(g1, d)
        for j in range(3):
            for i in range(20):
                a = i / 20 * math.tau; v = g1 * math.cos(a) + g2 * math.sin(a); w.part = "collar"; w.plate(e + d * (30 + 32 * j) + v * (R + 6 * j), v, d, (math.tau * R / 20 * 0.9, 26, 29), W.BLUE if i % 2 else CARDIGAN)


def yard(w):
    slab(w, "ground", at(0, -960, 40), X * 1100, Z * 840, 15, 11, ANY, lambda i, j: W.BLUE if (i * 3 + j * 5) % 9 == 0 else YARD, 14)
    for q in range(13):                                                    # and there was a sky, over the top of this
        x = -900 + 150 * q; w.part = "fence"
        if abs(x) > 0:
            rd(w, [at(x, -760 + 46 * k, -560) for k in range(12)], 86, 15, 44, lambda k, *_: W.BLUE if k == 11 else YARD, normal=Z)
    for y in (-620, -400):
        w.part = "fence"; rd(w, [at(-880 + 60 * k, y, -500) for k in range(30)], 40, 20, 56, YARD, normal=Z)
    for q, x in enumerate((-880, 880)):                                    # the other ones, looking up
        p = at(x, -560, 260); lump(w, p, X, Y, Z, (96, 80, 78), 60, 32, lambda i, d: W.BLUE if int((d[0] + 1) * 5) % 3 == 0 else CARDIGAN, "mate", 28); sx = 1 if x < 0 else -1
        w.part = "matehead"; rd(w, [p + at(70 * sx + 9 * k * sx, 78 + 30 * k, 0) for k in range(4)], 56, 56, 28, HEN); lump(w, p + at(116 * sx, 216, 0), X, Y, Z, (46, 42, 42), 18, 27, lambda i, d: HEN, "matehead", 28); w.part = "matehead"; w.plate(p + at(150 * sx, 256, 0), Y, X, (24, 26, 52), W.BLUE)


def build(w):
    hen(w)
    cardigan(w)
    yard(w)
    B.first(w, "eye", "bill", "comb", "wattle", "head", "collar", "neck", "tail", "toe", "leg", "button", "knit", "matehead", "mate", "fence", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 800, 1240).tolist(), "target": at(360, 600, 140).tolist(), "fov": 78},
    "buttons": {"pos": at(-420, -420, 1120).tolist(), "target": at(-160, -420, 160).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
