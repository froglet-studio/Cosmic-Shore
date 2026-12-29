"""A switchback that goes right round the world and over itself, with the fair it belongs to underneath.

One closed track: a lift, drops, banked bends, and six loops, laid as two rails on a spine with a tie under every length. Trestles stand
under it wherever nothing is in their way. Three great wheels turn beside it and striped tents fill the ground between.
"""
import functools
import math

import numpy as np

import land
import detail
import world as W

KEY = "coaster"
SEED = 347
NAME = "Switchback"
DESCRIPTION = "A coaster track runs right round this world with six loops in it. Ride between the rails, or cut through the trestles, the great wheels and the striped tents below."
ORIGIN = {
    "maker": "a worm that lays a road ahead of itself so it never touches the ground, and props it as it goes",
    "today": "a trail is left behind a creature, never ahead, and nothing props it (ECOSYSTEM 41.3.3)",
    "needs": "a maker that plans a line before it lays it, and legs that grow down from a hanging thing",
}
TURN = W.frame([0.30, 0.55, 0.78], [0.9, -0.2, 0.3])
LOOPS = (0.10, 0.27, 0.43, 0.60, 0.77, 0.93)


def road(t):
    a = math.tau * t
    b = math.pi / 2 - (math.pi / 2 - 0.55) * math.cos(3 * a) + 0.10 * math.sin(9 * a)
    g = 2 * a + 0.30 * math.sin(6 * a)
    d = TURN @ np.array([math.sin(b) * math.cos(g), math.sin(b) * math.sin(g), math.cos(b)])
    h = 770 + 150 * math.sin(5 * a + 0.6) + 70 * math.sin(11 * a + 1.0)
    return d * h


@functools.lru_cache(1)
def track():
    """(points, the way up at each), a step of 12 units apart. Loops are let into the road where it runs level."""
    pts, ups = [], []
    N = 2400
    marks = {int(x * N) for x in LOOPS}
    shift = np.zeros(3)
    for i in range(N):
        t = i / N
        p, q, o = road(t), road(t + 1e-3), road(t - 1e-3)
        go, up = W.unit(q - o), W.unit(p)
        bend = (W.unit(q - p) - W.unit(p - o)) / np.linalg.norm(q - p)
        bend = bend - go * (bend @ go)
        lean = W.unit(up - go * (up @ go) + (bend - up * (bend @ up)) * 330)
        pts.append(p + shift)
        ups.append(lean)
        if i in marks:
            side = np.cross(go, up)
            up2 = np.cross(side, go)
            R = 92 if np.linalg.norm(p) < 900 else 74
            for k in range(1, 72):
                g = math.tau * k / 72
                pts.append(p + go * R * math.sin(g) + up2 * R * (1 - math.cos(g)) + side * 58 * (k / 72))
                ups.append(W.unit(up2 * math.cos(g) - go * math.sin(g)))
            shift = side * 58
        else:
            shift = shift * 0.985
    pts, ups = np.array(pts), np.array(ups)
    step = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[pts, pts[:1]], axis=0), axis=1))]
    n = int(step[-1] / 12)
    at = np.linspace(0, step[-1], n, endpoint=False)
    P = np.stack([np.interp(at, step, np.r_[pts[:, k], pts[:1, k]]) for k in range(3)], 1)
    U = np.stack([np.interp(at, step, np.r_[ups[:, k], ups[:1, k]]) for k in range(3)], 1)
    go = W.unit(np.roll(P, -1, 0) - np.roll(P, 1, 0))
    for _ in range(6):
        U = U + np.roll(U, 1, 0) + np.roll(U, -1, 0)
    U = W.unit(U - go * (U * go).sum(1, keepdims=True))
    return P, U, go


def rails(w):
    P, U, G = track()
    S = np.cross(G, U)
    n = len(P)
    for s in (-1, 1):
        w.part = "rail"
        w.rod((P + S * s * 27)[::3], 7, 9, 40, W.TEAMS[2], normal=lambda c: W.unit(c), closed=True)
    w.part = "spine"
    for i in range(0, n, 4):
        w.plate(P[i] - U[i] * 27, U[i], G[i], (13, 11, 43), W.TEAMS[1])
    w.part = "tie"
    for i in range(0, n, 3):
        w.plate(P[i] - U[i] * 12, U[i], S[i], (9, 5, 66), W.BLUE)
    w.part = "arch"                                              # tunnels of hoops over the fastest stretches
    level = [i for i in range(0, n, 5) if all(U[(i + j) % n] @ W.unit(P[(i + j) % n]) > 0.6 for j in range(-14, 62, 6))]
    for a in level[::max(1, len(level) // 10)]:
        for j in range(7):
            i = (a + j * 5) % n
            for k in range(9):
                g = math.radians(-20 + 220 * (k + 0.5) / 9)
                o = S[i] * math.cos(g) + U[i] * math.sin(g)
                w.plate(P[i] + U[i] * 4 + o * 62, o, G[i], (24 * 1.0, 5, 16), W.TEAMS[1 if j % 2 else 0])


def trestles(w):
    P, U, G = track()
    w.part = "leg"
    n = len(P)
    for i in range(6, n, 11):
        up = W.unit(P[i])
        if U[i] @ up < 0.72:
            continue
        side = np.cross(G[i], up)
        if np.linalg.norm(side) < 0.75:
            continue
        side, r0 = W.unit(side), np.linalg.norm(P[i])
        line = up * np.arange(470, r0 - 60, 22)[:, None]
        if len(line) < 3:
            continue
        other = np.abs((np.arange(n) - i + n // 2) % n - n // 2) > 14
        if np.linalg.norm(line[:, None] - P[other][None, ::2], axis=2).min() < 92:
            continue
        feet = []
        for s in (-1, 1):
            top, foot = P[i] - U[i] * 36 + side * s * 9, up * 452 + side * s * (26 + (r0 - 452) * 0.13)
            w.rod([foot, top], 9, 9, 62, W.TEAMS[0])
            feet.append((foot, top))
        bays = max(1, round((r0 - 500) / 105))
        for k in range(bays):
            f, g = (k + 0.15) / bays, (k + 0.95) / bays
            a, b = [x + (y - x) * f for x, y in feet], [x + (y - x) * g for x, y in feet]
            w.rod([a[0], b[1]] if k % 2 else [a[1], b[0]], 5, 5, 70, W.BLUE)


WHEELS = [np.array(v, float) for v in ((0.1, 0.97, 0.2), (-0.75, -0.35, 0.55), (0.72, -0.60, -0.35))]


@functools.lru_cache(1)
def hubs():
    """Each wheel moves off its mark to the nearest place where no track goes through it."""
    P, _U, _G = track()
    rng = np.random.default_rng(SEED)
    out = []
    for v in WHEELS:
        best = None
        for _ in range(900):
            d = W.unit(W.unit(v) + 0.62 * rng.normal(size=3))
            x = W.unit(np.cross(d, rng.normal(size=3)))
            c = d * 690
            q = P - c
            near = np.maximum(np.abs(q @ x) - 40, np.linalg.norm(q - np.outer(q @ x, x), axis=1) - 215)
            score = min(near.min(), 45) - 40 * np.arccos(np.clip(d @ W.unit(v), -1, 1)) - (500 if any(d @ e < -2 or d @ e > 0.45 for e, _ in out) else 0)
            if best is None or score > best[0]:
                best = (score, d, x)
        out.append(best[1:])
    return out


def wheels(w):
    for i, (d, x) in enumerate(hubs()):
        y = np.cross(d, x)
        c, R = d * 690, 188
        team = W.TEAMS[i]
        w.part = "wheel"
        for s in (-1, 1):
            for r, m, wide in ((R, 30, 13), (R * 0.62, 20, 8)):
                for k in range(m):
                    g = math.tau * (k + 0.5) / m
                    o = d * math.cos(g) + y * math.sin(g)
                    w.plate(c + x * s * 22 + o * r, x, np.cross(x, o), (wide, 6, math.tau * r / m * 0.94), team)
            for k in range(15):
                g = math.tau * k / 15
                o = d * math.cos(g) + y * math.sin(g)
                w.rod([c + x * s * 20 + o * 24, c + x * s * 22 + o * (R - 8)], 5, 5, 56, W.BLUE)
            for f in (-1, 1):
                w.rod([c + x * s * 44, d * 456 + x * s * 74 + y * f * 105], 12, 12, 60, W.TEAMS[(i + 1) % 3])
        for k in range(15):                                      # cars, hanging down whichever way the wheel stands
            g = math.tau * k / 15
            q = c + (d * math.cos(g) + y * math.sin(g)) * (R + 3)
            own = W.TEAMS[(i + 1 + k % 2) % 3]
            w.part = "car"
            w.plate(q - d * 4, d, x, (30, 5, 36), own)
            w.plate(q - d * 27, d, x, (24, 6, 34), own)
            for f in (-1, 1):
                w.plate(q - d * 17 + y * f * 13, y, x, (13, 4, 34), own)
        w.sow(c + d * (R + 34), d, W.BASKET)


@functools.lru_cache(1)
def pitches():
    ds = W.fibonacci(30)
    return [d for d in ds if all(d @ h < math.cos(0.30) for h, _x in hubs())]


def tents(w):
    P, _U, _G = track()
    for i, d in enumerate(pitches()):
        a, b = W.tangent_pair(d)
        big = 1.25 if i % 4 == 0 else 1.0 if i % 2 else 0.85
        R, H = 58 * big, 72 * big
        if np.linalg.norm(P - d * (470 + H), axis=1).min() < 95 * big:
            R, H = R * 0.7, H * 0.6
        t1, t2 = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        w.part = "tent"
        H *= 1.45
        for r in range(5):                                       # hoops of cloth, wall first, then the roof sagging up to its pole
            if r == 0:
                r0, r1, h0, h1, m = R * 0.92, R * 0.92, 454, 484, 9
            else:
                f0, f1 = (r - 1) / 4, r / 4.25
                r0, r1, h0, h1, m = R * 1.16 * (1 - f0) ** 1.3, R * 1.16 * (1 - f1) ** 1.3, 487 + H * f0, 487 + H * f1, (9, 9, 7, 5)[r - 1]
            for k in range(m):
                g = math.tau * (k + 0.5) / m
                o, q = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
                if r == 0 and k in (0, 4):
                    continue                                     # two doors
                run = d * (h1 - h0) + o * (r1 - r0)
                w.plate(d * (h0 + h1) / 2 + o * (r0 + r1) / 2, np.cross(q, run), run, (2 * (r0 + r1) / 2 * math.tan(math.pi / m) * (0.94 if r == 0 else 0.84 if r < 3 else 0.72), 5, np.linalg.norm(run) * 0.90), t1 if r % 2 else t2)
        w.rod([d * (484 + H), d * (484 + H + 40)], 4, 4, 40, W.BLUE)
        w.plate(d * (484 + H + 33) + a * 14, b, a, (13, 3, 24), t1)
        w.sow(d * 452 + a * (R + 24), d, (W.BED, W.LEDGE, W.WATER, W.CLIMB)[i % 4])
        w.sow(d * 452 - a * (R + 24), d, (W.WATER, W.BED, W.CLIMB, W.LEDGE)[i % 4])


def ground(w):
    """Paving that rings each tent and meets its neighbours half way."""
    V, _F = land.ball()
    D = np.array(pitches() + [h for h, _x in hubs()])
    near = np.arccos(np.clip(V @ D.T, -1, 1)).min(1)
    w.part = "paving"
    for j in range(6):
        for run in land.lines(near, 0.225 + 0.062 * j):
            if land.span(run) < 0.09:
                continue
            C, G, L = land.even(run, max(2, round(land.span(run) * 446 / 44)))
            for c, g, l in zip(C, G, L):
                w.plate(c * 445, c, g, (20, 5, l * 445 * 0.90), W.BLUE if j % 2 else W.TEAMS[(j // 2) % 3])


def build(w):
    rails(w)
    wheels(w)
    trestles(w)
    tents(w)
    ground(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, rail=W.TEAMS[2], car=W.TEAMS[2], wheel=W.TEAMS[2], tent=W.TEAMS[1], arch=W.TEAMS[1], leg=W.TEAMS[0], spine=W.TEAMS[0], paving=W.TEAMS[0])


def ride(f, back=0, up=16, side=0, ahead=14, fov=88):
    P, U, G = track()
    i = int(f * len(P)) % len(P)
    s = np.cross(G[i], U[i])
    p = P[i] + U[i] * up + s * side - G[i] * back
    return {"pos": p.tolist(), "target": P[(i + ahead) % len(P)].tolist(), "fov": fov, "up": U[i].tolist()}


def wheel_shot():
    d, x = hubs()[0]
    y = np.cross(d, x)
    return {"pos": (d * 760 + x * 330 + y * 160).tolist(), "target": (d * 660).tolist(), "fov": 84, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "ride": ride(0.05),
    "loop": ride(0.245, 30, 40, 150, 40),
    "wheel": wheel_shot(),
    "fair": {"pos": (pitches()[3] * 690 + W.tangent_pair(pitches()[3])[0] * 60).tolist(), "target": (W.unit(pitches()[4] + pitches()[6]) * 520).tolist(), "fov": 90, "up": pitches()[3].tolist()},
}
PARTS = {"nucleus": "Fairwheel", "membrane": "Nineintheair", "cytoplasm": ("Parade", "streams"), "sky": "Everybodysball"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.6},
    {"species": "RockJasmine", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.8},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 5), ("Beetle", "Mass", 4), ("Dragonfly", "Space", 4), ("Silkmoth", "Time", 5), ("Tern", "Time", 3))]
HIVES = []
