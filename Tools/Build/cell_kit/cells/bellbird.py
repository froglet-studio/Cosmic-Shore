"""A bellbird singing as loud as anything with feathers can, side on, with the core coming out of its mouth, and the bird it is singing to.

She has come to listen. She is a good deal nearer than she would like.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bellbird"
SEED = 1196
NAME = "She Is Standing Right Next to Him"
DESCRIPTION = "It is the loudest bird there is. It has three long worms of skin hanging off its face and nobody can say what they are for. She has come to hear the song and has sat down beside him, and he has swung round and let her have it from a foot away. She has gone back a bit, and shut her eyes, but she has not left. Come in under the bill, up past the core, in and out between the three danglers, and away with the noise."
PARTS = {"nucleus": "Signhere", "membrane": "Shelaiditherself", "cytoplasm": ("Nesting", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "two living bellbirds at the top of a rain forest",
    "today": "a song carries",
    "needs": "a creature so loud that the one it is singing to has to lean back",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BILL, BIRD, WATTLE = W.TEAMS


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


def shell(w, part, P, wide, up, dom, lip):
    """Half a bill: a long scoop, open on the core's side."""
    n = len(P)
    for i in range(n):
        s = i / (n - 1)
        g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)]); o = W.unit(up(P[i]) - g * (up(P[i]) @ g))
        wd = wide(s)
        k = max(1, 2 * int(wd / 46) + 1)
        for q in range(k):
            t = 0 if k == 1 else 2 * q / (k - 1) - 1
            nn = W.unit(o + Z * t * 0.75)
            w.part = part
            w.plate(hold(P[i] + Z * t * wd - o * 60 * t * t * (wd / 230), 472, 1130), nn, g, (2 * wd / k * 0.92 + (14 if k == 1 else 0), 19, 32), W.BLUE if i % 5 == 4 else lip if abs(t) == 1 and k > 1 else dom)


def singer(w):
    U_ = curve([at(-600, 300, 40), at(-420, 480, 40), at(-120, 600, 40), at(200, 590, 40), at(450, 480, 40), at(590, 330, 40)], 500, 1090, 35)
    L_ = curve([at(-600, -170, 40), at(-400, -430, 40), at(-100, -570, 40), at(200, -560, 40), at(430, -430, 40)], 500, 1090, 35)
    shell(w, "upper bill", U_, lambda s: 245 * (1 - s) ** 0.62 + 16, lambda p: W.unit(p), BILL, BILL)
    shell(w, "lower bill", L_, lambda s: 225 * (1 - s) ** 0.62 + 16, lambda p: W.unit(p), BILL, BILL)
    c = at(-760, 80, 20)
    w.part = "head"
    ball(w, c, (X, Y, Z), (250, 330, 270), 330, (46, 15, 46), lambda q, d: W.BLUE if q % 9 == 0 else BIRD, keep=lambda d: np.linalg.norm(c + at(d[0] * 250, d[1] * 330, d[2] * 270)) < 1120 and d[0] < 0.80)
    e = at(-700, 225, 288); n_ = W.unit(at(0.1, 0.35, 0.93)); u = W.unit(np.cross(n_, X)); v = np.cross(n_, u)
    for q in range(12):
        a = q / 12 * math.tau; o = u * math.cos(a) + v * math.sin(a)
        w.part = "eye"
        w.plate(hold(e + o * 84, 480, 1130), n_, o, (39, 42, 27), WATTLE)
    w.plate(hold(e + n_ * 8, 480, 1130), n_, u, (84, 30, 84), W.BLUE)
    P = curve([at(-790, -150, 0), at(-760, -420, 0), at(-610, -680, -20), at(-380, -860, -60), at(-130, -960, -110)], 600, 1000, 36)
    r = [(0, 200), (0.4, 215), (0.75, 150), (1, 60)]
    skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 50, 13, lambda s, f, i, q: ("body", W.BLUE if i % 5 == 4 else BIRD))


def wattles(w):
    for T in ([at(-330, 560, 170), at(-290, 510, 400), at(-260, 270, 560), at(-210, -40, 600), at(-250, -310, 580), at(-190, -560, 500), at(-250, -780, 440)],
              [at(-60, 660, 90), at(20, 650, 330), at(60, 480, 540), at(100, 250, 610), at(50, 0, 650), at(110, -240, 610), at(60, -430, 540)],
              [at(170, 640, 60), at(290, 600, 290), at(340, 430, 480), at(360, 170, 560), at(310, -90, 590)]):
        P = curve(T, 500, 1080, 30)
        for i in range(len(P)):
            g = W.unit(P[min(len(P) - 1, i + 1)] - P[max(0, i - 1)]); u = W.unit(np.cross(g, X)); v = np.cross(g, u)
            r = 30 * (1.1 - 0.5 * i / len(P))
            for q in range(5):
                a = q / 5 * math.tau + 0.3 * i; o = u * math.cos(a) + v * math.sin(a)
                w.part = "wattle"
                w.plate(hold(P[i] + o * r, 474, 1130), o, g, (r * 1.02, 34, 25), W.BLUE if i % 6 == 5 else WATTLE)


def her(w):
    """She leans back from it, with her eyes shut."""
    P = curve([at(600, -760, 40), at(720, -590, 20), at(850, -380, 0), at(930, -190, -10)], 700, 990, 34)
    r = [(0, 50), (0.3, 128), (0.65, 122), (1, 80)]
    skin(w, B.Body(B.path(P), r, r, back=Z), len(P), 42, 21, lambda s, f, i, q: ("her", W.BLUE if i % 4 == 3 else BIRD))
    c = at(925, -70, 10)
    w.part = "her head"
    ball(w, c, (X, Y, Z), (120, 116, 116), 90, (40, 24, 40), BIRD)
    w.part = "her bill"
    w.rod([hold(c + at(-138 - 32 * j, 6 - 5 * j, 6), 480, 1130) for j in range(4)], 62, 54, 29, BILL, taper=lambda t: 1.1 - 0.6 * t)
    w.part = "shut eye"
    for j in range(-2, 3):
        w.plate(hold(c + at(-40 + 24 * j, 22 + 5 * j * j - 14, 128), 480, 1134), Z, X, (24, 24, 20), WATTLE)
    for j in range(-2, 3):
        w.part = "her tail"
        w.rod([hold(at(590 + 10 * j - 22 * i, -800 - 24 * i, 40 + 30 * j), 480, 1125) for i in range(6)], 30, 22, 30, BIRD, normal=Y)


def noise(w):
    for i, (x, r) in enumerate(((560, 250), (690, 400), (800, 540))):
        for q in range(26 + 6 * i):
            a = q / (26 + 6 * i) * math.tau
            o = at(0, math.cos(a), math.sin(a))
            w.part = "noise"
            w.plate(hold(at(x, 90, 0) + o * r, 480, 1130), o, at(0, -math.sin(a), math.cos(a)), (26, 22, math.tau * r / (26 + 6 * i) * 0.6), W.BLUE)


def bough(w):
    for T, r0 in (([at(-960, -560, -200), at(-700, -860, -60), at(-300, -1010, 10), at(200, -960, 40), at(640, -850, 40), at(980, -520, -60)], 58), ([at(200, -960, 40), at(260, -900, 330), at(420, -760, 560), at(640, -640, 640)], 38), ([at(-300, -1010, 10), at(-260, -900, 380), at(-400, -760, 640)], 38)):
        P = curve(T, 700, 1080, 34)
        r = [(0, r0), (1, r0 * 0.6)]
        skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 38, 14, lambda s, f, i, q: ("bough", W.BLUE if i % 5 == 4 else BILL))
        for i in range(2, len(P), 3):
            m = 1 if i % 2 else -1
            g = W.unit(Y * 0.3 + Z * m * 0.9 + X * 0.4 * math.sin(i)); n_ = W.unit(Y - g * (Y @ g)); s_ = np.cross(g, n_)
            for j in range(4):
                wd = (40, 66, 56, 26)[j]
                w.part = "leaf"
                w.plate(hold(P[i] + g * (r0 + 22 + 36 * j), 520, 1130), n_, g, (wd, 21, 33), W.BLUE if j == 3 else BILL)


def build(w):
    singer(w)
    wattles(w)
    her(w)
    noise(w)
    bough(w)
    B.first(w, "eye", "shut eye", "wattle", "upper bill", "lower bill", "her bill", "her head", "her", "head", "body", "noise", "bough", "her tail", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "her": {"pos": at(420, 60, 1080).tolist(), "target": at(700, -100, 0).tolist(), "fov": 108},
    "under": {"pos": at(-260, -520, 1000).tolist(), "target": at(-160, 60, 60).tolist(), "fov": 112},
    "behind": {"pos": at(-200, 300, -1100).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Orchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Cicada", "Mass"), ("Hummingbird", "Charge"), ("TreeFrog", "Time"), ("Quetzal", "Space"))]
HIVES = []
