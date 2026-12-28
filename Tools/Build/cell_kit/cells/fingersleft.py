"""The skin between your fingers when you were very small, and why it is not there now.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fingersleft"
SEED = 2735
NAME = "There Was a Paddle and They Let Go of the Bits in Between"
DESCRIPTION = "You did not grow fingers. You had a paddle, and then somebody drew four lines on it, and everybody who was standing on a line was asked if they would mind. They did not burst or make a mess. They packed. They folded up their own rope and cut it into lengths, and put it all in small bags, and left the bags out for the ones next door, and there were your fingers. A duck asks them not to. It happened to the end of your tail as well, on about a Thursday."
SUBJECT = "An embryo's hand, fingers forming from a paddle as the cells of the webs between them die by apoptosis, and a duck's webbed foot."
ORIGIN = {
    "maker": "somebody with a pencil, and four lines",
    "today": "about the seventh week, on a Thursday",
    "needs": "the ones on the lines not to mind",
}
HAND, DUCK, BAG = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


WRIST = np.array([0.0, -760.0, 120.0])


def skin(w, pts, r, colour, step, taper):
    """A finger with a thin skin."""
    p = W.resample(pts, step)
    n = len(p) - 1
    for k, (a, b) in enumerate(zip(p, p[1:])):
        w.ring((a + b) / 2, W.unit(b - a), r * taper((k + 0.5) / n), float(np.linalg.norm(b - a)) * 0.92, 5, 19, W.BLUE if k % 5 == 4 else colour, fill=0.93)


def finger(k):
    """From the knuckle to the tip, for each of the five: it goes round behind the core and stands up over it."""
    a = (-1.42, -0.72, 0.0, 0.70, 1.34)[k]
    long = (0.74, 0.98, 1.06, 1.0, 0.84)[k]
    pts = []
    for i in range(9):
        t = i / 8 * long
        e = -0.62 + 1.95 * t                                                 # how far up the ball it has gone
        r = 745 + 70 * math.sin(math.pi * t)
        side = a * (0.72 + 0.32 * t)
        pts.append(np.array([math.sin(side) * math.cos(e) * r * 1.02, math.sin(e) * r + 30, math.cos(side) * math.cos(e) * r + 60 - 90 * t]))
    return pts


def at(pts, t):
    x = max(0, min(0.9999, t)) * (len(pts) - 1)
    i = int(x)
    return pts[i] + (pts[i + 1] - pts[i]) * (x - i)


def hand(w):
    all5 = [finger(k) for k in range(5)]
    for k, pts in enumerate(all5):
        skin(w, pts, 84, HAND, 42, lambda t: 1.0 - 0.18 * t + 0.10 * math.cos(math.tau * 3 * t))
        tip = pts[-1]
        out = W.unit(tip - pts[-2])
        T.ball(w, tip + out * 10, 60, out, lambda o: HAND if o @ out < 0.55 else W.BLUE, 30, 12)
    for k in range(4):                                                       # in between: what was a paddle, and is being cleared
        p0, p1 = all5[k], all5[k + 1]
        for i in range(21):
            t = 0.02 + 0.92 * i / 20
            a, b = at(p0, t), at(p1, t)
            wide = np.linalg.norm(b - a)
            d = W.unit(b - a)
            up = W.unit(at(p0, t + 0.04) + at(p1, t + 0.04) - a - b)
            n = W.unit(np.cross(d, up))
            m = int((wide - 190) / 42)
            for j in range(max(0, m)):
                s = (j + 0.5) / m
                p = a + d * (95 + (wide - 190) * s)
                mid = 1 - abs(2 * s - 1)
                gone = t * 1.25 + 0.42 * mid + 0.16 * math.sin(7.7 * i + 3.1 * j) - (0.10, 0.02, 0.06, 0.0)[k]
                if not fits(p, 450, 1130):
                    continue
                if gone < 0.50:
                    w.part = "web"
                    w.plate(p, n, up, (39, 7, 42), HAND if (i + j) % 3 else W.BLUE)
                elif (i * 3 + j * 5) % 4 == 0 and t < 0.86:                  # packed, in small bags, and left out for next door
                    for q in W.fibonacci(9):
                        w.part = "bag"
                        w.plate(p + q * 17, q, W.tangent_pair(q)[0], (17, 20, 17), BAG)
                elif (i + j) % 5 == 0 and mid > 0.7:
                    w.part = "line"
                    w.plate(p, n, up, (8, 8, 28), W.BLUE)


def palm(w):
    """The palm, and a wrist going down to where the rest of it is."""
    for m in range(8):
        e = -0.72 - 0.085 * m
        r = 760
        half = 1.30 - 0.12 * m
        n = int(2 * half * math.cos(e) * r * 1.02 / 58)
        for i in range(n):
            a = -half + 2 * half * (i + 0.5) / n
            p = np.array([math.sin(a) * math.cos(e) * r * 1.02, math.sin(e) * r + 30, math.cos(a) * math.cos(e) * r + 60])
            q = W.unit(p)
            if fits(p, 450, 1130):
                w.part = "palm"
                w.plate(p, q, W.unit(np.cross(q, np.cross(UP, q))), (54, 5, 52), HAND if (i + m) % 4 else W.BLUE)
    T.limb(w, [np.array([0, -640.0, 200]), np.array([0, -960.0, 330])], 128, W.BLUE, 48)


def duck(w):
    """A duck, who asked them not to."""
    c = np.array([640.0, -520.0, -520.0])
    f = W.unit([-0.85, 0, -0.5])
    s = np.cross(UP, f)
    for q in W.fibonacci(96):
        p = c + UP * 120 + f * q[2] * 150 + UP * q[1] * 84 + s * q[0] * 88
        w.part = "duck"
        w.plate(p, W.unit(f * q[2] / 150 + UP * q[1] / 84 + s * q[0] / 88), f, (32, 30, 38), DUCK)
    T.limb(w, [c + UP * 160 + f * 104, c + UP * 262 + f * 138], 38, DUCK, 27)
    T.ball(w, c + UP * 306 + f * 150, 54, UP, lambda o: DUCK, 25, 11)
    for i in range(3):
        w.part = "bill"
        w.plate(c + UP * 292 + f * (216 + 26 * i), UP, f, (50 + 6 * i, 14, 25), BAG)
    for e in (-1, 1):
        w.part = "eye"
        w.plate(c + UP * 322 + f * 176 + s * 50 * e, W.unit(s * e + f * 0.3), UP, (15, 14, 15), W.BLUE)
        for i in range(5):
            w.part = "wing"
            w.plate(c + UP * (146 - 9 * i) - f * (4 + 30 * i) + s * 101 * e, s * e, W.unit(-f - UP * 0.25), (74 - 9 * i, 12, 27), W.BLUE if i % 2 else DUCK)
        foot = c - UP * 20 + s * 44 * e + f * 14
        T.limb(w, [c + UP * 44 + s * 40 * e, foot], 13, BAG, 24)
        for t in (-1, 0, 1):                                                 # three toes, and all of the bits in between
            d = W.unit(f + s * 0.52 * t)
            for i in range(4):
                w.part = "toe"
                w.plate(foot - UP * 8 + d * (26 + 29 * i), UP, d, (14, 20, 27), BAG)
        for t in (-0.5, 0.5):
            d = W.unit(f + s * 0.52 * t)
            for i in range(1, 4):
                w.part = "toe"
                w.plate(foot - UP * 8 + d * (26 + 29 * i), UP, d, (max(6, 15.5 * i - 12), 12, 26), W.BLUE)


def pond(w):
    """What it asked them for."""
    c = np.array([600.0, -575.0, -500.0])
    for m in range(6):
        r = 60 + 62 * m
        n = int(math.tau * r / 60)
        for i in range(n):
            f = math.tau * (i + 0.5 * (m % 2)) / n
            p = c + np.array([math.cos(f) * r, 0, math.sin(f) * r])
            if fits(p, 470, 1125):
                w.part = "pond"
                w.plate(p, UP, [math.cos(f), 0, math.sin(f)], (math.tau * r / n - 6, 27, 40 if m % 2 else 50), DUCK if m == 3 else BAG if m in (2, 5) else W.BLUE)


def tail(w):
    """And the end of your tail, as well."""
    for i in range(17):
        t = i / 16
        f = 4.4 * t
        c = np.array([-690 + 170 * (1 - 0.8 * t) * math.cos(f), -330 + 170 * (1 - 0.8 * t) * math.sin(f), -500.0])
        r = 44 * (1 - 0.72 * t)
        if t > 0.72:
            for q in W.fibonacci(9):
                w.part = "bag"
                w.plate(c + q * 16, q, W.tangent_pair(q)[0], (15, 12, 15), BAG)
            continue
        d = W.unit([-math.sin(f), math.cos(f), 0])
        u, v = W.tangent_pair(d)
        for e in range(8):
            g = math.tau * e / 8
            w.part = "tail"
            w.plate(c + (u * math.cos(g) + v * math.sin(g)) * r, u * math.cos(g) + v * math.sin(g), d, (r * 0.70, 12, 30), HAND if i % 3 else W.BLUE)


def build(w):
    duck(w)
    tail(w)
    pond(w)
    hand(w)
    palm(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bill", "eye", "toe", "duck", "wing", "tail", "pond", "bag", "web", "line", "palm")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 160, -1120], [0, 20, 0], 112),
    "web": eye([-330, 420, -560], [160, 60, 640], 108),
    "duck": eye([330, -300, -1040], [640, -350, -520], 92),
    "above": eye([240, 1040, -330], [0, 100, 200], 104),
}
PARTS = {"nucleus": "Itisdeceptivelyspacious", "membrane": "Hospital", "cytoplasm": ("Bubbles", "layers"), "sky": "Tipis"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 3), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
