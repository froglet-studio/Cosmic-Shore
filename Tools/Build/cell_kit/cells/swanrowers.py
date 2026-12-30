"""A swan with its wings up and its neck over the core, having a word with a boat.

There's eight of them in it, and a little one shouting.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swanrowers"
SEED = 1832
NAME = "They Have Asked Him If They Can Come Past"
DESCRIPTION = "There's a swan on a river in Cambridge, and he doesn't like rowing. He'll have a duck go past, he'll have a dog. But he sees a boat and he's up on his feet and he's coming down the water like a jet. And there's eight great big lads in it, they're six foot four. And there's a little girl at the end with a megaphone, and she's saying, keep going, he's all noise. And he isn't. He's had a lad's hat off. And there's people rowing the wrong way. There's one jumped in. And they put a sign up, and they wrote him letters, and in the end they've got him a van and moved him sixty miles. And it's gone lovely and quiet. And he'd left a son. And they've all come round the bend, they're going like the clappers, and there he is. He's only little. He's stood up."
SUBJECT = "swan attacking rowers on a river in Cambridge, an aggressive swan and a rowing eight with a cox"
PARTS = {"nucleus": "Otherwayround", "membrane": "Veins", "cytoplasm": ("Feather", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living swan who'll have a duck go past",
    "today": "eight big lads and somebody with a megaphone",
    "needs": "a river in Cambridge, at about six in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RIVER, BOAT, SWAN = W.TEAMS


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


def swan(w):
    P = curve([at(-860, -230, 0), at(-690, -330, 20), at(-520, -260, 30), at(-480, 60, 30)], 500, 1080, 18); tube_(w, P, [(0, 60), (0.35, 178), (0.7, 176), (1, 120)], "body", 39, 18, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else SWAN, Z)
    N = curve([at(-500, 20, 60), at(-540, 330, 80), at(-370, 600, 90), at(-30, 730, 110), at(320, 690, 140), at(540, 520, 180)], 560, 1000, 16); tube_(w, N, [(0, 122), (0.25, 76), (1, 60)], "neck", 30, 22, lambda t, a, i, q: W.BLUE if i % 7 == 0 else SWAN, Z)
    c = at(610, 440, 220); f = W.unit(at(0.42, -0.62, 0.66)); s, u = hd(w, c, f, (98, 92, 118), 160, (29, 25, 29), lambda i, d: SWAN)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 26 + f * 46, W.unit(s * m + f * 0.5), u, 46, RIVER)
    for t in (-1, 1):                                                      # he's all noise
        for k in range(8):
            for i in (-1, 0, 1):
                w.part = "bill"; w.plate(c + f * (112 + 25 * k) + u * t * (18 + 7 * k) + s * i * 28 * (1 - 0.05 * k), W.unit(u * t + s * 0.35 * i), f, (29 - k, 26, 24), BOAT if k > 0 else RIVER)
    lump(w, c + f * 108 + u * 56, s, u, f, (26, 26, 26), 8, 23, lambda i, d: RIVER, "knob", 30)
    for m, z, sp in ((1, 120, 0), (-1, -170, 10)):
        for q in range(12):
            a = math.radians(76 + 8.4 * q + sp); d = at(math.cos(a), math.sin(a), 0.0); b = at(-560, -20, z); L = int(20 - 0.55 * abs(q - 3))
            Q = [b + d * (90 + 42 * k) for k in range(L)]; Q = [p for p in Q if 500 < np.linalg.norm(p) < 1085]; w.part = "wing" if m > 0 else "farwing"
            rd(w, Q, 56, 26, 40, lambda k, *_, q=q, n=len(Q): W.BLUE if k > n - 3 or k == n // 2 else SWAN, taper=lambda t: 0.75 + 0.55 * t, normal=Z)
    for q in range(4):
        w.part = "tail"; d = W.unit(at(-0.8, 0.5 - 0.28 * q, 0)); rd(w, [at(-880, -220, 0) + d * 34 * k for k in range(1, 6)], 44, 30, 33, SWAN, normal=Z)


def boat(w):
    for i in range(33):
        t = -1 + i / 16; wd = 78 * (1 - abs(t) ** 2.4) + 10; x = 60 + 900 * t
        for a in (-70, -24, 24, 70):
            b = math.radians(a); p = at(x, -560 - 60 * math.cos(b), 420 + wd * math.sin(b)); w.part = "hull"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(at(0, -math.cos(b), math.sin(b))), X, (max(24, wd * 0.72), 44, 53), W.BLUE if i % 8 == 0 else BOAT)
    for q in range(8):                                                     # they're six foot four
        x = 640 - 160 * q; b = at(x, -545, 420); h, s = man_(w, b, 176, W.unit(at(-0.75, 0.1, 0.65)), BOAT, BOAT, "crew"); m = 1 if q % 2 else -1
        w.part = "oar"; rd(w, [b + at(-20 * k * 0.4, 52 - 13 * k, m * (60 + 38 * k)) for k in range(8)], 18, 40, 37, BOAT); rd(w, [b + at(-20 * k * 0.4, 52 - 13 * k, m * (60 + 38 * k)) for k in range(8, 11)], 54, 40, 36, lambda k, *_: W.BLUE, normal=Y)
    h, s = man_(w, at(800, -545, 400), 130, W.unit(at(-0.9, 0.2, 0.4)), RIVER, BOAT, "cox"); 
    for j in range(3):
        for i in range(8):
            a = i / 8 * math.tau; o = Y * math.cos(a) + Z * math.sin(a); w.part = "horn"; w.plate(h + at(-52 - 26 * j, 6, 20) + o * (18 + 12 * j), o, X, (15 + 9 * j, 36, 25), W.BLUE)


def river(w):
    for j in range(9):
        z = -640 + 160 * j
        for i in range(19):
            p = at(-1000 + 111 * i + 40 * (j % 2), -716 + 20 * math.sin(i * 0.7 + j), z); w.part = "river"
            if 520 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Y + X * 0.16 * math.cos(i * 0.7 + j)), X, (148, 15, 104), W.BLUE if (2 * i + 3 * j) % 9 == 0 else RIVER)
    for q in range(22):                                                    # he's coming down the water like a jet
        a = q * W.GOLDEN; r = 60 + 190 * ((q * 0.7549) % 1); p = at(-700 + r * math.cos(a), -500 - 90 * ((q * 0.5698) % 1), 200 + r * math.sin(a)); w.part = "splash"
        w.plate(p, W.unit(at(math.cos(a), 1, math.sin(a))), W.unit(at(-math.sin(a), 0.6, math.cos(a))), (40, 50, 50), W.BLUE if q % 3 == 0 else RIVER)


def build(w):
    swan(w)
    boat(w)
    river(w)
    B.first(w, "eye", "knob", "bill", "head", "neck", "wing", "tail", "body", "farwing", "horn", "coxface", "cox", "crewface", "oar", "crew", "hull", "splash", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 560, 1240).tolist(), "target": at(320, 400, 140).tolist(), "fov": 78},
    "boat": {"pos": at(420, -420, 1160).tolist(), "target": at(60, -460, 240).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Dragonfly", "Time"), ("Minnow", "Charge"), ("Hare", "Space"))]
HIVES = []
