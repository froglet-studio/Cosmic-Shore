"""Every way the river has ever gone, hung up one above another, with this year's at the bottom.

A river cannot keep still. It eats the outside of each bend and leaves sand on the inside, so the bends grow and creep until one cuts itself off.
At the sea it drops the last of what it carried, blocks its own way out, and goes round both sides.
"""
import math

import numpy as np

import land
import world as W

KEY = "delta"
SEED = 1231
NAME = "Every Way It Went"
DESCRIPTION = "Five rivers wind down to the sea and split into fingers, and over each one hang the ways it used to go, the oldest highest up. Follow a river of two hundred years ago, take whichever fork you like, and drop through to the next."
ORIGIN = {
    "maker": "water carrying more than it can hold, and putting it down where it slows",
    "today": "one river here winds round the world and closes (Riverrun)",
    "needs": "a channel that forks, and a memory of where it was",
}
H = W.frame([0.44, 0.71, 0.55], [0.8, -0.5, 0.0])
G0 = 456.0
AGES = 4
TOP = H[:, 1]                                                    # the hills; the sea is all round the other end


def line(k, q):
    """A point q down the k-th river's own side of the world, and the way down from there."""
    e = math.tau * k / 5
    o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
    return TOP * math.cos(q) + o * math.sin(q), o * math.cos(q) - TOP * math.sin(q)


def rise(age):
    return G0 + 14 + 108 * age + 14 * age * age


def walk(at, head, n, turn, step):
    """Steps over a ball: `at` a direction, `head` a way to go, `turn` how much to bear left at each step."""
    P = [at]
    for i in range(n):
        side = np.cross(at, head)
        q = turn(i / n)
        head = W.unit(head * math.cos(q) + side * math.sin(q))
        at, head = W.unit(at * math.cos(step) + head * math.sin(step)), W.unit(head * math.cos(step) - at * math.sin(step))
        P.append(at)
    return P, at, head


def ribbon(w, P, r, wide, team, edge, dip=0.0):
    """Water down the middle and a raised bank down either side."""
    P = np.array(P)
    n = len(P)
    hs = r - dip * np.linspace(0, 1, n)
    C = P * hs[:, None]
    G = np.gradient(C, axis=0)
    S = np.array([W.unit(np.cross(g, p)) for g, p in zip(G, P)])
    up = lambda q: q
    w.part = "water"
    w.rod(C, wide, 5, 30, team, normal=up, fill=0.93)
    w.part = "bank"
    for z in (1, -1):
        w.rod(C + S * z * (wide / 2 + 5.5) + P * 4, 7, 11, 27, edge, normal=up, fill=0.93)


def fork(w, at, head, r, wide, depth, team, tip, rng):
    """Two ways out where there was one, and a fan of silt at the end of the last."""
    for z in (1, -1):
        q = z * (0.40 + 0.07 * depth) + 0.05 * rng.normal()
        h = W.unit(head * math.cos(q) + np.cross(at, head) * math.sin(q))
        P, a, b = walk(at, h, 5 + 2 * depth, lambda t, z=z: -z * 0.035 * depth, 0.036)
        w.part = "finger"
        w.rod(np.array(P[1:]) * r, wide, 5, 25, team, normal=lambda q: q, fill=0.93)
        if depth:
            fork(w, a, b, r, wide * 0.76, depth - 1, team, tip, rng)
        else:
            w.part = "silt"
            side = np.cross(a, b)
            for i in range(-1, 2):
                e = i * 0.62
                g = b * math.cos(e) + side * math.sin(e)
                w.plate(W.unit(a + g * 0.050) * r, a, W.unit(g - a * (g @ a)), (13, 5, 30), tip)


def river(w, k):
    for age in range(AGES):
        rng = np.random.default_rng(SEED + 17 * k + age)
        # a bend is a sine of the way you have come, not of the way you are going (Langbein and Leopold, 1966)
        swing = 1.28 - 0.10 * age
        waves = 2.0
        shift = 0.75 * age + 1.1 * k
        n = 44
        at, down = line(k, 0.52)
        P, bends = [at], []
        for i in range(n):
            t = i / n
            q = swing * math.sin(math.tau * waves * t + shift) * min(1, 6 * t + 0.2, 6 * (1 - t))
            south = -TOP - at * (-TOP @ at)
            south = W.unit(south)
            head = south * math.cos(q) + np.cross(at, south) * math.sin(q)
            bends.append(q)
            at = W.unit(at * math.cos(0.032) + head * math.sin(0.032))
            P.append(at)
        r = rise(age)
        team, tip = W.TEAMS[age % 3], W.TEAMS[(age + 1) % 3]
        ribbon(w, P, r, 50 - 3 * age, team, W.BLUE)
        south = W.unit(-TOP - at * (-TOP @ at))
        fork(w, at, south, r, 34 - 2 * age, 2, team, tip, rng)
        w.part = "lake"                                          # bends that were cut off, each beside the river it was part of
        for i in range(4, n - 5):
            if bends[i - 1] * bends[i + 1] < 0 and abs(bends[i]) < abs(bends[i - 1]) and abs(bends[i]) <= abs(bends[i + 1]):
                south = W.unit(-TOP - P[i] * (-TOP @ P[i]))
                s = np.cross(P[i], south) * (1 if bends[i - 1] > 0 else -1)
                c = W.unit(P[i] + s * 0.135)
                L = [W.unit(c + (s * math.cos(e) + south * math.sin(e)) * 0.055) * r for e in np.linspace(-1.9, 1.9, 24)]
                w.rod(np.array(L), 19, 5, 20, team, normal=lambda q: q, fill=0.92)
        if age:                                                  # where it starts, it falls to the one below
            x0, down = line(k, 0.50)
            w.part = "fall"
            for m in range(3):
                x = W.unit(x0 + np.cross(x0, down) * (m - 1) * 0.024)
                w.rod([x * (r + 4), x * (rise(age - 1) + 12)], 11, 4, 26, team if m == 1 else W.BLUE, normal=down, fill=0.84)


def ground(w):
    """Mud and sand in level lines, wet where it is low."""
    N = land.noise(SEED + 1, 2.3)
    for i, d in enumerate(W.fibonacci(1900) @ H.T):
        sea = -(TOP @ d)
        if sea > 0.62:                                           # rings of swell, coming in
            q = math.acos(sea)
            w.part = "sea"
            n = W.unit(d + 0.25 * math.cos(q * 26) * W.unit(np.cross(np.cross(d, TOP), d)))
            w.plate(d * (G0 - 16 + 8 * math.sin(q * 26)), n, W.unit(np.cross(d, TOP)), (26, 5, 28), W.TEAMS[1] if math.sin(q * 26) > 0.55 else W.BLUE)
            if i % 31 == 0:
                w.sow(d * (G0 - 6), d, W.WATER)
            continue
        h = N(d)
        e = 1e-2
        a, b = W.tangent_pair(d)
        ga, gb = (N(W.unit(d + a * e)) - h) / e, (N(W.unit(d + b * e)) - h) / e
        n = W.unit(d - 0.022 * (a * ga + b * gb))
        level = abs(h * 3.0 - round(h * 3.0)) < 0.17
        w.part = "mud"
        w.plate(d * (G0 - 14 + 10 * h), n, W.unit(np.cross(n, a * ga + b * gb + 1e-6 * a)), (26, 5, 28), W.TEAMS[int(round(h * 3)) % 3] if level else W.BLUE)
        if i % 47 == 0:
            w.sow(d * (G0 - 6 + 10 * h), d, (W.WATER, W.BED, W.WATER)[(i // 47) % 3])


def build(w):
    for k in range(5):
        river(w, k)
    ground(w)
    land.first(w, "water", "lake", "finger", "silt", "bank", "fall", "mud", "sea")


def seen(k, on, age, back, side, up, fov=84):
    d, g = line(k, on)
    c = d * rise(age)
    return {"pos": (c - g * back + np.cross(d, g) * side + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "layers": seen(0, 1.2, 1, 60, 470, 60),
    "along": seen(1, 1.1, 2, 330, 60, 70),
    "fingers": seen(2, 1.85, 3, 160, 120, 260),
    "between": seen(3, 1.0, 1, 330, 60, 52),
    "source": seen(4, 0.55, 2, -60, 380, 60),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Contours", "cytoplasm": ("Boat", "streams"), "sky": "Tallships"}
FLORA = [
    {"species": "Cattail", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "Willow", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Charge", 5), ("Crane", "Time", 4), ("Dragonfly", "Space", 6), ("Hippo", "Mass", 3))]
HIVES = []
