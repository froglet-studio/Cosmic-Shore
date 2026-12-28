"""A big dog standing over the core in the snow, having dug somebody up.

There was never a barrel.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "barrydog"
SEED = 1406
NAME = "There Was Never Any Brandy"
DESCRIPTION = "His name was Barry, and he lived with some monks at the top of a pass between Switzerland and Italy, where it snows in August. When the weather came in they'd open the door and he'd go out. He could smell a person under six feet of it. He'd dig till he got to them, and lie on top to warm them up, and lick their face, and somebody else would run back down and bark at the monks. There wasn't a barrel. A painter put that in, he thought it looked nice. Barry found forty people. The last one was a boy asleep on a ledge, and he got him to climb on and hold round his neck, and he walked home with him. They don't have to do it now, there's a tunnel. There's still always one there called Barry."
SUBJECT = "Barry the St Bernard rescue dog carrying a lost boy on his back in the snow."
PARTS = {"nucleus": "Helikesit", "membrane": "Itpicksupeverything", "cytoplasm": ("Digging", "streams"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "living dogs, and a door at the top with a light in it",
    "today": "somebody large who comes to look for you",
    "needs": "a white pass that people go over anyway",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, BOY, DOG = W.TEAMS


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


def dog(w):
    P = curve([at(-580, 450, -70), at(-360, 640, -40), at(20, 690, 0), at(340, 700, 30), at(580, 590, 70)], 620, 920, 28); blot = lambda t, f: math.sin(7.0 * t + 0.6) > -0.35 and abs(f) < 1.55
    tube_(w, P, [(0, 142), (0.25, 178), (0.55, 172), (0.82, 190), (1, 140)], "dog", 40, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else DOG if blot(t, f) else SNOW)
    N = curve([P[-1], at(710, 520, 190), at(770, 440, 270)], 680, 1000, 25); tube_(w, N, [(0, 140), (1, 112)], "neck", 34, 15, lambda t, f, i, q: W.BLUE if i % 4 == 3 else SNOW if t > 0.4 else DOG)
    c = at(790, 400, 330); f = W.unit(at(-0.42, -0.42, 0.80)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (136, 130, 124), 128, (34, 18, 34), lambda i, d: SNOW if abs(d[0]) < 0.24 and d[1] > -0.2 else W.BLUE if i % 11 == 0 else DOG)
    w.part = "muzzle"; w.rod([hold(c + f * (112 + 23 * i) - u * 20, 474, 1145) for i in range(5)], 104, 78, 22, lambda i, *_: W.BLUE if i == 4 else SNOW, taper=lambda t: 1.1 - 0.25 * t); w.part = "nose"; w.plate(hold(c + f * 232 + u * 10, 474, 1145), f, s, (36, 22, 52), BOY)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.60 + u * 0.36 + f * 0.70) * 134; o = W.unit(e - c); w.part = "eye"; w.plate(hold(e, 474, 1145), o, u, (32, 22, 42), SNOW); w.plate(hold(e + o * 21, 474, 1145), o, u, (18, 17, 20), W.BLUE); w.part = "ear"
        for h in range(5):
            w.plate(hold(c + s * m * (136 + 9 * h) + u * (72 - 27 * h) - f * 8, 474, 1145), W.unit(s * m + f * 0.6), u, ([60, 76, 74, 58, 34][h], 17, 25), W.BLUE if h == 4 else DOG)
        w.part = "jowl"; w.rod([hold(c + f * 170 + s * m * 54 - u * (50 + 21 * h), 474, 1140) for h in range(3)], 46, 24, 20, SNOW, normal=s * m)
    for K in ([P[-3] + Z * 90, at(600, 360, 190), at(590, 80, 210), at(550, -230, 220), at(540, -490, 230)], [P[-4] - Z * 100, at(600, 340, -140), at(570, 40, -170), at(600, -250, -170), at(570, -480, -170)],
              [P[2] + Z * 90, at(-620, 260, 160), at(-540, -30, 170), at(-630, -260, 170), at(-590, -480, 190)], [P[2] - Z * 100, at(-590, 250, -170), at(-530, -30, -190), at(-610, -260, -190), at(-570, -480, -200)]):
        leg_(w, K, [(0, 122), (0.35, 78), (0.8, 60), (1, 80)], "leg", DOG, SNOW, 31, 15)
    T = curve([P[0] + at(-50, 60, 0), at(-760, 560, -60), at(-880, 640, -80), at(-820, 760, -90)], 640, 1080, 25); tube_(w, T, [(0, 56), (0.5, 72), (1, 30)], "tail", 29, 16, lambda t, f, i, q: SNOW if t > 0.8 else W.BLUE if i % 5 == 4 else DOG)


def boy(w):
    """Holding on. He was asleep on a ledge and he's still partly asleep."""
    P = curve([at(-250, 860, -20), at(-60, 900, 0), at(130, 940, 10), at(250, 960, 20)], 800, 1040, 24); tube_(w, P, [(0, 60), (0.6, 76), (1, 60)], "boy", 27, 17, lambda t, f, i, q: W.BLUE if i % 4 == 3 else BOY); h = at(346, 966, 60); w.part = "boy head"; ball(w, h, (X, Y, Z), (66, 64, 66), 46, (27, 16, 27), lambda i, d: BOY if d[1] > 0.2 else W.BLUE if i % 9 == 0 else SNOW)
    w.part = "hat"; w.rod([hold(h + Y * (70 + 20 * i) - X * 6 * i, 474, 1118) for i in range(2)], 56, 56, 20, BOY, taper=lambda t: 1.1 - 0.6 * t)
    for m in (-1, 1):
        w.part = "boy arm"; w.rod(curve([at(230, 940, 60 * m), at(400, 850, 150 * m + 20), at(560, 720, 190 * m + 60)], 700, 1060, 23), 34, 32, 22, lambda i, *_: W.BLUE if i % 5 == 4 else BOY); w.part = "boy leg"; w.rod(curve([at(-230, 860, 50 * m), at(-320, 780, 170 * m), at(-300, 640, 226 * m), at(-330, 520, 236 * m)], 560, 1060, 23), 36, 34, 22, lambda i, *_, m=m: W.BLUE if i % 5 == 4 else BOY)


def pass_(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; hole = math.hypot(x, z - 40) < 330; p = at(x, -585 - 0.00020 * (x * x + z * z) - (190 * math.exp(-((x) ** 2 + (z - 40) ** 2) / 60000)) + 14 * math.sin(0.6 * i), z); w.part = "snow"
            if 560 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(at(-0.15 * math.sin(0.6 * i), 1, 0)), X, (66, 9, 66), W.BLUE if (i * 2 + j) % 8 == 0 else SNOW)
    c = at(-560, -330, -700)                                                # the house, with the door open
    for i in range(-4, 5):
        for h in range(7):
            p = c + at(48 * i, 48 * h, 0); door = abs(i) < 1 and h < 3; w.part = "house"
            if 520 < np.linalg.norm(p) < 1112:
                w.plate(p, Z, X, (44, 22, 44), W.BLUE if door else DOG if h % 3 == 1 and i % 2 else BOY)
    for h in range(5):
        for i in range(-5 + h, 6 - h):
            p = c + at(48 * i, 344 + 40 * h, 0); w.part = "house"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Z, X, (36, 26, 44), SNOW)
    for q in range(26):                                                    # posts, to say where the path was
        t = q / 25; x = 560 - 1000 * t; z = 620 - 1180 * t; p0 = at(x + 130 * math.sin(6 * t), -560 - 0.00020 * (x * x + z * z), z); w.part = "post"
        if q % 3 == 0:
            w.rod([v for v in [p0 + Y * 24 * i for i in range(6)] if 480 < np.linalg.norm(v) < 1110], 24, 24, 23, lambda i, *_: BOY if i % 2 else W.BLUE if i == 4 else SNOW)


def build(w):
    dog(w)
    boy(w)
    pass_(w)
    B.first(w, "eye", "nose", "muzzle", "jowl", "ear", "head", "neck", "hat", "boy head", "boy arm", "boy leg", "boy", "leg", "dog", "tail", "house", "post", "snow")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 520, 1100).tolist(), "target": at(760, 420, 380).tolist(), "fov": 78},
    "boy": {"pos": at(60, 760, 760).tolist(), "target": at(40, 860, 20).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Kestrel", "Time"), ("Mouse", "Charge"), ("Fox", "Space"))]
HIVES = []
