"""A midwife toad sitting up at night with a string of eggs wound round and round his back legs, and the core in with the eggs.

He is counting them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "midwifetoad"
SEED = 1261
NAME = "He Will Know When It Is Time"
DESCRIPTION = "She laid them in a string and went out, and he wound it round his ankles, and that was the last anybody saw of her. He has had them for a month. He goes to bed with them under a stone and takes them out at night to keep them damp. He doesn't swim. But one evening they will all begin to wriggle, and he will walk down to the pond, and sit with his feet in it until they have gone."
PARTS = {"nucleus": "Onewilldoit", "membrane": "Riverbank", "cytoplasm": ("Tadpole", "beads"), "sky": "Rushes"}
ORIGIN = {
    "maker": "a living midwife toad in a stone wall",
    "today": "a creature that lays a great many eggs",
    "needs": "a creature that carries them about until they are ready",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOAD, WALL, EGGS = W.TEAMS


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


def toad(w):
    P = curve([at(0, 330, -620), at(0, 560, -420), at(0, 690, -120), at(0, 700, 180)], 640, 1000, 32); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 170), (0.3, 300), (0.7, 310), (1, 250)], [(0, 90), (0.3, 130), (0.7, 126), (1, 104)], back=Y), n, 42, 11, lambda s, f, i, q: ("skin", W.BLUE if (3 * i + 5 * q) % 13 == 0 else TOAD))
    for q in range(46):                                                    # warts
        s = 0.1 + 0.8 * ((q * 0.7549) % 1); f = -1.2 + 2.4 * ((q * 0.5698) % 1); b = B.Body(B.path(P), [(0, 170), (0.3, 300), (0.7, 310), (1, 250)], [(0, 90), (0.3, 130), (0.7, 126), (1, 104)], back=Y); w.part = "wart"
        w.plate(hold(b.at(s, f, 20), 470, 1140), b.out(s, f), X, (26, 26, 26), W.BLUE if q % 3 else EGGS)
    c = at(0, 690, 330); f = W.unit(at(0, -0.18, 1)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for i in range(9):                                                     # a face as wide as a letterbox
        t = i / 8; R = math.cos(t * 1.35)
        k = 24
        for q in range(k):
            a = (q + 0.5 * (i % 2)) / k * math.tau; o = s * math.sin(a) * 268 * R + u * math.cos(a) * 122 * R; w.part = "face"
            w.plate(hold(c + o + f * 190 * math.sin(t * 1.35), 474, 1140), W.unit(s * math.sin(a) * R / 268 + u * math.cos(a) * R / 122 + f * math.sin(t * 1.35) / 190), W.unit(np.cross(f, o)), (30, 18, max(14, 58 * R)), W.BLUE if (q + i) % 8 == 0 else TOAD)
    for q in range(21):                                                    # the mouth, saying nothing
        a = -1.25 + 2.5 * q / 20; p = c + s * math.sin(a) * 262 + f * (60 + 150 * math.cos(a)) - u * (30 + 20 * math.cos(2 * a)); w.part = "mouth"
        w.plate(hold(p, 474, 1145), W.unit(s * math.sin(a) + f * math.cos(a)), W.unit(s * math.cos(a) - f * math.sin(a)), (22, 30, 33), W.BLUE)
    for m in (-1, 1):
        o = c + s * m * 178 + u * 96 + f * 74; n_ = W.unit(f * 0.72 + s * m * 0.60 + u * 0.28); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, o, (a_, b_, n_), (82, 80, 76), 56, (26, 18, 26), lambda q, d: W.BLUE if d[2] > 0.80 or abs(d[1]) < 0.12 else EGGS, keep=lambda d: d[2] > -0.35)
        for q in range(11):
            t = -0.3 + (math.pi + 0.6) * q / 10; w.part = "brow"
            w.plate(hold(o + (a_ * math.cos(t) + b_ * math.sin(t)) * 100, 474, 1145), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 44, 28), TOAD)
        A = curve([at(m * 290, 600, 160), at(m * 560, 400, 300), at(m * 640, 40, 300), at(m * 560, -330, 340), at(m * 590, -640, 380)], 520, 1080, 30); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 118), (0.35, 84), (0.6, 74), (1, 48)], [(0, 118), (0.35, 84), (0.6, 74), (1, 48)], back=Z), k, 34, 11, lambda s_, f_, i, q: ("arm", W.BLUE if i % 7 == 6 or (3 * i + 5 * q) % 13 == 0 else TOAD))
        L = curve([at(m * 200, 330, -620), at(m * 620, 190, -470), at(m * 880, 160, -140), at(m * 780, -240, -260), at(m * 420, -560, -330), at(m * 560, -760, 0), at(m * 420, -800, 260)], 540, 1060, 30); k = len(L)
        skin(w, B.Body(B.path(L), [(0, 170), (0.35, 128), (0.55, 84), (1, 56)], [(0, 150), (0.35, 118), (0.55, 84), (1, 48)], back=Y), k, 38, 11, lambda s_, f_, i, q: ("leg", W.BLUE if i % 7 == 6 or (3 * i + 5 * q) % 13 == 0 else TOAD))
        for E, L_ in ((A[-1], 5), (L[-1], 8)):
            for d in (-1.1, -0.4, 0.3, 1.0):
                g = at(math.sin(d + m * 0.35), -0.10, math.cos(d + m * 0.35)); w.part = "toe"
                w.rod([hold(E + g * (26 + 29 * j) - Y * 12, 480, 1135) for j in range(L_)], 26, 24, 28, lambda j, *_, L_=L_: W.BLUE if j == L_ - 1 else TOAD, normal=Y)


def eggs(w):
    """One string, a hundred and four eggs, and in every egg somebody looking out."""
    N = 92; C = []
    for i in range(1500):
        t = i / 1499; a = t * math.tau * 4.3 + 0.4; tilt = 0.5 * math.sin(1.7 * a * 0.37 + 0.6); R = 560 + 120 * math.sin(0.9 * a + 1) * 0.6 + 30 * math.sin(3 * a)
        C.append(hold(at(math.cos(a) * R, math.sin(a) * R * 0.86 - 60, 240 * math.sin(a * 0.5 + 1.2) + 150 * tilt), 545, 1040))
    C = W.resample(np.array(C), 128); put = []
    for i, p in enumerate(C):
        if any(np.linalg.norm(p - o) < 116 for o in put) or p @ Y > 520:
            continue
        put.append(p); z = W.unit(p + at(0, 0, 260)); a_ = W.unit(np.cross(z, Y)); b_ = np.cross(a_, z); r = 54 + 5 * math.sin(i); w.part = "egg"
        ball(w, p, (a_, b_, z), (r, r, r), 34, (27, 20, 27), lambda q, d, i=i: W.BLUE if (q + i) % 6 == 0 else EGGS, keep=lambda d: d[2] < 0.62)
        g = a_ * math.cos(i) + b_ * math.sin(i); w.part = "somebody"
        w.plate(p + z * 12 + g * 10, z, g, (22, 20, 26), W.BLUE)
        w.rod([p + z * 12 - g * (12 + 13 * j) + np.cross(z, g) * 6 * math.sin(1.5 * j) for j in range(2)], 10, 12, 13, W.BLUE)
        if len(put) > 1 and np.linalg.norm(p - put[-2]) < 190:
            v = p - put[-2]; h = W.unit(v); L = np.linalg.norm(v) - 116; w.part = "string"
            if L > 8:
                w.plate(put[-2] + v / 2, W.unit(np.cross(h, a_)), h, (12, 12, L), EGGS)


def wall(w):
    for q, d in enumerate(W.fibonacci(230)):                               # stones, with room between them for a toad
        if d @ Y > -0.36 and not (d @ Z < -0.35 and d @ Y < 0.55):
            continue
        a_ = W.unit(np.cross(d, Y + 0.1 * X)); b_ = np.cross(d, a_); R = 86 + 24 * ((q * 0.7549) % 1); w.part = "stone"
        ball(w, d * 1066, (a_, b_, d), (R, R * 0.72, 62), 30, (44, 12, 40), lambda i, e, q=q: W.BLUE if (i + q) % 9 == 0 else WALL, keep=lambda e: e[2] < 0.25)
    for q in range(60):
        a = q * W.GOLDEN; h = -0.50 - 0.42 * ((q * 0.7549) % 1); r = math.sqrt(1 - h * h); d = at(math.sin(a) * r, h, math.cos(a) * r); w.part = "moss"
        for j in range(3):
            g = W.unit(-d + 0.6 * at(math.sin(2.1 * j + q), 0.3, math.cos(2.1 * j + q)))
            w.rod([hold(d * 985 + g * (12 + 24 * i), 700, 1130) for i in range(4)], 16, 13, 24, lambda i, *_: W.BLUE if i == 3 else WALL)


def build(w):
    toad(w)
    eggs(w)
    wall(w)
    B.first(w, "eye", "brow", "mouth", "somebody", "egg", "string", "face", "wart", "toe", "arm", "leg", "skin", "stone", "moss")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(220, 640, 1100).tolist(), "target": at(0, 640, 300).tolist(), "fov": 92},
    "eggs": {"pos": at(-420, -420, 980).tolist(), "target": at(0, -160, 0).tolist(), "fov": 104},
    "behind": {"pos": at(560, 240, -920).tolist(), "target": at(0, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Beetle", "Charge"), ("Tadpole", "Time"), ("Moth", "Space"))]
HIVES = []
