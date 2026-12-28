"""A bat with its wings right out over the core, and the benches of a parliament down both sides, with everybody looking up.

It's gone round twice. It hasn't got a seat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "batparl"
SEED = 1730
NAME = "It Has Not Said Which Way It Is Voting"
DESCRIPTION = "It's the big room, where they do the laws. And it's gone eleven at night. There's a man on his feet, he's been on his feet since nine, it's about drains. And there's one asleep, and there's one doing a crossword under the desk. And there's something gone past the lamp. And it's come round again. It's a bat. And they've all gone like that, with their papers on their heads. And the man in the big chair's said, order. Well, it doesn't know. It's gone all along the one side having a look at them, and then it's gone all along the other side, very fair. And the man with the drains has kept going. He's waited eleven weeks to do this. And it's gone out through the door that says yes, and they've had to count it all again."
SUBJECT = "A bat flying round the debating chamber of parliament during a late sitting, members on both benches ducking"
PARTS = {"nucleus": "Hislipsmoved", "membrane": "Goodevening", "cytoplasm": ("Splinter", "propeller"), "sky": "Justacheckup"}
ORIGIN = {
    "maker": "a living bat, who only came in for a moth",
    "today": "everybody on both sides",
    "needs": "a debating chamber, very late, on a Tuesday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHAIR, BENCH, BAT = W.TEAMS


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

def wing(w, m):
    """one hand with the skin stretched between the fingers"""
    S, K = at(110 * m, 640, 30), at(560 * m, 880, 50); T = [at(1010 * m, 380, 60), at(1010 * m, 0, 90), at(830 * m, -340, 110), at(520 * m, -190, 60)]
    w.part = "arm"; rd(w, list(curve([S, at(270 * m, 720, 40), K], 500, 1100, 22)), 66, 60, 22, lambda k, *_: BAT, taper=lambda t: 1.3 - 0.5 * t)
    for q, t in enumerate(T):
        P = curve([K, (K + t) / 2 + at(46 * m, 40, 30), t], 490, 1100, 23); w.part = "finger"; rd(w, list(P), 26, 42, 23, lambda k, *_: W.BLUE if k % 6 == 5 else BAT, normal=Z)
    T = T + [at(120 * m, 470, 10)]
    for q in range(4):
        a, b = T[q], T[q + 1]
        for r in range(1, 14):
            t = r / 13.5; n = max(1, int(np.linalg.norm(b - a) * t / 50))
            for i in range(n):
                g = (i + 0.5) / n; p = K * (1 - t) + (a * (1 - g) + b * g) * t * (1 - 0.13 * math.sin(math.pi * g) * t) + Z * 24 * math.sin(math.pi * g); w.part = "web"
                if 500 < np.linalg.norm(p) < 1104 and 0.06 < g < 0.94:
                    w.plate(p, Z + X * 0.1 * m, W.unit(p - K), (np.linalg.norm(b - a) * t / n * 0.80, 12, 44), W.BLUE if r == 13 or (r % 5 == 0 and i % 3 == 1) else BAT)
    w.part = "thumb"; rd(w, [K + at(8 * k * m, 24 * k, 14 * k) for k in range(5)], 28, 28, 22, CHAIR)


def bat(w):
    P = curve([at(0, 500, -90), at(0, 600, -50), at(0, 720, 40)], 495, 900, 21); tube_(w, P, [(0, 80), (0.5, 130), (1, 100)], "bat", 36, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else BAT, Z)
    c = at(0, 800, 160); f = W.unit(at(0, -0.12, 1)); s, u = hd(w, c, f, (112, 100, 100), 180, (30, 26, 30), lambda i, d: BAT); w.part = "snout"; w.rod([c + f * (88 + 21 * k) - u * 26 for k in range(4)], 76, 60, 21, lambda k, *_: CHAIR if k == 3 else BAT, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 52 + u * 22 + f * 86, W.unit(f + s * m * 0.4), u, 38, CHAIR); w.part = "tooth"; rd(w, [c + s * m * 20 + f * 146 - u * (58 + 18 * k) for k in range(2)], 20, 22, 18, BENCH); w.part = "ear"; b = c + s * m * 84 + u * 66
        for j in range(6):
            r = 58 * math.sin(math.pi * (j + 1.3) / 8); n = max(1, int(2 * r / 34))
            for i in range(n):
                p = b + u * 27 * j + s * m * 11 * j + s * (2 * r) * ((i + 0.5) / n - 0.5); w.plate(p, f, u, (2 * r / n * 0.9, 26, 25), CHAIR if n > 2 and i == n // 2 else BAT) if np.linalg.norm(p) < 1112 else None


def house(w):                                                              # very fair
    for m in (-1, 1):
        for j in range(3):
            x, y = (400 + 170 * j) * m, -790 + 120 * j
            slab(w, "seat", at(x, y, 120), X * 120, Z * 900, 2, 14, ANY, lambda i, k: W.BLUE if k % 5 == 0 else BENCH, 30)
            slab(w, "back", at(x + 66 * m, y + 66, 120), Y * 100, Z * 900, 2, 14, ANY, lambda i, k: W.BLUE if i == 1 and k % 3 == 0 else BENCH, 26)
            for q in range(4):
                p = at(x, y + 30, -230 + 215 * q + 50 * (j % 2))
                if np.linalg.norm(p + Y * 230 + X * 40 * m) < 1090:
                    man_(w, p, 150, W.unit(at(-0.7 * m, 0.5, 0.5)), CHAIR if m > 0 else BENCH, BAT, "man"); w.part = "paper"; w.plate(p + Y * 238, Y, X, (72, 16, 54), W.BLUE)
    slab(w, "aisle", at(0, -860, 100), X * 560, Z * 900, 7, 12, ANY, lambda i, k: W.BLUE if i in (1, 5) else CHAIR, 14)
    slab(w, "table", at(0, -680, 330), X * 260, Z * 330, 5, 6, ANY, lambda i, k: W.BLUE if (i + k) % 4 == 0 else CHAIR, 40)
    for x in (-110, 110):
        for z in (200, 460):
            w.part = "table"; rd(w, [at(x, -710 - 30 * k, z) for k in range(5)], 40, 40, 30, CHAIR)


def build(w):
    bat(w)
    for m in (-1, 1):
        wing(w, m)
    house(w)
    B.first(w, "eye", "tooth", "snout", "ear", "head", "thumb", "arm", "finger", "bat", "web", "paper", "manface", "man", "table", "seat", "back", "aisle")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-220, 760, 1180).tolist(), "target": at(0, 760, 120).tolist(), "fov": 76},
    "benches": {"pos": at(60, -260, 1230).tolist(), "target": at(120, -660, 160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
