"""A quetzal leaving its branch, with a tail so long that it goes right round the cell and is still arriving.

It has to leave backwards, or it would tear it. The blue core is a wild avocado, which it will swallow whole.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "quetzal"
SEED = 823
NAME = "Mostly Tail"
DESCRIPTION = "A quetzal has left the branch, and its tail has not finished leaving. The two long plumes go right round the core and back to where they began. Fly beside them the whole way, in and out between the pair, and up to the bird, which had a good look at you first. It drops off a branch backwards, so as not to tread on it."
PARTS = {"nucleus": "Peacock", "membrane": "Roots", "cytoplasm": ("Showingoff", "streams"), "sky": "Sincethursday"}
ORIGIN = {
    "maker": "a living quetzal and a wild avocado tree in the cloud",
    "today": "a trail is left behind by a vessel, and nothing that is alive has one of its own",
    "needs": "a train: a creature that pulls a long bright ribbon behind it, which other creatures and pilots can follow to find it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, BOUGH, RED = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def loop(t, m=0):
    """The way the tail goes: t from the bird to the tips. m is which of the two plumes."""
    f = 2.20 - (2 * math.pi * 1.02) * t
    r = 720 + 190 * t + 40 * math.sin(6 * t)
    z = 210 * math.sin(math.pi * 1.6 * t + 0.4) + m * (54 + 150 * t ** 1.4)
    return hold(at(r * math.cos(f), r * math.sin(f), z), 560, 1040)


def plume(w, m):
    T = np.linspace(0.0, 1.0 - 0.05 * (m > 0), 160)
    R = W.resample(np.array([loop(t, m) for t in T]), 46)
    w.part = "shaft"
    w.rod(R, 20, 20, 46, W.BLUE, normal=lambda q: q)
    n = len(R)
    for i in range(1, n - 1):
        t = i / n
        g = W.unit(R[i + 1] - R[i - 1])
        o = W.unit(R[i] - g * (R[i] @ g))
        s_ = np.cross(g, o)
        L = 96 * math.sin(math.pi * min(1, 0.16 + 0.80 * t)) ** 0.5 + 10
        for k in (-1, 1):
            d = W.unit(s_ * k + g * 0.75)
            for j in range(2):
                w.part = "plume"
                w.plate(R[i] + d * (20 + L * (0.27 + 0.50 * j)) + o * (4 - 14 * j), o + s_ * k * 0.25, d, (34, 13, L * 0.46), W.BLUE if (i + j) % 6 == 0 else GREEN)


def bird(w):
    a = loop(0.0)
    g0 = W.unit(loop(0.0) - loop(0.02))
    P = [loop(0.015), a + g0 * 110, a + g0 * 230 - at(20, 0, 0), a + g0 * 330 + at(-30, 60, 40)]
    b = B.Body(B.path([hold(p, 620, 1030) for p in P], 30), [(0, 60), (0.35, 132), (0.75, 122), (1, 80)], [(0, 60), (0.35, 128), (0.75, 122), (1, 80)], back=W.unit(a))
    out = W.unit(a)
    skin(w, b, 13, 42, 20, lambda s, f, i, q: ("breast", RED) if abs(f) > 1.35 and s < 0.72 else ("back", GREEN))
    c = hold(b.path(1.0) + W.unit(b.path(1.0) - b.path(0.9)) * 70, 600, 1010)
    look = W.unit(-X * 0.62 + Z * 0.78 - Y * 0.10)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    w.part = "head"
    ball(w, c, (s_, up, look), (106, 110, 116), 128, (34, 17, 34), lambda q, d: W.BLUE if q % 9 == 0 else GREEN, lambda d: d[2] < 0.93)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + s_ * m * 88 + up * 22 + look * 52, (s_, up, look), (32, 36, 36), 20, (23, 12, 23), BOUGH)
    w.part = "bill"
    for t in (-1, 1):
        w.rod([hold(c + look * r + up * (t * 15 - 6 - 0.0014 * (r - 100) ** 2), 480, 1130) for r in (118, 150, 182)], 58, 26, 32, RED, normal=up, taper=lambda u: 1.15 - 0.75 * u)
    w.part = "crest"                                                       # a helmet, brushed forward
    for j in range(9):
        for i in range(3):
            f = (i - 1) * 0.42
            e = 1.9 - 0.21 * j
            d = up * math.sin(e) * math.cos(f) + look * math.cos(e) + s_ * math.sin(f) * math.sin(e)
            w.plate(c + d * 146, W.unit(d + look * 0.5), W.unit(look - d * (look @ d) + up * 1e-3), (24, 13, 40), GREEN)
    # wings: up, and open
    for m in (-1, 1):
        r = b.at(0.62, 0, 0) + Z * m * 96
        span = W.unit(Z * m * 0.78 + out * 0.34 - g0 * 0.10)
        span = hold(span, 1, 1)
        back = W.unit(-g0 - span * (-g0 @ span))
        nn = np.cross(span, back)
        nn = nn * (1 if nn @ out > 0 else -1)
        def p(u, v):
            q = r + span * 620 * u + back * v + nn * (120 * math.sin(math.pi * 0.7 * u))
            return hold(q, 560, 1112)
        for row, (L, dom, name) in enumerate(((90, GREEN, "shoulder"), (170, GREEN, "covert"))):
            for i in range(11 - row):
                u = (i + 0.5) / 12
                w.part = name
                q = p(u, L - 30) + nn * (58 - 26 * row)
                w.plate(q, nn, W.unit(p(u, L + 20) - p(u, L - 20)), (48, 14, 84), W.BLUE if i % 4 == 3 else dom)
        for i in range(13):                                                # the long ones
            u = 0.06 + 0.92 * i / 12
            L = 290 + 110 * math.sin(math.pi * 0.5 * u)
            fan = 0.10 + 1.05 * max(0, u - 0.45)
            w.part = "wing"
            R = [p(u + fan * v / 620, v) for v in np.linspace(60, L, 9)]
            w.rod(W.resample(np.array(R), 50), 46, 13, 50, RED if i % 3 == 0 else BOUGH, normal=nn, taper=lambda t: 1.1 - 0.45 * t)


def tree(w):
    """The bough it has just let go of, with the fruit on it."""
    P = B.bezier([at(-1050, -330, -220), at(-700, -620, -330), at(-100, -800, -260), at(520, -760, -160), at(900, -420, -200)], 60)
    b = B.Body(B.path([hold(p, 640, 1060) for p in P], 50), [(0, 74), (0.6, 50), (1, 24)], [(0, 74), (0.6, 50), (1, 24)], back=Y)
    skin(w, b, 40, 40, 20, lambda s, f, i, q: ("bough", W.BLUE if (i + 2 * q) % 7 == 0 else BOUGH), )
    for k in range(9):
        s = 0.10 + 0.10 * k
        p, o = b.path(s), W.unit(b.path(s))
        for j in range(6):                                                 # leaves in a whorl
            f = math.tau * j / 6 + k
            z_, a_ = b.frame(s)[1], W.tangent_pair(b.frame(s)[1])
            d = W.unit(a_[0] * math.cos(f) + a_[1] * math.sin(f) + z_ * 0.5)
            if d @ W.unit(p) < -0.35:
                continue
            for i in range(4):
                q = p + d * (72 + 46 * i) - Y * 4 * i * i
                if 480 < np.linalg.norm(q) < 1125:
                    w.part = "leaf"
                    w.plate(q, W.unit(np.cross(d, z_) + o * 0.4 - d * ((np.cross(d, z_) + o * 0.4) @ d)), d, ((38, 60, 52, 26)[i], 12, 42), W.BLUE if i == 0 else GREEN)
        if k % 2:
            c = hold(p - Y * 150 + Z * 60, 560, 1040)
            w.part = "fruit"
            ball(w, c, (X, Z, Y), (56, 56, 74), 42, (28, 15, 28), RED)


def build(w):
    bird(w)
    plume(w, -1)
    plume(w, 1)
    tree(w)
    B.first(w, "eye", "bill", "crest", "head", "breast", "back", "wing", "covert", "shoulder", "shaft", "plume", "fruit", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(-330, 330, 1060).tolist(), "target": at(-20, 50, 0).tolist(), "fov": 114},
    "bird": {"pos": at(-880, 620, 720).tolist(), "target": at(-560, 600, 40).tolist(), "fov": 92},
    "tail": {"pos": at(1000, 300, 620).tolist(), "target": at(200, 100, 0).tolist(), "fov": 108},
    "below": {"pos": at(300, -960, 560).tolist(), "target": at(-60, 0, 0).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Bromeliad", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TreeFern", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Time"), ("Hummingbird", "Charge"), ("TreeFrog", "Mass"), ("Butterfly", "Space"))]
HIVES = []
