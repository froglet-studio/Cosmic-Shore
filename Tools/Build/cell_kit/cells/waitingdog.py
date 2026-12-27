"""A dog sitting on a station platform with the core between his front feet and his chest, looking up the line.

It's five to three. He is always a bit early.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "waitingdog"
SEED = 1298
NAME = "He Will Be on the Next One"
DESCRIPTION = "He walked him to the train every morning, and he went back at three and walked him home. Then one day the man had a stroke at work, and he wasn't on it. So the dog came again the next day. They gave him to some people across the town, and he got out, and he was there at three. He did it for nine years, nine months and fifteen days. The people off the train used to bring him something. You can't explain it to them. He's still there, in bronze, and that's where everybody says they'll meet you."
PARTS = {"nucleus": "Tumblers", "membrane": "Terminus", "cytoplasm": ("Departures", "even"), "sky": "Longviaduct"}
ORIGIN = {
    "maker": "a living dog in the snow at the end of the day",
    "today": "a creature that waits for one particular person",
    "needs": "somewhere that you can be met",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SNOW, PLATFORM, DOG = W.TEAMS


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


def dog(w):
    P = curve([at(430, -690, -120), at(760, -520, -140), at(850, -120, -110), at(740, 320, -50), at(560, 600, 10), at(330, 740, 60), at(270, 770, 85)], 680, 1000, 30); n = len(P)
    b = B.Body(B.path(P), [(0, 130), (0.22, 230), (0.50, 226), (0.76, 200), (1, 165)], [(0, 130), (0.22, 212), (0.50, 206), (0.76, 190), (1, 160)], back=W.unit(at(1, 0.2, 0)))
    skin(w, b, n, 42, 19, lambda s, f, i, q: ("body", SNOW if abs(f) > 2.3 and s > 0.35 else W.BLUE if (2 * i + 3 * q) % 17 == 0 else DOG))
    c = at(130, 800, 150); f = W.unit(at(-0.93, -0.12, 0.38)); u = W.unit(at(-0.10, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (208, 178, 190), 420, (37, 23, 37), lambda q, d: SNOW if d[1] < -0.40 else W.BLUE if q % 12 == 0 else DOG)
    M = np.array([c + f * 150 - u * 40, c + f * 260 - u * 58, c + f * 390 - u * 66]); bm = B.Body(B.path(M), [(0, 118), (0.6, 86), (1, 66)], [(0, 102), (0.6, 76), (1, 60)], back=u)
    skin(w, bm, 9, 34, 19, lambda s_, f_, i, q: ("muzzle", DOG if abs(f_) < 1.0 else SNOW))
    w.part = "nose"
    ball(w, hold(c + f * 412 - u * 40, 474, 1145), (s, u, f), (56, 44, 36), 30, (26, 20, 26), PLATFORM)
    for i in range(7):                                                     # nearly a smile
        w.part = "mouth"
        w.plate(hold(c + f * (380 - 31 * i) + s * (74 + 6 * i) - u * (104 - 1.6 * i * (i > 4) * 6), 474, 1148), s, f, (18, 22, 28), PLATFORM)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.55 + u * 0.26); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 196, 474, 1140), (a_, b_, n_), (46, 42, 28), 24, (24, 20, 24), PLATFORM)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "lid"
            w.plate(hold(c + n_ * 200 + a_ * math.cos(t) * 70 + b_ * math.sin(t) * 60, 474, 1142), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (20, 20, 36), W.BLUE)
        e = c - f * 40 + s * m * 120 + u * 142                              # ears: one up, and one that never would be
        for i in range(7):
            h = 1 - i / 7.2; w.part = "ear"; g = W.unit(u + s * m * 0.22) if m > 0 or i < 3 else W.unit(f * 0.7 - u * 0.5 + s * m * 0.3); e = e + g * 27
            for j in (-1, 0, 1):
                w.plate(hold(e + s * j * 44 * h, 474, 1150), W.unit(f + s * j * 0.4), g, (42 * h + 6, 22, 26), W.BLUE if j == 0 else DOG)
        A = curve([at(560, 300, 110 + 95 * m), at(500, 30, 230 + 95 * m), at(470, -330, 260 + 95 * m), at(450, -690, 250 + 95 * m)], 520, 1080, 29); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 104), (0.4, 72), (1, 56)], [(0, 90), (0.4, 62), (1, 52)], back=Z), k, 32, 19, lambda s_, f_, i, q: ("leg", SNOW if s_ > 0.66 else W.BLUE if (i + 2 * q) % 11 == 0 else DOG))
        for d in range(4):
            w.part = "toe"
            w.rod([hold(A[-1] + at(-36 - 25 * i, -34 + 2 * i, 26 * (d - 1.5)), 474, 1130) for i in range(4)], 23, 34, 25, lambda i, *_: W.BLUE if i == 3 else SNOW)
    H = curve([at(720, -500, 130), at(520, -720, 210), at(330, -760, 240)], 640, 1080, 30); skin(w, B.Body(B.path(H), [(0, 150), (0.6, 76), (1, 58)], [(0, 130), (0.6, 70), (1, 56)], back=Y), len(H), 34, 19, lambda s_, f_, i, q: ("thigh", SNOW if s_ > 0.75 else W.BLUE if (i + 2 * q) % 11 == 0 else DOG))
    for q in range(26):                                                    # and the tail, which curls
        t = q / 25; a = -0.6 + 5.4 * t; r = 190 - 90 * t; o = at(930, -400, -180) + at(math.cos(a) * r, math.sin(a) * r, 0); T = at(-math.sin(a), math.cos(a), 0); w.part = "tail"
        for j in range(5):
            e = (j - 2) * 0.5; d = W.unit(at(math.cos(a), math.sin(a), 0) * math.cos(e) + Z * math.sin(e) * 1.4)
            w.plate(hold(o + d * 40, 640, 1140), d, T, (30, 20, 29), W.BLUE if j == 2 and q % 3 == 0 else SNOW if j in (0, 4) else DOG)
    w.part = "collar"
    for q in range(16):
        s_ = 0.86; f_ = q / 16 * math.tau
        w.plate(hold(b.at(s_, f_, 28), 474, 1140), b.out(s_, f_), W.unit(b.path(0.88) - b.path(0.84)), (54, 20, 36), PLATFORM)


def station(w):
    for i in range(-22, 23):                                               # a round platform, swept where he sits
        for j in range(-22, 23):
            x, z = 50 * i, 50 * j; r = math.hypot(x, z); p = at(x, -816, z)
            if r > 790 or np.linalg.norm(p) > 1130:
                continue
            w.part = "floor"; edge = r > 725; swept = math.hypot(x - 480, z - 150) < 330
            w.plate(p + Y * (0 if swept else 9 * math.sin(i * 1.7) * math.cos(j * 1.3)), Y, X, (46, 26 if edge else 20, 46), W.BLUE if edge else PLATFORM if swept or (i * 7 + j * 3) % 5 == 0 else SNOW)
    for r, C in ((868, PLATFORM), (968, PLATFORM)):                        # the line going round, and nothing on it
        k = int(math.tau * r / 40)
        for q in range(k):
            a = q / k * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rail"
            y = -470
            w.plate(o * r + Y * y, Y, at(-math.sin(a), 0, math.cos(a)), (26, 26, 37), W.BLUE if q % 2 else C)
    for q in range(46):
        a = q / 46 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "sleeper"
        w.rod([o * (838 + 34 * i) + Y * -512 for i in range(6)], 42, 24, 34, SNOW, normal=Y)
    P = W.resample(np.array([at(-700, -790, -120), at(-700, 110, -120)]), 34); w.part = "post"       # a clock on a post
    w.rod([hold(p, 640, 1135) for p in P], 40, 40, 34, lambda i, *_: W.BLUE if i % 6 == 5 else PLATFORM)
    c = at(-760, 330, -60); f = W.unit(at(0.42, -0.10, 0.9)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f)
    for r in range(6):
        k = max(1, int(math.tau * r * 36 / 38))
        for q in range(k):
            t = q / k * math.tau; w.part = "clock"
            w.plate(hold(c + (s * math.cos(t) + u * math.sin(t)) * 36 * r, 560, 1140), f, W.unit(-s * math.sin(t) + u * math.cos(t)) if r else u, (32, 30 if r == 5 else 17, 34), PLATFORM if r == 5 else SNOW)
    for q in range(12):
        t = q / 12 * math.tau; w.part = "hour"
        w.plate(hold(c + (s * math.cos(t) + u * math.sin(t)) * 142 + f * 28, 560, 1140), f, s * math.cos(t) + u * math.sin(t), (14, 16, 28), W.BLUE)
    for t, L in ((math.pi / 2 + math.tau / 12, 5), (math.pi / 2 - math.tau * 2.92 / 12, 3)):       # five to three, seen from the front
        t = math.pi - t; w.part = "hand"
        for i in range(L):
            w.plate(hold(c + (s * math.cos(t) + u * math.sin(t)) * (10 + 26 * i) + f * 30, 560, 1140), f, s * math.cos(t) + u * math.sin(t), (20, 20, 25), DOG)


def build(w):
    dog(w)
    station(w)
    B.first(w, "eye", "lid", "nose", "mouth", "ear", "muzzle", "collar", "head", "toe", "leg", "thigh", "tail", "body", "hand", "hour", "clock", "post", "rail", "floor", "sleeper")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-560, 860, 820).tolist(), "target": at(60, 800, 130).tolist(), "fov": 80},
    "clock": {"pos": at(-300, 300, 1040).tolist(), "target": at(-740, 400, -60).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 520, -960).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Spruce", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Birch", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Swallow", "Space"))]
HIVES = []
