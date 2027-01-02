"""Sprites: red lights like jellyfish that stand for a hundredth of a second on the air high above a thunderstorm, with their legs hanging down towards the cloud tops, and one small aeroplane going home.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "abovethestorm"
SEED = 2670
NAME = "The Pilots Did Not Like to Mention It"
DESCRIPTION = "Pilots saw them for sixty years and did not say so, because of what would be said. There is a storm, and it goes off downwards, and everybody looks down. But something goes up as well. High over the top of it, where there is hardly any air, there is a red thing standing, as tall as a country, with a frilly head and long legs hanging, and then there is not. It takes less time than a blink. There are often three. Somebody took a picture of one by mistake in 1989, testing a camera, and then all the pilots said oh, those."
ORIGIN = {
    "maker": "a very big flash downwards, that nobody thought to look above",
    "today": "for about a hundredth of a second",
    "needs": "a pilot who will say so",
}
CLOUD, PLANE, RED = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def storm(w):
    """The storm, from above: fat heaps of cloud, with one that has pushed up through the flat top of it."""
    heaps = [(-560, -720, 210, 250), (90, -800, -160, 270), (610, -690, 230, 230), (-180, -770, 610, 240), (430, -800, 640, 190), (-820, -590, -210, 150), (240, -660, 280, 200), (-330, -880, -380, 200), (560, -830, -330, 180)]
    for m, (x, y, z, r) in enumerate(heaps):
        for i, q in enumerate(W.fibonacci(int(r * r / 700))):
            if q[1] < -0.30:
                continue
            c = np.array([x, y, z]) + q * r * (1 + 0.10 * math.sin(7 * q[0] + m) * math.cos(6 * q[2]))
            if 455 < np.linalg.norm(c) < 1120 and not any(np.linalg.norm(c - np.array(h[:3])) < h[3] * 0.86 for n, h in enumerate(heaps) if n != m):
                w.part = "cloud"
                w.plate(c, q, W.tangent_pair(q)[0], (74, 11, 74), CLOUD if (i + m) % 5 else W.BLUE)
    p = np.array([330.0, -560, -470])                                        # the flash that went down, which is what everybody saw
    for k in range(7):
        q = p + np.array([70 * (-1) ** k, -66, 14 * math.sin(k)])
        if np.linalg.norm(q) < 1130 and np.linalg.norm((p + q) / 2) > 450:
            w.part = "flash"
            w.plate((p + q) / 2, [0, 0, -1], q - p, (26, 20, np.linalg.norm(q - p)), W.BLUE)
        p = q


def sprite(w, c, s, seed):
    """One of them: a frilly head, a bright neck, and long legs that hang and split."""
    c = np.asarray(c, float)
    for i in range(15):                                                      # the head: branches going up and out
        f = i * W.GOLDEN + seed
        lean = 0.16 + 0.62 * ((i * 0.7549) % 1)
        way = W.unit([math.cos(f) * lean, 1, math.sin(f) * lean])
        long = s * (0.62 + 0.40 * ((i * 0.5698) % 1))
        pts = [c + way * long * t + np.array([math.cos(f), 0, math.sin(f)]) * s * 0.20 * t * t for t in np.linspace(0.16, 1, 7)]
        pts = [p for p in pts if 460 < np.linalg.norm(p) < 1120]
        if len(pts) > 1:
            w.part = "heads"
            w.rod(pts, 25, 15, 38, RED if i % 5 else W.BLUE)
    for j in range(3):                                                       # a skirt round the neck
        r = s * (0.13 + 0.10 * j)
        n = max(6, int(math.tau * r / 40))
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            q = c + o * r + UP * (14 - 26 * j)
            if 455 < np.linalg.norm(q) < 1120:
                w.part = "necks"
                w.plate(q, UP + o * 0.9, o, (36, 14, 34), RED)
    for i in range(12):                                                      # the legs
        f = i * W.GOLDEN + seed * 2
        r = s * 0.16 + s * 0.30 * ((i * 0.7549) % 1)
        long = s * (1.0 + 0.9 * ((i * 0.5698) % 1))
        pts = [c + np.array([math.cos(f), 0, math.sin(f)]) * (r * (0.5 + 0.8 * t) + 12 * math.sin(t * 9 + i)) - UP * (40 + long * t) for t in np.linspace(0, 1, 11)]
        pts = [p for p in pts if 460 < np.linalg.norm(p) < 1120]
        if len(pts) > 1:
            w.part = "legs"
            w.rod(pts, 13, 11, 40, RED if i % 4 else W.BLUE)


def plane(w):
    """The one going home, with somebody in it saying nothing."""
    c = np.array([-560.0, -160, -560])
    way = W.unit([0.80, 0.05, 0.36])
    side = W.unit(np.cross(way, UP))
    for j in range(8):
        r = 36 * math.sin(math.pi * (0.12 + 0.80 * j / 7)) + 5
        for i in range(6):
            f = math.tau * i / 6
            o = side * math.cos(f) + UP * math.sin(f)
            w.part = "plane"
            w.plate(c + way * (-140 + 40 * j) + o * r, o, way, (math.tau * r / 6 * 0.9, 13, 37), PLANE)
    for s in (-1, 1):
        for k in range(4):
            w.plate(c + side * s * (62 + 52 * k) - way * (4 + 22 * k), UP, side, (74 - 10 * k, 13, 50), PLANE if k != 2 else W.BLUE)
        w.plate(c + side * s * 50 - way * 136, UP, side, (38, 11, 64), PLANE)
        for k in range(9):
            q = c + side * s * 236 - way * (110 + 40 * k)
            if np.linalg.norm(q) < 1130:
                w.part = "trail"
                w.plate(q, UP, way, (8, 8, 32), W.BLUE)
    w.part = "plane"
    w.plate(c - way * 140 + UP * 56, side, UP, (54, 12, 74), PLANE)


def far(w):
    """The edge of the air, very thin, a long way up: a little shiver going out along it in rings."""
    for m in range(5):
        r = 230 + 120 * m
        n = int(math.tau * r / 78)
        for i in range(n):
            f = math.tau * i / n
            if math.sin(3 * f + m) < -0.35:
                continue
            p = np.array([r * math.cos(f), 1085 - 0.00062 * r * r, r * math.sin(f)])
            if np.linalg.norm(p) < 1140:
                w.part = "shiver"
                w.plate(p, UP, [-math.sin(f), 0, math.cos(f)], (24, 11, 66), PLANE)


def build(w):
    plane(w)
    sprite(w, [20, 560, 60], 430, 0.4)
    sprite(w, [-640, 430, 330], 330, 1.9)
    sprite(w, [660, 390, 190], 350, 3.1)
    sprite(w, [120, 360, 760], 260, 4.6)
    storm(w)
    far(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "plane", "necks", "heads", "legs", "flash", "trail", "cloud", "shiver")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([300, 130, -1120], [-20, 30, 0], 116),
    "plane": eye([-560, 330, -1090], [-380, -20, -300], 96),
    "from under": eye([260, -380, -920], [40, 330, 60], 108),
    "above": eye([420, 1010, -560], [0, -120, 0], 106),
}
PARTS = {"nucleus": "Itkeepstherainoff", "membrane": "Balloonmorning", "cytoplasm": ("Airdrop", "layers"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 2, "cap": 3, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 5), ("Firefly", "Charge", 5), ("Starling", "Time", 4), ("Hippo", "Mass", 2))]
HIVES = []
