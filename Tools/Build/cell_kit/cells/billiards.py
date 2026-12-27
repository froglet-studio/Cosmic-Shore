"""The moment after the break: sixteen balls running from where they were racked, each with its own path behind it.

Solid balls are one colour with a pale cap and striped ones a pale ball with a belt. The table is the whole world, so a ball that is hit hard
enough comes round behind the player.
"""
import math

import numpy as np

import land
import world as W

KEY = "billiards"
SEED = 757
NAME = "The Break"
DESCRIPTION = "Fifteen balls burst from the rack a moment ago and are still running, each with its path behind it. Fly through the hollow balls, dive down a pocket, and come out under the table."
ORIGIN = {
    "maker": "round bodies that travel only by being struck",
    "today": "nothing moves here that did not mean to, except for a prism that is hit (ECOSYSTEM 41.3)",
    "needs": "a push that is shared out among everyone it reaches",
}
B = W.frame([0.42, 0.36, 0.83], [0.7, -0.6, 0.2])
RACK = B[:, 2]
R = 84.0
#         which way each ball left, how far it has run, and what is left of its hop
RUNS = [(0.1 + math.tau * i / 15 + 0.13 * math.sin(3 * i), (0.62, 1.38, 2.05, 0.98, 1.75)[i % 5] + 0.07 * math.sin(5 * i), (0, 170, 0, 330, 60)[(2 * i) % 5]) for i in range(15)]
POCKETS = [W.unit(B @ np.array(v, float)) for v in ((1, 0.2, 0.05), (-0.45, 0.88, 0.0), (-0.5, -0.86, 0.1), (0.35, 0.3, -0.88))]


def course(a, t, curl=0.0):
    """A place t round the world from the rack, leaving at angle a."""
    e = a + curl * t
    return RACK * math.cos(t) + (B[:, 0] * math.cos(e) + B[:, 1] * math.sin(e)) * math.sin(t)


def ball(w, c, ax, kind, team):
    """A hollow ball open at both ends of its own axis."""
    side = W.tangent_pair(ax)[0]
    third = np.cross(ax, side)
    n = 14
    rows = (0.52, 0.87, 1.22, 1.57, 1.92, 2.27, 2.62)
    for j, t in enumerate(rows):
        m = n if 0 < j < 6 else 8
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = ax * math.cos(t) + (side * math.cos(e) + third * math.sin(e)) * math.sin(t)
            r = R * math.sin(t)
            belt = 2 <= j <= 4
            col = team if (kind == 0 and 0 < j < 6) or (kind == 1 and belt) else W.BLUE
            w.plate(c + o * R, o, np.cross(ax, o), (R * 0.35 * 0.93, 7, 2 * r * math.tan(math.pi / m) * 0.93), col)


def hit(d, r):
    return any(math.acos(np.clip(d @ p, -1, 1)) < r for p in POCKETS)


def balls(w):
    placed = []
    for i, (a, t, hop) in enumerate(RUNS):
        team = W.TEAMS[i % 3]
        curl = 0.12 * math.sin(2 * i + 1)
        d = course(a, t, curl)
        go = W.unit(course(a, t + 0.02, curl) - course(a, t - 0.02, curl))
        c = d * (464 + R + hop)
        while any(np.linalg.norm(c - q) < 2.15 * R for q in placed):
            c = c + d * 24
        placed.append(c)
        w.part = "ball"
        ball(w, c, W.unit(go + 0.25 * d + 0.3 * math.sin(5 * i) * np.cross(d, go)), i % 2, team)
        w.part = "path"                                          # what it has rolled over, thinner the longer ago
        for q in np.arange(0.36, t - 0.22, 0.072):
            p = course(a, q, curl)
            if hit(p, 0.2):
                continue
            g = course(a, q + 0.02, curl) - p
            lift = hop * math.sin(math.pi * min(1, q / t)) * 0.9
            w.plate(p * (462 + lift), p, g, (10 + 22 * q / t, 7, 27), team)
        if i % 5 == 0:
            w.sow(c + d * (R + 10), d, W.BASKET)
    w.part = "ball"
    ball(w, course(2.2, 0.17) * (464 + R + 70), W.unit(RACK + B[:, 0]), 2, W.BLUE)   # the one that did it, jumping back
    return placed


def pocket(w, d, k):
    """A pocket: a leather lip and a net hanging outward over the hole, so a ball drops through to the other side."""
    a, b = W.tangent_pair(d)
    team = W.TEAMS[k % 3]
    w.part = "pocket"
    for j, (r, h) in enumerate(((78, 466), (92, 490), (100, 520), (96, 552), (84, 582))):
        m = 18
        for i in range(m):
            if j in (2, 3) and i % 6 == 0:
                continue
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * h + o * r, W.unit(o - d * 0.3 * (j - 2)), np.cross(d, o), (25, 9 if j == 0 else 6, 2 * r * math.tan(math.pi / m) * 0.92), team if j in (0, 4) else W.TEAMS[(k + 1) % 3])
    for i in range(6):
        e = math.tau * i / 6 + k
        p = W.unit(d * 452 + (a * math.cos(e) + b * math.sin(e)) * 168)
        w.sow(p * 461, p, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def cue(w, a, t, team, trim):
    """A cue, from its chalked tip to its wrapped butt."""
    d = course(a, t)
    g = W.unit(course(a, t + 0.02) - course(a, t - 0.02))
    go = W.unit(g + 0.42 * d)
    tip = d * 640
    w.part = "cue"
    land.tube(w, [tip, tip + go * 560], lambda f: 13 + 21 * f, 6, 47, lambda j, i, _n: trim if j == 0 or 8 <= j <= 9 else W.BLUE if j < 2 else team, 6)


def rack(w):
    """The triangle, lifted off, and the spot where the balls stood."""
    w.part = "rack"
    c = RACK * 860
    n = W.unit(RACK + 0.35 * B[:, 0])
    a, b = W.tangent_pair(n)
    P = [c + (a * math.cos(math.tau * i / 3) + b * math.sin(math.tau * i / 3)) * 262 for i in range(3)]
    for i in range(3):
        p, q = P[i], P[(i + 1) % 3]
        g = W.unit(q - p)
        w.rod([p + g * 40, q - g * 40], 52, 16, 52, W.TEAMS[i], normal=lambda _c, g=g: np.cross(g, n))
    w.part = "spot"
    for j in range(5):
        for i in range(j + 1):
            p = W.unit(RACK * 455 + B[:, 0] * (j - 2.6) * 50 + B[:, 1] * (i - j / 2) * 58)
            x, y = W.tangent_pair(p)
            for q in range(6):
                e = math.tau * (q + 0.5) / 6
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(p * 461 + o * 15, p, np.cross(p, o), (7, 6, 15), W.TEAMS[(i + j) % 3])


def cloth(w):
    w.part = "cloth"
    rows = 31
    for j in range(rows):
        t = math.pi * (j + 0.5) / rows
        m = max(4, round(math.tau * 450 * math.sin(t) / 62))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            c = B @ np.array([math.sin(t) * math.cos(e), math.sin(t) * math.sin(e), math.cos(t)])
            if hit(c, 0.21):
                continue
            w.plate(c * 450, c, np.cross(RACK, c), (42, 6, math.tau * 450 * math.sin(t) / m * 0.95), W.BLUE)
            if (3 * i + 7 * j) % 41 == 0:
                w.sow(c * 456, c, W.WATER)


def build(w):
    balls(w)
    for k, d in enumerate(POCKETS):
        pocket(w, d, k)
    cue(w, 2.2 + math.pi, 0.42, W.TEAMS[1], W.TEAMS[0])
    cue(w, 0.9, 2.5, W.TEAMS[2], W.TEAMS[1])
    rack(w)
    cloth(w)
    land.first(w, "ball", "pocket", "rack", "cue", "path")


def by(a, t, r, ta, tt, tr, fov=88):
    d = course(a, t)
    return {"pos": (d * r).tolist(), "target": (course(ta, tt) * tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "break": by(5.2, 0.95, 900, 2.2, 0.35, 520, 88),
    "run": by(0.85, 0.5, 900, 1.3, 1.5, 560, 92),
    "pocket": {"pos": (POCKETS[1] * 860 + B[:, 2] * 150).tolist(), "target": (POCKETS[1] * 450).tolist(), "fov": 86, "up": B[:, 2].tolist()},
    "rack": by(1.0, 0.62, 1010, 3.9, 0.2, 700, 88),
}
PARTS = {"nucleus": "Knot", "membrane": "Marblerun", "cytoplasm": ("Endgame", "globes"), "sky": "Edge"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "AirPlant", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Swallow", "Time", 5), ("Jerboa", "Time", 5), ("Firefly", "Charge", 5), ("Hummingbird", "Charge", 4), ("Ray", "Space", 3))]
HIVES = []
