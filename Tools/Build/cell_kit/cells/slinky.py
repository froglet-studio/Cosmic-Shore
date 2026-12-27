"""Spring toys walking down stairs: seven flights, and a coil on each, caught at a different moment of the step it is taking.

A coil goes over like a bridge: one end stands on the upper step and the other on the lower, and every turn leans a little further than the
one before it, so the inside of the arch is close together and the outside spread. Fly in at one foot and out at the other.
"""
import math

import numpy as np

import land
import world as W

KEY = "slinky"
SEED = 683
NAME = "Down the Stairs"
DESCRIPTION = "Seven great springs are walking down seven flights of stairs, each caught in the middle of a step. Go in at one foot, ride the coils over the top, and come out at the other."
ORIGIN = {
    "maker": "a body that is one long coil, and moves by pouring itself from one end to the other",
    "today": "every walker here has legs (ECOSYSTEM 41.3)",
    "needs": "a mover that is its own bridge",
}
WAYS = [W.unit(W.frame([0.5, 0.2, 0.84], [1, 0, 0.3]) @ d) for d in W.fibonacci(7)]
STEPS = 4
DEEP, HIGH, WIDE = 186.0, 46.0, 236.0                            # of one step
COIL = 57.0                                                    # half the width of a spring
#        which step it leaves, and how much of it has gone over
POSE = [(0, 0.50), (1, 0.30), (2, 0.55), (0, 0.72), (1, 0.50), (2, 0.36), (1, 0.62)]


def flight(k):
    """(across, down the stairs, up) at flight k, with the middle of its lowest floor."""
    d = WAYS[k]
    a, b = W.tangent_pair(d)
    e = 2.4 * k
    go = a * math.cos(e) + b * math.sin(e)
    return np.cross(d, go), go, d


def tread(k, s):
    """The middle of the top of step s, counted from the top."""
    x, go, d = flight(k)
    return d * (478 + HIGH * (STEPS - 1 - s)) + go * DEEP * (s - (STEPS - 1) / 2)


def stairs(w, k):
    x, go, d = flight(k)
    team = W.TEAMS[k % 3]
    for s in range(STEPS):
        c = tread(k, s)
        w.part = "tread"
        for i in range(5):
            for j in range(3):
                w.plate(c + x * (i - 2) * WIDE / 5 + go * (j - 1) * DEEP / 3, d, x, (DEEP / 3 * 0.94, 9, WIDE / 5 * 0.95), W.BLUE if j < 2 else team)
        w.part = "riser"
        for i in range(5):                                       # the face below each edge, down to the next step
            if s < STEPS - 1:
                w.plate(c + x * (i - 2) * WIDE / 5 + go * (DEEP / 2 - 5) - d * (HIGH / 2 + 1), go, x, (HIGH - 14, 7, WIDE / 5 * 0.95), team if i % 2 else W.BLUE)
        w.part = "string"
        for q in (-1, 1):                                        # the boards at each side
            w.plate(c + x * q * (WIDE / 2 + 9) - d * 8, x, go, (44, 9, DEEP * 0.95), team)
        if s != POSE[k][0] and s != POSE[k][0] + 1:
            w.sow(c + x * 74 + d * 6, d, W.LEDGE)
            w.sow(c - x * 74 + d * 6, d, W.BED)


def spring(w, k):
    x, go, d = flight(k)
    s, over = POSE[k]
    team, trim = W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    a, b = tread(k, s) + d * 9, tread(k, s + 1) + d * 9
    n = 44
    stack = 5.2                                                  # how thick a turn lies when it is at rest
    bridge = 19                                                  # turns that are in the air
    up = int(round((n - bridge) * (1 - over)))
    down = n - bridge - up
    top_a, top_b = a + d * stack * up, b + d * stack * down
    turns = [(a + d * stack * (i + 0.5), d) for i in range(up)]
    chord = top_b - top_a
    mid = (top_a + top_b) / 2
    lean = W.unit(chord)
    rise = W.unit(d - lean * (d @ lean))
    half = np.linalg.norm(chord) / 2
    for i in range(bridge):
        f = math.pi * (i + 0.5) / bridge
        c = mid - lean * half * math.cos(f) + rise * (half + 92) * math.sin(f)
        ax = W.unit(lean * half * math.sin(f) + rise * (half + 92) * math.cos(f))
        if i < 3:
            ax = W.unit(ax * (i + 1) + d * (3 - i))
        if i > bridge - 4:
            ax = W.unit(ax * (bridge - i) - d * (4 - bridge + i))
        turns.append((c, ax))
    turns += [(b + d * stack * (down - i - 0.5), -d) for i in range(down)]
    m = 12
    for i, (c, ax) in enumerate(turns):
        w.part = "spring"
        rest = i < up or i >= up + bridge
        if rest and (i if i < up else i - up - bridge) % 2:      # at rest two turns are drawn as one
            continue
        out = np.cross(ax, x)
        for q in range(m):
            e = math.tau * (q + 0.5) / m
            o = x * math.cos(e) + out * math.sin(e)
            w.plate(c + o * COIL, ax, np.cross(ax, o), (19, 9.2 if rest else 6, 2 * COIL * math.tan(math.pi / m) * 0.90), (trim if i % 5 == 2 else team) if not rest else team if (i // 2) % 2 else trim)
    w.sow(mid + rise * (half + 92 + COIL + 14), rise, W.BASKET)


def floor(w):
    """A carpet in long runs over the ball between the flights."""
    w.part = "carpet"
    H = W.frame([0.7, 0.1, 0.7], [0, 1, 0])
    rows = 23
    for j in range(rows):
        b = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 446 * math.sin(b) / 60))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            c = H @ np.array([math.sin(b) * math.cos(e), math.sin(b) * math.sin(e), math.cos(b)])
            w.plate(c * 440, c, np.cross(H[:, 2], c), (52, 5, math.tau * 440 * math.sin(b) / m * 0.93), W.TEAMS[(j // 4) % 3] if j % 4 == 0 else W.BLUE)
            if (3 * i + 7 * j) % 31 == 0:
                w.sow(c * 446, c, (W.CLIMB, W.WATER)[j % 2])


def balls(w):
    """Toys that got down first: a few hooped balls, still bouncing."""
    w.part = "ball"
    for k in range(7):
        x, go, d = flight(k)
        for q in range(2):
            c = tread(k, STEPS - 1) + go * (150 + 90 * q) + x * (60 - 110 * q) + d * (110 + 150 * abs(math.sin(1.3 * k + 1.9 * q)))
            ax = W.unit(d + 0.8 * x + 0.3 * k * go)
            u, v = W.tangent_pair(ax)
            for j in range(5):
                b = math.pi * (j + 0.5) / 5
                m = (4, 8, 10, 8, 4)[j]
                for i in range(m):
                    o = (u * math.cos(math.tau * (i + 0.5) / m) + v * math.sin(math.tau * (i + 0.5) / m)) * math.sin(b) + ax * math.cos(b)
                    if j % 2 and i % 4 == 0:
                        continue
                    w.plate(c + o * 38, o, np.cross(ax, o), (21, 6, math.tau * 38 * math.sin(b) / m * 0.86), W.TEAMS[(k + q) % 3] if j % 2 == 0 else W.BLUE)


def build(w):
    for k in range(7):
        spring(w, k)
    for k in range(7):
        stairs(w, k)
    balls(w)
    floor(w)


def by(k, a, g, z, ta, tg, tz, fov=86):
    x, go, d = flight(k)
    s = POSE[k][0]
    c = (tread(k, s) + tread(k, s + 1)) / 2
    return {"pos": (c + x * a + go * g + d * z).tolist(), "target": (c + x * ta + go * tg + d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "arch": by(0, 380, 150, 190, 0, 0, 110, 80),
    "through": by(4, 0, -88, 130, 0, 10, 250, 104),
    "below": by(2, 210, 330, 60, 0, 0, 120, 86),
    "above": by(3, -120, -300, 420, 0, 60, 60, 86),
}
PARTS = {"nucleus": "Knot", "membrane": "Toyshop", "cytoplasm": ("Bounce", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Allium", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Tendril", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Jerboa", "Time", 5), ("Hare", "Space", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Swallow", "Time", 4), ("Grasshopper", "Charge", 4))]
HIVES = []
