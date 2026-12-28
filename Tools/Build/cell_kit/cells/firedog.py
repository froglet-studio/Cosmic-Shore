"""A big spotted dog in a fireman's helmet sitting up beside the core, and the hose wound round it.

He used to have a job. He's still got the hat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "firedog"
SEED = 1579
NAME = "He Has Still Got the Hat"
DESCRIPTION = "It used to be horses. There'd be a bell, and they'd bring the horses out, and the dog went first. That was the job. He ran down the road in front of them barking, so people would get out of the way, and when they got there he sat with the horses and told them it was only a fire. And then one day it was an engine. It had its own bell. And somebody said, well, what about the dog, and nobody could think who'd tell him. So he's still here. He's got a basket under the coats. He's got a hat. He's in the photograph. He goes round the schools, and he lies down on the floor and shows them how you crawl out under the smoke, he's very good at that. And when the bell goes he gets up. He's at the door before anybody. And they go off up the road without him, and he sits by the hose, and he counts them back in."
SUBJECT = "Dalmatian fire station dog, carriage dog that ran ahead of the horse-drawn fire engine, wearing a helmet beside a coiled hose."
PARTS = {"nucleus": "Leaveitwithme", "membrane": "Goldenallover", "cytoplasm": ("Drop", "shell"), "sky": "Doyouneedahand"}
ORIGIN = {
    "maker": "a living dog, and a hose",
    "today": "somebody who used to run in front",
    "needs": "a fire station in Brooklyn, at ten past four",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STATION, HOSE, DOG = W.TEAMS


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


def spots(f, i, q):
    return (i * 7 + int(3 * math.sin(f * 2 + i)) + q * 5) % 9 == 0


def dog(w):
    P = curve([at(660, -560, -40), at(690, -280, 60), at(640, 40, 200), at(590, 240, 270)], 650, 860, 21); tube_(w, P, [(0, 190), (0.3, 200), (0.75, 158), (1, 112)], "dog", 36, 9, lambda t, f, i, q: W.BLUE if i % 9 == 8 else HOSE if spots(f, i, q) else DOG, X)
    c = at(560, 440, 400); f = W.unit(at(0.10, -0.12, 0.98)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (170, 158, 160), 330, (33, 15, 33), lambda i, d: HOSE if i % 11 == 0 else DOG)
    w.part = "muzzle"; w.rod([c + f * (150 + 21 * i) - u * (46 + 2 * i) for i in range(6)], 132, 104, 21, lambda i, *_: W.BLUE if i == 2 else DOG, taper=lambda t: 1.1 - 0.25 * t); w.part = "nose"; w.plate(c + f * 278 - u * 30, f, s, (48, 26, 66), STATION); w.part = "tongue"; rd(w, [c + f * 262 - u * (108 + 23 * i) for i in range(4)], 54, 16, 22, HOSE, normal=f)
    for m in (-1, 1):
        o = W.unit(s * m * 0.50 + u * 0.22 + f * 0.84); w.part = "eye"; w.plate(c + o * 176, o, u, (52, 22, 48), W.BLUE); w.plate(c + o * 198, o, u, (28, 17, 28), STATION); w.part = "ear"; rd(w, [c + s * m * (156 + 11 * i) + u * (92 - 32 * i) + f * 8 for i in range(8)], 82, 20, 32, lambda i, *_: W.BLUE if i == 7 else HOSE, normal=W.unit(s * m + f * 0.7), taper=lambda t: 0.7 + 0.7 * math.sin(math.pi * t))
        A = curve([at(640 + 110 * m, -60, 260), at(610 + 130 * m, -300, 330), at(590 + 130 * m, -600, 360)], 640, 960, 21); tube_(w, A, [(0, 82), (0.6, 60), (0.9, 56), (1, 74)], "leg", 28, 10, lambda t, f1, i, q: W.BLUE if i % 9 == 8 else HOSE if spots(f1, i, q) else DOG, Z)
    for y0, r, n in ((120, 212, 26), (148, 168, 20), (190, 172, 18), (236, 146, 16), (276, 98, 11), (298, 44, 5)):   # he's got a hat
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + f * math.sin(a); p = c + u * (y0 - (16 if y0 == 120 and math.sin(a) < 0 else 0)) + o * r; tilt = 0.12 if y0 < 150 else 1.4 if y0 < 200 else 0.9 if y0 < 250 else 0.4; w.part = "hat"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(u + o * tilt), o, (math.tau * r / n * 0.88, 18, 44), W.BLUE if y0 == 148 else STATION)
    w.part = "badge"
    for i in range(3):
        w.plate(c + u * (178 + 34 * i) + f * (206 - 8 * i), f, u, (84 - 16 * abs(i - 1), 20, 30), W.BLUE if i != 1 else HOSE)
    w.part = "tail"; rd(w, [at(720 + 22 * i, -600 + 1.8 * i * i, -190 - 24 * i) for i in range(9)], 46, 44, 34, lambda i, *_: HOSE if i % 3 == 1 else DOG, taper=lambda t: 1.2 - 0.6 * t)


def hose(w):
    for k, (r, y) in enumerate(((560, -330), (660, -430), (560, -480), (670, -560))):   # he sits by the hose
        n = int(math.tau * r / 56); w.part = "coil"
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), y, r * math.sin(a)); t = at(-math.sin(a), 0, math.cos(a)); o = at(math.cos(a), 0, math.sin(a))
            for j in range(4):
                b = j / 4 * math.tau + 0.4; d = o * math.cos(b) + Y * math.sin(b)
                if np.linalg.norm(p) < 1100:
                    w.plate(p + d * 34, d, t, (42, 15, 48), W.BLUE if i % 9 == 0 else HOSE)
    V = curve([at(-560, -330, 200), at(-700, -100, 160), at(-740, 240, 100), at(-560, 560, 60), at(-200, 720, 40), at(160, 760, 40)], 560, 900, 26); w.part = "hose"
    for i in range(len(V) - 1):
        t = W.unit(V[i + 1] - V[i]); g = W.unit(np.cross(t, Z)); 
        for j in range(8):
            b = j / 8 * math.tau; d = g * math.cos(b) + Z * math.sin(b); w.plate(V[i] + d * 50, d, t, (34, 13, 23), W.BLUE if i % 8 == 0 else HOSE)
    t = W.unit(V[-1] - V[-3]); w.part = "nozzle"; w.rod([V[-1] + t * 22 * i for i in range(6)], 96, 96, 21, lambda i, *_: W.BLUE if i == 5 else STATION, taper=lambda t: 1.1 - 0.35 * t)
    for i in range(70):
        a = i * W.GOLDEN; q = (i * 0.7549) % 1; p = V[-1] + t * (150 + 260 * q) - Y * 210 * q * q + (Z * math.cos(a) + Y * math.sin(a)) * 80 * q * ((i * 0.5698) % 1); w.part = "water"
        if 560 < np.linalg.norm(p) < 1100 and np.linalg.norm(p - at(560, 560, 400)) > 330:
            w.plate(p, W.unit(Z + Y * 0.2), t, (13, 13, 40), W.BLUE)


def station(w):
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(88 * i, -720, 88 * j); w.part = "floor"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (80, 13, 80), W.BLUE if (i + 2 * j) % 9 == 0 else STATION)


def build(w):
    dog(w)
    hose(w)
    station(w)
    B.first(w, "nose", "eye", "badge", "hat", "tongue", "ear", "muzzle", "head", "leg", "dog", "tail", "nozzle", "hose", "coil", "water", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 500, 1150).tolist(), "target": at(560, 400, 400).tolist(), "fov": 84},
    "hose": {"pos": at(-760, 300, 860).tolist(), "target": at(-460, 200, 60).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Beetle", "Space"))]
HIVES = []
