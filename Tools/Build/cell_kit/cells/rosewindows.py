"""What is left of six great churches: the west windows, and the light still coming in.

The stone was only ever there to hold the holes. Each window is a wheel with an even number of petals, cut so thin that it stands by leaning on itself,
and late in the day the whole of it lies down on the floor in colour and starts to walk toward the door.
"""
import math

import numpy as np

import land
import world as W

KEY = "rosewindows"
SEED = 1259
NAME = "Late in the Day"
DESCRIPTION = "Six round windows stand up with no church round them, wheels of coloured glass in thin stone. The low sun comes through every pane and lays the whole window out again across the floor. Fly down the shafts of light and out through the glass."
ORIGIN = {
    "maker": "a see-through skin stretched on ribs, that keeps some of the light for itself",
    "today": "walls here are skins, and nothing lets a colour through them",
    "needs": "a pane that throws its own colour a long way off",
}
H = W.frame([0.41, 0.66, 0.63], [0.9, -0.3, -0.2])
G0 = 456.0
R = 178.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(6)]
FOLD = (12, 8, 10, 12, 8, 10)


def place(k):
    """The middle of the window, across it, up it, the way it faces, and the way the light goes."""
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.75 * k + 0.6
    z = a * math.cos(t) + b * math.sin(t)
    return d * 822, np.cross(d, z), d, z, W.unit(z * 0.80 - d * 0.60)


def pane(k, u, v):
    """Which colour the light is when it has come through the window at u, v. None where there is stone, or no window."""
    n = FOLD[k]
    r = math.hypot(u, v) / R
    e = math.atan2(v, u)
    c = lambda i: W.TEAMS[(k + i) % 3]
    if r < 0.15:
        return c(0)
    if r < 0.20 or r > 0.97:
        return None
    step = math.tau / n
    i = int(math.floor(e / step + 0.5))
    off = (e - i * step) / step                                  # -0.5 to 0.5 across a petal
    if r < 0.60:
        wide = 0.43 - 0.9 * max(0, r - 0.50)
        return None if abs(off) > wide else c(1) if r < 0.42 else c(0)
    if r < 0.66:
        return None
    x, y = r * math.cos(off * step) - 0.81, r * math.sin(off * step)
    q = math.hypot(x, y)
    size = min(0.135, 0.81 * math.sin(step / 2) * 0.90)
    if q < size:
        return c(2)
    return c(1) if abs(off) > 0.40 and (r > 0.86 or r < 0.73) else None


def window(w, k):
    c, x, y, z, ray = place(k)
    n = FOLD[k]
    step = math.tau / n
    hue = lambda i: W.TEAMS[(k + i) % 3]
    o = lambda e: x * math.cos(e) + y * math.sin(e)
    s = lambda e: y * math.cos(e) - x * math.sin(e)
    # glass
    w.part = "glass"
    w.plate(c, z, y, (30, 5, 30), hue(0))
    for i in range(8):
        e = math.tau * (i + 0.5) / 8
        w.plate(c + o(e) * 23, z, o(e), (15, 5, 8), hue(0))
    small = min(0.135, 0.81 * math.sin(step / 2) * 0.90) * R
    for i in range(n):
        e = i * step
        for j, r in enumerate((0.265, 0.365, 0.465, 0.555)):     # a petal, wide at the shoulder and pointed at the end
            wide = r * R * step * (0.74, 0.76, 0.76, 0.46)[j]
            w.plate(c + o(e) * r * R, z, o(e), (wide, 5, (0.092, 0.092, 0.092, 0.075)[j] * R), hue(1) if j < 2 else hue(0))
        m = c + o(e) * 0.81 * R                                  # and a round light beyond it
        w.plate(m, z, o(e), (small * 0.80, 5, small * 0.80), hue(2))
        for q in range(6):
            f = e + math.tau * q / 6
            w.plate(m + o(f) * small * 0.66, z, o(f), (small * 0.62, 5, small * 0.40), hue(2) if q % 2 else W.BLUE)
        f = e + step / 2
        for r, L in ((0.92, 0.07), (0.695, 0.06)):
            w.plate(c + o(f) * r * R, z, s(f), (L * R, 5, r * R * step * 0.24), hue(1))
    # stone, standing proud of the glass on both faces
    w.part = "stone"
    for r, wide, m in ((0.175, 7, 14), (0.63, 8, 2 * n), (1.02, 15, 3 * n), (1.13, 10, 3 * n)):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            w.plate(c + o(e) * r * R, z, s(e), (wide, 26 if r > 1 else 17, math.tau * r * R / m * 0.93), W.BLUE if r != 1.13 else hue(1))
    for i in range(n):
        e = (i + 0.5) * step
        w.rod([c + o(e) * 0.215 * R, c + o(e) * 0.60 * R], 5.5, 17, 24, W.BLUE, normal=z, fill=0.94)
        for g in (1, -1):                                        # the points where two ribs meet
            a, b = e - step / 2, 0.60 * R
            w.rod([c + o(a + g * step * 0.30) * 0.52 * R, c + o(a + g * step * 0.02) * b], 4, 14, 20, W.BLUE, normal=z, fill=0.9)


def wall(w, k):
    """Two leaning piers, a gable over the top, three tall lights below: as much church as is needed to hold it up."""
    c, x, y, z, ray = place(k)
    n = np.linalg.norm(c)
    hue = lambda i: W.TEAMS[(k + i) % 3]
    at = lambda u, v, q=0.0: c + x * u + y * v + z * q
    w.part = "pier"
    for g in (1, -1):
        for j in range(15):
            v = -352 + 28 * j
            u = g * (232 + 0.10 * (60 - v) * 0.35)
            wide = 40 - 1.1 * j
            w.plate(at(u, v), z, y, (wide, 46 - 1.6 * j, 26), hue(0) if j % 5 == 4 else W.BLUE)
        for j in range(5):                                       # a pinnacle, with knobs on
            w.plate(at(g * 238, 72 + 21 * j), z, y, (19 - 3.4 * j, 19 - 3.4 * j, 19), hue(2) if j % 2 else hue(0))
        P = [at(g * (222 - 222 * t), 95 + 175 * t + 24 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
        w.part = "gable"
        w.rod(np.array(P), 14, 30, 25, hue(1), normal=np.cross(z, P[-1] - P[0]), fill=0.93)
        w.part = "pier"
    for j in range(4):
        w.plate(at(0, 285 + 19 * j), z, y, (17 - 3 * j, 17 - 3 * j, 17), hue(2))
    for m in range(-1, 2):                                       # the lights below
        for j in range(5):
            v = -350 + 25 * j
            w.part = "glass"
            w.plate(at(m * 70, v), z, y, (42 if j < 4 else 26, 5, 22), hue(m + j) if (j + m) % 2 else W.BLUE)
        w.part = "stone"
        for g in (1, -1):
            w.rod([at(m * 70 + g * 28, -362), at(m * 70 + g * 28, -258), at(m * 70, -212)], 6, 18, 24, W.BLUE, normal=z, fill=0.93)


def light(w, k):
    """Through every pane and on down to the floor, in dashes, each the colour of its glass."""
    c, x, y, z, ray = place(k)
    n = FOLD[k]
    w.part = "light"
    P = [(0, 0)]
    for i in range(n):
        e = math.tau * i / n
        P += [(R * 0.40 * math.cos(e), R * 0.40 * math.sin(e)), (R * 0.81 * math.cos(e), R * 0.81 * math.sin(e))]
    for i, (u, v) in enumerate(P):
        hue = pane(k, u, v)
        if hue is None:
            continue
        t = 40.0 + 17 * (i % 3)
        p = c + x * u + y * v
        while np.linalg.norm(p + ray * t) > G0 + 30 and t < 900:
            w.plate(p + ray * t, np.cross(ray, x), ray, (5, 5, 34), hue)
            t += 66


def ground(w):
    """The floor, tile by tile. Look back up the light from each one and see what it came through."""
    PL = [place(k) for k in range(6)]
    J = 47
    for j in range(J):
        q = math.pi * (j + 0.5) / J
        n = max(4, int(math.tau * G0 * math.sin(q) / 28.5))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            d = H @ np.array([math.sin(q) * math.cos(e), math.cos(q), math.sin(q) * math.sin(e)])
            p = d * G0
            hue = None
            for k, (c, x, y, z, ray) in enumerate(PL):
                if ray @ d > -0.10:
                    continue
                t = ((p - c) @ z) / (ray @ z)
                if t <= 0 or t > 900:
                    continue
                m = p - ray * t - c
                hue = hue or pane(k, m @ x, m @ y)
            w.part = "patch" if hue else "floor"
            w.plate(d * (G0 + (3 if hue else 0)), d, np.cross(d, H[:, 1]), (math.pi * G0 / J * 0.90, 6, math.tau * G0 * math.sin(q) / n * 0.90), hue or W.BLUE)
            if (i + 7 * j) % 53 == 0:
                w.sow(d * (G0 + 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def build(w):
    for k in range(6):
        window(w, k)
        wall(w, k)
        light(w, k)
    ground(w)
    land.first(w, "glass", "stone", "gable", "pier", "light", "patch", "floor")


def by(k, u, v, q, fov=82, aim=(0, 0, 0)):
    c, x, y, z, ray = place(k)
    return {"pos": (c + x * u + y * v + z * q).tolist(), "target": (c + x * aim[0] + y * aim[1] + z * aim[2]).tolist(), "fov": fov, "up": y.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "rose": by(0, 60, 0, 320),
    "shafts": by(1, 330, 60, 300, 84, (0, -120, 130)),
    "floor": by(2, 60, 190, 60, 90, (0, -330, 330)),
    "behind": by(3, -120, 40, -330),
    "church": by(4, 210, -150, 330, 86, (0, -40, 0)),
}
PARTS = {"nucleus": "Peel", "membrane": "Veins", "cytoplasm": ("Dust", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Space", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Silkmoth", "Time", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
