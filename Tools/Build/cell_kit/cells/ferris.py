"""Fairground wheels, and one that goes round the whole fair.

A wheel like this is a bicycle's: the hub hangs from the rim on wires, and nothing in it is pushed on. The cabins do nothing but hang, and so every one
of them is upright wherever the wheel has got to.
"""
import math

import numpy as np

import land
import world as W

KEY = "ferris"
SEED = 1171
NAME = "Once More Round"
DESCRIPTION = "Eight fairground wheels turn over the stalls, strung with lamps, their cabins always hanging straight. Fly through the spokes, thread the hub, and then climb to the great wheel that goes round the whole world with the fair inside it."
ORIGIN = {
    "maker": "hangers-on that spin a rim to have somewhere to hang from",
    "today": "a web here is flat and holds one spider (Orb Webs)",
    "needs": "a web that turns, and passengers that stay the right way up",
}
H = W.frame([0.55, 0.45, 0.70], [0.7, -0.6, -0.1])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(8)]
RADII = (212, 176, 198, 168, 205, 182, 214, 172)


def frame(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 2.1 * k + 0.4
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def cabin(w, p, d, z, team, other, s=1.0):
    """A round tub with a scalloped roof on four posts, hanging from the pin at p."""
    x = np.cross(z, d)
    w.part = "cabin"
    for i in range(6):
        e = math.tau * i / 6
        o = x * math.cos(e) + z * math.sin(e)
        w.plate(p - d * 38 * s + o * 14 * s, o, d, (11 * s, 4 * s, 15 * s), team if i % 2 else other)
        w.plate(p - d * 9 * s + o * 11 * s, W.unit(o + 1.1 * d), W.unit(d - 1.1 * o) * -1, (10 * s, 4 * s, 16 * s), other if i % 2 else team)
        if i % 2:
            w.plate(p - d * 23 * s + o * 14.5 * s, o, d, (3 * s, 3 * s, 14 * s), W.BLUE)


def wheel(w, k):
    d, x, z = frame(k)
    R = RADII[k]
    c = d * (G0 + R + 64)
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    turn = 0.37 * k
    at = lambda e, r, q: c + (x * math.cos(e) + d * math.sin(e)) * r + z * q
    n = 16
    for q in (-23, 23):
        w.part = "rim"
        ring = [at(e, R, q) for e in np.linspace(0, math.tau, 120)]
        w.rod(np.array(ring), 11, 8, 30, team, normal=lambda p: z, fill=0.94)
        w.rod(np.array([at(e, R * 0.60, q * 0.8) for e in np.linspace(0, math.tau, 90)]), 7, 6, 30, other, normal=lambda p: z, fill=0.93)
        w.part = "spoke"
        for i in range(n):                                       # wires crossing, as in a bicycle's wheel
            e = turn + math.tau * i / n
            w.rod([at(e + 0.62, 26, q * 0.9), at(e, R - 9, q)], 3.5, 3.5, 34, W.BLUE if i % 2 else third, normal=z, fill=0.95)
        w.part = "lamp"
        for i in range(32):
            e = turn + math.tau * (i + 0.5) / 32
            o = x * math.cos(e) + d * math.sin(e)
            w.plate(at(e, R - 14, q * 1.42), W.unit(z * np.sign(q) - 0.4 * o), o, (10, 5, 10), (W.BLUE, third)[i % 2])
    w.part = "tie"
    for i in range(n):
        e = turn + math.tau * i / n
        w.plate(at(e, R + 9, 0), x * math.cos(e) + d * math.sin(e), z, (8, 6, 40), W.BLUE)
        cabin(w, at(e, R + 9, 0) - d * 6, d, z, (team, other, third)[i % 3], W.BLUE, 1.0)
    w.part = "hub"
    for i in range(8):
        e = math.tau * i / 8
        o = x * math.cos(e) + d * math.sin(e)
        w.plate(c + o * 14, o, z, (8, 6, 78), other if i % 2 else W.BLUE)
        for q in (-1, 1):
            w.plate(c + o * 13 + z * q * 48, W.unit(z * q + 0.4 * o), o, (8, 5, 14), third)
    w.part = "leg"                                               # two trestles
    for q in (-1, 1):
        for s in (-1, 1):
            foot = W.unit(d * G0 + x * s * R * 0.62 + z * q * 92) * (G0 - 8)
            top = c + z * q * 55 - d * 4 + x * s * 6
            w.rod([top, foot], 13, 10, 34, lambda i, m: team if i % 3 == 1 else W.BLUE, normal=z, fill=0.94)
        for f in (0.38, 0.70):
            p, r = (c + z * q * 55 + (W.unit(d * G0 + x * s * R * 0.62 + z * q * 92) * (G0 - 8) - c - z * q * 55) * f for s in (-1, 1))
            w.rod([p, r], 7, 7, 31, W.BLUE, normal=z, fill=0.88)
    w.sow(W.unit(d * G0 + z * 150) * (G0 + 4), d, W.BED)


def great_wheel(w):
    """Its hub is the world. Two rims, a lattice between them, and thirty six cabins that know which way is down."""
    ax = W.unit(H @ np.array([0.35, -0.25, 0.90]))
    a, b = W.tangent_pair(ax)
    R = 1052.0
    at = lambda e, r, q: (a * math.cos(e) + b * math.sin(e)) * r + ax * q
    for q in (-34, 34):
        w.part = "great"
        w.rod(np.array([at(e, R, q) for e in np.linspace(0, math.tau, 400)]), 15, 11, 42, lambda i, n: W.TEAMS[(i // 13) % 3] if i % 13 < 10 else W.BLUE, normal=lambda p: ax, fill=0.94)
    n = 72
    for i in range(n):
        e = math.tau * i / n
        o = at(e, 1, 0)
        w.part = "great"
        e2 = e + math.tau / n
        z = 1 if i % 2 else -1
        p, q = at(e, R, 27 * z), at(e2, R, -27 * z)
        w.plate((p + q) / 2, W.unit(p + q), q - p, (7, 6, np.linalg.norm(q - p) * 0.80), W.BLUE)
        if i % 2 == 0:
            w.part = "tie"
            w.plate(at(e, R - 14, 0), o, ax, (9, 7, 62), W.BLUE)
            cabin(w, at(e, R - 20, 0), o, ax, W.TEAMS[(i // 2) % 3], W.TEAMS[(i // 2 + 1) % 3], 1.45)
        else:
            w.part = "lamp"
            for z in (-1, 1):
                w.plate(at(e, R - 6, 50 * z), W.unit(ax * z - 0.5 * o), o, (13, 6, 13), W.TEAMS[(i // 2) % 3])


def fair(w):
    """What is underneath: striped tents, a maze of paths, and flags."""
    for i, d in enumerate(W.fibonacci(1500) @ H.T):
        a, b = W.tangent_pair(d)
        near = max(SPOTS, key=lambda s: s @ d)
        away = math.acos(max(-1, min(1, near @ d))) * G0
        w.part = "ground"
        t = W.unit(np.cross(d, near) + 1e-6 * a)
        k = int(np.argmax([s @ d for s in SPOTS]))
        w.plate(d * (G0 - 13), d, t, (29, 6, 29), W.TEAMS[k % 3] if int(away // 31) % 3 == 0 else W.BLUE)
    n = 0
    for i, d in enumerate(W.fibonacci(96) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q, x, z = frame(k)
        v = d / (d @ q) * G0 - q * G0
        if abs(v @ z) < 74 and abs(v @ x) < RADII[k] + 40 or abs(abs(v @ z) - 92) < 40 and abs(v @ x) < RADII[k] * 0.62 + 46:
            continue
        a, b = W.tangent_pair(d)
        team, other = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        r, h = 25 + 9 * ((i * 0.618) % 1.0), 30 + 16 * ((i * 0.382) % 1.0)
        w.part = "tent"
        for j in range(8):
            e = math.tau * j / 8
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (G0 - 8 + h / 2) + o * r, o, d, (math.tau * r / 8 * 0.88, 4, h), team if j % 2 else W.BLUE)
            w.plate(d * (G0 + h + 8) + o * r * 0.62, W.unit(d + 0.62 * o), W.unit(o - 0.62 * d), (math.tau * r / 8 * 0.66, 4, r * 1.02), other if j % 2 else team)
        w.plate(d * (G0 + h + 44), a, d, (4, 4, 34), W.BLUE)
        w.plate(d * (G0 + h + 54) + b * 11, a, b, (11, 3, 17), other)
        n += 1
        if n % 3 == 0:
            w.sow(d * (G0 + 2) + a * (r + 14), d, (W.CLIMB, W.WATER, W.BED)[(n // 3) % 3])


def build(w):
    for k in range(8):
        wheel(w, k)
    great_wheel(w)
    fair(w)
    land.first(w, "cabin", "hub", "rim", "lamp", "leg", "great", "spoke", "tie", "tent", "ground")


def by(k, side, out, up, fov=80):
    d, x, z = frame(k)
    c = d * (G0 + RADII[k] + 64)
    return {"pos": (c + x * side + z * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


def aloft(e, r, q, e2, fov=86):
    ax = W.unit(H @ np.array([0.35, -0.25, 0.90]))
    a, b = W.tangent_pair(ax)
    o = a * math.cos(e) + b * math.sin(e)
    return {"pos": (o * r + ax * q).tolist(), "target": ((a * math.cos(e2) + b * math.sin(e2)) * 1000).tolist(), "fov": fov, "up": o.tolist()}


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 26, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "wheel": by(0, 90, 400, 10),
    "side": by(2, 330, 210, 60),
    "hub": by(4, 60, 120, -30, 96),
    "great": aloft(0.4, 930, 170, 0.75),
    "fair": by(6, -280, 260, -170, 92),
}
PARTS = {"nucleus": "Pennyfarthings", "membrane": "Bigdipper", "cytoplasm": ("Matinee", "streams"), "sky": "Switchback"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 8), ("Swallow", "Space", 6), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
