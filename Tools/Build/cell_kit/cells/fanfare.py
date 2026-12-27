"""A brass band with nobody in it: trumpets, horns, trombones and tubas afloat round the core, every bell wide open and mid-note.

A brass horn is one pipe, folded up so that it can be carried. The pipe hardly widens for most of its length and then opens all at once, and
the note comes out of it as rings.
"""
import math

import numpy as np

import land
import world as W

KEY = "fanfare"
SEED = 691
NAME = "Fanfare"
DESCRIPTION = "A whole brass band hangs in the air, each horn with its bell wide open in the middle of a note. Fly into the sound, ring by ring, and follow the pipe round every bend."
ORIGIN = {
    "maker": "creatures that call through a tube of their own making, and keep what sounded best",
    "today": "nothing in a cell makes a sound with what it builds (ECOSYSTEM 41.3)",
    "needs": "a builder that tunes a shape by trying it",
}
SPOTS = [W.unit(W.frame([0.2, 0.6, 0.77], [1, 0.1, 0]) @ d) for d in W.fibonacci(9)]
KIND = ("tuba", "trumpet", "horn", "trombone", "tuba", "horn", "trumpet", "trombone", "horn")


def flare(bore, mouth, at):
    """Half the width of the pipe a fraction f along: slow, and then all at once."""
    return lambda f: bore * (1 + 0.45 * f) + (mouth - bore * 1.45) * max(0.0, (f - at) / (1 - at)) ** 2.6


def path(kind):
    """The line of the pipe, in the horn's own space: x along the way it points, y to its side, z up. (points, bore, mouth, where it opens)"""
    t = np.linspace(0, 1, 60)
    if kind == "trumpet":                                        # one long fold
        run = [(-235, 0, 34), (120, 0, 34)]
        turn = [(120 + 46 * math.sin(a), 0, -12 + 46 * math.cos(a)) for a in np.linspace(0.2, math.pi - 0.2, 9)]
        back = [(110, 6, -58), (-120, 40, -58)]
        turn2 = [(-120 - 46 * math.sin(a), 44, -12 - 46 * math.cos(a)) for a in np.linspace(0.2, math.pi - 0.2, 9)]
        return np.array(run + turn + back + turn2 + [(-110, 46, 34), (330, 46, 34)], float), 11, 92, 0.62
    if kind == "trombone":                                       # the slide, and a long bell beside it
        run = [(-60, 0, 0), (360, 0, 0)]
        turn = [(360 + 34 * math.sin(a), 0, -34 + 34 * math.cos(a)) for a in np.linspace(0.2, math.pi - 0.2, 8)]
        back = [(350, 0, -68), (-190, 0, -68)]
        turn2 = [(-190 - 50 * math.sin(a), 50 - 50 * math.cos(a), -68 + 40 * a / math.pi) for a in np.linspace(0.2, math.pi - 0.2, 9)]
        return np.array(run + turn + back + turn2 + [(-180, 100, -28), (190, 100, -14)], float), 11, 96, 0.72
    if kind == "horn":                                           # round and round, and out behind
        a = np.linspace(0, math.tau * 1.75, 90)
        r = 104 + 8 * a / math.tau
        P = np.stack([r * np.sin(a), 58 * a / math.tau - 60, r * np.cos(a)], 1)
        end = P[-1]
        go = W.unit(P[-1] - P[-2])
        tail = [end + go * q + np.array([0, 0.0016 * q * q, 0]) for q in (40, 90, 150, 215)]
        return np.vstack([P, tail]), 12, 118, 0.72
    a = np.linspace(0, math.tau * 1.0, 60)                       # the tuba: a tall oval, then straight up
    P = np.stack([120 * np.cos(a) - 20, 74 * a / math.tau - 78, 74 * np.sin(a)], 1)
    P = np.vstack([P, [(100, 20, 24), (78, 40, 66), (20, 48, 84), (-60, 44, 84), (-150, 34, 76), (-196, 26, 40), (-204, 22, 0), (-184, 16, -40), (-120, 10, -66), (0, 4, -74), (110, 0, -76), (300, 0, -76)]])
    return P, 17, 142, 0.66


def horn(w, k):
    kind = KIND[k]
    d = SPOTS[k]
    team, trim, note = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    a, b = W.tangent_pair(d)
    e = 1.9 * k
    side = a * math.cos(e) + b * math.sin(e)
    x = W.unit(side + (0.95 if kind == "tuba" else 0.45) * d)    # the way it points: out, and along
    y = np.cross(d, x)
    y = W.unit(y)
    z = np.cross(x, y)
    P, bore, mouth, at = path(kind)
    size = {"tuba": 1.15, "trumpet": 1.05, "horn": 1.2, "trombone": 1.05}[kind]
    P = P * size
    c = d * (800 if kind != "tuba" else 740) - x * 40
    pts = np.array([c + x * p[0] + y * p[1] + z * p[2] for p in P])
    r = flare(bore * size, mouth * size, at)
    w.part = "pipe"
    q = W.resample(pts, 30)
    n = len(q) - 1
    split = int(n * (at + 0.45 * (1 - at)))                      # the bell takes more sides than the pipe
    land.tube(w, q[:split + 1], lambda f: r(f * split / n), 6, 30, lambda j, i, _n: trim if j % 9 == 4 else team, 5)
    w.part = "bell"
    land.tube(w, q[split:], lambda f: r(split / n + f * (1 - split / n)), 14, 26, lambda j, i, _n: team if j % 2 else W.BLUE, 6)
    go = W.unit(q[-1] - q[-2])
    u, v = W.tangent_pair(go)
    R = r(1.0)
    ring = lambda at_, rad, m, wide, thick, col, gap=0.93: [w.plate(at_ + (u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m)) * rad, u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m),
                                                            np.cross(go, u * math.cos(math.tau * i / m) + v * math.sin(math.tau * i / m)), (wide, thick, math.tau * rad / m * gap), col) for i in range(m)]
    ring(q[-1] + go * 9, R + 10, 20, 14, 12, trim)
    w.part = "note"                                              # the sound, going out
    for j in range(4):
        rad = R * (0.62 + 0.30 * j)
        far = q[-1] + go * (74 + 66 * j)
        if np.linalg.norm(far) + rad * 0.7 > 1160 or np.linalg.norm(far) < 440 + rad:
            break
        ring(far, rad, 12 + 4 * j, 9, 6, note, 0.62 if j % 2 else 0.88)
    w.part = "mouth"
    g0 = W.unit(q[0] - q[1])
    land.tube(w, [q[0] + g0 * 3, q[0] + g0 * 30], lambda f: bore * size * (0.8 + 0.8 * f), 7, 27, lambda _j, _i, _n: trim, 6)
    if kind != "trombone":                                       # three valves, one pressed
        w.part = "valve"
        for j in range(3):
            o = c + (x * (44 * (j - 1)) + z * (0 if kind == "trumpet" else 6) + y * (-34 if kind == "trumpet" else 0)) * size
            for h, (wide, tall, col) in enumerate(((25, 62, trim), (9, 26 - 12 * (j == k % 3), W.BLUE), (24, 7, trim))):
                up = (0, 48, 66 - 12 * (j == k % 3))[h]
                w.plate(o + z * up, x, z, (wide, wide, tall), col)
    w.sow(q[len(q) // 3] + d * (bore * size + 12), d, W.BASKET)
    w.sow(q[-1] + go * 12 + d * (R + 18), d, W.CLIMB)


def score(w):
    """The ground is the music: five lines round the ball, again and again, with the notes they are playing."""
    w.part = "stave"
    H = W.frame([0.25, 0.1, 0.96], [1, 0, 0])
    at = lambda b, e, r: H @ np.array([math.sin(b) * math.cos(e), math.sin(b) * math.sin(e), math.cos(b)]) * r
    rng = np.random.default_rng(SEED)
    for s in range(6):
        b0 = 0.32 + 0.50 * s
        if b0 > 2.95:
            break
        for q in range(5):
            b = b0 + 0.052 * q
            m = round(math.tau * 458 * math.sin(b) / 52)
            for i in range(m):
                c = at(b, math.tau * (i + 0.5) / m, 456)
                w.plate(c, c, at(b, math.tau * (i + 1) / m, 1) - at(b, math.tau * i / m, 1), (8, 6, math.tau * 456 * math.sin(b) / m * 0.95), W.BLUE)
        m = max(5, round(math.tau * 458 * math.sin(b0 + 0.1) / 118))
        for i in range(m):
            w.part = "black"
            e = math.tau * (i + 0.5) / m
            line = int(rng.integers(0, 9))
            b = b0 + 0.026 * line
            c = at(b, e, 470)
            d = W.unit(c)
            up = W.unit(at(b - 0.01, e, 1) - at(b + 0.01, e, 1))
            x = np.cross(up, d)
            col = W.TEAMS[(s + i // 4) % 3]
            for h in (-1, 1):                                    # a note's head, its stem, and sometimes a flag
                w.plate(c + (x * 8.5 + up * 3) * h, d, x + 0.35 * up, (24, 14, 16), col)
            w.plate(c + x * 17 + up * 42, d, up, (6, 10, 62), col)
            if i % 3 == 0:
                w.plate(c + x * 28 + up * 62, d, x - 0.8 * up, (12, 10, 26), col)
            if i % 4 == 1:
                w.sow(d * 480 - up * 40, d, (W.BED, W.LEDGE, W.WATER)[(i // 4 + s) % 3])
            w.part = "stave"


def build(w):
    for k in range(9):
        horn(w, k)
    score(w)
    land.first(w, "bell", "pipe", "valve", "black")


def by(k, a, b, z, tz, fov=86):
    d = SPOTS[k]
    x, y = W.tangent_pair(d)
    return {"pos": (d * z + x * a + y * b).tolist(), "target": (d * tz).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "horn": by(2, 330, 220, 900, 800, 82),
    "tuba": by(0, 380, -260, 760, 800, 86),
    "trombone": by(3, -300, 320, 860, 800, 86),
    "score": by(5, 260, 80, 620, 470, 90),
}
PARTS = {"nucleus": "Marchingband", "membrane": "Streetparty", "cytoplasm": ("Sonata", "streams"), "sky": "Rifling"}
FLORA = [
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.6},
    {"species": "AirPlant", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Charge", 5), ("Swallow", "Time", 5), ("Crane", "Space", 4), ("Grasshopper", "Charge", 4), ("Beetle", "Mass", 5), ("Hummingbird", "Time", 4))]
HIVES = []
