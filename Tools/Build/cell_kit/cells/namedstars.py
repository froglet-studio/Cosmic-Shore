"""The figures people drew between the stars, at the size they were drawn: a ship, a swan, a hunter, a scorpion, with the moon at every age below them.

Nothing joins these stars. Somebody told a story, somebody else remembered which stars it went with, and the lines have been there ever since.
"""
import math

import numpy as np

import land
import world as W

KEY = "namedstars"
SEED = 977
NAME = "The Stars with Names"
DESCRIPTION = "Ten figures made of stars and the lines between them. Trace the swan from beak to tail, sail along the keel of the ship, and count the moon through a whole month on your way round."
ORIGIN = {
    "maker": "pilots who needed the same sky to mean the same thing twice",
    "today": "the sky of a cell is a picture behind its wall (Docs/CELL_PARTS.md)",
    "needs": "stars a pilot can fly to",
}
H = W.frame([0.22, 0.71, 0.67], [0.9, -0.2, 0.0])
G0, SKY = 456.0, 940.0
# points in a square from -1 to 1 with their brightness (1 to 3), then the lines
FIGURES = {
    "ship": ([(-1.0, .05, 2), (-.7, -.45, 1), (-.1, -.6, 2), (.5, -.5, 1), (.95, .0, 3), (0, -.1, 1), (0, .95, 3), (-.55, .1, 1), (.6, .1, 2), (.35, .55, 1), (-.4, .55, 1)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (0, 7), (7, 5), (5, 8), (8, 4), (5, 6), (6, 9), (9, 8), (6, 10), (10, 7)]),
    "swan": ([(0, 1.0, 3), (.02, .45, 2), (0, .1, 3), (-.03, -.35, 1), (-.06, -.95, 2), (-.45, .2, 2), (-.95, .5, 2), (.45, .15, 2), (.8, .35, 1), (1.0, .1, 2)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (2, 5), (5, 6), (2, 7), (7, 8), (8, 9)]),
    "hunter": ([(-.45, .55, 3), (.4, .6, 2), (0, .85, 1), (-.17, 0, 2), (0, .04, 2), (.17, .09, 2), (-.4, -.7, 2), (.45, -.75, 3), (-.75, .9, 1), (-.6, 1.05, 1), (.85, .8, 1), (.95, .45, 1), (.85, .1, 1), (-.03, -.3, 1), (-.05, -.5, 1)],
               [(0, 1), (0, 2), (1, 2), (0, 3), (1, 5), (3, 4), (4, 5), (3, 6), (5, 7), (6, 7), (0, 8), (8, 9), (1, 11), (10, 11), (11, 12), (4, 13), (13, 14)]),
    "scorpion": ([(.9, .95, 1), (.95, .6, 2), (.8, .3, 1), (.55, .55, 2), (.35, .4, 3), (.2, .2, 2), (.0, -.2, 1), (-.05, -.6, 2), (-.3, -.9, 1), (-.7, -.9, 2), (-.95, -.6, 1), (-.8, -.35, 3), (-.6, -.3, 1)],
                 [(0, 3), (1, 3), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12)]),
    "bear": ([(-1.0, .3, 2), (-.65, .42, 2), (-.35, .25, 2), (-.05, .2, 1), (0, -.15, 2), (.45, -.2, 2), (.5, .3, 3), (.85, .5, 1), (.95, .3, 1), (-.1, -.6, 1), (-.15, -.9, 1), (.5, -.65, 1), (.6, -.9, 2)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 3), (6, 7), (7, 8), (8, 5), (4, 9), (9, 10), (5, 11), (11, 12)]),
    "lion": ([(.9, .6, 1), (.7, .85, 1), (.42, .75, 2), (.4, .45, 2), (.6, .25, 1), (.6, -.1, 3), (-.45, .3, 2), (-.95, -.02, 3), (-.45, -.1, 2), (-.5, -.6, 1), (.75, -.55, 1)],
             [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (3, 6), (6, 7), (7, 8), (8, 6), (8, 5), (8, 9), (5, 10)]),
    "horse": ([(.35, .35, 2), (-.35, .4, 3), (-.4, -.3, 2), (.35, -.3, 3), (.65, -.45, 1), (.85, -.2, 1), (1.0, -.35, 2), (.6, .6, 1), (.8, .95, 1), (.75, .3, 1), (1.0, .45, 1), (-.7, .6, 1), (-1.0, .85, 2)],
              [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (4, 5), (5, 6), (0, 7), (7, 8), (0, 9), (9, 10), (1, 11), (11, 12)]),
    "lyre": ([(0, 1.0, 3), (-.25, .6, 1), (.25, .6, 1), (-.55, .1, 1), (.55, .1, 1), (-.4, -.65, 2), (.4, -.65, 2), (0, -.9, 1), (-.13, -.7, 1), (.13, -.7, 1), (-.13, .55, 1), (.13, .55, 1)],
             [(0, 1), (0, 2), (1, 2), (1, 3), (3, 5), (2, 4), (4, 6), (5, 7), (7, 6), (5, 6), (8, 10), (9, 11)]),
    "fishes": ([(-.95, .6, 1), (-.75, .85, 1), (-.5, .75, 2), (-.55, .5, 1), (-.8, .4, 1), (-.25, .3, 1), (.0, -.75, 3), (.35, -.3, 1), (.55, .1, 1), (.6, .45, 2), (.85, .55, 1), (1.0, .3, 1), (.8, .1, 1)],
               [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (3, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 8)]),
    "crown": ([(-.95, .5, 1), (-.75, -.1, 2), (-.35, -.5, 1), (.1, -.6, 3), (.5, -.4, 1), (.8, .05, 2), (.95, .6, 1)],
              [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]),
}
NAMES = list(FIGURES)
SPOTS = [W.unit(H @ d) for d in W.fibonacci(10)]
SIZE = 345.0


def star(w, c, d, size, team, k):
    """A star with six points, a brighter one with a cross of light through it."""
    a, b = W.tangent_pair(d)
    r = (14, 20, 30)[size - 1]
    w.part = "star"
    for i in range(6):
        e = math.tau * i / 6 + k
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(c + o * r * 0.95, d, o, (r * 0.62, r * 0.62, r * 1.05), team)
    for g in (-1, 1):
        w.plate(c + d * g * r * 0.8, a, d, (r * 0.62, r * 0.62, r * 0.95), team)
    if size == 3:
        w.part = "halo"
        for i in range(12):
            e = math.tau * (i + 0.5) / 12
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(c + o * 66, d, np.cross(d, o), (8, 8, 31), W.BLUE if i % 3 else team)


def figure(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    e = 0.8 * k
    x, y = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
    pts, lines = FIGURES[NAMES[k]]
    rng = np.random.default_rng(SEED + k)
    team = W.TEAMS[k % 3]
    at = [W.unit(d + (x * px + y * py) * SIZE / SKY) * (SKY + rng.uniform(-46, 62)) for px, py, _ in pts]   # not one of them is as far as its neighbour
    for i, (p, (_, _, s)) in enumerate(zip(at, pts)):
        star(w, p, W.unit(p), s, team, i)
    for i, j in lines:
        go = W.unit(at[j] - at[i])
        r0, r1 = ((30, 42, 78)[pts[q][2] - 1] for q in (i, j))
        if np.linalg.norm(at[j] - at[i]) < r0 + r1 + 20:
            r0, r1 = 24, 24
        side = W.unit(np.cross(d, go))
        for g in (-1, 1):                                        # two thin threads, as they are ruled on a chart
            w.part = "thread"
            w.rod([at[i] + go * r0 + side * g * 7, at[j] - go * r1 + side * g * 7], 6, 6, 44, team if g > 0 else W.BLUE, normal=lambda _c: d, fill=0.93)
    w.sow(at[len(at) // 2] - W.unit(at[len(at) // 2]) * 44, -d, W.BASKET)


def moons(w):
    """Eight moons in a ring, one for every few days of the month: the lit side always the side toward the same far sun."""
    sun = H[:, 0]
    for k in range(8):
        e = math.tau * k / 8 + 0.2
        d = W.unit(H[:, 0] * math.cos(e) + H[:, 1] * math.sin(e) + H[:, 2] * 0.16 * math.sin(2 * e))
        c, R = d * 645, 74.0
        away = W.frame(d)
        phase = math.tau * k / 8
        lit = d * math.cos(phase) + away[:, 0] * math.sin(phase)   # what a pilot at the core side sees wax and wane
        w.part = "moon"
        for i, o in enumerate(W.fibonacci(92)):
            n = away @ o
            on = n @ lit > 0.02
            pit = on and (i * 7) % 11 == 0
            w.plate(c + n * R * (0.93 if pit else 1), n, W.tangent_pair(n)[0], (22, 6, 22), W.TEAMS[k % 3] if on and not pit else W.BLUE)
    w.part = "orbit"
    run = []
    for e in np.linspace(0, math.tau, 145):
        run.append(W.unit(H[:, 0] * math.cos(e) + H[:, 1] * math.sin(e) + H[:, 2] * 0.16 * math.sin(2 * e)) * 645)
    p = W.resample(np.array(run), 30)
    M = np.array([W.unit(H[:, 0] * math.cos(math.tau * k / 8 + 0.2) + H[:, 1] * math.sin(math.tau * k / 8 + 0.2) + H[:, 2] * 0.16 * math.sin(2 * (math.tau * k / 8 + 0.2))) * 645 for k in range(8)])
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        c = (a + b) / 2
        if np.linalg.norm(M - c, axis=1).min() < 92:
            continue
        w.plate(c, W.unit(c), b - a, (9, 6, 24), W.BLUE)
        if i % 4 == 0:
            w.plate(c, W.unit(c), np.cross(b - a, c), (6, 6, 30), W.TEAMS[(i // 4) % 3])


def grid(w):
    """The chart itself: the lines a sky is measured by, far out, and the band the planets keep to."""
    for j, la in enumerate((-0.9, -0.45, 0.0, 0.45, 0.9)):
        n = np.array([[math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)] for e in np.linspace(0, math.tau, 121)]) @ H.T
        w.part = "grid"
        w.rod(n * 1105, 7, 6, 66, W.BLUE, normal=lambda c: c, fill=0.72)
    for i in range(12):
        e = math.tau * i / 12
        n = np.array([[math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)] for la in np.linspace(-1.30, 1.30, 60)]) @ H.T
        w.rod(n * 1098, 7, 6, 66, W.BLUE, normal=lambda c: c, fill=0.72)
    tilt = W.unit(H[:, 2] * math.cos(0.41) + H[:, 0] * math.sin(0.41))
    a, b = W.tangent_pair(tilt)
    w.part = "band"
    for g in (-1, 1):
        w.rod([W.unit(a * math.cos(e) + b * math.sin(e) + tilt * 0.055 * g) * 1080 for e in np.linspace(0, math.tau, 145)], 13, 8, 60, W.TEAMS[1 if g > 0 else 2], normal=lambda c: c, closed=False, fill=0.94)
    for i in range(72):
        e = math.tau * i / 72
        d = W.unit(a * math.cos(e) + b * math.sin(e))
        w.plate(d * 1080, d, tilt, (8 if i % 6 else 16, 7, 60 if i % 6 == 0 else 34), W.TEAMS[(i // 6) % 3] if i % 6 == 0 else W.BLUE)


def dial(w):
    """The ground is the turning disc under the chart: rings of hours and days, cut finer and finer."""
    rows = 40
    for j in range(rows):
        la = math.pi * ((j + 0.5) / rows - 0.5)
        n = max(4, round(math.tau * math.cos(la) * G0 / 38))
        ring = j % 8
        for i in range(n):
            e = math.tau * i / n
            p = H @ np.array([math.cos(la) * math.cos(e), math.cos(la) * math.sin(e), math.sin(la)])
            t = H @ np.array([-math.sin(e), math.cos(e), 0.0])
            team = W.TEAMS[(j // 8) % 3]
            w.part = "dial"
            if ring == 3:
                w.plate(p * (G0 - 4), p, np.cross(p, t), (12 if i % 5 else 24, 10, 33), team)
                continue
            w.plate(p * (G0 - 8), p, t, (34, 6, 36), team if ring == 7 and i % 2 else W.BLUE)
            if (i * 5 + j * 11) % 47 == 0:
                w.sow(p * G0, p, (W.BED, W.CLIMB, W.WATER)[(i + j) % 3])


def build(w):
    for k in range(10):
        figure(w, k)
    moons(w)
    grid(w)
    dial(w)
    land.first(w, "star", "halo", "thread", "moon", "band", "orbit", "grid")


def by(k, p, q, r, tr, fov=92):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    e = 0.8 * k
    x, y = a * math.cos(e) + b * math.sin(e), b * math.cos(e) - a * math.sin(e)
    return {"pos": (d * r + x * p + y * q).tolist(), "target": (d * tr).tolist(), "fov": fov, "up": y.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 900, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "ship": by(0, 40, -90, 540, 940, 84),
    "swan": by(1, -60, -60, 540, 940, 84),
    "hunter": by(2, 60, -80, 540, 960, 84),
    "scorpion": by(3, 0, -70, 540, 940, 84),
}
PARTS = {"nucleus": "Stargazers", "membrane": "Straightenthestar", "cytoplasm": ("Stargazing", "layers"), "sky": "Goingover"}
FLORA = [
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Blowball", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.6},
    {"species": "Lupin", "element": "Time", "count": 3, "cap": 6, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 8), ("Silkmoth", "Space", 5), ("Crane", "Time", 4), ("Ray", "Mass", 4), ("Beetle", "Mass", 5))]
HIVES = []
