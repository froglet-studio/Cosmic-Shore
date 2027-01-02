"""A big round brush turning with the core for the middle of it, and a cow leaning on it with her eyes shut.

There's two more behind her. They've been there since four.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cowbrush"
SEED = 1553
NAME = "She Said She Would Only Be a Minute"
DESCRIPTION = "Somebody's put a brush up in the barn. It's as big as a barrel and it hangs down, and if you lean on it it goes round. Nobody showed them. One of them walked into it by accident, and she stopped, and her eyes went, and she's been a different cow. She does her neck, and she does behind the ears, and she backs up and does that bit by the tail that she's not been able to get at since she was born. She's got her tongue out. She's dribbling. There's a queue. They wanted to know how much a cow would like one, so they put a heavy gate in front of it, and they'll push as hard to get at that as they will for their dinner. Then you hear it stop. It's got a little switch, it knows when there's nobody there. She's not moved. She's leaned on it again."
SUBJECT = "dairy cow using a rotating mechanical grooming brush in a barn, scratching, allogrooming enrichment, queue"
PARTS = {"nucleus": "Itisgreener", "membrane": "Alittleoffthetop", "cytoplasm": ("Milking", "even"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "living cows, and a brush that goes round",
    "today": "somebody with an itch they've had for years",
    "needs": "a barn, about milking time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BARN, BRUSH, COW = W.TEAMS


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


def brush(w):
    for k in range(9):                                                     # as big as a barrel
        z = -330 + 80 * k; n = 34
        for i in range(n):
            a = (i + 0.36 * k) / n * math.tau; r0 = math.sqrt(max(0, 470 ** 2 - z * z * 0.5)); r1 = 690 + 26 * math.sin(5 * a + 0.8 * k); lean = -0.24; V = [ring(a + lean * (j / 6) ** 2, r0 + (r1 - r0) * j / 6, z * (1 + 0.05 * j)) for j in range(7)]; V = [v for v in V if np.linalg.norm(v) > 478]
            if 105 < math.degrees(a) % 360 < 172 and k > 3:
                V = [v for v in V if np.linalg.norm(v) < 590]              # she's leaning on it
            w.part = "bristle"
            if len(V) > 2:
                w.rod(V, 19, 19, (r1 - r0) / 6, lambda i2, *_: W.BLUE if i2 == len(V) - 1 or (i + k) % 9 == 0 else BRUSH if (i // 6) % 2 else BARN)
    for k in range(-1, 2, 2):
        n = 40
        for i in range(n):
            a = i / n * math.tau; w.part = "rim"; w.plate(ring(a, 452, 350 * k), W.unit(ring(a, 0.3) + Z * k), ring(a + math.pi / 2, 1), (56, 16, math.tau * 452 / n * 0.9), W.BLUE if i % 5 == 0 else BRUSH)


def cow(w):
    P = curve([at(1000, -300, 60), at(940, -40, 90), at(850, 220, 130), at(760, 440, 210)], 800, 1060, 21); tube_(w, P, [(0, 60), (0.3, 120), (0.7, 150), (1, 128)], "cow", 33, 13, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BARN if (i // 4 + int(f * 1.6)) % 5 == 0 else COW, Z)
    c = at(640, 540, 330); f = W.unit(at(-0.34, 0.02, 0.94)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (150, 132, 172), 280, (33, 15, 33), lambda i, d: W.BLUE if abs(d[0]) < 0.30 and d[1] > 0 or i % 15 == 0 else COW)
    w.part = "muzzle"; w.rod([c + f * (152 + 24 * i) - u * (14 + 5 * i) for i in range(6)], 148, 122, 24, lambda i, *_: BARN if i > 3 else W.BLUE if i == 1 else COW, taper=lambda t: 1.05 - 0.15 * t)
    for m in (-1, 1):                                                      # with her eyes shut
        o = W.unit(s * m * 0.76 + u * 0.24 + f * 0.56); g = W.unit(np.cross(u, o)); w.part = "eye"; w.rod([c + o * 172 + g * 21 * k - u * (12 - 4 * k * k) for k in range(-2, 3)], 24, 22, 21, W.BLUE, normal=o)
        for k in range(-2, 3):
            w.part = "lash"; w.rod([c + o * 176 + g * 21 * k - u * (32 - 4 * k * k + 14 * j) for j in range(2)], 10, 12, 14, BARN, normal=o)
        w.part = "ear"; w.rod([v for v in [c + s * m * (138 + 26 * i) + u * (30 - 11 * i) - f * 40 for i in range(7)] if np.linalg.norm(v) < 1150], 88, 20, 26, lambda i, *_: W.BLUE if i == 6 else COW, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t)); w.part = "horn"; w.rod([v for v in [c + s * m * (70 + 17 * i) + u * (124 + 20 * i) - f * 30 for i in range(5)] if np.linalg.norm(v) < 1150], 38, 36, 26, lambda i, *_: W.BLUE if i == 4 else BRUSH, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "nostril"; w.plate(c + f * 288 - u * 24 + s * m * 42, f, u, (20, 22, 28), W.BLUE)
    e = c + f * 286 - u * 84 + s * 24; w.part = "tongue"; w.rod([e + f * 12 * i - u * (20 * i) + s * 6 * i for i in range(7)], 52, 16, 23, lambda i, *_: W.BLUE if i == 6 else BRUSH, normal=f)


def queue(w):
    for q, a in enumerate((-2.55, -2.05)):                                 # they've been there since four
        c = ring(a, 930, 200); f = W.unit(ring(a + math.pi, 1) + Z * 0.5); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "next"; ball(w, c, (s, u, f), (92, 84, 108), 110, (30, 14, 30), lambda i, d: W.BLUE if abs(d[0]) < 0.3 and d[1] > 0 else COW); w.part = "nextnose"; w.rod([c + f * (96 + 19 * i) - u * 6 * i for i in range(4)], 88, 74, 19, lambda i, *_: BARN if i > 1 else COW)
        for m in (-1, 1):
            o = W.unit(s * m + u * 0.35 + f * 0.6); w.part = "nexteye"; w.plate(c + o * 104, o, u, (32, 20, 32), W.BLUE); w.part = "nextear"; w.rod([c + s * m * (92 + 19 * i) + u * 14 for i in range(4)], 44, 16, 19, COW, normal=f)
    for i in range(300):                                                   # the barn floor
        a = i * W.GOLDEN; r = 660 * math.sqrt((i + 0.5) / 300); p = at(r * math.cos(a), -905 + 0.04 * r, r * math.sin(a)); b = 2.4 * a; w.part = "straw"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(0.2 * math.cos(b), 1, 0.2 * math.sin(b))), at(math.cos(b), 0, math.sin(b)), (17, 12, 84), W.BLUE if i % 7 == 0 else BARN)


def build(w):
    cow(w)
    brush(w)
    queue(w)
    B.first(w, "eye", "lash", "nostril", "tongue", "horn", "ear", "muzzle", "head", "cow", "nexteye", "nextnose", "nextear", "next", "rim", "bristle", "straw")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, 620, 1080).tolist(), "target": at(560, 540, 330).tolist(), "fov": 76},
    "side": {"pos": at(-980, 240, 640).tolist(), "target": at(-200, 0, 100).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
