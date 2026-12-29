"""A long-horned orb weaver, with the core between its horns.

It is as big as a fingernail. The horns are three times as long as the rest of it, and nobody has ever found out what for.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hornweaver"
SEED = 1066
NAME = "Nobody Has Asked About the Horns"
DESCRIPTION = "In the middle of this web there is a small, bright spider with two enormous horns on its back. They go up and round and nearly meet, and the core is what is between them. It does not seem to be able to do anything with them. It gets on with its web. Fly up one horn and down the other, then out along a thread to the edge."
PARTS = {"nucleus": "Oneatatime", "membrane": "Stillgoinground", "cytoplasm": ("Cobweb", "even"), "sky": "Harpists"}
ORIGIN = {
    "maker": "a living long-horned spider and its web",
    "today": "everything that a creature has is there for a reason that can be found out",
    "needs": "something that is simply magnificent: a part that does nothing, that everybody asks about, and that a pilot can fly all the way round without finding out",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HORN, WEB, BACK = W.TEAMS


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


MID = at(0, -640, 60)                                                      # where the spider sits


def horns(w):
    for m in (-1, 1):
        keys = [(270 - m * a, r, z) for a, r, z in ((16, 640, 60), (40, 700, 40), (66, 740, 20), (92, 740, 10), (118, 720, 0), (142, 700, 0), (160, 700, 10), (171, 730, 20))]
        body(w, polar(keys), [(0, 118), (0.25, 84), (0.7, 52), (1, 16)], [(0, 118), (0.25, 84), (0.7, 52), (1, 16)], 44, 42,
             lambda s, f, i, q: ("band", W.BLUE) if i % 6 == 5 else ("horn", HORN), thick=8)


def spider(w):
    # the hard back: a bright shield with dark pits in it
    g = W.unit(Z + Y * 0.30)
    o = W.unit(Y - g * (Y @ g))
    s_ = np.cross(o, g)
    c = MID + g * 30
    w.part = "back"
    ball(w, c, (s_, o, g), (270, 140, 130), 200, (40, 30, 40), lambda q, d: BACK)
    for x, y in ((-170, 40), (-95, 66), (0, 76), (95, 66), (170, 40), (-120, -30), (-40, -20), (40, -20), (120, -30), (-60, -84), (60, -84)):
        z = 130 * math.sqrt(max(0.05, 1 - (x / 270) ** 2 - (y / 140) ** 2))
        w.part = "pit"
        w.ring(c + s_ * x + o * y + g * (z + 12), W.unit(g + s_ * x / 400 + o * y / 300), 22, 18, 24, 14, WEB, face="axis")
    h = c - o * 175 + g * 70
    w.part = "head"
    ball(w, h, (s_, o, g), (92, 74, 84), 60, (34, 18, 34), lambda q, d: W.BLUE if q % 6 == 0 else HORN)
    w.part = "eye"
    for x, y, r in ((-28, -20, 17), (28, -20, 17), (-24, 20, 13), (24, 20, 13), (-66, 4, 12), (66, 4, 12)):
        w.ring(h + s_ * x + o * y + g * 88, g, r, 12, 20, 14, BACK, face="axis")
    for m in (-1, 1):                                                      # eight thin legs out on to the threads
        for i in range(4):
            a = (-0.95, -0.35, 0.25, 0.85)[i]
            d = W.unit(s_ * m * math.cos(a) + o * math.sin(a))
            L = (430, 380, 330, 380)[i]
            P = (h + s_ * m * 70 + o * 20, h + d * L * 0.45 + g * 210, h + d * L * 0.85 + g * 120, h + d * L * 1.12 - g * 40)
            w.part = "leg"
            w.rod(W.resample(np.array([hold(p, 500, 1125) for p in B.bezier(P, 30)]), 40), 26, 26, 36, HORN, normal=g, taper=lambda t: 1.3 - 0.7 * t)


def web(w):
    """The wheel, in one plane just behind the horns, with a sag in it."""
    def p_(a, r):
        x, y = r * math.cos(a), r * math.sin(a)
        return at(x, y - 640 * max(0.0, 1 - r / 1500), -240 - 0.00006 * r * r)

    spokes = 34
    for i in range(spokes):
        a = (i + 0.5) / spokes * math.tau
        pts = [p_(a, r) for r in np.arange(150, 1700, 46)]
        pts = [p for p in pts if 560 < np.linalg.norm(p) < 1115]
        for u, v in zip(pts[:-1], pts[1:]):
            if np.linalg.norm(v - u) < 70:
                w.part = "spoke"
                w.plate((u + v) / 2, Z, W.unit(v - u), (13, 13, 41), W.BLUE)
    for j, r in enumerate(np.arange(230, 1680, 92)):
        for i in range(spokes):
            a0, a1 = (i + 0.5) / spokes * math.tau, (i + 1.5) / spokes * math.tau
            u, v = p_(a0, r + 92 * i / spokes), p_(a1, r + 92 * (i + 1) / spokes)
            L = np.linalg.norm(v - u)
            k = max(1, int(round(L / 62)))
            for q in range(k):
                t = (q + 0.5) / k
                p = u * (1 - t) + v * t - (u + v) / 2 * 0.10 * t * (1 - t)
                if 540 < np.linalg.norm(p) < 1120:
                    w.part = "thread"
                    w.plate(p, Z, W.unit(v - u), (20, 20, L / k * 0.84), WEB)


def build(w):
    horns(w)
    spider(w)
    web(w)
    B.first(w, "eye", "head", "pit", "back", "band", "horn", "leg", "spoke", "thread")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, -560, 900).tolist(), "target": at(0, -700, 60).tolist(), "fov": 104},
    "horns": {"pos": at(760, 420, 780).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
    "behind": {"pos": at(-560, 380, -920).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SpiderLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralGinger", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("HornWeaver", "Mass"), ("Midge", "Time"), ("Wasp", "Charge"), ("Butterfly", "Space"))]
HIVES = []
