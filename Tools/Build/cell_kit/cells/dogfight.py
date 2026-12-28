"""Old flying machines, all wire and cloth, chasing each other's tails over somebody's fields.

Two wings were stronger than one, because they could be braced against each other like a bridge. Everything about the fight is written in the smoke:
who turned first, who went over the top and who came out behind.
"""
import math

import numpy as np

import land
import world as W

KEY = "dogfight"
SEED = 1117
NAME = "Out of the Sun"
DESCRIPTION = "Biplanes as big as barns loop and roll over a patchwork of fields, trailing smoke in three colours. Slip between the wings of one, follow its smoke over the top of a loop, and come down across the airfield past the windsock."
ORIGIN = {
    "maker": "gliders with two pairs of wings that quarrel over a hilltop",
    "today": "hunters here run down what they eat and never each other (ECOSYSTEM, predator and prey)",
    "needs": "a chase whose whole path can still be seen",
}
H = W.frame([0.36, 0.52, 0.77], [0.9, -0.2, -0.3])
G0 = 456.0


def loop(d, turn, r, kind):
    """A path in the sky above d: over the top, round a barrel, or a figure of eight. Returns points, and up at each."""
    a, b = W.tangent_pair(d)
    f = a * math.cos(turn) + b * math.sin(turn)
    s = np.cross(d, f)
    P = []
    for t in np.linspace(0, 1, 160):
        if kind == 0:                                            # the loop, coming in low and going out low
            e = -0.9 + (math.tau + 1.8) * t
            q = f * (r * math.sin(e) + 300 * (t - 0.5)) - d * r * math.cos(e) + s * 170 * (t - 0.5)
        elif kind == 1:                                          # the barrel roll along a line
            e = 3.2 * math.pi * t
            q = f * 780 * (t - 0.5) + (d * math.cos(e) + s * math.sin(e)) * r * 0.55
        else:                                                    # the eight, lying down
            e = 1.86 * math.pi * t
            q = f * 1.75 * r * math.sin(e) + s * 1.6 * r * math.sin(e) * math.cos(e) + d * r * 0.42 * math.cos(2 * e + 0.6)
        P.append(q)
    return np.array(P)


FIGHTS = []
for _k, _d in enumerate(W.fibonacci(7)):
    _d = W.unit(H @ _d)
    _kind = (0, 2, 1, 0, 2, 0, 1)[_k]
    _r = (178, 205, 190)[_kind]
    _P = loop(_d, 1.3 * _k + 0.4, _r, _kind)
    _P = _P + _d * 815
    _n = np.linalg.norm(_P, axis=1)
    _P = _P / _n[:, None] * np.clip(_n, 590, 1050)[:, None]
    FIGHTS.append((W.resample(_P, 24), _d, _kind))


def pose(P, i):
    """Where the machine is, its nose, and its up: into the turn, as it must be."""
    i = max(3, min(len(P) - 4, i))
    g = W.unit(P[i + 2] - P[i - 2])
    k = P[i + 3] + P[i - 3] - 2 * P[i]
    u = k + W.unit(P[i]) * 2.6
    u = W.unit(u - g * (u @ g))
    return P[i], g, u


def plane(w, c, g, u, team, other, s=1.0, three=False):
    """Fuselage, two or three wings with their struts and crossed wires, tail, wheels, a turning propeller and somebody in a scarf."""
    r = np.cross(g, u)
    at = lambda x, y, z: c + (r * x + u * y + g * z) * s

    def put(x, y, z, n, along, size, colour):
        w.plate(at(x, y, z), n, along, tuple(v * s for v in size), colour)
    w.part = "body"
    for j in range(8):                                           # the body, six sides, from the engine to the tail
        z = 66 - 23 * j
        q = 17 * (1 - max(0, j - 2) / 7.0)
        for i in range(6):
            e = math.tau * (i + 0.5) / 6
            if j == 3 and i == 1:
                continue
            o = r * math.cos(e) + u * math.sin(e)
            w.plate(at(0, 0, z) + o * q * s, o, W.unit(g + (0.10 if j > 2 else 0) * o), (q * 0.88 * s, 4 * s, 21.5 * s), team if j not in (0, 5) else other)
    w.part = "prop"
    for i in range(6):                                           # the engine's cylinders, and the blade twice over
        e = math.tau * i / 6
        o = r * math.cos(e) + u * math.sin(e)
        w.plate(at(0, 0, 84) + o * 11 * s, o, g, (7 * s, 9 * s, 8 * s), W.BLUE)
    for i in range(4):
        e = math.tau * i / 4 + 0.4
        o = r * math.cos(e) + u * math.sin(e)
        for m in range(2):
            w.plate(at(0, 0, 96) + o * (13 + 21 * m) * s, W.unit(g + 0.35 * np.cross(g, o)), o, ((10 - 2 * m) * s, 3 * s, 19 * s), other)
    w.part = "wing"
    levels = ((-15, 24), (31, 40)) if not three else ((-17, 24), (13, 34), (43, 44))
    for y, z0 in levels:
        for i in range(12):
            x = (i - 5.5) * 24
            if abs(x) < 20 and y == levels[0][0]:
                continue
            tip = 1.0 if abs(i - 5.5) < 5 else 0.78
            for m in range(3):
                z = z0 + (1 - m) * 15 * tip
                mark = abs(abs(i - 5.5) - 4) < 0.6
                put(x, y + 0.035 * abs(x), z, u + 0.16 * g * (m - 1), r, (13.4 * tip, 4, 22), other if mark and m == 1 else W.BLUE if mark else team if m else other if i in (0, 11) else team)
    w.part = "strut"
    for lo, hi in zip(levels[:-1], levels[1:]):
        for x in (-104, -56, 56, 104):
            for z in (9, -11):
                p, q = at(x, lo[0] + 4 + 0.035 * abs(x), lo[1] + z), at(x, hi[0] - 4 + 0.035 * abs(x), hi[1] + z)
                w.plate((p + q) / 2, g, q - p, (5 * s, 5 * s, np.linalg.norm(q - p) * 0.90), W.BLUE)
        for z in (1, -1):
            for x, x2 in ((58, 102), (102, 58)):
                p, q = at(x * z, lo[0] + 7, lo[1]), at(x2 * z, hi[0] - 5, hi[1])
                w.plate((p + q) / 2, g, q - p, (2.5 * s, 2.5 * s, np.linalg.norm(q - p) * 0.84), W.BLUE)
    w.part = "tail"
    for x in (-32, -11, 11, 32):
        for m in range(2):
            put(x, 6, -104 - 13 * m, u, r, (11.5, 4, 19), team if m else other)
    for m in range(3):
        put(0, 17 + 11 * m, -112 - 3 * m, r, g, (10, 4, 27 - 5 * m), (other, W.BLUE, team)[m])
    w.part = "wheel"
    for z in (1, -1):
        w.plate((at(9 * z, -16, 44) + at(24 * z, -40, 47)) / 2, g, at(24 * z, -40, 47) - at(9 * z, -16, 44), (5 * s, 5 * s, 24 * s), W.BLUE)
        for i in range(6):
            e = math.tau * i / 6
            o = u * math.cos(e) + g * math.sin(e)
            w.plate(at(27 * z, -44, 47) + o * 9 * s, o, r, (8.5 * s, 4 * s, 7 * s), other if i % 2 else W.BLUE)
    w.part = "pilot"
    put(0, 23, -5, u, g, (10, 11, 10), W.BLUE)
    for m in range(5):
        put(3 * math.sin(1.6 * m), 24 + m, -18 - 11 * m, W.unit(u + 0.4 * r * math.sin(1.6 * m)), g, (7, 3, 10), other)


def smoke(w, P, i, team, k):
    """What it has flown: a ribbon that lies the way the wings lay, spreading as it gets old."""
    w.part = "smoke"
    for j in range(2, i - 6):
        old = (i - 6 - j) / max(1, i - 6)
        p, g, u = pose(P, j)
        r = np.cross(g, u)
        wide = 12 + 26 * old
        for z in (1, -1):
            w.plate(p + r * z * (wide * 0.56 + 1.5) + u * 3 * math.sin(0.9 * j + z), W.unit(u + 0.35 * r * z), g, (wide * 0.9, 5, 24 * (0.86 - 0.22 * old)), team if (j + (z > 0)) % 5 else W.BLUE)


def sky(w):
    for k, (P, d, kind) in enumerate(FIGHTS):
        n = len(P)
        team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
        i = int(n * (0.80, 0.90, 0.86)[kind])
        c, g, u = pose(P, i)
        plane(w, c, g, u, team, third, 1.12, k % 3 == 2)
        smoke(w, P, i, team, k)
        m = int(n * (0.42, 0.46, 0.40)[kind])                    # the one behind, still in the turn, to one side of the smoke
        c, g, u = pose(P, m)
        plane(w, c + u * 74, g, u, other, third, 0.92, k % 3 == 0)
        for q in range(9):                                       # and what it is firing
            w.part = "shot"
            w.plate(c + u * 74 + g * (150 + 26 * q) + u * (0.30 * q * q), u, g, (4, 4, 15), third)


def clouds(w):
    for m, d in enumerate(W.fibonacci(15) @ H.T):
        d = W.unit(d)
        c = d * (690 + 330 * ((m * 0.618) % 1.0))
        if min(np.linalg.norm(P - c, axis=1).min() for P, _, _ in FIGHTS) < 190:
            continue
        a, b = W.tangent_pair(d)
        w.part = "cloud"
        for x, y, z, R in ((0, 0, 8, 52), (78, 14, -6, 34), (-80, -12, -6, 36), (18, 72, -8, 32), (128, 8, -14, 20)):
            p = c + a * x + b * y + d * z
            for j, la in enumerate((0.12, 0.55, 1.0)):
                n = max(4, round(math.tau * R * math.cos(la) / 25))
                for i in range(n):
                    e = math.tau * (i + 0.5 * (j % 2)) / n
                    o = (a * math.cos(e) + b * math.sin(e)) * math.cos(la) + d * math.sin(la)
                    w.plate(p + o * R, o, np.cross(d, o), (21, 5, math.tau * R * math.cos(la) / n * 0.88), W.BLUE)


def fields(w):
    """Fields ploughed whichever way suited each farmer, with hedges round them."""
    C = [W.unit(H @ v) for v in W.fibonacci(46)]
    C = np.array([W.unit(c + 0.06 * np.random.default_rng(SEED + i).normal(size=3)) for i, c in enumerate(C)])
    fields.C = C
    for i, d in enumerate(W.fibonacci(2700) @ H.T):
        o = np.argsort(-(C @ d))
        k, j = int(o[0]), int(o[1])
        gap = (C[k] @ d - C[j] @ d) / np.linalg.norm(C[k] - C[j]) * G0
        a, b = W.tangent_pair(d)
        if gap < 11:
            w.part = "hedge"
            t = W.unit(np.cross(d, C[k] - C[j]))
            w.plate(d * (G0 + 2), d, t, (13, 21, 25), W.BLUE)
            if i % 9 == 0:
                w.sow(d * (G0 + 12), d, (W.CLIMB, W.BED)[(i // 9) % 2])
            continue
        e = 2.4 * k
        A, B = W.tangent_pair(C[k])
        f = W.unit(A * math.cos(e) + B * math.sin(e))
        f = W.unit(f - d * (f @ d))
        s = np.cross(d, f)
        row = (d @ np.cross(C[k], A * math.cos(e) + B * math.sin(e))) * G0
        w.part = "field"
        if k % 23 == 0:                                          # the airfield: mown flat
            w.plate(d * (G0 - 8), d, f, (26, 5, 26), W.BLUE)
            continue
        w.plate(d * (G0 - 6), d, f, (23, 5 + 5 * (int(row // 26) % 2), 27), W.BLUE if int(row // 26) % 3 == 0 or k % 4 == 3 else W.TEAMS[k % 3])


def airfield(w):
    for q in (0, 23):
        d = fields.C[q]
        a, b = W.tangent_pair(d)
        f = W.unit(a * math.cos(0.7 + q) + b * math.sin(0.7 + q))
        s = np.cross(d, f)
        ground = lambda x, z, h: W.unit(d * G0 + s * x + f * z) * (G0 + h)
        team, other = W.TEAMS[q % 3], W.TEAMS[(q + 1) % 3]
        w.part = "hangar"
        for m in (-1, 0, 1):                                     # three sheds with round roofs
            for j in range(7):
                e = math.pi * (j + 0.5) / 7
                for i in range(3):
                    p = ground(m * 74 + 32 * math.cos(e), 62 + 27 * i, 0)
                    u = W.unit(p)
                    w.plate(p + u * (4 + 44 * math.sin(e)), W.unit(s * math.cos(e) + u * math.sin(e)), f, (15, 5, 25), team if (i + j) % 2 else W.BLUE)
        for m in (-1, 1):                                        # two waiting on the grass
            p = ground(m * 78, -52, 0)
            u = W.unit(p)
            plane(w, p + u * 32, W.unit(-f - u * (-f @ u)), u, W.TEAMS[(q + m) % 3], other, 0.50)
        w.part = "sock"
        p = ground(0, 14, 0)
        u = W.unit(p)
        w.rod([p, p + u * 104], 6, 6, 26, W.BLUE, normal=f, fill=0.94)
        for j in range(5):
            c = p + u * (98 - 1.6 * j * j) + s * (11 + 15 * j)
            for i in range(5):
                e = math.tau * i / 5
                o = u * math.cos(e) + f * math.sin(e)
                w.plate(c + o * (11 - 1.3 * j), o, W.unit(s - 0.10 * j * u), (10 - 1.2 * j, 3, 13.5), team if j % 2 else other)


def build(w):
    sky(w)
    clouds(w)
    fields(w)
    airfield(w)
    land.first(w, "prop", "pilot", "wheel", "body", "strut", "wing", "tail", "sock", "shot", "hangar", "smoke", "hedge", "field", "cloud")


def by(k, f, side, up, along, fov=84):
    P, d, kind = FIGHTS[k]
    c, g, u = pose(P, int(len(P) * f))
    r = np.cross(g, u)
    return {"pos": (c + r * side + u * up + g * along).tolist(), "target": c.tolist(), "fov": fov, "up": u.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "leader": by(0, 0.80, 170, 90, 210),
    "chase": by(1, 0.46, -90, 130, -260),
    "three": by(2, 0.86, 180, 80, 190),
    "loop": {"pos": (FIGHTS[3][1] * 800 + np.cross(FIGHTS[3][1], FIGHTS[3][0][20] - FIGHTS[3][0][40]) * 0.95).tolist(), "target": (FIGHTS[3][1] * 800).tolist(), "fov": 88, "up": FIGHTS[3][1].tolist()},
    "field": by(5, 0.80, -240, 260, -200, 92),
}
PARTS = {"nucleus": "Flock", "membrane": "Airport", "cytoplasm": ("Offthecliff", "streams"), "sky": "Hewastoldawallaby"}
FLORA = [
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 7), ("Hare", "Time", 5), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
