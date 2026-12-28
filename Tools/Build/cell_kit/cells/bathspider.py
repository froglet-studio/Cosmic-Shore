"""Looking down into a bath with a spider in it, standing over the core, and the core's the plug.

Somebody's put a towel over the side for it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bathspider"
SEED = 1789
NAME = "It Was Only After a Drink of Water"
DESCRIPTION = "There's somebody gone in to have a bath and there's one in it. And it's a big one, you can see its knees. And it's gone up the side and it's got halfway and it's slid down again. It's been doing that since about two in the morning. Everybody thinks they come up the plug. They don't, there's a bend. It was on the ceiling and it was thirsty and it came down for a drink. And you can't get out, it's like glass, for them. So she's stood on the toilet in a towel and she's said, right. And it's said nothing. And she's got the other towel, and she's hung it over the side, at arm's length, and she's gone and shut the door. And she's given it ten minutes. And it's gone, it's used it like a ladder. And now she doesn't know where it is."
SUBJECT = "a house spider stuck in a bath with a towel as a ladder"
PARTS = {"nucleus": "Oneatatime", "membrane": "Neverputmuchin", "cytoplasm": ("Bubbles", "even"), "sky": "Itwasthisbig"}
ORIGIN = {
    "maker": "a living spider who'd come down for a drink",
    "today": "somebody stood on the toilet in a towel",
    "needs": "a bathroom, at ten at night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BATH, TOWEL, SPIDER = W.TEAMS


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


def spider(w):
    c = at(0, 660, 250); lump(w, c, X, Y, Z, (132, 122, 100), 190, 32, lambda i, d: W.BLUE if abs(d[0]) < 0.14 else SPIDER, "chest", 26)
    P = curve([at(0, 790, 240), at(0, 900, 250), at(0, 1000, 230)], 700, 1100, 19); tube_(w, P, [(0, 70), (0.4, 132), (1, 60)], "belly", 34, 26, lambda t, f, i, q: W.BLUE if i % 3 == 1 and abs(math.sin(f)) > 0.4 else SPIDER, X)
    for k, (x, y, r) in enumerate(((-34, -30, 48), (34, -30, 48), (-92, -8, 38), (92, -8, 38), (-38, 44, 34), (38, 44, 34), (-96, 48, 30), (96, 48, 30))):
        w.part = "eye"; p = c + at(x, y - 40, 104 - 0.004 * x * x); w.plate(p, W.unit(at(x * 0.004, -0.35, 1)), Y, (r, 34, r), W.BLUE); w.plate(p + W.unit(at(x * 0.004, -0.35, 1)) * 28, W.unit(at(x * 0.004, -0.35, 1)), Y, (r * 0.45, 22, r * 0.45), BATH)
    for m in (-1, 1):
        w.part = "jaw"; rd(w, [c + at(m * (44 + 4 * k), -122 - 25 * k, 120 + 10 * k) for k in range(4)], 50, 44, 26, lambda k, *_: W.BLUE if k == 3 else SPIDER)
        w.part = "feeler"; rd(w, curve([c + at(m * 104, -90, 110), at(210 * m, 520, 440), at(170 * m, 400, 530)], 560, 900, 26), 34, 34, 26, lambda k, *_: W.BLUE if k % 4 == 3 else SPIDER)
        for a0, knee, foot in ((62, (430, 1000), (620, 850)), (18, (640, 860), (940, 420)), (-14, (720, 640), (900, -160)), (-40, (590, 430), (620, -640))):
            K = [c + at(m * 118, a0, 40), at(m * knee[0] * 0.62, 660 + (knee[1] - 660) * 0.55, 400), at(m * knee[0], knee[1] * 0.94, 420), at(m * (knee[0] + foot[0]) / 2 * 1.06, (knee[1] + foot[1]) / 2, 300), at(m * foot[0], foot[1], 60)]
            Q = curve(K, 600, 1095, 24); n = len(Q); w.part = "leg"; tube_(w, Q, [(0, 46), (0.45, 38), (1, 22)], "leg", 27, 15, lambda t, f, i, q: W.BLUE if i % 9 in (0, 1) else SPIDER, Z)
            for k in range(3, n - 2, 3):                                   # and they're hairy
                d = W.unit(np.cross(Q[k + 1] - Q[k], Z)); w.part = "hair"; w.plate(Q[k] + d * 62, Z, d, (13, 18, 40), SPIDER); w.plate(Q[k] - d * 62, Z, d, (13, 18, 40), SPIDER)


def bath(w):
    n = 74
    for j in range(8):
        k = (0.62, 0.72, 0.82, 0.90, 0.96, 0.99, 1.0, 1.05)[j]; z = (-430, -425, -400, -340, -250, -150, -50, 20)[j]
        for i in range(n):
            a = i / n * math.tau; x = 850 * math.cos(a); y = 1000 * math.sin(a); o = W.unit(at(math.cos(a), math.sin(a) * 0.85)); p = at(x * k, y * k, z); w.part = "rim" if j == 7 else "bath"
            if 480 < np.linalg.norm(p) < 1112 and (j == 7 or (i + j) % 2 == 0 or j < 3):
                w.plate(p, W.unit(Z * (1 - 0.13 * j) - o * 0.14 * j) if j < 7 else Z, o, (math.hypot(850 * math.sin(a), 1000 * math.cos(a)) * k * math.tau / n * 0.9, 12 if j < 7 else 30, 66 if j < 7 else 58), W.BLUE if j == 7 and i % 6 == 0 or j == 0 else BATH)
    for r, m in ((520, 40), (470, 0)):                                     # there's a bend
        for i in range(m):
            a = i / m * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "plug"; w.plate(o * r - Z * 180, W.unit(Z + o * 0.4), o, (math.tau * r / m * 0.88, 34, 52), W.BLUE if i % 4 == 0 else BATH)
    for k in range(40):                                                    # and the chain
        w.part = "chain"; a = k / 40; p = at(120 * math.sin(6 * a), -520 - 500 * a, -120 + 200 * a); w.plate(p, Z if k % 2 else X, Y, (24, 14, 15), W.BLUE)
    for m in (-1, 1):
        c = at(150 * m, -1000, 190)
        for q in range(6):
            a = q / 6 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "tap"; w.plate(c + o * 38, Z, o, (36, 44, 40), W.BLUE if q % 2 else BATH)


def towel(w):                                                              # at arm's length
    for j in range(19):
        t = j / 18; x = 1010 - 560 * t; z = 110 - 470 * max(0, t - 0.15) - (0 if t > 0.15 else 0)
        for i in range(8):
            y = -330 - 62 * i; w.part = "towel"; p = at(x, y, 80 - 380 * t ** 1.3 + 14 * math.sin(i * 1.4 + j * 0.5))
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, W.unit(Z + X * -0.45), X, (57, 60, 40), W.BLUE if j % 6 in (1, 2) else TOWEL)
    for q in range(16):                                                    # and everything on the side
        a = math.radians(150 + 5.6 * q)
    for q, (x, y, r, h) in enumerate(((-900, -420, 62, 5), (-960, -230, 44, 4), (-770, -640, 52, 6))):
        for j in range(h):
            for i in range(10):
                a = i / 10 * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "bottle"; w.plate(at(x, y, 90 + 44 * j) + o * r, o, Z, (math.tau * r / 10 * 0.88, 56, 40), W.BLUE if j == h - 1 else TOWEL)


def build(w):
    spider(w)
    towel(w)
    bath(w)
    B.first(w, "eye", "jaw", "feeler", "chest", "belly", "leg", "hair", "towel", "bottle", "tap", "chain", "plug", "rim", "bath")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(40, 420, 1240).tolist(), "target": at(0, 620, 240).tolist(), "fov": 74},
    "towel": {"pos": at(840, -560, 1000).tolist(), "target": at(660, -420, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Dragonfly", "Charge"), ("Bee", "Space"))]
HIVES = []
