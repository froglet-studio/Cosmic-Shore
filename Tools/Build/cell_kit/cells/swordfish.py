"""A swordfish that ran at a submarine and got its sword stuck, and the core is the submarine's window.

They were two thousand feet down at the time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swordfish"
SEED = 1356
NAME = "It Went for the Submarine"
DESCRIPTION = "There were three people in it, in a steel ball about as big as a cupboard, looking at the bottom of the sea out of a round window. They had only just got there. They saw it come out of the dark, quite fast, and it didn't turn. It hit them just beside the window. It'd put its whole sword into a crack between two plates, up to the face, and it couldn't get it out again, and the alarm was going, and so they went up, all of them together, which takes a good while. Nobody knew what it had thought they were. It was a very big fish. I'd like to tell you that they let it go. They had it for supper."
SUBJECT = "A swordfish that attacked the research submersible Alvin in 1967 and got its bill wedged in the hull."
PARTS = {"nucleus": "Pearldive", "membrane": "Nextplease", "cytoplasm": ("Wreck", "even"), "sky": "Silentrunning"}
ORIGIN = {
    "maker": "living swordfish, a long way down",
    "today": "a creature that charges at a light without asking what it is",
    "needs": "a dark place where the only light is somebody's window",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HULL, LAMP, FISH = W.TEAMS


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


def fish(w):
    """Bent like a bow, with its nose stuck in the paint."""
    P = curve([at(420, 560, 220), at(640, 420, 150), at(800, 130, 60), at(790, -230, 0), at(610, -560, -30), at(330, -800, -40)], 560, 1050, 27); n = len(P); W_ = [(0, 84), (0.12, 138), (0.34, 160), (0.62, 118), (0.88, 50), (1, 40)]
    b = B.Body(B.path(P), W_, W_, back=X); skin(w, b, n, 36, 15, lambda t, f, i, q: ("fish", W.BLUE if i % 7 == 6 or abs(f) > 2.7 else FISH))
    f = W.unit(P[0] - P[3]); s = np.cross(Z, f)
    S = curve([P[0] + f * 30, P[0] + at(-190, 74, 60), P[0] + at(-430, 60, 90), P[0] + at(-700, -110, -40)], 474, 1100, 25); L = len(S)
    for i, v in enumerate(S):                                              # a flat sword, wide in the hand and sharp on both sides
        t = i / L; g = W.unit(S[min(L - 1, i + 1)] - S[max(0, i - 1)]); e = np.cross(Z, g); h = 60 * (1 - t) ** 0.7 + 14; k = max(1, int(2 * h / 28))
        for j in range(k):
            w.part = "sword"; w.plate(hold(v + e * (-h + 2 * h * (j + 0.5) / k), 450, 1130), Z, g, (2 * h / k * 0.9, 30, 23), W.BLUE if i % 6 == 5 else FISH)
    for m in (-1, 1):
        c = b.at(0.09, m * 1.45, 6); w.part = "eye"
        for r, C in ((0, W.BLUE), (30, LAMP), (56, LAMP)):                  # an enormous eye, that it keeps warm
            k = max(1, int(math.tau * r / 30))
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(c + (f * math.cos(t) + s * math.sin(t)) * r + Z * m * (34 - 0.006 * r * r), 474, 1140), Z * m, f, (26, 24, 26), C)
        for j in range(4):
            q0 = b.at(0.25 + 0.03 * j, m * 2.1, 10); d = W.unit(at(0.2, -0.75, 0.75 * m)); w.part = "fin"
            w.rod([hold(q0 + d * (8 + 26 * i), 474, 1130) for i in range(7 - j)], 25, 15, 25, lambda i, *_: W.BLUE if i > 4 else FISH)
    for j in range(5):
        q0 = b.at(0.22 + 0.03 * j, 0, 8); d = W.unit(at(1, -0.10 - 0.16 * j, 0)); w.part = "fin"; L = [9, 8, 6, 4, 2][j]
        w.rod([hold(q0 + d * (8 + 25 * i) - Y * 1.4 * i * i, 474, 1130) for i in range(L)], 27, 15, 24, lambda i, *_, L=L: W.BLUE if i >= L - 2 else FISH)
    g = W.unit(P[-1] - P[-3]); e = np.cross(Z, g)
    for m in (-1, 1):
        for j in range(3):
            w.part = "tail"; w.rod([hold(P[-1] + g * (16 + 24 * j) + W.unit(g * (0.42 - 0.12 * j) + e * m) * (12 + 26 * i), 474, 1130) for i in range(10 - 2 * j)], 25, 16, 25, lambda i, *_: W.BLUE if i > 6 else FISH)


def ball_(w):
    """The steel ball, open on the side that they look out of."""
    for i in range(15):
        ph = math.pi * (0.27 + 0.70 * i / 14); r = 520 * math.sin(ph); z = 520 * math.cos(ph); k = max(5, int(math.tau * r / 74))
        for q in range(k):
            t = (q + 0.5 * (i % 2)) / k * math.tau; o = at(math.sin(ph) * math.cos(t), math.sin(ph) * math.sin(t), math.cos(ph)); w.part = "hull"
            if i > 3 and (q + 2 * i) % 6 == 0:                              # gaps, to come in by
                continue
            w.plate(o * 520, o, at(-math.sin(t), math.cos(t), 0), (66, 20, math.tau * r / k * 0.9), W.BLUE if (q * 3 + i) % 10 == 0 else HULL)
    for r, z, C in ((408, 372, LAMP), (446, 330, HULL)):                   # the window, with its bolts
        k = int(math.tau * r / 52)
        for q in range(k):
            t = q / k * math.tau; w.part = "window"; w.plate(hold(at(r * math.cos(t), r * math.sin(t), z), 446, 1130), Z, at(-math.sin(t), math.cos(t), 0), (33, 30, 46), W.BLUE if q % 4 == 0 else C)


def rest(w):
    for m in (-1, 1):                                                      # lamps on a rail, and what they light up
        c = at(-430 + 90 * m, 640, 330) if m > 0 else at(-640, 430, 330); w.part = "lamp"
        for i in range(4):
            r = 40 + 11 * i
            for q in range(9):
                t = q / 9 * math.tau; o = X * math.cos(t) + Y * math.sin(t); w.plate(hold(c + o * r + Z * 22 * i, 474, 1130), W.unit(o - Z * 0.4), Z, (math.tau * r / 9 * 0.88, 16, 21), W.BLUE if i == 0 else LAMP)
        for q in range(7):
            o = X * math.cos(q * 0.9) + Y * math.sin(q * 0.9); w.part = "beam"
            w.rod([hold(c + o * (24 + 11 * i) + Z * (130 + 34 * i) + at(-20 * i, -26 * i, 0), 474, 1120) for i in range(12)], 14, 14, 30, lambda i, *_: LAMP if i % 3 else W.BLUE)
    for i in range(9):                                                     # a tail to it, with a propeller
        r = 330 - 32 * i; k = max(6, int(math.tau * r / 70))
        for q in range(k):
            t = q / k * math.tau; o = X * math.cos(t) + Y * math.sin(t); w.part = "stern"; p = o * r * 0.9 + Z * (-560 - 56 * i)
            if 480 < np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(o - Z * 0.5), Z, (math.tau * r * 0.9 / k * 0.88, 18, 48), W.BLUE if i == 4 else HULL)
    for q in range(3):
        t = q / 3 * math.tau + 0.4; o = X * math.cos(t) + Y * math.sin(t); w.part = "screw"
        w.rod([hold(o * (40 + 28 * i) - Z * 1040, 474, 1125) for i in range(9)], 62, 18, 27, lambda i, *_: W.BLUE if i == 8 else HULL, normal=W.unit(Z + np.cross(Z, o) * 0.6))
    for m in (-1, 1):                                                      # claws at the front, for picking up mud
        A = W.resample(np.array([at(-190 * m - 60, -530, 260), at(-330 * m - 60, -700, 460), at(-210 * m - 60, -720, 680)]), 27); w.part = "arm"
        w.rod([hold(v, 474, 1130) for v in A], 42, 38, 26, lambda i, *_: W.BLUE if i % 6 == 5 else HULL)
        for s_ in (-1, 1):
            w.rod([hold(A[-1] + at(s_ * (22 + 13 * i - 2.4 * i * i), 0, 26 + 23 * i), 474, 1130) for i in range(5)], 24, 24, 23, HULL)
    for i in range(-12, 13):
        for j in range(-12, 13):
            p = at(80 * i, -960 - 16 * math.sin(0.7 * i) * math.cos(0.6 * j), 80 * j); w.part = "mud"
            if np.linalg.norm(p) < 1122:
                w.plate(p, Y, X, (68, 14, 68), W.BLUE if (i * 3 + j * 7) % 8 == 0 else LAMP)


def build(w):
    fish(w)
    ball_(w)
    rest(w)
    B.first(w, "eye", "sword", "fin", "tail", "fish", "window", "lamp", "beam", "arm", "screw", "hull", "stern", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "stuck": {"pos": at(520, 860, 820).tolist(), "target": at(330, 560, 240).tolist(), "fov": 80},
    "fish": {"pos": at(1000, -200, 560).tolist(), "target": at(720, -60, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Isopod", "Mass"), ("Minnow", "Time"), ("Krill", "Charge"), ("Squid", "Space"))]
HIVES = []
