"""A flock of flamingos stands on the core as on a round lake, every one on one leg. From the water it is a wood of tall
legs with a roof of bodies; from above it is a field of necks, bent into every letter they can make.

Each bird is one team, with blue joints and a blue-tipped bill, and they all face the same wind. Rings of ripple spread from every foot, and where two sets meet they cross.
"""
import contextlib
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "longlegs"
SEED = 85
NAME = "Long Legs"
DESCRIPTION = "A flock is asleep on one leg, all the way round the core. Slalom the tall legs under a roof of feathers, climb a neck, and burst out over a hundred folded wings."
PARTS = {"nucleus": "Mindtheback", "membrane": "Walkingtown", "cytoplasm": ("Krill", "even"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "a living flock that takes the core for a lake and comes down to it at night",
    "today": "birds pass through (Swift, Toucan, Barn Owl); none ever lands",
    "needs": "a flier that can stand: that comes down on the core, folds a leg, and leaves in one flock when a vessel comes too close",
}


def bird(w, d, turn, team, pose, rng, tall):
    """pose: 0 asleep with its head on its back, 1 looking out, 2 drinking, 3 preening its wing, 4 wings thrown open."""
    u, v = W.tangent_pair(d)
    z = u * math.cos(turn) + v * math.sin(turn)
    b = np.cross(d, z)
    foot = d * 434
    hip = d * (434 + tall)
    alt = W.BLUE
    at = lambda f, s, h: hip + z * f + b * s + d * h
    w.part = "leg"
    w.rod([foot + d * 8, foot + d * tall * 0.52 + z * 9, foot + d * tall * 0.56 + z * 9], 17, 17, 36, lambda k, n: team, normal=z)
    w.add(foot + d * tall * 0.55 + z * 9, W.frame(d, z), (27, 27, 24), W.BLUE)
    w.rod([foot + d * (tall * 0.55 + 16) + z * 8, hip - d * 44], 19, 19, 36, lambda k, n: alt if k % 4 == 3 else team, normal=z)
    for m in (-1, 0, 1):
        w.plate(foot + (z + b * m * 0.7) * 24 + d * 1, d, z + b * m * 0.7, (12 if m else 15, 6, 30), team)
    if pose != 4:                                            # the other leg, folded up under
        w.rod([at(-10, 12, -44), at(38, 15, -96), at(44, 15, -100)], 14, 14, 29, team, normal=b)
        w.rod([at(36, 16, -104), at(-40, 18, -84)], 12, 12, 27, alt, normal=b)
    # the body: an egg, the wing feathers shingled along it
    w.part = "body"
    lift = 0.18
    for i in range(8):
        t = (i + 0.5) / 8 * 2 - 1
        r = math.sqrt(1 - (0.94 * t) ** 2)
        c = at(88 * t, 0, 26 * t * (1 if pose != 2 else -0.3) + lift)
        n = max(6, int(math.tau * 47 * r / 27))
        for k in range(n):
            a = (k + 0.5 * (i % 2)) * math.tau / n
            o = b * math.sin(a) * 45 * r + d * math.cos(a) * 52 * r
            nn = W.unit(b * math.sin(a) / 45 + d * math.cos(a) / 52 + z * 0.55 * t / 60)
            w.plate(c + o, nn, z - d * 0.1, (math.tau * 48 * r / n * 0.85, 6, 23), W.BLUE if i == 0 else team)
    w.part = "tail"
    for m in range(-2, 3):
        w.plate(at(-102, 9 * m, -24), d + b * 0.2 * m, z - b * 0.18 * m + d * 0.3, (12, 5, 40), team if m % 2 else W.BLUE)
    if pose == 4:
        w.part = "open wing"
        for m in (-1, 1):
            for i in range(10):
                s = 40 + 21 * i
                rise = 62 * math.sin(i / 9 * 1.9)
                p = at(26 - 3.0 * i, m * s, 34 + rise)
                for j, (back, long) in enumerate(((0, 34), (38, 40), (80, 44))):
                    if j == 2 and i < 2:
                        continue
                    w.plate(p - z * back - d * back * 0.16, d + b * m * (0.35 - 0.08 * i), z + b * m * -0.06 * i, (18, 5, long), W.BLUE if j == 2 and i > 4 else team)
    N = {0: [(74, 0, 28), (150, 0, 60), (150, 10, 170), (60, 34, 150), (0, 34, 84), (-22, 30, 72)],
         1: [(74, 0, 28), (165, 0, 20), (120, 0, 150), (60, 0, 190), (92, 0, 275), (128, 0, 268)],
         2: [(74, 0, 10), (170, 0, 60), (215, 0, -60), (150, 0, -170), (150, 0, -tall + 120), (128, 0, -tall + 70)],
         3: [(74, 0, 28), (165, -20, 50), (140, -90, 130), (30, -110, 120), (-10, -76, 60), (-16, -64, 38)],
         4: [(74, 0, 28), (160, 0, 40), (190, 0, 130), (190, 0, 190), (215, 0, 250), (250, 0, 252)]}[pose]
    C = B.bezier([at(*q) for q in N], 40)
    w.part = "neck"
    body = B.Body(lambda s: C[min(39, int(s * 39))] + (C[min(39, int(s * 39) + 1)] - C[min(39, int(s * 39))]) * ((s * 39) % 1), [(0, 24), (0.25, 15), (1, 12)], back=b)
    rows = max(8, int(body.length(60) / 24))
    body.lay(w, rows, 17, lambda s, f, i, k: alt if i % 6 == 5 else team, thick=5)
    e, g = C[-1], W.unit(C[-1] - C[-4])
    w.part = "head"
    s = np.cross(g, b)
    s = s if s @ d < 0 else -s                               # the bill bends to the water
    w.add(e + g * 12, W.frame(g, b), (24, 26, 28), team)
    w.rod([e + g * 26, e + g * 48 + s * 6, e + g * 60 + s * 26, e + g * 58 + s * 44], 13, 15, 19, lambda k, n: W.BLUE if k >= n - 1 else alt, normal=b)
    return hip


@contextlib.contextmanager
def larger(w, about, by):
    """Everything laid inside comes out `by` times its size, grown away from one point."""
    plain = w.add
    w.add = lambda at, R, size, dom=W.BLUE, kind=W.PLAIN: plain(about + (np.asarray(at, float) - about) * by, R, np.asarray(size, float) * by, dom, kind)
    try:
        yield
    finally:
        del w.add


def flock(w):
    rng = np.random.default_rng(SEED)
    spots = W.fibonacci(20)
    wind = W.unit(np.array([-0.35, 0.80, 0.48]))             # they all stand with their heads to it
    feet = []
    for k, d in enumerate(spots):
        d = W.unit(d + rng.normal(0, 0.05, 3))
        pose = (0, 1, 4, 0, 3, 2, 1, 0)[k % 8]
        tall = (215, 165, 235, 185, 205)[k % 5]
        if pose in (1, 4):
            tall = min(tall, 205)
        u, v = W.tangent_pair(d)
        g = np.cross(wind, d)
        foot, by = d * 434, 1.4
        with larger(w, foot, by):
            hip = bird(w, d, math.atan2(g @ v, g @ u) + rng.normal(0, 0.22), W.TEAMS[k % 3], pose, rng, tall)
        hip = foot + (hip - foot) * by
        feet.append(d)
        u, _v = W.tangent_pair(d)
        w.sow(W.unit(d + u * 0.16) * 424, d, (W.BED, W.CLIMB)[k % 2])
        if k % 3 == 0:
            w.sow(hip + d * 90, d, W.LEDGE)
    return np.array(feet)


def ripples(w, feet):
    """Rings from every foot, broken where another foot's rings run through."""
    w.part = "ripple"
    for k, d in enumerate(feet):
        u, v = W.tangent_pair(d)
        for q, r in enumerate((0.15, 0.225, 0.31)):
            n = int(math.tau * math.sin(r) * 434 / 29)
            for i in range(n):
                a = (i + 0.5) * math.tau / n
                o = u * math.cos(a) + v * math.sin(a)
                p = d * math.cos(r) + o * math.sin(r)
                near = np.sort(np.arccos(np.clip(feet @ p, -1, 1)))
                if near[0] < r - 0.01:
                    continue
                w.plate(p * 431, W.unit(p + o * 0.30), np.cross(d, o), (13 - 2 * q, 6, 24), W.BLUE if q == 1 and i % 4 == 0 else W.TEAMS[(k + q) % 3])


def feathers(w):
    """Shed feathers coming down slowly, each curled like a boat."""
    rng = np.random.default_rng(SEED + 1)
    rm = D.Room(w)
    w.part = "feather"
    n = 0
    for _ in range(6000):
        d = W.unit(rng.normal(size=3))
        p = d * rng.uniform(560, 1120)
        if not rm.free(p, 42):
            continue
        g = W.unit(rng.normal(size=3))
        u, _v = W.tangent_pair(g)
        t = W.TEAMS[n % 3]
        for i in range(5):
            x = i - 2
            q = p + g * 19 * x + u * 3.2 * x * x
            nn = W.unit(u - g * 0.32 * x)
            w.plate(q, nn, g + u * 0.32 * x, ((9, 19, 23, 19, 9)[i], 4, 17), W.BLUE if i == 0 else t)
        rm.see()
        n += 1
        if n >= 150:
            break


def arriving(w):
    """Late comers high over the rest, in a bent line, legs trailing."""
    axis = W.unit(np.array([0.3, -0.5, 0.81]))
    u, v = W.tangent_pair(axis)
    for k in range(9):
        a = 0.52 * k
        d = u * math.cos(a) + v * math.sin(a) + axis * 0.35 * math.sin(a)
        d = W.unit(d)
        z = W.unit(-u * math.sin(a) + v * math.cos(a))
        z = W.unit(z - d * (z @ d))
        b = np.cross(d, z)
        c = d * (1050 + 18 * math.sin(2 * k))
        t = W.TEAMS[k // 3]
        beat = 0.55 * math.sin(1.3 * k)
        w.part = "flying"
        w.rod([c - z * 130, c - z * 40], 9, 8, 29, W.BLUE, normal=d)
        w.rod([c - z * 40, c + z * 40], 34, 30, 27, t, normal=d)
        w.rod([c + z * 40, c + z * 140 + d * 8, c + z * 172], 12, 11, 26, t, normal=d)
        for m in (-1, 1):
            for i in range(7):
                o = b * m * (24 + 21 * i) + d * math.sin(beat) * 15 * i * 0.6
                for j in range(2):
                    w.plate(c + o + z * (14 - 34 * j - 4 * i), d - b * m * math.sin(beat) * 0.5, z, (17, 5, 30), W.BLUE if j and i > 3 else t)


def build(w):
    feet = flock(w)
    ripples(w, feet)
    arriving(w)
    feathers(w)
    B.first(w, "head", "tail")
    B.plots(w, W.BASKET, 9, parts=("neck", "body"))
    B.plots(w, W.WATER, 9, air=(560, 1090))
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    D.paint(w, body=W.TEAMS[1], flying=W.TEAMS[1], tail=W.TEAMS[1], feather=W.TEAMS[1], neck=W.TEAMS[2], head=W.TEAMS[2], leg=W.TEAMS[0], ripple=W.TEAMS[0], **{"open wing": W.TEAMS[1]})
    room.open_starts(w)


_d = W.unit(np.array([0.5, 0.5, 0.7]))
_a, _b = W.tangent_pair(_d)
_t = np.cross(W.unit(np.array([-0.35, 0.80, 0.48])), W.fibonacci(20)[9])
SHOTS = {
    "whole": {"pos": (_d * 1240).tolist(), "target": [0, 0, 0], "fov": 84},
    "bird": {"pos": (W.fibonacci(20)[9] * 760 + np.cross(W.fibonacci(20)[9], _t) * 560).tolist(), "target": (W.fibonacci(20)[9] * 720).tolist(), "fov": 78},
    "legs": {"pos": (_d * 540).tolist(), "target": (W.unit(_d + _a * 0.9) * 570).tolist(), "fov": 92},
    "roof": {"pos": (_d * 1120).tolist(), "target": (W.unit(_d + _a * 0.9) * 700).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.BASKET, "scale": 0.6},
    {"species": "Snowflake", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tadpole", "Time"), ("Tadpole", "Charge"), ("Dragonfly", "Time"), ("Turtle", "Time"), ("Crane", "Mass"), ("Crane", "Space"), ("Wisp", "Time"))]
HIVES = []
