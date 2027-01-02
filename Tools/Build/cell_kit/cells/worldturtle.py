"""One turtle so large that the core floats inside its shell, with a garden on its back and its young swimming over it.

Each scute of the shell is laid as rings of growth round a raised middle, as a real one grows. Four scutes a side have
lost their middles: those are the wells a pilot drops through, into the hall between the shell and the core.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W
from lineup import surface

KEY = "worldturtle"
SEED = 41
NAME = "World Turtle"
DESCRIPTION = "A turtle carries the core inside its shell and a garden on its back. Drop through a well in the shell, circle the hidden hall below, and come out past its neck."
PARTS = {"nucleus": "Upholder", "membrane": "Scrollwork", "cytoplasm": ("Afterrain", "layers"), "sky": "Mermaids"}
ORIGIN = {
    "maker": "one living giant that grew its shell round the core and has carried it ever since",
    "today": "giants circle outside a cell (ShapeshifterColony) and their bodies are mass; plants root only on what stands still",
    "needs": "a giant that wears the core as its heart, and a plant that can root on a body that moves",
}
UP = W.unit(np.array([0.30, 0.90, 0.32]))
_a, _b = W.tangent_pair(UP)
FWD = W.unit(_a * 0.55 + _b * 0.84)
SIDE = np.cross(FWD, UP)
A, L, H = 700.0, 775.0, 668.0
BACK = [(0, y) for y in (-0.70, -0.35, 0.0, 0.35, 0.70)] + [(m * 0.47, y) for m in (-1, 1) for y in (-0.56, -0.19, 0.19, 0.56)]
RIM = [(0.90 * math.cos(a), 0.90 * math.sin(a)) for a in (np.arange(18) + 0.5) * math.tau / 18]
BELLY = [(m * 0.36, y) for m in (-1, 1) for y in (-0.72, -0.25, 0.25, 0.72)]


def p(x, y, z):
    return SIDE * x + FWD * y + UP * z


def shell(u, v, lift=0.0):
    """(u, v) in the unit disc, laid over the dome; `lift` stands out from it."""
    q = math.hypot(u, v)
    th = q * 1.50
    s, c = (math.sin(th) / q if q > 1e-6 else 1.5), math.cos(th)
    x, y, z = u * s, v * s, c
    n = W.unit(p(x / A, y / L, z / H))
    return p(x * A, y * L, z * H - 46) + n * lift, n


def belly(u, v, lift=0.0):
    q2 = u * u + v * v
    c = p(u * 560, v * 640, -505 + 92 * q2)
    n = W.unit(p(-u * 0.32, -v * 0.28, -1.0))
    return c + n * lift, n


def outline(k, centres, edge, rays=72):
    """How far scute k reaches from its middle each way: to the nearest neighbour's border or the edge of the shell."""
    c = np.array(centres[k])
    others = np.array([q for i, q in enumerate(centres) if i != k])
    out = []
    for a in np.arange(rays) * math.tau / rays:
        o = np.array([math.cos(a), math.sin(a)])
        t = 2.0
        for q in others:                                         # where the ray crosses the border with q
            d = q - c
            s = o @ d
            if s > 1e-6:
                t = min(t, (d @ d) / (2 * s))
        b = c @ o
        t = min(t, -b + math.sqrt(max(0, b * b - c @ c + edge * edge)))
        out.append(c + o * t)
    return c, np.array(out)


def scute(w, at, k, centres, edge, rings, own, high, open_below=0.0, step=30):
    c, rim = outline(k, centres, edge)
    for j, f in enumerate(rings):
        if f < open_below:
            continue
        line, face = [], []
        for q in rim:
            g = c + (q - c) * f
            a, n = at(g[0], g[1], high * (1 - f) ** 0.8)
            line.append(a)
            face.append(n)
        line = np.array(line)
        tall = np.linalg.norm(at(*(c + (rim[0] - c) * f))[0] - at(*(c + (rim[0] - c) * (f - 0.13)))[0])
        mid = at(c[0], c[1])[1]
        dom = W.BLUE if j == 0 else W.TEAMS[own]
        w.rod(line, min(26, max(12, tall * 0.62)), 5, step, dom, closed=True, normal=mid * 2 + W.unit(line.mean(0)), fill=0.84)


def flipper(w, m, spine, wide, rows, two, own):
    P = G.smooth(np.array([[m * x, y, z] for x, y, z in spine]), 60)
    P = np.array([p(*q) for q in P])
    Z = W.unit(np.gradient(P, axis=0))

    def at(u, v, lift=0.0):
        i = min(58.999, v * 59)
        k = int(i)
        c = P[k] + (P[k + 1] - P[k]) * (i - k)
        n = W.unit(c)
        s = W.unit(np.cross(Z[k], n))
        r = wide * (0.55 + 0.75 * math.sin(math.pi * min(1, 0.12 + 0.62 * v))) * (1 - v ** 5) + 7
        x = 2 * u - 1
        return c + s * r * x + n * (16 * (1 - x * x) * lift - 24 * x * x * (1 - v))
    for side in (1, -1):
        surface(w, lambda u, v, side=side: at(u, v, side), 7, rows,
                lambda i, j: W.BLUE if i in (0, 6) and side > 0 else W.TEAMS[two] if (i + j) % 3 == 0 else W.TEAMS[own], 4, 0.84,
                skip=(lambda i, j: i in (0, 6)) if side < 0 else None)
    for v in (0.22, 0.45):
        c = at(0.5, v, 1.6)
        w.sow(c, W.unit(c), W.LEDGE)
        c = at(0.5, v + 0.1, -1.6)
        w.sow(c, -W.unit(c), W.WATER)


def head(w):
    P = np.array([p(0, y, z) for y, z in ((690, 40), (770, 74), (850, 112), (930, 140), (1000, 146), (1060, 132), (1105, 108))])
    P = G.smooth(P, 60)
    R = np.interp(np.linspace(0, 1, 60), (0, 0.25, 0.45, 0.62, 0.80, 0.93, 1.0), (84, 76, 80, 108, 98, 66, 34))
    w.part = "head"

    def dom(i, k, m, n):
        t = i / m
        if t < 0.42:
            return W.TEAMS[2] if i % 2 else W.TEAMS[1]           # the folds of the neck
        return W.BLUE if t > 0.88 else W.TEAMS[0 if (i + k) % 4 else 2]
    eyes = [p(m * 82, 985, 178) for m in (-1, 1)]

    def gap(i, k, m, n):
        t = i / m
        a = (k + 0.5) / n
        return t > 0.74 and abs(a - 0.75) < 0.05                 # the line of the mouth, a little open
    G.loft(w, P, R * (1 + 0.05 * np.sin(np.linspace(0, 40, 60)) * (np.linspace(0, 1, 60) < 0.42)), dom, step=20, pane=23, thick=4, ref=UP, skip=gap)
    for m, e in zip((-1, 1), eyes):
        n = W.unit(p(m, 0.25, 0.42))
        for r, h, c in ((30, 9, W.BLUE), (20, 13, W.TEAMS[1]), (9, 16, W.BLUE)):
            w.ring(e + n * h, n, r, 8, 5, max(6, int(r * 0.85)), c, face="axis")


def baby(w, c, fwd, own, size=1.0):
    n = W.unit(c)
    f = W.unit(fwd - n * float(fwd @ n))
    s = np.cross(f, n)
    q = lambda x, y, z: c + (s * x + f * y + n * z) * size
    for r, z, m in ((8, 17, 5), (19, 13, 9), (30, 5, 14)):
        for k in range(m):
            a = k * math.tau / m
            o = s * math.cos(a) + f * math.sin(a) * 1.0
            w.plate(q(r * math.cos(a), r * 1.2 * math.sin(a), z), W.unit(n + o * r / 34), np.cross(n, o), (9 * size, 3, math.tau * r / m * 0.84 * size), W.TEAMS[own] if r != 19 else W.BLUE)
    for m in (-1, 1):
        for j in range(4):
            w.plate(q(m * (34 + 10 * j), 26 - 3 * j - 2.2 * j * j, 5 - 3 * j), n + s * m * 0.2, s * m - f * 0.25 * j, ((16 - 3 * j) * size, 3, 9 * size), W.TEAMS[(own + 1) % 3])
        for j in range(2):
            w.plate(q(m * (22 + 8 * j), -38 - 6 * j, 1), n, s * m - f, (9 * size, 3, 9 * size), W.TEAMS[(own + 1) % 3])
    for j, r in enumerate((9, 10, 6)):
        w.plate(q(0, 45 + 9 * j, 8), n, f, (2 * r * size, 9 * size, 8 * size), W.TEAMS[own] if j < 2 else W.BLUE)


def build(w):
    everything = BACK + RIM
    rings = (0.93, 0.80, 0.67, 0.54, 0.41, 0.28, 0.15)
    w.part = "shell"
    for k in range(len(everything)):
        big = k < len(BACK)
        well = 0.60 if 5 <= k < 13 else 0.0                      # the costals have lost their middles
        own = 2 if big else 0                                    # gold scutes over the back, a cyan rim, purple limbs
        scute(w, shell, k, everything, 0.985, rings if big else rings[:6:1], own, 58 if big and not well else 30, well)
        c = everything[k]
        a, n = shell(c[0], c[1], 64)
        if k < 5:
            w.sow(a, n, W.CLIMB)
        if not big:
            w.sow(shell(c[0], c[1], 36)[0], n, W.LEDGE)
        if big:
            for q in range(3):
                b = q * math.tau / 3 + k
                e = shell(c[0] + 0.15 * math.cos(b), c[1] + 0.15 * math.sin(b), 30)
                w.sow(e[0], e[1], W.BED)
            e = shell(c[0] + 0.17, c[1], -12)
            w.sow(e[0], -e[1], W.WATER)
    w.part = "lip"                                               # the shell's edge, turned up
    line = np.array([shell(1.015 * math.cos(a), 1.015 * math.sin(a), 4)[0] for a in np.linspace(0, math.tau, 240, endpoint=False)])
    w.rod(line, 26, 7, 33, W.BLUE, closed=True, normal=UP, fill=0.8)
    w.part = "belly"
    for k in range(len(BELLY)):
        scute(w, belly, k, BELLY, 0.98, (0.93, 0.76, 0.59, 0.42, 0.25), k % 3, 14, step=36)
        a, n = belly(*BELLY[k], -10)
        w.sow(a, -n, W.BASKET)
        w.sow(belly(*BELLY[k], 18)[0], n, W.WATER)
    w.part = "bridge"                                            # bowed struts that tie belly to back, open between
    for m in (-1, 1):
        for i, v in enumerate(np.linspace(-0.38, 0.38, 7)):
            a, _n = shell(m * math.sqrt(0.93 - v * v), v, -14)
            b, _n = belly(m * math.sqrt(0.90 - v * v), v, -6)
            bow = SIDE * m * 70
            for s in (-1, 1):
                w.rod([a + (b - a) * q + bow * math.sin(math.pi * q) + FWD * s * 11 * math.cos(math.pi * 3 * q) for q in np.linspace(0.05, 0.95, 20)],
                      10, 6, 25, W.TEAMS[(i + (s > 0)) % 3], normal=SIDE)
    for m in (-1, 1):
        w.part = "flipper"
        flipper(w, m, ((520, 500, -190), (700, 590, -270), (880, 500, -370), (985, 250, -455), (965, -40, -555), (860, -270, -665)), 118, 30, 0, 2 if m > 0 else 1)
        flipper(w, m, ((420, -600, -230), (540, -740, -330), (590, -800, -480), (540, -790, -610)), 88, 13, 0, 1 if m > 0 else 2)
    head(w)
    w.part = "tail"
    G.loft(w, G.smooth(np.array([p(0, y, z) for y, z in ((-700, -40), (-800, -110), (-880, -190), (-930, -290))]), 20), np.linspace(46, 9, 20), lambda i, k, m, n: W.TEAMS[i % 3], step=20, pane=20, thick=4, ref=UP)
    w.part = "young"
    for k in range(11):                                          # the young swim up over the shell from the tail
        t = k / 10
        a = -0.95 + 1.75 * t
        r = 960 + 70 * math.sin(k * 2.1)
        x = 0.30 * math.sin(k * 1.9)
        d = W.unit(p(x, math.sin(a), math.cos(a)))
        baby(w, d * r, p(0.4 * math.cos(k * 1.9), math.cos(a), -math.sin(a)), k % 3, 0.95 + 0.25 * (k % 3) / 2)
    a, b, c = W.TEAMS
    D.paint(w, flipper=b, head=b, tail=b, young=b, belly=a, bridge=a)


SHOTS = {
    "whole": {"pos": p(1500, 1150, 760).tolist(), "target": p(0, 60, 0).tolist(), "fov": 50},
    "back": {"pos": p(330, -900, 1010).tolist(), "target": p(0, 240, 560).tolist(), "fov": 62},
    "hall": {"pos": p(-520, -150, 60).tolist(), "target": p(-330, 480, -80).tolist(), "fov": 92},
    "face": {"pos": p(520, 1420, 60).tolist(), "target": p(0, 700, 90).tolist(), "fov": 54},
}
FLORA = [
    {"species": "Conifer", "element": "Time", "count": 3, "cap": 3, "sites": W.CLIMB, "scale": 3.0},
    {"species": "GreatCap", "element": "Time", "count": 2, "cap": 2, "sites": W.CLIMB, "scale": 1.9},
    {"species": "Fiddlehead", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 2.0},
    {"species": "Rosette", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.4},
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Reed", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.8},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
    {"species": "Trumpet", "element": "Time", "count": 6, "cap": 8, "sites": W.BASKET, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Turtle", "Time"), ("Glasscud", "Mass"), ("Copepod", "Space"), ("Beetle", "Time"), ("Ray", "Charge"))]
HIVES = []
