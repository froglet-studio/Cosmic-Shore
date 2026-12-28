"""Looking down on one nest among sixty million, with an icefish lying round it, and the core is the eggs.

Nobody knew that they were there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "icefishnest"
SEED = 1383
NAME = "They Were Only Looking for the Bottom"
DESCRIPTION = "There was a ship in the Weddell Sea, dragging a camera along behind it half a mile down, to see what the bottom was like. They saw a nest. It was a ring of small stones, with a fish sitting on it, a see-through one, with no colour in its blood. Then they saw another one. Somebody went to get a cup of tea, and came back, and it was still going on. They went on all night. They were as regular as a tea tray, a yard across, every one with a fish in it minding seventeen hundred eggs. It went on for a hundred and fifty miles. There are sixty million. The seals had known about it all along, that's why they always went there. Nobody had thought of asking what for."
SUBJECT = "The breeding colony of Jonah's icefish on the floor of the Weddell Sea, sixty million nests, one of them guarded by a fish."
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Crazing", "cytoplasm": ("Hatchery", "even"), "sky": "Whichnumber"}
ORIGIN = {
    "maker": "living icefish, and a sea bed where the water is a bit warmer",
    "today": "a fish with clear blood that stays with its eggs",
    "needs": "a floor made of nests as far as anybody has looked",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
EGG, STONE, FISH = W.TEAMS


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


def fish(w, c, r, a0, k, main):
    """Curled round its nest, nose to tail."""
    span = 4.2 if main else 3.6; P = np.array([c + at(math.cos(a0 + span * t), math.sin(a0 + span * t), 0) * r + Z * (40 * k + 20 * math.sin(3 * t) * k) for t in np.linspace(0, 1, 60)]); P = W.resample(P, 27 if main else 24); n = len(P); u = 1.0 if main else 0.40
    if main:
        W_ = [(0, 60), (0.06, 104), (0.16, 140), (0.30, 128), (0.65, 82), (1, 36)]; b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 34, 13, lambda t, f, i, q: ("fish", W.BLUE if i % 6 == 5 else FISH))
        f = W.unit(P[0] - P[3]); s = W.unit(np.cross(Z, f)); w.part = "snout"
        for i in range(6):                                                 # a nose like a crocodile's
            for j in (-1, 0, 1):
                w.plate(hold(P[0] + f * (12 + 24 * i) + s * j * (38 - 3 * i) + Z * 8, 474, 1130), W.unit(Z + s * 0.4 * j), f, (36 - 3 * i, 24, 23), W.BLUE if i == 5 else FISH)
        for m in (-1, 1):
            e = b.at(0.10, 0.75 * m, 14); w.part = "eye"
            for rr, z, C in ((0, 34, W.BLUE), (28, 24, EGG), (52, 6, EGG)):
                kk = max(1, int(math.tau * rr / 28))
                for q in range(kk):
                    t = q / kk * math.tau; w.plate(hold(e + (f * math.cos(t) + s * math.sin(t)) * rr + Z * z, 474, 1140), Z, f, (26, 24, 26), C)
            q0 = b.at(0.24, 1.35 * m, 8); g = W.unit(P[int(0.24 * n)] - P[int(0.24 * n) + 3]); o = np.cross(Z, g) * (1 if np.cross(Z, g) @ s * m > 0 else -1)
            for j in range(7):                                             # fins like two fans, for keeping them aired
                d = W.unit(o * (1 if o @ q0 > 0 else 0.55) + g * (0.6 - 0.24 * j) + Z * 0.15); w.part = "fin"; w.rod([hold(q0 + d * (10 + 25 * i), 474, 1125) for i in range(7)], 24, 13, 24, lambda i, *_: W.BLUE if i in (2, 5) else EGG, normal=Z)
        for i in range(int(0.36 * n), n - 2):
            q0 = b.at(i / (n - 1), 0, 6); w.part = "fin"; w.plate(hold(q0 + Z * 22, 474, 1130), np.cross(Z, W.unit(P[i + 1] - P[i])), Z, (22, 14, 44), W.BLUE if i % 3 == 0 else EGG)
        g = W.unit(P[-1] - P[-3]); e = np.cross(Z, g)
        for j in range(-3, 4):
            w.part = "fin"; w.rod([hold(P[-1] + W.unit(g + e * 0.22 * j) * (12 + 25 * i), 474, 1125) for i in range(5)], 24, 14, 24, lambda i, *_: W.BLUE if i == 4 else EGG, normal=Z)
    else:
        w.part = "small"; w.rod([hold(v, 480, 1120) for v in P], 58, 40, 24, lambda i, *_, L=len(P): W.BLUE if i % 4 == 3 else FISH, taper=lambda t: 0.75 + 0.5 * math.sin(math.pi * min(1, t * 1.6 + 0.12)) if t < 0.5 else 1.25 - 0.95 * (t - 0.5) * 2, normal=Z)
        for m in (-1, 1):
            i = 2; g = W.unit(P[0] - P[3]); w.part = "small eye"; w.plate(hold(P[i] + np.cross(Z, g) * 17 * m + Z * 34, 480, 1125), Z, g, (18, 20, 18), EGG)


def nest(w, c, r, main, ph):
    for h in range(3 if main else 1):                                      # a rim of small stones
        R = r + (34 * h if main else 0); k = int(math.tau * R / (52 if main else 44))
        for q in range(k):
            t = (q + 0.5 * (h % 2)) / k * math.tau; o = at(math.cos(t), math.sin(t), 0); w.part = "stone" if main else "rim"; p = c + o * R + Z * ((-40 + 18 * h) if main else 0)
            if 490 < np.linalg.norm(p) < 1115:
                w.plate(p, W.unit(Z + o * 0.5 * math.sin(3 * q)), W.unit(at(-math.sin(t), math.cos(t), 0) + o * 0.3 * math.sin(5 * q)), (40, 20, math.tau * R / k * 0.84), W.BLUE if q % 5 == 0 else STONE)
    if not main:
        for q in range(12):
            a = q * W.GOLDEN; rr = 17 * math.sqrt(q + 0.2); w.part = "egg"; p = c + at(rr * math.cos(a), rr * math.sin(a), -12)
            if 490 < np.linalg.norm(p) < 1115:
                w.plate(p, Z, X, (22, 26, 22), W.BLUE if q % 4 == 0 else EGG)


def colony(w):
    nest(w, at(0, 0, 0), 505, True, 0)
    fish(w, at(0, 0, 90), 655, 2.55, 1.0, True)
    q = 0
    for R, N in ((965, 17),):
        for i in range(N):
            a = i / N * math.tau + 0.13; z = 20; c = at(R * math.cos(a), R * math.sin(a), z); nest(w, c, 104, False, i); fish(w, c + Z * 20, 64, 1.9 * i, 0.5, False); q += 1
    for i in range(10):                                                    # and more of them, further down and further on
        a = i / 10 * math.tau + 0.4; c = at(790 * math.cos(a), 790 * math.sin(a), -620); nest(w, c, 96, False, i); fish(w, c + Z * 20, 60, 2.3 * i, 0.5, False)
    for ring_ in range(7):                                                 # mud
        r = 575 + 62 * ring_; k = int(math.tau * r / 100)
        for j in range(k):
            a = (j + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); p = o * r + Z * (-190 - 0.00012 * r * r); w.part = "mud"
            if np.linalg.norm(p) < 1112 and (j * 3 + ring_) % 4:
                w.plate(p, Z, at(-math.sin(a), math.cos(a), 0), (50, 14, 84), W.BLUE if (j + ring_) % 3 == 0 else STONE)


def build(w):
    colony(w)
    B.first(w, "eye", "snout", "fin", "fish", "small eye", "small", "egg", "stone", "rim", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 700, 880).tolist(), "target": at(-560, 440, 120).tolist(), "fov": 80},
    "others": {"pos": at(900, -560, 700).tolist(), "target": at(780, -440, -80).tolist(), "fov": 84},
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
