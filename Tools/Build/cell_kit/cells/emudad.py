"""An emu standing over the core on two very long legs, with ten striped chicks going round and round his feet.

He did all of that himself. She's in Queensland.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "emudad"
SEED = 1554
NAME = "He Has Not Eaten Since April"
DESCRIPTION = "She laid them and she went. There were nine, they're dark green, they're like avocados, and he's sat on them for eight weeks. He didn't eat. He didn't have a drink. He got up ten times a day and turned them all over, and he sat down again, and he lost a third of himself. And now they're out, and they've got stripes on like humbugs, and they whistle. And he's got to take them everywhere. He's six foot tall, he's got a face like somebody who's opened the wrong door, and he walks along very slowly with nine humbugs running in and out of his legs, and he booms at things. He'll have them for a year and a half. There's one here that isn't his. It's bigger than the others and it's a slightly different colour, and it turned up on Tuesday. He's counted. He's not going to say anything."
SUBJECT = "emu father with striped chicks, Dromaius novaehollandiae, male incubation and fasting, paternal care"
PARTS = {"nucleus": "Cucumberslices", "membrane": "Funfair", "cytoplasm": ("Eggshell", "even"), "sky": "Joeys"}
ORIGIN = {
    "maker": "living emus, and a very patient one",
    "today": "somebody who's been left with the children",
    "needs": "red ground in New South Wales, in the winter",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GROUND, CHICK, EMU = W.TEAMS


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


def emu(w):
    P = curve([at(-560, 470, 0), at(-330, 680, 0), at(0, 760, 0), at(300, 720, 0), at(470, 640, 10)], 690, 820, 21); tube_(w, P, [(0, 90), (0.25, 214), (0.6, 232), (0.9, 150), (1, 90)], "emu", 38, 14, lambda t, f, i, q: W.BLUE if i % 8 == 7 else EMU, Y)
    for q in range(120):                                                   # like a haystack
        t = 0.04 + 0.92 * ((q * 0.7549) % 1); a = q * W.GOLDEN; i = int(t * (len(P) - 1)); r = 60 + 190 * math.sin(math.pi * min(1, 0.15 + 0.75 * t)); o = Y * math.cos(a) + Z * math.sin(a); b = P[i] + o * (r + 12); d = W.unit(at(-0.75, -0.65, 0) + o * 0.45); V = [v for v in [b + d * 27 * k for k in range(5)] if 505 < np.linalg.norm(v) < 1110]; w.part = "shag"
        if len(V) > 2:
            w.rod(V, 30, 13, 27, lambda k, *_: W.BLUE if k == len(V) - 1 and q % 2 else EMU, normal=o, taper=lambda t: 1.2 - 0.7 * t)
    N = curve([at(460, 660, 20), at(640, 660, 60), at(720, 700, 130), at(690, 790, 190), at(660, 820, 220)], 760, 1080, 20); w.part = "neck"; w.rod(list(N), 78, 74, 20, lambda i, *_: W.BLUE if i % 6 == 5 else EMU if i < 6 else CHICK, taper=lambda t: 1.35 - 0.5 * t)
    c = at(660, 790, 280); f = W.unit(at(0.62, -0.22, 0.75)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (82, 78, 92), 130, (26, 15, 26), lambda i, d: W.BLUE if i % 12 == 0 else EMU if d[1] > 0.45 else CHICK)
    for q in (-1, 1):                                                      # opened the wrong door
        w.part = "bill"; w.rod([v for v in [c + f * (86 + 19 * i) + u * (q * 10 - 10) for i in range(5)] if np.linalg.norm(v) < 1150], 62, 17, 19, lambda i, *_: W.BLUE if i == 4 else EMU, normal=u, taper=lambda t: 1.15 - 0.6 * t)
        o = W.unit(s * q * 0.80 + u * 0.30 + f * 0.50); w.part = "eye"; w.plate(c + o * 90, o, u, (44, 22, 44), EMU); w.plate(c + o * 112, o, u, (22, 17, 22), W.BLUE)
        A = curve([at(-60 + 220 * q, 560, 130 * q), at(110 + 500 * q, 330, 160 * q), at(20 + 560 * q, 40, 180 * q), at(60 + 540 * q, -330, 190 * q), at(80 + 530 * q, -640, 200 * q)], 540, 1000, 21); tube_(w, A, [(0, 150), (0.25, 92), (0.42, 48), (0.5, 56), (0.6, 40), (1, 46)], "leg", 27, 14, lambda t, f1, i, q1: W.BLUE if i % 6 == 5 else EMU if t < 0.3 else CHICK, Y)
        e = A[-1]
        for j in (-1, 0, 1):
            w.part = "toe"; b = 0.55 * j + 0.5; w.rod([v for v in [e + at(math.sin(b) * 27 * i, -14 - 3 * i, math.cos(b) * 27 * i) for i in range(6)] if np.linalg.norm(v) < 1105], 40, 26, 27, lambda i, *_: W.BLUE if i == 5 else CHICK)


def chick(w, c, f, k, stripe):
    s = np.cross(Y, f); w.part = "chick"
    for i in range(7):                                                     # like humbugs
        t = i / 6; r = k * 0.52 * math.sin(math.pi * (0.14 + 0.72 * t)) ** 0.7
        for j in range(12):
            a = j / 12 * math.tau; o = Y * math.cos(a) + s * math.sin(a); w.plate(c + f * k * (t - 0.5) * 1.25 + o * r, W.unit(o + f * 0.6 * (t - 0.5)), f, (math.tau * r / 12 * 0.86, 13, k * 0.19), W.BLUE if j % 2 else stripe)
    h = c + f * k * 0.86 + Y * k * 0.72; w.part = "chickhead"; w.rod([c + f * k * (0.52 + 0.09 * i) + Y * k * (0.18 + 0.15 * i) for i in range(4)], k * 0.24, k * 0.24, k * 0.16, stripe); ball(w, h, (s, Y, f), (k * 0.22, k * 0.21, k * 0.27), 26, (k * 0.16, 13, k * 0.16), lambda i, d: W.BLUE if i % 4 == 0 else stripe); w.rod([h + f * k * (0.32 + 0.10 * i) for i in range(2)], k * 0.12, k * 0.10, k * 0.10, EMU)
    for m in (-1, 1):
        w.part = "chickleg"; w.rod([c + s * m * k * 0.22 - Y * k * (0.52 + 0.14 * i) + f * k * 0.10 * m * i for i in range(4)], k * 0.10, k * 0.10, k * 0.14, stripe)


def ground(w):
    for q in range(10):                                                    # there's one here that isn't his
        a = q / 10 * math.tau + 0.15; r = 640 + 60 * math.sin(3 * q); y = -640; chick(w, at(r * math.cos(a), y, r * math.sin(a) * 0.95), at(-math.sin(a), 0, math.cos(a)), 150 if q == 2 else 112, GROUND if q == 2 else CHICK)
    for i in range(400):
        a = i * W.GOLDEN; r = 780 * math.sqrt((i + 0.5) / 400); p = at(r * math.cos(a), -770 - 0.0 * r + 9 * math.sin(5 * a), r * math.sin(a)); b = 1.9 * a; w.part = "ground"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(at(0.1 * math.cos(b), 1, 0.1 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (50, 13, 58), W.BLUE if i % 11 == 0 else GROUND)


def build(w):
    emu(w)
    ground(w)
    B.first(w, "eye", "bill", "head", "neck", "toe", "leg", "shag", "emu", "chickhead", "chick", "chickleg", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 900, 1000).tolist(), "target": at(580, 820, 160).tolist(), "fov": 80},
    "chicks": {"pos": at(-420, -420, 1040).tolist(), "target": at(0, -620, 240).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Beetle", "Time"), ("Macaw", "Charge"), ("Kestrel", "Space"))]
HIVES = []
