"""A net of peanuts with the core for the peanuts, and siskins hanging on it all the way round, most of them the wrong way up.

There's one waiting. It's not being nice about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "siskinpeanuts"
SEED = 1542
NAME = "It Is Full on the Underneath Too"
DESCRIPTION = "It weighs the same as two ten pence pieces. It's come from Norway. It came over the sea at night with nothing underneath it, and it's got to a garden in Kettering, and there's a net bag on a hook. And it knows. It goes straight on and hangs off the bottom by one foot with its head down, and it's in. There's another one next to it and they have a row. They do it with their wings, they open them up and lean over and look enormous, both of them, and neither one lets go of the peanut. There was a blue tit here. It had this bag all last winter, it knows the people. It's on the washing line now. There's nine of them on there, and there's more in the alder, and it's red, the bag, it's always red bags that they like, and nobody's got to the bottom of that."
SUBJECT = "Siskins hanging upside down on a net bag of peanuts, a bird feeder."
PARTS = {"nucleus": "Itisanutroast", "membrane": "Fishingvillage", "cytoplasm": ("Acorn", "even"), "sky": "Anglers"}
ORIGIN = {
    "maker": "living siskins, and somebody who puts nuts out",
    "today": "somebody who came a long way for this",
    "needs": "a back garden in Kettering, in February",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINGS, NET, SISKIN = W.TEAMS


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


def net(w):
    for q in range(28):                                                    # it's always red bags
        for sg in (-1, 1):
            V = []
            for i in range(29):
                t = i / 28; y = 480 - 960 * t; r = 478 * math.sqrt(max(0.10, 1 - (y / 545) ** 2)); a = q / 28 * math.tau + sg * 1.25 * t; V.append(hold(at(r * math.cos(a), y, r * math.sin(a)), 476 + 14 * sg, 640))
            w.part = "net"; w.rod(list(W.resample(np.array(V), 40)), 13, 11, 40, lambda i, *_: W.BLUE if i % 5 == 0 else NET)
    for k in range(4):
        for i in range(15):
            a = i / 15 * math.tau; w.part = "knot"; w.plate(at((74 + 14 * (k % 2)) * math.cos(a), 545 + 34 * k, (74 + 14 * (k % 2)) * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (30, 20, 28), W.BLUE if k == 1 else NET)
    w.part = "string"; w.rod([at(20 * math.sin(0.4 * i), 690 + 34 * i, 0) for i in range(12)], 34, 34, 34, lambda i, *_: W.BLUE if i % 3 == 2 else NET)


def siskin(w, a, z, up, k, fight=False):
    """a its place on the net, up which way its head goes: 1 out, -1 in"""
    r0 = ring(a, 1); g = W.unit(ring(a + math.pi / 2, 1) * up[0] + r0 * up[1] + Z * 0.05); n = W.unit(Z + r0 * 0.35); s = W.unit(np.cross(n, g)); n = np.cross(g, s); c = ring(a, 716, z)
    V = [c + g * k * (-0.95 + 0.105 * i) for i in range(18)]; tube_(w, np.array(V), [(0, k * 0.22), (0.4, k * 0.56), (0.75, k * 0.50), (1, k * 0.34)], "siskin", k * 0.24, 9, lambda t, f, i, q: W.BLUE if i % 4 == 3 else SISKIN, n)
    h = c + g * k * 1.10 + n * k * 0.10; f = W.unit(g - r0 * 0.5); w.part = "head"; ball(w, h, (s, n, g), (k * 0.40, k * 0.38, k * 0.42), 90, (k * 0.16, 14, k * 0.16), lambda i, d: NET if d[2] > 0.35 and d[1] > -0.1 else SISKIN)
    w.part = "bill"; w.rod([h + f * k * (0.44 + 0.13 * i) for i in range(3)], k * 0.18, k * 0.18, k * 0.13, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.8 + n * 0.5 + g * 0.3); w.part = "eye"; w.plate(h + o * k * 0.45, o, g, (k * 0.16, 17, k * 0.16), W.BLUE); op = 1.0 if fight else 0.42
        for i in range(7):                                                 # and look enormous
            for j in range(3 if fight else 2):
                v = c + g * k * (0.45 - 0.05 * i - 0.25 * j) + s * m * k * (0.50 + op * 0.20 * i) + n * k * 0.25; w.part = "wing"
                if 505 < np.linalg.norm(v) < 1115:
                    w.plate(v, n, g, (k * 0.17 * (op if fight else 0.55), 13, k * 0.24), W.BLUE if j == 1 else WINGS)
        w.part = "tail"; w.rod([v for v in [c - g * k * (1.05 + 0.17 * i) + s * m * k * (0.10 + 0.045 * i) for i in range(5)] if np.linalg.norm(v) < 1110], k * 0.19, 13, k * 0.17, lambda i, *_: W.BLUE if i == 4 else WINGS, normal=n)
        w.part = "foot"; w.rod([hold(c - r0 * (k * 0.45 + 21 * i) + s * m * 0 + g * m * k * 0.25, 500, 1100) for i in range(4)], 17, 17, 21, NET)


def garden(w):
    for i in range(280):
        a = i * W.GOLDEN; r = 560 + 500 * math.sqrt((i + 0.5) / 280); p = ring(a, r, -470 - 0.16 * (r - 560)); b = a + 1.2; w.part = "alder"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(b, 0.3)), ring(b, 1), (44, 9, 64), W.BLUE if i % 8 == 0 else NET)
    c = at(-820, 560, 200); k = 92; w.part = "waiting"; ball(w, c, (X, Y, Z), (k, k * 0.95, k * 0.85), 110, (24, 14, 24), lambda i, d: W.BLUE if i % 9 == 0 else SISKIN)   # there's one waiting
    w.part = "line"; w.rod([v for v in [at(-1000 + 46 * i, 455 + 0.7 * (i - 8) ** 2, 200) for i in range(18)] if 560 < np.linalg.norm(v) < 1110], 15, 15, 46, lambda i, *_: W.BLUE if i % 3 == 0 else WINGS)


def build(w):
    for q, (up, fight) in enumerate((((0.9, -0.5), False), ((1, 0.35), True), ((-1, 0.35), True), ((0.5, -1), False), ((1, -0.3), False), ((-0.3, 1), False), ((-1, -0.4), False), ((0.2, -1), False), ((1, 0.4), False))):
        siskin(w, math.radians(140 + 40 * q), 60 + 40 * math.sin(2 * q), up, 172, fight)
    net(w)
    garden(w)
    B.first(w, "eye", "bill", "head", "foot", "siskin", "wing", "tail", "waiting", "line", "knot", "string", "net", "alder")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "row": {"pos": at(-640, -120, 980).tolist(), "target": at(-640, -60, 60).tolist(), "fov": 84},
    "under": {"pos": at(120, -900, 700).tolist(), "target": at(60, -620, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Hobby", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
