"""Twelve wells that meltwater bored through a glacier. Each opens as a funnel that meets its neighbours along sharp ice
ridges, narrows to a corkscrew and drops into a low hall round the core; its three flutes turn all the way down.
"""
import inspect
import math

import numpy as np

import ground as G
import quilt as Q
import world as W

KEY = "moulin"
SEED = 31
NAME = "Moulin"
DESCRIPTION = "Meltwater bored twelve wells down through the ice. Fall down one with its flutes turning round you, level out in the low hall over the core, and climb another back to the rim."
ORIGIN = {
    "maker": "worn, not built: running water turned in each well and cut its flutes, and every grain it took lies in the hall below",
    "today": "nothing wears mass away but a mouth; grazers eat a path through what stands (Docs/ECOSYSTEM.md), and the world lays this one",
    "needs": "a current that moves loose prisms along itself and leaves them where it slows, so that a well is dug and a hall is filled",
}
_g = (1 + 5 ** 0.5) / 2
HEADS = [W.frame([0.25, 0.4, 0.88], [0.2, 0.9, -0.38]) @ W.unit(np.array(v, float)) for v in (
    (-1, _g, 0), (1, _g, 0), (-1, -_g, 0), (1, -_g, 0), (0, -1, _g), (0, 1, _g), (0, -1, -_g), (0, 1, -_g), (_g, 0, -1), (_g, 0, 1), (-_g, 0, -1), (-_g, 0, 1))]
HALL, NECK, MOUTH = 585.0, 86.0, 0.60
TURNS, SWING = 0.8, 52.0


def hand(i):
    return 1 if i % 2 else -1


def path(i, r):
    """The middle of well i at depth r along its axis: a corkscrew that straightens towards the mouth."""
    d = HEADS[i]
    u, v = W.tangent_pair(d)
    a = i * 1.1 + (1176 - np.asarray(r)) / 700 * math.tau * TURNS * hand(i)
    s = SWING * np.clip((1120 - np.asarray(r)) / 330, 0, 1)
    return np.multiply.outer(r, d) + np.multiply.outer(np.cos(a) * s, u) + np.multiply.outer(np.sin(a) * s, v)


def flute(P, i):
    """(distance from the middle of well i, how far round it, the depth) of each point."""
    d = HEADS[i]
    u, v = W.tangent_pair(d)
    r = P @ d
    o = P - path(i, r)
    return np.linalg.norm(o - np.outer(o @ d, d), axis=1), np.arctan2(o @ v, o @ u), r


def spin(a, s, h, i):
    """Which flute a point is on, counted in whole turns: the flutes wind tighter as the well narrows."""
    return (3 * a - hand(i) * (2.1 * math.tau * (1176 - h) / 700 - 2.2 * np.log(np.maximum(s, 40) / 90))) / math.tau


def ice(P):
    """Negative in the open: the wells and the hall. The mouths widen until neighbours meet in a sharp ridge."""
    P = np.asarray(P, float)
    r = np.linalg.norm(P, axis=1)
    f = r - HALL - 14 * np.cos(P @ np.array([0.021, 0.013, -0.017])) * np.cos(P @ np.array([-0.011, 0.022, 0.015]))
    ang = P @ np.array(HEADS).T / r[:, None]
    for i in range(len(HEADS)):
        s, a, h = flute(P, i)
        wide = NECK + (r * MOUTH - NECK) * np.clip((r - 700) / 430, 0, 1) ** 2.1
        well = (s - wide * (1 + 0.13 * np.cos(math.tau * spin(a, s, h, i)))) / (1 + 1.6 * np.clip((r - 760) / 300, 0, 1))
        f = Q.smin(f, np.where(ang[:, i] < 0.3, 400.0, well), 34)
    return f


def build(w):
    w.part = "lip"
    Q.lip(w, ice, 1150, 15, 15, 36)
    q = Q.kept(KEY, ice, (54, 41), seed=SEED, hold=0.6, along=downstream, mark=(HALL, NECK, MOUTH, TURNS, SWING, inspect.getsource(spin), inspect.getsource(path), HEADS))
    H = np.array(HEADS)

    def colour(p, n):
        i = int(np.argmax(H @ p))
        if np.linalg.norm(p) < HALL + 45:                      # the hall is calm: one colour under each well
            near = np.sort(H @ W.unit(p))
            return W.BLUE if near[-1] - near[-2] < 0.05 else W.TEAMS[(0, 1, 2, 0, 1, 2, 2, 0, 1, 2, 0, 1)[i]]
        t = float(spin(*(lambda f: (f[1], f[0], f[2]))(flute(p[None], i)), i)[0])
        return W.BLUE if abs(math.cos(t * math.pi)) < 0.2 else W.TEAMS[int(math.floor(t + 0.5)) % 3]
    w.part = "ice"
    Q.lay(w, q, 7, colour, 0.88)
    w.part = "drops"                                           # what still falls: a bright thread down the middle of every well
    for i, d in enumerate(HEADS):
        u, v = W.tangent_pair(d)
        for k, r in enumerate(np.arange(1120, 600, -30.0)):
            a = r / 46 * hand(i)
            w.plate(path(i, r) + (u * math.cos(a) + v * math.sin(a)) * 26, u, d, (6, 6, 15 + 5 * (k % 3)), W.BLUE)
    w.part = "moraine"                                         # what the water dropped: a round heap under each well, coarse in the middle
    for i, d in enumerate(HEADS):
        u, v = W.tangent_pair(d)
        for k in range(74):
            a, s = k * W.GOLDEN, 0.030 * math.sqrt(k + 0.5)
            o = u * math.cos(a) + v * math.sin(a)
            g = 25 - 1.7 * math.sqrt(k)
            r = 440 + 52 * max(0.0, 1 - s / 0.24) ** 1.3
            w.plate(W.unit(d + o * s) * r, W.unit(d + o * (0.5 * math.sin(3 * k))), v, (g, g * 0.6, g * 1.3), W.BLUE)
    w.part = "esker"                                           # and low winding ridges of gravel from heap to heap
    for i in range(12):
        for j in range(i + 1, 12):
            if HEADS[i] @ HEADS[j] > 0.3:
                side = W.unit(np.cross(HEADS[i], HEADS[j]))
                pts = [W.unit(G.arc(HEADS[i], HEADS[j], t) + side * 0.09 * math.sin(math.tau * t) * hand(i + j)) * 441 for t in np.linspace(0.29, 0.71, 24)]
                w.rod(pts, 24, 13, 27, W.BLUE, normal=W.unit, fill=0.8, taper=lambda t: 0.55 + 0.45 * math.sin(math.pi * t))
                mid = pts[12]
                w.sow(W.unit(mid + side * 30) * 424, W.unit(mid), W.LEDGE if (i + j) % 2 else W.BED)
    P, N = q["pos"], q["normal"]
    order = w.rng.permutation(len(P))
    hall = [i for i in order if np.linalg.norm(P[i]) < HALL + 40]
    for i in [hall[k] for k in Q.spaced(P[hall], 130, 60)]:
        w.sow(P[i] - N[i] * 4, -W.unit(P[i]), W.WATER)
    walls = [i for i in order if np.linalg.norm(P[i]) > HALL + 120]
    for k, j in enumerate(Q.spaced(P[walls], 170, 50)):
        w.sow(P[walls[j]] - N[walls[j]] * 4, -N[walls[j]], (W.LEDGE, W.BASKET)[k % 2])
    d = [p for p in W.fibonacci(130) if float((H @ p).max()) < math.cos(0.33)]
    for k, p in enumerate(d):
        w.sow(p * 424, p, (W.BED, W.CLIMB, W.BED)[k % 3])


def downstream(P, N):
    """The way the water ran: down and round each well, and away from it in the hall."""
    H = np.array(HEADS)
    i = np.argmax(P @ H.T, 1)
    out = np.empty_like(P)
    for k in range(len(H)):
        m = i == k
        d = H[k]
        turn = hand(k)
        out[m] = -d * 1.0 + W.unit(np.cross(d, P[m] - path(k, P[m] @ d))) * -turn * 0.85
    low = np.linalg.norm(P, axis=1) < HALL + 60
    out[low] = P[low] - H[i[low]] * (P[low] * H[i[low]]).sum(1, keepdims=True)
    return out


def eye(at, to, fov=84):
    return {"pos": np.asarray(at).tolist(), "target": np.asarray(to).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": -41, "elevation": 36, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "well": eye(path(0, 1000.0), path(0, 760.0), 88),
    "hall": eye(HEADS[2] * 340 + HEADS[0] * 360, HEADS[2] * 100 + HEADS[1] * 520, 92),
    "rim": eye(HEADS[2] * 1330 + HEADS[1] * 330, HEADS[2] * 900, 66),
}
PARTS = {"nucleus": "Druse", "membrane": "Fangs", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 1.96},
    {"species": "MapLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.68},
    {"species": "GlacierMouse", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.96},
    {"species": "Spire", "element": "Mass", "count": 10, "cap": 12, "sites": W.WATER, "scale": 0.29},
    {"species": "GlowThreads", "element": "Space", "count": 10, "cap": 12, "sites": W.WATER, "scale": 1.12},
    {"species": "CaveFlower", "element": "Time", "count": 9, "cap": 12, "sites": W.LEDGE, "scale": 2.24},
    {"species": "Radiolarian", "element": "Space", "count": 7, "cap": 9, "sites": W.BASKET, "scale": 1.12},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.26},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Mass"), ("Glasscud", "Space"), ("Tern", "Time"), ("Salp", "Time"), ("Copepod", "Space"), ("Wisp", "Mass"), ("Whale", "Time"), ("SeaSpider", "Charge"))]
HIVES = []
