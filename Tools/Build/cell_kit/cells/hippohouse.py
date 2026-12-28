"""A hippopotamus standing in somebody's kitchen doorway with the core under its chin, and a lady with a bucket of tea.

It's come in for the evening. It lives here.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hippohouse"
SEED = 1611
NAME = "It Has Come In for Its Tea"
DESCRIPTION = "There'd been a flood, and it was on the lawn. It wasn't as big as that then, it was about as big as a dog, it'd still got the cord on. So they brought it in. They'd got a dog, they put it in with the dog. Well, that's twenty-five years. It's a ton and a bit. It goes off in the river all day with the others and it has a nice time, and then it comes up the garden when it gets dark, and it knocks. It comes in the kitchen. It has two and a half gallons of tea, it has it warm with sugar. It's had the door frame off twice. And it wants its feet rubbed, and there's a mattress on the veranda, and the dogs get on it as well. It's broken three beds. He says people think it's a trick, it's not a trick, he never taught it anything. There's a gate and it's never shut. It could go. And she says, shift over, and it shifts over."
SUBJECT = "A living hippopotamus raised by people, standing in the doorway of a house, drinking tea from a bucket, with a dog."
PARTS = {"nucleus": "Itisanutroast", "membrane": "Hecametostay", "cytoplasm": ("Cleanandjerk", "even"), "sky": "Dontreaditout"}
ORIGIN = {
    "maker": "a living hippopotamus, and a flood",
    "today": "a lady who brought it in",
    "needs": "a kitchen near Hoedspruit, at half past six",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HOUSE, LADY, HIPPO = W.TEAMS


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


def hippo(w):
    for i, d in enumerate(W.fibonacci(760)):                               # there's a lot of it
        q = d * np.array([700, 640, 560]); p = at(*q) + Y * 60 - Z * 90; w.part = "body"
        if d[2] < 0.42 and 520 < np.linalg.norm(p) < 1110 and d[1] > -0.62:
            o = W.unit(at(*(d / np.array([700, 640, 560])))); w.plate(p, o, Y if abs(d[1]) < 0.9 else X, (72, 7, 72), W.BLUE if i % 9 == 0 else HIPPO)
    c = at(0, 590, 330); f = W.unit(at(0, -0.56, 0.83)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (214, 176, 216), 340, (42, 8, 42), lambda i, d: W.BLUE if i % 13 == 0 else HIPPO)
    e = c + f * 262 - u * 6; w.part = "muzzle"; ball(w, e, (s, u, f), (262, 140, 120), 210, (42, 9, 42), lambda i, d: W.BLUE if d[1] < -0.55 or i % 14 == 0 else HIPPO)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(e + s * m * 96 + u * 104 + f * 96, W.unit(u + f), s, (56, 24, 40), LADY); eye_(w, c + s * m * 168 + u * 146 + f * 96, W.unit(u * 0.5 + f * 0.8 + s * m * 0.4), u, 62, LADY); k = c + s * m * 196 + u * 150 - f * 60; w.part = "ear"; rd(w, [k + s * m * 24 * i + u * 30 * i for i in range(4)], 74, 24, 32, lambda i, *_: W.BLUE if i == 1 else HIPPO, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        w.part = "tooth"; w.rod([e + s * m * 118 - u * (128 + 20 * i) + f * 60 for i in range(3)], 34, 30, 20, W.BLUE)
        for z, x in ((150, 560), (-260, 520)):
            L = curve([at(m * x, -250, z), at(m * (x + 20), -470, z + 10), at(m * x, -700, z + 20)], 560, 1000, 25); tube_(w, L, [(0, 150), (1, 122)], "leg", 40, 7, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else HIPPO, Z)
            for j in (-1, 0, 1):
                w.part = "toe"; w.plate(hold(L[-1] + at(56 * j, 4, 142 - 16 * abs(j)), 500, 1090), Z, Y, (46, 24, 48), W.BLUE)


def house(w):
    for m in (-1, 1):                                                      # it's had the door frame off twice
        for i in range(24):
            for k in range(2):
                p = at(m * (850 + 62 * k), -740 + 60 * i, 60 - 50 * k); w.part = "frame"
                if np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(Z + X * m * -0.2), Y, (56, 26, 55), W.BLUE if i % 6 == 0 else HOUSE)
    for i in range(-10, 11):
        p = at(62 * i, 940, 40); w.part = "frame"
        if np.linalg.norm(p) < 1118:
            w.plate(p, Z, X, (62, 26, 58), W.BLUE if i % 6 == 0 else HOUSE)
    for i in range(-12, 13):
        for j in range(12):
            p = at(76 * i, -800, -420 + 76 * j); w.part = "tile"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (70, 22, 70), LADY if (i + j) % 2 == 0 else HOUSE)
    b = at(-300, -760, 620); h, s = man_(w, b, 270, W.unit(at(0.4, 0.5, 0.76)), LADY, LADY, "lady"); t = at(-60, -640, 700); w.part = "bucket"
    for j in range(4):
        r = 66 + 9 * j
        for i in range(12):
            a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(t + Y * (-70 + 40 * j) + o * r, o, Y, (math.tau * r / 12 * 0.86, 20, 36), W.BLUE if j == 3 else LADY)
    disc_(w, t + Y * 60, Y, 74, HOUSE, "tea", 9, 14); w.part = "steam"
    for q in range(3):
        w.rod([t + at(-40 + 40 * q + 16 * math.sin(i + q), 100 + 27 * i, 0) for i in range(4)], 14, 14, 24, W.BLUE)
    k = at(330, -690, 600); w.part = "dog"; w.rod([k + X * 27 * i for i in range(-3, 4)], 82, 74, 27, lambda i, *_: W.BLUE if i == 3 else LADY); w.rod([k + at(-104 - 20 * i, 60 + 14 * i, 10) for i in range(4)], 66, 58, 22, LADY)
    for m in (-1, 1):
        w.rod([k + at(-116, 104 + 19 * i, 10 + 30 * m) for i in range(2)], 26, 18, 19, W.BLUE); w.rod([k + at(76 * m, -56 - 21 * i, 0) for i in range(3)], 32, 32, 20, LADY)


def build(w):
    hippo(w)
    house(w)
    B.first(w, "nostril", "eye", "ear", "tooth", "muzzle", "head", "toe", "leg", "ladyface", "lady", "tea", "bucket", "steam", "dog", "frame", "body", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 640, 1190).tolist(), "target": at(0, 500, 420).tolist(), "fov": 84},
    "bucket": {"pos": at(-260, -420, 1130).tolist(), "target": at(-120, -640, 600).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Dragonfly", "Charge"), ("Egret", "Space"))]
HIVES = []
