"""You were in. You were in all day. You were sitting by the door.

There is a card on the mat. It says that they called, and that your parcel is being looked after, and it does not say by whom.
"""
import math

import numpy as np

import land
import world as W

KEY = "parcels"
SEED = 1607
NAME = "Sorry We Missed You"
DESCRIPTION = "Five conveyor belts run right round the world at five heights, crossing over and under one another with a parcel on them every few yards. Scanning gates stand across them, spiral chutes drop from the top to the floor, and stacks lean where the chutes come out. Ride above a belt, duck under the next, and corkscrew down a chute."
ORIGIN = {
    "maker": "everything that anybody ever sent to anybody",
    "today": "things that travel round here race or fly (The Peloton, Always Missing)",
    "needs": "a road that does the moving while the traffic sits still",
}
H = W.frame([0.52, 0.65, 0.55], [0.84, -0.11, -0.54])
G0 = 456.0
BELTS = [(W.unit(H @ np.array(v, float)), r, z) for v, r, z in (
    ((0.1, 1.0, 0.15), 570, 0.0), ((1.0, 0.25, -0.2), 662, 1.0), ((-0.15, 0.30, 1.0), 754, 2.1), ((0.75, 0.7, 0.5), 846, 3.0), ((-0.6, 0.75, -0.55), 938, 4.2))]
CHUTES = W.fibonacci(6) @ W.frame([0.3, 0.9, 0.3], [1, 0, 0]).T @ H.T


def run(k, e):
    """Where the belt is, which way it is going and which way is up, at angle e round it."""
    A, r, z = BELTS[k]
    a, b = W.tangent_pair(A)
    R = lambda x: r + 21 * math.sin(3 * x + z)
    p = lambda x: (a * math.cos(x) + b * math.sin(x)) * R(x)
    g = W.unit(p(e + 0.004) - p(e - 0.004))
    c = p(e)
    u = W.unit(c - g * (c @ g))
    return c, g, u, np.cross(u, g)


def box(w, c, u, g, size, hue, tape, shut=True):
    """Six sides, tape over the top, and a label nobody can read."""
    s = np.cross(u, g)
    x, y, h = size
    for v, a, b, half, wide, long in ((s, u, g, x, h, y), (-s, u, g, x, h, y), (g, u, s, y, h, x), (-g, u, s, y, h, x)):
        w.plate(c + v * half + u * h, v, b, (2 * wide * 0.96, 5, 2 * long * 0.92), hue)
    if shut:
        for z in (1, -1):
            w.plate(c + s * z * x * 0.56 + u * (2 * h + 1), u, g, (x * 0.80, 5, 2 * y * 0.96), hue)
        w.plate(c + u * (2 * h + 3), u, g, (x * 0.24, 6, 2 * y * 0.98), tape)
        w.plate(c + g * (y + 5) + u * h, g, u, (x * 0.24, 4, 2 * h * 0.9), tape)
        w.plate(c + s * (x + 5) + u * h * 1.1 + g * y * 0.3, s, g, (h * 0.7, 4, y * 0.8), W.BLUE)
    else:
        for v, half, long in ((s, x, y), (-s, x, y), (g, y, x), (-g, y, x)):
            o = W.unit(v * 0.8 + u * 0.6)
            w.plate(c + v * half + u * 2 * h + o * half * 0.45, W.unit(np.cross(o, np.cross(u, v))), o, (2 * long * 0.9, 4, half * 0.8), hue)


def belts(w):
    rng = np.random.default_rng(SEED)
    for k, (A, r, z) in enumerate(BELTS):
        hue = W.TEAMS[k % 3]
        n = round(math.tau * r / 32)
        for i in range(n):
            c, g, u, s = run(k, math.tau * i / n)
            w.part = "belt"
            w.plate(c, u, s, (28, 6, 74), W.BLUE if i % 6 else hue)
            w.part = "rail"
            for q in (1, -1):
                w.plate(c + s * q * 45 + u * 1, s, g, (17, 7, 32 * 0.95), hue)
            if i % 2 == 0:
                w.part = "roller"
                w.plate(c - u * 13, g, s, (11, 11, 66), hue if i % 4 else W.BLUE)
        e = 0.0
        m = 0
        gates = [0.5 + math.tau * q / 3 + 0.4 * k for q in range(3)]
        while e < math.tau - 0.10:
            y = rng.uniform(18, 34)
            x = rng.uniform(17, 29)
            h = rng.uniform(12, 27)
            c, g, u, s = run(k, e)
            turn = rng.uniform(-0.35, 0.35)
            g2 = g * math.cos(turn) + s * math.sin(turn)
            w.part = "parcel"
            box(w, c + u * 6, u, g2, (x, y, h), W.TEAMS[(k + 1 + m % 2) % 3], W.BLUE if m % 3 else hue)
            e += (2 * y + rng.uniform(75, 150)) / r
            m += 1
        for e in gates:                                          # something that goes beep
            c, g, u, s = run(k, e)
            w.part = "gate"
            P = [c + s * 72 - u * 14 + u * q for q in np.linspace(0, 88, 4)] + [c + u * 74 + s * 72 * math.cos(a) + u * 48 * math.sin(a) for a in np.linspace(0.15, math.pi - 0.15, 9)] + [c - s * 72 - u * 14 + u * q for q in np.linspace(88, 0, 4)]
            P = W.resample(np.array(P), 28)
            for j in range(len(P) - 1):
                v = W.unit(P[j + 1] - P[j])
                for q in (1, -1):
                    w.plate((P[j] + P[j + 1]) / 2 + g * 15 * q, np.cross(g, v), v, (24, 9, 27), W.TEAMS[(k + 2) % 3] if q > 0 else W.BLUE)
        w.part = "leg"
        for i in range(9):
            c, g, u, s = run(k, math.tau * (i + 0.37 * k) / 9)
            far = np.linalg.norm(c)
            q = max(1, round((far - G0 - 22) / 36))
            for z2 in (1, -1):
                for j in range(q):
                    p = c - u * 24 + s * z2 * 45 - W.unit(c) * (j + 0.5) * (far - G0 - 22) / q
                    w.plate(p, s, W.unit(c), (9, 9, (far - G0 - 22) / q * 0.95), W.BLUE)


def chutes(w):
    for k, d in enumerate(CHUTES):
        a, b = W.tangent_pair(d)
        hue = W.TEAMS[k % 3]
        turns, top, R = 3.4, 940.0, 74.0
        at = lambda t: d * (top - (top - G0 - 12) * t) + (a * math.cos(math.tau * turns * t + k) + b * math.sin(math.tau * turns * t + k)) * R
        P = W.resample(np.array([at(t) for t in np.linspace(0, 1, 260)]), 33)
        for j in range(len(P) - 1):
            g = W.unit(P[j + 1] - P[j])
            m = (P[j] + P[j + 1]) / 2
            o = m - d * (m @ d)
            o = W.unit(o - g * (o @ g))
            u = np.cross(g, o)
            u = u if u @ d > 0 else -u
            w.part = "chute"
            w.plate(m, W.unit(u - o * 0.25), g, (44, 6, 31), hue)
            w.plate(m + o * 27 + u * 15, W.unit(o + u * 0.2), g, (26, 6, 34), W.TEAMS[(k + 1) % 3] if j % 3 else W.BLUE)
            if j % 9 == 5:
                w.part = "parcel"
                box(w, m + u * 6 - o * 2, u, g, (13, 16, 11), W.TEAMS[(k + 2) % 3], W.BLUE)
        w.part = "pole"
        for j in range(14):
            w.plate(d * (G0 + 10 + 35 * j), a, d, (15, 15, 33), W.TEAMS[(k + 1) % 3] if j % 2 else W.BLUE)


def stacks(w):
    """What has been signed for by a neighbour."""
    rng = np.random.default_rng(SEED + 1)
    n = 0
    for d in W.fibonacci(70) @ H.T:
        if max(d @ c for c in CHUTES) > math.cos(0.30) or min(abs(d @ BELTS[0][0]), 1) < 0.16 or n >= 20:
            continue
        a, b = W.tangent_pair(d)
        c = d * (G0 - 8)
        up = d
        w.part = "stack"
        for i in range(1 + (n * 3) % 4):
            x, y, h = 38 - 6 * i + rng.uniform(-3, 3), 44 - 6 * i + rng.uniform(-3, 3), 25 - 2.5 * i
            t = rng.uniform(0, 3)
            g = a * math.cos(t) + b * math.sin(t)
            g = W.unit(g - up * (g @ up))
            box(w, c, up, g, (x, y, h), W.TEAMS[(n + i) % 3], W.BLUE, not (n % 5 == 2 and i == (n * 3) % 4))
            c = c + up * (2 * h + 8) + a * rng.uniform(-7, 7)
        n += 1


def ground(w):
    """A shed floor, with the painted arrows that keep it all going one way."""
    A = BELTS[0][0]
    f, s = W.tangent_pair(A)
    m = 47
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = G0 * math.sin(q)
        n = max(4, round(math.tau * r / 38))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = f * math.cos(e) + s * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            lane = (j % 12)
            v = (e * 7 / math.tau * 4 - abs(lane - 3) * 0.32) % 4
            arrow = lane <= 6 and v < 0.62
            line = lane in (8, 10)
            w.part = "floor"
            w.plate(d * (G0 - (11 if arrow or line else 17)), d, np.cross(A, o), (28, 6, math.tau * r / n * 0.95), W.TEAMS[(j // 12) % 3] if arrow else W.TEAMS[(j // 12 + 1) % 3] if line and i % 3 else W.BLUE)
            if lane == 9 and (i + j) % 7 == 0:
                w.sow(d * (G0 - 9), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    belts(w)
    chutes(w)
    stacks(w)
    ground(w)
    land.first(w, "parcel", "gate", "belt", "rail", "chute", "stack", "roller", "pole", "leg", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else up).tolist()}


def ride(k, e, h, on=0.42, side=0.0, fov=92):
    c, g, u, s = run(k, e)
    return look(c + u * h + s * side, run(k, e + on)[0] + u * h * 0.4, fov)


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "ride": ride(2, 0.3, 95),
    "gate": ride(3, 1.35, 60, 0.35, 12),
    "chute": look(CHUTES[1] * 820 + W.tangent_pair(CHUTES[1])[0] * 330, CHUTES[1] * 730, 86),
    "floor": look(CHUTES[3] * 540 + W.tangent_pair(CHUTES[3])[1] * 420, CHUTES[3] * 620, 94),
    "cross": look(W.unit(np.cross(BELTS[1][0], BELTS[3][0])) * 1010 + BELTS[1][0] * 210, W.unit(np.cross(BELTS[1][0], BELTS[3][0])) * 740, 86),
}
PARTS = {"nucleus": "Meander", "membrane": "Thisisyourcard", "cytoplasm": ("Splinter", "streams"), "sky": "Knewhewouldcome"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 5), ("Beetle", "Mass", 6), ("Swallow", "Space", 5), ("Firefly", "Charge", 4))]
HIVES = []
