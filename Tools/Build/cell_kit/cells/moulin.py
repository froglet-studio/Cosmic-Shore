"""Twelve wells that meltwater bored through a glacier. Each opens as a funnel that meets its neighbours along sharp ice
ridges, narrows to a corkscrew and drops into a low hall round the core; its three flutes turn all the way down.
"""
import inspect
import math

import numpy as np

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
    q = Q.kept(KEY, ice, (50, 38), seed=SEED, hold=0.6, along=downstream, mark=(HALL, NECK, MOUTH, TURNS, SWING, inspect.getsource(spin), inspect.getsource(path), [h.tolist() for h in HEADS]))
    H = np.array(HEADS)

    def colour(p, n):
        i = int(np.argmax(H @ p))
        t = float(spin(*(lambda f: (f[1], f[0], f[2]))(flute(p[None], i)), i)[0])
        return W.BLUE if abs(math.cos(t * math.pi)) < 0.2 else W.TEAMS[int(math.floor(t + 0.5)) % 3]
    w.part = "ice"
    Q.lay(w, q, 7, colour, 0.88)
    P, N = q["pos"], q["normal"]
    order = w.rng.permutation(len(P))
    hall = [i for i in order if np.linalg.norm(P[i]) < HALL + 40]
    for i in [hall[k] for k in Q.spaced(P[hall], 130, 60)]:
        w.sow(P[i] - N[i] * 4, -W.unit(P[i]), W.WATER)
    walls = [i for i in order if np.linalg.norm(P[i]) > HALL + 120]
    for k, j in enumerate(Q.spaced(P[walls], 170, 50)):
        w.sow(P[walls[j]] - N[walls[j]] * 4, -N[walls[j]], (W.LEDGE, W.BASKET)[k % 2])
    d = W.fibonacci(60)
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
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "well": eye(path(0, 1000.0), path(0, 760.0), 88),
    "hall": eye(HEADS[2] * 340 + HEADS[0] * 360, HEADS[2] * 100 + HEADS[1] * 520, 92),
    "rim": eye(HEADS[2] * 1330 + HEADS[1] * 330, HEADS[2] * 900, 66),
}
FLORA = []
FAUNA = []
HIVES = []
