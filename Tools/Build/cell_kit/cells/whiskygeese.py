"""Four geese on guard round the end of a barrel, and the core's what's in it.

It's been there for seventeen years. Nobody's had any.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "whiskygeese"
SEED = 1644
NAME = "Nobody Has Ever Got Past Them"
DESCRIPTION = "There's acres of it. There's a shed as long as a street, and it's all barrels, and it's just sitting there in the dark getting better. So they'd got to have somebody. They'd a dog, and people were nice to the dog. And there was a brigadier, he kept birds, and he said, what you want is geese. They got six. They ended up with a hundred. And they walk round, they walk round all night in a line, and they've got very good eyes and they don't like anybody. They don't like the brigadier. There was a man got over the wall. He'd a sack and he'd a torch, he'd got it all planned. He'd got his wife outside with the engine running. And it's pitch black, and there's a sort of a hiss. And he shone the torch. He went back over that wall like a boy of nine. She said, did you get any. He said, drive. They got a medal, from the company. They tried to eat it. They did fifty-three years and there wasn't a bottle gone."
SUBJECT = "Living geese guarding a Scotch whisky warehouse and its barrels at Dumbuck."
PARTS = {"nucleus": "Suds", "membrane": "Vineyard", "cytoplasm": ("Onduty", "even"), "sky": "Coal"}
ORIGIN = {
    "maker": "living geese, and something worth pinching",
    "today": "a man with a sack",
    "needs": "Dumbuck, beside the Clyde, at two in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARREL, HOOP, GOOSE = W.TEAMS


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


def goose(w, m, dy, z, k, low):
    P = curve([at(1010 * m, -330 + dy, z - 120), at(900 * m, -420 + dy, z - 30), at(740 * m, -430 + dy, z + 60), at(620 * m, -330 + dy, z + 120)], 620, 1090, 20); tube_(w, P, [(0, 40), (0.3, 150 * k), (0.7, 160 * k), (1, 96 * k)], "goose", 36, 18, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GOOSE, Y)
    if low:                                                                # they don't like anybody
        K = [at(640 * m, -320 + dy, z + 120), at(590 * m, -170 + dy, z + 200), at(560 * m, -60 + dy, z + 300), at(470 * m, -40 + dy, z + 400)]; f = W.unit(at(-0.5 * m, -0.10, 0.85))
    else:
        K = [at(650 * m, -320 + dy, z + 110), at(640 * m, -120 + dy, z + 130), at(660 * m, 120 + dy, z + 120), at(690 * m, 300 + dy, z + 150)]; f = W.unit(at(0.80 * m, 0.08, 0.58))
    N = curve(K, 520, 1000, 21); tube_(w, N, [(0, 104 * k), (0.4, 68 * k), (1, 62 * k)], "neck", 32, 18, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else GOOSE, Z)
    c = N[-1] + f * 40 + (0 if low else 1) * Y * 30; s, u = hd(w, c, f, (100 * k, 96 * k, 122 * k), 150, (32, 18, 32), lambda i, d: GOOSE)
    for g in (-1, 1):                                                      # with its mouth open
        w.part = "bill"; w.rod([hold(c + f * (118 * k + 26 * i) + u * g * (10 + 13 * i) - u * 8, 500, 1130) for i in range(5)], 74, 32, 26, HOOP, normal=u, taper=lambda t: 1.15 - 0.5 * t)
        eye_(w, c + s * g * 92 * k + u * 26 + f * 34, W.unit(s * g + f * 0.3 + u * 0.2), u, 50, HOOP); w.part = "foot"; b = at((740 + 50 * g) * m, -620 + dy, z + 60 + 40 * g); rd(w, [b + Y * (50 - 30 * i) for i in range(3)], 34, 32, 30, HOOP); rd(w, [b + at(-m * 26 * i, -20, 14 * i) for i in range(4)], 74, 18, 24, HOOP, normal=Y)
    for j in range(4):
        for i in range(7 - j):
            p = at((690 + 46 * i) * m, -370 - 6 * i - 40 * j + dy, z + (160 * k) + 20 - 22 * i); w.part = "wing"
            if 500 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(0.3 * m, 0.1, 1)), W.unit(at(m, 0.15, 0)), (35, 16, 44), W.BLUE if j in (1, 3) else GOOSE)


def barrel(w, c, r0, L, rows, tag, big):
    for j in range(rows):
        t = j / (rows - 1) - 0.5; r = r0 * (1.10 - 0.42 * t * t); n = int(math.tau * r0 / (74 if big else 52))
        for i in range(n):
            a = i / n * math.tau; p = c + ring(a, r, L * t); w.part = tag
            if 488 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(ring(a, 1) + Z * 0.8 * t), Z, (math.tau * r / n * 0.90, 8 if big else 14, L / rows * 0.86), HOOP if j in (1, rows - 2) or not big else W.BLUE if i % 5 == 0 else BARREL)


def shed(w):
    barrel(w, at(0, 0, 0), 540, 720, 9, "barrel", True)
    for i in range(52):                                                    # the end of it
        a = i / 52 * math.tau; w.part = "hoop"; w.plate(ring(a, 520, 400), W.unit(Z + ring(a, 0.4)), ring(a, 1), (56, 34, 44), W.BLUE if i % 2 else HOOP)
    for x, y in ((-760, 560), (-420, 850), (0, 900), (420, 850), (760, 560)):
        barrel(w, at(x, y, -150), 128, 360, 5, "cask", False); w.part = "end"
        for r, n in ((92, 13), (46, 7)):
            for i in range(n):
                a = i / n * math.tau; p = at(x, y, 40) + ring(a, r)
                if np.linalg.norm(p) < 1112:
                    w.plate(p, Z, ring(a, 1), (math.tau * r / n * 0.84, 20, 40), HOOP if r > 60 else BARREL)
    for i in range(-11, 12):
        for j in range(-6, 12):
            p = at(76 * i, -690 - 0.00010 * (76 * i) ** 2, 76 * j); w.part = "floor"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (72, 7, 72), W.BLUE if (i + j) % 3 == 0 else BARREL)
    h, s = man_(w, at(0, -640, 800) if False else at(20, -930, 380), 150, Z, HOOP, GOOSE, "man")


def build(w):
    goose(w, 1, 30, 180, 1.0, False)
    goose(w, -1, 30, 180, 1.0, False)
    goose(w, 1, -40, 460, 0.8, True) if False else None
    shed(w)
    for q in range(6):                                                     # all night, in a line
        a = math.radians(222 + 19.2 * q); p = at(860 * math.cos(a) * 0.72, -560, 560 + 0 * q) if False else at(-380 + 152 * q, -585, 560 + 60 * math.sin(math.pi * q / 5)); k = 0.42; w.part = "gosling"; P = curve([p + at(-78, 14, 0), p, p + at(52, 26, 0)], 560, 1000, 13); tube_(w, P, [(0, 12), (0.5, 48), (1, 28)], "gosling", 21, 11, lambda t, f, i, q1: W.BLUE if i % 4 == 3 else GOOSE, Y); rd(w, [p + at(54 + 5 * i, 30 + 18 * i, 0) for i in range(6)], 27, 26, 18, GOOSE); w.part = "beaklet"; rd(w, [p + at(88 + 16 * i, 128, 0) for i in range(2)], 24, 18, 16, HOOP)
    B.first(w, "eye", "bill", "head", "beaklet", "foot", "neck", "wing", "gosling", "goose", "hoop", "manface", "man", "end", "barrel", "cask", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "goose": {"pos": at(820, 260, 1080).tolist(), "target": at(640, 60, 260).tolist(), "fov": 84},
    "line": {"pos": at(0, -360, 1180).tolist(), "target": at(0, -600, 420).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
