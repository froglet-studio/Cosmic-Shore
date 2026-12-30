"""How a raindrop starts: a speck of salt with water gathering round it, bumping into others, too small to fall, then flattening like a bun and bursting like a parachute as it comes down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "justbeforeitrains"
SEED = 2653
NAME = "It Has to Have Something to Sit On"
DESCRIPTION = "A cloud weighs as much as eighty elephants and it does not come down, because it is in such small bits. It cannot even begin by itself. It has to have something to sit on, salt, off a wave, or a bit of somebody's bonfire. Then it takes a million of them, bumping, to make one that is worth dropping. It is never the shape they draw. It is a ball, and then it is a bun, and if it gets too big for itself the bottom goes in and it blows up like a parachute, and it is all small ones again."
ORIGIN = {
    "maker": "a wave, a long way out, that threw a bit of salt up",
    "today": "Thursday, just before everybody comes out of school",
    "needs": "a million of them to bump into each other, and something to sit on",
}
WATER, CLOUD, SALT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def bun(w):
    """The one that is ready, with the core in it: it was a ball, and now it is a bun, and the wind from below has begun to push the bottom in."""
    for i, d in enumerate(W.fibonacci(250)):
        flat = 1 - 0.16 * d[1]
        r = 545 if d[1] > 0 else 545 - 70 * abs(d[1]) ** 1.6
        p = np.array([d[0] * r * 1.18, d[1] * r * 0.92, d[2] * r * 1.18])
        if np.linalg.norm(p) < 455:
            p = W.unit(p) * 455
        if d[2] < -0.45 and abs(d[0] + 0.1) < 0.46 and d[1] > -0.35:
            continue                                                         # a window
        w.part = "bun"
        w.plate(p, d * [0.8, 1.15, 0.8], W.tangent_pair(d)[0], (82, 13, 82), WATER if i % 7 else W.BLUE)
    for i in range(34):                                                      # the wind, going round it on its way up
        a = math.tau * i / 34
        o = np.array([math.cos(a), 0, math.sin(a)])
        pts = [o * r + UP * y for r, y in ((330, -640), (520, -540), (690, -340), (742, -60), (720, 220))]
        if i % 2:
            w.part = "wind"
            w.rod(pts, 14, 11, 60, CLOUD, normal=o)


def salt(w):
    """How it starts: a crumb of salt, square, up in the cloud, with water sitting down on every side of it."""
    for m, (c, s, wet) in enumerate((((-560, 720, -330), 76, 0), ((-120, 830, -400), 66, 9), ((330, 800, -430), 52, 22), ((700, 660, -330), 30, 46))):
        c = np.array(c, float)
        tilt = W.fibonacci(4)[m]
        x = W.tangent_pair(tilt)[0]
        y = np.cross(tilt, x)
        for i in (-0.5, 0.5):
            for j in (-0.5, 0.5):
                for k in (-0.5, 0.5):
                    w.part = "salt"
                    w.plate(c + (x * i + y * j + tilt * k) * s * 1.04, tilt, x, (s * 0.94, s * 0.94, s * 0.94), SALT)
        for q in W.fibonacci(max(1, wet)) if wet else ():
            ball(w, c + q * (s * 1.62 + 22), 21, WATER, "sitting down", 6, 11)


def cloud(w):
    """The cloud, which weighs as much as eighty elephants, in small bits."""
    for i, d in enumerate(W.fibonacci(210)):
        if d[1] < 0.42:
            continue
        r = 900 + 200 * ((i * 0.7549) % 1)
        c = d * r
        s = 16 + 22 * ((i * 0.5698) % 1)
        if min(np.linalg.norm(c - np.array(q)) for q in ((-560, 720, -330), (-120, 830, -400), (330, 800, -430), (700, 660, -330))) < 190:
            continue
        ball(w, c, s, CLOUD if i % 3 else W.BLUE, "cloud", 7, 12)
    for i, (x, y, z, s) in enumerate(((-760, 260, -420, 46), (-690, 210, -460, 34), (800, 250, -300, 42), (770, 160, -350, 52), (-820, -60, 300, 50), (640, 330, 520, 40))):
        ball(w, [x, y, z], s, WATER, "bumping", 18, 13, 6)


def parachute(w):
    """And one that got too big for itself: blown up from underneath like a bag, with a fat rim, going to bits."""
    c = np.array([120.0, -960, -60])
    for d in W.fibonacci(230):
        if d[1] < 0.05 or (d[0] > 0.45 and d[1] > 0.45):
            continue
        p = c + d * [330, 350, 330]
        if 470 < np.linalg.norm(p) < 1130 and np.linalg.norm(p) > 600:
            w.part = "bag"
            w.plate(p, d, W.tangent_pair(d)[0], (52, 9, 52), WATER if (d[0] * 100) % 7 > 1 else W.BLUE)
    for i in range(26):
        a = math.tau * i / 26
        ball(w, c + np.array([math.cos(a) * 372, 14 * math.sin(3 * a), math.sin(a) * 372]), 37 + 9 * math.sin(5 * a), WATER, "rim", 9, 15)
    for i in range(40):
        a, u = i * W.GOLDEN, (i * 0.7549) % 1
        p = c + np.array([math.cos(a) * (430 + 260 * u), 60 + 330 * ((i * 0.5698) % 1), math.sin(a) * (430 + 260 * u)])
        if 560 < np.linalg.norm(p) < 1120:
            ball(w, p, 13 + 11 * u, SALT if i % 5 == 0 else CLOUD, "small ones again", 6, 11)


def build(w):
    salt(w)
    bun(w)
    parachute(w)
    cloud(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "salt", "sitting down", "bun", "rim", "bag", "bumping", "wind", "small ones again", "cloud")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-260, 160, -1120], [0, -20, 0], 112),
    "salt": eye([-620, 560, -900], [60, 700, -200], 98),
    "parachute": eye([-420, -760, -860], [120, -640, 0], 98),
    "side": eye([1040, 60, -420], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Bigbrolly", "membrane": "Marshdawn", "cytoplasm": ("Rain", "layers"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Coccolith", "element": "Space", "count": 3, "cap": 4, "sites": W.WATER, "scale": 0.6},
    {"species": "Banksia", "element": "Time", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Koi", "Time", 4), ("Penguin", "Mass", 3), ("Firefly", "Charge", 3))]
HIVES = []
