"""A grey parrot in the witness box, standing up on the core, with a judge.

It's been told to answer yes or no. It can do both of those.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotwitness"
SEED = 1691
NAME = "It Has Been Asked to Leave Out the Language"
DESCRIPTION = "There's been a burglary, and there's nobody saw it. There was only the parrot. So they've had it in. They've stood it in the box, on the rail, and there's a man with a bit of paper, and he's said, where were you on the night of the fourteenth. And it's gone, pretty boy. And he's written it down. And he's said, I put it to you that you were in the kitchen. And it's looked at him, and it's done the doorbell. It does a very good doorbell. Two of them got up. And then it's done the fridge. And then it's gone quiet, and it's put its head on one side, and it's said, in a voice, it wasn't its own voice, it was a man's, it said, mind the step, Dennis. And there was a man at the back, and he went ever so white. And the judge said, is your name Dennis. And he said, no. And the parrot said, yes it is."
SUBJECT = "An African grey parrot, Psittacus erithacus, giving evidence as a witness in a burglary trial by repeating voices, a judge in a wig, a witness box."
PARTS = {"nucleus": "Otherwayround", "membrane": "Foam", "cytoplasm": ("Feather", "even"), "sky": "Hush"}
ORIGIN = {
    "maker": "a living grey parrot, and a burglary",
    "today": "a man at the back called Dennis",
    "needs": "a court, on the second morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
OAK, WIG, PARROT = W.TEAMS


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


def parrot(w):
    P = curve([at(-300, 330, -330), at(-190, 560, -90), at(-60, 720, 90), at(60, 830, 190)], 500, 960, 21); tube_(w, P, [(0, 74), (0.35, 156), (0.75, 176), (1, 132)], "parrot", 38, 24, lambda t, f, i, q: W.BLUE if (2 * i + 3 * q) % 13 == 0 else PARROT, Z)
    c = at(110, 860, 300); f = W.unit(at(0.72, -0.12, 0.68)); s, u = hd(w, c, f, (138, 132, 136), 230, (35, 28, 35), lambda i, d: W.BLUE if i % 13 == 0 else PARROT)
    w.part = "beak"; rd(w, [c + f * (138 + 18 * k) - u * (4 + 6.5 * k * k) for k in range(6)], 72, 60, 25, lambda k, *_: W.BLUE if k == 0 else OAK, taper=lambda t: 1.15 - 0.7 * t); rd(w, [c + f * (120 + 14 * k) - u * (72 + 8 * k) for k in range(3)], 46, 34, 20, OAK)
    for m in (-1, 1):
        w.part = "cheek"; e = c + s * m * 104 + f * 62 + u * 14; disc_(w, e, W.unit(s * m + f * 0.6), 66, WIG, "cheek", 20, 24); eye_(w, e + W.unit(s * m + f * 0.6) * 30, W.unit(s * m + f * 0.6), u, 46, OAK)
        for g in range(4):                                                 # its wings
            w.part = "wing"; b = at(-40, 760, 110) + at(170 * m, -20, 30); rd(w, [b + at(m * (16 + 14 * g) - 14 * k, 30 - 34 * g - 27 * k, 40 - 9 * k) for k in range(11)], 40, 30, 27, lambda k, *_: W.BLUE if k in (3, 10) else PARROT, normal=W.unit(at(m, 0.1, 0.5)))
        w.part = "leg"; rd(w, [at(-30 + 90 * m, 600 - 22 * k, 180 + 6 * k) for k in range(5)], 56, 50, 22, PARROT)
        for g in (-1, 0, 1):
            w.part = "claw"; rd(w, [at(-30 + 90 * m + 30 * g, 500 - 7 * k, 226 + 24 * k) for k in range(4)], 28, 28, 24, WIG)
    w.part = "tail"
    for g in range(-3, 4):
        rd(w, [at(-330 - 10 * k + 24 * g, 300 - 30 * k, -390 - 6 * k) for k in range(12)], 32, 28, 30, lambda k, *_: W.BLUE if k == 11 else PARROT, normal=Z)


def court(w):
    for a in range(-9, 10):                                                # they've stood it in the box
        t = math.radians(90 + 14 * a); o = at(math.cos(t), 0, math.sin(t))
        for j in range(8):
            p = o * 590 + Y * (-160 - 74 * j); w.part = "box"
            if np.linalg.norm(p) < 1100:
                w.plate(p, o, Y, (math.radians(14) * 590 * 0.88, 11, 70), W.BLUE if j in (0, 7) or a % 3 == 0 and j == 4 else OAK)
        w.part = "rail"; w.plate(o * 604 - Y * 100, Y, o, (math.radians(14) * 604 * 0.92, 40, 92), W.BLUE if a % 4 == 0 else OAK)
    b = at(760, -420, -60); h, s = man_(w, b, 560, W.unit(at(-0.6, 0.25, 0.75)), OAK, PARROT, "judge"); w.part = "wig"      # and the judge said, is your name Dennis
    for q in range(120):
        a = q * W.GOLDEN; y = 1 - 1.25 * (q + 0.5) / 120; d = at(math.sqrt(max(0, 1 - y * y)) * math.cos(a), y, math.sqrt(max(0, 1 - y * y)) * math.sin(a))
        if d @ W.unit(at(-0.6, 0.0, 0.75)) < 0.55 or y > 0.5:
            w.plate(h + d * 108, d, W.unit(np.cross(d, X)), (30, 40, 30), W.BLUE if q % 7 == 0 else WIG)
    for m in (-1, 1):
        rd(w, [h + at(92 * m * 0.8, -20 - 27 * k, 40 + 70 * (m < 0)) for k in range(7)], 58, 44, 27, lambda k, *_: W.BLUE if k % 2 else WIG)
    for i in range(9):
        for j in range(7):
            p = at(480 + 66 * i, -430 - 66 * j, 230 - 0.02 * 66 * i); w.part = "bench"
            if 520 < np.linalg.norm(p) < 1100:
                w.plate(p, Z, Y, (61, 10, 61), W.BLUE if j == 0 or i % 4 == 0 else OAK)
    man_(w, at(-740, -560, 440), 400, W.unit(at(0.7, 0.5, 0.45)), WIG, PARROT, "counsel"); w.part = "paper"
    for j in range(5):
        for i in range(3):
            w.plate(at(-520 + 34 * i, -60 - 34 * j, 610 + 10 * j), W.unit(at(0.3, 0.3, 1)), Y, (31, 26, 31), W.BLUE if j % 2 else WIG)
    for q, x in enumerate((-880, -700, 420, 600, 780)):                    # and there was a man at the back, and he went ever so white
        man_(w, at(x, -60 - 0.1 * abs(x), -620), 330, W.unit(at(-x, 100, 700)), WIG if q % 2 == 0 else OAK, WIG if q == 0 else PARROT, "back") if abs(x) < 850 else None


def build(w):
    parrot(w)
    court(w)
    B.first(w, "eye", "beak", "cheek", "head", "claw", "leg", "wing", "parrot", "tail", "judgeface", "wig", "judge", "paper", "counselface", "counsel", "rail", "box", "bench", "backface", "back")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 820, 1140).tolist(), "target": at(60, 700, 220).tolist(), "fov": 80},
    "judge": {"pos": at(760, 60, 1220).tolist(), "target": at(560, -80, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
