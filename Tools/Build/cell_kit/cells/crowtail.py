"""An eagle on one side of the core with its tail right underneath it, and a crow on the other side, pulling it.

It isn't after anything. It just wants to see.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowtail"
SEED = 1613
NAME = "It Only Wants to See What Happens"
DESCRIPTION = "It's got talons like a bunch of keys. It's got a beak that can open a sheep. It's sat on a post, it's having its dinner, it's a big fish, and there isn't anything within five miles that would dare. And there's a crow lands behind it. It walks up. It's got its hands behind its back. It has a look at the tail, it has a look at the sky. And it gets hold of one feather and it leans back. Well, nothing in the world does that. The eagle's got no idea what that is. It turns round, and there's a crow, just walking past. So it goes back to its fish. And it does it again. And it isn't for the fish. People said it's for the fish, they get it to turn round and there's another crow in front. Well, sometimes. But they've watched them do it when there's no fish. They've watched them do it to a dog, and an otter, and a man eating a sandwich. It's just a very good tail."
SUBJECT = "A living crow pulling the tail of a bald eagle that is eating a fish."
PARTS = {"nucleus": "Thereisonepieceover", "membrane": "Whosearethose", "cytoplasm": ("Showingoff", "even"), "sky": "Pencil"}
ORIGIN = {
    "maker": "a living crow, and somebody else's tail",
    "today": "an eagle that was having its dinner",
    "needs": "a post on an estuary in Alaska",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POST, CROW, EAGLE = W.TEAMS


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


def eagle(w):
    P = curve([at(520, -470, 60), at(700, -200, 80), at(720, 130, 100), at(620, 430, 140), at(560, 600, 170)], 660, 830, 22); tube_(w, P, [(0, 110), (0.3, 205), (0.6, 200), (0.82, 128), (1, 112)], "eagle", 38, 9, lambda t, f, i, q: W.BLUE if t > 0.80 or (i + 3 * (q % 2)) % 7 == 0 else EAGLE, Z)
    c = at(530, 690, 200); f = W.unit(at(0.78, 0.02, 0.62)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (120, 116, 150), 210, (36, 16, 36), lambda i, d: W.BLUE)
    w.part = "beak"; w.rod([c + f * (140 + 24 * i) + u * (4 - 5 * i * i) for i in range(5)], 84, 60, 25, EAGLE, taper=lambda t: 1.25 - 0.9 * t); w.part = "gape"; w.rod([c + f * (120 + 22 * i) - u * (46 + 4 * i) for i in range(4)], 60, 22, 22, CROW, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 114 + u * 26 + f * 50, s * m, f, 44, EAGLE); w.part = "brow"; w.rod([c + s * m * 122 + u * (56 - 3 * i) + f * (10 + 24 * i) for i in range(4)], 20, 40, 24, EAGLE)
        for i in range(5):                                                 # its wings, folded
            for j in range(13 - i):
                p = at(760 - 52 * i + (30 if m < 0 else 0), 370 - 62 * j - 20 * i, 110 + m * (176 - 6 * i)); w.part = "wing"
                if 490 < np.linalg.norm(p) < 1118:
                    w.plate(p, W.unit(Z * m + X * 0.2), Y, (48, 17, 58), W.BLUE if i in (1, 3) and j % 2 == 0 else EAGLE)
        L = [at(690 + 0 * i, -330 - 34 * i, 90 + 70 * m) for i in range(8)]; w.part = "leg"; rd(w, L, 62, 60, 34, lambda i, *_: EAGLE if i < 4 else W.BLUE)
        for q in (-1, 0, 1):
            w.part = "talon"; rd(w, [L[-1] + at(26 * i, -26 - 3 * i * i, 26 * q + 9 * q * i) for i in range(5)], 24, 22, 25, W.BLUE)
    for q in range(7):                                                     # it's just a very good tail
        z = 60 + 40 * (q - 3); T = curve([at(500, -480, 60 + 16 * (q - 3)), at(250, -590 - 6 * abs(q - 3), z), at(-60, -560 - 8 * abs(q - 3), z * 1.3), at(-300 + 30 * abs(q - 3), -470 - 8 * abs(q - 3), z * 1.4), at(-430 + 60 * abs(q - 3), -310 - 40 * abs(q - 3), 60 + (z - 60) * 0.8 + 70)], 540, 760, 25); w.part = "tail"; w.rod(list(T), 52, 16, 25, lambda i, *_: W.BLUE if i % 6 == 5 or i > len(T) - 4 else EAGLE, normal=Y)


def crow(w):
    P = curve([at(-960, -270, 40), at(-830, -230, 60), at(-690, -160, 100), at(-600, -40, 140)], 590, 1040, 20); tube_(w, P, [(0, 50), (0.4, 128), (0.75, 112), (1, 74)], "crow", 30, 26, lambda t, f, i, q: W.BLUE if i % 6 == 5 else CROW, Z)
    c = at(-560, 30, 170); f = W.unit(at(0.52, -0.84, 0.10)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "crowhead"; ball(w, c, (s, u, f), (92, 90, 108), 130, (32, 24, 32), lambda i, d: W.BLUE if i % 9 == 0 else CROW)
    for g in (1, -1):
        w.part = "bill"; w.rod([c + f * (112 + 25 * i) + u * g * 17 for i in range(7)], 50, 24, 25, lambda i, *_: W.BLUE if g < 0 else CROW, taper=lambda t: 1.25 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 88 + u * 22 + f * 34, s * m, f, 36, EAGLE); L = [at(-770 + 26 * m, -330 - 38 * i, 60 + 60 * m) for i in range(8)]; w.part = "crowleg"; rd(w, L, 26, 26, 37, CROW)
        for q in (-1, 0, 1):
            rd(w, [L[-1] + at(24 * i, -16, 14 * q * i) for i in range(1, 5)], 20, 18, 23, CROW)
        for i in range(4):
            for j in range(9 - i):
                p = at(-700 - 34 * j, -90 - 40 * i - 14 * j, 70 + m * (124 - 5 * i)); w.part = "crowwing"
                if 484 < np.linalg.norm(p) < 1115:
                    w.plate(p, Z * m, X, (36, 22, 32), W.BLUE if i == 1 else CROW)
    w.part = "crowtail"; rd(w, [at(-960 - 22 * i, -300 - 18 * i, 40) for i in range(6)], 130, 24, 28, lambda i, *_: W.BLUE if i % 2 else CROW, normal=Y)


def estuary(w):
    for i in range(9):                                                     # a post, and the fish it was having
        for j in range(16):
            a = j / 16 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(690, -660 - 44 * i, 90) + o * 170; w.part = "post"
            if np.linalg.norm(p) < 1112:
                w.plate(p, o, Y, (60, 18, 40), W.BLUE if (j + i) % 6 == 0 else POST)
    disc_(w, at(690, -632, 90), Y, 168, POST, "post", 14, 18)
    w.part = "fish"; rd(w, [at(860 + 6 * i, -560 + 4 * i, 200 - 34 * i) for i in range(8)], 86, 60, 34, lambda i, *_: W.BLUE if i % 2 else CROW, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * t))
    for i in range(9):
        for j in range(5):
            p = at(-1000 + 62 * i, -660, -60 + 66 * j); w.part = "jetty"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, Z, (58, 26, 64), W.BLUE if i % 4 == 0 else POST)
    for i in range(420):
        a = i * W.GOLDEN; r = 720 * math.sqrt((i + 0.5) / 420); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -840 + 12 * math.sin(0.03 * x + 0.02 * z), z); w.part = "water"
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(Y + X * 0.25 * math.cos(0.03 * x + 0.02 * z)), X, (58, 11, 42), W.BLUE if math.sin(0.03 * x + 0.02 * z) > 0.8 else POST)


def build(w):
    eagle(w)
    crow(w)
    estuary(w)
    B.first(w, "eye", "beak", "gape", "brow", "head", "bill", "crowhead", "talon", "leg", "tail", "wing", "crowleg", "crowwing", "crowtail", "eagle", "crow", "fish", "post", "jetty", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "eagle": {"pos": at(620, 620, 1080).tolist(), "target": at(620, 420, 160).tolist(), "fov": 84},
    "crow": {"pos": at(-560, -40, 1120).tolist(), "target": at(-600, -160, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Minnow", "Charge"), ("Gull", "Space"))]
HIVES = []
