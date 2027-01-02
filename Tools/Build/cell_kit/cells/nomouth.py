"""A long thin animal that has never had a mouth, and it is living on the smell of bad eggs.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "nomouth"
SEED = 2716
NAME = "It Has No Mouth and It Has Never Seen the Sun"
DESCRIPTION = "Two miles down there is a crack, and out of it comes water hot enough to melt lead, black as soot, building itself chimneys as it cools. Round the chimneys there are white tubes as tall as a door, with a red plume out of the top of each. There is no mouth on it anywhere, and no stomach. The red plume picks up the smell of bad eggs, and inside there is a town of very small lodgers who can make a dinner out of that. The rest of us are all living on the sun, one way or another. These have not heard of it."
SUBJECT = "A hydrothermal vent on the ocean floor, a black smoker chimney, with giant tube worms that have no mouth and live on bacteria."
ORIGIN = {
    "maker": "a crack two miles down",
    "today": "smelling of bad eggs",
    "needs": "no sun at all",
}
TUBE, ROCK, PLUME = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
# The chimneys: where each stands, how tall, how wide.
STACKS = ((-640, 330, 760, 120), (560, 420, 900, 135), (-60, 760, 1050, 150), (760, -170, 520, 95), (-860, -180, 470, 90))


def ground(x, z):
    return -640 + 70 * math.sin(0.006 * x + 1) * math.sin(0.007 * z) - 0.00016 * (x * x + z * z) + 90 * math.exp(-((x + 40) ** 2 + (z - 560) ** 2) / 90000)


def chimney(w, x, z, tall, wide, k):
    """Black, lumpy, built out of what the water was carrying, and still building."""
    y0 = ground(x, z)
    n = int(tall / 44)
    for i in range(n):
        t = i / n
        r = wide * (1.25 - 0.62 * t + 0.16 * math.sin(1.7 * i + k) + 0.10 * math.sin(0.6 * i))
        lean = np.array([26 * math.sin(2.1 * t + k), 0, 20 * math.cos(1.6 * t + k)])
        m = max(6, int(math.tau * r / 50))
        for j in range(m):
            f = math.tau * (j + 0.5 * (i % 2)) / m
            o = np.array([math.cos(f), 0, math.sin(f)])
            p = np.array([x, y0 + 26 + 44 * i, z]) + lean + o * (r + 11 * math.sin(3 * f + i))
            if fits(p, far=1130) and (i * 7 + j * 5) % 11:
                w.part = "chimney"
                w.plate(p, W.unit(o + UP * 0.15 * math.sin(i)), UP, (math.tau * r / m - 6, 5.3, 39), W.BLUE if i == n - 1 else ROCK)
    top = np.array([x, y0 + 44 * n, z]) + lean
    for i in range(70):                                                      # soot, and it does not stop
        s = 40 + 9.0 * i
        g = 2.4 * i
        p = top + UP * s + np.array([0.24 * s * math.cos(g) + 0.10 * s, 0, 0.24 * s * math.sin(g)])
        if fits(p, far=1140):
            w.part = "soot"
            q = W.fibonacci(70)[i]
            w.plate(p, q, W.tangent_pair(q)[0], (18 + 0.18 * s, 5, 18 + 0.18 * s), ROCK if i % 4 else W.BLUE)


def worm(w, foot, lean, tall, r, out):
    """A white tube as tall as a door, and a red plume, and no mouth on it anywhere."""
    pts = [foot + UP * tall * t + lean * tall * (0.55 * t * t) + W.tangent_pair(lean + UP)[0] * 12 * math.sin(5 * t) for t in np.linspace(0, 1, max(4, int(tall / 38)))]
    n = len(pts) - 1
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        d = W.unit(b - a)
        w.part = "tube"
        w.ring((a + b) / 2, d, r * (1 + 0.10 * (i % 2)), np.linalg.norm(b - a) * 0.9, 19, 7, W.BLUE if i in (n - 1, n // 2) else TUBE, fill=0.9)
    d = W.unit(pts[-1] - pts[-2])
    u, v = W.tangent_pair(d)
    if out:
        for q in range(4):
            for i in range(9):
                f = math.tau * i / 9 + 0.35 * q
                o = u * math.cos(f) + v * math.sin(f)
                s = r * (0.55 + 0.55 * math.sin(0.8 * q + 0.5))
                w.part = "plume"
                w.plate(pts[-1] + d * (20 + 21 * q) + o * s, W.unit(o + 0.4 * d), W.unit(d + 0.35 * o), (r * 0.56, 22, 26), PLUME)
        w.part = "plume"
        w.plate(pts[-1] + d * 106, u, d, (r * 0.6, r * 0.6, 26), PLUME)


def town(w):
    done = []
    for i in range(420):
        f = i * W.GOLDEN
        r = 960 * math.sqrt((i * 0.7549) % 1)
        x, z = r * math.cos(f), r * math.sin(f)
        near = min(math.hypot(x - a, z - b) - s for a, b, _, s in STACKS)
        clump = math.sin(0.0105 * x + 0.7) + math.sin(0.0115 * z + 1.9)
        if near < 40 or clump < 0.15 or z < -760 or any(math.hypot(x - a, z - b) < 60 for a, b in done):
            continue
        foot = np.array([x, ground(x, z) + 8, z])
        tall = 130 + 210 * ((i * 0.5698) % 1) + 70 * clump
        c = W.unit([math.cos(5.0 * f), 0, math.sin(5.0 * f)])
        tip = foot + UP * (tall + 120) + c * tall * 0.55
        if not (fits(foot, 480, 1120) and fits(tip, 480, 1120) and fits((foot + tip) / 2, 480)):
            continue
        done.append((x, z))
        worm(w, foot, c * 0.7, tall, 19 + 6 * ((i * 0.618) % 1), i % 6 != 0)
        if len(done) >= 74:
            break


def floor(w):
    for i in range(-16, 17):
        for j in range(-18, 19):
            x, z = 62.0 * i + 31 * (j % 2), 54.0 * j
            p = np.array([x, ground(x, z), z])
            if not fits(p, 470, 1125):
                continue
            e = 5
            n = W.unit([ground(x - e, z) - ground(x + e, z), 2 * e, ground(x, z - e) - ground(x, z + e)])
            crack = abs(z - 170 * math.sin(0.005 * x) - 330)
            if crack < 34:
                continue
            w.part = "floor"
            w.plate(p, n, [0, 0, 1], (55, 6, 47), W.BLUE if crack < 90 or (i * 5 + j * 3) % 3 == 0 else ROCK)
    for i in range(44):                                                      # the crack, and what comes up it
        x = -960 + 44.0 * i
        z = 170 * math.sin(0.005 * x) + 330
        for k in range(3):
            p = np.array([x, ground(x, z) - 30 + 50 * k + 22 * math.sin(i), z])
            if fits(p, 470, 1125):
                w.part = "glow"
                w.plate(p, [0, 0, 1], UP, (22, 11, 40), PLUME)


def crabs(w):
    """Somebody has to eat somebody, even here."""
    for i, (x, z) in enumerate(((-330, -560), (120, -700), (430, -430), (-560, -60), (300, 60), (-120, 330))):
        c = np.array([x, ground(x, z) + 44, z])
        if not fits(c, 480, 1100):
            continue
        a = np.array([math.cos(i), 0, math.sin(i)])
        b = np.cross(UP, a)
        w.part = "crab"
        w.plate(c, UP, a, (62, 22, 46), W.BLUE)
        for s in (-1, 1):
            for k in range(3):
                q = W.unit(b * s + a * 0.5 * (k - 1))
                w.plate(c + q * 48 + UP * 6, np.cross(q, UP), W.unit(q + UP * 0.35), (8, 8, 36), W.BLUE)
                w.plate(c + q * 80 - UP * 9, np.cross(q, UP), W.unit(q - UP * 1.3), (7, 7, 38), W.BLUE)
            w.plate(c + a * 42 + b * s * 34, UP, W.unit(a + 0.3 * s * b), (17, 14, 38), PLUME)


def lamp(w):
    """A small round boat with two people in it, who had come to look at rocks."""
    c = np.array([-420.0, 330.0, -640.0])
    T.ball(w, c, 84, UP, lambda o: W.BLUE if o[2] < -0.1 and abs(o[1]) < 0.45 else TUBE, 34, 13)
    d = W.unit([0.55, -0.72, 0.42])
    u, v = W.tangent_pair(d)
    for i in range(13):
        s = 120 + 44.0 * i
        for e in range(6):
            g = math.tau * e / 6 + 0.3 * i
            o = u * math.cos(g) + v * math.sin(g)
            p = c + d * s + o * 0.24 * s
            if (e + i) % 2 and fits(p, 480):
                w.part = "beam"
                w.plate(p, o, d, (8, 8, 36), W.BLUE)
    for s in (-1, 1):
        for i in range(4):
            w.part = "boat"
            w.plate(c + np.array([-60 + 40.0 * i, -98, 46.0 * s]), UP, [1, 0, 0], (16, 13, 37), PLUME)


def build(w):
    lamp(w)
    town(w)
    crabs(w)
    for k, (x, z, tall, wide) in enumerate(STACKS):
        chimney(w, x, z, tall, wide, k)
    floor(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "plume", "tube", "crab", "boat", "beam", "chimney", "glow", "floor", "soot")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 30, -1110], [0, -170, 0], 108),
    "town": eye([360, -100, -860], [-120, -430, 60], 104),
    "chimney": eye([-330, 130, 330], [-60, 230, 800], 108),
    "boat": eye([-120, 480, -960], [-420, 260, -500], 96),
}
PARTS = {"nucleus": "Shipinabottle", "membrane": "Steam", "cytoplasm": ("Bubbles", "streams"), "sky": "Aboutthemenu"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crab", "Mass", 4), ("Krill", "Time", 5), ("Gulper", "Space", 2), ("Anglerfish", "Charge", 2))]
HIVES = []
