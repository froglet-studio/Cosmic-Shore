"""An amoeba at the moment before it eats, and the core is what it is going to eat.

It has no mouth, so it makes one wherever the food is. It has no arms either, but it can pour itself out at any place it likes, and what pours out is an
arm for as long as one is wanted. Its inside runs down the middle of each arm, turns over at the tip, and sets into the wall, and that is how the arm gets
longer. Here it has put out eight, all round something good, and the tips have not quite met yet. There is still time to leave.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "supper"
SEED = 1093
NAME = "Stay for Supper"
DESCRIPTION = "An amoeba closing round its meal, and the core is the meal. It has no mouth, so it makes one wherever the food is. Fly in through its side, past the heart of it, and choose one of eight hollow arms. Ride the current down the middle to the tips, which have not quite met yet, and leave by the last gap."
ORIGIN = {
    "maker": "an amoeba, which is one cell and has never been the same shape twice",
    "today": "it is laid whole, and held still just before the arms meet",
    "needs": "a body that flows toward what it wants, setting into wall at the front and melting again behind",
}
SKIN, HOLD, FLOW = W.TEAMS
AXIS = W.unit([-0.62, 0.46, 0.64])                                        # where the body is; the arms close on the far side
X, Y = W.tangent_pair(AXIS)
MID, WIDE, DEEP = 800.0, 365.0, 290.0
ARMS = 8
REACH = (2.66, 2.30, 2.74, 1.86, 2.60, 2.70, 1.52, 2.44)                       # no two arms have got equally far
STOUT = (1.10, 0.84, 1.00, 1.16, 0.80, 1.14, 1.06, 0.90)
LEAN = (0.00, 0.10, -0.06, 0.12, 0.00, -0.12, 0.08, -0.04)


def way(g, s):
    """The middle of arm g, from inside the body (0) to its tip (1): round the core, wandering a little."""
    long = REACH[g]
    th = 0.22 + (long - 0.22) * s
    az = math.tau * g / ARMS + LEAN[g] + 0.24 * math.sin(2.6 * s * math.pi + 1.7 * g) * math.sin(math.pi * min(s * 1.1, 1)) + 0.25 * s
    r = MID - 165 * (s * long / 2.6) ** 1.6 + 34 * math.sin(5.5 * s + 2.1 * g) * math.sin(math.pi * s)
    return (AXIS * math.cos(th) + (X * math.cos(az) + Y * math.sin(az)) * math.sin(th)) * r


def girth(g, s):
    """How thick it is: wide where it leaves the body, waisted, and round at the tip, which is where it is growing."""
    a = 92 + 95 * math.exp(-(s / 0.20) ** 2) + 9 * math.sin(11 * s + g) + 20 * math.exp(-((s - 0.90) / 0.09) ** 2)
    return a * STOUT[g] * math.sqrt(max(0.0, 1 - max(0.0, (s - 0.91) / 0.09) ** 2))


def frame(g, s):
    c = way(g, s)
    u = W.unit(way(g, min(s + 0.01, 1.01)) - way(g, s - 0.01))
    o = W.unit(c - u * (c @ u))
    return c, u, o, np.cross(u, o)


def body(d):
    """A point on the body's own skin, in direction d from its middle."""
    k = d @ AXIS
    swell = 1 + 0.05 * math.sin(4 * (d @ X) + 1) + 0.05 * math.sin(5 * (d @ Y))
    return AXIS * MID + (AXIS * k * DEEP + (d - AXIS * k) * WIDE) * swell


def in_body(p):
    q = p - AXIS * MID
    k = q @ AXIS
    return (k / DEEP) ** 2 + (q @ q - k * k) / WIDE ** 2


LINES = [[(way(g, s), girth(g, s)) for s in np.linspace(0, 0.96, 70)] for g in range(ARMS)]


def in_arm(p, skip=-1):
    """How deep a point is inside the nearest other arm; under one is inside."""
    return min(np.linalg.norm(p - c) / max(r, 1) for g, L in enumerate(LINES) if g != skip for c, r in L)


def windows(g):
    """Where the arm's back is open: long slots, with bridges between."""
    return [(0.25, 0.45), (0.51, 0.68), (0.74, 0.87)] if g % 2 else [(0.21, 0.38), (0.44, 0.62), (0.68, 0.85)]


def gape(g, s):
    """Half the width of the slot here, as an angle round the arm; nothing where it is shut."""
    for a, b in windows(g):
        if a < s < b:
            return 0.98 * math.sqrt(math.sin(math.pi * (s - a) / (b - a)))
    return 0.0


def ball(w, c, r, size, thick, dom, cut=None, wide=0.0):
    for d in W.fibonacci(int(4 * math.pi * r * r / (size * size * 1.15))):
        if cut is not None and d @ cut > math.cos(wide):
            continue
        w.plate(c + d * r, d, W.unit(np.cross(d, (0.3, 0.5, 0.8))), (size * 0.92, thick, size * 0.92), dom)


def build(w):
    # the body: one round skin with great windows in it
    doors = [W.unit(AXIS * 0.75 + X * math.cos(q) + Y * math.sin(q)) for q in (0.4, 0.4 + math.tau / 3, 0.4 + 2 * math.tau / 3)]
    size = 50
    rows = int(math.pi * WIDE / size)
    for i in range(rows):
        th = math.pi * (i + 0.5) / rows
        k = max(int(math.tau * math.sin(th) * WIDE / size), 5)
        for m in range(k):
            q = math.tau * (m + 0.5 * (i % 2)) / k
            o = X * math.cos(q) + Y * math.sin(q)
            d = AXIS * math.cos(th) + o * math.sin(th)
            p = body(d)
            if any(d @ e > math.cos(0.42) for e in doors) or in_arm(p) < 0.97:
                continue
            n = W.unit(AXIS * (d @ AXIS) / DEEP + (d - AXIS * (d @ AXIS)) / WIDE)
            w.part = "body" if d @ AXIS > -0.35 else "sole"
            w.plate(p, n, W.unit(-AXIS * math.sin(th) + o * math.cos(th)), (size * 0.93, 9, size * 0.93), SKIN if d @ AXIS > -0.35 else HOLD)
    w.part = "lip"
    for e in doors:
        a, b = W.tangent_pair(e)
        q = np.linspace(0, math.tau, 60)
        w.rod(np.array([body(W.unit(e * math.cos(0.43) + (a * math.cos(t) + b * math.sin(t)) * math.sin(0.43))) for t in q]), 22, 30, 44, W.BLUE, fill=0.97)
    # the arms: skin on the back, and the side that touches supper in the other colour
    for g in range(ARMS):
        s, j = 0.12, 0
        while s < 0.995:
            c, u, o, v = frame(g, s)
            r = girth(g, s)
            gap = gape(g, s)
            k = max(int(math.tau * r / 44), 5)
            slope = (girth(g, min(s + 0.006, 0.999)) - girth(g, s - 0.006)) / max(np.linalg.norm(way(g, min(s + 0.006, 0.999)) - way(g, s - 0.006)), 1)
            for m in range(k):
                q = math.tau * (m + 0.5 * (j % 2)) / k
                q = (q + math.pi) % math.tau - math.pi
                if abs(q) < gap:
                    continue
                e = o * math.cos(q) + v * math.sin(q)
                p = c + e * r * (1 + 0.05 * math.sin(3 * q + 14 * s))
                if in_body(p) < 0.98 or in_arm(p, g) < 0.97:
                    continue
                under = abs(q) > 1.95
                w.part = "grip" if under else "skin"
                w.plate(p, W.unit(e - u * slope), W.unit(u + e * slope), (math.tau * r / k * 0.93, 9, 43), HOLD if under else SKIN)
            step = 46 / (690 * REACH[g]) / math.sqrt(1 + min(slope * slope, 6))
            s += step
            j += 1
        w.part = "slot"
        for a, b in windows(g):
            for side in (-1, 1):
                Q = []
                for t in np.linspace(a + 0.001, b - 0.001, 40):
                    c, u, o, v = frame(g, t)
                    q = side * (gape(g, t) + 0.02)
                    Q.append(c + (o * math.cos(q) + v * math.sin(q)) * girth(g, t))
                w.rod(np.array(Q), 17, 24, 42, W.BLUE, fill=0.97)
        # what runs down the middle, and turns over at the tip
        w.part = "current"
        for h in range(4):
            a = math.tau * h / 4
            Q = []
            for t in np.linspace(0.13, 0.955, 90):
                c, u, o, v = frame(g, t)
                rr = girth(g, t) * (0.62 + 0.10 * math.sin(9 * t + h))
                q = math.pi + 0.80 * (h - 1.5) + 0.35 * math.sin(6 * t + g)
                Q.append(c + (o * math.cos(q) + v * math.sin(q)) * rr)
            w.rod(np.array(Q), 17, 13, 46, FLOW, fill=0.72)
    # its heart: a flat round one, off to the side, as an amoeba's is
    c = AXIS * MID + X * 95 - Y * 60 + AXIS * 20
    w.part = "heart"
    ball(w, c, 92, 34, 14, HOLD, AXIS, 0.75)
    w.part = "seed"
    ball(w, c, 40, 22, 14, FLOW)
    # the pump, a clear star that fills and empties
    w.part = "pump"
    c = AXIS * MID - X * 150 + Y * 95 + AXIS * 40
    ball(w, c, 58, 26, 8, W.BLUE, AXIS, 0.6)
    for d in W.fibonacci(11):
        w.rod(np.array([c + d * 66, c + d * 92, c + d * 116]), 15, 15, 24, W.BLUE, taper=lambda t: 1 - 0.7 * t, fill=0.95)
    # earlier meals, each in its own bubble
    for i, (a, b, z) in enumerate(((20, 205, 60), (-60, -190, 30), (170, 120, -60))):
        c = AXIS * (MID + z) + X * a + Y * b
        w.part = "bubble"
        ball(w, c, 52, 28, 7, W.BLUE, AXIS, 1.0)
        w.part = "meal"
        ball(w, c, 25, 17, 14, FLOW)
    # crumbs in the gap, for the ones who got away
    k = 0
    for i in range(300):
        g, s = i % ARMS, 0.30 + 0.60 * ((i * 0.618) % 1)
        c, u, o, v = frame(g, s)
        if gape(g, s) > 0:
            continue
        w.sow(c + o * (girth(g, s) + 8), o, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[k // 2 % 4])
        k += 1
        if k == 24:
            break
    land.first(w, "slot", "lip", "heart", "pump", "current", "bubble", "meal")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": list(up)}


_c, _u, _o, _v = frame(1, 0.30)
SHOTS = {
    "whole": eye(W.unit(AXIS * 0.42 + X * 0.80 - Y * 0.62) * 1165, AXIS * 130, 108, AXIS),
    "tips": eye(-AXIS * 1160, (0, 0, 0), 104, X),
    "body": eye((AXIS * 0.86 + X * 0.52) * 1160, AXIS * 700, 100, Y),
    "arm": eye(_c + _o * 20, way(1, 0.52), 108, _o),
}
PARTS = {"nucleus": "Itisanutroast", "membrane": "Alwaysabigger", "cytoplasm": ("Bakery", "streams"), "sky": "Theywillallwantone"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Tendril", "element": "Charge", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.4},
    {"species": "Sundew", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.35},
    {"species": "Flytrap", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Paramecium", "Space"), ("Vorticella", "Time"), ("Tardigrade", "Charge"), ("Rotifer", "Mass"))]
HIVES = []
