"""A hill of vines in the last warm week, with the bunches grown to the size they look when you are thirsty.

A vine is a rope that has been told where to go. Left alone it would climb the nearest tree and give nothing but leaves. Tied to a wire and cut hard
every winter, it puts all it has into a few bunches, and is thought to like it.
"""
import math

import numpy as np

import land
import world as W

KEY = "vineyard"
SEED = 1229
NAME = "A Good Year"
DESCRIPTION = "Vines climb great arches over a hill country striped with rows, and bunches of grapes as big as houses hang down between the leaves. Fly under the arches, round the bunches and down to the old house where the barrels are."
ORIGIN = {
    "maker": "a climber that was tied to a wire and answered with fruit",
    "today": "climbers here wind up whatever stands nearest (Ivy, Tendril)",
    "needs": "a plant that is trained, and keeps the shape it was asked for",
}
H = W.frame([0.50, 0.39, 0.77], [0.8, 0.4, -0.4])
G0 = 456.0
DISTRICT = [W.unit(H @ np.array(v, float)) for v in ((1, .3, .2), (-.3, 1, .1), (-.6, -.6, .5), (.1, -.2, -1), (.4, -1, 0), (0, .4, 1))]
HOUSES = [W.unit(H @ np.array(v, float)) for v in ((.75, .1, .65), (-.8, .25, -.5), (.05, -.8, -.6))]


def arch(m):
    """Seven ways for a vine to go over: a rope from the ground, up and across the sky and down again a long way off."""
    d = W.fibonacci(7)[m]
    p = W.unit(H @ d)
    a, b = W.tangent_pair(p)
    t = 2.3 * m + 0.6
    f = a * math.cos(t) + b * math.sin(t)
    s = np.cross(p, f)
    P = []
    for q in np.linspace(-1, 1, 90):
        e = q * 0.95
        h = G0 - 16 + (455 + 60 * math.sin(2 * m)) * (1 - abs(q) ** 2.6)
        o = p * math.cos(e) + f * math.sin(e)
        P.append(W.unit(o + s * 0.10 * math.sin(4.2 * q + m)) * h)
    return W.resample(np.array(P), 26), team_of(m)


def team_of(m):
    return W.TEAMS[m % 3], W.TEAMS[(m + 1) % 3], W.TEAMS[(m + 2) % 3]


ARCHES = [arch(m) for m in range(7)]


def grape(w, c, r, d, team, pale):
    """One grape: five plates round and one beneath, with a shine on one side."""
    a, b = W.tangent_pair(d)
    w.part = "grape"
    for i in range(5):
        e = math.tau * i / 5
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r * 0.84, o, d, (r * 0.94, 4, r * 1.25), pale if i == 1 else team)
    w.plate(c - d * r * 0.90, d, a, (r * 0.92, 4, r * 0.92), team)


def bunch(w, top, d, size, team, rng):
    """Shouldered at the top and down to one grape at the bottom, packed as spheres pack."""
    a, b = W.tangent_pair(d)
    r = 21.5 * size
    w.part = "stalk"
    w.rod([top, top - d * r * 1.6], 7 * size, 7 * size, 14, W.BLUE, normal=a, fill=0.94)
    rows = (5, 7, 5, 3, 1)
    for j, n in enumerate(rows):
        h = r * (2.1 + 1.72 * j)
        R = r * (0.0 if n == 1 else 1.04 / math.sin(math.pi / n)) * (1.0 if n > 3 else 0.98)
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n + 0.1 * rng.normal()
            grape(w, top - d * (h + r * 0.12 * rng.normal()) + (a * math.cos(e) + b * math.sin(e)) * R, r, d, team, W.BLUE)


def leaf(w, p, n, tip, s, team):
    """Five lobes like an open hand, with a pale rib down each."""
    side = np.cross(n, tip)
    w.part = "leaf"
    for i, (e, L) in enumerate(((0, 1.0), (0.95, 0.80), (-0.95, 0.80), (1.95, 0.52), (-1.95, 0.52))):
        g = tip * math.cos(e) + side * math.sin(e)
        w.plate(p + g * s * L * 0.68 + n * (3 if i % 2 else 0), W.unit(n + 0.22 * g), g, (s * (0.36 if i < 3 else 0.30), 4, s * L * 0.92), team)


def vines(w):
    rng = np.random.default_rng(SEED)
    for m, (P, (team, other, third)) in enumerate(ARCHES):
        G = np.array([W.unit(v) for v in np.gradient(P, axis=0)])
        n = len(P)
        for z in range(2):                                       # two ropes wound together
            Q = []
            for i in range(n):
                u = W.unit(P[i] - G[i] * (P[i] @ G[i]))
                s = np.cross(G[i], u)
                e = i * 0.52 + z * math.pi
                Q.append(P[i] + (u * math.cos(e) + s * math.sin(e)) * (13 + 7 * abs(2 * i / n - 1)))
            w.part = "vine"
            w.rod(np.array(Q), 14, 12, 25, (W.BLUE, other)[z], normal=lambda q, P=P: q - P[np.argmin(np.linalg.norm(P - q, axis=1))], fill=0.93)
        for i in range(5, n - 5):
            d = W.unit(P[i])
            s = np.cross(G[i], d)
            if i % 3 == 0:
                z = 1 if (i // 3) % 2 else -1
                out = W.unit(s * z + 0.5 * d * math.sin(i))
                leaf(w, P[i] + out * 27, W.unit(d + 0.35 * s * z * math.cos(i)), W.unit(out + 0.4 * G[i] - 0.25 * d), 60 + 11 * math.sin(2.2 * i), team if i % 4 else other)
            if i % 10 == 4 and np.linalg.norm(P[i]) > G0 + 235:
                bunch(w, P[i] - d * 22 + s * 10 * math.sin(i), d, 1.0 + 0.16 * math.sin(3 * i + m), third, rng)
            if i % 13 == 7:                                      # a tendril, feeling about
                pts = [P[i] - d * (20 + 46 * t) + (G[i] * math.cos(11 * t) + s * math.sin(11 * t)) * (15 * (1 - 0.6 * t)) for t in np.linspace(0, 1, 40)]
                w.part = "tendril"
                w.rod(np.array(pts), 4, 4, 12, W.BLUE, normal=d, fill=0.92)
        w.sow(P[4], W.unit(P[4]), W.CLIMB)


def hills(w):
    """Rows and rows, turning with the hill and changing colour at every wall."""
    N = land.noise(SEED + 2, 1.9)
    lift = lambda d: 15 * N(d)
    for i, d in enumerate(W.fibonacci(2350) @ H.T):
        o = sorted(range(6), key=lambda q: -(DISTRICT[q] @ d))
        k = o[0]
        if max(d @ q for q in HOUSES) > math.cos(118 / G0):
            w.part = "yard"
            w.plate(d * (G0 - 10), d, W.tangent_pair(d)[0], (27, 6, 27), W.BLUE)
            continue
        A, B = W.tangent_pair(DISTRICT[k])
        e = 1.1 * k
        q = W.unit(A * math.cos(e) + B * math.sin(e))
        f = W.unit(np.cross(d, q))
        gap = (DISTRICT[o[0]] - DISTRICT[o[1]]) @ d
        row = math.asin(max(-1, min(1, d @ q))) * G0 / 27
        h = lift(d)
        if gap < 0.045:
            w.part = "wall"
            w.plate(d * (G0 + h), d, f, (18, 19, 25), W.BLUE)
            continue
        on = int(math.floor(row)) % 2 == 0
        w.part = "row" if on else "soil"
        w.plate(d * (G0 - 5 + h + (8 if on else 0)), d, f, (23, 20 if on else 5, 27), W.TEAMS[k % 3] if on and i % 5 else W.BLUE)
        if i % 59 == 0:
            w.sow(d * (G0 + h + 14), d, (W.BED, W.CLIMB)[(i // 59) % 2])


def house(w, k):
    """A long low house with a round tower, cypresses, and barrels laid in a pyramid by the wall."""
    d = HOUSES[k]
    a, b = W.tangent_pair(d)
    t = 1.3 * k + 0.4
    x, y = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
    team, other, third = team_of(k + 1)
    g = lambda u, v, h=0.0: W.unit(d * G0 + x * u + y * v) * (G0 - 6 + h)
    w.part = "house"
    for i in range(5):
        for z in (1, -1):
            w.plate(g(-52 + 26 * i, 25 * z, 21), y * z, d, (23, 5, 40), W.BLUE)
            if i % 2 == 0:
                w.plate(g(-52 + 26 * i, 29 * z, 24), y * z, d, (10, 4, 16), other)
            w.plate(g(-52 + 26 * i, 15 * z, 56), W.unit(d + 0.8 * y * z), x, (38, 5, 24), team)
    for z in (1, -1):
        w.plate(g(66 * z, 0, 24), x * z, d, (46, 5, 46), W.BLUE)
    for j in range(5):
        for i in range(8):
            e = math.tau * i / 8
            o = x * math.cos(e) + y * math.sin(e)
            if j < 4:
                w.plate(g(-86, 30, 15 + 26 * j) + o * 23, o, d, (17, 5, 24), W.BLUE if j != 3 else other)
            else:
                w.plate(g(-86, 30, 121) + o * 15, W.unit(o + 0.55 * d), W.unit(d - 0.55 * o), (15, 4, 40), team)
    w.part = "barrel"
    for (u, h) in ((-26, 14), (0, 14), (26, 14), (-13, 36), (13, 36), (0, 58)):
        c = g(78 + u, -62, h)
        for i in range(8):
            e = math.tau * i / 8
            o = x * math.cos(e) + d * math.sin(e)
            for q in (-1, 0, 1):
                w.plate(c + o * (11.4 if q == 0 else 10.2) + y * q * 12, W.unit(o + 0.12 * q * y), y, (8, 3.5, 11), third if q == 0 else W.BLUE)
        w.plate(c - y * 15, y, d, (13, 3, 13), other)
    for i in range(9):                                           # a line of dark thin trees up to the door
        c = g(-10 + (8 if i % 2 else -8) * 5, 62 + 15 * (i // 2), 0)
        u = W.unit(c)
        w.part = "cypress"
        for j in range(4):
            for q in range(4):
                e = math.tau * (q + 0.5 * (j % 2)) / 4
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(c + u * (15 + 21 * j) + o * (6.5 - 1.5 * abs(j - 1)), o, u, (9 - 1.6 * j, 4, 20), W.TEAMS[(k + 2) % 3] if q % 2 else W.BLUE)


def build(w):
    vines(w)
    for k in range(3):
        house(w, k)
    hills(w)
    land.first(w, "grape", "barrel", "house", "leaf", "vine", "stalk", "tendril", "cypress", "wall", "row", "soil", "yard")


def under(m, f, side, up, along, fov=86):
    P, _ = ARCHES[m]
    i = int(len(P) * f)
    d = W.unit(P[i])
    g = W.unit(P[i + 1] - P[i - 1])
    s = np.cross(g, d)
    return {"pos": (P[i] + s * side + d * up + g * along).tolist(), "target": (P[i] - d * 80).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "bunch": under(0, 0.5, 250, -90, 60, 72),
    "along": under(2, 0.55, 210, -60, -230),
    "arch": under(4, 0.5, 430, -160, 0),
    "house": {"pos": (HOUSES[0] * 640 + W.tangent_pair(HOUSES[0])[0] * 230).tolist(), "target": (HOUSES[0] * 490).tolist(), "fov": 82, "up": HOUSES[0].tolist()},
    "leaves": under(5, 0.4, -140, 110, -90),
}
PARTS = {"nucleus": "Croziers", "membrane": "Grapes", "cytoplasm": ("Harvest", "streams"), "sky": "Somebodywillbethere"}
FLORA = [
    {"species": "Ivy", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Rose", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Hare", "Time", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 6))]
HIVES = []
