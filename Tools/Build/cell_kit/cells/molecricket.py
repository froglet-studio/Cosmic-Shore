"""A mole cricket under the burrow it sings in, which is two trumpets on one bulb, and the core for the song.

It digs it again every evening, and tries it, and digs a bit more.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "molecricket"
SEED = 1109
NAME = "You Can Hear It from the Road"
DESCRIPTION = "It is as long as your thumb, and it can be heard half a mile off, because of what it has dug. There are two trumpets, side by side, both the right shape, and they meet in a round room underground where the singing is done. It tries a note, and goes and shaves a little off the wall, and tries it again. The core is the note. Fly in at one trumpet and out of the other, and then go down and have a look at those hands."
PARTS = {"nucleus": "Marchingband", "membrane": "Upperiscope", "cytoplasm": ("Glowflies", "streams"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "a living mole cricket in a wet field on a warm night",
    "today": "a creature is as loud as it is big",
    "needs": "a creature that digs the room it sings in, and is as loud as the room",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CRICKET, EARTH, NOTE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b



def horn(m):
    """Where one trumpet goes, how wide it is all along, and which way its mouth looks."""
    P = B.bezier([at(250 * m, 400, 60), at(420 * m, 560, 70), at(500 * m, 640, 210), at(560 * m, 640, 500)], 60)
    R = W.resample(P, 40)
    return R, lambda t: 120 + 40 * t + 200 * t ** 3.2


def burrow(w):
    for q, d in enumerate(W.fibonacci(560)):                               # the round room, with the front off
        if d @ Z > 0.45 or any(W.unit(at(250 * m, 400, 60)) @ d > 0.955 for m in (-1, 1)):
            continue
        w.part = "room"
        w.plate(d * 540, d, W.unit(Y - d * (Y @ d) + X * 1e-3), (62, 11, 62), W.BLUE if q % 8 == 0 else EARTH)
    for m in (-1, 1):
        R, wide = horn(m)
        n = len(R)
        for i in range(n):
            t = i / (n - 1)
            g = W.unit(R[min(n - 1, i + 1)] - R[max(0, i - 1)])
            u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
            r = wide(t)
            k = max(10, int(math.tau * r / 46))
            for q in range(k):
                a = (q + 0.5) / k * math.tau
                o = u * math.cos(a) + v * math.sin(a)
                p = R[i] + o * r
                if not 474 < np.linalg.norm(p) < 1135:
                    continue
                rim = i == n - 1
                w.part = "lip" if rim else "trumpet"
                w.plate(p, W.unit(o - g * 0.9 * t ** 2), g, (math.tau * r / k * 0.88, 11, 39), CRICKET if rim else W.BLUE if i % 4 == 2 else EARTH)
        g = W.unit(R[-1] - R[-3]); u = W.unit(np.cross(g, Z)); v = np.cross(g, u)
        for j in range(3):                                                 # what comes out
            c = R[-1] - g * (30 + 95 * (2 - j))
            w.part = "note"
            rr = wide(1 - (30 + 95 * (2 - j)) / 480) * 0.62
            w.ring(hold(c, 480, 1100), g, rr, 34, 34, max(8, int(math.tau * rr / 40)), NOTE)
        for q in range(26):                                                # and the grass round the hole
            a = q / 26 * math.tau
            o = u * math.cos(a) + v * math.sin(a)
            r0 = R[-1] + o * (wide(1) + 30)
            d = W.unit(o * 0.8 + g * 0.5 + Y * 0.35)
            w.part = "grass"
            w.rod([hold(r0 + d * s, 480, 1138) for s in (0, 36, 72, 108)], 20, 13, 34, CRICKET, normal=g, taper=lambda t: 1.2 - 0.8 * t)


LINE = polar([(204, 800, 60), (222, 790, 150), (242, 780, 220), (264, 780, 260), (284, 790, 280), (300, 800, 290)])


def cricket(w):
    b = body(w, LINE, [(0, 34), (0.12, 92), (0.4, 126), (0.6, 112), (0.66, 150), (0.9, 156), (1, 112)], [(0, 34), (0.12, 92), (0.4, 122), (0.6, 108), (0.66, 142), (0.9, 146), (1, 104)], 30, 42,
             lambda s, f, i, q: ("back", W.BLUE) if i % 3 == 0 and s < 0.62 else ("collar", W.BLUE if (i * 3 + q) % 11 == 0 else CRICKET) if s > 0.63 else ("back", CRICKET), thick=20)
    g = W.unit(b.path(0.99) - b.path(0.95))
    e = b.path(1.0)
    o = W.unit(-e); o = W.unit(o - g * (o @ g)); s_ = np.cross(g, o)
    if s_ @ Z < 0:
        s_ = -s_
    h = e + g * 90
    w.part = "head"
    ball(w, h, (s_, o, g), (112, 104, 112), 110, (37, 20, 37), lambda q, d: W.BLUE if q % 9 == 0 else CRICKET)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, h + s_ * m * 88 + o * 52 + g * 34, (s_, o, g), (38, 38, 38), 26, (23, 17, 23), lambda q, d: W.BLUE if d[0] * m > 0.65 else NOTE)
        P = [h + g * 100 + s_ * m * 40, h + g * 200 + s_ * m * 110 + o * 60, h + g * 300 + s_ * m * 120 + o * 190, h + g * 330 + s_ * m * 60 + o * 330]
        w.part = "feeler"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 30)]), 38), 20, 18, 34, NOTE, normal=Z, taper=lambda t: 1.2 - 0.6 * t)
        # the hands
        c = b.path(0.86) + s_ * m * 130 - o * 30
        el = c + s_ * m * 120 + g * 130 - o * 40
        hd = el + g * 150 + s_ * m * 10 + o * 20
        for (p0, p1, r0, r1) in ((c, el, 70, 84), (el, hd, 96, 118)):
            R = W.resample(np.array([hold(p0 + (p1 - p0) * t, 480, 1110) for t in np.linspace(0, 1, 12)]), 38)
            bb = B.Body(B.path(R), [(0, r0), (1, r1)], [(0, r0 * 0.8), (1, r1 * 0.55)], back=o)
            skin(w, bb, max(4, len(R)), 34, 30, lambda s, f, i, q: ("arm", W.BLUE if i % 3 == 2 else NOTE))
        for j in range(4):                                                 # four diggers on each, like a garden fork
            d = W.unit(g + s_ * (j - 1.5) * 0.36 + o * 0.12)
            w.part = "digger"
            w.rod([hold(hd + s_ * (j - 1.5) * 50 + d * q, 480, 1138) for q in (34, 72, 110, 148)], 44, 32, 37, NOTE, normal=o, taper=lambda t: 1.15 - 0.75 * t)
        for f, back in ((0.70, 60), (0.52, -160)):
            c, z, o1, s1 = b.frame(f)
            P = [c + s_ * m * 110, c + s_ * m * 250 + o * 60, c + s_ * m * 290 + g * back * 0.6 - o * 60, c + s_ * m * 270 + g * back * 1.6 - o * 110]
            R = W.resample(np.array([hold(p, 480, 1115) for p in B.bezier(P, 30)]), 38)
            bb = B.Body(B.path(R), [(0, 52 if back < 0 else 40), (1, 20)], None)
            skin(w, bb, max(5, len(R)), 30, 26, lambda s, f, i, q: ("leg", W.BLUE if i % 4 == 1 else NOTE))
        for j in range(9):                                                 # two short wings, and a file on one of them
            c = b.path(0.60 - 0.028 * j)
            for q in range(3):
                w.part = "wing"
                w.plate(hold(c + o * (134 + 6 * j) + s_ * m * (26 + 40 * q), 480, 1130), W.unit(o + s_ * m * 0.3 * q), g, (36, 18, 33), W.BLUE if j % 2 else NOTE)
        P = [b.path(0.02) + s_ * m * 20, b.path(0.0) - g * 90 + s_ * m * 60, b.path(0.0) - g * 150 + s_ * m * 120 + o * 120]
        w.part = "tail"
        w.rod(W.resample(np.array([hold(p, 480, 1130) for p in B.bezier(P, 20)]), 36), 22, 20, 32, NOTE, normal=Z, taper=lambda t: 1.2 - 0.7 * t)


def build(w):
    burrow(w)
    cricket(w)
    B.first(w, "eye", "feeler", "digger", "head", "arm", "wing", "leg", "tail", "note", "lip", "trumpet", "grass", "collar", "back", "room")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "hands": {"pos": at(880, -420, 900).tolist(), "target": at(380, -640, 260).tolist(), "fov": 105},
    "trumpet": {"pos": at(860, 820, 880).tolist(), "target": at(180, 280, 60).tolist(), "fov": 105},
    "side": {"pos": at(-1040, 60, 560).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "RootCurtain", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("MoleCricket", "Mass"), ("Moth", "Time"), ("Nightjar", "Space"), ("Beetle", "Charge"))]
HIVES = []
