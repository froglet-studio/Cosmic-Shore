"""Four spiral galaxies drawing each other out: every arm leaves one bright heart, winds out of its disc, crosses the dark as a rope of
stars and winds into the next one's heart.

One rule makes all of it: lay the arms straight from heart to heart, then turn the space round each heart, much near it and less
farther off. Lines that did not cross before the turning do not cross after it, so the arms stay clean however far they wind.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "galaxies"
SEED = 227
NAME = "Tidal Tails"
DESCRIPTION = "Four spiral galaxies pulling each other apart. Ride an arm out of one bright heart, over the long bridge of stars, and spiral down into the next."
ORIGIN = {
    "maker": "four swarms of loose prisms, each circling a heart of its own, that drifted too near each other",
    "today": "loose prisms do not circle a heart, and one heart does not pull at another's (ECOSYSTEM 41.3.3)",
    "needs": "a heart whose pull reaches loose mass, felt by every swarm within reach",
}
TILT = W.frame([0.3, 0.5, 0.8], [0.7, 0.4, -0.3])
HEARTS = [TILT @ W.unit(np.array(c, float)) for c in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
FAR = (720.0, 850.0, 780.0, 900.0)                      # how far out each heart stands
WIND = (3.3, -3.0, 3.1, -3.4)                           # how far each turns the space round it, and which way
BRIDGES = [(i, j) for i in range(4) for j in range(i + 1, 4)]
LIFT = (-90, 150, 120, -110, 190, -100)                 # each bridge bows in or out on its way


def turn(d):
    """The direction d after the space round every heart has turned."""
    d = np.asarray(d, float)
    for c, wind in zip(HEARTS, WIND):
        a = math.acos(np.clip(d @ c, -1, 1))
        w = wind * math.exp(-(a / 0.50) ** 1.5)
        d = d * math.cos(w) + np.cross(c, d) * math.sin(w) + c * (c @ d) * (1 - math.cos(w))
    return W.unit(d)


def bridge(b, t, side=0.0, up=0.0):
    """A place on bridge b, t from one heart to the other, `side` radians across and `up` units out."""
    i, j = BRIDGES[b]
    a, c = HEARTS[i], HEARTS[j]
    full = math.acos(a @ c)
    x = math.sin((1 - t) * full) * a + math.sin(t * full) * c
    n = W.unit(np.cross(a, c))
    ease = t * t * (3 - 2 * t)
    r = FAR[i] * (1 - ease) + FAR[j] * ease + LIFT[b] * math.sin(math.pi * t) ** 2
    return turn(W.unit(W.unit(x) + n * side)) * (r + up)


def tail(k, m, t, side=0.0, up=0.0):
    """A place on tail m of galaxy k, from its heart out to the empty point between three others, where it frays."""
    a = HEARTS[k]
    others = [h for q, h in enumerate(HEARTS) if q != k]
    goal = -others[m]
    full = math.acos(np.clip(a @ goal, -1, 1)) * 0.86
    side_way = W.unit(np.cross(a, goal))
    x = a * math.cos(t * full) + np.cross(side_way, a) * math.sin(t * full)
    r = FAR[k] + ((-1) ** (k + m)) * 190 * t ** 1.6
    return turn(W.unit(x + side_way * side)) * (r + up)


def arms(w):
    w.part = "arm"
    ts = np.linspace(0.075, 0.925, 150)
    for b, (i, j) in enumerate(BRIDGES):
        for s in range(9):                                      # a rope of nine strands, flat and broad in the discs, round over the dark
            q = math.tau * s / 9
            pts = []
            for t in ts:
                disc = abs(2 * t - 1) ** 2
                a = q + 5.2 * (t - 0.5) * (1 - 0.6 * disc)
                pts.append(bridge(b, t, (0.050 + 0.085 * disc) * math.cos(a) * min(1, 9 * min(t, 1 - t)), (30 - 12 * disc) * math.sin(a)))
            own, other = W.TEAMS[i % 3], W.TEAMS[(j + 1) % 3 if j % 3 == i % 3 else j % 3]
            w.rod(pts, 15 if s % 3 else 9, 6, 40, lambda n, m, s=s, own=own, other=other: W.BLUE if s % 3 == 0 else own if n < m / 2 else other, normal=lambda c: c)
    w.part = "tail"
    for k in range(4):
        for m in range(3):
            for s in range(5):
                x = (s - 2) / 2
                last = 0.72 + 0.28 * ((s * 3 + m + k) % 5) / 4
                pts = [tail(k, m, t, x * (0.045 + 0.10 * t ** 2) * min(1, 6 * t), 10 * math.cos(3 * x + 7 * t)) for t in np.linspace(0.13, last, 90)]
                w.rod(pts, 19, 5, 38, W.BLUE if s % 2 else W.TEAMS[(k + 1) % 3], normal=lambda c: c, taper=lambda t: 1.15 - 0.7 * t)


def hearts(w):
    """Each heart is a ball of light, rings leaning round an open middle, with a jet of beads each way."""
    for k, (d, r) in enumerate(zip(HEARTS, FAR)):
        c = d * r
        u, v = W.tangent_pair(d)
        w.part = "heart"
        for i in range(6):
            a = math.pi * i / 6
            w.ring(c, W.unit(u * math.cos(a) + v * math.sin(a) + d * 0.25), 40 + 5 * i, 12, 5, 11 + i, W.TEAMS[(k + i) % 3] if i % 2 else W.BLUE)
        w.part = "jet"
        for s in (-1, 1):
            top = min(1140 - r, 300) if s > 0 else r - 480
            pts = [c + d * s * h + (u * math.cos(h / 34) + v * math.sin(h / 34)) * 9 for h in np.linspace(80, top, 40)]
            w.rod(pts, 20, 9, 25, lambda j, m: W.BLUE if j % 3 == 1 else W.TEAMS[(k + 2) % 3], normal=u, taper=lambda t: 1.1 - 0.6 * t)
        w.sow(c + u * 130, d, W.BASKET)


def clusters(w):
    """Knots of young stars that stand over the arms: a small ring about a bright pair."""
    w.part = "cluster"
    room = detail.Room(w)
    rng = np.random.default_rng(SEED + 4)
    laid = 0
    for _ in range(900):
        if laid >= 95:
            break
        b = int(rng.integers(6))
        t = rng.uniform(0.1, 0.9)
        p = bridge(b, t, rng.uniform(-0.2, 0.2), rng.choice((-1, 1)) * rng.uniform(55, 130))
        if not 470 < np.linalg.norm(p) < 1130 or not room.free(p, 26, 6):
            continue
        n = W.unit(rng.normal(size=3))
        x, _y = W.tangent_pair(n)
        w.ring(p, n, 19, 7, 5, 7, W.TEAMS[laid % 3], face="axis")
        w.plate(p, n, x, (8, 8, 15), W.BLUE)
        room.see()
        laid += 1


def ground(w):
    """On the core lie the lines of equal pull: rings under each heart, that join into one line round two hearts, then all."""
    V, _F = land.ball(6)
    H = np.array(HEARTS)
    pull = sum(m / np.sqrt(np.maximum(0, 2 - 2 * V @ h) + 0.02) for h, m in zip(H, (1.0, 0.85, 1.15, 0.95)))
    levels = np.quantile(pull, np.linspace(0.03, 0.985, 19))
    w.part = "line of pull"
    for k, at in enumerate(levels):
        for run in land.lines(pull, at):
            if land.span(run) < 0.15:
                continue
            C, G, L = land.even(run, max(5, round(land.span(run) * 438 / 38)))
            for c, g, l in zip(C, G, L):
                own = int((H @ c).argmax())
                w.plate(c * (438 + (8 if k % 3 == 0 else 0)), c, g, (24 if k % 3 == 0 else 13, 5, l * 438 * 0.85), W.BLUE if k % 3 == 1 else W.TEAMS[own % 3 if k % 3 else (own + 1) % 3])
    for i, d in enumerate(W.fibonacci(40)):
        w.sow(d * 448, d, W.BED if i % 2 else W.CLIMB)


def build(w):
    hearts(w)
    arms(w)
    ground(w)
    clusters(w)
    for b in range(6):
        for t in (0.2, 0.35, 0.5, 0.65, 0.8):
            p = bridge(b, t, 0, 40)
            w.sow(p, W.unit(p), W.LEDGE)


def ride(b, t, up, t2, up2, side=0.0, fov=82):
    a = bridge(b, t, side, up)
    return {"pos": a.tolist(), "target": bridge(b, t2, 0, up2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 28, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "face": {"pos": (HEARTS[0] * 1130).tolist(), "target": (HEARTS[0] * 700).tolist(), "fov": 96, "up": W.tangent_pair(HEARTS[0])[0].tolist()},
    "arm": ride(1, 0.24, 80, 0.10, 0),
    "bridge": ride(3, 0.36, 90, 0.62, 0, 0.1),
    "under": ride(4, 0.60, -110, 0.85, 0, -0.1, 88),
}
PARTS = {"nucleus": "Peel", "membrane": "Cilia", "cytoplasm": ("Dust", "streams"), "sky": "Spiral"}
FLORA = [
    {"species": "Radiolarian", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Thistledown", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.6},
    {"species": "StarMoss", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.0},
    {"species": "Spire", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Aurora", "element": "Time", "count": 2, "cap": 2, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ray", "Mass"), ("Swift", "Charge"), ("Salp", "Space"), ("Tern", "Time"), ("Glasscud", "Mass"), ("Copepod", "Space"))]
HIVES = []
