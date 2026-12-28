"""A hedgehog that's gone as round as a ball, off the ground, with the core in its tummy, and a vet.

He's fine. He's just very full of air.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hedgehogballoon"
SEED = 1680
NAME = "Somebody Is Going to Have to Let Him Down"
DESCRIPTION = "There's a lady rings up, and she says, I've got a hedgehog and he's too big. And they say, how do you mean. And she says, well, he's in the garden and he's the size of a beach ball. He's got a leg at each corner and none of them's touching. It's a thing they get. They get a hole somewhere on the inside and every time he breathes some of it goes under the skin and it can't get out again, so there he is. He's twice as big as he was at breakfast. You can roll him, but you shouldn't. So they've got him on the table, and he keeps going off it. And there's a vet and she's got a needle. And there's that moment, isn't there. And she puts it in, and it goes pssssss. It goes on for ages. And he gets smaller and smaller and his feet come down, one, and then two, and then he's stood on the table. And he looks at everybody. He'd had a lovely view."
SUBJECT = "Balloon syndrome in a European hedgehog, gas trapped under the skin from a damaged lung, a hedgehog inflated like a ball, a vet letting the air out with a needle at a wildlife hospital."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Foam", "cytoplasm": ("Barb", "even"), "sky": "Howmuchisthebigone"}
ORIGIN = {
    "maker": "a living hedgehog, and a hole in him somewhere",
    "today": "a vet with a needle",
    "needs": "a table at the hedgehog hospital, on a Tuesday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, VET, HEDGEHOG = W.TEAMS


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


def hedgehog(w):
    c = at(0, 30, -90); R = 690                                            # he's the size of a beach ball
    for i, d in enumerate(W.fibonacci(760)):
        g = np.array([d @ X, d @ Y, d @ Z]); p = c + d * R; rim = g[2] > 0.42
        if np.linalg.norm(p) < 500 or g[2] > 0.62:
            continue
        w.part = "skirt" if rim else "hide"; w.plate(p, d, W.unit(np.cross(d, Z) + X * 0.01), (62, 12, 62) if not rim else (46, 14, 46), W.BLUE if i % 12 == 0 else HEDGEHOG)
        if g[2] < 0.46 and i % 2 == 0:
            for k in range(1, 5):
                q = p + d * (30 + 48 * k) - Y * 5 * k * k * 0.4; w.part = "spine"
                if np.linalg.norm(q) < 1112:
                    w.plate(q, W.unit(np.cross(d, Y) + Z * 0.01), d, (22 - 3 * k, 22 - 3 * k, 44), W.BLUE if k == 4 or i % 10 == 0 else HEDGEHOG)
    h = at(0, 560, 400); f = W.unit(at(0.10, 0.10, 0.98)); s, u = hd(w, h, f, (150, 128, 120), 230, (34, 32, 34), lambda i, d: W.BLUE if i % 9 == 0 else VET); w.part = "snout"; w.rod([h + f * (110 + 22 * i) + u * 3 * i for i in range(6)], 80, 68, 22, lambda i, *_: W.BLUE if i == 1 else VET, taper=lambda t: 1.25 - 0.6 * t); w.part = "nose"; ball(w, h + f * 260 + u * 18, (s, u, f), (34, 30, 28), 14, (24, 20, 24), lambda i, d: HEDGEHOG)
    for m in (-1, 1):                                                      # he's got a leg at each corner
        eye_(w, h + s * m * 86 + u * 52 + f * 84, W.unit(f + s * m * 0.6 + u * 0.3), u, 48, HEDGEHOG); w.part = "ear"
        for i in range(7):
            a = math.radians(-20 + 32 * i); o = s * m * math.cos(a) + u * math.sin(a); w.plate(h + s * m * 128 + u * 104 + o * 40, f, o, (21, 36, 48), W.BLUE if i % 2 else VET)
        for y, d in ((230, at(0.86 * m, 0.28, 0.42)), (-350, at(0.74 * m, -0.52, 0.42))):
            d = W.unit(d); b = at(m * 560, y, 330) if y > 0 else at(m * 430, y - 60, 330); w.part = "leg"; rd(w, [b + d * 27 * k for k in range(5)], 84, 76, 27, lambda k, *_: W.BLUE if k == 0 else VET, taper=lambda t: 1.2 - 0.35 * t); e = b + d * 142; v = W.unit(np.cross(d, Z))
            for g in (-1, 0, 1):
                w.part = "toe"; rd(w, [e + v * 30 * g + W.unit(d + v * 0.3 * g) * 24 * k for k in range(3)], 26, 24, 24, HEDGEHOG)


def vet(w):
    b = at(-880, -470, 380); h, s = man_(w, b, 400, W.unit(at(0.75, 0.10, 0.6)), VET, HEDGEHOG, "vet"); w.part = "arm"; A = curve([b + Y * 330 + X * 60, at(-760, -20, 480), at(-640, -40, 520)], 560, 1080, 21); w.rod(list(A), 52, 48, 21, VET)
    w.part = "needle"; d = W.unit(at(0.9, 0.42, -0.05)); rd(w, [at(-630, -30, 530) + d * 25 * k for k in range(9)], 40, 40, 25, lambda k, *_: TABLE if k < 5 else W.BLUE, taper=lambda t: 1.4 if t < 0.55 else 0.45)
    for i in range(-11, 12):                                               # and he keeps going off it
        for j in range(-6, 8):
            p = at(82 * i, -770, 82 * j + 60)
            if np.linalg.norm(p) < 1098:
                w.part = "table"; w.plate(p, Y, X, (77, 13, 77), W.BLUE if (i + 3 * j) % 9 == 0 else TABLE)
        for j in range(3):
            p = at(82 * i, -820 - 62 * j, 610 - 14 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "edge"; w.plate(p, Z, Y, (77, 14, 56), W.BLUE if j == 0 else TABLE)
    for q in range(26):                                                    # and it goes pssssss
        t = q / 25; p = at(-560 - 200 * t + 60 * math.sin(4 * q) * t, 210 + 640 * t, 380 - 120 * t + 60 * math.cos(3 * q) * t); w.part = "air"
        if 560 < np.linalg.norm(p) < 1104:
            w.plate(p, Z, W.unit(at(-0.3, 1, 0)), (26 + 26 * t, 22, 26 + 26 * t), W.BLUE if q % 2 else TABLE)


def build(w):
    hedgehog(w)
    vet(w)
    B.first(w, "nose", "eye", "snout", "ear", "head", "toe", "leg", "needle", "arm", "vetface", "vet", "skirt", "spine", "hide", "air", "table", "edge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 700, 1220).tolist(), "target": at(0, 500, 300).tolist(), "fov": 80},
    "vet": {"pos": at(-520, 60, 1240).tolist(), "target": at(-560, -200, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Beetle", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
