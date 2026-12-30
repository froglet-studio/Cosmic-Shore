"""A parrot on a perch over the core, and a dog sitting under it that's come when it was called, for the ninth time today.

It does the voice. It does the whistle as well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotcalls"
SEED = 1578
NAME = "Who Is a Good Boy, Come Here"
DESCRIPTION = "They go out at half past eight. There's the door, and there's the car, and it's quiet. And the parrot waits. It walks along a bit. And it says, Biscuit. It says it just like her. And there's feet, there's claws coming down the hall, and there's the dog, with its whole back end going, and there's nobody there. It looks behind the sofa. It looks at the parrot, and the parrot's looking out of the window. So it goes and lies down again. It has a good sigh. And the parrot gives it ten minutes, and it does the whistle. It does the fridge door. It does the lead coming off the hook, that's a very hard one, it's been working on that. He comes every time. He's never once worked it out, or he has, and he's thought, well, it's nice to be asked. When they get in the parrot says, he's been no trouble."
SUBJECT = "Pet parrot imitating its owner's voice to call the dog, mimicry, dog fooled into coming."
PARTS = {"nucleus": "Itisawoodenone", "membrane": "Bazaar", "cytoplasm": ("Canopybar", "even"), "sky": "Window"}
ORIGIN = {
    "maker": "a living parrot, and somebody else's dog",
    "today": "somebody who can do the voice",
    "needs": "a front room in Croydon, on a weekday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CARPET, DOG, PARROT = W.TEAMS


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


def parrot(w):
    P = curve([at(-440, 560, 0), at(-200, 660, 0), at(80, 740, 20), at(330, 800, 60)], 640, 900, 20); tube_(w, P, [(0, 84), (0.35, 156), (0.75, 160), (1, 118)], "parrot", 33, 13, lambda t, f, i, q: W.BLUE if i % 6 == 5 else PARROT, Y)
    c = at(460, 770, 200); f = W.unit(at(0.50, -0.38, 0.78)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (140, 132, 142), 270, (31, 15, 31), lambda i, d: W.BLUE if i % 15 == 0 else PARROT)
    for i in range(9):                                                     # it does the voice
        t = i / 8; w.part = "bill"; w.plate(c + f * (138 + 74 * math.sin(math.pi * 0.62 * t)) + u * (44 - 128 * t), W.unit(f * math.cos(2.0 * t - 0.5) + u * -math.sin(2.0 * t - 0.5) + f * 0.6), u, (84 - 56 * t, 30, 22), W.BLUE if i in (0, 8) else CARPET)
    w.part = "jaw"; rd(w, [c + f * (126 + 15 * i) - u * (108 + 4 * i) for i in range(3)], 50, 24, 16, CARPET, normal=u)
    for m in (-1, 1):
        o = W.unit(s * m * 0.82 + u * 0.16 + f * 0.50)
        for i in range(11):
            e = i / 11 * math.tau; g = W.unit(np.cross(u, o)); d = g * math.cos(e) + np.cross(o, g) * math.sin(e); w.part = "ringeye"; w.plate(c + o * 146 + d * 44, o, d, (22, 16, 24), W.BLUE)
        w.part = "eye"; w.plate(c + o * 150, o, u, (44, 22, 44), CARPET); w.plate(c + o * 172, o, u, (22, 17, 22), W.BLUE)
        for i in range(12):                                                # its wing, folded
            for k in range(4):
                v = P[int(len(P) * 0.80)] + (P[2] - P[int(len(P) * 0.80)]) * (i / 11) * 1.12 + Z * m * (158 - 5 * i) - Y * (34 * k - 34); w.part = "wing"
                if 520 < np.linalg.norm(v) < 1100:
                    w.plate(v, W.unit(Z * m + Y * (0.2 - 0.15 * k)), X, (31, 15, 44), W.BLUE if (i + k) % 5 == 0 else PARROT)
        w.part = "claw"
        for j in (-1, 0, 1):
            rd(w, [at(60 + 34 * j, 592 - 12 * i * i * 0.4, 60 * m + 18 * i) for i in range(4)], 22, 22, 20, CARPET)
    for j in range(-2, 3):
        w.part = "tail"; rd(w, [at(-470 - 40 * i, 520 - 26 * i + 1.0 * j, 30 * j * (1 + 0.08 * i)) for i in range(12)], 30, 15, 46, lambda i, *_: W.BLUE if i % 4 == 3 else PARROT, normal=Y)
    w.part = "perch"; rd(w, [at(-560 + 56 * i, 552, 0) for i in range(21)], 40, 40, 54, lambda i, *_: W.BLUE if i in (0, 20) else CARPET); rd(w, [at(-660, 552 - 60 * i, -160) for i in range(22)], 34, 34, 58, lambda i, *_: W.BLUE if i % 6 == 5 else CARPET)


def dog(w):
    P = curve([at(-560, -560, 220), at(-420, -500, 330), at(-250, -420, 440), at(-190, -340, 480)], 580, 800, 19); tube_(w, P, [(0, 96), (0.4, 140), (0.8, 116), (1, 82)], "dog", 30, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DOG, Y); c = at(-130, -240, 560); f = W.unit(at(0.44, 0.62, 0.65)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "doghead"; ball(w, c, (s, u, f), (104, 94, 104), 180, (27, 15, 27), lambda i, d: W.BLUE if i % 12 == 0 else DOG)
    w.part = "dognose"; w.rod([c + f * (100 + 19 * i) - u * (16 + 2 * i) for i in range(5)], 70, 60, 19, lambda i, *_: W.BLUE if i == 4 else DOG, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.66 + u * 0.40 + f * 0.64); w.part = "dogeye"; w.plate(c + o * 110, o, u, (34, 20, 34), PARROT); w.plate(c + o * 130, o, u, (17, 16, 17), W.BLUE); w.part = "dogear"; w.rod([c + s * m * (92 + 7 * i) + u * (52 - 26 * i) - f * 12 for i in range(6)], 58, 20, 27, lambda i, *_: W.BLUE if i == 5 else DOG, normal=s * m, taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))
        w.part = "dogleg"; rd(w, [at(-250 + 90 * m, -430 - 33 * i, 480 + 8 * i) for i in range(9)], 56, 50, 32, lambda i, *_: W.BLUE if i == 8 else DOG)
    for k in range(3):                                                     # its whole back end going
        a = 0.6 * (k - 1); w.part = "wag"; rd(w, [at(-590 - 24 * i * math.cos(a), -500 + 26 * i, 200 + 34 * i * math.sin(a)) for i in range(1, 8)], 40, 36, 32, lambda i, *_: W.BLUE if k != 1 or i == 6 else DOG, taper=lambda t: 1.2 - 0.6 * t)
    for i in range(-10, 11):
        for j in range(-9, 10):
            p = at(94 * i, -770, 94 * j); e = max(abs(i), abs(j)); w.part = "carpet"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (86, 13, 86), W.BLUE if e % 4 == 3 else CARPET)


def build(w):
    parrot(w)
    dog(w)
    B.first(w, "eye", "ringeye", "bill", "jaw", "head", "wing", "claw", "tail", "perch", "parrot", "dogeye", "dogear", "dognose", "doghead", "dogleg", "wag", "dog", "carpet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 760, 1080).tolist(), "target": at(400, 740, 200).tolist(), "fov": 82},
    "dog": {"pos": at(260, -160, 1100).tolist(), "target": at(-160, -320, 500).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Macaw", "Charge"), ("Butterfly", "Space"))]
HIVES = []
