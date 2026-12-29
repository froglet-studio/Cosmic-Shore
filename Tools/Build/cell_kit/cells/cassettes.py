"""Seven tapes, and what was on them.

A cassette is a hundred metres of rust on a ribbon thinner than a hair, wound on two wheels. The machine pulls it past at a hand's breadth a second.
Sooner or later the machine wants more than its share. Then you need a pencil, and an afternoon.
"""
import math

import numpy as np

import land
import world as W

KEY = "cassettes"
SEED = 1249
NAME = "Needs a Pencil"
DESCRIPTION = "Seven cassettes as big as ballrooms, and the machine has eaten every one. Loops of tape pour out and round the world, twisting as they go. Fly in at a window, between the turning reels, and follow the ribbon out."
ORIGIN = {
    "maker": "a spinner that puts its whole life on one thread",
    "today": "thread here is laid in webs (Orb Webs) or wound in a ball (Ball of Yarn)",
    "needs": "a flat ribbon that remembers which side is out",
}
H = W.frame([0.62, 0.49, 0.61], [0.8, -0.4, 0.2])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(7)]
A, B, C = 330.0, 212.0, 58.0                                     # across, up and through


def place(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 2.05 * k + 0.4
    x = a * math.cos(t) + b * math.sin(t)
    up = W.unit(d + 0.42 * x * math.sin(1.9 * k + 1) + 0.25 * np.cross(d, x) * math.cos(2.3 * k))
    x = W.unit(x - up * (x @ up))
    return d * (800 + 35 * math.sin(2.2 * k)), x, up, np.cross(x, up)


def cassette(w, k):
    c, x, y, z = place(k)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    at = lambda u, v, q=0.0: c + x * u + y * v + z * q
    # the shell's edge, all the way round, wider at the foot where the head goes in
    w.part = "edge"
    for (p, q) in (((-A / 2, B / 2), (A / 2, B / 2)), ((A / 2, B / 2), (A / 2, -B / 2)), ((-A / 2, B / 2), (-A / 2, -B / 2))):
        p, q = np.array(p), np.array(q)
        L = np.linalg.norm(q - p)
        n = int(L // 30)
        g = (q - p) / L
        o = np.array([g[1], -g[0]])
        o = o if o @ p > 0 else -o
        for i in range(n):
            m = p + g * L * (i + 0.5) / n
            for s in (1, -1):
                w.plate(at(*m, s * C / 4), x * o[0] + y * o[1], x * g[0] + y * g[1], (C / 2 * 0.92, 7, L / n * 0.94), team)
    # both faces: a dark shell with a paper label round a long window
    for s in (1, -1):
        nx, ny = 12, 8
        for i in range(nx):
            for j in range(ny):
                u, v = (i + 0.5) / nx - 0.5, (j + 0.5) / ny - 0.5
                if j in (3, 4) and 2 <= i <= 9:                  # the window, and the wheels behind it
                    continue
                label = 1 <= i <= 10 and 2 <= j <= 6
                w.part = "label" if label else "shell"
                if label:
                    hue = (other, third, W.BLUE, other, W.BLUE)[j - 2] if j != 6 else W.BLUE
                else:
                    hue = team
                w.plate(at(u * (A - 12), v * (B - 12), s * (C / 2 + (5 if label else 0))), z * s, x, (B / ny * 0.88, 5, A / nx * 0.90), hue)
        w.part = "pen"                                           # somebody's writing on the label
        for i in range(7):
            w.plate(at(-100 + 31 * i, 65, s * (C / 2 + 12)), z * s, W.unit(x + y * (0.9 if i % 2 else -0.9)), (5, 4, 22), W.TEAMS[(k + 2) % 3])
        for (u, v) in ((-1, 1), (1, 1), (-1, -1), (1, -1)):
            w.plate(at(u * (A / 2 - 14), v * (B / 2 - 14), s * (C / 2 + 9)), z * s, W.unit(x + y), (12, 5, 12), W.BLUE)
        w.part = "foot"                                          # the thick part at the bottom
        for i in range(8):
            w.plate(at((i - 3.5) * 29, -B / 2 + 15, s * (C / 2 + 11)), z * s, x, (30, 7, 27), other if i in (0, 7) else W.BLUE)
    # two wheels with six teeth inside, and the tape wound on them
    full = 0.15 + 0.7 * ((k * 0.382) % 1.0)
    for m, (u, f) in enumerate(((-A * 0.215, full), (A * 0.215, 1 - full))):
        w.part = "hub"
        for i in range(12):
            e = math.tau * i / 12
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(at(u, 0) + o * 25, o, np.cross(z, o), (C * 0.78, 5, 12), third)
            if i % 2 == 0:
                w.plate(at(u, 0) + o * 17, z, o, (6, C * 0.6, 10), third)
        w.part = "pack"
        for j in range(int(1 + 3 * f)):
            r = 36 + 12.5 * j
            n = int(math.tau * r / 21)
            for i in range(n):
                e = math.tau * i / n
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(at(u, 0) + o * r, o, np.cross(z, o), (C * 0.62, 8, math.tau * r / n * 0.93), W.BLUE if j % 2 else other)


def smooth(P, n):
    """A line that goes through every point given it."""
    P = [np.array(p) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    Q = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for t in np.linspace(0, 1, n, endpoint=False):
            Q.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - 3 * c + d - a) * t ** 3))
    Q.append(P[-2])
    return np.array(Q)


def tape(w, k):
    """Out of the bottom of one, up in loops, and in at the bottom of the next. It twists as it goes."""
    rng = np.random.default_rng(SEED + k)
    c, x, y, z = place(k)
    c2, x2, y2, z2 = place((k + 1) % 7)
    for m in range(2):                                           # the way out and the way back
        s = 1 if m else -1
        start = [c + x * s * A * 0.30 - y * B * 0.42, c + x * s * A * 0.30 - y * (B * 0.5 + 45), c + x * s * A * 0.55 - y * (B * 0.5 + 95) + z * 60 * s]
        if m == 0:
            end = [c2 - x2 * s * A * 0.55 - y2 * (B * 0.5 + 95) + z2 * 60 * s, c2 - x2 * s * A * 0.30 - y2 * (B * 0.5 + 45), c2 - x2 * s * A * 0.30 - y2 * B * 0.42]
            a, b = W.unit(start[-1]), W.unit(end[0])
            side = W.unit(np.cross(a, b))
            mid = []
            for i in range(1, 12):
                t = i / 12
                d = W.unit(a * (1 - t) + b * t)
                g = W.unit(np.cross(side, d))
                e = math.tau * 2.0 * t * 1.0 + k
                mid.append(d * (650 + 330 * math.sin(math.pi * t) * (0.55 + 0.45 * math.sin(e * 1.5))) + side * 150 * math.sin(e) * math.sin(math.pi * t) + g * 70 * math.cos(e * 1.5) * math.sin(math.pi * t))
            P = start + mid + end
        else:                                                    # a tangle by the side of it, down on the floor and up again
            d0 = W.unit(start[-1])
            u, v = W.tangent_pair(d0)
            P = list(start)
            for i in range(17):
                e = i * 1.15 + k
                R = 120 + 55 * math.sin(1.7 * i + k)
                P.append(W.unit(d0 + 0.10 * (u * math.cos(0.4 * i) + v * math.sin(0.4 * i))) * (610 + 85 * math.sin(2.3 * i + k)) + (u * math.cos(e) + v * math.sin(e)) * R)
        Q = W.resample(smooth(P, 16), 25)
        n = len(Q)
        G = np.gradient(Q, axis=0)
        w.part = "tape"
        prev = W.unit(np.cross(G[0], z))
        for i in range(n - 1):
            g = W.unit(Q[i + 1] - Q[i])
            if np.linalg.norm(Q[i]) < G0 + 24:
                continue
            prev = W.unit(prev - g * (prev @ g))
            q = 1.1 * math.sin(i * 0.085 + k + 2 * m) * min(1, i / 12, (n - i) / 12)
            o = prev * math.cos(q) + np.cross(g, prev) * math.sin(q)
            w.plate((Q[i] + Q[i + 1]) / 2, o, g, (30, 4, 24.5), W.TEAMS[(k + 1 + m) % 3] if math.sin(i * 0.21) > -0.75 else W.BLUE)


def pencil(w, k):
    """The tool for the job, put through the left-hand wheel."""
    c, x, y, z = place(k)
    q = c - x * A * 0.215
    team = W.TEAMS[(k + 1) % 3]
    w.part = "pencil"
    for j in range(17):
        h = -150 + 25 * j
        for i in range(6):
            e = math.tau * (i + 0.5) / 6
            o = x * math.cos(e) + y * math.sin(e)
            w.plate(q + z * h + o * 9, o, z, (8.5, 4, 23), team if j > 1 else W.BLUE)
    for j in range(3):                                           # sharpened
        for i in range(6):
            e = math.tau * (i + 0.5) / 6
            o = x * math.cos(e) + y * math.sin(e)
            r = 9 - 3 * j
            w.plate(q + z * (274 + 17 * j) + o * r * 0.8, W.unit(o + 0.2 * z), W.unit(z - 0.2 * o), (max(2.5, r * 0.8), 3, 15), W.BLUE if j < 2 else W.TEAMS[(k + 2) % 3])


def ground(w):
    """The lid of the machine: ribbed all round, with dials and a grille."""
    for j in range(41):
        q = math.pi * (j + 0.5) / 41
        R = G0 * math.sin(q)
        n = max(4, int(math.tau * R / 30))
        u, y, v = H[:, 0], H[:, 1], H[:, 2]
        for i in range(n):
            e = math.tau * i / n
            d = y * math.cos(q) + (u * math.cos(e) + v * math.sin(e)) * math.sin(q)
            w.part = "lid"
            band = j % 6
            level = 0.5 + 0.5 * math.sin(3 * e + 0.9 * (j // 6)) * math.cos(7 * e)
            lit = band in (2, 3) and level > 0.35
            w.plate(d * (G0 + (7 if band in (2, 3) else 0)), d, np.cross(y, d), (math.pi * G0 / 41 * 0.88, 6, math.tau * R / n * 0.88), W.TEAMS[(j // 6 + int(3 * i / n)) % 3] if lit else W.BLUE)
            if (i + 7 * j) % 47 == 0:
                w.sow(d * (G0 + 12), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(7):
        cassette(w, k)
        tape(w, k)
    for k in (1, 4):
        pencil(w, k)
    ground(w)
    land.first(w, "pencil", "hub", "pen", "tape", "pack", "foot", "label", "edge", "shell", "lid")


def by(k, u, v, q, fov=80, aim=(0, 0, 0)):
    c, x, y, z = place(k)
    return {"pos": (c + x * u + y * v + z * q).tolist(), "target": (c + x * aim[0] + y * aim[1] + z * aim[2]).tolist(), "fov": fov, "up": y.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "face": by(0, 60, 40, 330),
    "pencil": by(1, -260, 160, 330),
    "tape": by(2, 330, -160, 260, 86, (60, -160, 0)),
    "foot": by(3, -200, -290, 240, 86, (0, -90, 0)),
    "reel": by(5, 40, 20, 120, 90, (-60, 0, 0)),
}
PARTS = {"nucleus": "Gramophones", "membrane": "Telegraph", "cytoplasm": ("Note", "streams"), "sky": "Circuitboard"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 5), ("Hummingbird", "Space", 5))]
HIVES = []
