"""A parrot up on the shower rail with its wings out, singing, and the core for all the steam.

It does the high bit twice.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotshower"
SEED = 1811
NAME = "It Is Only Good on the First Verse"
DESCRIPTION = "There's a woman in Hull and her parrot has a shower with her. It's got a rail. She's put it in up the top, on suckers. And it waits for the water to get warm, and then it gets its wings out, and it starts. And it sings. It's Whitney Houston. She'd used to sing it herself, in there, and it's learnt it off her, so it does it how she does it. It goes wrong where she goes wrong. And there's a bit where she'd dropped the soap once, and it does that. It does the noise of the soap, and then it says a word. And it's in the exact same place every time. The man next door can hear it all through the wall. He thinks it's her. And he's never said anything. But he passed her on the stairs, the one time, and he said, you're coming on."
SUBJECT = "a pet parrot singing in the shower on a rail with its wings out"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Neverputmuchin", "cytoplasm": ("Bubbles", "even"), "sky": "Nursery"}
ORIGIN = {
    "maker": "a living parrot who learnt it off her",
    "today": "somebody who dropped the soap once",
    "needs": "a bathroom in Hull, with a thin wall",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BATHROOM, WATER, PARROT = W.TEAMS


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


def parrot(w):
    P = curve([at(0, 860, -60), at(0, 720, -60), at(0, 560, -110), at(-10, 440, -240)], 560, 1000, 20); tube_(w, P, [(0, 120), (0.4, 168), (0.8, 130), (1, 70)], "body", 36, 40, lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 11 == 0 else PARROT, Z)
    c = at(20, 830, 170); f = W.unit(at(0.86, 0.04, 0.50)); s, u = hd(w, c, f, (164, 158, 160), 280, (31, 26, 31), lambda i, d: PARROT)
    for m in (-1, 1):
        for r, n, k, C in ((50, 11, 36, W.BLUE), (17, 4, 40, BATHROOM)):
            for i in range(n):
                a = i / n * math.tau; e = W.unit(s * m + f * 0.55); g = W.unit(np.cross(e, u)); o = g * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(c + s * m * 122 + u * 30 + f * 86 + o * r, e, o, (math.tau * r / n * 0.88, 30, k), C)
    for top, J in ((1, 8), (-1, 5)):                                       # it does the high bit twice
        for j in range(J):
            t = j / J; b = c + f * (154 + (104 if top > 0 else 60) * math.sin(t * 2.0)) + u * ((44 - 150 * t * t) if top > 0 else (-74 - 44 * t + 0 * j)); w.part = "bill"
            for i in (-1, 0, 1):
                w.plate(b + s * 36 * i * (1 - 0.6 * t), W.unit(f + u * (0.6 - 1.4 * t) * top + s * 0.3 * i), u, (34 * (1 - 0.45 * t), 34, 24), W.BLUE if top > 0 else BATHROOM)
    for g in range(6):
        w.part = "crest"; d = W.unit(u + f * (0.5 - 0.25 * g)); rd(w, [c + d * (164 + 25 * k) - f * 4 * k * k * 0.4 for k in range(5 if g in (0, 5) else 5)], 26, 20, 23, lambda k, *_: W.BLUE if k > 2 else PARROT, normal=s)
    for m in (-1, 1):                                                      # it gets its wings out
        for q in range(13):
            t = q / 12; b = at((120 + 480 * t) * m, 740 + 90 * math.sin(math.pi * t) - 20 * t, -20 + 40 * t); a = math.radians(-92 + 74 * t); d = X * m * math.cos(a) + Y * math.sin(a); L = 7 + int(6 * math.sin(math.pi * (0.25 + 0.6 * t)))
            for r, C in ((0, PARROT), (1, W.BLUE)):
                pass
            w.part = "wing"; rd(w, [b + d * 38 * k for k in range(L)], 45, 40, 37, lambda k, *_, L=L, q=q: W.BLUE if k == L - 1 or k == 2 else PARROT, normal=Z)
        w.part = "wing"; rd(w, [at((110 + 42 * k) * m, 770 + 90 * math.sin(math.pi * k / 12) - 2 * k, 10) for k in range(13)], 58, 44, 41, PARROT, normal=Z)
        for g in range(4):
            w.part = "claw"; rd(w, [at((58 + 22 * (g - 1.5)) * m, 640 - 10 * abs(k - 1.5) - 22, 88 - 30 * k) for k in range(4)], 19, 30, 30, W.BLUE)
    for q in range(7):
        w.part = "tail"; d = W.unit(at(0.20 * (q - 3), -1, -0.1)); L = 16 - 2 * abs(q - 3); rd(w, [at(18 * (q - 3), 420, -480) + d * 44 * k for k in range(L)], 34, 40, 42, lambda k, *_, L=L: W.BLUE if k > L - 3 or k % 5 == 4 else PARROT, normal=Z)


def shower(w):
    w.part = "rail"; rd(w, [at(-880 + 46 * k, 590, 40) for k in range(39)], 40, 40, 44, lambda k, *_: W.BLUE if k % 5 == 0 else BATHROOM)
    for q in range(19):                                                    # the curtain
        x = -900 + 100 * q; w.part = "curtain"; rd(w, [at(x + 14 * math.sin(k * 0.5 + q), 520 - 56 * k, -560 + 46 * (-1) ** q) for k in range(23)], 90, 13, 54, lambda k, *_, q=q: W.BLUE if (k + 2 * q) % 7 == 0 else BATHROOM, normal=W.unit(Z + X * 0.45 * (-1) ** q))
    for i in range(3):
        r = 40 + 38 * i; n = max(6, int(math.tau * r / 40))
        for k in range(n):
            a = k / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "rose"; w.plate(at(-700, 560 - 10 * i, 330) + o * r, W.unit(-Y + o * 0.1), o, (math.tau * r / n * 0.86, 34, 34), W.BLUE if i == 2 else BATHROOM)
    for q in range(34):                                                    # she waits for it to get warm
        a = q * W.GOLDEN; r = 120 * math.sqrt((q + 0.5) / 34); L = 9 + q % 7; w.part = "jet"; o = X * math.cos(a) + Z * math.sin(a); s0 = 40 * ((q * 0.7549) % 1); rd(w, [at(-700, 500 - s0 - 72 * k, 330) + o * r * (1 + 0.10 * k) for k in range(L)], 17, 18, 52, lambda k, *_, q=q: W.BLUE if (k + q) % 3 == 0 else WATER)
    for j in range(5):
        r = 490 + 66 * j; n = int(math.tau * r / 80)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "tray"; w.plate(o * r + Y * (-700 + (60 if j == 4 else 0) + 8 * math.sin(4 * a + j)), W.unit(Y - o * (0.9 if j == 4 else 0)), o, (math.tau * r / n * 0.88, 16, 58), W.BLUE if j == 4 or (i + j) % 6 == 0 else WATER)
    for q in range(12):                                                    # it's singing, that's all this is
        a = math.radians(-6 + 22 * (q % 4)); r = 330 + 110 * (q // 4); p = at(60 + r * math.cos(a) * 1.25, 780 + r * math.sin(a) * 0.5, 330); w.part = "note"
        if np.linalg.norm(p) < 1110:
            lump(w, p, X, Y, Z, (26, 20, 18), 7, 20, lambda i, d: WATER, "note", 26)


def build(w):
    parrot(w)
    shower(w)
    B.first(w, "eye", "bill", "head", "crest", "claw", "wing", "body", "tail", "rail", "rose", "note", "jet", "tray", "curtain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 880, 1240).tolist(), "target": at(60, 680, 60).tolist(), "fov": 80},
    "steam": {"pos": at(-620, 120, 1100).tolist(), "target": at(-160, -60, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Dragonfly", "Charge"), ("Moth", "Space"))]
HIVES = []
