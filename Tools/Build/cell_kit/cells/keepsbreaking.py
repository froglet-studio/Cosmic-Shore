"""A pencil in a sharpener, with the core for the point: the wood cone above, the blade along it, and the shaving coming off underneath in a frill.

A good shaving is one piece. It is a fan of wood wound round and round, and the paint from the outside of the pencil runs along its edge in scallops, one for each of the six sides.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "keepsbreaking"
SEED = 1811
NAME = "Nearly a Point"
DESCRIPTION = "One more turn. The lead broke, so you sharpened it, and it broke again, a bit further up. It is a much shorter pencil than it was at the start of the lesson. The core is the point, and it has never looked better, and you could stop now. But the shaving is coming off all in one piece. It goes round and round under the blade like a skirt, with a wavy edge of paint, and if you do not breathe it might be the longest one anybody has ever done. Fly down between the frills. Do not touch the point. It is only just on."
ORIGIN = {
    "maker": "somebody who was asked to write one line",
    "today": "the teacher has said that it looks sharp enough from here",
    "needs": "a road that winds down inside a frill, one turn under another",
}
STEEL, PAINT, WOOD = W.TEAMS
AX = W.unit([-0.40, 0.88, 0.26])
S = W.unit(np.cross(AX, [0.0, 0.0, 1.0]))
T = np.cross(S, AX)
if T[2] < 0:
    T = -T
UP = np.array([0.0, 1.0, 0.0])


def at(a, r, h=0.0):
    return (S * math.sin(a) + T * math.cos(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def hexed(a, r):
    """The distance to the flat of a six-sided pencil whose corners are at r."""
    b = (a % (math.pi / 3)) - math.pi / 6
    return r * math.cos(math.pi / 6) / math.cos(b)


def pencil(w):
    """Lead, then the wood cone with its grain, then the wavy line where the paint starts, then six painted sides."""
    for i in range(10):
        h = 330 + 72 * i
        r = 250 + 0.52 * (h - 250)
        m = max(12, int(math.tau * r / 74))
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            wave = 780 + 62 * math.cos(6 * a)
            painted = h > wave
            q = hexed(a, 545) if painted else r
            p = at(a, q, h)
            if not ok(p):
                continue
            n = W.unit(at(a, 1.0) - AX * (0.0 if painted else 0.52))
            up = W.unit(AX - n * float(AX @ n))
            w.part = "side" if painted else ("lead" if i < 1 else "cone")
            c = PAINT if painted else (STEEL if i < 1 else WOOD)
            w.plate(p, n, up, (math.tau * r / m * 0.92, 10, 76), W.BLUE if not painted and j % 7 == 3 else c)


def shaving(w):
    """One long fan of wood wound down round the axis, with the paint in scallops along the outside edge."""
    turns, per = 3.3, 48
    n = int(turns * per)
    for k in range(n):
        a = 0.5 + math.tau * k / per
        t = k / n
        h0 = 40 - 900 * t ** 0.92
        r0 = 470 - 220 * t + 24 * math.sin(2.3 * a)
        for e in range(6):
            out = 62 * (e + 0.5) * (1.0 + 0.10 * math.cos(6 * a))
            lift = 34 * math.sin(6 * a) * ((e + 0.5) / 6) ** 1.4             # the ruffle, bigger towards the edge
            p = at(a, r0 + out * 0.88, h0 - out * 0.40 + lift)
            if not ok(p):
                continue
            tilt = 34 * 6 * math.cos(6 * a) * ((e + 0.5) / 6) ** 1.4 / (r0 + out)
            g = W.unit(np.cross(AX, at(a, 1.0)))
            g = W.unit((at(a + 0.01, 1.0) - at(a - 0.01, 1.0)) + AX * 0.02 * (tilt - 900 / (turns * math.tau) / (r0 + out)))
            o = W.unit(at(a, 0.88) - AX * 0.40)
            w.part = "frill"
            w.plate(p, np.cross(g, o), o, (math.tau * (r0 + out * 0.88) / per * 0.93, 9, 58), PAINT if e == 5 else (W.BLUE if e == 0 or (k % 8 == 3 and e < 4) else WOOD))


def blade(w):
    """The blade: a flat steel plate lying along the cone, with a bright edge, a long slot and one screw. Under it the block, cut open."""
    a0 = 1.25
    o = at(a0, 1.0)
    g = W.unit(AX + o * 0.52)
    n = W.unit(np.cross(np.cross(AX, o), g))
    if float(n @ o) < 0:
        n = -n
    s = np.cross(g, n)
    c0 = at(a0, 250 + 0.52 * 330 + 40, 580)
    for i in range(-5, 6):
        for j in range(0, 7):
            if abs(i) < 2 and 2 < j < 5:
                continue
            p = c0 + g * i * 74 + s * (j * 64 - 40) + n * 6
            if ok(p):
                w.part = "blade"
                w.plate(p, n, g, (60, 8 if j == 0 else 14, 71), W.BLUE if j == 0 or (i % 4 == 0 and j == 6) else STEEL)
    c = c0 + s * (3.5 * 64 - 40) + n * 40
    for q in range(12):
        a = math.tau * q / 12
        d = g * math.cos(a) + s * math.sin(a)
        if ok(c + d * 62):
            w.part = "screw"
            w.plate(c + d * 62, n, d, (30, 22, 40), STEEL)
    for t in (-1, 1):
        w.part = "screw"
        w.plate(c + g * t * 20, n, g, (18, 14, 34), W.BLUE)
    for i in range(9):                                                       # the block: a third of a ring of ribs behind the pencil
        for j in range(-8, 9):
            a = a0 + math.pi + j * 0.135
            h = 250 + 78 * i
            r = 250 + 0.52 * (h - 250) + 96 + 40 * (1 - abs(j) / 8)
            p = at(a, r, h)
            if ok(p):
                w.part = "block"
                w.plate(p, at(a, 1.0), AX, (r * 0.135 * 0.92, 12, 70), W.BLUE if i % 4 == 2 else STEEL)


def crumbs(w):
    """Graphite dust, and the last two points, which are somewhere on the floor."""
    rng = np.random.default_rng(SEED)
    for k in range(230):
        a, h = rng.uniform(0, math.tau), rng.uniform(-1050, -200)
        p = at(a, rng.uniform(180, 1000), h)
        if ok(p, 480, 1110):
            n = W.unit(rng.normal(size=3))
            s = rng.uniform(12, 25)
            w.part = "crumb"
            w.plate(p, n, W.tangent_pair(n)[0], (s, s * 0.3, s * 1.5), STEEL if k % 5 else W.BLUE)
    for c, ax in ((at(3.5, 820, -480), W.unit([1.0, 0.3, 0.2])), (at(5.3, 860, -300), W.unit([-0.2, 0.5, 1.0]))):
        u, v = W.tangent_pair(ax)
        for i in range(6):
            r = 12 + 13 * i
            m = max(5, int(r * math.tau / 46))
            for j in range(m):
                a = math.tau * j / m
                d = u * math.cos(a) + v * math.sin(a)
                p = c + ax * (120 - 42 * i) + d * r
                if ok(p):
                    w.part = "point"
                    w.plate(p, W.unit(d + ax * 0.3), ax, (math.tau * r / m * 0.9, 9, 40), STEEL if i < 5 else W.BLUE)


def build(w):
    blade(w)
    pencil(w)
    shaving(w)
    crumbs(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blade", "screw", "cone", "side", "lead", "frill", "point", "block", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(T * 1130 + UP * 60, UP * 10, 116),
    "frill": eye(at(-0.5, 1080, -420), at(1.0, 200, -330), 104),
    "blade": eye(at(1.0, 1020, 420), at(1.4, 200, 380), 104),
    "under": eye(-AX * 1080 + T * 260, AX * -100, 108, T),
}
PARTS = {"nucleus": "Grindstone", "membrane": "Stilldrawingit", "cytoplasm": ("Homework", "streams"), "sky": "Bookpiles"}
FLORA = [
    {"species": "Hibiscus", "element": "Time", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hummingbird", "Charge", 2), ("Scarab", "Mass", 3), ("Moth", "Space", 4), ("Kitten", "Time", 1))]
HIVES = []
