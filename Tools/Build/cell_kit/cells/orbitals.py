"""The shapes in which a small thing may be found.

Nobody can draw where an electron is. What can be drawn is where it might be, and those places have shapes: a ball, two drops point to point,
four petals, a pair of drops through a ring, eight buds at the corners of a box. They are the notes of a sphere, and the two colours of each are
the two halves of the swing. The ground is one such note as well, with its crests and its hollows.
"""
import math

import numpy as np

import land
import world as W

KEY = "orbitals"
SEED = 1103
NAME = "Somewhere in Here"
DESCRIPTION = "The cloud round an atom, drawn as big as a harbour. Fly in at one petal and out through the point where they all meet, thread the ring round a pair of drops, and look for the electron, which is only ever probably there."
ORIGIN = {
    "maker": "a swarm that is never in one place, seen for long enough",
    "today": "swarms here have a body plan and every member a place in it (/bioform-forge)",
    "needs": "a shape made only of where its members tend to be",
}
H = W.frame([0.41, 0.66, 0.63], [0.9, -0.3, 0.1])
G0 = 456.0
SPOTS = [W.unit(H @ d) for d in W.fibonacci(16)]
KINDS = ("clover", "pair", "ring", "buds", "shells", "clover", "six", "ring", "pair", "buds", "clover", "ring", "shells", "six", "pair", "clover")


def drop(w, c, axis, length, wide, team, side, tile=30.0, courses=8):
    """One lobe: hoops of panels from the point it shares with the others out to its blunt far end."""
    x = W.unit(side - axis * (side @ axis))
    y = np.cross(axis, x)
    T = np.linspace(0, 1, 60)
    A = T * length
    R = wide * np.sin(math.pi * T ** 1.35) ** 0.75 * (0.35 + 0.65 * T)
    R = np.nan_to_num(R)
    S = np.r_[0, np.cumsum(np.hypot(np.diff(A), np.diff(R)))]
    w.part = "lobe"
    for j in range(courses):
        s0, s1 = S[-1] * (j + 0.35) / (courses + 0.35), S[-1] * (j + 1.35) / (courses + 0.35)
        a0, a1, r0, r1 = np.interp(s0, S, A), np.interp(s1, S, A), np.interp(s0, S, R), np.interp(s1, S, R)
        r = (r0 + r1) / 2
        if r < 6:
            continue
        n = max(4, round(math.tau * r / tile))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = x * math.cos(e) + y * math.sin(e)
            along = W.unit(axis * (a1 - a0) + o * (r1 - r0))
            out = np.cross(np.cross(along, o), along)
            w.plate(c + axis * (a0 + a1) / 2 + o * r, out, along, (math.tau * r / n * 0.66, 5, (s1 - s0) * 0.84), team)


def ring(w, c, axis, a, r, team, side):
    x = W.unit(side - axis * (side @ axis))
    y = np.cross(axis, x)
    n = round(math.tau * a / 34)
    w.part = "ring"
    for i in range(n):
        e = math.tau * i / n
        o, t = x * math.cos(e) + y * math.sin(e), y * math.cos(e) - x * math.sin(e)
        for v in range(6):
            q = math.tau * (v + 0.5 * (i % 2)) / 6
            m = o * math.cos(q) + axis * math.sin(q)
            w.plate(c + o * a + m * r, m, t, (r * 0.74, 5, math.tau * (a + r * math.cos(q)) / n * 0.80), team)


def heart(w, c, team, s=1.0):
    """The nucleus: a handful of small blocks held together."""
    w.part = "heart"
    for i, d in enumerate(W.fibonacci(12)):
        w.plate(c + d * 13 * s, d, W.tangent_pair(d)[0], (10 * s, 8 * s, 10 * s), W.TEAMS[team] if i % 2 else W.BLUE)


def shells(w, c, axis, side, k):
    """Three balls one inside another, with an eighth of each taken out so that a pilot can see it and get in."""
    x = W.unit(side - axis * (side @ axis))
    y = np.cross(axis, x)
    w.part = "shell"
    for j, (R, tile) in enumerate(((58, 27), (122, 35), (196, 44))):
        rows = round(math.pi * R / tile)
        for q in range(rows):
            la = math.pi * ((q + 0.5) / rows - 0.5)
            n = max(3, round(math.tau * R * math.cos(la) / tile))
            for i in range(n):
                e = math.tau * (i + 0.5 * (q % 2)) / n
                if math.cos(la) * math.cos(e) > 0.30 and j or (i + q) % 2 and j == 2:
                    continue
                o = (x * math.cos(e) + y * math.sin(e)) * math.cos(la) + axis * math.sin(la)
                t = y * math.cos(e) - x * math.sin(e)
                w.plate(c + o * R, o, t, (tile * 0.72, 5, math.tau * R * math.cos(la) / n * 0.78), W.TEAMS[(k + j) % 3])


def build_one(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    c = d * (800 + 62 * math.sin(2.4 * k))
    F = W.frame((d + 0.55 * a * math.sin(1.7 * k) + 0.4 * b * math.cos(2.9 * k)).tolist(), (a + 0.3 * b).tolist())
    x, y, z = W.unit(F[:, 0]), W.unit(F[:, 1]), W.unit(F[:, 2])
    p, q, _ = (W.TEAMS[(k + i) % 3] for i in range(3))
    kind = KINDS[k]
    if kind == "pair":
        for s, team in ((1, p), (-1, q)):
            drop(w, c, z * s, 232, 84, team, x, 33, 9)
    elif kind == "clover":
        for i in range(4):
            e = math.pi / 4 + math.pi / 2 * i
            drop(w, c, x * math.cos(e) + y * math.sin(e), 214, 58, (p, q)[i % 2], z, 29, 8)
    elif kind == "six":                                          # six petals in one plane
        for i in range(6):
            e = math.pi / 3 * i
            drop(w, c, x * math.cos(e) + y * math.sin(e), 216, 45, (p, q)[i % 2], z, 28, 8)
    elif kind == "ring":
        for s in (1, -1):
            drop(w, c, z * s, 238, 64, p, x, 30, 9)
        ring(w, c, z, 118, 31, q, x)
    elif kind == "buds":
        for i in range(8):
            u = np.array([1 if i & 1 else -1, 1 if i & 2 else -1, 1 if i & 4 else -1])
            drop(w, c, W.unit(x * u[0] + y * u[1] + z * u[2]), 206, 45, (p, q)[int(u.prod() > 0)], x, 29, 7)
    else:
        shells(w, c, z, a, k)
    if kind != "shells":
        heart(w, c, (k + 2) % 3, 0.8)
    # it was here, and here: a scatter of small marks, close where it is likely and thin where it is not
    rng = np.random.default_rng(SEED + k)
    w.part = "trace"
    for i in range(46):
        o = W.unit(rng.normal(size=3))
        r = 235 + 150 * rng.random() ** 1.6
        at = c + o * r
        if G0 + 40 < np.linalg.norm(at) < 1120:
            v = W.unit(np.cross(o, W.unit(rng.normal(size=3))))
            w.plate(at, o, v, (5, 5, 17), W.TEAMS[(k + 2) % 3] if i % 3 == 0 else W.BLUE)


def note(d):
    """A sphere's own ringing, five round and three from pole to pole, turned to lie askew."""
    v = H.T @ d
    la, lo = math.asin(max(-1, min(1, v[2]))), math.atan2(v[1], v[0])
    return math.cos(la) ** 4 * math.sin(la) * (3 * math.sin(la) ** 2 - 0.34) * math.cos(4 * lo) / 0.17


def ground(w):
    """The ground rings too: it stands up in blocks where the note is strong and lies flat where it is still."""
    for i, d in enumerate(W.fibonacci(2300) @ H.T):
        v = max(-1.0, min(1.0, note(d)))
        a, b = W.tangent_pair(d)
        h = 6 + 66 * abs(v)
        w.part = "ground"
        w.plate(d * (G0 - 14 + h / 2), d, a, (26, h, 26), W.TEAMS[0 if v > 0 else 2] if abs(v) > 0.42 else W.TEAMS[1] if 0.16 < abs(v) < 0.22 else W.BLUE)
        if i % 47 == 0:
            w.sow(d * (G0 - 8 + h), d, (W.BED, W.CLIMB, W.WATER)[(i // 47) % 3])


def build(w):
    for k in range(16):
        build_one(w, k)
    ground(w)
    land.first(w, "heart", "ring", "lobe", "shell", "trace")


def by(k, out, up, th=78):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    c = d * (800 + 62 * math.sin(2.4 * k))
    return {"pos": (c + a * out[0] + b * out[1] + d * up).tolist(), "target": c.tolist(), "fov": th, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 26, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "clover": by(0, (330, 250), 60),
    "ring": by(2, (-360, 240), 40),
    "buds": by(3, (350, -270), 50),
    "shells": by(4, (420, 60), 30),
    "ground": by(11, (-300, 330), 150, 88),
}
PARTS = {"nucleus": "Atom", "membrane": "Stilldrawingit", "cytoplasm": ("Spore", "streams"), "sky": "Tenpaces"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Blowball", "element": "Space", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 9), ("Hummingbird", "Space", 5), ("Silkmoth", "Time", 5), ("Beetle", "Mass", 4))]
HIVES = []
