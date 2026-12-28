"""Poles that hold each other up without one of them touching another.

Every pole is pushed on from both ends and every wire is pulled, and that is all the building there is. Take away one wire and it is a heap. Leave
them all, and it stands up in any position, on its side, or on nothing.
"""
import math

import numpy as np

import land
import world as W

KEY = "tensegrity"
SEED = 1201
NAME = "Nothing Touching"
DESCRIPTION = "Heavy poles float in nets of thin wire, and no pole touches any other. Fly in through the net and between them, climb a mast that stands on its own tension, and look up, because the whole sky is held the same way."
ORIGIN = {
    "maker": "a body with bones that never meet, all held in by sinew",
    "today": "creatures here are a wireframe of spindles joined end to end (/fauna-creation)",
    "needs": "limbs held apart by the pull between them",
}
H = W.frame([0.62, 0.29, 0.73], [0.7, 0.4, -0.6])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(11)]
KINDS = ("six", "mast", "ball", "drum", "mast", "six", "ball", "mast", "drum", "six", "mast")
GOLD = (1 + math.sqrt(5)) / 2


def pole(w, p, q, thick, team, cap):
    """Four flat sides round nothing, with a collar at each end for the wires."""
    g = W.unit(q - p)
    a, b = W.tangent_pair(g)
    L = np.linalg.norm(q - p)
    n = max(2, round((L - 2 * thick) / 52))
    w.part = "pole"
    for i in range(n):
        m = p + g * (thick + (L - 2 * thick) * (i + 0.5) / n)
        for o, s in ((a, b), (b, a)):
            for z in (1, -1):
                w.plate(m + o * z * thick * 0.44, o * z, g, (thick * 0.70, thick * 0.16, (L - 2 * thick) / n * 0.95), team if i % 2 or n < 4 else (team if o is a else W.BLUE))
    w.part = "collar"
    for e, z in ((p, 1), (q, -1)):
        w.plate(e + g * z * thick * 0.36, g, a, (thick * 1.06, thick * 0.34, thick * 1.06), cap)


def wire(w, p, q, thick=3.4, team=W.BLUE):
    w.part = "wire"
    g = W.unit(q - p)
    w.rod([p + g * 7, q - g * 7], thick, thick, 46, team, normal=W.tangent_pair(g)[0], fill=0.96)


def six(w, c, F, R, team, other, third, thick=17):
    """Three pairs of poles, each pair square to the others: the smallest ball there is."""
    ends, poles = [], []
    for ax in range(3):
        for z in (1, -1):
            for s in (1, -1):
                v = np.zeros(3)
                v[ax], v[(ax + 2) % 3] = s * 1.0, z * 0.5
                ends.append(v * R)
            poles.append((len(ends) - 2, len(ends) - 1, ax))
    E = c + np.array(ends) @ F
    for i, j, ax in poles:
        pole(w, E[j], E[i], thick, (team, other, third)[ax], W.BLUE)
    for i in range(12):
        for j in range(i):
            if i // 2 != j // 2 and abs(np.linalg.norm(E[i] - E[j]) - 1.2247 * R) < 0.02 * R:
                wire(w, E[i], E[j], 3.6, third if (i + j) % 4 == 0 else W.BLUE)


def drum(w, c, F, R, tall, n, team, other, third, thick=16):
    """A ring of poles all leaning the same way, one after the other, between two hoops of wire."""
    x, y, z = F
    twist = math.pi / 2 + math.pi / n
    lo = [c + (x * math.cos(e) + y * math.sin(e)) * R - z * tall / 2 for e in np.arange(n) * math.tau / n]
    hi = [c + (x * math.cos(e + twist) + y * math.sin(e + twist)) * R + z * tall / 2 for e in np.arange(n) * math.tau / n]
    for i in range(n):
        pole(w, lo[i], hi[i], thick, (team, other, third)[i % 3] if n % 3 == 0 else team if i % 2 else other, W.BLUE)
        wire(w, lo[i], lo[(i + 1) % n], 4, third)
        wire(w, hi[i], hi[(i + 1) % n], 4, third)
        e = math.tau * i / n
        near = min(range(n), key=lambda j: np.linalg.norm(hi[j] - lo[i]))
        wire(w, lo[i], hi[near])


def mast(w, c, F, R, tall, team, other, third):
    """Storeys of three, each one started from inside the top of the last and turned the other way, getting smaller."""
    x, y, z = F
    h, r, turn = 0.0, R, 0.0
    tops = None
    for k in range(6):
        H1 = tall * 0.245 * 0.88 ** k
        r2 = r * 0.90
        way = 1 if k % 2 else -1
        lo = [c + (x * math.cos(e) + y * math.sin(e)) * r + z * h for e in turn + np.arange(3) * math.tau / 3]
        hi = [c + (x * math.cos(e) + y * math.sin(e)) * r2 + z * (h + H1) for e in turn + way * math.radians(140) + np.arange(3) * math.tau / 3]
        for i in range(3):
            pole(w, lo[i], hi[i], 14 * 0.92 ** k, (team, other, third)[k % 3], W.BLUE)
            wire(w, hi[i], hi[(i + 1) % 3], 3)
            if k == 0:
                wire(w, lo[i], lo[(i + 1) % 3], 3)
            near = min(range(3), key=lambda j: np.linalg.norm(hi[j] - lo[i]))
            wire(w, lo[i], hi[near], 3)
            if tops is not None:
                for j in sorted(range(3), key=lambda j: np.linalg.norm(tops[j] - lo[i]))[:2]:
                    wire(w, tops[j], lo[i], 3, team)
        tops = hi
        h += H1 * 0.80
        r, turn = r2 * 0.94, turn + way * math.radians(140) + math.pi / 3


def net_ball(w, c, F, R, reach, turn, thick, colour, wires=2, wire_thick=3.4):
    """Thirty poles laid round a ball, one across each edge of a twenty sided one and each turned the same way off it."""
    V = np.array([v for a in (1, -1) for b in (GOLD, -GOLD) for v in ((0, a, b), (a, b, 0), (b, 0, a))], float)
    V /= np.linalg.norm(V[0])
    ends = []
    for i in range(12):
        for j in range(i):
            if np.linalg.norm(V[i] - V[j]) < 1.2:
                m = W.unit(V[i] + V[j])
                e = W.unit(V[i] - V[j])
                g = e * math.cos(turn) + np.cross(m, e) * math.sin(turn)
                ends.append((m * R + g * reach / 2, m * R - g * reach / 2))
    P = np.array([c + v @ F for pair in ends for v in pair])
    for k in range(len(ends)):
        pole(w, P[2 * k], P[2 * k + 1], thick, colour(k, W.unit((P[2 * k] + P[2 * k + 1]) / 2 - c)), W.BLUE)
    done = set()
    for i in range(len(P)):
        o = np.argsort(np.linalg.norm(P - P[i], axis=1))
        for j in [j for j in o if j // 2 != i // 2][:wires]:
            if (min(i, j), max(i, j)) not in done:
                done.add((min(i, j), max(i, j)))
                wire(w, P[i], P[j], wire_thick)


def works(w):
    for k, d in enumerate(SPOTS):
        a, b = W.tangent_pair(d)
        t = 1.4 * k + 0.2
        x = a * math.cos(t) + b * math.sin(t)
        F = np.array([x, np.cross(d, x), d])
        team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
        kind = KINDS[k]
        if kind == "six":
            T = np.array([W.unit(F[0] + 0.5 * F[2]), F[1], W.unit(F[2] - 0.5 * F[0])])
            six(w, d * 700, T, 172, team, other, third)
        elif kind == "drum":
            drum(w, d * 690, F, 158, 268, 9 if k % 2 else 6, team, other, third)
        elif kind == "mast":
            mast(w, d * (G0 + 14), F, 104, 520, team, other, third)
        else:
            net_ball(w, d * 706, F, 178, 196, 0.62, 12, lambda i, o, k=k: W.TEAMS[(i + k) % 3])
        w.sow(d * (G0 + 2) + x * 60, d, (W.CLIMB, W.BED, W.WATER)[k % 3])


def ground(w):
    """Cloth stretched on pegs: it dips between them, and the seams run from peg to peg."""
    pegs = np.array([W.unit(H @ v) for v in W.fibonacci(60)])
    for i, d in enumerate(W.fibonacci(1700) @ H.T):
        o = np.argsort(-(pegs @ d))[:2]
        p, q = pegs[o[0]], pegs[o[1]]
        s = math.acos(min(1, p @ d)) * G0
        gap = (p @ d - q @ d) / np.linalg.norm(p - q) * G0
        n = W.unit(d + 0.16 * min(1, s / 60) * W.unit(d - p * (d @ p) + 1e-9))
        w.part = "cloth"
        w.plate(d * (G0 + 9 - 23 * min(1, s / 58) ** 0.8), n, W.unit(np.cross(d, p) + 1e-6 * W.tangent_pair(d)[0]), (26, 5, 27), W.TEAMS[int(o[0]) % 3] if gap < 9 or s < 20 else W.BLUE)
    for i, p in enumerate(pegs):
        a, _ = W.tangent_pair(p)
        if max(p @ s for s in SPOTS) < math.cos(130 / G0):
            w.part = "peg"
            w.plate(p * (G0 + 34), a, p, (10, 10, 42), W.BLUE)
            w.sow(p * (G0 + 12) + a * 34, p, (W.BED, W.CLIMB)[i % 2])


def build(w):
    works(w)
    net_ball(w, np.zeros(3), H.T, 1018.0, 560.0, 0.55, 30, lambda i, o: W.TEAMS[(i * 7) % 3], 2, 6.0)
    ground(w)
    land.first(w, "pole", "collar", "wire", "peg", "cloth")


def by(k, side, out, up, r=700.0, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    c = d * r
    return {"pos": (c + a * side + b * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "six": by(0, 300, 220, 50),
    "mast": by(1, -290, 260, 60, 710),
    "ball": by(2, 330, 200, 40),
    "inside": by(6, 40, 90, 10, 706, 104),
    "drum": by(3, 260, -270, 60),
}
PARTS = {"nucleus": "Anchors", "membrane": "Rigging", "cytoplasm": ("Filament", "streams"), "sky": "Likeitnoted"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Lotus", "element": "Charge", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Space", 5), ("Firefly", "Charge", 7), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
