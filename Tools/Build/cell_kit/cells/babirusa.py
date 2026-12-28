"""A babirusa's face, with the core on the bridge of its nose and its own tusks grown round it.

Two of the four came up the wrong way, went through the roof, and kept going.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "babirusa"
SEED = 1151
NAME = "They Were Meant to Go Down"
DESCRIPTION = "A pig has four tusks. Two grow up, and two grow down. In this pig the two that should have gone down have turned round and gone up as well, through the top of its nose, and then over, towards its own forehead. Nobody knows what they are for. They break if it fights with them. It does not discuss it, and it is in every other way a sensible animal that likes mud. The core has got in behind the bars. Go in over the snout, between the tusks, round behind the core, and out past an ear."
PARTS = {"nucleus": "Theysaidwhen", "membrane": "Iceage", "cytoplasm": ("Drop", "clumps"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a living babirusa in a wallow on an island",
    "today": "a tooth grows in a mouth",
    "needs": "a creature whose teeth go their own way, up through its nose and round again",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MUD, HIDE, TUSK = W.TEAMS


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


C0 = at(0, 60, -330)
RAD = (800, 760, 420)


def face(d):
    return C0 + d * at(*RAD), W.unit(d / at(*RAD))


def head(w):
    rows = 24
    for j in range(rows):
        th = (j + 0.5) / rows * math.pi
        n = max(5, int(math.tau * math.sin(th) * 700 / 76))
        for i in range(n):
            ph = (i + 0.5 * (j % 2)) / n * math.tau
            d = at(math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            p, o = face(d)
            if d[2] < -0.25 or np.linalg.norm(p) < 520:
                continue
            q = face(at(math.sin(th + 0.03) * math.cos(ph), math.cos(th + 0.03), math.sin(th + 0.03) * math.sin(ph)))[0]
            g = W.unit(q - p)
            wide = math.tau * math.sin(th) * (RAD[0] * abs(math.sin(ph)) + RAD[2] * abs(math.cos(ph))) / n
            w.part = "hide"
            w.plate(hold(p, 480, 1120), o, g, (wide * 0.86, 20, math.pi / rows * 700 * 0.84), W.BLUE if (j % 4 == 2 and 4 < j < 20) else HIDE)
    P = [at(0, -470, 80), at(0, -560, 320), at(0, -600, 520), at(0, -590, 660)]
    b = B.Body(B.path(curve(P, 540, 900)), [(0, 330), (0.5, 230), (0.85, 175), (1, 205)], [(0, 200), (0.5, 170), (0.85, 145), (1, 165)], back=Y)
    skin(w, b, 15, 54, 20, lambda s, f, i, q: ("snout", W.BLUE if i % 3 == 2 else HIDE))
    e = b.path(1); F = W.unit(at(0, 0.10, 1)); V = W.unit(Y - F * (Y @ F))
    for q, d in enumerate(W.fibonacci(160)):                               # the end of it, flat, with two holes in
        if d[2] < 0:
            continue
        u, v = d[0] / (1 + d[2]) * 1.0, d[1] / (1 + d[2]) * 1.0
        if any(math.hypot(u - m * 0.42, (v - 0.05) * 0.8) < 0.20 for m in (-1, 1)):
            continue
        w.part = "disc"
        w.plate(hold(e + F * 30 + X * u * 205 + V * v * 165, 480, 1138), F, V, (34, 24, 34), W.BLUE if math.hypot(u, v) > 0.86 else HIDE)
    for m in (-1, 1):
        for k in range(9):
            a = k / 9 * math.tau
            w.part = "nostril"
            w.plate(hold(e + F * 42 + X * (m * 86 + 44 * math.cos(a)) + V * (8 + 52 * math.sin(a)), 480, 1138), F, W.unit(X * -math.sin(a) + V * math.cos(a)), (22, 30, 30), TUSK)
        c = at(m * 590, 270, 250); o = W.unit(at(m * 0.40, 0.16, 0.90))
        w.part = "brow"
        ball(w, c - o * 90, (np.cross(Y, o), Y, o), (150, 150, 100), 90, (46, 20, 46), lambda q, d: W.BLUE if q % 6 == 0 else HIDE)
        for r, dom, up in ((124, W.BLUE, 24), (84, TUSK, 46)):
            for k in range(10):
                a = k / 10 * math.tau; t1 = W.unit(np.cross(Y, o)); t2 = np.cross(o, t1)
                w.part = "eye"
                w.plate(hold(c + o * up + (t1 * math.cos(a) + t2 * math.sin(a)) * r * 0.8, 480, 1138), o, W.unit(t2 * math.cos(a) - t1 * math.sin(a)), (30, 26, r * 0.46), dom)
        w.plate(hold(c + o * 58, 480, 1138), o, Y, (76, 30, 76), TUSK)
        w.plate(hold(c + o * 82 + Y * 12, 480, 1138), o, Y, (30, 18, 30), W.BLUE)
        r = at(m * 600, 500, -60); g = W.unit(at(m * 0.90, 0.42, 0.10)); u = W.unit(Z - g * (Z @ g)); s_ = np.cross(g, u)
        for j in range(6):                                                 # small ears, for a pig
            wd = (170, 220, 214, 176, 120, 54)[j]
            for v in (-1, 0, 1):
                w.part = "ear"
                w.plate(hold(r + g * (10 + 42 * j) + s_ * v * wd / 3 + u * (20 + abs(v) * 16), 480, 1136), W.unit(u - s_ * v * 0.4), g, (wd / 3 * 0.9, 24, 38), W.BLUE if v == 0 else HIDE)


def tusks(w):
    for m in (-1, 1):
        for P, r in (([at(m * 130, -430, 450), at(m * 250, -250, 540), at(m * 345, 60, 540), at(m * 350, 370, 450), at(m * 270, 640, 270), at(m * 150, 770, 40), at(m * 100, 690, -110)], 54), ([at(m * 200, -640, 480), at(m * 420, -600, 540), at(m * 600, -400, 520), at(m * 680, -120, 420), at(m * 650, 0, 340)], 50)):
            R = curve(P, 520, 1080, 38)
            k = [(0, r * 1.15), (0.3, r), (0.75, r * 0.62), (1, r * 0.22)]
            b = B.Body(B.path(R), k, k, back=X * m)
            skin(w, b, len(R), 34, 20, lambda s, f, i, q: ("tusk", W.BLUE if i % 9 == 8 else TUSK))
            g = W.unit(R[1] - R[0]); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
            for i in range(12):                                            # where it comes out
                a = i / 12 * math.tau; d = u * math.cos(a) + v * math.sin(a)
                w.part = "socket"
                w.plate(hold(R[0] + d * (r * 1.15 + 34), 480, 1130), d, np.cross(g, d), (44, 26, 44), W.BLUE if i % 2 else HIDE)


def wallow(w):
    n = 420
    for i in range(n):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / n)
        x, z = r * math.cos(a), r * math.sin(a)
        rr = math.hypot(x, z - 420)
        y = -835 + 26 * math.cos(rr * 0.045) * math.exp(-rr / 700)
        if x * x + y * y + z * z > 1125 ** 2:
            continue
        d = W.unit(at(x, 0, z - 420) + X * 1e-3)
        w.part = "mud"
        w.plate(at(x, y, z), W.unit(Y + d * 0.5 * math.sin(rr * 0.045)), d, (74, 18, 62), W.BLUE if math.cos(rr * 0.045) > 0.86 else MUD)
    for i in range(34):                                                    # splashes on the face, dried on
        d = W.fibonacci(130)[i * 3 % 130]
        d = W.unit(at(d[0], -abs(d[1]) * 0.8, abs(d[2]) + 0.1)); p, o = face(d)
        if np.linalg.norm(p) > 540:
            w.part = "splash"
            w.plate(hold(p + o * 30, 480, 1130), o, W.unit(np.cross(o, X)), (66, 22, 66), MUD)
    for m in (-1, 1):                                                      # rattan, both sides
        for k in range(4):
            x, z = m * (800 + 40 * (k % 2)), -480 + 270 * k
            R = curve([at(x, -700, z), at(x * 1.04, -300, z), at(x * 0.98, 160, z * 0.96), at(x * 0.80, 560, z * 0.9)], 700, 1090)
            w.part = "cane"
            w.rod(R, 36, 32, 40, lambda i, *_: W.BLUE if i % 4 == 3 else MUD, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
            for i in range(6, len(R), 4):
                for e in (-1, 1):
                    g = W.unit(at(0.3 * e, 0.45, e))
                    w.part = "frond"
                    w.rod([hold(R[i] + g * (34 + 40 * j) - Y * 5 * j * j, 480, 1134) for j in range(4)], 34, 14, 38, MUD, normal=X, taper=lambda t: 1.2 - 0.8 * t)


def build(w):
    tusks(w)
    head(w)
    wallow(w)
    B.first(w, "eye", "tusk", "nostril", "disc", "socket", "ear", "snout", "brow", "splash", "hide", "cane", "frond", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "tusks": {"pos": at(880, 260, 760).tolist(), "target": at(0, 60, 160).tolist(), "fov": 108},
    "above": {"pos": at(-380, 1020, 420).tolist(), "target": at(0, 60, 120).tolist(), "fov": 112},
    "behind": {"pos": at(420, 360, -1040).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "ElephantEar", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "StiltPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralGinger", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Maidenhair", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Warthog", "Mass"), ("Butterfly", "Charge"), ("Beetle", "Time"), ("Macaw", "Space"))]
HIVES = []
