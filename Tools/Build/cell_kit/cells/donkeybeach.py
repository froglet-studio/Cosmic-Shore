"""A donkey on a beach with a straw hat on and the core underneath, and a very small person on top who'd like to go faster.

He can't be made to go faster.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "donkeybeach"
SEED = 1667
NAME = "He Goes to the Groyne and He Goes Back"
DESCRIPTION = "He's called Dennis. It's on the front of his hat. There's six of them and they're all tied on to each other, and there's Dennis, he's at the front, he's been doing it nineteen years. And you get lifted on. It's a lot higher up than you'd think. It smells of blanket. And the man clicks, and he sets off, and there's bells, and you go along by the sea as far as the wooden thing, and there's a bucket there that somebody's left. And you say, can we go on a bit. And no. He's got to there and he's turned round. You could put a carrot out, you could put a brass band. There's a dent in the beach where he does it. He's got a law, does Dennis. He has an hour for his dinner, he has Fridays off, there's nobody over eight stone. It's from 1942, it's the first thing the council's ever done. And he goes back a bit quicker than he went. And your mum's got the camera. And there's a picture, and you're crying, and he's looking straight at it."
SUBJECT = "seaside donkey rides on Blackpool sands, straw hat, donkey charter of 1942"
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Abitoverdressed", "cytoplasm": ("Scallop", "even"), "sky": "Justtheonemore"}
ORIGIN = {
    "maker": "a living donkey, and the council",
    "today": "a man who clicks",
    "needs": "the sands at Blackpool, not a Friday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SANDS, STRAW, DONKEY = W.TEAMS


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


def donkey(w):
    P = curve([at(580, 540, 90), at(340, 660, 110), at(40, 680, 130), at(-260, 640, 160)], 660, 850, 21); tube_(w, P, [(0, 148), (0.3, 182), (0.75, 176), (1, 142)], "donkey", 42, 17, lambda t, f, i, q: (STRAW if i % 2 else W.BLUE) if 0.34 < t < 0.62 else W.BLUE if i % 7 == 6 else DONKEY, Z)
    N = curve([at(-290, 660, 180), at(-440, 730, 240), at(-560, 740, 320)], 700, 1000, 21); tube_(w, N, [(0, 124), (1, 92)], "neck", 34, 17, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DONKEY, Z)
    c = at(-620, 690, 400); f = W.unit(at(-0.52, -0.62, 0.62)); s, u = hd(w, c, f, (106, 104, 124), 190, (32, 17, 32), lambda i, d: W.BLUE if i % 13 == 0 else DONKEY); w.part = "muzzle"; ball(w, c + f * 150, (s, u, f), (82, 74, 112), 110, (31, 17, 31), lambda i, d: W.BLUE if d @ f > 0.1 else DONKEY); w.part = "nostril"
    for m in (-1, 1):
        w.plate(hold(c + f * 262 + s * m * 32 + u * 14, 500, 1122), f, u, (26, 24, 40), STRAW); eye_(w, c + s * m * 88 + u * 34 + f * 44, W.unit(s * m + f * 0.4 + u * 0.2), u, 46, STRAW)
        E = [c + W.unit(at(0, 1, 0)) * (130 + 27 * i) + s * m * (70 + 13 * i) + at(20, 0, -20) for i in range(8)]; w.part = "ear"; rd(w, [hold(e, 500, 1118) if i < 7 else e for i, e in enumerate(E)], 74, 30, 27, lambda i, *_: W.BLUE if i % 3 == 1 else DONKEY, normal=f, taper=lambda t: 0.75 + 0.6 * math.sin(3 * t))
        for x0, x1, z0 in ((-260, -500, 170), (560, 660, 120)):
            L = curve([at(x0, 560, z0 + 80 * m), at((x0 + 2 * x1) / 3, 300, z0 + 100 * m), at(x1 + (40 if x0 > 0 else -10), 20, z0 + 110 * m), at(x1, -270, z0 + 110 * m), at(x1, -500, z0 + 110 * m)], 560, 900, 23); w.part = "leg"; w.rod(list(L), 82, 76, 23, lambda i, *_: STRAW if i > len(L) - 4 else W.BLUE if i % 7 == 6 else DONKEY, taper=lambda t: 1.4 - 0.55 * t)
    for r, n in ((92, 14), (146, 21), (200, 28)):                          # it's on the front of his hat
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + W.unit(np.cross(s, Y)) * math.sin(a); p = c + Y * (112 - (r - 92) * 0.18) + o * r; w.part = "hat"; w.plate(p, W.unit(Y + o * 0.15), o, (math.tau * r / n * 0.86, 34, 50), W.BLUE if r == 146 and i % 2 else STRAW) if np.linalg.norm(p) < 1122 else None
    w.part = "crown"; ball(w, c + Y * 130, (X, Y, Z), (92, 84, 92), 52, (34, 30, 34), lambda i, d: W.BLUE if i % 5 == 0 else STRAW); w.part = "tail"; rd(w, [at(700 + 8 * i, 560 - 40 * i, 80) for i in range(9)], 34, 30, 38, lambda i, *_: STRAW if i > 5 else DONKEY, taper=lambda t: 0.8 + 0.8 * t)
    b = at(40, 850, 150); h, s1 = man_(w, b, 150, W.unit(at(-0.5, 0, 0.87)), SANDS, STRAW, "child")   # it's a lot higher up than you'd think
    for i in range(12):                                                    # and there's bells
        t = i / 11; w.part = "bell"; w.plate(at(-380 + 250 * t - 60, 470 - 90 * math.sin(math.pi * t) + 60, 330 - 40 * t), Z, Y, (30, 26, 34), W.BLUE if i % 2 else STRAW)


def beach(w):
    for i in range(640):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 640); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -600 + 16 * math.sin(x / 64 + 0.8 * math.sin(z / 120)), z); w.part = "sand"
        if 505 < np.linalg.norm(p) < 1106:
            w.plate(p, W.unit(Y - X * 0.24 * math.cos(x / 64)), X, (62, 20, 62), W.BLUE if i % 10 == 0 else SANDS)
    for q in range(9):                                                     # as far as the wooden thing
        w.part = "groyne"; b = at(-930 + 3 * q, -560, -330 + 76 * q); rd(w, [b + Y * 44 * k for k in range(5 + q % 2)], 48, 62, 42, lambda k, *_: W.BLUE if k == 2 else SANDS)
    c = at(800, 20, 330)                                                   # and somebody's mum
    for j in range(5):
        r = 60 + 62 * j; n = 8 + 6 * j
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = c + o * r * 0.8 + Y * (190 - 0.0019 * r * r); w.part = "parasol"
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Y + o * 0.0035 * r), o, (math.tau * r * 0.8 / n * 0.86, 40, 56), W.BLUE if int(a / math.tau * 8) % 4 == 1 else STRAW)
    w.part = "stick"; rd(w, [c + Y * (170 - 46 * k) for k in range(16)], 24, 24, 44, W.BLUE); man_(w, at(720, -560, 480), 200, W.unit(at(-0.7, 0.3, 0.6)), SANDS, STRAW, "man")
    for x, z in ((-250, 740), (330, 790)):                                 # there's a bucket that somebody's left
        for j in range(4):
            for i in range(12):
                a = i / 12 * math.tau; r = 54 + 9 * j; w.part = "bucket"; w.plate(at(x, -560 + 34 * j, z) + at(r * math.cos(a), 0, r * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (math.tau * r / 12 * 0.84, 22, 30), W.BLUE if j == 3 else STRAW)


def build(w):
    donkey(w)
    beach(w)
    B.first(w, "nostril", "eye", "bell", "crown", "hat", "ear", "muzzle", "head", "childface", "child", "neck", "leg", "donkey", "tail", "manface", "man", "bucket", "stick", "parasol", "groyne", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, 720, 1180).tolist(), "target": at(-440, 640, 320).tolist(), "fov": 80},
    "mum": {"pos": at(640, -60, 1220).tolist(), "target": at(560, -160, 300).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Swallow", "Space"))]
HIVES = []
