"""There was a hiss in it whichever way they pointed it, and they thought that it was the pigeons.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "itwasnotthepigeons"
SEED = 2764
NAME = "It Was Not the Pigeons"
DESCRIPTION = "They had a big tin horn in a field in New Jersey, for listening to balloons, and there was a hiss in it. They pointed it at the city and there was a hiss. They pointed it at nothing and there was a hiss. There were two pigeons living in the narrow end, so they sent them away in a box, and the pigeons came back. They got in with a brush and cleaned it, and there was still a hiss. It came from everywhere, day and night, winter and summer. It was the light from when everything began, and it had been going all that time, and it had got rather cold. They were given a prize. Nobody said a word to the pigeons."
SUBJECT = "The cosmic microwave background, the oldest light in the universe, relic of the Big Bang, heard as a hiss in a horn antenna with pigeons in it."
ORIGIN = {
    "maker": "everything, all at once, a long time ago",
    "today": "the pigeons have come back",
    "needs": "somebody to listen in every direction",
}
BIRD, HORN, WARM = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
A = np.array([780.0, -800.0, -40.0])                                        # the narrow end
M = np.array([-400.0, -540.0, -440.0])                                       # the middle of the mouth
D = W.unit(M - A)
S = W.unit(np.cross(D, UP))
V = np.cross(S, D)


def warm(d):
    """How warm the oldest light is over there. It is all the same to one part in a hundred thousand, and this is that part."""
    rng = np.random.default_rng(1964)
    t = 0.0
    for k in range(46):
        n = W.unit(rng.normal(size=3))
        t += math.sin((2.2 + 0.34 * k) * float(n @ d) * 2.4 + rng.uniform(0, 6.28)) / (1 + 0.035 * k)
    return t


def sky(w):
    """The oldest light there is, on the far side of everything."""
    for i, d in enumerate(W.fibonacci(4200)):
        if d[2] < 0.12 and not (d[1] > 0.55 and d[2] > -0.35):
            continue
        t = warm(d)
        if abs(t) < 0.7:
            continue
        w.part = "hot" if t > 0 else "cold"
        w.plate(d * 1120, d, W.tangent_pair(d)[0], (48, 8 + 2.2 * min(4, abs(t)), 48), WARM if t > 2.6 else W.BLUE if t > 0 or t > -2.6 else BIRD)


def at(t, x, y):
    """A place in the horn: t along it, 0 at the narrow end, and x and y across, from -1 to 1."""
    half = 46 + 300 * t ** 1.15
    return A + (M - A) * t + S * x * half + V * y * half, half


def horn(w):
    n = 22
    for i in range(n):
        t = (i + 0.5) / n
        _p, half = at(t, 0, 0)
        k = max(2, round(2 * half / 62))
        for j in range(k):
            u = (2 * j + 1) / k - 1
            for nrm, x, y in ((S, 1, u), (-S, -1, u), (V, u, 1), (-V, u, -1)):
                if nrm is V and t > 0.80:                                    # the lid is cut back, so that it can look up
                    continue
                p, _h = at(t, x, y)
                if not fits(p, 440, 1160):
                    continue
                rib = i % 5 == 4
                w.part = "horn"
                w.plate(p + nrm * (9 if rib else 0), nrm, D, (2 * half / k - 4, 20 if rib else 12, np.linalg.norm(M - A) / n - 4), W.BLUE if rib else HORN)
    for x, y in [(u, s) for u in np.linspace(-1, 1, 13) for s in (-1,)] + [(s, u) for u in np.linspace(-1, 1, 13) for s in (-1, 1)]:
        p, half = at(1.02, x, y)
        if fits(p, 440, 1160):
            w.part = "horn"
            w.plate(p, D, S if abs(y) == 1 else V, (30, 22, half / 6 - 3), W.BLUE)


def wheel(w):
    """The big wheel that it turns on, and the hut at the back of it."""
    c = A + (M - A) * 0.30
    for i in range(54):
        g = math.tau * i / 54
        o = S * math.cos(g) + V * math.sin(g)
        p = c + o * 300
        if fits(p, 450, 1165):
            w.part = "wheel"
            w.plate(p, o, np.cross(D, o), (52, 18, 31), HORN if i % 6 else W.BLUE)
        if i % 9 == 0:
            for k in range(5):
                p = c + o * (150 + 30 * k)
                if fits(p, 450, 1165):
                    w.part = "wheel"
                    w.plate(p, D, o, (20, 16, 27), W.BLUE)


BIG = 1.75


def pigeon(w, p, way, up=UP, nod=0.0):
    z = BIG
    f = W.unit(way - up * (way @ up))
    s = np.cross(up, f)
    for q in W.fibonacci(34):                                                # the body, fat in front
        o = f * q[0] * 62 + up * q[1] * 40 + s * q[2] * 38
        w.part = "pigeon"
        w.plate(p + z * (up * 62 + o + f * 6 - up * 0.18 * (q[0] * 62)), W.unit(f * q[0] / 62 + up * q[1] / 40 + s * q[2] / 38), W.tangent_pair(q)[0] @ np.array([f, up, s]), (27 * z, 14, 27 * z), BIRD if q[1] < 0.75 else W.BLUE)
    h = p + z * (up * (122 - 16 * nod) + f * (52 + 18 * nod))
    for q in W.fibonacci(16):
        w.part = "pigeon"
        w.plate(h + q * 25 * z, q, W.tangent_pair(q)[0], (18 * z, 13, 18 * z), BIRD)
    w.part = "beak"
    w.plate(h + z * (f * 38 - up * 4), up, f, (13 * z, 11 * z, 26 * z), WARM)
    for e in (-1, 1):
        w.part = "beak"
        w.plate(h + z * (s * 31 * e + f * 9 + up * 5), s * e, f, (14 * z, 12, 14 * z), WARM)
        w.plate(p + z * (up * 10 + s * 15 * e), f, up, (10 * z, 10 * z, 24 * z), WARM)
        w.part = "wing"
        w.plate(p + z * (up * 68 + s * 47 * e - f * 12), W.unit(s * e + 0.2 * up), W.unit(f - 0.25 * up), (42 * z, 13, 92 * z), W.BLUE)
    for k in (-1, 0, 1):
        w.part = "pigeon"
        w.plate(p + z * (up * 48 - f * 90 + s * 14 * k), up, W.unit(-f + 0.25 * s * k), (15 * z, 12, 52 * z), BIRD)


def pigeons(w):
    for t, x, turn, nod in ((0.74, -0.42, 1.0, 0), (0.62, 0.50, -0.8, 1), (0.36, 0.0, 0.9, 0)):
        p, _h = at(t, x, 1)
        if fits(p + V * 100, 600, 1080):
            pigeon(w, p + V * 24, D * turn + S * 0.6, W.unit(V + 0.0 * UP), nod)
    p, _h = at(0.84, 0.46, -1)                                               # at home, in the mouth of it
    pigeon(w, p + V * 26, D + 0.4 * S, V, 0.3)
    p, _h = at(0.78, -0.50, -1)
    pigeon(w, p + V * 26, D - 0.6 * S, V, 0)
    c, _h = at(0.70, 0.0, -1)
    rng = np.random.default_rng(2)
    for i in range(46):
        g = rng.uniform(0, math.tau)
        o = D * math.cos(g) + S * math.sin(g)
        w.part = "nest"
        w.plate(c + V * rng.uniform(20, 58) + o * rng.uniform(80, 120), W.unit(o + 0.4 * V), W.unit(np.cross(V, o) + 0.4 * V * rng.uniform(-1, 1)), (10, 9, 66), WARM if i % 3 else W.BLUE)
    for i, (g, y, r) in enumerate(((2.2, 330, 800), (2.7, 500, 720), (0.5, 380, 830), (3.6, 120, 860))):     # and the two that came home, and their friends
        p = np.array([math.cos(g) * r, y, -abs(math.sin(g)) * r])
        f = W.unit(M - p)
        s = W.unit(np.cross(UP, f))
        for q in W.fibonacci(22):
            w.part = "pigeon"
            w.plate(p + f * q[0] * 92 + UP * q[1] * 44 + s * q[2] * 44, W.unit(f * q[0] / 58 + UP * q[1] / 28 + s * q[2] / 28), W.tangent_pair(q)[0] @ np.array([f, UP, s]), (39, 13, 39), BIRD)
        w.part = "beak"
        w.plate(p + f * 114, UP, f, (20, 15, 38), WARM)
        for e in (-1, 1):
            for k in range(5):
                w.part = "wing"
                w.plate(p + s * e * (66 + 42 * k) + UP * (14 + (17 if i % 2 else -6) * k) - f * 8 * k, UP, W.unit(f - 0.16 * k * s * -e), (39, 13, 116 - 14 * k), W.BLUE if k < 3 else BIRD)


def build(w):
    pigeons(w)
    horn(w)
    wheel(w)
    sky(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beak", "wing", "pigeon", "nest", "horn", "wheel", "hot", "cold")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-330, 200, -1120], [0, -40, 0], 112),
    "mouth": eye([-1010, -260, -540], [-300, -560, -400], 92),
    "roof": eye([-120, 60, -1080], [120, -520, -300], 88),
    "sky": eye([120, 300, -640], [0, 160, 900], 110),
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Geese", "cytoplasm": ("Snowflake", "layers"), "sky": "Nodangeratall"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
