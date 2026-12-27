"""The egg of a sea urchin, forty seconds after it made up its mind.

Several hundred swimmers have come a long way and one has got in. At the place where it touched, the egg's outer skin has come loose and is rising
like a blister, and the edge of the blister is running round the egg to the far side. Where it has passed there is a wall. Where it has not, the rest
are still trying the door.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "urchinegg"
SEED = 1163
NAME = "Room for One"
DESCRIPTION = "An urchin's egg in the open sea, forty seconds after the first swimmer got in. Its skin has come loose there and is lifting off all the way round, like a door that is one enormous sphere, closing. Slip in by the hole the winner made, race the edge round between the egg and its wall, and be out on the far side before it shuts."
ORIGIN = {
    "maker": "an egg that several hundred swimmers have found at once, and that can only ever let in one",
    "today": "every creature near enough to feed does feed, and nothing is ever full",
    "needs": "a door: a thing that lets in the first who touches it, and from that moment nobody else",
}
WALL, SWIM, EGG = W.TEAMS
IN = W.unit([0.62, 0.52, 0.58])                                              # where the one got in
X, Y = W.tangent_pair(IN)
LENS = W.unit(IN * 0.06 + X * 0.84 + Y * 0.52)
EDGE = 2.22                                                                  # how far round the loose skin has run
R0 = 474.0


def around(p):
    return math.acos(max(-1.0, min(1.0, float(W.unit(p) @ IN))))


def lift(t):
    """How far the skin stands off the egg, `t` round from the way in."""
    q = min(1.0, max(0.0, (EDGE - t) / 1.15))
    return 24 + 262 * q * q * (3 - 2 * q)


def egg(w):
    """The egg itself: a pebbled coat of short pegs, each a round head on a stalk, and grains under them that have not gone off yet."""
    for k, d in enumerate(W.fibonacci(760)):
        t = around(d)
        if t < 0.20:
            continue
        x, y = W.tangent_pair(d)
        a = 2.4 * k
        o = x * math.cos(a) + y * math.sin(a)
        if t < EDGE:                                                         # tall and combed out where the skin has gone
            h = 34 + 26 * math.sin(3.1 * k) ** 2
            w.part = "peg"
            w.plate(d * (R0 - 34 + h / 2) + o * 4, o, W.unit(d + 0.12 * o), (15, 13, h), EGG)
            w.plate(d * (R0 - 29 + h), d, o, (25, 9, 25), EGG)
        else:                                                                # still packed under it
            w.part = "grain"
            w.plate(d * (R0 - 30), d, o, (36, 22, 36), EGG)


def skin(w):
    """The wall that is rising: six-sided panes, each a hoop with a boss, their corners pinned."""
    n = 620
    gap = math.sqrt(4 * math.pi / n)
    for k, d in enumerate(W.fibonacci(n)):
        t = around(d)
        if t < 0.17:
            continue
        r = R0 + lift(t)
        dr = (lift(t + 0.02) - lift(t - 0.02)) / 0.04
        e = W.unit(np.cross(np.cross(IN, d), d) + 1e-9 * X)                  # toward the way in, along the skin
        nn = W.unit(d + e * dr / r)
        if t > EDGE + 0.10:
            if k % 2 == 0:
                w.part = "tight"
                w.plate(d * r, nn, W.tangent_pair(d)[0], (gap * r * 0.55, 7, gap * r * 0.55), WALL)
            continue
        x, y = W.tangent_pair(nn)
        w.part = "pane"
        rr = 0.40 * gap * r
        for j in range(6):
            a = math.tau * j / 6 + 0.6 * k
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(d * r + o * rr, W.unit(nn + o * 0.45), np.cross(nn, o), (0.26 * gap * r, 8, rr * 0.98), WALL if (t > 0.42 or j % 2) else W.BLUE)
    w.part = "rim"                                                           # the running edge, and the lip of the hole at the start of it
    for t, wide, dom in ((EDGE + 0.05, 34, W.BLUE), (0.155, 30, W.BLUE), (0.195, 20, WALL)):
        r = R0 + lift(t) + (10 if t < 1 else 16)
        w.ring(IN * r * math.cos(t), IN, r * math.sin(t), wide, 14, int(math.tau * r * math.sin(t) / 38), dom, face="out", fill=0.94)


def swimmer(w, nose, go, size, k, dom=SWIM, tail=1.0, wag=1.0):
    """A pointed head, a short neck, and a tail that is most of it."""
    go = W.unit(go)
    x, y = W.tangent_pair(go)
    w.part = "head"
    for j in range(4):
        a = math.tau * j / 4 + k
        o = x * math.cos(a) + y * math.sin(a)
        w.plate(nose - go * size * 0.62 + o * size * 0.30, W.unit(o + go * 0.34), W.unit(go - o * 0.34), (size * 0.36, size * 0.13, size * 1.05), dom)
    w.plate(nose - go * size * 1.30, x, go, (size * 0.36, size * 0.36, size * 0.22), W.BLUE)
    P = []
    a = 1.7 * k
    s = x * math.cos(a) + y * math.sin(a)
    for t in np.linspace(0, 1, 26):
        P.append(nose - go * size * (1.45 + 5.4 * tail * t) + s * size * 0.80 * wag * math.sin(8.5 * t + k) * min(1, 2.2 * t))
    P = np.array([p if np.linalg.norm(p) < 1150 else W.unit(p) * 1150 for p in P])
    w.part = "tail"
    w.rod(P, size * 0.17, size * 0.17, size * 0.62, dom, taper=lambda t: 1.1 - 0.6 * t, fill=0.94)


def winner(w):
    """The one: twice the size of the rest because it is near, sunk to the neck in a mound the egg has put up to meet it."""
    w.part = "mound"
    for q, (h, r) in enumerate(((R0 - 24, 128), (R0 + 2, 104), (R0 + 28, 84), (R0 + 56, 68), (R0 + 86, 56), (R0 + 118, 50))):
        m = max(int(math.tau * r / 36), 8)
        for j in range(m):
            a = math.tau * (j + 0.5 * (q % 2)) / m
            o = X * math.cos(a) + Y * math.sin(a)
            lean = 0.95 - 0.15 * q
            w.plate(IN * h + o * r, W.unit(o + IN * lean), W.unit(IN - o * lean), (math.tau * r / m * 0.90, 12, 32), EGG)
    swimmer(w, IN * (R0 + 70), -IN, 96, 0.4, tail=0.84, wag=0.75)


def others(w):
    rng = np.random.default_rng(SEED)
    placed = []
    room_ = setting.Empty(w, LENS, 300)
    for k in range(3000):
        if len(placed) >= 150:
            break
        d = W.unit(rng.normal(size=3))
        t = around(d)
        if t < 0.34:
            continue
        if t < EDGE + 0.06:                                                  # shut out, and most of them have not noticed
            r = R0 + lift(t) + 22 + (0 if k % 3 else rng.uniform(40, 330))
            keep = 0.55
        else:
            r = R0 + 44 + (0 if k % 4 else rng.uniform(40, 420))
            keep = 1.0
        if rng.random() > keep:
            continue
        size = 42 + 12 * rng.random()
        o = W.unit(np.cross(d, rng.normal(size=3)))
        go = W.unit(-d + o * rng.uniform(0, 0.75))
        nose = d * r
        far = nose - go * size * 6.6
        if np.linalg.norm(far) > 1165 or d @ LENS > 0.90 and r > 860:
            continue
        body = [nose - go * size * q for q in (0.6, 2.2, 4.0, 6.0)]
        if any(min(np.linalg.norm(b - c) for b in body for c in P) < 56 for P in placed):
            continue
        placed.append(body)
        swimmer(w, nose, go, size, k)


def sea(w):
    """The jelly the egg came in, drawn out into long soft threads, with the last of its sisters going by."""
    e = setting.Empty(w, LENS, 420)
    way = lambda p: np.cross(IN, p) + 260 * IN * math.sin(p @ X / 250) + 0.35 * p * math.sin(p @ Y / 190)
    for k, L in enumerate(e.lines(30, way, 760, 62, 200)):
        w.part = "jelly"
        w.rod(L, 26, 6, 36, W.BLUE if k % 3 else EGG, normal=lambda p, k=k: W.unit(W.unit(p) + 0.8 * X * math.sin(p @ Y / 90 + k)), taper=lambda t: 0.35 + 0.8 * math.sin(math.pi * t), fill=0.93)
    e.see()
    w.part = "sister"
    for k, p in enumerate(e.places(9, 120, 420)):
        R = min(78, 0.62 * float(e.clear(p)[0]))
        for d in W.fibonacci(64):
            w.plate(p + d * R, d, W.tangent_pair(d)[0], (R * 0.34, 10, R * 0.34), EGG)


def build(w):
    egg(w)
    skin(w)
    winner(w)
    others(w)
    sea(w)
    for i, d in enumerate(W.fibonacci(26)):
        w.sow(d * (R0 + 0.5 * lift(around(d)) + 10), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "mound", "rim", "head", "pane")
    room.open_starts(w)


def eye(p, q, fov=92, up=IN):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


def on(t, a, r):
    return (IN * math.cos(t) + (X * math.cos(a) + Y * math.sin(a)) * math.sin(t)) * r


SHOTS = {
    "whole": eye(LENS * 1168, np.zeros(3), 100),
    "door": eye(on(0.42, 0.6, 1080), IN * 560, 88, X),
    "under": eye(on(0.62, 0.3, 610), on(1.5, 0.3, 560), 104, on(0.62, 0.3, 1)),
    "edge": eye(on(EDGE - 0.25, 0.4, 860), on(EDGE + 0.35, 0.4, 500), 98, on(EDGE - 0.25, 0.4, 1)),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Reefwall", "cytoplasm": ("Bubbles", "streams"), "sky": "Curlytails"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Diatom", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Halimeda", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Diadem", "Mass"), ("Starfish", "Space"), ("Polliwog", "Time"), ("Minnow", "Charge"))]
HIVES = []
