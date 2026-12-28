"""What a film of soap does when it is given a bent wire: it finds the least it can be and still touch all of it.

Such a sheet is bent at every point and bulges nowhere, because wherever it curves one way it curves as much the other. The shapes have names now.
The one with rooms in it goes on for ever in every direction, and parts everything there is into two halves that never meet.
"""
import math

import numpy as np

import land
import world as W

KEY = "minimal"
SEED = 1217
NAME = "As Little As It Takes"
DESCRIPTION = "Films stretched on bent wires, each one the smallest sheet that will do. Slide through the waist of one, spiral down a ramp that turns round nothing, and find the maze of round rooms where one side never opens into the other."
ORIGIN = {
    "maker": "a skin that pulls itself in as far as its edges will let it",
    "today": "walls here are coats of plates over a body (Gyroid is a nucleus)",
    "needs": "a sheet that is nothing but its own edge and the pull across it",
}
H = W.frame([0.48, 0.66, 0.58], [0.9, -0.3, -0.4])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(12)]
KINDS = ("rooms", "waist", "ramp", "petal", "saddle", "rooms", "twin", "monkey", "waist", "rooms", "petal", "ramp")


def sheet(w, f, nu, nv, front, back, closed=False, gap=0.86):
    """Panels over a surface f(u, v), u and v from 0 to 1. Every other band across it changes colour."""
    for i in range(nu):
        for j in range(nv):
            u, v = (i + 0.5) / nu, (j + 0.5) / nv
            p = f(u, v)
            e = 0.5 / nu
            du, dv = f(u + e, v) - f(u - e, v), f(u, v + 0.5 / nv) - f(u, v - 0.5 / nv)
            n = np.cross(du, dv)
            if np.linalg.norm(n) < 1:
                continue
            n = W.unit(n)
            g = W.unit(dv)
            wide = abs(du @ np.cross(n, g))
            if wide < 5:
                continue
            w.part = "film"
            w.plate(p, n, g, (wide * gap, 4.5, np.linalg.norm(dv) * gap), front if j % 4 < 2 else back)


def wire(w, pts, team, thick=10, closed=False):
    pts = np.array(pts)
    c = pts.mean(0)
    w.part = "wire"
    w.rod(pts, thick, thick, 27, team, normal=lambda p: p - c + 1e-6, fill=0.94, closed=closed)


def rooms(w, c, F, S, team, other, third, cells=((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1))):
    """cos x + cos y + cos z = 0, a room at a time: each a bubble with a round door in all six of its walls."""
    k = S / math.tau
    mid = np.mean(cells, axis=0)
    for m, q in enumerate(cells):
        at = c + ((np.array(q) - mid) * S) @ F
        for o in W.fibonacci(150):
            lo, hi = 0.5, math.pi * 1.74
            for _ in range(26):
                r = (lo + hi) / 2
                if np.cos(o * r).sum() > 0:
                    lo = r
                else:
                    hi = r
            x = o * lo
            if np.abs(x).max() > math.pi * 0.985:
                continue
            n = W.unit(np.sin(x))
            t = W.tangent_pair(n)[0]
            size = lo * k * math.sqrt(4 * math.pi / 150) / math.sqrt(max(0.5, n @ o))
            w.part = "room"
            w.plate(at + (x * k) @ F, n @ F, t @ F, (size * 0.71, 4.5, size * 0.71), (team, W.BLUE, other)[m % 3])
        for ax in range(3):                                      # a hoop in each door
            for z in (1, -1):
                if tuple(np.array(q) + np.eye(3, dtype=int)[ax] * z) in cells and z < 0:
                    continue
                v = np.zeros(3)
                v[ax] = z * math.pi
                a, b = np.eye(3)[(ax + 1) % 3], np.eye(3)[(ax + 2) % 3]
                ring = []
                for e in np.linspace(0, math.tau, 24, endpoint=False):
                    lo, hi = 0.1, math.pi
                    for _ in range(22):
                        r = (lo + hi) / 2
                        s = math.cos(r * math.cos(e)) + math.cos(r * math.sin(e)) - 1
                        lo, hi = (r, hi) if s > 0 else (lo, r)
                    ring.append(at + ((v + (a * math.cos(e) + b * math.sin(e)) * lo) * k) @ F)
                w.part = "wire"
                w.rod(np.array(ring), 6, 6, 22, third, normal=v @ F, fill=0.92, closed=True)


def one(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 1.7 * k + 0.4
    x = a * math.cos(t) + b * math.sin(t)
    lean = W.unit(d + 0.45 * x * math.sin(1.3 * k))
    x = W.unit(x - lean * (x @ lean))
    F = np.array([x, np.cross(lean, x), lean])
    c = d * (806 + 40 * math.sin(2.1 * k))
    team, other, third = (W.TEAMS[(k + i) % 3] for i in range(3))
    kind = KINDS[k]
    if kind == "rooms":
        rooms(w, d * 820, F, 178.0, team, other, third)
    elif kind == "waist":                                        # between two rings, drawn in to a waist
        m = 78.0
        f = lambda u, v: c + np.array([m * math.cosh((v - 0.5) * 3.0) * math.cos(math.tau * u), m * math.cosh((v - 0.5) * 3.0) * math.sin(math.tau * u), m * (v - 0.5) * 3.0]) @ F
        sheet(w, f, 22, 11, team, W.BLUE)
        for v in (-0.015, 1.015):
            wire(w, [f(u, v) for u in np.linspace(0, 1, 60)], other, 13)
    elif kind in ("ramp", "twin"):                               # a ramp that turns about a line, and two of them wound together
        R, turns, tall = 150.0, 1.9, 420.0
        for m in range(1 if kind == "ramp" else 2):
            f = lambda u, v, m=m: c + np.array([(u - 0.5) * 2 * R * math.cos(math.tau * turns * v + m * math.pi / 2), (u - 0.5) * 2 * R * math.sin(math.tau * turns * v + m * math.pi / 2), (v - 0.5) * tall]) @ F
            sheet(w, f, 9, 34, team if m == 0 else third, W.BLUE)
            for u in (0, 1):
                wire(w, [f(u, v) for v in np.linspace(0, 1, 120)], other, 11)
        wire(w, [c + F[2] * q for q in np.linspace(-tall / 2 - 26, tall / 2 + 26, 20)], W.BLUE, 9)
    elif kind == "petal":                                        # it would pass through itself if it went any further
        s = 92.0

        def f(u, v):
            r, e = 0.12 + 1.30 * v, math.tau * u
            p, q = r * math.cos(e), r * math.sin(e)
            return c + s * np.array([p - p ** 3 / 3 + p * q * q, q - q ** 3 / 3 + q * p * p, p * p - q * q]) @ F
        sheet(w, f, 34, 8, team, W.BLUE)
        wire(w, [f(u, 1.01) for u in np.linspace(0, 1, 160)], other, 12)
    elif kind == "saddle":                                       # four corners of a box, two up and two down
        f = lambda u, v: c + np.array([(u - 0.5) * 330, (v - 0.5) * 330, 4 * (u - 0.5) * (v - 0.5) * 165]) @ F
        sheet(w, f, 13, 13, team, W.BLUE)
        V = [f(0, 0), f(0, 1), f(1, 1), f(1, 0)]
        for i in range(4):
            wire(w, [V[i], V[(i + 1) % 4]], other, 13)
            if i < 2:
                wire(w, [V[i], V[(i + 2) % 4]], third, 6)
    else:                                                        # the one for somebody with a tail as well: three ways up and three down
        def f(u, v):
            r, e = 182 * (0.10 + 0.90 * v), math.tau * u
            return c + np.array([r * math.cos(e), r * math.sin(e), 92 * (r / 182) ** 3 * math.cos(3 * e)]) @ F
        sheet(w, f, 34, 8, team, W.BLUE)
        wire(w, [f(u, 1.01) for u in np.linspace(0, 1, 140)], other, 13)


def ground(w):
    """The floor is one more sheet, up in one place for every place it is down, with its level lines in colour."""
    def lift(d):
        v = 7.0 * (H.T @ d)
        return math.cos(v[0]) + math.cos(v[1]) + math.cos(v[2])
    for i, d in enumerate(W.fibonacci(2100) @ H.T):
        a, b = W.tangent_pair(d)
        h = lift(d)
        ga, gb = ((lift(W.unit(d + s * 0.02)) - lift(W.unit(d - s * 0.02))) / 0.04 / G0 * 15 for s in (a, b))
        n = W.unit(d - a * ga - b * gb)
        w.part = "floor"
        level = abs(h * 1.6 - round(h * 1.6)) < 0.20
        w.plate(d * (G0 + 14 * h), n, W.unit(np.cross(n, a * ga + b * gb + 1e-6 * a)), (26, 6, 27), W.TEAMS[int(round(h * 1.6)) % 3] if level else W.BLUE)
        if i % 41 == 0:
            w.sow(d * (G0 + 14 * h + 6), d, (W.BED, W.CLIMB, W.WATER)[(i // 41) % 3])


def build(w):
    for k in range(12):
        one(w, k)
    ground(w)
    land.first(w, "wire", "room", "film", "floor")


def by(k, side, out, up, fov=82):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    c = d * (806 + 40 * math.sin(2.1 * k))
    return {"pos": (c + a * side + b * out + d * up).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "rooms": by(0, 380, 260, 60),
    "waist": by(1, 330, -180, 130),
    "ramp": by(2, -330, 220, 60),
    "petal": by(3, 300, 260, 120),
    "saddle": by(4, 340, 200, 60),
    "monkey": by(7, 260, -260, 160),
}
PARTS = {"nucleus": "Chessmen", "membrane": "Contours", "cytoplasm": ("Bubbles", "streams"), "sky": "Library"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 6), ("Firefly", "Charge", 6), ("Hummingbird", "Space", 4), ("Ray", "Mass", 4))]
HIVES = []
