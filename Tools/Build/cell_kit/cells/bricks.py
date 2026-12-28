"""Things made on a rainy afternoon out of one kind of block.

A block has bumps on top and hollows beneath, and will hold on to any other. It cannot make a curve, and so everybody who has ever made a duck out of
them has had to decide for themselves which corners to leave in.
"""
import math

import numpy as np

import land
import world as W

KEY = "bricks"
SEED = 1213
NAME = "One Bump at a Time"
DESCRIPTION = "Toys as big as houses, built from blocks with bumps on. There is a duck, a castle, a rocket, a long-necked beast and a rainbow, on a floor that is all bumps too. Fly in at the castle gate, go under the rainbow, and mind the loose ones."
ORIGIN = {
    "maker": "a colony whose every member fits on top of every other",
    "today": "colonies are built of members that each have a place (/bioform-forge)",
    "needs": "one member that will go anywhere",
}
H = W.frame([0.43, 0.61, 0.66], [0.9, -0.2, -0.4])
G0 = 456.0
P, HIGH = 21.0, 23.0                                             # from bump to bump, and one block's height
SPOTS = [W.unit(H @ d) for d in W.fibonacci(9)]
ball = lambda x, y, z, c, r: sum(((v - m) / s) ** 2 for v, m, s in zip((x, y, z), c, r)) < 1


def duck(x, y, z):
    if ball(x, y, z, (5.6, 0, 11.6), (2.6, 2.0, 1.1)):
        return 1
    if ball(x, y, z, (2.2, 0, 11.6), (3.7, 3.7, 3.9)):
        return 2 if abs(y) > 2.4 and 2.2 < x < 4.4 and 11.6 < z < 13.4 else 0
    if ball(x, y, z, (-0.8, 0, 4.4), (7.6, 5.4, 4.9)) or ball(x, y, z, (-7.4, 0, 7.6), (2.6, 2.6, 2.4)):
        return 1 if abs(y) > 4.2 and -4 < x < 2 and z > 3 else 0
    return None


def castle(x, y, z):
    for a in (-6.5, 6.5):
        for b in (-6.5, 6.5):
            if max(abs(x - a), abs(y - b)) < 2.6:
                if z < 13:
                    return None if max(abs(x - a), abs(y - b)) < 1.4 else (2 if z in (12.5, 3.5) else 0)
                if z < 14:
                    return 0 if (int(x - 0.5) + int(y - 0.5)) % 2 else None
    m = max(abs(x), abs(y))
    if 5.4 < m < 7.6 and min(abs(x), abs(y)) < 4.6 and z < 9:
        if y < 0 and abs(y) > 5 and abs(x) < 2.1 and z < 6:
            return None                                          # the gate
        if z > 8:
            return 1 if int(x + y + 40) % 2 else None
        return 1 if z > 7 else 0
    if m < 2.6 and z < 16:
        return (2 if z > 14 or int(z) % 5 == 4 else 1) if m > 1.4 or z > 15 else None
    return None


def rocket(x, y, z):
    r = math.hypot(x, y)
    R = 4.1 if 4 < z < 15 else 4.1 * math.sqrt(max(0, 1 - ((z - 15) / 7.0) ** 2)) if z >= 15 else 2.6 + 0.35 * z
    if r < R:
        if y < -2.6 and abs(x) < 1.6 and 10 < z < 13:
            return None                                          # a round window
        return 1 if z > 16 or 6 < z < 8 else 0
    if z < 8.5 and min(abs(x), abs(y)) < 0.9 and r < 8.4 - 0.62 * z:
        return 2
    return None


def beast(x, y, z):
    if ball(x, y, z, (-1, 0, 7.2), (6.0, 3.3, 3.4)):
        return 1 if z > 9.2 and abs(y) < 1.1 else 0
    for a, b in ((-4, -2), (-4, 2), (2, -2), (2, 2)):
        if abs(x - a) < 1.1 and abs(y - b) < 1.1 and z < 6:
            return 2 if z < 1 else 0
    t = (z - 8.0) / 9.0
    if 0 < t < 1 and math.hypot(x - 4.2 - 2.6 * t, y) < 1.75 - 0.35 * t:
        return 0
    if ball(x, y, z, (8.6, 0, 17.2), (2.9, 1.7, 1.6)):
        return 2 if abs(y) > 0.9 and z > 17 and 8 < x < 9 else 0
    t = (-5.5 - x) / 7.0
    if 0 < t < 1 and math.hypot(y, z - 6.8 + 5.0 * t) < 2.0 - 1.4 * t:
        return 1 if t > 0.55 else 0
    return None


def rainbow(x, y, z):
    r = math.hypot(x, z)
    if abs(y) < 1.1 and 6.6 < r < 12.7:
        return int((r - 6.6) / 1.55) % 4 if int((r - 6.6) / 1.55) % 4 < 3 else 3
    for a in (-9.6, 9.6):
        if ball(x, y, z, (a, 0, 0.6), (3.8, 3.4, 2.3)):
            return 3
    return None


def house(x, y, z):
    m = max(abs(x) / 7.6, abs(y) / 6.0)
    if z < 7 and m < 1:
        if max(abs(x) - 6.6, abs(y) - 5.0) < 0:
            return None
        if y < 0 and abs(x) < 1.6 and z < 5 or 2 < z < 5 and (3 < abs(x) < 5.4 or 1 < abs(y) < 3.2 and abs(x) > 6.4):
            return None                                          # the door and the windows
        return 0 if z < 1 or z > 6 else 3
    if 7 <= z < 14.5 and abs(y) < 7.3 - (z - 7) and abs(y) > 5.3 - (z - 7) and abs(x) < 8.6:
        return 1
    if 7 <= z < 14 and abs(y) < 6 - (z - 7) and 6.6 < abs(x) < 7.6:
        return 3
    if abs(x - 4.5) < 1.1 and abs(y - 2.5) < 1.1 and 9 < z < 16:
        return 2
    return None


def tree(x, y, z):
    if max(abs(x), abs(y)) < 1.6 and z < 8:
        return 1
    for c, r in (((0, 0, 11.4), (6.4, 6.4, 4.6)), ((1.0, 0.5, 15.6), (4.2, 4.2, 3.4))):
        if ball(x, y, z, c, r):
            return 2 if (int(3 * x) * 7 + int(2 * y) * 5 + int(z) * 11) % 13 == 0 else 0
    return None


def car(x, y, z):
    for a in (-5.0, 5.0):
        if math.hypot(x - a, z - 2.2) < 2.4 and 3.4 < abs(y) < 5.6:
            return 2 if math.hypot(x - a, z - 2.2) > 1.2 else 3
    if abs(x) < 9.2 and abs(y) < 4.6 and 2 < z < 6 - (1 if x > 6 else 0):
        return 1 if z < 3 or abs(x) > 8.2 else 0
    if -5.6 < x < 3.6 - 0.8 * (z - 6) and abs(y) < 4.2 and 6 <= z < 10:
        side = abs(y) > 3.0 or x > 2.6 - 0.8 * (z - 6) or x < -4.6
        return 0 if z > 9 else (3 if (abs(x + 1) < 0.9 or x < -4.6) else None) if side else None
    return None


SHAPES = (castle, duck, rocket, rainbow, beast, house, tree, car, duck)


def lay(w, k):
    """Work out which places are filled, keep the outside, and lay it in courses that break their joints."""
    f = SHAPES[k]
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.8 * k + 0.5
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    palette = [W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3], W.BLUE]
    n = 14
    s = 0.86 if k == 8 else 1.0
    G = {}
    for i in range(-n, n):
        for j in range(-n, n):
            for h in range(24):
                c = f(i + 0.5, j + 0.5, h + 0.5)
                if c is not None:
                    G[i, j, h] = c
    shell = {q: c for q, c in G.items() if any((q[0] + u, q[1] + v, q[2] + z) not in G for u, v, z in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)))}
    foot = d * (G0 + 6)
    used = set()
    for h in range(24):
        along = h % 2
        for q in sorted((q for q in shell if q[2] == h), key=lambda q: (q[1 - along], q[along])):
            if q in used:
                continue
            run = [q]
            while len(run) < 4:
                nxt = tuple(v + (1 if m == along else 0) for m, v in enumerate(run[-1]))
                if nxt in shell and nxt not in used and shell[nxt] == shell[q]:
                    run.append(nxt)
                else:
                    break
            used.update(run)
            m = np.mean(run, axis=0) + 0.5
            w.part = "block"
            w.plate(foot + (x * m[0] + y * m[1]) * P * s + d * (h + 0.5) * HIGH * s, d, (x, y)[along], (P * 0.93 * s, HIGH * 0.93 * s, P * s * (len(run) - 0.07)), palette[shell[q]])
            for r in run:
                if (r[0], r[1], h + 1) not in G and (r[0] + r[1]) % 2 == 0:
                    w.part = "bump"
                    w.plate(foot + (x * (r[0] + 0.5) + y * (r[1] + 0.5)) * P * s + d * ((h + 1) * HIGH + 2.4) * s, d, W.unit(x + y), (P * 0.48 * s, 5 * s, P * 0.48 * s), palette[shell[q]])
    w.sow(foot + x * 250 - d * 4, d, (W.CLIMB, W.BED, W.WATER)[k % 3])


def loose(w):
    """The ones that are always on the floor when you have no shoes on, only here they are in the air."""
    n = 0
    for m, d in enumerate(W.fibonacci(90) @ H.T):
        c = d * (680 + 400 * ((m * 0.618) % 1.0))
        if any(np.linalg.norm(c - s * max(G0, min(G0 + 480, c @ s))) < 255 for s in SPOTS):
            continue
        rng = np.random.default_rng(SEED + m)
        g = W.unit(rng.normal(size=3))
        u = W.unit(np.cross(g, rng.normal(size=3)))
        v = np.cross(g, u)
        team = W.TEAMS[m % 3]
        L, B = ((4, 2), (2, 2), (3, 2), (6, 2))[m % 4]
        w.part = "loose"
        for z in range(2):
            w.plate(c + v * (z - 0.5) * P, g, u, (P * 0.97, HIGH, P * L), team)
        for i in range(L):
            for j in range(B):
                w.plate(c + u * (i - (L - 1) / 2) * P + v * (j - 0.5) * P + g * (HIGH / 2 + 3), g, u, (P * 0.52, 5, P * 0.52), team)
        n += 1


def floor(w):
    """One great plate, all bumps, in three colours laid as somebody meant them to be a map."""
    N = land.noise(SEED, 1.7)
    for i, d in enumerate(W.fibonacci(1250) @ H.T):
        a, _ = W.tangent_pair(d)
        v = N(d)
        team = W.TEAMS[0] if v > 0.42 else W.TEAMS[1] if v < -0.42 else W.BLUE
        w.part = "plate"
        w.plate(d * (G0 - 14), d, a, (36, 8, 36), team)
        w.part = "peg"
        w.plate(d * (G0 - 6), d, a, (16, 7, 16), team if team != W.BLUE or i % 6 else W.TEAMS[2])
        if i % 47 == 0:
            w.sow(d * (G0 - 1), d, (W.BED, W.CLIMB, W.WATER)[(i // 47) % 3])


def build(w):
    for k in range(9):
        lay(w, k)
    loose(w)
    floor(w)
    land.first(w, "block", "bump", "loose", "peg", "plate")


def by(k, side, out, up, aim=170.0, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.8 * k + 0.5
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    c = d * (G0 + aim)
    return {"pos": (c + x * side + y * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "castle": by(0, 210, -390, 190),
    "duck": by(1, 330, -300, 50),
    "rocket": by(2, -260, -380, 40, 230),
    "rainbow": by(3, 100, -430, 20, 130),
    "beast": by(4, 160, -430, 60, 200),
    "house": by(5, 250, -360, 80),
}
PARTS = {"nucleus": "Scaffold", "membrane": "Puzzle", "cytoplasm": ("Playroom", "streams"), "sky": "Holdeverything"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 6), ("Hare", "Time", 5), ("Firefly", "Charge", 5), ("Swallow", "Space", 5))]
HIVES = []
